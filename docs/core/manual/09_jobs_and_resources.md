# 09 · 定时任务、缓存与资源边界

> 手册第 9 章 ｜ 更新 2026-11-15（机制）｜ 关联：[06 网站](06_web.md) §4–§5、[02 解析](02_analysis_facts.md) §2
> **当前定时器/缓存/版本以 [`../CURRENT_STATE.md`](../CURRENT_STATE.md) 为准**；本章只讲让路机制与资源边界，不重复维护完整 timer 列表。
>
> **一句话**：这台机器只有 2 vCPU / 1.7GB，所有「后台自动跑的东西」都必须能**自己让路**。
> 本章列清楚：谁在什么时候跑、占多少、内存不够时谁先停。

---

## 1. 服务与端口（先对一遍）

| unit / 容器 | 监听 | 启动 | 重启影响 |
|---|---|---|---|
| `ygo-collector` | 8787（share）/ 8791（watch-api） | `linux_boot.py collector` | **中断录制** |
| `ygo-web` | `127.0.0.1:8788` | `-m bot.statistics_server` | 清空进程内缓存；不中断录制 |
| `ygo-qq` | 无 | `linux_boot.py qq` | 观察期内谨慎 |
| `ygo-replay-api` | `127.0.0.1:8792` | `-m bot.replay_api` | 不影响录制 |
| NapCat（Docker） | `127.0.0.1:3001` / `6099` | 容器 | 掉线需扫码 |
| nginx | `0.0.0.0:8787` | — | `reload` 即可 |

> `share.bind_port` 在示例配置是 8787，文档记线上「nginx 8787 → share 8789」。**以线上为准**（见 06 §10）。

---

## 2. 定时任务全表

| 任务 | 频率 | 做什么 | 备注 |
|---|---|---|---|
| `ygo-health-heartbeat.timer` | 定时 | 心跳检查 | `deploy/HEALTHCHECK.md` |
| `ygo-health-resources.timer` | 定时 | 资源检查（内存/磁盘/负载） | 同上 |
| `ygo-memory-relief.timer` | **每分钟** | 内存缓解：`MemAvailable` 连续 3 次 <250MB 才 `systemctl restart ygo-web`（冷却 1800s） | `tools/memory_relief.py`；不是 drop_caches |
| `ygo-memory-sample.timer` | **每分钟** | 内存/PSI 采样，落日志 | 事后定位用 |
| `ygo-rank-refresh.timer` | 每小时（`OnCalendar=hourly`，随机延迟 120s） | 回填名次缓存（`backfill_rank_cache.py --max-age-hours 20`） | 描述写「every 6 hours」，实际 hourly + 20h 新鲜度门 |
| `query-precompute.timer` | 每日 05:30 | 构筑查询缓存预计算（`--limit 60`） | `MemoryMax=300M` |
| `ygobot.cron` | 每日 04:15 | 备份 gzip（约 94MB，保留 3 天） | **仅本地，无异地** |
| `side-inference.timer` | **线上存在，仓库无 unit** | Side 批量推断（oneshot，带内存门槛） | 依据是 `bot/statistics_server.py:151-154` 的注释；频率不可核 |

### 2.1 为什么 rank-refresh 是 hourly 而不是 6 小时

榜单每 6 小时才变一次，但缓存可能缺人（新进榜、名次缺失）。hourly 跑一次、只补「超过 20 小时未更新」的人，既跟上变化又不重复打外部接口。

---

## 3. 进程内常驻线程

| 线程 | 频率 | 干什么 | 内存/超时 |
|---|---|---|---|
| `_roster_keepwarm` | 60s | 保活排名缓存 | 可让位 |
| `QueryRefresh` | 常驻 | 磁盘 last-success 刷新 | 队列 8 |
| `draw-analysis` | 每 2/5 秒 | 录像重放 | 250MB 门、单条 40s |
| `side_runner` | 独立进程/timer | Side 批量推断 | 单实例锁 |

---

## 4. 缓存的三个数字

| 层 | 容量 | 过期语义 |
|---|---|---|
| 进程内查询缓存 | 32 条 / 8MB | ttl 10–30s |
| 磁盘 last-success | 256 key / 64MB | fresh 30s / stale 30min |
| 构筑图缓存（QQ） | 32 份 / 64MB | 按 key（卡图 mtime） |
| 饼图 PNG | 按 key | 图补上后自动重画 |
| `card-metrics` | 32 条 / 12MB | 600s |

**共同点**：都不是「数据有效期」，只是「算过就不重复算」。真正的有效期是 `stat_games.expires_at`（14 天）。

---

## 5. 预计算与守卫

| 产物 | 频率 | 跳过条件 |
|---|---|---|
| roster | 定时/请求触发 | 内存 < 300MB / IO some ≥ 50 / load1 > 3.5 |
| card-report 200/200 | `--heavy-interval 2700` | 同上 |
| matrix 200/200 | `--matrix-interval 1800` | 同上 |
| 构筑缓存 | 每日 05:30 | `MemoryMax=300M` + 数量上限 |
| 饼图 | roster 刷新后 | 图不可用签名变化 |

**守卫的意义**：预计算是「锦上添花」，不能因为它把正在服务的查询挤死。所以守卫失败直接跳过这一轮，不重试、不告警刷屏。

---

## 6. 资源红线（别踩）

| 水位 | 禁止/停止 |
|---|---|
| `available < 300MB` | 不做预计算、预热 |
| `available < 250MB` | 暂停 draw-analysis |
| `available < 200MB` | 不做非必要备份、全库校验、并发重启 |
| `available < 150MB` | **不重启 collector** |
| 磁盘可用 < 2GB | 停止新备份/部署 |

**绝对禁止**：

- 删 `bot.sqlite3` / `-wal` / `-shm` 来「解锁」；
- `VACUUM`；
- 热复制正在写的库；
- 对 545MB 备份跑 `integrity_check`；
- 在业务高峰跑全库查询。

这些不是建议，是事故换来的（见 [`../../incident/`](../../incident/README.md)）。

---

## 7. 内存不够时，谁先让路

优先级从高到低（高 = 先保）：

```
1. 采集（正在录的对局）
2. QQ 消息收发（轻，但用户体验直接）
3. 网站查询（用户可见）
4. 预计算 / 预热
5. 录像重放（draw-analysis）
6. Side 批量推断
7. 备份 / 校验
```

实现方式不是调度器，而是**各自的守卫**：

| 组件 | 让路方式 |
|---|---|
| draw-analysis | `MemoryGate` 250/300MB 暂停/恢复 |
| 预计算脚本 | 300MB + PSI + load 三重门 |
| side_runner | 内存门槛 + 单实例锁 |
| QueryRefresh | 队列 8、失败冷却、后台线程低优先级 |
| 备份 | cron 固定 04:15（低峰），无自动重试 |

---

## 8. 性能基线（2026-11 观测，非承诺）

| 场景 | 数值 |
|---|---|
| 热态页面 HTML | 3ms |
| 常用 API | 4–50ms |
| 排名 `roster`（预计算） | 5–45ms（冷查 4–9 秒） |
| 矩阵 200/200（预计算） | 24–44ms（冷算 59 秒） |
| 录像首查 | 1.85 秒（曾 19–20 秒） |
| 卡片统计首查 | 3.8 秒 |
| 冷条件未预热 | 约 6 秒，可能先 503 + `Retry-After: 5s` |
| `side-analysis` | 约 12 秒 |
| `recordings` 冷查 | 约 26 秒 |
| 录像解析（单条） | 几十秒（受任务复杂度影响） |

**怎么读这张表**：数字会随数据量增长而变差；它只用来判断「现在是不是异常」，不是 SLA。
最新观测看 [`../../topics/WEB_PERF_PHASES_20261114.md`](../../topics/WEB_PERF_PHASES_20261114.md) 与 [`../CURRENT_STATE.md`](../CURRENT_STATE.md)。

---

## 9. 观测与日志

| 文件 | 内容 | 用途 |
|---|---|---|
| `data/logs/statistics-query-timings.jsonl` | 每次查询耗时 | 找慢接口 |
| `data/logs/web-access.jsonl` | 访问日志 | 谁在打什么 |
| `data/capture-status.json` | 采集状态 | 看板/排障（90 秒有效） |
| `data/prewarm-state.json` | 预热轮转位置 | 判断预计算是否在跑 |
| `data/qq-status.json` | QQ 在线态 | 看门狗判定 |
| `data/qq-paused.json` | 暂停标记 | 出现即所有命令不可用 |
| `data/logs/backup.log` | 备份结果 | 每日 04:15 |

`tools/web_latency_report.py` 会把上述日志整理成报告，并做**自动诊断**（2026-11-15 上线）：按成功任务的同条配对排序资格、身份、排队证据，提示嵌套耗时不可相加、样本时效、详情下载缺口。它**不自动宣称根因**。

---

## 10. 常见运维动作与代价

| 动作 | 代价 | 什么时候做 |
|---|---|---|
| 重启 `ygo-web` | 清进程内缓存；预热重来 | 改统计代码后 |
| 重启 `ygo-collector` | **中断正在录的对局** | 改采集代码后，且避开录制 |
| 重启 `ygo-qq` | 观察期风险；短暂不回消息 | 改 QQ 代码后，需用户同意 |
| 删 sidecar 重解析 | 单条几十秒 + 内存 | 确认该录像值得重试 |
| 重建 roster | 几秒到几十秒 CPU | 饼图/排名不刷新时 |
| 跑全量命名重算 | 36,333 副 / 峰值 144MB | 改阈值/等价表后，需要授权 |
| 手动备份 | 94MB + IO | 部署前 |

---

## 11. 核实记录（2026-11-15 逐条回查）

> 记号：✅ 成立并补证据 ｜ 🔧 需修正 ｜ ⏳ 仍需线上

| # | 原问题 | 结论 | 依据 |
|---|---|---|---|
| 1 | `side-inference.timer` 是否存在于线上 | ⏳ 仓库 `deploy/` 无该 unit，但 `statistics_server.py` 启动注释明确「同一批次由 side-inference.timer（独立 oneshot，带内存门槛）继续执行」→ 线上存在。频率与 unit 内容仍不可核。 | `bot/statistics_server.py:151-154` |
| 2 | `statistics_prewarm` 是否被生产调用 | ✅ 没有。全仓只被 tests 引用；`statistics_server.main()` 只起 `_warm` 与 `_roster_keepwarm` 两个线程。 | `bot/statistics_server.py:143-158` |
| 3 | `memory-relief` 的具体动作 | ✅ 读实：`MemAvailable` **连续 3 次**低于 **250MB** 才动作，动作是 `systemctl restart ygo-web`，冷却 1800 秒；读不到 `/proc/meminfo` 就既不累计也不触发。 | `tools/memory_relief.py:22-24, 44-60, 76` |
| 4 | rank-refresh 与 hourly 的配合 | ✅ 语义读实：`rank-scope-index.json` 的 `saved_at` 超过 `--max-age-hours 20` → **整轮重查**，否则只补「还没有名次」的玩家。每次补多少人取决于库，未统计。 | `tools/backfill_rank_cache.py:1-10`；`deploy/ygo-rank-refresh.service` |
| 5 | `download` 限速常量 | ✅ 见 [08 §8](08_replay_library.md)：200 KiB/s、burst 256 KiB、并发 4。 | `bot/replay_api.py:44-47` |

---

## 12. 相关文档

- [`../OPERATIONS.md`](../OPERATIONS.md)：日常体检、备份恢复、故障处置
- [`../DEPLOY.md`](../DEPLOY.md)：部署六步与文件→服务映射
- [`../../topics/ALERTING_AND_WAL_20261106.md`](../../topics/ALERTING_AND_WAL_20261106.md)：告警与 WAL
- [`../../incident/`](../../incident/README.md)：2026-11-03 内存耗尽复盘
- [`../KNOWN_ISSUES.md`](../KNOWN_ISSUES.md)：当前 P1 三条
