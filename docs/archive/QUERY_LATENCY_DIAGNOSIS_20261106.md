# 查询接口“录像/构筑很慢”只读诊断（2026-11-06 21:10–21:20）

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

本轮只读排查，没有改生产代码/配置，没有重启服务。玩家录像页 503 仍按“等待明日日志”登记。

## 1. 结论先说

不是 3 Mbps 带宽不够，也不是服务器整体满载：当时 `available 768 MB`、load `0.68/0.92/1.36`、swap 已用 451 MB；`/query-api/top100` 已 gzip 到 14 KB。

慢是三层叠加：

1. **构筑是冷计算**：同一个玩家第一次 2–8 秒，第二次缓存命中约 3 ms；服务端缓存 300 秒，web 每次重启都会把门户缓存清掉。
2. **录像不是“查 217 个文件慢”**：217 行 SQL 16.9 ms、文件存在检查 33.8 ms；真正的问题是每次请求都新建一条 share_links，然后因为 `public=false` 返回 503，安卓每 3 秒重试，继续新建。`public=false` 的直接原因是 **collector 的 `data/watch-config.json` 里没有 `share` 段**，`ShareApp.public_base_url` 为空；根 `config.json` 里的 `share.public_base_url` 不在这条链路上。
3. **服务端被反复重启/后台批次打断**：20:30–21:11 web 多次重启；Side 批次每 10 分钟跑约 160 秒、峰值 256 MB，和查询抢 CPU/内存。冷缓存 + 重试 + 重启叠加，体感就是“很慢”。

## 2. 实测数据

### 2.1 构筑 `/statistics/api/build`（门户直连，同一 cookie）

| 玩家 | 首次 | 第二次 |
|---|---:|---:|
| 灵sama | **7,874.7 ms** | 3.5 ms |
| 亚翁 | **3,467.6 ms** | 3.0 ms |
| 久 远 | **2,077.9 ms** | 2.5 ms |

响应只有 4.4–5.7 KB（gzip 前）；慢在计算，不在传输。门户缓存 300 秒；超过或 web 重启后再次冷算。

### 2.2 录像

- `/statistics/api/recordings?player=...` 连续两次都是 **503（约 1,006–1,010 ms）**；等缓存热后，`久 远` 一次 **200 / 39.3 ms / 109,953 B**。
- 说明录像查询也是“第一次 1 秒内拿不到，后台算完后再请求才有”，不是每次都能秒回。
- `store.replays_for_player('久 远')`：217 行，SQL **16.9 ms**；逐行 `safe_replay_file` **33.8 ms**（164 个存活）。这部分不是瓶颈。

### 2.3 share_links 正在被“每次重试”灌入

21:13 左右统计：

```text
share_links 总数 404，最后创建 21:13:42
久 远        64 条
dn有素质     22 条
```

同一时刻 nginx 日志：

```text
21:13:12–21:13:42  /query-api/player/dn有素质/replays  503  每 3 秒一次
```

代码路径：

```python
cutoff = time.time() - 14 * 86400
link = share.create_link(identity, player, replay_ids, cutoff)
if not link.get("public"):
    raise PortalUnavailable("share_unavailable")
```

- `cutoff` 每次差几毫秒；`find_reusable_link()` 要求 `range_start` 完全相等，所以**永远复用不到**，每次重试都 INSERT 一条新链接。
- 链接创建后 `public=false`，抛 `share_unavailable`；`query_api` 统一转 503。安卓每 3 秒重试，于是 10 次重试 = 10 条链接。
- **直接原因已核实**：collector 的 `watch.py` 用的是 `data/watch-config.json`（`CONFIG_PATH = DATA_DIR / "watch-config.json"`），而该文件 **没有 `share` 段/`public_base_url`**。`query_setup` 把 `config.get("share")` 传成空字典，`ShareApp.public_base_url=""`，所以 `public=false`。
- 根 `config.json` 的 `share.public_base_url=http://101.201.108.188:8787` 是给 `BotService`/QQ 的，不在这条 collector 查询链路；改它不会影响 `QueryCore`。
- 这解释了为什么 20:56 重启 collector 后没有恢复：重启读的还是 `data/watch-config.json`，里面仍没有 share 配置。

## 3. 为什么“构筑慢”反复出现

- web 在 20:30、20:32、20:51、20:52、21:00、21:05、21:11 多次重启（journal 里是显式 Stopping，不是崩溃重启）。每次重启清空门户内存缓存，下一次构筑重新冷算 2–8 秒。
- Side 批次 timer 处于 active：21:06:35–21:09:18 一次跑了 **162.6 秒**，峰值 **255.8 MB**，写入 20 条；每 10 分钟一次。它和查询共用 2C2G，冷查询会明显变慢。
- Android 端每个玩家第一次打开构筑/录像都要冷查；客户端没有按玩家缓存，切回同一玩家也会再请求（服务端 300 秒内命中则快）。

## 4. 传输层不是主因，但也有额外延迟

- `/query-api` 的 handler 设置 `self.close_connection = True`，每个请求结束都关连接；安卓每个请求要重新 TLS 握手，移动网络每次多 1–2 RTT。
- 安卓 `QueryApi` 有全局 `Semaphore(1)`，一个页面同时只发一条查询；构筑和录像会串行，冷查询叠加时体感更慢。
- gzip 只减少字节（top100 71 KB→14 KB），不会减少 2–8 秒的服务端计算。

## 5. 建议的修复顺序（未实施）

### P0：先止住录像 503/链接灌入（服务端小补丁）

1. `_replay_links` 在 `create_link` 前先检查 `share.public_base()`；public 为空时不要创建链接，返回 `200 {items: [...] , link: null}` 或明确的 `409 replay_link_unavailable`，不要 503。
2. `range_start` 改成稳定值（例如按天取整，或这批录像的最早 `recorded_at`），让 `find_reusable_link` 能复用；同用户/同玩家/同 replay_ids 不应每次新建。
3. 如果 public base 必须生效：给 `data/watch-config.json` 增加 `share.public_base_url`（值为公网 8787 根地址），或无录制窗口重启 collector 让新配置生效；更稳的是让 `query_setup` 在 `watch-config` 没有 share 时回退读根 `config.json`/`share-public-base.json`。重启 collector 会重置任务板，需另行授权。

### P1：减少构筑冷算

1. 部署/重启 web 后主动 warm 常用玩家（或等 300 秒缓存自然建立），不要在用户请求上冷算。
2. Side 批次在交互时段暂停/降频；它每 10 分钟 160 秒、256 MB 的竞争是实测的。
3. 安卓端对同一玩家的构筑/录像做 5 分钟内存缓存；切页不重复请求。

### P2：传输层

1. 查询 API 允许 keep-alive（去掉 `close_connection=True`，配 nginx upstream keepalive），减少移动网络 TLS 握手。
2. 只读接口加 `Cache-Control`/ETag；服务端已有 300 秒计算缓存，缺 HTTP 缓存头。

## 6. 证据

- 门户测量脚本与输出：本轮临时脚本（已删服务器副本），数据见上表。
- nginx `/var/log/nginx/access.log`：21:13 的 replays 503。
- `share_links` 只读统计：404 条，久 远 64、dn有素质 22。
- `side-inference-state.json`：162.6 秒、峰值 255.8 MB。
- `journalctl -u ygo-web`：20:30–21:11 多次显式重启。
