# 安卓端 v1.9.1 / PC 端 v1.5 接入云端：带宽、访问与服务器容量分析

- 日期：2026-11-06
- 分析对象：
  - GitHub `ink9dye/qq-replay-bot` 分支 `usertools_android`，HEAD `6c17e4e`（2026-11-06，`versionName 1.9.1`、`versionCode 15`）
  - `exports/MoeCardWatch-v1.5-win64.zip`（`MoeCardWatch 1.5.0.0`）
- 生产环境：阿里云 2 vCPU / 2 GB，公网 **3 Mbps 出站**，`101.201.108.188:8787`（HTTP）、`:8443`（HTTPS 自签）
- 本文只做只读分析：未改生产代码、未重启服务、未发 QQ、未做压测。

> **2026-11-06 19:15 更新**：P0-1 nginx gzip 已在生产应用（`/etc/nginx/conf.d/ygobot-gzip.conf`，只 reload，未重启服务），备份 `/root/nginx-backups/ygobot-gzip-1793963701/`；19:17 实测 `/query-api/top100` 从 **71–74 KB 降到 14.4–14.5 KB**。详见 [BANDWIDTH_P0_NGINX_GZIP_20261106.md](BANDWIDTH_P0_NGINX_GZIP_20261106.md)。安卓侧控制面/超时/重试/缩略图补丁见 [BANDWIDTH_ANDROID_PATCH_20261106.md](BANDWIDTH_ANDROID_PATCH_20261106.md)（未构建 APK）。

---

## 0. 先看结论（TL;DR）

1. **安卓端已经不是“只观战”的客户端。** `usertools_android@6c17e4e` 同时有两条链路：
   - 观战：`http://…:8787/watch-api/*`（claim / heartbeat / upload / report / status）
   - 查询：`https://…:8443/query-api/*`（前百、玩家、卡片、录像、订阅）
   后者会拉取**几十 KB 到几百 KB 的统计 JSON**，是这次新增的真正带宽/CPU 大头；PC v1.5 只用了观战 + `/replay-api`，负载小得多。

2. **当前 3 Mbps 出口下，最贵的一次请求不是录像，而是未压缩的统计 JSON。** 生产网页侧实测：卡片统计 `563 KB`、构筑 `205 KB`、前百 `71 KB`；gzip 后分别约 `22 KB / 21 KB / 13 KB`。而 `/query-api` **代码层没有 gzip；HTTP 层只发 `no-store`，没有可利用的缓存头；每个请求还主动关连接**；nginx 8443 模板也没有给 JSON 配 gzip（上线前用 `curl` 复核）。服务端 `query_core` 虽有 30–600 秒内存缓存，但每次响应仍要原样下发完整 JSON。10 个安卓用户同时看卡片页，未压缩约 5.6 MB，压满 3 Mbps 约 15 秒；开 gzip 后约 220 KB，约 0.6 秒。

3. **“卡”主要不是手机算力，是三条链路叠加：**
   - 安卓心跳循环每 10 秒先 `GET /watch-api/status` 再 `POST /heartbeat`，status 返回**全量 workers + rooms**，随在线端数量线性变大；服务端还要在 collector 进程里序列化。
   - 安卓 `WatchApi` 的 `connectTimeout/readTimeout` 参数实际被忽略，统一的 120 秒读超时可能让一次卡住的 status 拖住心跳，超过服务端 45 秒 worker TTL。
   - 查询接口 `2` 路并发、满了立刻 `429`；安卓固定 3 秒重试、最多 10 次，等于把一次拥塞放大成 30 秒的重复请求。

4. **“服务器炸”不是单一原因，是内存/CPU/WAL 三条历史故障链：**
   - 2026-11-03 已发生过内存压力导致整机 SSH/HTTP 无响应、控制台重启；当时就是 2C2G。
   - 2026-11-06 已发生过 `WAL 10.57 GB`、磁盘只剩 14 GB、collector 因 `database is locked` 退出两次。
   - 8 局在录时 collector 已约 `109% CPU`、`available 266 MB`；此时再跑 1 个重查询就超过整机上限（约 1 核查询 + 1.09 核录制）。2 个查询会在 `query_core._compute_lock` 下串行计算，但会同时占住 HTTP 线程、内存和出口，排队/超时反而更难受。

5. **容量判断（未改造前）：**
   - 观战端：20 个左右可以，但要接受偶发延迟；50 个会开始明显挤占。
   - 查询端：**只建议 2–3 个熟人同时用**；10 个以上同时浏览会明显拖慢网页和录制。
   - 录像库下载：全局限速 `200 KiB/s`，一次下载就占掉约 1.6 Mbps（3 Mbps 的 53%），下载期间不要同时做重查询。

6. **最省钱的顺序：**
   - **今天/本周（P0，配置 + 小改）**：给 8443/8787 的 JSON 开 gzip；安卓心跳不再每 10 秒拉全量 status；上传加并发闸门；查询加缓存头。
   - **下一次发布（P1，服务端小重构）**：把 `/query-api` 移出 collector 进程；查询连接改 keep-alive；上传改流式落盘；WAL/内存加保护。
   - **中期（P2，花钱）**：升 4C4G + 5–10 Mbps，或加域名/TLS/CDN；这是最稳的“服务器不炸”方案。

> 如果只允许做一件事：**预算允许就升配 4C4G + 5 Mbps**；不允许就先做 P0 的 gzip + status 两项，收益最大、风险最低。

---

## 1. 事实基线

### 1.1 服务端拓扑

```
安卓/PC 观战端 ──HTTP 8787──> nginx ──> collector:8791  /watch-api/*
安卓查询端   ──HTTPS 8443──> nginx ──> collector:8791  /query-api/* ──> web:8788 portal
PC 录像库    ──HTTP 8787──> nginx ──> replay-api:8792  /replay-api/*
```

| 项 | 现状 | 影响 |
|---|---|---|
| 实例 | 2 vCPU / 2 GB（`ecs.e-c1m1.large`） | 重查询和录制抢 CPU/内存 |
| 公网带宽 | 3 Mbps 出站；按阿里云文档，<10 Mbps 出站时入站上限 10 Mbps | 出口是共享瓶颈；上传不是瓶颈 |
| 8787 | nginx 明文 HTTP；`/watch-api/`、`/replay-api/`、`/stats/` | 手机网络/公司网可能拦非标端口 |
| 8443 | nginx 自签 TLS；`/query-api/` 反代 8791 | 安卓默认不信任，App 用“信任全部证书”开关绕过 |
| collector | 录制线程 + `/watch-api` + `/query-api` 都在同一 Python 进程 | 查询 JSON 的解析/编码会和录制抢 GIL |
| web | `MemoryHigh 420M`、`MemoryMax 500M`、`CPUQuota 100%`、`CPUWeight 50` | 重查询约一个核；超内存会被 cgroup 限制 |
| replay-api | 独立进程 8792；索引内存缓存；下载全局限速 200 KiB/s、并发 4 | 设计上已隔离，风险较低 |
| 数据库 | `bot.sqlite3` 约 798 MB；WAL 曾 10.57 GB，11-06 09:52 截断后 11:38 为 55 MB | 长读事务会再次把 WAL 顶大，磁盘满会打死写入 |
| 磁盘 | 40 GB，11-06 11:38 可用约 22.1 GB | 录像/备份/WAL 都在同一块盘 |

### 1.2 客户端版本与真实行为

| 项 | 安卓 `6c17e4e`（1.9.1） | PC v1.5 |
|---|---|---|
| 观战 | `/watch-api`：heartbeat 10s、claim 长轮询 10s、upload、report | 同左；claim wait 8s、heartbeat 10s |
| 查询 | **有完整查询 UI**：前百/搜索/饼图/订阅/玩家/卡片/卡组 | **没有**查询 UI |
| 录像库 | 无（查询页里有单玩家录像列表） | `/replay-api` 按对局检索 + 整场下载 |
| 配置存储 | `EncryptedSharedPreferences`；查询令牌与观战令牌分开 | DPAPI + 本地 `data/` |
| 网络栈 | OkHttp 4.12；查询客户端另建（自签信任开关） | `urllib`，无连接池 |
| 版本标识 | `build.gradle` 1.9.1；`WatchApi` 的 UA 仍写 `MoeCardWatch/1.2` | `APP_VERSION=1.5.0`；`使用说明` 标题仍写 v1.1 |

> **文档滞后提醒**：GitHub 上的 `README.md` 仍写 1.0.1，`交付说明.md` 写 1.2，但 `app/build.gradle` 和源码已经是 1.9.1（含查询端）。排障时以 APK 的 `versionName`/`BuildConfig` 为准，不要按 README 判断功能。

### 1.3 实测体积（本轮在本机 `data/replays` 统计）

| 文件 | 数量 | 平均 | 最小 | 最大 | 总量 |
|---|---:|---:|---:|---:|---:|
| `.yrp` | 3,416 | **716 B** | 393 B | 1,313 B | 2.3 MB |
| `.yrp.evidence.json` | 3,401 | **4,529 B** | 605 B | 18,955 B | 14.7 MB |

结论：一局录像 + 旁证约 **5.2 KB**，三局约 15.6 KB。**观战上传不是带宽问题**；真正占出口的是统计 JSON、网页和下载。

---

## 2. 带宽模型（逐项算式）

> 换算：3 Mbps = 375 KB/s（十进制）= 366 KiB/s；200 KiB/s = 204.8 KB/s = 1.64 Mbps；10 Mbps = 1.25 MB/s。

### 2.1 观战控制面（每个客户端）

安卓 `WatchClient` 的心跳循环（`WatchClient.kt` 约 242–270 行）：

```text
每 10 秒：
  GET  /watch-api/status     ← 全量 workers + rooms（O(N)）
  POST /watch-api/heartbeat  ← active 列表
每约 10.8 秒：
  POST /watch-api/claim      ← wait=10s，204 后 0.8s 再试
```

单客户端请求率：

```text
1/10 + 1/10 + 1/(10+0.8) ≈ 0.293 次/秒
```

status 响应大小近似（N=在线 worker 数，A=已认领房间数）：

```text
S_status ≈ 0.07 KB × N + 0.3 KB × A + 0.2 KB
```

| 规模 | status/次 | 控制面总出口 | 占 3 Mbps |
|---|---:|---:|---:|
| 20 客户端、10 活跃 | 4.6 KB | 约 9.2 KB/s = 74 kbps | 2.5% |
| 50 客户端、25 活跃 | 11.1 KB | 约 55 KB/s = 440 kbps | 15% |
| 100 客户端、50 活跃 | 22.2 KB | 约 222 KB/s = 1.78 Mbps | **59%** |

不带 status 时，100 客户端约 3.9 KB/s ≈ 31 kbps。**status 全量快照是控制面里唯一会随 N 线性变大的东西**；它同时也是 collector 进程里的 JSON 序列化开销。

### 2.2 录像上传

| 场景 | 字节 | 说明 |
|---|---:|---|
| 1 局（录像+旁证） | 约 5.2 KB | 均值 |
| Bo3 一场 | 约 15.6 KB | 3 局 |
| 100 局/天 | 约 0.5 MB/天 | 一个客户端 |
| 单文件上限 | 4 MiB | 服务端 `MAX_UPLOAD`；nginx `client_max_body_size` 6m/8m（以线上为准） |
| 20 个 4 MB 同时上传 | 80 MB | 10 Mbps 入站约 64 秒；若服务端整包读进内存，会瞬时可观 |

正常证据 JSON 只有 4.5 KB，**不会触发 4 MB 上限**；只有异常客户端或人工构造才会。

### 2.3 安卓查询面（新增的大头）

生产网页侧实测（同源 portal 数据，`docs/PROJECT_HANDOFF` 与 `WEB_PERFORMANCE_NIGHT` 记录）：

| 页面/接口 | 未压缩 | gzip 后 | 压缩比 |
|---|---:|---:|---:|
| 前百 roster | 71 KB | 13 KB | 5.5× |
| 玩家构筑 | 205 KB | 21 KB | 9.8× |
| 玩家录像 | 67.5 KB | 9.8 KB | 6.9× |
| 单卡统计 | **563 KB** | **22 KB** | **25.6×** |
| 矩阵 | 31.6 KB | 5 KB | 6.3× |
| 分组 | 59 KB | 3.8 KB | 15.5× |

> 这些是网页 `/statistics/api/*` 的同源响应；`/query-api` 的字段略有裁剪，但量级相同。**上线前必须用 `curl -w '%{size_download}'` 对 8443 实测一次**，不要把网页数字直接当查询接口承诺。

一个典型安卓查询会话（前百 + 2 个玩家构筑/录像 + 2 张卡）：

```text
未压缩：71 + 2×(205+67.5) + 2×563 ≈ 1,742 KB
gzip  ：13 + 2×(21+9.8) + 2×22     ≈   119 KB
```

| 并发查询用户 | 未压缩总流量 | 3 Mbps 线速时间 | gzip 后 | gzip 时间 |
|---:|---:|---:|---:|---:|
| 1 | 1.7 MB | 4.6 s | 119 KB | 0.3 s |
| 10 | 17.4 MB | 46 s | 1.19 MB | 3.2 s |
| 30 | 52 MB | 139 s | 3.6 MB | 9.5 s |

这就是“安卓端一上就卡”的核心：**不是每个请求都慢，而是几个 563 KB 的未压缩响应同时出现，出口瞬间被占满，后面所有请求（包括心跳）都排队。**

### 2.4 录像库下载（PC）

| 项 | 数值 |
|---|---|
| 全局限速 | 200 KiB/s（约 1.64 Mbps），所有下载共享 |
| 并发 | 4 路；满 10 秒返回 503 `busy` |
| 冷索引 | 首次 `matches` 约 5 秒（2 vCPU 建索引），之后 120 秒 TTL 后台刷新 |
| 单场 zip | 约 2.5 KB（1 局场景）；全库 `.yrp` 约 6.5 MB |
| 下载全库理论时间 | 6.5 MB ÷ 200 KiB/s ≈ 33 秒（不含 zip/JSON 开销） |

一次下载就占 53% 出口。此时再叠加安卓查询，网页和心跳会明显变慢；这是“下载时不要看统计”的原因。

### 2.5 出口预算（把 3 Mbps 当固定预算）

| 同时发生的事 | 估算出口 | 余量 |
|---|---:|---:|
| 20 观战端 + 10 活跃（含 status） | 74 kbps | 充裕 |
| 1 个录像库下载 | 1.64 Mbps | 剩 1.36 Mbps |
| 10 个安卓用户各看 1 张卡（未压缩，1 分钟内） | 平均 0.75 Mbps，峰值 3 Mbps | 峰值时无余量 |
| 10 个安卓用户各看 1 张卡（gzip） | 平均 30 kbps | 充裕 |
| 100 观战端 + 50 活跃（含 status） | 1.78 Mbps | 只剩 1.2 Mbps 给查询/网页 |
| 1 个下载 + 10 个未压缩查询 | 超过 3 Mbps | **必然卡** |

---

## 3. 为什么会“卡”：分层诊断

### 3.1 安卓观战端

| 现象 | 代码事实 | 后果 |
|---|---|---|
| 心跳很“重” | 每 10 秒先 `status()` 再 `heartbeat()` | 在线端多时，status 变大；两个请求串行，任一卡住都会拖后心跳 |
| 超时参数不生效 | `WatchApi.requestOnce` 的 `connectTimeout/readTimeout` 标了 `@Suppress("UNUSED_PARAMETER")`，实际用 `Http.client` 的 20s/120s | 一次坏连接可阻塞 120 秒；服务端 worker TTL 只有 45 秒，可能被判定离线 |
| claim 长轮询 | `wait=10s`，204 后 0.8s 再试 | 空闲客户端约 0.09 次/秒；50 个客户端约 4.6 次/秒，服务端要开线程轮询 |
| 网络切换 | `registerDefaultNetworkCallback` 只在默认网络真切换时断开 | 设计正确；但重连时 `Spectator` 的读超时/重连退避会带来几秒空窗 |
| 后台保活 | 前台服务 `dataSync` + `PARTIAL_WAKE_LOCK` + `WifiLock` + 15 分钟看门狗 | 大部分机型可用；小米/华为/OPPO/vivo 仍需“自启动/忽略电池优化” |
| 明文 HTTP | `network_security_config` 的 `base-config` 允许全部明文 | 公司/校园网可能拦 8787；也便于中间人篡改令牌 |
| 版本标识 | UA 写死 `MoeCardWatch/1.2` | 服务端日志无法区分 1.2 和 1.9.1 |

### 3.2 安卓查询端

| 现象 | 代码/配置事实 | 后果 |
|---|---|---|
| 没有 gzip | `query_api._passthrough` 直接 `json.dumps`；`_send` 不压缩 | 563 KB 卡片统计原样下发 |
| 每个请求关连接 | `_query_dispatch` 设置 `self.close_connection = True` | 上游每请求新连接，客户端侧通常也无法复用；一个玩家页最多 4 个查询请求（构筑/录像页签懒加载），往往要 4 次 TLS 握手，移动网络每次多 1–2 RTT |
| HTTP 只发 no-store | `_send` 统一 `Cache-Control: no-store`；服务端 `query_core` 有 30–600 秒内存缓存（最多 32 条/8 MiB） | 同一条件短时间内计算可复用，但每次仍下发完整 JSON；换条件或缓存淘汰就重新算 |
| 2 路并发、满了立刻 429 | `query_gate.acquire(blocking=False)` | 第 3 个用户立即失败，不排队 |
| 客户端固定 3 秒重试 | `QueryApi.queued` 遇 429/503 `Thread.sleep(3000)`，最多 10 次 | 拥塞时 30 秒内反复打；每次重试还可能新建 TLS |
| 全局串行 | `Semaphore(1)`，一个 App 同时只发一个查询 | 玩家页的构筑/录像页签懒加载，切页签时串行；冷查询时体感很慢 |
| 自签信任 | `QueryHttp` 的“信任自签”是 `checkServerTrusted` 空实现 + `hostnameVerifier` 恒真 | 可用，但任何证书都能通过；公网分发有 MITM 风险 |
| 卡图用原图 | `DeckThumbs` 用 `…/pics/<code>.jpg`，未加 `!thumb2` | 前百卡墙每张可能 60–90 KB；100 张就是数 MB 手机流量（走 CDN，不占服务器出口） |

### 3.3 PC v1.5

| 现象 | 代码事实 | 后果 |
|---|---|---|
| 首次打开录像库慢 | `after(200, self._search(1))`；服务端冷索引约 5 秒 | 窗口先显示“正在检索”，不是 UI 卡死；第二次 <0.5 秒 |
| 下载慢 | 服务端 200 KiB/s 全局桶 | 全库约 33 秒起；这是设计限速，不是故障 |
| 503 busy | 4 路下载/2 路检索满 | 客户端提示“服务器繁忙”，需等 |
| 无连接池 | `urllib.request.urlopen` 每次新建 TCP | 心跳 10 秒一次，影响小；高延迟链路每次多 1 RTT |
| 同 IP 限制 | 服务端按公网 IP：单 IP 7、多 IP 每 IP 6 | 同一 NAT 下多台 PC/手机共享 6–7 路，容易“领不到任务” |
| 同名 worker | 两台机器填同一个客户端名称会互相覆盖 active | 表现为任务丢失/重复；必须唯一 |

### 3.4 服务端

| 瓶颈 | 证据 | 影响 |
|---|---|---|
| CPU | 8 局在录 collector 约 109%；web 限 1 核；重查询 5–38 秒 | 1 个重查询（约 1 核）+ 8 局录制（约 1.09 核）已超过 2 核；第二个查询在 `_compute_lock` 下主要排队，不是并行算 |
| 内存 | 8 局在录 available 约 266 MB；web 峰值 400+ MB；卡片报告峰值 250–292 MB | 再叠加查询解析/上传缓冲就可能 OOM |
| WAL | 曾 10.57 GB；长读事务会钉住快照，checkpoint 无法 reset | 磁盘满 → `database is locked` → collector 退出 |
| SQLite 锁 | 11-06 05:36/05:58 两次 `database is locked` | 写连接 busy_timeout 已加到 30 秒，但长读仍会拖 |
| GIL | `/watch-api`、`/query-api` 都在 collector 进程；重计算在 web，但 JSON 解析/封装/缓存键在 collector | 查询体越大，collector 的 GIL 占用越明显；上传 sha256 也会和录制抢 |
| status O(N) | `snapshot()` 遍历所有 worker + 已认领 job | 在线端越多，每次心跳越贵 |
| 上传整包读内存 | `body = self.rfile.read(length)`，上限 4 MB | 20 个并发就是 80 MB 瞬时 |
| 线程无上限 | `ThreadingHTTPServer` 每连接一线程 | 异常客户端/重试风暴会堆线程 |

---

## 4. “服务器炸”的五条故障链

### 链 A：安卓查询 → 出口打满 → 心跳排队

```text
10 个安卓用户同时打开卡片页
  → 10 × 563 KB 未压缩 ≈ 5.6 MB
  → 3 Mbps 出口需约 15 秒
  → 同一时间的心跳/claim/上传排在后面
  → 客户端以为网络慢，重试
  → 更多请求
```

### 链 B：重查询 → 2 核占满 → 录制/心跳超时

```text
1 个卡片统计 5–38 秒（约 1 核）
  + 8 局录制（约 1.09 核）
  → 2 核已满
  → collector 的 HTTP 线程/录制线程拿不到 GIL
  → 心跳延迟、观战 socket 读慢
  → 客户端重连/重新 claim
```

### 链 C：长读事务 → WAL 膨胀 → 磁盘满 → collector 崩

```text
重查询持有读快照（几秒到几十秒）
  → WAL 无法 checkpoint/reset
  → WAL 从 128 MB 涨到 GB 级（历史 10.57 GB）
  → 磁盘只剩 14 GB
  → SQLite 写入报 database is locked / disk I/O error
  → collector 退出（systemd 拉起，但当前录制中断）
```

### 链 D：上传突发 → 内存峰值 → OOM

```text
20 个客户端同时上传 4 MB（异常/大证据）
  → 服务端每个请求 read(4MB) + sha256 + write
  → 80 MB 瞬时 + Python 对象开销
  → available 从 266 MB 继续下降
  → OOM killer 选中 web/collector
```

### 链 E：429/503 → 固定重试 → 重试风暴

```text
查询并发 2 满 → 429
  → 安卓固定 3 秒重试，最多 10 次
  → 30 秒内每个用户多打 10 次
  → 每次可能新建 TLS
  → 服务端更忙
```

> 这五条链不需要同时发生。历史上链 C 单独就足以让整机不可用；链 B+D 在 2C2G 上很容易叠加。

---

## 5. 当前 2C2G / 3 Mbps 的容量上限（规划值，不是承诺）

| 场景 | 录制 | 观战端 | 查询用户 | 下载 | 判断 |
|---|---:|---:|---:|---:|---|
| 现状基线 | 6–8 | 5–10 | 1–2 | 偶尔 | 可用，但内存紧 |
| 直接把安卓 1.9.1 放给 10 人 | 8 | 10 | 10 | 1 | **高风险**：出口/CPU/429 |
| 做完 P0（gzip/status/退避） | 8 | 30 | 15 | 1 | 可运行，需监控 |
| 做完 P1（query 移出 collector） | 8 | 50 | 20 | 2 | 可运行，接近上限 |
| 4C4G + 5–10 Mbps + CDN | 12–16 | 100 | 50 | 4 | 目标形态 |

这些数字是**按请求率、响应体积和历史资源峰值推算的规划值**，不是压测结论。上线前必须按第 9 节做一次受控压测。

---

## 6. 方案（按优先级）

### P0：今天/本周就能做（配置 + 小改，风险低）

#### P0-1 给 8443 和 8787 的 JSON 开 gzip

nginx 两个 server 块都加（或 include 现有 `statistics-gzip.conf`）：

```nginx
gzip on;
gzip_comp_level 1;
gzip_min_length 1024;
gzip_vary on;
gzip_types application/json text/css application/javascript text/plain image/svg+xml;
```

先 `nginx -T` 看现有指令，合并而不是重复；同一层级重复 `gzip`/`gzip_types` 可能 `nginx -t` 报错。改完 `nginx -t && systemctl reload nginx`。

验证：

```bash
curl -s -H 'Accept-Encoding: gzip' -o /dev/null \
  -w 'size=%{size_download} time=%{time_total}\n' \
  -H "Authorization: Bearer <测试令牌>" \
  'https://101.201.108.188:8443/query-api/top100'
```

预期：`Content-Encoding: gzip`，体积从 ~71 KB 降到 ~13 KB。**这是投入产出比最高的一项。**

#### P0-2 安卓心跳不再每 10 秒拉全量 status

改 `WatchClient.kt` 心跳循环：

```kotlin
// 现在：每 10 秒 status + heartbeat
// 建议：heartbeat 每 10 秒；status 每 60 秒或只在“观战”页可见时拉
```

或者服务端把 `/watch-api/status` 对设备令牌改成：

```json
{"ok":true,"online":12,"pending":3,"claimed":9,"self":{"worker":"android-x","active":1}}
```

完整 `workers/rooms/ips` 只给管理令牌或 `?full=1`。这样 status 从 O(N) 变成 O(1)，同时避免泄露其他设备公网 IP。

#### P0-3 上传加并发闸门 + 流式落盘

```python
UPLOAD_SLOTS = threading.BoundedSemaphore(4)

if not UPLOAD_SLOTS.acquire(blocking=False):
    self._send(503, dict(ok=False, error="busy"), headers={"Retry-After": "5"})
    return
try:
    # 64 KB 块读，写临时文件，边写边 sha256
finally:
    UPLOAD_SLOTS.release()
```

同时把控制请求体上限从 8 MB 降到 64 KB（`MAX_BODY`），上传仍保留 4 MB。这样 20 个并发上传不会瞬时占 80 MB。

#### P0-4 查询响应加缓存头

对只读、非个性化接口：

| 接口 | 建议 |
|---|---|
| `/query-api/top100` | `Cache-Control: private, max-age=60` |
| `/query-api/charts/pie` | `private, max-age=300` |
| `/query-api/card/{code}` | `private, max-age=600` |
| `/query-api/player/{name}/decks` | `private, max-age=300` |
| 登录/订阅/me | 保持 `no-store` |

安卓 `QueryApi` 再加一层内存 TTL（前百 60 秒、卡片 10 分钟），避免来回切页重复拉。OkHttp 默认没有磁盘缓存；要么加 `Cache`，要么用内存 TTL。

> 服务端 `query_core` 已对 roster / decks / card_metrics 做 300 秒内存缓存；这里补的是 **HTTP 缓存头 + 客户端 TTL**，让同一设备 5 分钟内不重复下载完整 JSON。没有这一步，计算可以复用，但 563 KB 仍每次走出口。

#### P0-5 安卓客户端小改

1. `WatchApi` 每次调用使用独立 `OkHttpClient` 超时（或 `Call.timeout()`）：
   - status：5 秒
   - heartbeat：10 秒
   - claim：`wait + 10` 秒
   - upload：60 秒
2. 429/503 改指数退避 + 抖动：`1s, 2s, 4s, 8s`，上限 15 秒；不要固定 3 秒 ×10。
3. 卡组缩略图改用 `!thumb2`：
   ```kotlin
   private const val CDN_THUMB = "https://cdn.233.momobako.com/ygopro/pics/%d.jpg!thumb2"
   ```
   前百卡墙/卡组头部用 3.5 KB 缩略图，点进卡片详情再加载原图。
4. 心跳/claim 加 0–2 秒随机抖动，避免整点同时打。
5. UA 改成 `MoeCardWatch/${BuildConfig.VERSION_NAME}`，便于排障。

#### P0-6 PC v1.5

1. 录像库首次打开显示“首次建索引约 5 秒”，不要只显示“正在检索”。
2. 503 `busy` 自动退避 3–5 秒重试一次；不要连续点。
3. 下载全部前先提示“会占用约 1.6 Mbps，期间网页/查询会变慢”（已有类似文案，可加粗）。
4. 同一公网 IP 下不要跑多台同 worker 的客户端。

### P1：下一次发布（服务端小重构，收益最大）

#### P1-1 把 `/query-api` 移出 collector（首选）

现状：8443 → nginx → **collector:8791**。查询的 JSON 解析/编码、认证、缓存都在 collector 进程里，和录制抢 GIL。

建议：

```text
8443 → nginx → ygo-query-api:8793 → web:8788 portal
```

- 新进程只加载 `query_api`、`query_auth`、`query_core`，不加载录制模块。
- 仍用 `data/query-auth.sqlite3` 和 `bot.sqlite3` 只读连接。
- systemd：`MemoryHigh=300M`、`MemoryMax=380M`、`CPUQuota=80%`、`Restart=always`。
- 回滚：nginx 指回 8791，停新服务。

这一步能把“查询把 collector 拖死”的概率大幅降低；即使查询很重，也只影响查询自己。

#### P1-2 查询连接 keep-alive

```python
# query_api._query_dispatch 里删除：
self.close_connection = True
# 改为：
self.close_connection = False
self.connection.settimeout(30)
```

nginx 上游：

```nginx
upstream ygo_query {
    server 127.0.0.1:8793;
    keepalive 16;
}
proxy_http_version 1.1;
proxy_set_header Connection "";
```

注意：keep-alive 会占用服务端线程；配合 `ThreadingHTTPServer` 的 `daemon_threads` 和 30 秒超时，20–30 个查询客户端没问题。收益：一个玩家页 4 个请求从 4 次 TLS 握手降到 1 次，移动网络省 0.3–1 秒。

#### P1-3 查询排队而不是立刻 429

```python
if not self.server.query_gate.acquire(timeout=2.0):
    self._send(503, {"ok": False, "error": "busy"}, headers={"Retry-After": "2"})
    return
```

2 秒的等待能吸收大部分瞬时并发；仍然满才 503。客户端只对 503 退避，不再对 429 固定重试。

#### P1-4 WAL 与长查询保护

1. 查询连接：
   ```sql
   PRAGMA query_only=ON;
   PRAGMA cache_size=-16000;   -- 约 16 MB，别和 page cache 抢
   PRAGMA busy_timeout=30000;
   ```
2. 单条查询加 `progress_handler`，超过 10 秒中止：
   ```python
   conn.set_progress_handler(lambda: 1 if time.monotonic() - t0 > 10 else 0, 10000)
   ```
3. 低峰期（无录制）执行一次 `wal_checkpoint(TRUNCATE)`；不要在有长读时硬来。
4. 告警阈值从 WAL > 2 GB 下调到 **> 512 MB**；磁盘可用 < 8 GB 告警（已有）。
5. 不在生产上对 800 MB 库跑 `PRAGMA integrity_check`（历史已导致 SSH 卡顿）。

#### P1-5 内存/CPU 保护

给 collector 和 web 加 systemd 限制（按实际 cgroup 现状调整，不要照抄）：

```ini
# ygo-collector.service.d/limits.conf
[Service]
OOMScoreAdjust=-500
CPUWeight=200
MemoryHigh=700M
MemoryMax=850M

# ygo-query-api.service
[Service]
OOMScoreAdjust=200
CPUQuota=80%
MemoryHigh=300M
MemoryMax=380M
```

- 加 2 GB swap（或 zram）：`fallocate -l 2G /swapfile; mkswap /swapfile; swapon /swapfile; vm.swappiness=10`。
- swap 在云盘上会有 I/O 抖动，但比 OOM 直接杀 collector 好；监控 `si/so`。
- `MemoryMax` 不要设得太紧，否则会触发 cgroup OOM；先用 `MemoryHigh` 压回收，观察一周再收紧。

#### P1-6 上传/控制面隔离

如果短期不拆 watch-api，至少：

- `MAX_BODY = 64 * 1024`（控制请求）。
- 上传信号量 4，满返回 503 + `Retry-After`。
- `status` 对设备令牌返回聚合值（P0-2）。
- 每设备令牌加简单的日上传配额（如 500 MB/天）和并发 1，防止单客户端刷盘。

### P2：中期（花钱/架构）

1. **升配 4C4G**：CPU/内存翻倍，是最可靠的“服务器不炸”。配合 5–10 Mbps 出口，能覆盖 50–100 个查询用户。
2. **域名 + 正规 TLS**：把 `101.201.108.188` 换成域名，用 DNS-01 签 Let's Encrypt（不依赖 80 端口）；nginx 开 HTTP/2。好处：防火墙更友好、证书可校验、安卓不用“信任全部”、支持多请求复用。
3. **CDN/OSS 分流**：卡图已经在 momobako CDN；把网页静态资源、录像 zip 放 OSS/CDN，服务器只出 JSON。
4. **读副本/快照库**：重统计查询走只读副本或每日快照，避免长读钉住生产 WAL。
5. **受控压测**：见第 9 节；不要拿生产 8787 直接压。

---

## 7. 安卓端上线步骤（从 GitHub 到朋友手机）

### 7.1 构建与签名

```bash
export JAVA_HOME="D:/dev/jdk-17.0.2"
export ANDROID_HOME="D:/android-sdk"
export PATH="/d/gradle-8.7/bin:$JAVA_HOME/bin:$PATH"

cd .tmp-android-latest
gradle :app:testDebugUnitTest :app:assembleDebug --console=plain
```

- 分支 HEAD `6c17e4e`，`versionName 1.9.1`；`debug` 包名带 `.debug`，用默认 debug keystore。
- **分发给朋友不要用 debug 包**：在 `app/build.gradle` 加 release signingConfig，用自己的 keystore；以后升级必须同一签名。
- 如果之前装的是别人签名的包（例如 1.0.2 / 1.0.5 候选），签名不同不能覆盖；要么用原签名重签，要么卸载重装（会丢本地配置/录像）。

### 7.2 服务端准备

1. 私聊机器人发“令牌分发”，拿到：
   - 服务器地址（`http://101.201.108.188:8787`）
   - `wt_` 令牌
   - 绑定的客户端名称（如 `android-张三`）
2. 确认该 QQ 在保密名单内；令牌 30 天有效，泄露/换设备要重发。
3. 不要在多个设备用同一个 worker 名；不要用服务器 `config.json` 的萌卡账号。

### 7.3 App 配置

| 项 | 值 |
|---|---|
| 观战服务器 | `http://101.201.108.188:8787` |
| 接口令牌 | `wt_...`（不是 QQ 密码） |
| 客户端名称 | 与令牌绑定的一致 |
| 萌卡账号 | 自己的账号，一行一个；一个账号一路 |
| 查询服务器 | `https://101.201.108.188:8443` |
| 接受自签证书 | 打开（服务器换正式证书后可关） |
| 查询登录 | QQ 号 + 机器人私聊发的激活码 |

### 7.4 手机设置

- 允许通知（前台服务常驻）。
- 忽略电池优化；小米/华为/OPPO/vivo 再开“自启动”。
- 允许后台数据；Wi-Fi 与移动数据都测一次。
- Android 14+ 前台服务类型 `dataSync`；关注 Android 15/16 对 `dataSync` 的时长限制，目标机型实测锁屏 2 小时。

### 7.5 验收清单

- [ ] `/watch-api/status` 能看到该 worker，IP 正确
- [ ] 领取任务 → 进房 → 收到 1 局录像 → 上传成功
- [ ] 服务端 `data/replays/<focus>/` 出现 `.yrp`，`replays`/`stat_games` 入库
- [ ] 查询登录成功；前百/卡片页能打开
- [ ] 锁屏 30 分钟仍在跑；Wi-Fi↔流量切换后自动恢复
- [ ] 杀进程后看门狗/自启动能拉起
- [ ] 日志无 token/账号密码

### 7.6 公网 IP 并发限制

服务端按公网 IP：单 IP 7、多 IP 每 IP 6。以下场景会“领不到任务”：

- 同一个家里/公司 Wi-Fi 下多台手机/PC；
- 同一个 CGNAT 出口（部分移动网络）。

处理：错开网络、减少同时在线，或向管理员申请调整（但这是平台风控口径，不建议盲目放大）。

---

## 8. PC v1.5 上线步骤

1. 解压**整个文件夹**（不要只拷 exe，`_internal` 是运行时依赖）。
2. 双击 `MoeCardWatch.exe`；SmartScreen 提示时“更多信息 → 仍要运行”。
3. 填服务器、`wt_` 令牌、唯一客户端名称、萌卡账号。
4. “测试连接” → “验证账号” → “开始观战”。
5. 录像库：
   - 首次打开等 5 秒建索引；之后 <0.5 秒；
   - 下载限速 200 KB/s，全库约 33 秒起；
   - 503 busy 等几秒再试。
6. 不要把 `data/` 目录发给别人（含日志、录像、账号名）。
7. 同一台机器不要开两个实例；同一公网 IP 下注意 6–7 路上限。

---

## 9. 监控与受控压测

### 9.1 必须看的指标

| 层 | 指标 | 建议阈值 |
|---|---|---|
| 整机 | `available` | > 300 MB |
| 整机 | PSI `avg300` | < 30% |
| 整机 | CPU idle | > 20% |
| 磁盘 | `/opt` 可用 | > 8 GB |
| WAL | `bot.sqlite3-wal` | < 512 MB |
| 服务 | collector/web/query/replay NRestarts | 不增长 |
| 服务 | OOM kill | 0 |
| nginx | 429/5xx 比例 | < 1% |
| 观战 | 心跳成功率 | > 99% |
| 观战 | claim p95 | < 1 秒 |
| 观战 | 上传成功率 | > 99% |
| 查询 | 热查询 p95 | < 1 秒 |
| 查询 | 冷查询 p95 | < 10 秒（可接受旧结果） |
| 下载 | 503 busy 比例 | < 5% |

### 9.2 压测方法（不要直接压生产）

- 观战：用仓库自带 `tools/watch_capacity.py` 对**专用测试接收端**压，不要指向 8787，不要用真实 `wt_` 令牌。
- 查询：在低峰、无录制窗口，用 2–3 个测试账号对 8443 发 1/2/4 并发，记录 p95、429、`available`、WAL；一旦 `available < 300 MB` 或 WAL 快速上涨立即停。
- 安卓真机：至少 2 台不同厂商、Wi-Fi + 移动数据、锁屏 2 小时。
- 压测前备份；压测后检查 WAL/磁盘/服务重启次数。

---

## 10. 不要做的事

1. **不要为了“能多接几个人”直接把单 IP 并发从 6/7 调到 20。** 这是平台风控口径，不是服务器容量；调大只会让更多账号被限制/回放拒发。
2. **不要在 8 局在录时跑全库重统计/`integrity_check`/手工大备份。** WAL 和磁盘 I/O 会把 collector 拖死；历史已发生。
3. **不要重启 collector 来“试试”**：任务板会重置，客户端 report 409；除非确认无录制且用户同意。
4. **不要把 8791/8792 暴露到公网**：只经 nginx；8443 的 `/query-api/admin` 必须保持 404。
5. **不要长期用“信任全部证书”**：自签 + trust-all 只适合内测；公网分发要正规证书或证书 pin。
6. **不要给 `http.keepAlive=false` 骗了**：它只影响 `HttpURLConnection`；OkHttp 的连接池不受影响。安卓观战/查询实际是复用的，不要以此为由关连接。
7. **不要给已经压缩的图片/zip 再 gzip**：只压 JSON/JS/CSS/HTML。
8. **不要把所有问题都归因于“带宽不够”**：本次多数“卡”是未压缩 JSON、429 固定重试、status O(N)、collector 抢 GIL；先做 P0/P1 再考虑升带宽。

---

## 11. 证据与文件索引

| 主题 | 文件 |
|---|---|
| 服务拓扑/端口/基线 | `docs/core/ARCHITECTURE.md`、`docs/core/OPERATIONS.md` |
| 2C2G 内存事故、WAL 10.57 GB | `docs/topics/ALERTING_AND_WAL_20261106.md` |
| 网页重查询耗时/内存上限 | `docs/wrapup/WEB_PERFORMANCE_NIGHT_20261106.md` |
| 查询接口契约/并发/限速 | `.tmp-ops/query-merge-20261105/docs/topics/QUERY_API.md` |
| 安卓接口契约 | `.tmp-ops/query-merge-20261105/docs/ANDROID_CLIENT.md` |
| 安卓最新源码 | `.tmp-android-latest`（`6c17e4e`） |
| 安卓心跳/claim | `.tmp-android-latest/.../domain/WatchClient.kt` |
| 安卓查询客户端 | `.tmp-android-latest/.../query/net/QueryApi.kt`、`QueryHttp.kt` |
| PC 观战循环 | `clients/MoeCardWatch/app/client.py` |
| PC 录像库 | `clients/MoeCardWatch/app/replay_browser.py`、`replay_api_client.py` |
| 查询服务端 | `.tmp-ops/query-merge-20261105/bot/query_api.py` |
| 录像库服务端 | `replay-api/bot/replay_api.py` |
| nginx 模板 | `.tmp-ops/query-merge-20261105/deploy/nginx-*.conf`、`replay-api/deploy/nginx-replay-api.conf` |

---

## 附：三张速查表

### A. 先做哪几项

| 顺序 | 动作 | 预期收益 | 风险 |
|---:|---|---|---|
| 1 | 8443/8787 JSON gzip | 查询流量降 15–25× | 极低 |
| 2 | 安卓 status 改 60s/聚合 | 控制面降 50%+，status O(1) | 低（客户端发版） |
| 3 | 上传并发 4 + 流式落盘 | 防 80 MB 内存峰值 | 低 |
| 4 | 查询 503 排队 2s + 客户端退避 | 少一次重试风暴 | 低 |
| 5 | query-api 移出 collector | 录制不再被查询拖死 | 中（要新服务） |
| 6 | 4C4G + 5–10 Mbps | 容量翻倍 | 花钱 |

### B. 一句话回答“为什么安卓端比 PC 端更吃服务器”

> PC v1.5 只领任务、传 5 KB 录像、偶尔下载；安卓 1.9.1 还带一整套统计查询 UI，单次卡片页最多拉 563 KB JSON，且服务端 HTTP 层未压缩、只发 `no-store`（`query_core` 有 30–600 秒内存缓存）、每请求关连接。**安卓端的主要负载在查询面，不在观战面。**

### C. 一句话回答“服务器怎么才不炸”

> 把重查询从 collector 进程拿出去，给上传/查询加并发和内存上限，别让 WAL 再涨到 GB 级；预算允许就升 4C4G + 5–10 Mbps。**先做隔离和限额，再谈扩容。**
