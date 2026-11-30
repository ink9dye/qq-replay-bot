# 11 · 查询接口（`/query-api`）：客户端账号、闸门与统计适配层

> **一句话**：`/query-api` 不是一个新服务，它是**观战接口进程里挂在同一个 8791 端口上的一层"对外统计出口"**——自带一次性激活码 + 双令牌账号体系，数据几乎全部经回环转手到统计门户（8788）算，自己不复制任何统计口径。
>
> 上游契约（字段级）看 [`../../topics/QUERY_API.md`](../../topics/QUERY_API.md)；本章讲**它是怎么长出来的、请求在内部怎么走、哪一步会失败**。

---

## 1. 定位

| 项 | 值 |
|---|---|
| 公网入口 | `https://<服务器>:8443/query-api/`（nginx TLS，见 `deploy/nginx-query-api.conf`） |
| 直连 | `127.0.0.1:8791`，与 `/watch-api/` **同一个进程、同一个 HTTP server** |
| 进程 | collector（`watch.py`）内线程；`query.enabled=false` 时该端口仍可能开着，但 `/query-api/*` 一律 503 |
| 数据源 | 回环调统计门户 `127.0.0.1:8788` 的 `/statistics/api/*`；少量直读 `bot.sqlite3`（绑定/订阅/录像条目） |
| 账号库 | `data/query-auth.sqlite3`（独立于 `bot.sqlite3`） |
| 面向 | 安卓客户端（`clients/android`，Kotlin）、PC 脚本；网页不用这套 |

**关键设计取舍**：不复制统计。`bot/query_core.py:1-13` 写得很直白——走门户就是为了让 roster 预热、300 秒缓存、重放分析批次全部复用，**保证 API 与网页天然同数**。代价是：门户重启/繁忙时 API 一起 503。

---

## 2. 用户看到什么

1. 在保密群/私聊发「开通查询」→ 私聊收到**一次性激活码**（默认 24 小时、用一次即废）。
2. 客户端 `POST /query-api/login`（账号=QQ 号，密码=激活码）→ 拿到 `token`（24h）+ `refresh_token`（180 天）。
3. 之后每次请求带 `Authorization: Bearer <token>`；过期用 `refresh` 换新的一对（旧的立刻作废）。
4. 能看：前百名单、玩家历史/积分/构筑（含推测 Side）/录像、饼图、搜索、单卡详情与三张统计（使用量/流向/胜率）、换备方案、本人订阅、本人绑定玩家。
5. 能写：绑定/解绑（不需要写权限）、订阅（需要 `query.writes_enabled` **且** 账号 `writes=true`）。
6. 管理员：只能在服务器本机开 `http://127.0.0.1:8791/query-api/admin/ui`，输入管理令牌操作。

---

## 3. 代码位置

| 文件 | 职责 |
|---|---|
| `bot/query_setup.py` | 配置解析 + 组件装配；任何异常都只停用查询，不停 watch（`:51-55`） |
| `bot/watch_api.py:270-282, 400-419` | 把 query 组件挂到同一个 `ThreadingHTTPServer` 上，建立两把信号量 |
| `bot/query_api.py` | 路由与 HTTP 语义（`QueryHandlerMixin`，497 行） |
| `bot/query_auth.py` | 账号/激活码/双令牌/锁定/管理操作（358 行） |
| `bot/query_core.py` | 数据层：门户透传、TTL 缓存、绑定、订阅、录像条目、饼图；另含 `admin_issue/reissue` 回环客户端 |
| `bot/statistics_portal.py:157-161, 987-1085` | 门户侧的**内部适配层**：只认 `X-Query-Internal: 1`，把 API 参数翻译成统计函数 |
| `bot/query_precompute.py` | 构筑的磁盘预计算缓存（`data/query-cache/build/<sha256前32>.json`） |
| `deploy/nginx-query-api.conf` | 8443 TLS → 8791；`/query-api/admin` 前缀直接 404 |

---

## 4. 装配：一个端口，两套鉴权

`watch.py:2806-2827` 在 `remote.enabled` 时先建 `WatchApiServer`，再把 `build_query(...)` 的结果 `**query_options` 塞进去。于是 8791 上的请求分流是：

```
GET/POST /query-api/*  → _query_dispatch()   ← 自己的 query_auth
其它路径              → _auth()（wt_ 令牌）  ← 观战那套
```

`bot/watch_api.py:128,140` 的**先后顺序**很关键：`/query-api/` 在 `_auth()` **之前**就 return 了，所以查询接口不带 `wt_` 也进得去，观战令牌也换不到查询权限。反向也成立：`/watch-api/status` 不受查询影响（QUERY_API.md §7.9 验收过）。

**查询关闭时的三种表现**（容易混）：

| 情况 | 表现 |
|---|---|
| `query.enabled != true` | `build_query` 返回 `{}` → 服务端 `query_auth=None` → 所有 `/query-api/*` 503 `query_auth_disabled`（`query_api.py:87-89`） |
| 配置非法（admin_token 太短/与 remote.token 相同/端口非法） | 同上，且日志只写一行 `[查询] 初始化失败，仅停用查询：<ExceptionType>`（`query_setup.py:51-55`） |
| 启用了但 `query_core` 没建起来 | 登录/管理能过，数据端点 503 `query_disabled`（`query_api.py:175-178`） |

`admin_token` 的两条硬条件写在 `query_setup.py:24-26`：**≥24 字符**、**不得等于 `remote.token`**。不满足直接整块降级，不做"部分可用"。

---

## 5. 账号体系（`bot/query_auth.py`）

### 5.1 三张表，零明文

| 表 | 主键 | 存什么 |
|---|---|---|
| `query_users` | `qq_user_id` | `role`、`writes`、`status`、`created_at`、`revoked_at` |
| `query_codes` | `qq_user_id` | 只存 `code_hash`；**一账号最多一条待用码**（重发即覆盖） |
| `query_tokens` | `token_hash` | 同一行同时存 `refresh_hash`、`device`、两个过期时间、`revoked_at` |
| `query_failures` | `key` | `user-ip:<qq>:<ip>` 与 `ip:<ip>` 两个维度的失败计数 + `locked_until` |

码和令牌都是 `secrets.token_urlsafe(32)`（码为 16），落库前 `sha256`（`:43-44, 160-167`）。注释解释了为什么不用慢哈希：值本身高熵，防暴力靠限流与锁定，慢哈希只会把全表扫描变成唯一手段。

### 5.2 三种令牌的边界

| | access | refresh | 激活码 |
|---|---|---|---|
| 默认寿命 | 24h（`token_hours`） | 180 天（`refresh_days`） | 24h（`code_hours`） |
| 用途 | 每个请求的 Bearer | 只换新令牌 | 只在 login 用一次 |
| 轮换 | 刷新时旧 pair 立即 `revoked_at`（`:245-247`） | 同左 | 用完即 `DELETE`（`:228`） |
| 吊销 | logout 只吊销当前这对（`:265-271`） | 同左 | 重发/reset 覆盖 |

`authenticate()`（`:250-263`）每次都 join `query_users` 检查 `status='active'`，所以**停用账号的在线令牌下一秒就失效**，`writes` 也是每请求取库——改权限不用换令牌。

### 5.3 锁定的两个维度

- **滑动窗口**（内存）：同 IP 300 秒内最多 10 次 login 尝试（`:39-40, 144-156`），字典最多 1024 个 IP。
- **持久失败计数**（库）：`user-ip:` 与 `ip:` 各记一份，达到 5 次锁 15 分钟（`:121-138`）。
- 登录失败**一律** `bad_credentials`，不区分"码错/已用/过期"，防账号枚举（`:9, 223-226`）。
- 登录成功会清掉该账号+该 IP 的失败记录（`:229`）。

### 5.4 管理面为什么"看起来能用其实调不通"

`_admin_transport_ok()`（`query_api.py:130-133`）要求**同时**满足：peer 是 `127.0.0.1/::1` **且** 请求头里没有 `X-Real-IP / X-Forwarded-For / Forwarded`。nginx 的 8443 配置会注入 `X-Real-IP`，`/query-api/admin` 前缀也在 nginx 上直接 404——两层都拦。管理令牌比较用 `hmac.compare_digest`（`:141`）。

`admin/ui` 页面本身**不需要令牌**（只判传输），但页面里的每个数据请求都要 `X-Admin-Token`；页面 `Cache-Control: no-store`（`:162-174`）。这不算漏洞（页面无数据），但要知道"能打开页面 ≠ 有权操作"。

---

## 6. 请求在内部怎么走

```
8791 ── _query_dispatch (query_api.py:84)
        ├─ 连接设 10s 超时 + close_connection（:85-86）
        ├─ 扩展端点先验身份（:90-92）      ← 401 不占闸门
        ├─ 选闸门：heavy? heavy_gate : light_gate；等 heavy_wait/light_wait
        │    拿不到 → 429（扩展 retry 3 / 旧端点 retry 1）
        ├─ 分发 _query_get / _query_post
        └─ 异常翻译（:106-116）
              QueryRequestError → 原样 status+error
              PortalBusy        → 429(busy) 扩展 / 503(query_busy) 旧端点
              ValueError/Type   → 400 invalid_query_request
              PortalUnavailable / sqlite / OSError / Timeout → 503 query_unavailable
```

**heavy 的判定**只有三条前缀：`/query-api/player/`、`/query-api/card/`、`/query-api/command`（`:72-76`）。其它（roster、饼图、search、订阅、绑定、replay 下载）都走 light。默认 light=6 / heavy=2，等待 0.5s / 1.5s（`query_setup.py:47-50`），信号量上限被夹到 32 / 16（`watch_api.py:281-282`）。

### 6.1 旧端点 vs 扩展端点，两套错误语义

同一个 429，两套 `error` 文案，客户端要区别对待：

| 场景 | 扩展端点（binding/side-plan/card/*） | 旧端点（top100/player/*/search/...） |
|---|---|---|
| 闸门满 | `429 {"error":"busy","retry_after":3}` | `429 {"error":"query_busy","retry_after":1}` |
| 门户在算 | `429 busy`，retry 夹到 2–5 | `503 query_busy`，同上 |
| 门户挂了 | `503 query_unavailable` | `503 query_unavailable` |

扩展端点的"扩展"判定是三条正则（`:78-82`），和 heavy 的判定**不是一回事**——`/query-api/player/<name>/replays` 是 heavy 但走旧错误语义，这是历史包袱，不是设计。

### 6.2 参数校验是严格的

`query_options()`（`query_core.py:50-75`）对 side-plan / usage / flow / winrate 做白名单式解析：**未知参数直接 400 `bad_param`**、重复参数拒绝、只接受 `[0-9]{1,10}`、越界不截断、`side-plan` 的 `opponent_range` 只允许 `0/200`、`flow` 不接受任何参数（传 limit 就是 400）。`query_player()`（`:38-47`）额外拒绝控制字符、`/`、`\`、超 100 码点。

对比：旧端点用 `parse_qs` 随手取第一个值（如 `:201-203`），非法值只是走默认——所以"新旧端点对同一个错误参数的反应不同"是**预期行为**，QUERY_API.md §10.1 也这么写。

---

## 7. 数据从哪来

| 端点 | 实际取数 | 缓存 |
|---|---|---|
| `top100` | 门户 `/statistics/api/roster` | 300s |
| `charts/pie` | 上面那份 roster 的 `deck_distribution` 重排（`:444-456`） | 300s |
| `player/<n>/history` | 门户 `/player-history` | 60s |
| `player/<n>/pt` | 门户 `/pt-history` | 60s |
| `player/<n>/decks` | **磁盘预计算优先** → 否则门户 `/build`，再并推测 Side | 300s / 预计算按 mtime |
| `player/<n>/replays` | 直读 `bot.sqlite3` + `safe_replay_file` 校验 | 30s |
| `search` | 门户 `player-search` / `card-search`；`deck` 在 roster 里做子串 | 60s |
| `card/<code>` | 门户 `card-info`（600s）+ `card-metrics`（300s） | 见左 |
| `card/<code>/{usage,flow,winrate}` | 门户 `/statistics/api/query-card/*` | 30s/300s |
| `player/<n>/side-plan` | 门户 `/statistics/api/query-side-plan` | 30s |
| `subscriptions`、`binding` | **直读/直写 `bot.sqlite3`**，不经门户 | 无 |

两条容易踩的实现细节：

1. **构筑的 Side 是进程内算的**。`_build_detail_inprocess`（`:352-373`）用 `?mode=ro` 打开主库、直接调 `statistics_build_detail.query`，理由是门户的 `/build-detail` 有 3 秒锁、高峰期会 503。算完把卡名补上，再 `_with_side()` 以 `partition="side"`、`inferred=true` 追加。**这意味着 `decks` 的 Side 与网页构筑页同源但不是同一次计算。**
2. **录像列表的 URL 是每请求现签的**。`_absolute_replay_urls`（`:356-372`）先 `dict(data)` 浅拷贝、再逐条 `dict(item)`，注释写明"不修改 QueryCore 的 30s 缓存对象"——否则直连和域名两种 Host 会互相污染。

---

## 8. 缓存、单飞与"同键直接拒绝"

`QueryCore._cached`（`:207-246`）是一个自造的 TTL LRU：

- 容量：**32 条 / 总编码 8 MiB / 单条 4 MiB**（超 4 MiB 的响应不缓存，只返回）。
- 命中：`move_to_end` 续期顺序；过期即视为未命中。
- **同键并发**：`if key in self._inflight: raise PortalBusy(2)` —— **直接拒绝，不等待、不复用**。
- 门户报繁忙：写一个 **2.5 秒负缓存**，这期间同键再来直接 429，不去打门户。
- 计算在锁外，锁只保护字典；不同 key 可真并行（受闸门约束）。

> ⚠️ 与 `QUERY_API.md` §4 的措辞有出入：文档写"同键未命中复用既有单飞"，**代码是拒绝**（429 `busy`，retry 2）。客户端按"重试"处理即可，但不要指望同键第二次请求会挂住等结果。

门户那一层还有自己的缓存与一把**全局计算锁**：`_cached_query_reply_sync`（`statistics_portal.py:937-960`）抢锁最多等 `QUERY_WAIT_SECONDS=8.0`，抢不到且无缓存就回 503 `query_busy`。所以一次冷查询的最坏路径是：客户端 10s 读超时 > 门户 8s 抢锁 > 门户上游 8s 超时——**客户端 10s 是整条链最短的那根**。

---

## 9. 门户适配层：只有一条合法入口

`/statistics/api/query-side-plan`、`/query-card/{usage,flow,winrate}` 是给查询接口专用的内部端点，三重要求：

1. 请求必须来自回环、Host 必须是本机（`statistics_portal.py:143-149`）；
2. 必须带 owner cookie（`/statistics/access/<secret>` 换来的，`SESSION_SECONDS`）；
3. 必须带 `X-Query-Internal: 1`（`:157-161`），公开的 `/stats/<token>` 代理不会转发这个头。

`PortalClient._session_cookie`（`query_core.py:105-128`）就是第 2 步：读 `data/statistics-owner.key` → 访问 `/statistics/access/<secret>`（**故意不跟随重定向**，从 30x 的 `Set-Cookie` 里取 cookie）→ 本地缓存 4 小时。注意它比门户会话的 5 小时短，是故意的：宁可早刷新，也不要撞 403。真撞上 403 会强制重取 **一次** 再试（`:170-172`）。

适配层做的翻译（`statistics_portal.py:987-1085`）：

- `side-plan`：校验 player → 把剩余参数重新 `urlencode` 交回 `query_options` → 调 `statistics_side_recent.query`；`digest=''` 转 `None`、`opponent_range=0` 转 `None`（文档 §10.3 说的"不可假定整数 0 语义相同"就是这行）；`None` → 404 `no_build`；最后给 added/removed/session 卡牌补 `name`。
- `usage`：调 `card_usage_pie.collect`，**只裁 `records`**，补 `records_total / limit / truncated / generated_at`；分布与总数保持全量。
- `flow`：`collect_flow` 深拷贝后删掉 `records / shown`，把 `known=0` 的 `rate` 置 `null`。
- `winrate`：直接 `card_winrate.collect(limit=...)`。
- 卡号不存在 → `KeyError('card_not_found')` → 404；参数错 → 400。

---

## 10. 签名下载链接

录像下载有两条合法路径（`query_api.py:213-239`）：

1. `Authorization: Bearer <query token>`；
2. URL 里的 `?exp=&sig=` 短期签名（给"复制链接/浏览器打开"用，不带 Bearer）。

签名算法（`:316-344`）：`HMAC-SHA256(secret, "<replay_id>.<exp>")`，`exp = now + 5h`，`hmac.compare_digest` 比对，`exp` 过期即拒。

**secret 的来源要注意**：`_replay_secret()` 取 `server.token`（即 `remote.token`），为空才退到 `admin_token`（`:316-318`）。也就是说：

- 签名密钥与观战总令牌同源 → **`remote.token` 泄露等于可以伪造任意录像的下载链接**；
- 两者都为空时 `_signed_replay_url` 退化成无签名 URL（`:326-327`），此时只能靠 Bearer；
- 下载本身还有 14 天窗口 + `safe_replay_file` 目录校验（`query_core.py:426-442`），越界一律 404 `replay_missing`。

---

## 11. 配置项

```json
{"query": {
  "enabled": false, "writes_enabled": false, "admin_token": "",
  "token_hours": 24, "refresh_days": 180, "code_hours": 24,
  "portal_port": 8788,
  "light_gate": 6, "heavy_gate": 2, "light_wait": 0.5, "heavy_wait": 1.5
}}
```

| 键 | 默认 | 作用 / 边界 |
|---|---|---|
| `enabled` | false | 唯一总开关；false 时 `/query-api/*` 全 503 |
| `writes_enabled` | false | 订阅写入的全局闸（绑定不受它管） |
| `admin_token` | 必填 | ≥24 字符且 ≠ `remote.token`，否则整块降级 |
| `token_hours` | 24 | access 寿命；`QueryAuth` 拒绝 ≤0 或非有限值（`query_auth.py:59-60`） |
| `refresh_days` | 180 | refresh 寿命 |
| `code_hours` | 24 | 激活码寿命 |
| `portal_port` | 8788 | 只允许 1–65535；固定打 `127.0.0.1`，不接受任意远程地址 |
| `light_gate` / `heavy_gate` | 6 / 2 | 信号量，夹到 32 / 16 |
| `light_wait` / `heavy_wait` | 0.5 / 1.5 | 等闸门秒数，夹到 5.0 |

另外两个**不在 `query` 段**但决定成败的：`remote.enabled`（不开就不建 8791，query 无处可挂）、`remote.bind_port`（`_query_enroll` 拼回环地址时用的就是它，`service.py:620-627`）。

---

## 12. 边界与已知坑

1. **查询和观战共用进程**：门户卡住不会拖垮 8791 的 accept（各有线程），但 `query_core` 的缓存和 `watch_api` 的闸门在同一个解释器里，重查询会挤占 GIL。文档说"繁忙不占 watch 闸门"是对的（两套信号量），但没说 CPU 也是共享的。
2. **`_cached` 的 `clock` 是 `time.monotonic`，`binding_set` 写库用 `time.time()`**（`query_core.py:184,280`）。功能上无害（前者只用于 TTL，后者只用于落库时间戳），但调试时不要拿它俩直接比。
3. **`card_metrics` 只在 `PortalUnavailable` 时降级为 `null`**（`query_api.py:250-254`），其它异常照常 503。所以"卡有信息但没统计"与"统计服务挂了"在客户端看来是两种响应。
4. **`/query-api/command` 是 501**（`:462-467`），不是没实现路由。客户端别把它当"命令透传"尝试。
5. **`/query-api/status` 与 `/query-api/me` 完全同义**（`:143-154`），都回 `identity/role/writes/device`。旧客户端两个都在用。
6. **登录和刷新是唯一不需要 Bearer 的 POST**，也是唯一会被 IP 限流锁的入口。
7. **`pie` 依赖 `database` + `replay_root`**（`:446-447`），注入不全时直接 `pie_unavailable` → 503；它不是"从零算饼图"，只是 roster 的搬运。
8. **管理员一切操作都只在回环**：SSH 隧道以外没有入口。远程想管理只能先 `ssh -L 8791:127.0.0.1:8791`。

---

## 13. 与 `QUERY_API.md` 的实现差异（以代码为准）

| 文档说法 | 代码实际 | 影响 |
|---|---|---|
| §4「同键未命中复用既有单飞」 | `_cached` 同键直接 `PortalBusy(2)` → 429 | 客户端必须重试，不能等 |
| §2「繁忙返回 429」 | 旧端点门户繁忙时是 **503 `query_busy`**（`:109-112`） | 旧客户端要同时认 429/503 |
| §10.4.3「flow 不支持 limit」 | 正确（`query_options` 白名单为空） | — |
| §10.3「`opponent_range=0` 转 None」 | 在**门户适配层**转换，不在 query 层（`statistics_portal.py:1006`） | 改动要看对文件 |
| §4「统计上游调用默认 8 秒超时」 | `PortalClient(timeout=8.0)` + 门户抢锁也是 8s | 客户端 10s 超时更短，见 §8 |
| §2「decks 的 side 带 inferred」 | 正确；但 Side 是 **API 进程内**算的，不是门户算的 | 排查"为什么网页有 Side、API 没有"要看 `_side_cards` |

---

## 14. 未确认

1. **线上 `query` 段实际取值**：本地 `config.json` 的 `query` 是 `null`（开发副本），`light_gate/heavy_gate` 的真实线上值无法核对；本章数字全部来自代码默认值。
2. **`clients/android` 的调用行为**：Kotlin 工程在仓库里，但本章只核了服务端；"客户端是否会在同键 429 时重试""是否使用签名链接"未逐行读。**未确认**。
3. **8443 证书与 nginx 实际生效配置**：`deploy/nginx-query-api.conf` 是模板，线上是否还叠加了别的 `location` 未核实。
4. **`query_auth.sqlite3` 的实际账号数/会话数**：需要线上库，本地无此文件。**未确认**。
5. **`_replay_secret` 依赖 `remote.token`**：若线上 `remote.token` 为空而 `admin_token` 也不为空，签名密钥就变成管理令牌；是否有意未在代码注释中说明。**未确认（安全口径待定）**。

---

## 15. 相关文档

- [`../../topics/QUERY_API.md`](../../topics/QUERY_API.md)：字段级契约（本章的上游）
- [`../../wrapup/WRAPUP_QUERY_API_ANDROID_20261112.md`](../../wrapup/WRAPUP_QUERY_API_ANDROID_20261112.md)：7 个新端点的上线与回滚
- [`../../archive/QUERY_REPLAY_AUTH_DOWNLOAD_20261106.md`](../../archive/QUERY_REPLAY_AUTH_DOWNLOAD_20261106.md)：认证下载取代分享链接的决策
- [`06_web.md`](06_web.md)：门户侧的路由、缓存与三种 token
- [`08_replay_library.md`](08_replay_library.md)：另一套 `/replay-api`（`wt_` 令牌，不要和本章混）
- [`10_data_model.md`](10_data_model.md)：`query-auth.sqlite3` 与 `qq_bindings` 等表
