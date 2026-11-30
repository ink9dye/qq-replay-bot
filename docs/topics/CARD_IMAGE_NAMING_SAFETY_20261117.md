# 卡图串卡治本：写入只按卡密、猜号降级 + 台账巡检补图（2026-11-17）

承接 [`CARD_IMAGE_PLACEHOLDER_20261116.md`](CARD_IMAGE_PLACEHOLDER_20261116.md) §六遗留 1、3。
用户引用遗留清单后授权继续（"continue"），2026-11-17 09:30 部署，只重启 `ygo-web`。

## 一、改动一：写入侧（`statistics_local_cards.py`）

| 写入点 | 旧行为 | 新行为 |
|---|---|---|
| `_schedule`（大图） | 按 `_image_codes` 猜号（±1e8）循环请求 CDN，按**下载号**落盘 `ygopro/pics/`——猜号在 CDN 命中的可能是另一张卡（11-09 串卡根因） | **只按卡号本身**请求与落盘；超先行 ≥1e8 只认 super-pre（先）+ momobako（后），普通卡 momobako（先）+ super-pre（后）；CDN 全 404 转交 `card_image_cache.ensure_full`（百鸽映射 + super-pre，按卡密落盘 `card-images/`） |
| `_schedule_thumb.try_thumb` | 按**下载号**落盘 `card-thumbs/`——映射号/猜号下到别卡图时覆盖那个号自己的缩略图（11-10 串卡根因） | 参数改为 `source_number`，**一律落盘 `thumbs/<卡密>`**；删除恒不触发的 mapped 分支（`usable_image_id` 只信"普通卡→≥1e8"，旧条件 `mapped < 1e8` 永假） |

## 二、改动二：读取侧（同文件）

`_thumb_file`、`_existing_picture`（新增 `data_dir` 参数，4 个调用点已传）读序统一：

**本卡号 → 可信映射号（百鸽，`image_id_cached`）→ ±1e8 猜号（仅兼容旧缓存文件，最后手段）**

旧猜号文件（如 11-09 前下载的错图）不再优先于可信来源，但不删除，保证回读兼容。
另：`prefetch`/`wait_for` 补认 `card-images/` 落盘（新 `_cached_full`），避免 `_schedule`
把图落到 `card-images` 后 QQ 构筑等待逻辑白等 30 秒。

## 三、改动三：巡检脚本（`tools/card_image_miss_audit.py`，新文件）

- 聚合 `data/logs/card-image-misses.jsonl`（按 code：次数、最近时间、want/reason/entry 分布）；
- 对每张卡独立进程跑 `card_image_cache.resolve`（不受 web 进程内冷却影响，完整重试网络源）；
- 每卡间隔 1s；表格/`--json` 两种输出；`--limit N` 只处理缺图最多的前 N 张。
- 服务器用法：`cd /opt/ygobot && sudo -u ygo python3 tools/card_image_miss_audit.py`

**首次运行即见效**：台账 2 张卡（23133136、2511）全部补全——23133136 昨天在 web 进程内
CDN 直连失败走占位图，脚本走完整映射链路补到真图（163,171B jpeg + 7,816B webp），
之后 web 请求该卡 200 真图，不再占位。占位→台账→补图→真图全链路闭环。

## 四、验证

- 本地：`test_card_naming_safety.py` **17 项全过**（mock 网络，不访问 CDN）：
  普通卡只请求本卡号且落盘 `pics/<卡密>.jpg`；超先行只 super-pre 优先、不请求本体减号；
  CDN 失败转 ensure_full；缩略图按卡密落盘、映射号无覆盖；读序三级；猜号兜底保留；
  `wait_for` 认 card-images。`test_card_placeholder.py` 18 项回归全过。
- 线上：web 重启后 health 200、RSS 66MB；真图回归 4 项不变
  （`100268010` 340,523B jpeg、`58406693` 109,622B jpeg、`99522650`/`100268010` thumb 9,206B）；
  `23133136` 由占位图变 163,171B 真图。
- 未动 `ygo-qq`/`ygo-collector`（09:14–09:16 在录制、QQ 观察期），它们仍跑昨日前版本；
  本文件改动对其进程零影响，下次自然重启生效。

## 五、回滚

- 恢复 `data/config-backups/card-image-naming-20261117/statistics_local_cards.py`，
  `chown ygo:ygo` 后重启 `ygo-web`；巡检脚本删掉即可，无状态。

## 六、遗留

1. `resolve()` 全面接管（`page_urls`、`top100_pie._card_file` 迁移）仍待做——本轮读写收口后，
   迁移的意义主要是"少一套拼 CDN 的代码"，优先级低于历史错图清理。
2. 历史猜号错图文件（11-09 前落盘的 `pics/<猜号>.jpg`）本轮未清：读取序已让它们退到最后手段，
   如要清理可另跑一次离线比对（百鸽映射 vs 文件内容哈希），属数据治理，非紧急。
3. 巡检脚本可加进例行运维（如每周手动跑一次），暂不做定时任务。

## 七、CDN 迁移至 ygoimg 新路径（2026-11-17 11:10）

- 症状：`卡查 白鸦魔女的幻姿`（31321471，IMPH 2026-10-31 新卡）回「卡图：
  https://cdn.233.momobako.com/ygopro/pics/31321471.jpg」死链。
- 根因：momobako 渐进迁移，**新卡只在 `ygoimg/ygopro/<卡密>.webp` 有图**，老
  `ygopro/pics/<卡密>.jpg` 对新卡全 404。老路径对老卡仍有效（89631139 200）。
  于是三处全断：`IMAGE_RE` 只认 `/pics/` 解析不到百鸽页新图源；`ensure_full`
  下载候选全老路径；`full_url` 聊天兜底也是老路径死链。
- 新路径特性：`<卡密>.webp` 即 680×986 原图；`!/format/jpg` 由 CDN 现场转 jpeg
  （330KB）、`!/format/webp/fw/400/quality/85` 作缩略图；HEAD 支持；**不覆盖
  全部老卡**（54076644/79063678/100268010 均 404），故只能做兜底不能替换。
- 改动：老路径优先、新路径兜底、**≥1e8 先行号不碰新路径**（防同号换包串卡）。
  `card_image_cache`（IMG_MOMO/IMG_THUMB、IMAGE_RE 双路径、ensure_full/
  ensure_thumb 候选、`_hits` 命中记录、full_url 优先已知可用源、page_urls
  回退图）、`statistics_local_cards`（REMOTE_NEW/THUMB_REMOTE_NEW，新路径强制
  jpeg magic）、`card_search`（HEAD 探测加候选）、`statistics_proxy`（302 白名单）、
  `page_ui`（数字卡号回退图）。
- 验证：26 项测试通过（新增 8 项），既有回归与干净树失败集完全一致；线上冒烟
  三类卡全过——31321471 330,165B JPEG 680×986 + 6,228B thumb、89631139 走老路径
  64,036B、100268010 走 super-pre 340,523B；QQ `card_image_payload(31321471)`
  返回 base64 真图，HEAD 探测命中 ygoimg。
- 部署：备份 `data/config-backups/card-image-ygoimg-20261117/`（5 文件）；
  已上传编译；**ygo-qq/ygo-web 待重启生效**（本地图已落盘，该卡即时可用）。
  提交 `9852148`（已部署基线入 git）+ `6c38071`（本修复）。

## 八、后台自动补图与清单刷新（2026-11-21）

- `ygo-superpre-refresh.timer` 以原萌卡清单为源，每 15 分钟检查并原子刷新，源失败保留旧清单。独立的 `ygo-card-image-maintenance.timer` 每次任务结束后约 5 分钟再运行，每轮最多处理 2 张，最近缺图与清单新增或图源变化优先。普通卡复用现有本地与 CDN 查图路径，超先行按清单里的精确 URL 验图后生成缩略图和 QQ 预览。
- 补图只读有界台账尾部与超先行清单，无需扫描录像库。资源不足或 PSI 超既有阈值时跳过，单次限时 30 秒，服务按低 CPU 和 I/O 权重运行，失败卡 15 分钟冷却。图片在校验后按同目录原子替换；同号名称变化只更新版本匹配的 QQ 预览并记冲突，现有共享图片保留。
- 生产首轮 2/2 修复，JPEG 文件校验通过；超先行清单检查 201 张。业务进程 PID 未变，8787 与 8788 健康均为 HTTP 200。补图日志为 `journalctl -u ygo-card-image-maintenance.service`，清单日志为 `journalctl -u ygo-superpre-refresh.service`。
- 回滚先停用 `ygo-card-image-maintenance.timer` 并中止仍在运行的该维护服务，核对摘要后移除本轮新增的两个单元、两个 drop-in 和工具文件，执行 `systemctl daemon-reload` 并重启原 `ygo-superpre-refresh.timer` 恢复每天 06:00。原单元备份 `/opt/ygobot/data/config-backups/card-image-auto-20261121.tGHXOp`，有效卡图缓存可以保留，QQ、网页和采集均无需重启。
