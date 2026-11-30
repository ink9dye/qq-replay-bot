# 08 · 录像库、分享链接与下载

> 手册第 8 章 ｜ 更新 2026-11-15 ｜ 上游：[01 采集](01_capture.md)、[06 网站](06_web.md) ｜ 关联：[07 QQ](07_qq.md) `录像`
>
> **一句话**：录像文件不该只能看，还要能检索、能打包、能发给别人。这一章讲三条出口：
> **8792 只读 API**（客户端用）、**`/s/<token>` 分享链接**（群友用）、**网页录像页**（自己用）。

---

## 1. 三条出口，别混

| 出口 | 谁用 | 鉴权 | 范围 |
|---|---|---|---|
| `127.0.0.1:8792/replay-api/*` | PC / 安卓客户端 | `Authorization: Bearer <wt_...>` | 全库检索、单场下载、ZIP |
| `/s/<token>/*` | 群友（QQ 发的链接） | 链接本身 | **仅链接对应的玩家** |
| `/statistics/recordings` + ZIP | 管理员（owner cookie） | owner 会话 | 全库筛选 |

---

## 2. 录像库 API（`bot/replay_api.py`，8792）

### 2.1 路由

前缀 `/replay-api`（`:40`）；`GET` 全部，无 POST。

| 路径 | 参数 | 返回 |
|---|---|---|
| `/replay-api/ping` | — | `{ok, worker, version:2}` |
| `/replay-api/player` | `name` | 官方玩家信息（外部接口），失败 503 `official_unavailable` |
| `/replay-api/matches` | 检索参数 | 对局列表 |
| `/replay-api/match` | `key` | 单场详情（含各局摘要） |
| `/replay-api/match.zip` | `key`, `raw` | ZIP |
| `/replay-api/download` | `id` | 单个 `.yrp` 文件 |

错误码统一：401 `unauthorized`、400 `bad_id`/`bad_date`/`player_required`、404 `match_missing`/`file_missing`、503 `busy`、500 `search_failed`/`zip_failed`。

### 2.2 鉴权

`authorize`（`:769-779`）用 `watch_tokens.verify_token` 校验 `wt_` 令牌；必须未吊销、未过期。
**它和 8791 的采集接口共用令牌表**——给观战端的令牌也能查录像库，反之亦然。

### 2.3 索引

`_build_index`（`:328`）扫描 `replays` 表与文件，构建「场次 → 各局」的索引，TTL **120 秒**（`:124`）。

索引合并的输入优先级：

1. `replay_sessions` 账本（`_ledger_sessions` `:271`）；
2. sidecar 里的 session 信息（`_evidence_session` `:299`）；
3. 文件名/摘要兜底。

玩家名做 `_unique_names` / `_merge_players`（`:444-480`），处理「同名不同人」「同人不同后缀」的情况。

### 2.4 安全路径

`safe_path`（`:171-181`）：解析后必须 `is_relative_to(replays_dir)`，且不能等于目录本身。防目录穿越。
文件名用 `safe_part`（`:76`）清洗，中文保留。

### 2.5 下载限速

`_RateLimiter`（`:92-121`）：`DOWNLOAD_RATE_BYTES` + `BURST` 令牌桶；ZIP 与单文件下载都过闸。
`acquire_download` / `release_download`（`:805-815`）做并发计数——**3M 带宽下同时两个大 ZIP 会拖垮全站**，所以下载是限量资源。

### 2.6 ZIP 内容

`build_match_zip`（`:648`）：按场次打包该场各局 `.yrp`，`raw=true` 时附原始文件（不整理目录）。

---

## 3. 分享链接 `/s/<token>`

### 3.1 生成

`ShareApp.create_link`（`bot/share.py:146`）：

- token = `secrets.token_urlsafe(32)`；
- `expires = now + link_hours * 3600`（默认 5 小时，`share.link_hours`）；
- 写 `share_links(token, user_id, player, created_at, expires_at, replay_ids_json, range_start)`。

QQ `录像` / `构筑` 命令就是调它，然后把 URL 发回群。

### 3.2 能访问什么

`share_build.route`（`bot/share_build.py:11`）白名单：

| 路径 | 内容 |
|---|---|
| `/s/<t>` | 目录页（该玩家的录像/构筑） |
| `/s/<t>/file/<id>` | 单个录像 |
| `/s/<t>/zip` | 打包 |
| `/s/<t>/analysis*` | 解析摘要 |
| `/s/<t>/build-ydk` | YDK |
| `/s/<t>/card-image`、`/card-thumb` | 卡图 |
| `/s/<t>/assets/*` | 静态资源 |

**硬约束**：

- `player` 被**固定**为链接玩家（`:41,94`），不能改参数看别人；
- 下载的文件必须在 `replay_ids` 里、在时间窗内、未被排除（`:71-86`）；
- 链接过期 → 410；token 格式 `^[A-Za-z0-9_-]{20,}$`（`share.py:27`）。

### 3.3 与统计链接的区别

| | `/s/<token>` | `/stats/<token>` |
|---|---|---|
| 范围 | 单个玩家 | 全站统计页 |
| 有效期 | 最长 5h | 默认 2h，可长期 |
| 能改东西 | 不能 | **能改卡组命名**（见 06 §6） |
| 能换 owner cookie | 不能 | 不能 |

---

## 4. 网页录像页与 ZIP

`/statistics/recordings` 的筛选参数与 `api/recordings` 一致；`recordings-zip` 返回 ZIP 并带 `X-Replay-Count` / `X-View-Count`。

冷查约 26 秒（`WEB_ISSUES_20261109.md`），原因是大范围筛选 + 逐文件校验；热缓存后 30 秒 ttl 内秒回。
**下载大 ZIP 前先看 09 §6 的带宽红线**：3M 出站，一个 200MB 的包会把页面拖慢到不可用。

`api/sample/<digest>` 返回单个 `.yrp` 附件，用于「看这一局的原始录像」。

---

## 5. 小世界路径（`/statistics/small-world`）

### 5.1 它解决什么

「小世界」要从卡组里找一张卡作为跳板：跳板与起点、终点各共享**至少一个属性**（属性/种族/等级/攻/守）。
手算很烦，页面帮你把所有可行路径列出来。

### 5.2 实现

| 层 | 做什么 |
|---|---|
| `bot/small_world.py` | 只读 `cards.cdb` + `expansions/*.cdb`，输出每张卡的公开属性（种族、属性、等级、攻、守）与「是否主卡怪兽」 |
| `api/small-world-cards` | 把卡表发给浏览器（非阻塞锁，忙时 429 + Retry-After 2） |
| `statistics_small_world.js` + `small_world_engine.js` | **纯浏览器计算**，不查统计库 |

属性提取要点（`small_world.py:24-53`）：

- 等级取 `level & 0xff`（高字节是灵摆刻度，不是等级）；
- 攻/守为负记 `None`；
- 主卡怪兽 = 是怪兽且不是额外（融合/同调/超量/连接）且不是灵摆？——代码用 `EXTRA` 掩码 + `0x4000` 判定；
- 卡库损坏时**直接报错**，不返回不完整结果（fail closed）。

### 5.3 为什么放浏览器算

路径组合是指数级，服务端算会占满 2 核；放前端算，服务器只发一次卡表（有缓存），互不影响。

---

## 6. 客户端查询平台（`/query-api`，对应 QQ「开通查询」）

给 PC / 安卓客户端用的只读查询入口，`bot/query_api.py` + `bot/query_auth.py`。
线上经 nginx `8443 → 8791` 的 `/query-api/` 反代（`deploy/nginx-query-api.conf`）。

| 能力 | 路由 |
|---|---|
| 登录/续期/登出 | `login`（QQ 号 + 激活码）、`refresh`、`logout` |
| 我的信息 | `me`、`status` |
| 榜单/饼图 | `top100`、`charts/pie` |
| 搜索 | `search`（玩家/卡片/对局） |
| 订阅 | `subscriptions`（GET/POST） |
| 绑定 | `binding`、`binding/unbind` |
| 单卡 | `card/*` |
| 命令式入口 | `command` |

**鉴权模型**：QQ 号 + **一次性激活码**（QQ `开通查询` 由 `query_core.admin_issue` 签发）→ 登录换 access token（默认 24 小时）+ refresh token（默认 180 天）。
带失败计数与 IP 窗口限流（`query_auth.py:121-158`），支持 `reset_user` / `disable_user`。

**重接口限流**：`/query-api/player/*`、`/query-api/card/*`、`/query-api/command` 属 heavy 前缀，单独并发控制（`query_api.py:72-80`）。

> 详细字段与客户端对接见 [`../../topics/QUERY_API.md`](../../topics/QUERY_API.md)（47KB，含完整请求/响应示例）。本章不重复。

---

## 7. 常见问题

| 现象 | 原因 |
|---|---|
| 分享链接打开 410 | 过期（默认 5 小时）或已吊销 |
| 分享链接看不到别人的录像 | 链接固定玩家，改参数无效 |
| ZIP 里少局 | 该局文件被 14 天清理 / 未关联场次 |
| 8792 返回 401 | 令牌过期/吊销，或 worker 不一致 |
| 8792 返回 503 busy | 索引重建中 / 打包并发限流 |
| 小世界页面空白 | 卡表接口 429（有人正在生成），等 2 秒重试 |
| 小世界结果比游戏内少 | 只按「五属性」判定，不考虑卡的效果文本 |

---

## 8. 核实记录（2026-11-15 逐条回查）

> 记号：✅ 成立并补证据 ｜ 🔧 需修正 ｜ ⏳ 仍需线上

| # | 原问题 | 结论 | 依据 |
|---|---|---|---|
| 1 | `/replay-api/player` 的上游 | ✅ 读实：`https://sapi.moecube.com:444/ygopro/arena/`（`user` + `history`），**12 秒**超时、响应体上限 **8 MiB**、进程内 TTL **60 秒**；任何异常统一 503 `official_unavailable`。限流由 upstream 决定，本侧没有额外节流。 | `bot/replay_api.py:824-852, 999-1006` |
| 2 | `build_match_zip` 的 `raw` 语义 | 🔧 **不是「保留原始目录结构」**：zip 内固定一层 `<日期_甲_vs_乙>/`，每局是 `<n>_<原名>.yrp` + `<n>_game.json`；`raw=1` 只是把 `<n>_<原名>.yrp.evidence.json` 放进同一目录，层级不变。 | `bot/replay_api.py:648-669` |
| 3 | 下载限速的具体数值 | ✅ `DOWNLOAD_RATE_BYTES = 200*1024`（≈1.6 Mbps）、`DOWNLOAD_BURST_BYTES = 256*1024`、下载并发 4、检索并发 2。 | `bot/replay_api.py:44-47` |
| 4 | `share_links` 的清理任务 | ✅ **没有清理任务**：全仓无 `DELETE FROM share_links`，只在读取时判过期。表会一直涨（每行很小，但不会自清）。 | grep 全仓 |
| 5 | 小世界 `EXTRA` 掩码 | ✅ `EXTRA = 0x40\|0x2000\|0x800000\|0x4000000`，`main_monster = kind&1 且不在 (EXTRA\|0x4000)` → 排除融合/同调/超量/连接与 `0x4000`。`0x4000` 具体对应哪种卡类型未对照卡库逐项确认。 | `bot/small_world.py:13, 25` |

---

## 9. 相关文档

- [`../../topics/REPLAY_LIBRARY_20261106.md`](../../topics/REPLAY_LIBRARY_20261106.md)：录像库设计与接口
- [`../../wrapup/WRAPUP_REPLAY_429_20261110.md`](../../wrapup/WRAPUP_REPLAY_429_20261110.md)：429 限流事故的收尾
- [`../../topics/SMALL_WORLD.md`](../../topics/SMALL_WORLD.md)：小世界算法说明
- [`../../topics/CARD_IMAGE_AND_DEVICE_DOWNLOAD_20261106.md`](../../topics/CARD_IMAGE_AND_DEVICE_DOWNLOAD_20261106.md)：卡图与设备下载
