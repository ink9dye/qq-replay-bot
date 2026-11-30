# 查询层性能与可用性设计（仅设计，未改代码）

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

日期：2026-11-06。状态：**设计稿**。本文不修改任何代码、不部署、不重启；上线需另行确认。

## 一、背景与证据

- app v1.3（`MoeCardQuery/1.3`）一个玩家页会并行发 4–6 条请求；搜索一次发 player/card/deck 三类。
- 08:47–08:57 的 50 次 `/query-api/*` 请求：**16 次 503、10 次 429**，其余 200。
- 429 根因：`watch_api.py` 里全局 `query_gate = BoundedSemaphore(2)`，`query_api.py` 非阻塞获取，第 3 条并发立刻 429。
- 503 根因：门户 `/statistics/api/build` 冷查询分钟级；实测 60 秒未返回、26.8 秒后 503 busy、12 秒仍超时。门户计算锁是全局的，build 一占，录像/搜索一起 503。
- 门户把“正在计算”表达为 `503 {"code":"query_busy","retry_after":3}`，但 `PortalClient` 把所有 HTTPError 一律转成 `PortalUnavailable`，查询层再返回 `query_unavailable`，app 无法区分“忙”和“坏”。
- 09:07 门户被干净重启（`ygo-web` PID 287954→342579，`NRestarts=0`），缓存清空，进一步放大冷查询。
- 机器现状：WAL 9.9GB、主库 798MB、available 约 737MB、PSI some avg10 26%、web cgroup MemoryHigh 420MB。

## 二、目标与非目标

目标：

1. 搜索等轻查询不再被构筑/录像阻塞；429 只出现在真正高负载时。
2. 503 能区分“正在计算（可重试）”和“真的不可用”。
3. 重查询首次打开要么 30 秒内成功，要么快速返回可重试的 busy，且重试不放大计算。
4. 预计算只落盘，内存几乎不增；磁盘增量 < 50MB。

非目标：

- 不改 app 代码；不改冻结的卡图/构筑/Side/命名算法。
- 不把预计算结果常驻内存；不做无限重试或后台轮询风暴。
- 不在本设计里改 WAL 参数或执行 checkpoint（单列运维步骤）。

## 三、设计 1：轻/重闸门

把单一 `query_gate` 拆成两个：

| 组 | 路径 | 并发 | 获取等待 | 失败响应 |
|---|---|---:|---:|---|
| 轻 | `/query-api/status`、`/me`、`/subscriptions`（GET/POST）、`/top100`、`/search/*`、`/charts/pie`、`/login`、`/refresh`、`/logout` | 6 | 0.5s | 429 `query_busy`，`Retry-After: 1` |
| 重 | `/player/<name>/decks|replays|history|pt`、`/card/<code>`、`/query-api/command` | 2 | 1.5s | 429 `query_busy`，`Retry-After: 3` |

要点：

- 搜索始终走轻组，不会被 build 占住。
- 轻组 6 并发足以覆盖 app 的 3 类搜索 + 订阅 + top100；真正高负载时才 429。
- 两个闸门都可配置（`query.light_gate`、`query.heavy_gate`），默认 6/2。
- 实现位置：`watch_api.py` 创建闸门；`query_api.py:_query_dispatch` 按路径分流并带超时获取。
- 兼容：`/query-api/admin/*` 继续走回环 + admin token，不经过闸门。

## 四、设计 2：busy 透传 + 单飞/负缓存

### 4.1 错误契约

- `PortalClient.get_json` 收到 503 且正文 `code=query_busy` 时，抛 `PortalBusy(retry_after)`，不要转成 `PortalUnavailable`。
- `query_api` 捕获 `PortalBusy`，返回：
  - HTTP 503
  - `{"ok":false,"error":"query_busy","retry_after":N}`
  - `Retry-After: N`（N 取门户给的值，夹在 2–5 秒）
- 真正的不可达/超时仍返回 503 `query_unavailable`。
- 目的：app 的“3 秒后重试”只对 `query_busy` 生效；`query_unavailable` 不要盲目重试。

### 4.2 单飞（single-flight）

- `QueryCore` 增加 `inflight` 表：键为 `(group, key)`（如 `("build","久远")`）。
- 第一个请求进入计算/等待门户；同一键的后续请求**立即**返回 `query_busy` + `retry_after=3`，不再打门户。
- 计算结束（成功/失败/超时）后移除 inflight；成功结果进现有 32 条 / 8MiB LRU。
- 上限 64 个键，LRU 淘汰；表本身只存时间戳，几 KB。
- 目的：app 重试 10 次，服务器最多真正算 1 次。

### 4.3 负缓存

- 门户 busy / 超时的键，记 2–3 秒负缓存；期间同键直接 busy，避免重试风暴。
- 负缓存同样有界（64 条），过期自动清除。

### 4.4 首请求的等待

- 重查询首次仍最多等门户 8 秒；8 秒内没结果就返回 `query_busy`（而不是等到 60 秒）。
- 门户端的计算不会因为客户端断开而保证继续；因此**不能依赖“首请求触发、后续重试拿结果”**，重查询的长期解是设计 3 的预计算。

## 五、设计 3：磁盘预计算（重点）

### 5.1 存哪里

- 目录：`data/query-cache/build/`。
- 文件：`<sha1(player)[:32]>.json`，一个玩家一个文件。
- 内容：

```json
{
  "version": 1,
  "group": "build",
  "player": "一之瀨帆波",
  "fetched_at": 1793925000,
  "expires_at": 1793946600,
  "latest_replay_at": 1793924000,
  "payload": { "...": "门户 /statistics/api/build 的原样返回" }
}
```

- 原子写：临时文件 + `os.replace`；权限 600，属主 `ygo:ygo`。
- 读取：查询层 `player_decks` 先读缓存；文件不存在/过期/解析失败 → 回落门户（现有行为）。
- 新鲜度：缓存记录 `latest_replay_at`；读取时用 `store.replays_for_player(player)` 取该玩家最新录像时间，比缓存新则**跳过缓存**回门户，避免给旧构筑。
- `payload` 为 `null`（玩家无构筑）也缓存，TTL 10 分钟，避免反复冷算。

### 5.2 谁来算

独立脚本 `tools/precompute_query_cache.py`（新文件，不改运行时逻辑），由 systemd timer 低峰触发：

- 目标玩家顺序（2026-11-06 用户确认）：**先前 100（100 名），再订阅玩家（约 30，去重）**；两组各自按缓存 `fetched_at` 从旧到新，没缓存的优先。
- 每个玩家：缓存新鲜则跳过；否则调用门户 `/statistics/api/build`，超时 300 秒；成功写文件，busy 则退避 10 秒重试一次，仍失败记日志跳过。
- 每晚最多 60 人 / 90 分钟；约两到三晚覆盖前 100 + 订阅一轮，之后按 `fetched_at` 轮转刷新。
- 单线程、`nice 10`、`ionice best-effort`，每次只持有一个响应（≤8MB），写完即释放。
- 运行守卫（任一条满足即停止本轮）：
  - `/proc/pressure/memory` some avg10 > 40；
  - MemAvailable < 400MB；
  - 1 分钟 load > 2.5；
  - 本轮已跑 90 分钟或已处理 60 个玩家。
- 调度：每天 05:30（低峰）一次；不与录制高峰、榜单刷新重叠。
- 日志：`data/logs/query-precompute.log`，每玩家一行（ok/busy/timeout/size/skipped），不写玩家隐私内容。

### 5.3 磁盘与内存预算

| 项 | 估算 |
|---|---|
| 单玩家 build JSON | 约 20–250KB（按现有 32 条/8MiB 缓存上限估） |
| 130 个玩家（前 100 + 订阅） | 3–32MB |
| 临时峰值（脚本） | 一个响应 1–8MB，写完释放 |
| 查询层读取 | 单次 ≤250KB，进现有 8MiB LRU |
| 单飞/负缓存 | 64 条时间戳，<100KB |
| 闸门 | 几个对象，忽略 |

结论：按“落盘 + 有界 LRU”设计，**内存几乎不增**；前 100 + 订阅约 130 人，磁盘增量约 32MB（上限 50MB）。

### 5.4 失败与降级

- 预计算文件缺失/过期/损坏：查询回落门户，行为与现在一致（可能 503 busy）。
- 预计算脚本失败：不影响线上查询；下一轮再试。
- 门户重启（如 09:07）：缓存文件仍在，查询不受影响；脚本下一轮刷新。
- 新录像到达：`latest_replay_at` 不匹配则跳过缓存，避免旧构筑；此时若门户忙，app 仍可能 busy，属已知边界。

## 六、设计 4：WAL（独立运维，不在代码补丁内）

目标：把 9.9GB WAL 降下来，提升门户冷读速度。单独一次低峰窗口，需用户确认。

步骤：

1. **只读诊断**：`PRAGMA wal_checkpoint(PASSIVE)` 看 busy 帧；确认是否有长读事务（web/collector 的长连接）；记录 WAL/DB 大小。
2. **备份**：确认当日备份可用；必要时额外快照 DB（不复制 WAL 到备份目录）。
3. **低峰**：无在录任务、无榜单刷新时执行 `PRAGMA wal_checkpoint(TRUNCATE)`，超时 10 分钟；监控 `high`/`oom` 事件。
4. **参数**：确认 `journal_size_limit`（如 256MB）和 `wal_autocheckpoint`（如 1000 页）；未设置则评估后加。
5. **验证**：WAL 大小、8787/8788 健康、查询 p95、是否出现新的 high 事件；失败则保留原 WAL，不删文件。

风险：checkpoint 可能阻塞写入数分钟；若有长读事务，TRUNCATE 可能无法完成，只能先 PASSIVE 再找读事务。

## 七、接口契约（给安卓开发）

- 轻查询被限流：`429 {"ok":false,"error":"query_busy","retry_after":1}`，`Retry-After: 1`。
- 重查询正在计算：`503 {"ok":false,"error":"query_busy","retry_after":3}`，`Retry-After: 3`。
- 真不可用：`503 {"ok":false,"error":"query_unavailable"}`，不建议高频重试。
- 建议重试策略：只对 `query_busy` 重试，3 秒一次、最多 10 次；`query_unavailable` 显示“服务暂不可用”，可手动重试。
- 搜索串行/合并 + 300–500ms 防抖；不要与构筑/录像同时预加载。

## 八、上线顺序与回滚

阶段 1（代码，改 3 个文件）：

- `watch_api.py`（两个闸门）、`query_api.py`（分流 + busy 透传）、`query_core.py`（PortalBusy、单飞、负缓存）。
- 需要重启 **ygo-collector**；必须等 `claimed=0`，避免打断录制。
- 回滚：恢复三个文件备份并重启；闸门大小可配置，先改配置即可降级。

阶段 2（预计算）：

- 新增 `tools/precompute_query_cache.py` + systemd service/timer；`query_core.player_decks` 增加缓存读取。
- 再重启一次 collector；先在服务器手动 dry-run 一个玩家，确认文件/大小/日志，再启用 timer。

阶段 3（WAL）：

- 单独低峰窗口，不与阶段 1/2 同一天；按第六节执行。

## 九、验收指标

- `/query-api/*` 中 429 占比 < 1%；`query_unavailable` < 0.5%。
- 轻查询 p95 < 1 秒；重查询（缓存命中）p95 < 1 秒；冷查询重试后 30 秒内成功率明显上升。
- 预计算：订阅玩家覆盖率 ≥ 90%，单轮 < 90 分钟，目录 < 50MB。
- 内存：业务时段 MemAvailable > 300MB；PSI some avg10 < 30%；无新增 oom_kill/high 事件。
- 日志：预计算每玩家一行；429/503 可按路径统计。

## 十、未决与风险

- 门户 build 本身仍是分钟级；预计算只覆盖“已预热玩家”，新玩家/新录像后的首次查询仍可能 busy。
- app 是否按建议重试、是否显示“计算中”，需安卓端确认；不重试则预计算覆盖不到时仍会报错。
- 门户 09:07 的重启来源未确认（干净 stop/start，非崩溃）；若还有其他聊天在部署，需协调，避免同日多次重启。
- 单飞首个请求仍可能等满 8 秒；若 app 超时更短，会先断开，属正常，重试由 app 负责。
- WAL checkpoint 的窗口和影响需单独评估，不与代码上线绑定。

## 十一、涉及文件清单（仅设计，未改）

| 文件 | 作用 |
|---|---|
| `bot/watch_api.py` | 创建轻/重闸门 |
| `bot/query_api.py` | 路径分流、busy 透传、Retry-After |
| `bot/query_core.py` | PortalBusy、单飞、负缓存、build 缓存读取 |
| `tools/precompute_query_cache.py` | 新增，低峰预计算脚本 |
| `deploy/systemd/query-precompute.service`、`.timer` | 新增，调度 |
| `data/query-cache/build/` | 新增，缓存目录 |
| `config.json`（query 段） | `light_gate`、`heavy_gate`、`precompute_*` 开关 |
