# 录像 503 的服务端修复：认证下载端点（2026-11-06）

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

**状态：已于 2026-11-06 21:48/21:51/21:54 部署并验证；新/旧安卓 APK 都不需要改。**

## 1. 解决什么

线上 `GET /query-api/player/<name>/replays` 长期 503（238ms、`query_unavailable`）：

- collector 的 `data/watch-config.json` 没有 `share.public_base_url`；
- `_replay_links` 先 `share.create_link`，再发现 `public=false`，抛 `share_unavailable`；
- 每次 3 秒重试又新建一条 `share_links`（已达 444 条）。

本候选**不再创建分享链接**：录像列表项的 `url` 改成查询 API 自己的认证下载地址：

```text
/query-api/replay/<replay_id>
```

服务端返回时会按请求的 `Host` 转成**绝对地址**，例如：

```text
https://101.201.108.188:8443/query-api/replay/6217
```

- 旧安卓 `downloadBytes()` 会给这个 URL 带 `Authorization: Bearer <查询令牌>`，并把它解析为 `base + path`，绝对/相对都兼容；
- **新安卓**的“复制链接 / 浏览器打开”直接用 `item.url`，所以必须是绝对地址，不能返回相对路径。

## 2. 代码改动

| 文件 | 改动 |
|---|---|
| `bot/query_core.py` | `player_replays()` 使用 `_replay_items()`：返回 `items[].url=/query-api/replay/<id>`、`link=None`，不再调用 `share.create_link`；新增 `replay_file(id)`，校验 14 天窗口 + `safe_replay_file` + `store.get_replay` |
| `bot/query_api.py` | 新增认证二进制路由 `GET /query-api/replay/<id>`：校验查询令牌，返回 `.yrp` 字节（`application/octet-stream`），不存在 404，越界/过期不返回；列表把 `url` 转成基于请求 Host 的绝对地址（localhost 直连时 http，公网 8443 时 https） |
| `tests/test_query_core.py` | 覆盖列表绝对 URL、`link=None`、下载端点 200/401/404、真实文件 |
| `tests/test_query_integration.py` | 更新缓存测试：录像项不再按用户隔离，可共享 30s 缓存 |

安全边界：

- 必须带查询 access 令牌；
- `replay_file` 只允许 `data/replays` 内普通文件；
- 14 天窗口与列表一致；
- 仍是查询 API 的只读下载，不写库、不建分享链接、不改统计口径。

## 3. 测试结果

- 干净 worktree（基线 `a5349ff`，`query_api.py`/`query_core.py` 与生产 SHA256 一致）应用 payload + tests：`apply=0`。
- `py_compile` 通过。
- `test_query_*.py`：**78 项通过**（含新增下载端点测试、列表绝对 URL 测试、原订阅/令牌/网关测试）。
- 生产数据只读验证（`data/replays` + 只读 `bot.sqlite3`）：
  - `久 远` 返回 **164** 条可下载录像，`link=None`；
  - 第一条 `url` 由服务端转成 `https://101.201.108.188:8443/query-api/replay/6217`，文件 685 B。

## 4. 实际部署记录（21:48/21:51/21:54）

- 21:48 首版部署；21:51 补“绝对 URL”；**21:54 补“5 小时 HMAC 签名 URL”**，让新安卓的浏览器/复制链接不带 Bearer 也能下载。三次部署前 `active_observations=0`，用户已授权。
- 最新备份：`/opt/ygobot/data/config-backups/query-replay-auth-20261106-1793973270/`（两文件 + `before.sha256`）。
- 生产 SHA256：`query_api.py` `1ABA31A50388A23D4CA97509DAEB9AD1B70E926AA076956AA68D723C49F288FD`；`query_core.py` `726C100FC1420DFF7350284621A3A498AD6A86FFF8974348C02BF374407D1BAF`。
- 服务：`ygo-collector` MainPID **552771**、NRestarts 0、ActiveEnterTimestamp 21:54:30；8787/8788 health 200；无 error/traceback。
- 端到端（公网 8443，临时查询令牌，测试后已删除，query_users 保持 2/2）：
  - `/query-api/player/久 远/replays` → **200 / 44,195 B / 164 条 / link=None**；
  - 首条签名 URL `https://101.201.108.188:8443/query-api/replay/6217?exp=…&sig=…` → **无 Bearer 200 / 685 B**，带 Bearer 200 / 685 B；
  - 篡改 `sig` → **401**；
  - `share_links` 保持 **444**，不再增长。
- 未改 nginx/安卓/配置；`link=None` 使新/旧安卓都不显示“复制目录链接”，单条下载、复制单条签名链接、浏览器打开正常（签名 5 小时内有效）。

## 5. 部署步骤（已完成，留作复现/回滚参考）

只改 2 个服务端文件，不需要改 nginx/安卓/配置：

```bash
BK=/opt/ygobot/data/config-backups/query-replay-auth-20261106
mkdir -p "$BK"
cp -a /opt/ygobot/bot/query_api.py "$BK/"
cp -a /opt/ygobot/bot/query_core.py "$BK/"
# 上传候选的两个文件到 /opt/ygobot/bot/，chown ygo:ygo，644
python3 -m py_compile /opt/ygobot/bot/query_api.py /opt/ygobot/bot/query_core.py
systemctl restart ygo-collector    # 会重置任务板、可能打断在录对局
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/health
```

重启后验收：

1. 用一个查询 access 令牌请求 `/query-api/player/久 远/replays`，应 200、`items[].url` 为 `/query-api/replay/<id>`、`link=null`；
2. 带同一令牌请求 `/query-api/replay/<id>`，应 200、返回 `.yrp` 字节；
3. 不带令牌应 401；不存在的 id 应 404；
4. 观察 `share_links` 不再因旧安卓重试增长。

## 6. 回滚

```bash
cp -a "$BK/query_api.py" /opt/ygobot/bot/query_api.py
cp -a "$BK/query_core.py" /opt/ygobot/bot/query_core.py
python3 -m py_compile /opt/ygobot/bot/query_api.py /opt/ygobot/bot/query_core.py
systemctl restart ygo-collector
```

回滚后恢复旧的分享链接行为（会重新依赖 `share.public_base_url`，旧 503 也可能回来）。

## 7. 风险/边界

- 重启 collector 会重置远程任务板，并可能打断正在录制的对局；必须选无录制窗口并获授权。
- 旧安卓不再显示“复制目录链接”（`link=None`），但单条录像下载仍可用；这是为去掉公开分享链接的取舍。
- 新端点仍要求查询 access 令牌；watch `wt_` 令牌不能用于下载。
- 本候选不解决构筑冷计算、web 重启、Side 批次竞争；那些另列。
- 本轮未部署，生产仍是旧行为，录像页仍会 503。
