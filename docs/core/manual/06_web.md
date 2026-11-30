# 06 · 统计网站：路由、页面、缓存与权限

> 手册第 6 章 ｜ 更新 2026-11-15 ｜ 上游：[05 统计口径](05_statistics.md) ｜ 下游：[08 录像库](08_replay_library.md)、[09 资源](09_jobs_and_resources.md)
>
> **一句话**：`ygo-web` 是一个只读进程，把事实表算成页面和 JSON；所有慢查询都走「缓存 + 预计算 + 全局锁」三件套。
>
> 这一章按「**一个请求进来会发生什么**」的顺序写：先路由，再页面，再缓存，再权限，最后卡图。

---

## 1. 进程模型

| 项 | 值 |
|---|---|
| 启动 | `python3 -m bot.statistics_server --root /opt/ygobot --port 8788`（`deploy/ygo-web.service`） |
| 监听 | **仅 127.0.0.1:8788** |
| 角色 | 只读统计；不观战、不发 QQ、不建表（文件头注释） |
| 前置检查 | `data/bot.sqlite3` 不存在直接抛 `statistics_database_missing`（`:125`） |
| 附带组件 | `DeviceDashboard`、`ShareApp`（只读 store） |

### 1.1 进程里的线程

| 线程/任务 | 频率 | 作用 | 出处 |
|---|---|---|---|
| `_warm` | 启动 5 秒后一次 | 预热 roster | `:144-147` |
| `_roster_keepwarm` | 每 60 秒 | 保活排名缓存，可让位 | `:148-157` |
| `QueryRefresh`（`statistics-refresh`） | 常驻 | 磁盘 last-success 缓存的后台刷新 | `bot/statistics_refresh.py:23` |
| `draw-analysis` | 常驻 | 录像重放（见 02） | `draw_analysis_worker.py:143-175` |

**Side 推断已移出 web 进程**（`:158-160` 注释），改由独立 timer 跑。所以 web 重启不会中断 Side 批次。

---

## 2. 路由总表

`statistics_server.make_handler` → `do_GET`（`:78`）：`/health` 直出 JSON；`/statistics*` 交 `portal.route`；其余 404。
`do_POST`：强制 `close_connection`，body 0 < len ≤ 64KB（`:101-103`）。

`StatisticsPortal.route`（`:124-138`）：

1. 非缓存类 `api/*` 先抢**全局计算锁** `_query_compute_lock`（超时 8 秒）；
2. `CACHED_API_PATHS`（`:77-80`）自带缓存门，不排队；
3. `_route`（`:140-796`）先做本机校验，再分派。

### 2.1 页面

| 路径 | 内容 | 备注 |
|---|---|---|
| `/statistics` | 玩家排名 + 卡组分布饼图 | 默认页 |
| `/statistics/build?player=` | 构筑详情、对局、YDK、Side 面板 | Side 默认「最近 5 场」 |
| `/statistics/cards-report` | 卡片统计（投入率/胜率/组合） | 数据量大 |
| `/statistics/cards-extra` | 额外卡统计 | 筛选多 |
| `/statistics/matrix` | 卡组胜率矩阵 | 默认 200/200 |
| `/statistics/recordings` | 录像筛选 + 打包 | 冷查慢 |
| `/statistics/deck-naming` | 命名与组合编辑 | **唯一写页面** |
| `/statistics/devices` | 设备看板 | 管理员 |
| `/statistics/investment` / `/groups` | 投入率专题 / 组合列表 | 辅助页 |
| `/statistics/small-world` | 小世界路径计算 | 纯前端算，见 08 §5 |
| `/statistics/decks` | 302 → `/statistics` | 兼容旧链接 |
| `/statistics/card-table` | 303 → `cards-report` | 兼容旧链接 |

### 2.2 JSON API（名称 → 关键参数 → 缓存 key）

| API | 参数 | 缓存 |
|---|---|---|
| `api/roster` | — | 预计算 900s → 否则 `('roster',)` ttl 300 |
| `api/build` | `player` | `('deck-detail', player)` ttl 300 |
| `api/build-detail` | `player, digest, scope` | 预计算构筑 |
| `api/build-ydk` | 同上 + `inferred` | 返回 YDK 文本 |
| `api/player-search` | `q` ≤128 | 无缓存（见 §9 已知问题） |
| `api/recordings` | 全部筛选串 | `('recordings', query)` ttl 30 |
| `api/card-report` | metric/threshold/range/phase… | 预计算 `card-report-<own>-<opp>.json` 3600s → 否则 `('card-report', query)` |
| `api/cards-extra` / `api/card-combo` / `api/card-table` / `api/card-options` | 筛选串 | 各自 key；options 走 QueryRefresh 600s |
| `api/matrix` | row/column/first/samples/ranges | 预计算 `matrix-200-200.json` 1800s → 否则 ttl 30 |
| `api/matrix-cell` | row/column/threshold≥10 | `('matrix-cell', query)` |
| `api/side-analysis` | mode/player/deck/opponent/algorithm/first/digest | ttl 30 |
| `api/side-recent` | player/digest/top 1–12/recent 1–10 | ttl 30 |
| `api/card-metrics` | code/partition/first/basis/matchups | 进程内 600s，32 条/12MB |
| `api/card-info` / `api/card-search` | code / q | 无 |
| `api/groups`（含 `candidates=1`） | q ≤128 | 600s / 10s |
| `api/deck-naming` / `.../groups` | q/limit/offset | 60s（key 含 `series-naming.json` 的 mtime+size） |
| `api/pt-history` / `player-history` / `pt-chart` | player | JSON / PNG |
| `api/devices` | `before_id` | 无 |
| `api/small-world-cards` | — | 非阻塞锁，忙时 429 + Retry-After 2 |
| `api/query-*` | 需 `X-Query-Internal: 1` | 30s/300s |

### 2.3 二进制与下载

| 路径 | 返回 | 缓存 |
|---|---|---|
| `api/deck-pie.png` | PNG 饼图 | `private,max-age=60` |
| `api/card-image/<code>` | 原图 / **302 到 CDN** | `public,max-age=86400` |
| `api/card-thumb/<code>` | WebP 缩略图 / **302** | `private,max-age=86400` |
| `api/recordings-zip` | ZIP（带 `X-Replay-Count` / `X-View-Count`） | no-store |
| `api/recording-zip` | 单场 ZIP | no-store |
| `api/sample/<digest>` | `.yrp` 附件 | no-store |

---

## 3. 四个主要页面的数据逻辑

### 3.1 排名页 `/statistics`

前端 `statistics_portal.html` 统一用 `api()` 包 `fetch(..., {cache:'no-store'})`，首屏请求 `roster`。

后端 `statistics_dashboard.query`（`:167`）：

1. `population()`（`:41`）→ `top100.eligible_views` 取有效视角；
2. `latest_views` 取每人最新构筑；
3. `identity_metadata` 标 `observation_kind`（`:58`），缺名次时 `resolve_ranks` 本地补（1 小时缓存）；
4. 返回 `deck_distribution`、`deck_pie` / `deck_single`（`deck_pie.from_data_dir` / `single_from_data_dir`）、`data_quality`。

饼图是 **JSON 环层数据，前端画 SVG**（不是后端出图）；代表卡来自 `deck_images`（按卡组名缓存 30 分钟，落 `cache/deck-images.json`）。

### 3.2 构筑页 `/statistics/build`

| 前端请求 | 后端 | 说明 |
|---|---|---|
| `build-detail?player&scope[&digest]` | `statistics_build_detail.query` | 加卡名与推测 Side |
| `side-recent?player&top=6&recent=5` | `statistics_side_recent.query` | 默认 6 副 × 最近 5 场 |
| `side-analysis` | `statistics_side_analysis` | `algorithm` 默认 1，`first=all` |
| `card-info` | 卡名/卡图 | 单卡补全 |
| `build-ydk?...&inferred=1` | `statistics_build_detail.ydk` | 冲突时回退「仅原始 Side」 |

YDK 生成（`:415-437`）：`#main / #extra / !side`；`include_inferred` 时 Side 取「直接 Side 与推断 Side 的逐卡最大张数」，合计 > 15 抛 `side_candidates_exceed_limit`。

### 3.3 卡片统计 `/statistics/cards-report`

前端默认参数（`statistics_cards_report.js:710-716`）：`metric=opening`、`self_range=200`、`opponent_range=200`、`threshold=1`、四个 phase 全选。
请求带**指数退避重试**（`fetchReport` `:615`），最多 30 秒级。

后端 `card-report`：命中预计算直接回文件（响应头 `X-Statistics-State: precomputed`），否则进全局锁算。

### 3.4 矩阵 `/statistics/matrix`

前端 `matrix?first&samples=0&self_range&opponent_range`，默认前 200 / 前 200；点格子再发 `matrix-cell?...&threshold=10`。
后端见 [05 §4](05_statistics.md)。

### 3.5 录像筛选 `/statistics/recordings`

默认参数：`self_range=100`、`opponent_range=all`、四个 phase 全选。
前端会校验 `recording_filters_version===4`、`card_filters_version===3`——版本不匹配说明后端与前端不同步，页面会提示刷新。

ZIP 下载走 `recordings-zip`，前端从响应头读 `X-Replay-Count` / `X-View-Count` 显示「打包了几局/几个视角」。

---

## 4. 缓存：两层，语义不同

### 4.1 进程内缓存

`_cached_query_reply_locked`（`:1103`）：key + 版本戳 + ttl；上限 **32 条 / 8MB**（`QUERY_CACHE_MAX_BYTES`，`:1135-1141`）。

### 4.2 磁盘 last-success（`bot/statistics_refresh.py`）

| 项 | 值 |
|---|---|
| fresh | ttl 内且版本戳一致（通常 10–30 秒） |
| stale | 超过 ttl 但 ≤ `MAX_AGE=1800`（30 分钟）：**先回旧值，后台刷新** |
| 过期 | 超 30 分钟不再返回旧值 |
| 容量 | 256 key / 64MB，失败冷却 30 秒，队列 maxsize 8 |
| 落盘 | `data/query-cache/last-success/<sha256(key)>.json`，0600 |
| 标注 | 响应体 `_query_refresh={state,saved_at,refreshing}` + 头 `X-Statistics-State` / `X-Statistics-Saved-At` |

前端 `statistics_refresh.js` 对 roster / recordings / card-report / matrix / cards-extra 做指数退避重试（3s → 30s，上限 600s）。

### 4.3 版本戳（key 的一部分）

`statistics_roster_version.snapshot_version`：库 + `-wal` + `first-game-confirmations.sqlite3` + `watch-upload-sessions.sqlite3` + 四个配置文件（`config.json`、`series-naming.json`、`card-series-reference.json`、`card-equivalence.json`）的 `(mtime_ns, ctime_ns, size)`。

**含义**：改配置、卡片库、等价表 → 版本戳变 → 缓存自动失效。忘了清缓存也不会拿到旧口径。

---

## 5. 预计算：谁在后台算

| 产物 | 生成者 | 有效期 | 消费方 |
|---|---|---|---|
| `cache/roster.json` | `tools/roster_precompute.py` | 900s | `_precomputed_roster` |
| `cache/card-report-100-100.json` / `-200-200.json` | `tools/precompute_card_report.py` | 3600s | `_precomputed_card_report` |
| `cache/matrix-200-200.json` | 同上（独立间隔） | 1800s | `_precomputed_matrix` |
| 构筑查询缓存 | `tools/precompute_query_cache.py`（每日 05:30） | 按数据新鲜度 | `_precomputed_build` |
| `cache/deck-pie/latest.png` / `latest-pie.png` / `latest-legend.png` | `statistics_pie_image.render_from_roster` | key 含图像可用性签名 | 网页 + QQ |

**跳过守卫**（预计算脚本 `:29-31,58-70`）：

- `MemAvailable < 300MB`
- `/proc/pressure/io` 的 `some avg10 ≥ 50`
- `load1 > 3.5`

宁可这轮不算，也不要把机器压死——这是 2 核机器的生存策略。

`statistics_prewarm.warm_step`（`:203`）是另一套「轮转预热」：每轮 1 个 key、4 轮转，门槛 `recordings 550 / card-report 650 / matrix 650 MB`，状态写 `data/prewarm-state.json`。
**注意：本地源里未找到生产调用方**（仅 tests 引用），线上是否启用未确认。

---

## 6. 权限：三种链接、一个写接口

### 6.1 三种 token

| 类型 | 生成 | 有效期 | 能做什么 |
|---|---|---|---|
| **owner 会话** | `/statistics/access/<key>` | 5 小时（`SESSION_SECONDS`） | 8788 全功能 |
| **统计链接** `/stats/<token>` | QQ `统计` | 默认 2 小时（`stats_link_hours`，0=长期） | 看所有统计页；**不能换 owner cookie** |
| **分享链接** `/s/<token>` | QQ `录像` / `构筑` | 最长 5 小时（`link_hours`） | 单个玩家的构筑/录像、ZIP |

### 6.2 owner 会话

- secret：`data/statistics-owner.key`，不存在则原子创建（`:83-91`）；必须是 43 字符 `[A-Za-z0-9_-]`。
- cookie：`qqstats_owner = "<expires>.<hmac_sha256(secret, expires)>"`，`HttpOnly; SameSite=Strict; Max-Age=18000`（`:113-122,149-155`）。
- `next` 只允许 `/statistics/deck-naming`、`/statistics/devices`，其余回 `/statistics`（防开放重定向）。

### 6.3 `/stats/<token>` 代理

`statistics_proxy._check_link`（`:59-72`）：不存在 404、吊销 410、过期 410。
`BLOCKED=("/statistics/access",)` → 403：**分享链接永远换不到 owner cookie**。
代理时以本机身份注入 600 秒短期会话（`:95`）。

### 6.4 写接口（唯一）

`StatisticsPortal.post`（`:1151-1187`）五重校验：

1. 路径仅 `/statistics/api/deck-naming/groups`；旧 `/statistics/api/deck-naming` 直接 **410**；
2. 本机回环 + Host ∈ {127.0.0.1, localhost, ::1} + 无 `Forwarded` / `X-Forwarded-*`；
3. owner cookie；
4. `X-Deck-Naming: 1`；
5. `Origin == http://<Host>`。

body ≤ 16KB（groups）/ 4KB，必须 JSON dict。错误码：404 组不存在、400 参数、409 库忙、500 配置写失败。

### 6.5 安全响应头

统一 CSP `default-src 'none'`，`img-src` 仅允许本站与 momobako/cdntx（`:1189-1194`）。

---

## 7. 卡图链路

`/statistics/card-image/<code>` → `statistics_local_cards.picture`：

1. 去 `<...>` 尖括号（`:140`）；在 `ygopro/pics/` 按「本体号、±100000000/101000000 变体」试 `.jpg/.png/.webp`，要求路径在 `pics` 下且 ≤ 8MB；
2. 再查 `data/card-images/` 本地缓存；
3. 都没有 → **当前请求 302 到 CDN**，同时后台下载落盘（不阻塞本次）：
   - 有 image-id 映射 → `cdntx.moecube.com/ygopro-super-pre/data/pics/<id>.jpg`
   - `>= 1e8` → super-pre 原号
   - 否则 → `cdn.233.momobako.com/ygopro/pics/<code>.jpg`

缩略图 `/statistics/card-thumb/<code>`：先 `data/card-thumbs/`（WebP，120×165），无则用本地原图离线缩，再没有 → 302 到 `.../pics/<code>.jpg!thumb2`。

**绝不预取整副原图**——3M 带宽经不起。这是性能红线之一。

---

## 8. 降级与错误

| 情形 | 响应 |
|---|---|
| 计算繁忙（抢不到锁 / 队列满） | **503 + `Retry-After: 3`**，body `{error, code:'query_busy'}` |
| 缓存冷启动等待超时 | **503 + `Retry-After: 5`** |
| 上游 gateway 不可用 | 503 + `Retry-After: 3` |
| SQLite 异常 | 503（只读 URI `?mode=ro`，timeout 3/5 秒） |
| 小世界数据忙 | 429 + `Retry-After: 2` |
| ZIP 失败 | 中文提示映射（`:239-248`） |

**看到 503 不要立刻判定故障**：先看 `Retry-After`，再看 `X-Statistics-State` 是不是 `refreshing`。

---

## 9. 已知问题

| 问题 | 现状 | 相关 |
|---|---|---|
| 玩家搜索「假空结果」 | 前端本地过滤 + 无 pending 提示，`player-search` 实测 2.5–16 秒 | [`PLAYER_SEARCH_EMPTY_20261115.md`](../../topics/PLAYER_SEARCH_EMPTY_20261115.md) |
| 录像筛选冷查慢 | 约 26 秒 | [`WEB_ISSUES_20261109.md`](../../topics/WEB_ISSUES_20261109.md) |
| `side-analysis` 慢 | 约 12 秒 | 同上 |
| 长期统计链接 + 公开编辑 | 拿到链接的人永久能改卡组名（`stats_link_hours=0` 时） | 权限设计取舍 |
| 静态文件缓存 | `max-age=3600`，改完要 Ctrl+F5 | [`WEB_CHECKLIST.md`](../WEB_CHECKLIST.md) |

---

## 10. 核实记录（2026-11-15 逐条回查）

> 记号：✅ 成立并补证据 ｜ 🔧 需修正 ｜ ⏳ 仍需线上

| # | 原问题 | 结论 | 依据 |
|---|---|---|---|
| 1 | `share.bind_port` 到底 8787 还是 8789 | ✅ **已锁死**：仓库模板 `deploy/nginx-ygobot-site.conf` 监听 **8787**，并把 `/stats`、`/s`、`/health`、`/` 全部 `proxy_pass 127.0.0.1:8789`（`nginx-ygobot-proxy.conf`）。所以线上 share 必须监听 **8789**；`config.example.json` 的 8787 只是本地默认值，照抄会和 nginx 打架（自己代理自己）。 | 两个 nginx 模板全文 |
| 2 | `statistics_prewarm` 是否线上启用 | ✅ **无生产调用方**：全仓只有 `tests/test_build_prewarm.py` 引用；`statistics_server.main()` 起的线程只有 `_warm`（5 秒后预热 roster）与 `_roster_keepwarm`（60 秒一次），没有轮转预热。 | `bot/statistics_server.py:143-158` |
| 3 | `share.py:417` 的 `public()` 调用 | 🔧 精确化：`StatisticsPortal` 确实没有 `public()`，但远程模式的 portal 是 `StatisticsGateway`，它有 `public()` 且 `remote_only=True`。因此只有「`YGO_STATISTICS_REMOTE_ONLY=1` + portal 仍是进程内实例」这一组合才会 `AttributeError`，正常远程部署不会。 | `bot/share.py:413`；`bot/statistics_gateway.py:17, 68` |
| 4 | `card-metrics` 的 `full_request` | ✅ 读实：`full=1` **或** UA 不含 `Python-urllib` → 全量；截断上限 `CARD_SAMPLES_LIMIT=200`。注意判定方向——浏览器拿到的是全量，脚本才被截。 | `bot/statistics_portal.py:21, 518-519, 536-538` |
| 5 | `side-recent` 的 `opponent_range` | 🔧 同 [04 §9](04_side.md)：由 query 参数决定，默认 `100/all`，不是写死 200。 | `bot/statistics_portal.py:606-611` |
| 6 | `query-*` 内部接口的调用方 | ✅ **已核实，见 [11](11_query_api.md)**：唯一调用方是 `bot/query_core.py` 的 `PortalClient.get_json`，它对 `/statistics/api/query-` 自动加 `X-Query-Internal: 1`；PC/安卓客户端都不直连这个内部端点（它们只打 `/query-api`）。 | `bot/query_core.py:130-141`；`bot/statistics_portal.py:157-161` |

---

## 11. 相关文档

- [`../WEB_CHECKLIST.md`](../WEB_CHECKLIST.md)：动网页前必过的清单
- [`../../topics/QUERY_API.md`](../../topics/QUERY_API.md)：查询接口细节
- [`../../topics/RECORDINGS_PERF_20261113.md`](../../topics/RECORDINGS_PERF_20261113.md)：录像页性能
- [`../../topics/WEB_PERF_PHASES_20261114.md`](../../topics/WEB_PERF_PHASES_20261114.md)：分阶段观测与自动诊断
- [`../../topics/BANDWIDTH_ACCESS_ANALYSIS_20261106.md`](../../topics/BANDWIDTH_ACCESS_ANALYSIS_20261106.md)：带宽与访问结构
