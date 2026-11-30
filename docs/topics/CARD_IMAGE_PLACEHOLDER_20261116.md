# 卡图统一入口与保底（2026-11-16）

## 一、背景与授权

- 用户提出"卡图逻辑统一化，并且有保底"，并明确允许实施（含重启 web）。
- 此前状态：5 个取图入口（网页大图/网页缩略图/QQ 查卡/QQ 构筑拼图/分享页与饼图）、3 套实现
  （`statistics_local_cards`、`card_image_cache`、`top100_pie._card_file`）、4 份落盘
  （`ygopro/pics`、`data/card-images`、`data/card-thumbs`、`data/cache/card-art`），
  momobako/super-pre 的先后在多处各写一遍；缺图无统一保底（网页 302 后裂图、拼图空块、查卡发裸 URL）。
- 范围控制：本轮只做"**统一冷却 + 占位图保底 + 缺图台账 + resolve 统一入口**"，
  不改取源优先级、不改缩略图候选号命名（第 3 步命名收口另行一轮）、不动饼图与 `page_urls`。

## 二、改动（bot/ 三个文件）

| 文件 | 改动 | sha256 前 16 |
|---|---|---|
| `card_image_cache.py` | 新增：`resolve()`（本地→网络→占位图统一入口）、`placeholder_path/placeholder_bytes`（240×330 灰蓝"图暂缺"WebP，首次生成落盘 `data/card-images/_placeholder.webp`）、`cooling/mark_cooling`（同一卡同一用途失败后 600s 不再打源站）、`log_miss`（台账 `data/logs/card-image-misses.jsonl`，同卡同入口 10 分钟去重）；`ensure_full` 入口查冷却、失败写冷却；`ensure_thumb` 同理 | `15117e0c6f0ea228` |
| `statistics_local_cards.py` | `picture()`/`web_thumb()`：本地无图且已确认取不到（冷却中或后台刚失败）时返回占位图 200，不再 302 到会 404 的 CDN；`thumb_picture()` 缺图仍返回 None（拼图灰块 + missing 统计语义不变），但记台账；新增 `_failed_recently()` | `635d2254a84db5b5` |
| `card_search.py` | `_card_image_blob()`：本地+网络全失败时返回占位图 bytes（QQ 查卡不再发慢链/裂图 URL），并记台账 | `7d5eefc898d4bd78` |

首次请求缺图卡仍 302 到 CDN（浏览器直连，省服务器带宽）；后台下载失败进冷却后，
后续请求稳定 200 占位图。占位图 2,048B WebP，Noto CJK 渲染"图暂缺"。

## 三、验证（2026-11-16 19:0x）

本地：`.tmp-ops/card-image-unify-20261116/test_card_placeholder.py` 18 项全过
（占位图生成/复用、缺图走占位、台账字段与去重、冷却标记与用途隔离、本地命中、原图派生缩略）。

线上（owner 会话 curl 8788）：

| 请求 | 结果 |
|---|---|
| `/statistics/card-image/100268010`（超先行真图） | 200 jpeg 340,523B（不变） |
| `/statistics/card-thumb/99522650` | 200 webp 9,206B（不变） |
| `/statistics/card-image/23133136` 首次 | 302 → super-pre `101307047.jpg`（映射生效） |
| 同卡第二次（后台失败进冷却后） | **200 webp 2,048B（占位图）** |
| `/statistics/card-thumb/23133136` | 200 webp 7,816B（映射号 101307047 真图，正确兜底） |
| 台账 | `card-image-misses.jsonl` 记录 `portal-card-image` 的 `cooling_placeholder` |

web 重启两次（19:04 / 19:07），`8787`/`8788` health 200，RSS 87MB 正常；
`ygo-qq`/`ygo-collector` 未重启（录制中 + 观察期），active。

## 四、影响面与生效边界

- **已生效**（ygo-web 已重启）：网页大图/缩略图的占底与冷却；`card_image_cache` 的新接口对 web 进程可用。
- **待自然重启生效**：QQ 查卡占底（`card_search.py` 在 `ygo-qq`）、分享页/采集侧
  （`card_image_cache.py` 在 `ygo-collector`）。观察期不主动重启，旧进程行为不受影响（纯增量接口，旧调用全部保留）。
- 拼图缺图灰块、饼图代表卡兜底（11-15 已修）行为不变。
- 磁盘：占位图 2KB + 台账约 150B/行；内存：两个小 dict（冷却/去重），无新增线程与常驻缓存。

## 五、回滚

- 恢复 `data/config-backups/card-image-placeholder-20261116/` 三文件，`chown ygo:ygo`，重启 `ygo-web`；
- `data/card-images/_placeholder.webp` 与 `data/logs/card-image-misses.jsonl` 可留可删，不影响旧逻辑。

## 六、遗留（下一步，未做）

1. **第 3 步命名收口**：缩略图统一按卡密落盘、`_image_codes` 的 ±1e8 猜测降级为最后手段——治串卡根因，单独一轮做。
2. `resolve()` 目前只有 QQ 查卡与 SSH 验证在用；网页两路由走的是 `picture/web_thumb` 的冷却分支，
   下轮可把 `page_urls`/`top100_pie._card_file` 也迁到 `resolve()`，实现真正单一入口。
3. 台账消费：攒几天后按 code 聚合批量补图（`tools/` 加个巡检脚本即可）。
