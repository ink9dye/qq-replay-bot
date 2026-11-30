# 安卓带宽/访问补丁（基于 GitHub `usertools_android@6c17e4e` / v1.9.1）

日期：2026-11-06。**候选补丁已构建 debug APK、单测通过；未安装真机、未改生产。**

## 0. 唯一候选版本（避免旧 SHA 混淆）

- **最终唯一候选**：`exports/bandwidth-android-20261106.patch`
  - SHA256 `07050D2EC663FDBB3FA8E2A22FF295137EB994CAE7D83706B4BB9A192C81186A`
  - 7 文件，221 insertions / 51 deletions
  - 在干净 worktree `6c17e4e` 上 `git apply` 成功；构建副本 7 文件 SHA256 与工作树逐一相同。
- 早期报告里的 `D5A0…` / `C4C7…` / 136 / 146 行是过程版本，已作废：
  - 第一版含 `DeckThumbs !thumb2`（后按冻结要求撤回）；
  - 第二版加入 status 独立协程、upload/report no-retry、QueryHttp callTimeout、Retry-After/查询代次；
  - 最终版再加入“30s 预算包含排队/请求/退避 + 单次调用取剩余预算”、OkHttp 写请求 no-retry/无重定向、重复 `start()` 保护。
- 后续只使用 `07050D…` 这个补丁和 `MoeCardWatch-v1.9.1-bandwidth-debug.apk`，不要再用旧 SHA。

## 1. 基线

- 仓库：`ink9dye/qq-replay-bot`，分支 `usertools_android`，HEAD `6c17e4e`（`versionName 1.9.1`）。
- 工作副本：`.tmp-android-latest`（shallow clone）。
- 补丁：`exports/bandwidth-android-20261106.patch`（UTF-8、无 BOM，SHA256 `07050D2E…C81186A`，`git apply --check -R` 通过）。
- 服务端：nginx JSON gzip 已于上一轮应用（只 reload）；19:17 实测 `/query-api/top100` 从 71–74 KB 降到 **14.4–14.5 KB**。

## 2. 改了什么（7 个文件）

| 文件 | 改动 | 目的 |
|---|---|---|
| `domain/WatchClient.kt` | status 独立协程，每 **60 秒**一次；heartbeat 独立协程，10 秒 + 0–2 秒抖动；claim 204 后 0.8–1.5 秒抖动；增加重复 `start()` 保护 | status 慢/失败不再串行拖住 heartbeat；避免同一实例叠出多条轮询 |
| `net/Http.kt` | 新增 `writeClient`：关闭 OkHttp 连接失败重试、HTTP/HTTPS 自动重定向 | upload/report 的 body 不会被底层再发一次 |
| `net/WatchApi.kt` | 真正使用 `readTimeout`：status 6s、heartbeat 10s、claim `wait+12s`、upload 60s、report 15s；upload/report 只发 1 次并使用 `writeClient` | 旧实现参数标 `UNUSED`，统一吃 120s 读超时；写请求不在 HTTP 层重放 |
| `query/net/QueryHttp.kt` | connect 10s、read 35s、write 30s、**callTimeout 50s**；新增写请求专用 no-retry client | 单次查询有总上限；登录/订阅/登出不被 OkHttp 自动重试/重定向 |
| `query/net/QueryApi.kt` | **30s 从进入 queued 开始算**，包含等闸门、请求本身和退避；单次调用超时取剩余预算（≤50s）；429/503 指数退避 1/2/4/8s、最多 5 次；优先 `Retry-After`；写请求不自动重放；重试前检查查询代次 | 预算结束后不再启动新尝试；在途请求由剩余预算/50s 硬上限终止 |
| `query/net/QuerySession.kt` | 新增查询代次与 `cancelPending()` | 页面退出/改条件后旧查询不再继续重试 |
| `ui/AppRoot.kt` | 返回、打开详情、切换根页面时调用 `cancelPending()` | 退出页面后不再叠加旧查询 |

## 3. 预期收益

### 3.1 控制面

- 单客户端 status：`1/10s → 1/60s`，约降 **83%**。
- status 与 heartbeat 拆成两条协程后，status 最多 6s×2 次超时也不会把 heartbeat 拖过 45s TTL。

| 规模 | 旧 status 出口（按实测 6.6 KB/次） | 新 status 出口 |
|---|---:|---:|
| 20 客户端 | 约 13.2 KB/s（0.11 Mbps） | 约 2.2 KB/s（0.02 Mbps） |
| 50 客户端 | 约 33 KB/s（0.26 Mbps） | 约 5.5 KB/s（0.04 Mbps） |
| 100 客户端 | 约 66 KB/s（0.53 Mbps） | 约 11 KB/s（0.09 Mbps） |

> 实测 `status` 为 6,674 B（workers=8、claimed=13）。如果涨到 100 workers/50 rooms，单次约 22 KB，100 客户端旧约 1.76 Mbps、新约 0.29 Mbps；实际随在线端/房间数变化。

### 3.2 重试与等待

- 只读 429/503：最坏等待从 `10×3s = 30s` 降到 `1+2+4+8 = 15s`，请求次数 10→5。
- **30s 预算从进入 `queued` 开始算**：包含等闸门、每次请求本身和退避。每次调用超时取“剩余预算”和 50s 的较小值，所以预算到点后不会再发新请求；在途请求最多被 `callTimeout`/剩余预算终止。
- 若服务端带 `Retry-After: N`，客户端至少等 N 秒；若剩余预算不够，直接提示“建议 N 秒后重试”，不硬等。
- 写请求（login/refresh/logout/subscribe/unsubscribe）不自动重放，避免激活码/令牌/订阅重复提交。

### 3.3 未包含：缩略图 `!thumb2`

之前补丁里把 `DeckThumbs` 改成 `...jpg!thumb2`。按本轮要求，卡图取源/加载/缓存策略仍在冻结范围，**该改动已从主补丁移除，未应用**。若以后明确授权，它能把前百卡墙首屏 CDN 流量从约 0.6–1.8 MB 降到 35–70 KB；但这是第三方 CDN 流量，不是服务器 3 Mbps 出口。

## 4. 没有改什么

- 不改观战协议、录像拆分、证据字段、局次匹配、上传顺序。
- 不改查询接口、统计口径、缓存内容、Side/命名算法。
- 不改卡图取源/缓存策略；不改证书校验；不新增信任全部证书。
- 不改服务端代码/配置。

## 5. 构建与测试（已实际执行）

工具链（复用 JDK 17，未装 Android Studio）：

- JDK `17.0.20.1`（本机已有）
- Gradle `8.7`（`.toolchain/gradle-8.7`）
- AGP `8.5.2`、Kotlin `1.9.24`（工程原版本，未升级）
- Android SDK：`compileSdk 34` 平台 + `build-tools 34.0.0`（`D:\dsh-sdk`）
- Gradle 缓存：`D:\dsh-gradle-home`
- 构建副本：`D:\dsh-build\project`（ASCII 路径，避免 AGP 的非 ASCII 路径检查）

命令：

```bash
gradle -p D:\dsh-build\project :app:testDebugUnitTest :app:assembleDebug \
  --no-daemon --console=plain --stacktrace
```

结果：

- `BUILD SUCCESSFUL in 2m 18s`，43 tasks executed。
- 单测：**现有 3 个套件 / 43 项 / 0 failures / 0 errors / 0 skipped**（ProtocolTest 22、QueryParseTest 19、ReplayDecodeTest 2）。这些是协议/查询解析测试，不专门覆盖新增的重试/超时逻辑；该逻辑只做了编译和 Python 模型复算。
- APK：`exports/MoeCardWatch-v1.9.1-bandwidth-debug.apk`（17,279,197 B，SHA256 `B2B9BD94…94DA85`）。
- 包名 `com.moecard.watch.debug`，versionCode 15 / versionName 1.9.1，minSdk 26 / targetSdk 34。
- Kotlin 编译只有既有 warning（`WatchClient.kt:792 room 未使用`、`Spectator.kt:78 outcome 冗余`、`WIFI_MODE_FULL_HIGH_PERF` 弃用），无新增错误。

未做：真机安装、锁屏、断网恢复、页面切换的真机验收。

最低真机验收：

- [ ] 安装测试 APK，填服务器/令牌/客户端名称，测试连接
- [ ] 开始观战：claim、进房、心跳正常；服务端 `/watch-api/status` 能看到该 worker
- [ ] 查询页：前百、玩家、卡片能打开；快速切页不叠加旧请求
- [ ] Wi-Fi/流量切换后观战连接恢复，心跳不断
- [ ] 锁屏 30 分钟，服务端仍显示在线；日志无“5 分钟无心跳”
- [ ] 服务端重启/503 时最多 5 次退避，尊重 `Retry-After`

## 6. 应用与回滚

候选 APK（debug 签名，可直接安装到 Android 8+）：

`exports/MoeCardWatch-v1.9.1-bandwidth-debug.apk`

源码补丁：

```bash
git apply exports/bandwidth-android-20261106.patch
```

回滚：

```bash
git apply -R exports/bandwidth-android-20261106.patch
```

或 `git checkout -- <7 个文件>`。

签名兼容性：

- 新 APK 证书 SHA-256 `c271c797…625758b8`，与 `exports/android-evidence-20261105/MoeCardWatch-Android-v1.0.5-debug.apk` 相同，可直接覆盖该版本。
- 与 `Downloads/...v1.0.2-debug.apk.1` / `v1.0.0.apk.1` 的 `49c5c9ec…` **不同**，不能覆盖安装；需要卸载（丢配置）或用原签名重签，本轮没有原私钥。
- 没有找到 1.9.1 正式 APK/签名证书，不能确认手机上现有 1.9.1 的签名；安装前先核对包名/签名。
- 包名是 `com.moecard.watch.debug`；若手机装的是 release 包 `com.moecard.watch`，测试 APK 会并存，配置不共享。

## 7. 访问链路核对（只读，未改配置）

| 链路 | 当前地址/配置 | 代码/运维事实 | 结论/缺口 |
|---|---|---|---|
| 安卓观战 | `http://101.201.108.188:8787/watch-api/*` | `WatchApi.base()` 无 scheme 时补 `http://`；`network_security_config` 允许明文；nginx 8787 → 8791 | 可用；明文 HTTP、硬编码 IP、非标端口，部分网络可能拦；无域名/证书 |
| 安卓查询 | `https://101.201.108.188:8443/query-api/*` | `AuthStore.DEFAULT_SERVER` 固定该值；nginx 8443 自签证书；`QueryHttp` 默认 `trustSelfSigned=true` 且 trust-all | 可用；证书校验被放宽，不能长期依赖；需域名/证书或证书 pin |
| PC 录像库 | `http://101.201.108.188:8787/replay-api/*` | 同一个 `wt_` 设备令牌；nginx 8787 → 8792 | 可用；同 8787 的 HTTP/端口问题 |
| 错误提示 | — | 503 改为“服务器暂时不可用（503）”；429 改为“请求过于频繁”；订阅 403 明确“无权限” | 与状态码一致；分享链接 503 的真实原因仍由服务端日志决定 |

未做：不改 8787/8443、不加信任全部证书、不暴露 8791/8792、不改 nginx/证书。

## 8. 待验证/缺口

- APK 已构建，但**未真机安装/验收**；测试 APK 是 debug 签名，只适合测试，不是正式发布签名。
- 8443 仍是自签证书 + IP 直连；`QueryHttp` 的“接受自签证书”开关仍是 trust-all。正式解决需要域名/证书或证书 pin，本轮未改。
- 8787 仍是明文 HTTP；部分网络可能拦非标端口，本轮未改。
- 页面退出只能阻止“后续重试”，不能中断已经在途的 OkHttp 调用（阻塞式 API 的限制）；彻底解决需 suspend 化 + `Call.cancel()`。
- Upload/report 的**底层**重试/重定向已关闭；`WatchClient.uploadWithRetry` 的显式 pending 补传仍保留。服务端 `replays` 有 `UNIQUE(digest, focus_player)`，重复上传不会重复入统计，但可能在磁盘留下重复文件；若要求磁盘也严格幂等，需要服务端接收去重，另开范围。
- `/query-api/player/*/replays` 的 503 是服务端分享链接问题，与本补丁无关，按用户要求等待明日日志。
