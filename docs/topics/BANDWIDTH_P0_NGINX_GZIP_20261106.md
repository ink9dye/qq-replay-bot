# 带宽 P0：nginx 开启 JSON gzip（候选，未应用）

日期：2026-11-06。对象：`101.201.108.188` 的 8787/8443。**本文是部署候选，尚未改动线上。**

## 1. 线上实测（只读）

- `nginx -T`：`http{}` 里 `gzip on;` 存在，但 `gzip_types` 整行仍是注释；`gzip_comp_level/vary/proxied` 也未启用。
- `/var/log/nginx/access.log` 中 `MoeCardQuery/1.3` 的 200 响应：
  - `/query-api/top100` 21 次，平均 **70.9 KB**，合计 1.49 MB；
  - 同一批日志还有 **158 次 503**（主要是 `/query-api/player/<name>/decks|replays`），说明“503 重试”是另一个问题，gzip 不会修它。
- 结论：**JSON 现在完全没压缩**。前百 71 KB、单卡统计 563 KB 都原样走 3 Mbps 出口。
- **2026-11-06 19:15 已应用**：新增 `/etc/nginx/conf.d/ygobot-gzip.conf`，备份 `/root/nginx-backups/ygobot-gzip-1793963701/`，`nginx -t` 通过后 reload。19:17 实测同一条 `/query-api/top100` 的 `body_bytes_sent` 从 **71–74 KB 降到 14.4–14.5 KB**（约 5×）。

## 2. 改动

新增一个文件，不修改现有 `nginx.conf` 和 `sites-enabled/ygobot`：

`/etc/nginx/conf.d/ygobot-gzip.conf` ← 本仓库 `deploy/nginx-gzip-bandwidth.conf`

```nginx
gzip_comp_level 1;
gzip_min_length 1024;
gzip_vary on;
gzip_proxied any;
gzip_types application/json application/javascript text/css text/plain
           text/xml application/xml image/svg+xml;
```

- 不写 `gzip on;`，因为 http 层已有，同一层重复会 `nginx -t` 报 duplicate directive。
- 只压文本；`.yrp`、`.zip`、卡图不会二次压缩。
- level 1 的 CPU 成本约毫秒级/响应；2 vCPU 可接受。

## 3. 应用步骤（需用户确认）

```bash
set -e
BK=/root/nginx-backups/ygobot-gzip-$(date +%s)
mkdir -p "$BK"
cp /etc/nginx/nginx.conf "$BK/nginx.conf"
cp -a /etc/nginx/conf.d "$BK/conf.d"
cp -a /etc/nginx/sites-enabled/ygobot "$BK/ygobot.site"
sha256sum /etc/nginx/nginx.conf /etc/nginx/conf.d/* /etc/nginx/sites-enabled/ygobot > "$BK/before.sha256"

install -m 644 /tmp/ygobot-gzip.conf /etc/nginx/conf.d/ygobot-gzip.conf
nginx -t
systemctl reload nginx          # 只 reload，不重启 collector/web/qq/NapCat
```

## 4. 验证

### 4.1 配置已加载

```bash
nginx -T 2>/dev/null | grep -A8 'gzip_types'
```

### 4.2 真实响应头

用任意有效查询令牌（不要贴到聊天/日志）：

```bash
curl -sS -D - -o /dev/null -H 'Accept-Encoding: gzip' \
  -H "Authorization: Bearer <查询access令牌>" \
  'https://101.201.108.188:8443/query-api/top100' | grep -iE 'HTTP/|content-encoding|content-length|transfer-encoding'
```

预期出现 `Content-Encoding: gzip`；`Content-Length` 可能消失，改为 `Transfer-Encoding: chunked`（`proxy_buffering off` 下正常）。

### 4.3 用访问日志对比（不需要令牌）

Android 打开一次前百后，看最新一条：

```bash
grep 'query-api/top100' /var/log/nginx/access.log | tail -3
```

`$body_bytes_sent` 应从约 **71000–74000** 降到约 **12000–15000**。这是压缩后的实际出站字节，比 `Content-Length` 更可信。

### 4.4 回归

- 8787 `/health` 200；8788 `/health` 200。
- 安卓：登录、前百、玩家构筑/录像、卡片页能正常解析（OkHttp 自动解 gzip）。
- PC 录像库：列表/下载正常（PC `urllib` 默认不发 `Accept-Encoding: gzip`，不受影响）。
- `nginx -t` 通过、`systemctl reload nginx` 后 `nginx` active。

## 4.5 本轮只读验证（2026-11-06 19:35–19:40）

- `nginx -T` 已包含 `gzip_types application/json ...`，`gzip` 处于 on；8443/8787 共用 http 级配置。
- 用服务端本机 `remote.token` 请求 `/watch-api/status`（同一 nginx、同一 `application/json` 过滤器）：

| 请求 | 状态 | 线上字节 | Content-Encoding | 解压后解析 |
|---|---:|---:|---|---|
| 不带 Accept-Encoding | 200 | 6,674 B | 无 | `ok=true`，workers=8，pending=0，claimed=13 |
| `Accept-Encoding: gzip` | 200 | **1,960 B** | **gzip** | `ok=true`，workers=8，pending=0，claimed=13 |

压缩比约 **3.4×**，且 gzip 字节可正常解压、JSON 可正常解析。

- `/query-api/top100` 的真实客户端请求（UA `MoeCardQuery/1.3`）在 19:14 前是 71–74 KB，19:17 后是 **14.4–14.5 KB**；说明查询接口也在压缩链路上。
- 没有查询 access 令牌，**未对 `/query-api` 做带响应头的单次 curl**；上面的 status 请求只证明同一 nginx 的 `application/json` gzip 生效，不能代替 query 端真机解析验收。
- Android 侧：OkHttp 4.12 默认发送 `Accept-Encoding: gzip` 并透明解压；`QueryApi` 读 `resp.body.bytes()` 后用 `JSONObject` 解析，代码路径未改。

## 5. 预期收益

| 响应 | 未压缩 | gzip 后（实测网页同源） | 降幅 |
|---|---:|---:|---:|
| 前百 top100 | 71 KB | ~13 KB | 5.5× |
| 单卡统计 | 563 KB | ~22 KB | 25.6× |
| 构筑 | 205 KB | ~21 KB | 9.8× |
| 录像列表 | 67.5 KB | ~9.8 KB | 6.9× |

按当前日志的 top100 流量，光这一项就能把查询出口从约 1.5 MB/批降到约 0.27 MB/批。

## 6. 回滚

```bash
rm -f /etc/nginx/conf.d/ygobot-gzip.conf
nginx -t && systemctl reload nginx
```

回滚只影响压缩，不影响任何服务进程或数据。

## 7. 边界

- **不修 503**：日志里 158 次 503 主要是 `player/decks`、`player/replays` 的查询不可用/分享链接不可用；需要单独查 `query_unavailable`/`share_unavailable`，不能靠 gzip 解决。
- 不改变统计口径、缓存内容、排序、Side/命名算法。
- 不重启 collector/web/qq/NapCat；只 reload nginx。
- 若线上 `gzip_types` 已在别处配置，先 `nginx -T` 合并，避免重复指令。
