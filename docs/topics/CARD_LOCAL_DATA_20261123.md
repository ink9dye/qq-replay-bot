# 卡片本地数据与中间缓存（2026-11-23）

## QQ前百热卡（2026-11-30）

热卡续页固定重复标题、模式和区间，连续序号；口径仅首节点、命令提示仅末节点。Side注释现为“投入率=净换入人数÷有档案人数；平均张数只算净换入者”，主卡仍写携带人数/携带者；取数与排序不变。

本命令仅影响QQ。命令解析、帮助、service入口和card_usage_pie新增函数组成发布清单；不发布四功能共用基座迁移，不修改qq_card_cache、网页、饼图成品、数据库或定时器。热卡读取线上原快照的usage场次及canonical卡量，逐卡调用原collect，不使用Top预热清单作为数据边界；缺失时沿用原build_snapshot并写回原路径/格式，保留原预热limit，失败不发布新文件。

`前百热卡`主卡、`前百热卡 side`净换入、`前百热卡 卡组名`所选卡组主卡；每人一份最新有效构筑，分母为有有效档案的人数，平均张数只算该分区投入大于零者。Side为第2/3局相对首局最大净换入，不累加、不跨场，不代表完整备牌表。按未舍入投入率降序、平均张数降序排列，完全相同时以卡号稳定排序；最多50名，有多少列多少。

卡组关键词沿用前百构筑的strip/lower/包含匹配，在同一快照的有效档案内按卡组名去重；多个匹配直接发编号列表，复用既有conversation:user候选会话，5分钟内回编号选择，所选名称在当前快照重新限定人口。候选/错误直接发，榜单为一条合并转发、每10名一个纯文本节点；节点内连续排名，卡名｜投入率一位小数·平均两位小数张。人数在第二行，口径首节点、模式提示末节点；卡组不足3人仍列榜，首节点仅追加“注：该卡组样本不足”。转发失败沿用既有按完整节点逐条直发，不拆卡片，不发图片。每节点最多15个显式行，长卡名自然折行；预览标记真实数据时间，不冒充QQ实机截图。

验证引用本轮已通过结果：18个当前用例（7版式/排序首组结果，8入口与3原快照读取在范围收敛后定向验证），旧统计函数AST一致；实际生产数据三种handle_text入口各一次，未发送QQ测试消息，不将统计耗时当作网络发送耗时。具体时间、源码版本及生产备份只见CURRENT_STATE；[验证摘要](../../workflow-results/qq-hotcards-20261130/qq-only-verification.json)、[生产验收](../../workflow-results/qq-hotcards-20261130/acceptance.json)、[主卡预览](../../workflow-results/qq-hotcards-20261130/main.png)、[Side预览](../../workflow-results/qq-hotcards-20261130/side.png)、[单卡组预览](../../workflow-results/qq-hotcards-20261130/deck.png)。

回滚按CURRENT_STATE本轮生产备份恢复bot/commands.py、help.py、service.py、card_usage_pie.py，恢复ygo:ygo属主，在无QQ在途任务时仅重启ygo-qq；缓存/网页/采集/NapCat均无需回滚。GitHub按本主题revert，不用旧全库覆盖生产。

## 2026-11-30 前百四功能共用基座候选（未上线）

维护者批准整合前百饼图、前百构筑、使用量、单卡流向。现有qq-card快照升级格式，保存一份选中首局及其场次表；流向复用使用量的玩家明细，不再另选最新场次。饼图名册读取同一快照，原饼图算法不变。名册、分类、排除内容指纹、来源到期和旧格式共同校验；候选版本及上线状态只见CURRENT_STATE。饼图成品带来源版本和真实数据时间，拒绝已变化前百成员；各展示产物仍保留自身刷新周期，不声称任意时刻同步刷新。

验证覆盖缺首局、重复首局、场次隔离、共享快照生成/读取、同数量排除替换和饼图成员变化。回滚按发布前实际备份恢复本轮相关源码；旧快照会按原缺失路径刷新，不恢复过期数据。当前仅候选，生产未写入，无生产回滚操作。


### 批量读取接口（2026-11-30）

- `qq_card_cache.iter_card_inputs(database, data_dir, now, players=None)` 一次读取并校验同一份前百快照；全卡候选来自所选首局及同场第2/3局，不用热门预热集截断。`players` 仅限制同一人口内的玩家，不另选构筑；空集合直接返回，不触发补算。
- `card_usage_pie.collect_many(...)` 逐卡产出既有 `collect` 的同一结果结构；单卡读取也共用 `_card_inputs`。使用量、流向与批量统计沿用同一逐人主卡/Side/总投入记录，缺首局不进分母，Side取同场多局相对首局的最大净换入，未观察到的Side不冒充完整备牌表。
- 读取不到有效快照时，调用原 `build_snapshot` 一次并写回原路径；构建失败不发布新文件。未增加快照字段、表、缓存实体、调度或运行依赖。热卡排序、命令、卡组候选交互与展示仍留待后续。
- 最小验证：Python 3.12下运行 `python -m unittest discover -s tests -p test_top100_bulk_cards.py`，6项通过；两源码及该用例文件语法通过。覆盖批量/单卡/流向一致、Side最大值与分母、同身份合并及Side独有卡、指定玩家与空集合、过期后补算落盘复用、失败保留旧文件。证据见[本轮验证](../../workflow-results/top100-bulk-base-20261130/verification.json)；本地夹具不作为生产耗时。
- 撤回本轮增量：按 `.tmp-ops/top100-bulk-base-20261130/before/bot/` 恢复这两份候选源码并移除新用例，保留其他候选；若之后已有新改动须先合并差异。生产未改动，无生产回滚操作；实际部署仍需最新线上基线差异、备份和加载授权。

后续热卡展示约定：维护者最新展示要求（2026-11-30）：热卡取前50，使用一条合并转发聊天记录，每10名一个完整文本节点，最多5节点；不足50按实际条数，不补空节点。标题始终第一行，第二行写模式/人数/区间；序号连续，卡名与指标用｜分隔，投入率一位小数、平均张数两位小数，允许卡名自然换行。口径只在首节点，Side另说明第2/3局相对首局最大净换入；卡组不足3人仍列榜，只在首节点追加“注：该卡组样本不足”；末节点给随模式变化的命令提示。多匹配候选/编号选择和错误直接发，正式榜单为纯文本，不将预览图片当实际回复。每节点不超过15个显式文本行，手机自然折行另验；样图/汇报标注当前线上成品真实数据时间。取数和排序沿用原要求，本轮仅记录后续展示，不接命令。

> 现状入口：[`../core/CURRENT_STATE.md`](../core/CURRENT_STATE.md)。本文只写卡片这条线的**做法、文件、验证、回滚**；
> 旧的过程记录在 [`WRAPUP_QQ_CARD_FAST_20261121.md`](../wrapup/WRAPUP_QQ_CARD_FAST_20261121.md)、
> [`WRAPUP_CARD_PROFILE_20261111.md`](../wrapup/WRAPUP_CARD_PROFILE_20261111.md) 等，不在这里复制。

## 1. 结论

- `卡片 关键词`：搜索仍用百鸽；**详情/别名/类型/描述用本地 `cards.json`**，发布日期用本地 `card-release-dates.json`；缺才回百鸽单卡页。
- `使用量`/`单卡流向`：不再每次扫前百人口，读 `qq-card-snapshot.json.gz`，任意卡毫秒级；不在前百构筑的卡返回 0。
- `单卡胜率`：按卡档案 `qq-card-winrate/<code>.json.gz`，24 h；未命中回实时并写回。
- 前 200 张胜率是**预热集**，不是数据边界；使用量/流向覆盖全部卡。
- 快照口径（2026-11-24）：前 100 人当前构筑的主卡共 **454–462 个卡号**（随名册波动）；按主卡张数计 Top 200≈89.7%，**补全快照内全部卡号 = 100%**。胜率档案 455 份已覆盖快照全部卡号；“Top 500≈93%”说法作废。

## 2. 本地卡库（每日增量）

### 来源

| 资源 | URL | 用途 |
|---|---|---|
| `cards.zip.md5` | `https://ygocdb.com/api/v0/cards.zip.md5` | 压缩包内 `cards.json` 的 md5；不变就跳过下载 |
| `cards.zip` | `https://ygocdb.com/api/v0/cards.zip` | 内含 `cards.json`（约 13.9 MB，14,445 条） |
| `releaseDates.json` | `https://ygocdb.com/api/v0/releaseDates.json` | 各语种首发日期/卡包名（约 3.1 MB，14,445 条） |

### 写入

`tools/refresh_card_library.py`，`ygobot-card-library-refresh.timer` 每日 04:32：

1. 取 md5，与 `data/cache/cards.md5` 相同 → 只更新发布日期，跳过 2.5 MB 卡库下载。
2. 变化时下载 zip → 取 `cards.json` → 校验是 dict、条数 > 10,000、90% 以上有合法 `id` → 原子替换 `cards.json`，旧版留 `cards.previous.json`。
3. 下载发布日期 → 校验 list、条数 > 10,000、80% 以上有 `id` 和日期 → 原子替换 `card-release-dates.json`，旧版留 `.previous.json`。
4. 任何失败保留旧文件并退出非零；`flock -w 120` + `MemoryMax=350M` + `Nice=10`。

### 读取

- `statistics_card_names.public_index` 按 `cards.json` 的 mtime 自动重载，**不需要重启 QQ**；合并本地 `cards.cdb` 后得到约 15,300 张。
- `card_search._detail` 先用合并索引覆盖 `cn_name/sc_name/md_name/text/data`；`_public_exact_cards` 仍负责精确名/卡密。
- `card_search._local_release_lines` 按 `id` 读本地日期，格式：
  `OCG <卡包名> (<日期>)` / `TCG ...` / `简中 ...`；有本地日期就不抓单卡页，**不再附加“再版见百鸽页”**（批量本身只有首发）。
- 缺本地日期 → `_page_release` 原路径（24 h 缓存 128 张）。

### 限制

- 百鸽批量只有首发，没有单卡发行编号/再版列表；需要再版明细时仍以单卡页为准。
- 百鸽 API v0 字段可能变；校验失败保留旧库。

### 卡图全量预取（2026-11-23 起）

- `tools/prefetch_card_images.py` 逐个补 `data/card-images/<code>.jpg`；已有 `local_full` 直接跳过，可断点续跑。
- 候选 15,297 张；实测缺失约 14,800 张、约 **1.5 GB**（平均 94–107 KB/张）；限速 4 张/s、`Nice=15`，磁盘 <3 GB 或内存/PSI 超限自动停。
- 首次一次性 bulk（23:10 已补 10,050/14,359、0 失败，预计 23:30 前后完成）；之后 `ygobot-card-image-prefetch.timer` 每日 05:40 只补新增/缺失（15 min 预算）。缩略图仍由网页首次访问时从原图派生。
- 回滚：停 timer/临时 unit；删 `data/card-images/` 中不需要的原图即可；不改数据库。

## 3. 卡片人口底座（`qq-card-snapshot.json.gz`）

- 构建：`tools/precompute_qq_card.py --snapshot`，`ygobot-qq-card-snapshot.timer` 每 10 分钟检查。
- 内容：前 100 人口（最新有效首局/选中场次）+ 选中场次所有构筑的主卡张数（已按 `card_identity` 合并 canonical）+ 卡名/别名映射 + `top_codes` + `built_at/roster_members/revision`。
- 体积：约 190 KB；构建 7–24 s（名册未变/年龄 <50 min 直接跳过）。
- 读取：`bot/qq_card_cache.py` 的 `inputs_for`；名字/别名直接查快照映射，不再走 `resolve_card` 的 `stat_build_cards` 扫描。
- 兼容：名册成员变化或年龄 >2 h 判未命中 → 回实时 `population()`；不在前百构筑的卡返回 0（不是查不到）。
- 快路径：`usage`/`flow` 在 QQ 统计锁外先读快照；`卡片` 内的使用量/流向也优先读快照。
- 验证：同库固定 `now` 对 4 张卡（灰流丽/增殖的G/黑魔导/神碑之泉）使用量+流向逐字段一致；生产 handler 0.3–2.5 s（含出图）。

## 4. 单卡胜率 200:200 底座（`qq-winrate-basis.sqlite3`）

- 构建：`tools/precompute_winrate_basis.py`，`ygobot-qq-winrate-basis.timer` 每 30 分钟（:17/:47）。
- 内容：`population_scope('200','200')` 下一次真实 `eligible_views` 的视角行（`check_files=False`、`annotate_series=False`）+ 当期 Top5 卡组列表；meta 带 `built_at/scope/members/revision/views`。
- 读取：`card_winrate._compute` 先 `qq_winrate_basis.load`；命中就用 `rows`/`popular`，缺失/过期/不兼容才回 `_matched_basis` + `_popular_decks`。
- 兼容：允许 1 h 内名册漂移（胜率是聚合口径，结果仍标生成时间）；不做“成员逐名相等”的硬拒绝，否则前 100 每换一次人就整份失效。
- 实测：13,010 视角 / Top5 / 1.3 MB / 构建 44 s；同一张卡实时 65–100 s → 有底座 **33.6 s**（剩余是 facts/对阵/汇总；P1 结果档案再命中则毫秒级）。
- 回滚：停 timer、删 `qq-winrate-basis.sqlite3`；回退 `card_winrate.py`。

## 5. 单卡胜率档案（`qq-card-winrate/<code>.json.gz`）

- 构建：`tools/precompute_qq_card.py --winrate`，`ygobot-qq-card-winrate.timer` 每日 00:30（1 h 预算，`--max-seconds 3600`）；取快照 `top_codes`（快照构建 `--limit` 上限 500，实际约 454 个卡号），每张约 1–1.6 KB。
- 读取：`qq_card_cache.winrate_get`；24 h 内直接 `messages(payload)`，未命中回 `card_winrate.collect` 并写回。
- 2026-11-24 实测：252 张新卡 149.5 s（0.1–26 s/张）、0 失败；**快照内全部 454 个卡号已预热**（目录 455 份，含旧长尾）。当前进度看 [`../core/CURRENT_STATE.md`](../core/CURRENT_STATE.md)。
- 限制：只覆盖快照 `top_codes`（当前 454）；快照外的长尾按需实时并写回。胜率口径仍是 `card_winrate` 原实现（双方当前前 200）。
- 观测：命中/未命中打点 `cache_result`（`card_usage/card_flow/card_winrate`），`qq_weekly_report.py` 输出命中率；未命中 Top10 卡号一并列出。

## 5. 定时器

| 单元 | 时间 | 作用 |
|---|---|---|
| `ygobot-card-library-refresh.timer` | 每日 04:32 | 卡库/发布日期 |
| `ygobot-qq-card-snapshot.timer` | 每 10 分钟 | 卡片人口底座（fresh 跳过） |
| `ygobot-qq-winrate-basis.timer` | 每 30 分钟（:17/:47） | 单卡胜率 200:200 底座 + Top5 |
| `ygobot-qq-card-winrate.timer` | 每日 00:30 | 快照内全部卡号（当前 454）的胜率档案（1 h 预算，先于 03:20 玩家任务） |

均 `Nice=15`、`MemoryHigh/Max` 限制、抢 `data/cache/batch.lock`；压力大时跳过并保留旧产物。

## 6. 验证与回滚

验证：

```bash
ls -l /opt/ygobot/data/cache/cards.json /opt/ygobot/data/cache/card-release-dates.json
cat /opt/ygobot/data/cache/cards.md5
journalctl -u ygobot-card-library-refresh.service -n 20 --no-pager
journalctl -u ygobot-qq-card-snapshot.service -n 20 --no-pager
journalctl -u ygobot-qq-winrate-basis.service -n 20 --no-pager
ls -l /opt/ygobot/data/cache/qq-winrate-basis.sqlite3
ls /opt/ygobot/data/cache/qq-card-winrate | wc -l
```

回滚：

- 卡库：停 `ygobot-card-library-refresh.timer`；用 `cards.previous.json` 覆盖 `cards.json`、删 `cards.md5`；`card-release-dates.previous.json` 同理。
- 卡片底座：停 `ygobot-qq-card-snapshot.timer`；删 `qq-card-snapshot.json.gz`；QQ 回落实时路径。
- 胜率底座：停 `ygobot-qq-winrate-basis.timer`；删 `qq-winrate-basis.sqlite3`；恢复 `card_winrate.py` 备份。
- 胜率档案：停 `ygobot-qq-card-winrate.timer`；删 `qq-card-winrate/`。
- 代码：恢复 `data/config-backups/card-local-detail-20261123/`、`qq-card-cache-20261123/` 中对应文件并重启 `ygo-qq`。

## 7. 相关历史

- [`WRAPUP_QQ_CARD_FAST_20261121.md`](../wrapup/WRAPUP_QQ_CARD_FAST_20261121.md)：查卡提速、详情对齐、发售来源。
- [`WRAPUP_CARD_PROFILE_20261111.md`](../wrapup/WRAPUP_CARD_PROFILE_20261111.md)：卡片合并转发。
- [`WRAPUP_CARD_USAGE_GAME1_20261111.md`](../wrapup/WRAPUP_CARD_USAGE_GAME1_20261111.md)：使用量/流向口径。
- [`CARD_MATCHUPS_20261109.md`](CARD_MATCHUPS_20261109.md)：单卡胜率口径。

## QQ 查卡精简

QQ「查卡」精简上线。单卡先图后文，只显示首发日期及适用的 OCG 禁限。有图发送失败或无图时退回文字。多候选最多五个卡名，编号沿用会话实际序号，提示「注：回复编号选卡，或输入完整卡名」。 OCG 日期缺失时使用 TCG 日期，禁限状态复用现有 OCG 禁限表。无本地日期时恢复原有单卡页缓存兜底。卡片合并记录和其他统计选卡仍调用原格式。

2026-11-25 19:49:44（北京时间）上线。语法、单卡、无图、图片拒收、翻页编号与数字选卡检查通过。生产 ygo-qq 已连接 NapCat，网页健康 HTTP 200。

从 `/opt/ygobot/data/config-backups/qq-card-reply-20261125/` 恢复 `bot/card_search.py`、`bot/service.py`、`bot/qq.py` 三份原件，经维护者确认后只重启 ygo-qq。

## QQ 查卡图片语种

QQ 查卡语种已上线。按百鸽已生效的简中发行记录确定是否优先查 sc；独立语种缓存按卡保存验证后的 sc 或 jp，对已确认同图的卡保存 jp-after-sc，后续命中不再联网比对。旧原图无语种标记，先重新判定。日文图补【中文卡名】和中文效果，标点与前字绑定。 确认后的结果落到 `data/cache/qq-card-language/`；下载异常保留既有冷却。网页、查卡以外的回复和 OneBot 发送实现保持原路径。

2026-11-25 20:03:02（北京时间）部署。生产验证「无穷方界器 生祖」缓存命中仍附译文、零 CDN 请求。仅重启一次 ygo-qq，NapCat 重连正常，网页健康 HTTP 200。

从 `/opt/ygobot/data/config-backups/qq-card-language-20261125/` 恢复 `card_search.py` 与 `service.py`，移除新增的 `qq_card_image_language.py`，经确认后只重启 ygo-qq。

## 百鸽简中卡图落盘与增量

百鸽简中卡图同步已启动，首次补齐与后续增量都按 SC/JP 清单摘要筛选，缓存落在 `data/cache/qq-card-language/sc/`。和超先行同一日程，每小时 :03、:18、:33、:48。单线程每 5 秒最多请求一张，每批最多 12 分钟，资源守卫或 CDN 限流时暂停。 同文件摘要的 sc/jp 只作为日文。镜像工作需要按 SC 清单确认大小、摘要、图片格式，写盘后才提交进度。定时任务利用 HTTP 缓存验证字段，并按上轮已完成的摘要增量同步。历史查询入口此次未修改。

首次任务已确认落盘首张，现有 QQ 和网页继续运行，网页健康 HTTP 200。 暂停或回滚时停止 `ygo-sc-card-image-sync.service` 并禁用 `ygo-sc-card-image-sync.timer`，已下载缓存可保留。

## 查卡慢请求只读核查（2026-11-26）

维护者提供 09:46 搜索、编号选卡后慢回图的记录，要求检查预存储为何未消除延迟。本轮仅核对原请求、生产代码摘要、目标缓存和已有资源采样；未运行真实查卡重放、CDN 探针或压力测试，未改生产代码、配置或重启。

对应追踪号 `a20be507614f`。原始阶段记录显示主要耗时在 handler，统计锁及线程调度等待很短，结果发送确认成功。阶段数值、缓存进度及资源数字统一记录在 CURRENT_STATE，本地证据位于 `workflow-results/qq-card-latency-20261126/`。09:50 原巡检自动生成的 `qq_reply_latency` 取证也关联了该追踪号。

已核实的机制缺口：

- `data/card-images/<code>.jpg` 的原图预取与 `data/cache/qq-card-language/` 的查卡语种缓存是两条路径。`resolve()` 不会直接读取无语种标记的旧原图；简中已发行且语种缓存缺失时，`_choose()` 在请求期间取 SC/JP 比较并落盘。本次卡图确在请求期间写入独立 SC 缓存，后台同步进度中尚无该卡。
- `compact_lookup_reply()` 的禁限查询调用 `_select_table()` → `_limits()` → `CardSearch._request('limits.json?show=all')`。核查时为最长一小时的进程内缓存，过期或重启后可能联网，不能把卡名、日期、原图落盘等同于完整回复离线。本次没有独立禁限阶段，无法确认它具体占时。
- 同期资源采样和主缺页增量证明 QQ 有显著磁盘调页；胜率底座定时任务与请求时间重叠，但这只能说明相关，不能认定它独自造成压力。SC 同步已在此前因资源守卫暂停，本次不是后台 SC 同步正在批量下载。

结论是语种缓存未覆盖导致请求仍可能联网，并叠加真实换页压力；现有日志不足以精确拆分 handler 内的网络、读盘、图片处理和禁限查询各占多少。后续方案应让后台预存储覆盖实际查卡语种路径、持久复用禁限数据，并遵守正常服务优先；不直接使用无语种证据的旧图改变语种规则。本节为修复前的只读核查；现行修复与回滚见下节。

## 禁限表每日持久缓存与离线补图（2026-11-26）

维护者要求禁限表每 24 小时更新，并明确批准本机离线加速补齐简中图。原图、SC 语种图分开统计，不能以原图预取完成代表 SC 已齐；原语种判断、回复格式和后台增量策略保留。

`tools/refresh_card_library.py` 复用既有每日卡库定时任务，独立刷新卡库、发行日期、禁限表；任一来源失败不阻止其他来源更新。`--limits-only` 可仅补禁限表。完整当前及历史数据校验通过后，以 `{checked_at, payload}` 原子写入 `data/cache/card-limits.json`；格式错误或源站失败保留旧表及原核验时间，不把失败标为更新成功。

`CardExtras._limits()` 优先读取该快照，按文件指纹复用解析结果。后台原子替换后自动重载，QQ 后续重启也不丢缓存；有效旧表过期仍可服务，等待下一轮后台更新。首次缺失或文件损坏且进程没有旧表时，沿用单次来源兜底并落盘，校验失败不能假称无限制。表的生效日期及历史月份选择继续用原逻辑，提前公布的未来表不覆盖已生效表。

补图由工作站按现有 SC/JP 清单摘要差异选取未完成项，下载不占生产计算资源。每批最多 100 张，上传包仅允许数字文件名；服务器使用现有资源守卫，在写盘前校验大小、摘要和图片格式，以 ygo 身份逐文件原子替换。补图不覆盖同步进度文件，由原同步程序识别已补文件后记录，避免并行进度丢失。CDN 拒绝或限流停止请求，服务器压力高时批次等待，原自动同步可继续断点执行。

验证包含语法、禁限快照重启复用、过期保留、文件替换重载、损坏回退、当前/历史过滤、正常查卡展示、无效/失败刷新保全，以及卡库失败不阻断禁限更新。生产首次刷新后，以禁止联网的依赖执行当前表、历史表及查卡格式路径通过；未发送测试 QQ 消息。经维护者单独批准，录制空档仅重启 ygo-qq，NapCat 与其他业务服务未重启。版本与补图进度只在 CURRENT_STATE 维护。 离线补齐已通过来源清单覆盖核对：复用同步程序及每批接收时的摘要校验回执，逐项核对磁盘文件大小，不重复全量哈希；最后失败项补试成功。实际取图入口在禁止联网条件下确认返回 SC，读取耗时仅为取图步骤，不冒充 QQ 端到端回复耗时。覆盖证据见 `workflow-results/card-cache-daily-20261126/final-coverage.json`。

回滚：先与线上最新文件对比，保全后续变更，从 `data/config-backups/card-cache-daily-20261126/` 恢复 `bot/card_extras.py`、`tools/refresh_card_library.py`，经维护者批准后仅重启 QQ。已下载图和禁限快照可保留；暂停本机补图只结束本轮离线进程，不影响原服务器定时器。

## 超先行关键词候选遗漏（2026-11-26，只读复核）

维护者在补图完成后要求核查「伟魔贤王 恩底」缺少「圣魔之贤王 恩底弥翁」的候选，并询问是否应本地实现百鸽式搜索。检查范围仅为收录、匹配和合并机制，未授权本轮修改冻结的搜索策略。

`CardSearch._handle()` 初次查询已执行 `_superpre_cards()`，按 id 排除重复后将结果加入百鸽候选；并非百鸽有结果便一律跳过超先行。区别在匹配：`_superpre_cards()` 仅检查卡的 `name`，将空白分词规范化后要求所有词都为同一卡名的连续子串，未使用百鸽式别名、错字或相似匹配。「伟魔贤王」不在库存名称「圣魔之贤王 恩底弥翁」中，所以无超先行候选可合并。更短的共同关键词或完整库存名称均可命中。

服务器只读调用实际 `_superpre_cards()` 验证原词、共同关键词及完整名，关闭依赖联网；证据与当前收录结果见 CURRENT_STATE。补齐图片缓存不会改变卡名搜索行为。后续可考虑在本地百鸽卡库与萌卡超先行库上共用卡名/别名检索，保留来源及卡号语义，外部 API 仅做未命中兜底；无需复刻百鸽未公开的全部算法。该只读复核后的实现、验证及回滚见下节。


## 本地统一卡名检索（2026-11-26）

维护者根据上一节结论明确要求修改，随后单独批准部署、仅重启 QQ 及必要时为本次上线验收越过额度保留线。范围仅为 `bot/card_search.py` 的搜索候选；卡图下载与语种、卡号和 CID 语义、权限与编号选卡保持原路径。

`_local_lookup()` 将本地百鸽卡库的各语种名字/别名与萌卡超先行名字放入同一个索引，按卡号去重，同号优先保留公开资料。公开卡库对象及超先行文件指纹变化时重建，其余请求复用规范化名字。优先精确名/别名，再多词连续子串；多词查询至少有一个长度不少于两字的准确词，其他长度为四至三十二字的词允许最多两次字符编辑，候选按准确度与距离排序。容错不用于数字卡号、单关键词或短词；只有容错结果时保留候选确认，不自动当作精确选卡。本地命中不请求百鸽搜索，本地未命中保留原外部搜索及本地 YGOPro 兜底。原会话上限、分页、五项展示与选卡逻辑继续复用。

验收覆盖原查询同时列出普通卡及超先行、简中/英文别名、全角数字、卡号/CID、按编号保留超先行来源与图 URL、保守容错边界、外部兜底、同号去重、分页和用户隔离、文件替换重载及候选上限。服务器真实卡库先验证候选，再在部署后通过实际 `handle()` 及 QQ 精简候选格式确认原查询包含目标，禁止搜索联网依赖；没有发送真实 QQ 测试消息。用例数、时点、线上摘要及进程状态统一记在 CURRENT_STATE，原始证据位于 `workflow-results/unified-card-search-20261126/`。

回滚前先对比并保全后续变更，恢复 CURRENT_STATE 所记备份中的 `bot/card_search.py`，属主 ygo:ygo，经维护者批准后仅重启 QQ。无需恢复卡库、卡图、禁限表或查询数据。当前只支持有准确关键词锚定的有限容错，不宣称完全复刻百鸽搜索算法或覆盖所有错别字。


## 查卡候选按已核验身份合并（2026-11-26）

维护者反馈「查卡 百兽之王」同名候选重复，明确批准修复与重启 QQ。根因是本地百鸽正式卡与萌卡超先行只按卡号去重，而现有身份表已经记录两号为同一卡。

`CardSearch._unique_cards()` 通过只读连接复用 `card_identity.reference()` 及其文件指纹缓存，不修改身份表或统计口径。本地搜索在精确匹配判断、候选上限和分页之前合并已核验身份；外部搜索结果展示入口也复用合并。组内优先保留匹配到的公开资料，其次为 canonical 号，保持候选组原有顺序。只有一个身份时直接返回详情。数字卡号精确查询仍返回指定卡号；未核验同名卡保持分开。身份表缺失、损坏或数据库无法读取时保留按原卡号区分的候选，不按名字猜测合并。身份表更新由已有指纹缓存自动识别。

验证：一次改动文件语法检查；6 项专项用例覆盖关键词/完整名直接详情、数字查卡、未核验同名保留、缺失/损坏表、身份表替换重载、正式资料优先及不同身份编号选择。此前本地统一搜索的 10 项通过结果沿用上一轮记录，未重跑。发布后以 ygo 身份调用实际 `handle()` 和精简回复路径，禁止网络连接，确认原查询返回一张正式卡、卡图及发行日期且无候选会话；未发送 QQ 测试消息。版本、备份、时点及服务状态只在 CURRENT_STATE 记录，证据在 `workflow-results/card-candidate-dedup-20261126/`。

回滚：先核对线上最新差异并保全后续修改，从 CURRENT_STATE 所记备份目录恢复 `card_search.py` 到 `bot/card_search.py`，属主 ygo:ygo，经维护者确认后仅重启 QQ。身份表、卡库与卡图无需回滚。
