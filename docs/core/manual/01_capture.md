# 01 · 观战采集与任务派发

> 手册第 1 章 ｜ 代码根：`/opt/ygobot`（本地源 `D:/pythons/qq-replay-bot`）｜ 更新 2026-11-15
> 上游：萌卡房间推送 ｜ 下游：[02 重放与事实](02_analysis_facts.md) ｜ 规则：[QQ 观察期](../QQ_OBSERVATION_PERIOD_RULES.md)（重启会中断录制）
>
> **一句话**：一个进程负责「发现正在打的对局 → 挑出值得录的 → 派给空闲观战端或自己进房 → 把 `.yrp` 收回服务器入库」。

---

## 1. 这段代码解决什么问题

萌卡不提供录像下载，也不提供卡表。要拿到「前 100 的构筑」只能有人进房观战、把整局录下来。
本链路就是那个「人」：它持续盯着房间列表，按优先级挑房间，控制进房节奏（避免被平台判异常），把录像收回服务器。

**它不负责**：解析录像（→ 02）、算统计（→ 05/06）、发 QQ（→ 07）。
**它的产出只有一个**：`replays` 表里一行 + 磁盘上一个 `.yrp`。

---

## 2. 用户/运维能看到什么

| 地方 | 看到什么 | 数据来源 |
|---|---|---|
| `/statistics/devices` | 在线设备、各自并发、正在录的房间、最近入库 | 8791 `/watch-api/status` + `replays` 表 |
| QQ `观战设备` | 同上，文字版 | 同上（仅统计白名单） |
| `data/capture-status.json` | 当前候选队列、已派发房间、暂停原因 | 采集进程写出，90 秒内有效 |
| 日志 `data/logs/` | 进房/0 包/派发失败/熔断 | 采集进程 |
| 网站「最近入库」 | 新录像条数与时间 | `replays.saved_at` |

> 看板有**时效陷阱**：`capture-status.json` 超过 90 秒即视为空（`bot/device_dashboard.py:93-100`），此时页面显示「没有排队」并不代表真的没有。

---

## 3. 代码位置

| 文件 | 职责 |
|---|---|
| `watch.py` | 采集主程序：房间源、候选队列、本地观战、派发、上传接收、清理 |
| `bot/collector.py` | 瘦入口：拿 `data/collector.lock` 后只跑 `watch + share` 两个角色 |
| `deploy/linux_boot.py` | POSIX 启动垫片：把 Windows 的 `msvcrt` 锁换成 `fcntl`，按参数分 `collector` / `qq` |
| `bot/service.py` | 配置映射、按角色起 `serve`、`on_replay_saved` 入库 |
| `bot/watch_jobs.py` | 远端任务板：worker 登记、claim/heartbeat、租约与重试 |
| `bot/watch_api.py` | 8791 HTTP：`claim / heartbeat / report / upload / status` |
| `bot/watch_task_api.py` | HTTP 提交边界：鉴权、任务归属账本、5 秒对账 |
| `bot/watch_task_state.py` | 独立 SQLite 归属账本 + 跨进程文件锁 |
| `bot/watch_tokens.py` | `wt_` 令牌签发/校验/吊销（只存 SHA-256） |
| `bot/watch_token_command.py` | QQ「令牌分发」的实际实现 |
| `bot/join_throttle.py` | 纯决策闸门：并发/间隔/失败暂停/小时配额（不碰网络） |
| `bot/device_dashboard.py` | 只读看板数据聚合 |

---

## 4. 端到端流程（7 步）

```
① 房间源：HTTP 轮询 + WebSocket 推送
        │  （wss://tiramisu.moecube.com:8923/?filter=started）
        ▼
② 快照合并：RoomBoard.snapshot() + direct_rooms
        ▼
③ 选房：CaptureMonitor.candidates()  → tier / 开局时刻 / 段位和
        ▼
④ 节流决策：冷却、积压错峰、随机延迟、房龄、JoinGate
        ▼
⑤ 派发：远端任务板 offer_sync（最多等 3s）→ 否则本地 Spectator 进房
        ▼
⑥ 录制：登录 → 进房 → 收包 → DuelEnd + Replay → ReplayWriter.save
        ▼
⑦ 上传入库：/watch-api/upload → 落盘 → drain_ingest → store.add_replay
```

### 4.1 房间源与快照

- 默认房间源：`DEFAULT_DUEL_LIST = wss://tiramisu.moecube.com:8923/?filter=started`（`watch.py:67`），未配 `room_list_urls` / `websocket_urls` 时使用。
- HTTP 源失败 → 该源禁用 60 秒；需要后台账号的源 → 禁用 300 秒（`watch.py:2297-2306`）。WebSocket 断线 20 秒重连（`watch.py:2341-2343`）。
- `RoomBoard` 把「轮询到的」与「推送来的」房间合并成一份快照，主循环每 `poll_seconds`（默认 5 秒）取一次（`watch.py:3001-3002`）。

### 4.2 主循环每一拍做什么（`watch.py:2940` 起）

1. **夜间降档**：2–7 点自动降低并发与频率（`night_*`）。
2. **公网 IP 变化检测**：变化后进入 600 秒观察期，期间更保守（`watch.py:2967-2976`）。
3. **文件清理**：删除 14 天前的 `.yrp` / `.ydk`（`watch.py:2574-2602`，规则来自 `retention_policy.py`）。
4. **取快照 + 选房**（§5）。
5. **逐房间决策**（§6）：冷却 → 前序并发 → 积压错峰 → 随机延迟 → 房龄 → 已派发 → 无空闲客户端 → 闸门。
6. **派发或本地进房**。
7. **收上传**：`drain_ingest()` 把远端传到 `data/incoming` 的录像交给入库回调（`watch.py:3305`）。

---

## 5. 选房：谁优先被录

优先级**不在任务板**，而在服务端选房阶段（`CaptureMonitor.candidates`，`watch.py:2490`）。

| 维度 | 规则 | 出处 |
|---|---|---|
| 档位 tier | 双方都在前 200 → tier 0；否则 tier 1 | `watch.py:2519`，判定 `room_is_top200_duel` `:1005` |
| 排序 | 先 `(tier, 开局时刻, key)`；再按 5 分钟窗口分批，批内按 `(room_rank_sum, 开局时刻, key)` | `watch.py:2520,2531` |
| 段位和 | 两人名次相加；未知名次按 100000 计 | `watch.py:999` |
| 窗口 | `JOIN_PRIORITY_WINDOW_SECONDS = 300` | `watch.py:115` |
| 队列上限 | `max_queued_rooms`（默认 200，内部夹在 1–2000） | `watch.py:2854,2483` |
| 溢出 | 超出上限计入 `queue_overflow`，不报错 | `watch.py:2538` |

**设计意图**：同档位里先录「两个人名次都高」的对局，因为这类对局最可能进统计样本；用 5 分钟窗口避免老房间永远排在前面（饿死新局）。

---

## 6. 派发与节流：录得多不等于录得凶

### 6.1 远端优先

1. 若 `remote.enabled` 且任务板有在线 worker：`dispatch_remote` 构造 payload，`offer_sync` **阻塞最多 3 秒**等认领（`watch.py:2761-2783`）。
2. 认领成功 → 记 `remote_rooms[key] = now + 900`（`REMOTE_ROOM_TTL`），避免重复派。
3. 无人认领且本地允许 → 自己进房（`watch.py:3295-3297`）。
4. `remote` 开着但 `local_watch=false` 且没有空闲客户端 → 直接跳过该房间（`watch.py:3229`），**不会退回本地**。

> 注意：远端派发**不占本地闸门**（不调 `gate.started`），所以「远端很多 + 本地也在录」时，实际进房数会超过 `JoinGate` 的并发上限。这是已知行为。

### 6.2 任务板（`bot/watch_jobs.py`）

| 项 | 值 | 说明 |
|---|---|---|
| 认领顺序 | **FIFO** | `claim` 取第一个未认领 job，无优先级评分（`:160-190`） |
| 租约 | 120 秒 | 超时判 `lease_expired` 并置 `retry=True`（`:375-377`） |
| 任务存活 | 180 秒 | 未认领到期丢弃（`_prune` `:371-374`） |
| worker 在线 | 45 秒无心跳视为离线 | `DEFAULT_WORKER_TTL` `:26` |
| 单 IP 并发 | 只有 1 个 IP → **7**；多于 1 个 → 每 IP **6** | `_ip_cap` `:278-279` |
| IP 来源 | nginx `X-Real-IP`，取不到用 socket 对端 | **不信任 body 里的 ip**（`watch_api.py:166-168`） |

### 6.3 本地闸门（`bot/join_throttle.py`）

| 参数 | 默认 | 含义 |
|---|---|---|
| `max_join_concurrent` | 8 | 同时进房上限 |
| `join_min_interval_seconds` | 20 | 两次进房最小间隔 |
| `join_fail_threshold` | 3 | 连续失败几次开始暂停 |
| `join_pause_seconds` | 60 | 暂停时长 |
| `join_interval_jitter_seconds` | 5 | 间隔随机抖动 |
| `max_joins_per_hour` | 60 | 每小时进房配额 |
| 夜间 | 2–7 点：并发 4–6、间隔 30s、抖动 10s | `watch.py` 夜间段 |

这些值在 `config.json` 缺失时有一层「旧缺省 vs 新缺省」的兼容判断（`watch.py:142-148,2605-2663`）：
`service.py` 会传旧值（2/5/1/10），`watch.py` 用 `SERVICE_*_FALLBACK` 认出「这是没配」，回落到 8/20/20–40。**改配置时别只改一边**。

### 6.4 会主动「停下来」的四个条件

| 条件 | 行为 | 出处 |
|---|---|---|
| 连续 6 次连上但 0 包 | 暂停 900 秒（`SILENT_STREAK_LIMIT`） | `watch.py:130-131,3094-3103` |
| 成功率 < 50% 且样本 ≥ 10 | 再停 900 秒 | `watch.py:133-136,3152-3165` |
| 暂停结束 | 把已开局 > 900 秒的排队房间直接丢弃 + 冷却 600 秒 | `watch.py:3119-3133` |
| 房龄 > 900 秒 | 不再进（进去也赶不上） | `watch.py:3213-3222` |

**为什么**：进一个已经打到一半的局，录不到完整对局，还会浪费进房配额、增加被平台判定异常的风险。宁可少录，不可乱录。

---

## 7. 本地观战：一次进房发生了什么

`Spectator.run`（`watch.py:1968`）→ 关键步骤：

1. `refresh_secret_shared` 取房间口令种子（`:1984`）；
2. `build_join_password` 按 `join_id` 用 `u16Secret` 算口令（`:1987`）；
3. `_connect` 建立 TCP，10 秒超时，先发 `player_info` + `join`（`:1890`）；
4. `_watch` 循环读包 → `handle`（`:1920,2027`）；
5. `STOC_DUEL_END` → 等 `STOC_REPLAY` → `ReplayWriter.save`（`:2130-2144`）。

**重连策略**：退避 2/4/8/16/30 秒；已存录像限 3 次重试、未存限 5 次（`:675-682`）。
**不重连的情况**：连上但 0 包被关 → 判 `gone`、清口令缓存、不再重连（`:685-687,2007-2010`）；同房间连续 3 次 0 包 → 冷却 30 分钟（`:3144-3150`）。

**内存保护**：实时事件缓冲上限 100000 条（`:2033-2036`），超出即丢弃最旧事件——只影响诊断细节，不影响 `.yrp` 本身。

---

## 8. 设备令牌 `wt_`

| 环节 | 实现 |
|---|---|
| 生成 | `wt_` + `secrets.token_urlsafe(32)`，碰撞重试最多 5 次（`bot/watch_tokens.py:18,140-152`） |
| 存储 | **只存 `sha256(token)`**；列表只显示 `token_hint`（前 7 + 后 4）（`:41-51`） |
| 默认有效期 | 720 小时 = 30 天；`remote.device_token_hours` 可覆盖；`<=0` → 10 年（`:19,128`） |
| 重发 | 同 worker 重发**先吊销旧令牌**（`issue` 的 `revoke_existing`，`:132-137`） |
| 吊销 | `revoke_worker / revoke_owner / revoke_id` 统一置 `revoked_at/revoked_by`（`:165-176`） |
| 校验 | 查 `sha256` + 未吊销 + 未过期（`:199-214`）；令牌绑定 worker 必须与请求 body 的 `worker` 一致（`watch_api.py:106-109`） |
| 谁签发 | **只在 QQ 进程**（`bot/watch_token_command.py`）；collector 只校验 |
| 明文 | 只在签发那一次回复里出现，之后无法取回 |

接口鉴权头：`Authorization: Bearer wt_...` 或 `X-Watch-Token`（`watch_api.py:84`）。

> 兼容总令牌 `remote.token` 仍可用（`hmac.compare_digest` 比对，`watch_api.py:85`），它不绑定 worker。生产上属于「后门钥匙」，只应留给服务端自测。

---

## 9. 上传与入库

### 9.1 上传接口

`POST /watch-api/upload?job=<id>&name=<file>`（`watch_api.py:205-257`）

| 校验 | 规则 | 失败码 |
|---|---|---|
| 文件名 | 只允许 `.yrp` / `.yrp.evidence.json`，≤200 字符，禁 `/` `\` | 400 |
| 大小 | `Content-Length` ≤ 4 MB（`MAX_UPLOAD`） | 413 |
| 归属 | 任务账本里 job 属于该令牌 | 403 `job_owner_mismatch` |
| 磁盘 | 剩余空间 < max(64MB, 2×body) | 507 |
| 重复 | 同目录同 `sha256` → 返回 `unchanged`，不新增文件 | 200 |

写入用「先写 `.part` 再 `os.replace`」（`:358-360`），避免半个文件被入库线程看到。同名不同内容 → ` (2)`、` (3)` 递增。

### 9.2 三层去重

1. **文件层**：同路径同 sha256（`watch_api.py:352`）；
2. **会话层**：`watch-upload-sessions.sqlite3.uploads` 主键 `(digest, job)`；
3. **入库层**：`replays` 表唯一键 `(digest, focus_player)`（`bot/store.py:466-471`），重复时删除多余物理文件（`bot/service.py:1376-1380`）。

### 9.3 入库写什么

| 表 | 关键字段 | 说明 |
|---|---|---|
| `replays` | `digest, focus_player, rel_path, players_json, ranks_json, recorded_at, saved_at` | 一场录像 × 一个焦点玩家 = 一行 |
| `replay_sessions` | `replay_id, session_id, game_no` | 把 BO3 三局串成一场「场次」 |
| `subscriptions` 触发 | 见 07 §7 | 入库后遍历订阅决定是否推送 |

入库失败只记日志、**不自动重试**（`watch.py:3311-3312`）——这是有意的：坏文件重试只会反复占锁。

---

## 10. 配置项（与本章相关）

```jsonc
"watch": {
  "poll_seconds": 5,
  "max_concurrent": 25,          // 只影响 adaptive 上限，真实并发看 JoinGate
  "max_queued_rooms": 200,
  "join_after_min_seconds": 120, // 新开局等多久再进（随机区间）
  "join_after_max_seconds": 240,
  "join_max_room_age_seconds": 900,
  "max_join_concurrent": 8,
  "join_min_interval_seconds": 20,
  "max_joins_per_hour": 60,
  "local_watch": false           // 服务器不再自己进房（当前生产形态）
},
"remote": {
  "enabled": true,
  "bind_host": "127.0.0.1", "bind_port": 8791,
  "claim_wait_seconds": 3, "lease_seconds": 120, "job_ttl_seconds": 180,
  "single_ip_max": 7, "multi_ip_max": 6,
  "device_token_hours": 720
},
"share": { "bind_port": 8787, "link_hours": 5, "stats_link_hours": 2 }
```

> `share.bind_port` 在示例配置里是 8787，而文档记载线上是「nginx 8787 → share 8789」。**以线上 `config.json` 和 nginx 配置为准**（本地源无法确认，见 §12）。

---

## 11. 失败模式速查

| 现象 | 最可能原因 | 先看哪里 |
|---|---|---|
| 完全没有新录像 | 房间源断了 / 采集进程没起 / 没空闲客户端 | `capture-status.json`、`systemctl status ygo-collector` |
| 有候选但一直不派发 | 全部 worker 离线或都到并发上限 | `/statistics/devices`、`watch_jobs` 日志 |
| 进房成功但 0 包 | 账号被平台限流、或口令算错 | 「0 包」日志、`SILENT_STREAK` 计数 |
| 录像上传 403 | 令牌与 worker 不匹配 / job 已过期 | `watch_task_state` 归属表 |
| 上传 507 | 磁盘不足 | `df -h`，`data/replays` 体积 |
| 入库重复但文件还在 | 入库层去重删文件失败 | `service.py:1376-1380` 日志 |
| 看板「最近入库」不动 | `capture-status.json` 超 90 秒 / 真的没新录像 | 文件 mtime |

---

## 12. 核实记录（2026-11-15 逐条回查 `D:/pythons/qq-replay-bot`）

> 记号：✅ 原判断成立并补上证据 ｜ 🔧 原判断需要修正 ｜ ⏳ 仍需线上环境才能核

| # | 原问题 | 结论 | 依据 |
|---|---|---|---|
| 1 | 「单账号单房间」平台限制 | ✅ **不是代码约束**。全仓只有 `docs/REMOTE_WATCH.md:129` 提到 `blockedByMultipleRooms`，而它依赖的 `restrict_multi_room_spectator_replay` 开关在代码里**不存在**（grep 全仓 0 命中）。容量完全由客户端自报。 | `bot/watch_jobs.py:172`；grep |
| 2 | `linux_boot.py` 位置 | ✅ 仓库根目录没有此文件，唯一副本是 `deploy/linux_boot.py`（1649 B）。部署动作就是把它 `cp` 到 `/opt/ygobot/`，线上路径由启动命令 `/usr/bin/python3 /opt/ygobot/linux_boot.py <role>` 决定。线上副本内容无法 diff（无机器）。 | `ls`；`DEPLOY.md:62`；`ARCHITECTURE.md:31` |
| 3 | 8787 的 `/watch-api/` 反代 | 🔧 仓库其实**有** 8787 站点块：`deploy/nginx-ygobot-site.conf`（监听 8787、`limit_req zone=page/api`、`proxy_pass 127.0.0.1:8789`）+ `deploy/nginx-ygobot-proxy.conf`（被 include 的 snippets）。但里面**没有任何 `/watch-api/` 或 8791**——8791 只在 8443 的 `/query-api/` 下暴露。 | 两个 conf 全文 |
| 4 | `m3` 单写者骨架 | ✅ 未接线。`bot/m3_client.py:180` 会 `POST /m3/write`，但全仓**没有任何模块实例化或调用它**；`collector_service.py:5` 那句「其余进程改为 POST /m3/write」是计划语，不是现状。 | grep `m3_client`/`M3Client` |
| 5 | `max_concurrent=25` 的实际作用 | 🔧 原判断偏保守。日间 `limit = adaptive.value()`（即 `config.max_concurrent`，本地 `config.json:50` 为 **25**），只有 `night_mode` 与 `probation` 才 `min(gate.max_concurrent)`。`JoinGate` 管的是「并发进场数」，不等于「在房数」，所以 `len(active) >= 25` 这个 break **真会生效**。 | `watch.py:3166-3170, 3183-3184` |
| 6 | `focus` 空 → `unknown` 目录 | ✅ 机制存在：`_safe_part` 的 fallback 默认就是 `"unknown"`，`_folder_part` 只是把它限长到 40 字。本地 `data/replays/` 下**没有** `unknown/`（实测 15+ 子目录全是玩家名），说明本地从未触发；线上未核。 | `bot/watch_api.py:39-46, 327`；`ls data/replays` |

---

## 13. 相关文档

- [`../ARCHITECTURE.md`](../ARCHITECTURE.md)：端口、服务、数据流总图
- [`../../topics/WATCH_CAPACITY_20261105.md`](../../topics/WATCH_CAPACITY_20261105.md)：容量实测
- [`../../topics/WRAPUP_WATCH_TOP200_PRIORITY_20261112.md`](../../wrapup/WRAPUP_WATCH_TOP200_PRIORITY_20261112.md)：前 200 优先的决策过程
- [`../DEPLOY.md`](../DEPLOY.md)：改 `watch.py` 属「会中断录制」的改动
- [`../QQ_OBSERVATION_PERIOD_RULES.md`](../QQ_OBSERVATION_PERIOD_RULES.md)：重启纪律
