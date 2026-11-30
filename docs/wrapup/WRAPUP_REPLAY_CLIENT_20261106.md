# 本对话收尾：安卓带宽补丁 + 查询延迟诊断 + 录像 503 修复（2026-11-06）

> 本文只记录本对话（安卓构建 → 查询慢诊断 → 录像修复 → 订阅权限）的结论。
> 仓库里另有一份 `docs/wrapup/WRAPUP_20261106.md`（23:34，另一个对话的全局收尾），
> 两份范围不同，不要互相覆盖。

## 0. 一句话结论

- **录像 503 已修复并部署**：不再创建公开分享链接，改为查询 API 认证下载 + 5 小时签名 URL；新/旧安卓都兼容。
- **当前生产正常**：`/query-api/player/久 远/replays` 200 / 164 条；签名下载 200 / 685B；`share_links` 停在 498 不再增长。
- **发现并修复了一次覆盖回归**：23:29 另一个部署把旧 `query_core.py` 盖回来，23:31–23:33 又 503；23:35 已把“推测 Side”改动和录像修复合并后重部署。
- **安卓带宽补丁已构建、43 项单测通过，但 APK 未真机安装**；构筑冷计算、query API keep-alive 仍未做。

## 1. 本对话交付物

| 交付 | 位置 | 状态 |
|---|---|---|
| 安卓带宽/访问补丁 | `exports/bandwidth-android-20261106.patch` | 7 文件 221+/51-，SHA256 `07050D2E…C81186A`；干净应用 `6c17e4e` |
| 安卓测试 APK | `exports/MoeCardWatch-v1.9.1-bandwidth-debug.apk` | 17,279,197 B，SHA256 `B2B9BD94…94DA85`；debug 签名，**未装真机** |
| 安卓单测 | `workflow-results/bandwidth-20261106/` | 43 项通过（Protocol 22 / QueryParse 19 / ReplayDecode 2） |
| 查询慢诊断 | `docs/archive/QUERY_LATENCY_DIAGNOSIS_20261106.md` | 只读测量 + 根因 |
| 录像修复文档 | `docs/archive/QUERY_REPLAY_AUTH_DOWNLOAD_20261106.md` | 设计、部署、回滚、实测 |
| 录像修复补丁 | `exports/query-replay-auth-download-20261106.patch` | 服务端 `query_api.py`/`query_core.py`（最终线上合并版） |

## 2. 查询慢：实测结论

不是 3 Mbps 带宽不够。

| 项目 | 实测 |
|---|---|
| `/statistics/api/build` 首次 | 灵sama **7,874ms**、亚翁 **3,467ms**、久 远 **2,078ms** |
| 同玩家第二次 | 2.5–3.5ms（300s 缓存） |
| 录像 SQL + 文件检查 | 217 行 SQL **16.9ms**；文件存在检查 **33.8ms** |
| 服务器 | available 768MB、load 0.68；top100 已 gzip 到 14KB |
| web 重启 | 20:30–21:11 多次显式重启，每次清空门户缓存 |
| Side 批次 | 每 10 分钟约 162s、峰值 255.8MB，和查询抢 2C2G |

结论：构筑慢主要是**冷计算 + web 重启清缓存 + Side 批次竞争**；录像慢主要是**分享链接 503 + 旧安卓 3 秒重试**，不是文件检查或带宽。

## 3. 录像 503：根因与修复

### 3.1 根因

- collector 的 `data/watch-config.json` 没有 `share.public_base_url`；
- `ShareApp.public_base_url=""`，`_replay_links` 创建链接后 `public=false`；
- 抛 `share_unavailable`，query_api 转 503（238ms、`query_unavailable`）；
- 每次 3 秒重试又 INSERT 一条 `share_links`（一度 444 条）。

### 3.2 最终方案

- 不建公开 `/s/` 链接；
- `player_replays` 返回 `link=None`、`items[].url` 指向 `GET /query-api/replay/<id>`；
- 新增认证二进制端点，校验查询令牌或 **5 小时 HMAC 签名**；
- 列表返回**绝对签名 URL**，例如：

```text
https://101.201.108.188:8443/query-api/replay/6217?exp=…&sig=…
```

这样：

- 新安卓“下载”带 Bearer；✅
- 新安卓“复制单条链接/浏览器打开”不带 Bearer，靠签名；✅
- 旧安卓 `downloadBytes()` 对绝对/相对都兼容；✅
- 不再依赖 `share.public_base_url`，不再写新 `share_links`；✅
- `link=None`，所以“复制目录链接”不显示；单条不受影响。

## 4. 当前生产状态（2026-11-06 23:36）

| 项 | 值 |
|---|---|
| `ygo-collector` | MainPID **576337**，NRestarts 0，2026-11-06 23:35:49 |
| `ygo-web` | MainPID 571265，23:14:32 |
| `query_api.py` | `1ABA31A50388A23D4CA97509DAEB9AD1B70E926AA076956AA68D723C49F288FD` |
| `query_core.py` | `7ED57E390DE6843BA3B4DE73E97D54822DAED1E645EB1860EC77897477EC19CE`（含推测 Side + 录像修复） |
| `share_links` | 498 条，最后创建 23:33:21；23:35 后不再增长 |
| 查询账号 | 2 个，2 个 `writes=1` |
| 录制状态 | `active_observations=0`（检查时） |
| 最新实测 | `/replays` 200 / 44,195B / 164 条 / `link=None`；签名下载 200 / 685B；篡改 sig 401 |

部署备份（最新）：

```text
/opt/ygobot/data/config-backups/query-replay-auth-20261106-1793979349/
```

## 5. 订阅权限

用户明确允许所有查询令牌用户订阅/取消订阅：

- 线上 `query.writes_enabled=true`；
- 2 个查询账号全部 `writes=1`（管理接口修改，立即生效，无需换令牌/重启）；
- 新增 `query_users_default_writes` 触发器，新账号自动 `writes=1`；
- 备份：`data/config-backups/query-auth-writes-20261106-213453/`、`query-auth.sqlite3.bak-20261106-213509`；
- watch `wt_` 令牌仍不能用于查询订阅（两套鉴权）。

## 6. 部署历史与覆盖事故

| 时间 | 事件 |
|---|---|
| 21:48 | 首版认证下载端点部署 |
| 21:51 | 补绝对 URL（新安卓复制/浏览器） |
| 21:54 | 补 5h HMAC 签名 URL，最终首版验证 |
| 23:29 | **另一个部署把旧 `query_core.py` 覆盖回来**（Side 改动） |
| 23:31–23:33 | 录像再次 503，`share_links` 444→498 |
| 23:35 | 合并“Side 推断 + 录像修复”后重部署，恢复 200 |

**教训/约束**：以后部署 `query_core.py` 必须用当前合并版 `7ED57E39…`，不能从旧 base/旧工作树整文件覆盖；否则录像会再次 503，并重新灌 `share_links`。

## 7. 回滚

```bash
BK=/opt/ygobot/data/config-backups/query-replay-auth-20261106-1793979349
cp -a "$BK/query_api.py" /opt/ygobot/bot/query_api.py
cp -a "$BK/query_core.py" /opt/ygobot/bot/query_core.py
python3 -m py_compile /opt/ygobot/bot/query_api.py /opt/ygobot/bot/query_core.py
systemctl restart ygo-collector
```

注意：回滚到 23:35 备份会把“Side 推断 + 录像修复”一起保留；若要回到更早版本，用对应时间戳备份，但会丢 Side 或录像修复。

## 8. 仍未做 / 风险

- **安卓 APK 未真机安装/验收**；debug 签名，不能覆盖 v1.0.2/v1.0.0 的旧证书。
- 构筑冷计算未改：首次 2–8 秒、web 重启清缓存、Side 批次竞争仍在；候选方向是 stale-while-revalidate、预热、keep-alive。
- query API 仍 `close_connection=True`，每请求新建 TLS；未做 keep-alive。
- `share_links` 498 条老数据仍在；不再新增，可以后清理。
- 新安卓签名 URL 5 小时有效；过期后刷新录像页重新生成。
- 未来任何部署若覆盖 `query_core.py`，录像修复会回退；必须核对当前 hash。
- 23:34 的 502 是当次 collector 重启窗口，不是当前状态；当前已 200。
- 玩家录像 503 的旧故障已修，但 `/query-api/player/*/replays` 之外的构筑/查询慢仍按第 2 节处理。

## 9. 用户下一步

1. 用新安卓端重新打开录像页，确认列表 164 条、单条下载/复制/浏览器正常。
2. 若仍 503：退出页面重进（丢掉失败状态），把时间、玩家名、状态码发回。
3. 后续部署前先核对 `query_core.py` 当前 hash `7ED57E39…`，避免再次覆盖。
4. 若要继续提速，下一项优先做 query API keep-alive / 构筑 stale 缓存，而不是再改录像。
