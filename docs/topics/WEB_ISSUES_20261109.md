# 网页问题清单（2026-11-09，只读排查，未改代码）

> 用途：周末批量修复的输入。所有数字来自线上日志与只读探针；标“早前”的是 11-07/11-08 的测量，需修复前复测。

## 0. 已解决（对照基线）

| 项 | 现状 |
|---|---|
| `roster` | 独立进程预计算，页面 5–30 ms |
| `card-report` 默认 100/100、200/200 | 预计算，25–45 ms；200/200 每 45 分钟刷新 |
| `matrix` 默认 200/200 | 预计算，25–45 ms；关 series 标注后实时 3.6–4.1 s |
| `build`（有有效预计算） | 20–35 ms；无有效文件的玩家回落实时 0.3–5 s |
| side 推断 | 缓存 SQLite，峰值 668 MB → 129–146 MB；web 内循环已移除 |
| web 内存 | 10:04 修复后 `memory-relief` 重启 **0 次**（此前 6 次，141–240 MB 触发） |

## 1. 仍然慢 / 会失败的接口（今日实测）

| # | 接口 | 今日请求 | 实测耗时 | 失败 | 根因/说明 |
|---|---|---:|---:|---:|---|
| 1 | `side-analysis`（构筑页 Side） | 31 | **12.1 s** | 2 | 每次按玩家/构筑重算；QueryRefresh TTL 30 s，首次仍 12 s |
| 2 | `pt-history`（玩家历史图） | 25 | **4.95 s** | **6（24%）** | 不在锁豁免名单：重计算时等 8 s 全局锁 → 503 |
| 3 | `side-recent`（最近 5 场 Side） | 25 | 3.34 s | 1 | 与 side-analysis 同源，重复计算 |
| 4 | `recordings`（录像筛选） | 2 | **25.9 s** | 2 | 全量视角过滤；QueryRefresh 只等 1 s → 首次基本必 503 |
| 5 | `card-report` 自定义筛选 | 4 | **15.8 s** | 1 | 预计算只覆盖默认参数；带 code/deck/metric 走实时 |
| 6 | `deck-pie.png`（饼图成图） | 7 | 3.06 s | 1 | 每次请求重新渲染 PNG；不在锁豁免名单 |
| 7 | `build`（无有效预计算） | 66 | 0.8 s（长尾 5 s） | 2 | 玩家有新录像后预计算文件失效；每日只补一次 |
| 8 | `deck-naming/groups` | 9 | 25.5 s（早前） | 0 | 60 s 缓存，首次计算重；今日命中缓存故无失败 |
| 9 | `groups`（分组页） | 4 | 36 s（早前） | 0 | 无缓存、不在豁免名单 |
| 10 | `player-search` | 1 | 41 s（早前，N+1） | 0 | 对每个命中玩家跑一次 population |
| 11 | `matrix-cell` | 1 | 8.2 s 后 503 | 1 | 排在 matrix 计算后面，等锁超时 |
| 12 | `build-detail` | 60 | 0.92 s | 2×403 | 速度可接受；403 是 owner cookie 过期（5 h），不是性能 |

## 2. 结构性问题（比单个接口更值得批量处理）

1. **8 秒全局锁 + 未豁免接口**：`pt-history`、`deck-pie.png`、`deck-naming`、`groups`、`player-search`、`matrix-cell`、`sample`、`investment`、`build-detail` 等不在 `CACHED_API_PATHS`，重计算期间先等 8 s 再 503。今日 `pt-history` 6 次失败、`matrix-cell`/`deck-pie` 各 1 次都属此类。
2. **单 refresh worker**：roster/card-report/matrix/recordings 串行；用户请求排在长任务后（build 4 s 等待）。今日 build 66 次 2 失败。
3. **观测缺口**：`web-access.jsonl` 没有耗时字段；`statistics-query-timings.jsonl` 只覆盖 5 类（roster/card-report/matrix/recordings/deck-detail）。今天 `side-analysis`、`pt-history`、`deck-pie`、`build-detail`、`groups` 的耗时都是手工探针测的，长期无法排名。
4. **预计算新鲜度**：卡片统计 39% 轮次被守卫跳过（memory_low 32 / io 7 / load 2）；matrix 每 30 分钟刷新、TTL 30 分钟，边界有几分钟回落实时；构筑预计算每天只补一次，活跃玩家基本命中不到。
5. **重启频率**：今日 `ygo-web` 启动 **24 次**（6 次内存触发 + 18 次人工部署）。每次重启清空进程内缓存，首个请求变慢。
6. **side 批次进度**：SQLite 版每轮 300 s，1088 considered / 942 cached / 139 no-side / **7 新写入**；entries 6,836。追平历史需要很多轮。
7. **WAL**：稳定在 128 MB（autocheckpoint 生效），但库 1 GB；仍建议观察长读事务。

## 3. 周末修复建议（按性价比）

| 优先级 | 事项 | 预期 | 工作量 |
|---|---|---|---|
| P0 | 访问日志加 `elapsed_ms`（route 前后计时），加一个按 p50/p95/503 排行的脚本 | 之后所有接口可被数据驱动地排序 | 0.5 h |
| P1 | `pt-history`、`deck-pie.png` 加入锁豁免 + 60 s 缓存；`side-analysis`/`side-recent` 按 `(player,digest,scope)` 缓存 120 s | 12 s→秒级，消掉 6 次 503 | 2–3 h |
| P1 | 构筑预计算改为 15 分钟、只跑前 20–30 名（或 stale-while-revalidate） | 活跃玩家的 build 不再回落实时 | 1–2 h |
| P2 | `recordings` 默认参数预计算（照 matrix 模式） | 26 s→毫秒；但今日仅 2 次访问，收益看使用频率 | 2 h |
| P2 | `deck-naming/groups`、`groups`、`player-search` 加缓存/结果上限 | 消掉 25–41 s 的尖峰 | 2–3 h |
| P3 | `matrix` 刷新降到 15 分钟（消除 TTL 边界回落）；`inherit` 短 TTL 缓存 | 边界体验一致；200/200 再省 5 s | 2 h |

## 4. 复现/测量脚本

- 常驻观察：`ygobot-card-precompute-watch.service`（`data/observation/`，24h 滚动窗口；今晚 22:32 出第 1 份报告）。
- 只读探针：`/tmp/probe_matrix.py`、`/tmp/probe_rest.py`、`/tmp/verify_matrix_deploy.py`、`/tmp/verify_card_precompute.py`、`/tmp/kinds.py`、`/tmp/api_today.py`、`/tmp/access_today.py`、`/tmp/restarts.py`。
- 阶段剖析：`/tmp/srv_matrix_profile.py`、`/tmp/srv_roster_profile.py`、`/tmp/srv_profile.py`。

## 5. 备注

- 所有测量均为只读，未修改任何线上文件。
- 今日 `web-errors.log` 为空（0 个 Traceback）；403 主要是 owner cookie 5 小时过期，非性能问题。
