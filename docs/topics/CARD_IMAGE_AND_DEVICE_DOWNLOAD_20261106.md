# 卡图本地缓存、超先行与设备页录像下载（2026-11-06）

本文记录 2026-11-06 上午已完成并部署的改动，供后续维护和回滚使用。安卓端未改。

## 一、问题

1. **卡密和卡图文件名不总是同一个数字。**
   - 例：`58406693`（不死的太阳神）的图在 super-pre 的 `101307051.jpg`；
   - 超先行卡号本身可能是 `101307061`，图在 `cdntx.moecube.com/ygopro-super-pre/data/pics/101307061.jpg`。
   - 旧逻辑按卡密直接拼 momobako URL，查卡和网页缩略图都会 404。
2. **super-pre 对普通卡基本没有图**：抽样 80 张普通卡，momobako 200、super-pre 全部 404；旧分享页先试 super-pre，靠 `onerror` 才回退，慢且偶发裂图。
3. **设备与观战页**的「最近入库对战」只能跳「录像筛选」，不能直接取单条 `.yrp`。

## 二、卡图：本地优先 + image id 映射

新增 `bot/card_image_cache.py`，统一三条取图链路：

| 文件 | 用途 |
|---|---|
| `data/card-image-ids.json` | 卡密 → 百鸽卡页的 image id；如 `58406693 → 101307051` |
| `data/card-images/<卡密>.jpg` | 原图缓存（文件名统一用卡密，不暴露 image id） |
| `data/card-thumbs/<卡密>.webp` | 缩略图缓存（120×165 WebP） |

取图顺序：

- **普通卡**：本地原图 → momobako `.../<卡密>.jpg` → 百鸽卡页解析 image id → `card_image_cache` 里按 image id 取 super-pre/momobako。
- **超先行（卡号 ≥ 100,000,000，如 101307061）**：本地 → super-pre `.../<卡号>.jpg` → momobako；不再查百鸽页。
- **网页缩略图**：本地 thumb → 本地原图离线缩 → momobako `!thumb2` → super-pre 原图；首次没有本地图时返回 302 到对应 CDN（超先行到 super-pre 原图）。
- **QQ 查卡**：本地原图 base64 发出；没有则按上面顺序下载；兜底 URL 也用映射后的地址（超先行走 super-pre）。查卡命令会先回一句“查卡中，完成后把结果发到这里。”，结果再单独发；超先行首次慢时用户能看到提示。
- **QQ 分享页**：`page_urls()` 同样读映射；普通卡先 `!thumb2`，超先行直接给 super-pre 原图。

映射只在本地未知时抓一次 `https://ygocdb.com/card/<卡密>`，解析第一处 `/pics/(\d+)\.jpg`，成功后落盘；失败不写负缓存，下次再试。

## 三、实测与容量

| 项目 | 结果 |
|---|---|
| `58406693 → 101307051` | 0.35s |
| 58406693 原图 | 109,622B，首次约 10.5s，之后本地 0s |
| 58406693 缩略图 | 6,652B |
| 普通卡 2511 原图 / 缩略图 | 0.24s / 0.03s |
| 101307061 原图 | 136,554B；super-pre 源约 11KB/s，首次约 12s，之后本地 |
| 磁盘 | 总 41.9GB、可用 15.1GB；全量约 1.2–1.5GB，实际构筑用卡 3,198 种约 260MB |

未做批量预取，按访问懒加载；未做并行 Range。super-pre 源慢是源站限制，不是服务器。

## 四、设备与观战：逐条下载录像

- 新增 `GET /statistics/replay/<replay_id>`（管理员会话内）：
  - 按 `replays.rel_path` 找文件，`safe_replay_file` 防目录穿越；
  - `Content-Disposition: attachment; filename="replay-<id>-<digest前12>.yrp"`；
  - 编号非法/记录不存在/文件缺失返回 404，数据库异常 503。
- `statistics_devices.html` 的「最近入库对战」表新增「下载」列，每行链接到该路由；同一 digest 的多收录对象仍合并一行。
- 验证：最新 id 14650 → 200、613B、文件头 `yrp2`；错误 id → 404；页面 200 且含下载列。

## 五、平局（协议说明）

平局不是新消息，仍是 `STOC_GAME_MSG` 里的 `MSG_WIN`（类型 5）：

```
04 00 01 05 02 RR
│     │  │  │  └─ 结束原因（项目存为 win_reason，未做映射）
│     │  │  └──── 胜方：0/1 座位，2 = 平局
│     │  └─────── 对局消息类型 5
│     └────────── 协议 01
└──────────────── 长度 4（协议 1 + 正文 3）
```

- 安卓端 `winner in 0..2` 才接收，平局记 `winner=2` 并写证据。
- 服务端 `replay_analysis.py` 校验 0/1/2，`winner==2` 时 `result='draw'`；`statistics_facts.py` 把双方 `outcome` 写 `draw`，不算负。
- 当前 14 天数据里 `stat_views.outcome` 只有 win/loss/unknown，`"winner": 2` 的 evidence 为 0，平局链路是“代码支持、线上无样本”。

## 六、部署、验证与回滚

### GitHub（安卓未动）

- `1751f5f` 本地优先卡图缓存 + 百鸽 image id 映射
- `1f88e32` 超先行优先 super-pre
- `2ecafd3` 设备页逐条下载（父 `1f88e32`）

### 生产

- 备份：`data/config-backups/card-image-local-20261106/`、`card-image-pre-20261106-0918/`、`device-download-20261106/`。
- 已重启 `ygo-qq`、`ygo-web`、`ygo-collector`（09:23:42，2 秒起来）；三者 active，8787 `/health`=200、8443 `/query-api/status`=401。
- collector 重启时任务板 `claimed` 7→0，worker 重连后继续；属既有行为。
- 验证：`card_image_payload(58406693)` 返回 base64；`web_thumb` 本地原图可立即缩；`/statistics/replay/14650` 可下载；分享页 HTML 对超先行输出 super-pre。

### 回滚

- 卡图：恢复备份的三个文件（`card_search.py`、`statistics_local_cards.py`、`page_ui.py`）并删除 `card_image_cache.py`，或只把 `statistics_portal.py`/`statistics_devices.html` 恢复；重启对应服务。
- 设备下载：恢复 `statistics_portal.py`、`statistics_devices.html`，重启 `ygo-web`。
- 映射/图片/缩略图缓存可保留，不会影响旧逻辑读取。

## 七、未完成/边界

- 没有真实 QQ 消息验收（未发 QQ）；没有在正式浏览器点过设备页下载按钮，只用 owner 会话 curl 验证。
- 网站首次遇到“未缓存且非超先行”的卡仍可能先 302 到 CDN；未做前端自动重试。
- 未做批量 ZIP（设备页是逐条）；「录像筛选」页原有整包下载不变。
- 分享页需 collector 重启后才用新逻辑；本次已重启。
