# 玩家资料中间数据（2026-11-23）

## 前百构筑数字消歧

数字后加“卡组”可明确走关键词入口：`前百构筑 60卡组`解析成原`top100_deck(keyword="60")`，只匹配卡组名包含“60”的玩家，不要求卡组名含“卡组”，也不进入1/2消歧。仅命令解析和帮助增加该写法，不新增筛选、缓存或选人实现；裸数字的原范围/消歧规则保持。

1—100内的数字先复用原前百卡组索引做包含匹配，无匹配仍按该名次查；同时匹配卡组名时，在原`_top100_deck_candidates`会话中保存`purpose=rank_or_deck`，五分钟内1选名次、2选卡组关键词。1/2在该状态优先于其他编号；会话仍按conversation:user隔离。选2后唯一玩家直接出构筑，多个玩家沿用天梯名次选择并提示。索引、缓存和构筑生成实现不另建一套，范围外数字与热卡数字关键词规则不变。

数字初始请求不先发送“按顺序生成”；确认无歧义的名次目标或选择1后才发送生成提示。选择2走现有关键词查询提示/队列。普通权限仍适用，未新增授权能力。

最小验证仅新增四项（无匹配及范围边界、两分支及后续选人、会话/时效/后台提示、帮助与Side文案），旧组直接引用；一次实际缓存入口走完60消歧与选2后的构筑解析，无QQ发送和图片生成。源码版本、备份及执行记录见CURRENT_STATE。回滚本轮三文件并仅重启QQ，不回滚缓存/表或其他服务。

## 2026-11-30 前百构筑共用选样候选（未上线）

前百构筑关键词索引读取现有前百共用快照，缺失则回共用population选择器，取消独立名册缓存造成的选样分叉。默认构筑详情采用共同选中摘要；构筑档案及内存回复校验该摘要。图和YDK下载通过同一摘要固定来源，推测Side冲突保护保留。显式历史摘要及分享链接授权范围继续按原规则处理。

候选覆盖选中构筑不匹配时拒用档案、YDK摘要固定和推测Side冲突不并入。状态、版本、相关用例总结果见CURRENT_STATE；当前未重启QQ。回滚恢复发布前原件，不改NapCat或QQ账号链路。


> 现状入口：[`../core/CURRENT_STATE.md`](../core/CURRENT_STATE.md)。本文只写玩家六段的缓存边界、文件、验证与回滚。
> 旧过程：[`WRAPUP_QQ_PROFILE_REUSE_20261118.md`](../wrapup/WRAPUP_QQ_PROFILE_REUSE_20261118.md)、
> [`WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md`](../wrapup/WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md)。

## 1. 结论

| 段落 | 做法 | 年龄 |
|---|---|---|
| 历史 / 当月历史 | **不缓存**，每次 `PlayerHistory` 取萌卡 API | 实时 |
| 构筑 | 本地档案 + 分享链接实时生成 | 1 h，`latest_recorded_at` 更新即重算 |
| 对局胜率 | 本地档案 | 24 h |
| 换备 | 本地档案 | 24 h |
| 录像 | 实时（按用户订阅/链接） | 实时 |

原因：`历史`/`当月历史` 走萌卡外部 API，100 人每小时预计算会产生 200+ 请求/小时；维护者 2026-11-23 决定不缓存。

## 2. 文件与模块

- `bot/qq_profile_cache.py`
  - `cache/qq-profiles/<sha1(player)>.build.json.gz` + `.build.png`
  - `.winrate.json.gz` / `.side.json.gz`
  - 原子写；按玩家 hash，不把玩家名写进文件名。
- `tools/precompute_qq_profiles.py`
  - `--build`：只看前 100；有新录像或档案过期才重算。
  - `--winrate` / `--side`：按 24 h 补齐。
  - 统一 `Nice=15`、资源守卫、`batch.lock`。
- `bot/service.py`
  - `_deck_build_text`：进程内缓存 → 磁盘构筑档案 → 实时；分享链接仍按当前用户实时生成。
  - `_top100_deck_text`：`前百构筑 关键词` 不再扫 2 万条最新视角，改读 web 的 `data/cache/roster.json`（100 人/卡组，10 分钟刷新；QQ 读取上限 30 分钟）。实测“地机”3 人命中 **0.016 s**；唯一命中再走构筑档案。
  - `_game_winrate_text` / `_side_plan_text`：档案 → 实时 → 写回。
  - `玩家` 的 `_player_profile_job` 不改循环：历史/当月实时，其余走上述缓存。

## 3. 构筑档案的边界

- 存：`person`、`cards`、`inferred_side`、`selected`、`deck_ids`（当前可见录像 id）、`latest_recorded_at`、`built_at`。
- 不存：分享链接、YDK URL、`visible_replays`（按用户订阅过滤）——每次请求实时生成。
- 失效：`latest_record` 用 `replays.recorded_at`（**不是 `saved_at`**）；新对局/新构筑才重算，下载旧录像不触发。
- 缺图：`image_stats.missing` 时只进进程内缓存，不写磁盘，避免缺图固化。
- 分享链接：默认 5 h 到期（`link_hours`），每次按用户重新创建；不会出现“存下来的死链”。

## 4. 定时器

| 单元 | 时间 | 作用 |
|---|---|---|
| `ygobot-qq-profile-refresh.timer` | 每 15 分钟（:09/:24/:39/:54） | 构筑，只算有新录像的 |
| `ygobot-qq-profile-daily.timer` | 每日 03:20 | 胜率/换备 24 h |

- 构筑全量首轮：100 人约 2m55s；热后单玩家 1.5–10 s。
- 发布时实测：构筑 100/100、胜率 60/100、换备 92/100；余下由 03:20 自动补。**当前进度看 [`../core/CURRENT_STATE.md`](../core/CURRENT_STATE.md)**。
- 胜率/换备全量一轮约 10–15 min（热后单张 4–7 s / 1–3 s）。

## 5. 验证

```bash
ls /opt/ygobot/data/cache/qq-profiles/*.build.json.gz | wc -l
ls /opt/ygobot/data/cache/qq-profiles/*.winrate.json.gz | wc -l
ls /opt/ygobot/data/cache/qq-profiles/*.side.json.gz | wc -l
journalctl -u ygobot-qq-profile-refresh.service -n 20 --no-pager
journalctl -u ygobot-qq-profile-daily.service -n 20 --no-pager
```

离线对照（生产只读）：

- 构筑缓存文字 0.03 s；与实时同玩家同 `now` 的 `person/cards/inferred_side/selected` 一致。
- 胜率首次 15.4 s → 命中 0.00 s，文本一致。
- 换备首次 3.43 s → 命中 0.00 s，页列表一致。
- `--build` 第二轮 99/100 跳过；不会因下载旧录像反复重算。
- `前百构筑 关键词` 走 `roster.json` 索引：`地机` 命中 3 人，实测 0.016 s（旧路径要扫 2 万视角，I/O 压力下 20–30 s）。
- 观测（2026-11-24 起）：`deck_build`/`side_plan`/`game_winrate`/`top100_deck_index` 打 `cache_result` hit/miss；数字/next 选择消息标签为 `deck_select`/`card_select`。`qq_weekly_report.py` 输出各缓存命中率、锁等待归属、每命令最近样本时间。

## 6. 限制与待办

- `历史`/`当月历史` 每次 2–3 s 外部 API；`玩家` 的主要剩余耗时在这里。
- `玩家` 端到端未主动发测试消息；等自然命令采样。
- 构筑档案的 `deck_ids` 依赖 `replays` 索引；新录像若尚未索引，链接可能少一条，图像/文本仍按 `stat_views`。
- 胜率/换备未覆盖的玩家首次仍走实时；03:20 后补齐。

## 7. 回滚

1. 只回滚“前百构筑关键词索引”：恢复 `data/config-backups/deck-index-20261123/bot/service.py` + `qq_profile_cache.py`，重启 `ygo-qq`。
2. 回滚整套玩家档案：停 `ygobot-qq-profile-refresh.timer`、`ygobot-qq-profile-daily.timer`；删 `data/cache/qq-profiles/`；恢复 `data/config-backups/qq-profile-cache-20261123/bot/service.py`（原 `44d4bd…`），重启 `ygo-qq`。
3. 不改数据库、采集、NapCat。

## QQ 回复第一批 · 第一阶段离线候选

维护者 2026-11-25 批准：换备改为固定前百饼图前 5 卡组、先后攻各取最近一局（第二阶段待审后实现）。第一阶段单卡胜率、对局胜率的 QQ 展示按胜 /（胜 + 负），少于 10 局只显示战绩。维护者 2026-11-25 13:58 确认 QQ 回复统一去掉图标，段落标题用【】，提示以「注：」开头。单卡分实际使用、起手抽到两条，各自按档案原序列榜，满榜可超过 15 行。

对局胜率档案候选继续使用原有有效期与写入路径，保存统计数据供 QQ 即时排版。首次读取旧文案档案时按原查询路径升级。预计算继续按现有定时器和资源守卫补齐。单卡胜率沿用原档案，网页共用的 `card_winrate.collect` 数据与 `card_statistics.win_rate` 保持原口径。

五个候选文件通过语法检查。更新展示和双档案测试后 37 项通过 36 项，唯一失败是原版亦复现的构筑录像范围断言。 样例见 `workflow-results/qq-reply-batch1-20261125/`。

服务器原件在 `/opt/ygobot/data/config-backups/qq-reply-20261125/`。若上线后回滚，核对现网版本后恢复其中的 `bot/card_winrate.py`、`bot/game_winrate.py`、`bot/service.py`、`tools/precompute_qq_profiles.py`，移除本阶段新增的 `bot/reply_format.py`，经维护者确认后重启 `ygo-qq`。旧版遇到只含结构化数据的胜率档案会走原有查询并写回旧文案。

## QQ 回复第一批 · 第二阶段离线候选

维护者 2026-11-25 批准换备按固定前百饼图前 5，先攻、后攻各取最近一局有效 Side。单卡胜率和对局胜率的 QQ 展示平局不计入分母。单卡两榜各按档案原序最多列 5 个，最好打的榜也保留胜率等于或低于 50% 的卡组。单卡胜率和对局胜率有胜负记录的各行均显示百分比，包括前百饼图榜与不足 10 局的样本。

换备通过 QQ 入口传入固定名单，共用网页原有的有效 Side、排名过滤和构筑范围。24 小时档案按回复格式版本命中，旧档案按既有缺失路径刷新。QQ 的历史图和文字使用独立格式化，网页的历史默认格式继续由原方法生成。玩家预览读取本次历史与构筑结果，合并转发图片节点先图后文。

12 个候选文件通过 py_compile。68 项检查通过 67 项，唯一失败是生产基线也复现的构筑录像范围断言。 样例见 `workflow-results/qq-reply-batch1-20261125/`。

上线后回滚时，从 `/opt/ygobot/data/config-backups/qq-reply-20261125/` 恢复 9 份原件，移除三份新增模块，经维护者确认后重启 ygo-qq。旧程序按原路径重建已切换成新格式的个别档案。

## QQ 回复第一批 · 换备重排与前百饼图

换备的换入、换出分别列行，卡名按最多三张换行。每条最多 15 行，续条标题加「（续）」。同方向的连续行以五个空格对齐。无可用换边局时独立回复和玩家合并记录均只显示一行。优先用简称表，未命中时按已定的「欢聚友伴·」系列前缀规则修剪。

前百饼图从现有饼图预计算任务的同一份名册数据生成，复用现有资源守卫。QQ 通过 `data/cache/deck-pie/qq-parts.zip` 读饼图、全部明细图和结论。饼图标题显示名册数据时间。明细标题后显示其中的交集人数，图底解释交集计数。原网页成品及默认渲染仍按原路径生成，QQ 在暂无有效成品时提示稍后再试。上线前从现有名册快照低优先级预生成首份成品。

15 个候选文件通过 py_compile，77 项测试通过 76 项，唯一失败是原版也复现的构筑录像范围断言。 样例见 `workflow-results/qq-reply-batch1-20261125/`。

上线后回滚须核对线上版本后，从 `/opt/ygobot/data/config-backups/qq-reply-20261125/` 恢复 11 份原件，移除 `reply_format.py`、`qq_side_reply.py`、`qq_history_reply.py`、`qq_pie_reply.py` 四个新增模块，经维护者确认后重启 ygo-qq。旧版会读取原有饼图文件，新的 QQ 饼图档案可以忽略。

## QQ 回复第一批 · 生产验证

2026-11-25 14:48:36（北京时间）安装并重启一次 `ygo-qq`，NapCat 保持原运行实例。维护者 2026-11-25 批准：换备改为固定前百饼图前5卡组、各取最近一局；单卡胜率、对局胜率平局不计入胜率。
`ygo-qq` 启动后已连接 NapCat，网页健康检查为 HTTP 200。在生产机以 ygo 身份从实际缓存走「单卡胜率 灰流丽」和「前百饼图」命令回复路径，两条胜率回复和饼图、明细 JPEG 均通过验证。维护者允许省略真实 QQ 消息发送。
15 个候选文件通过 py_compile，77 项测试通过 76 项，唯一失败是生产基线也复现的构筑录像范围断言。线上摘要见 CURRENT_STATE。

核对线上摘要与此次版本后，从 `/opt/ygobot/data/config-backups/qq-reply-20261125/` 恢复 11 份原件，移除四个新增模块 `reply_format.py`、`qq_side_reply.py`、`qq_history_reply.py`、`qq_pie_reply.py`，经维护者同意后重启 `ygo-qq`。

## QQ 图样调整

QQ 历史和当月历史恢复改造前绘图样式。普通历史图固定取已获取序列的最后 50 局，文字仍按原最近最多 100 局。当月沿用原完整月图。QQ 前百饼图切换为 1800×1350，明细与网页默认图保持原样。

普通历史的旧实现并行取两页，每页 50 局。第二页失败时第一页仍可出图，旧绘图函数自身没有固定 50 局上限。历史截图当时的请求结果未取得。QQ 普通历史绘图入口现在明确使用最后 50 局；查询、文字和当月原绘图函数继续沿用现有实现。

旧画法单页回放与恢复图逐字节一致，终点 1633；月图与旧画法逐字节一致。生产命令回复路径已读取并解码 1800×1350 饼图及明细，历史渲染入口核对通过。NapCat 已重连接口，网页健康 HTTP 200。 样图见 `workflow-results/qq-chart-style-20261125/`。

回滚从 `/opt/ygobot/data/config-backups/qq-chart-style-20261125/` 恢复三份原模块及 `cache/deck-pie/qq-parts.zip`，经维护者确认后仅重启 ygo-qq。

### QQ 前排卡组信息

发送 `前排卡组信息`，QQ 从与网页共用的名册读取实际排名、玩家及卡组。第 1 至 20 名各占一行，卡组未知显示“未识别”。沿用名册 30 分钟时效；缺榜、重号、缺少前二十名次或过期时提示稍后查询。验证从群指令解析进入消息处理，用乱序名册核对完整 20 行及异常提示。回滚时撤回本指令的解析、帮助、回复三个改动。

## 胜率命令名称与玩家聚合

正式命令统一为 `胜率 [玩家名]`，`对局胜率` 保留兼容别名，均进入原 `game_winrate` 查询。未指定玩家仍按 QQ 绑定解析。帮助名称、示例、未绑定提示、统计中和异常提示统一使用“胜率”。

`玩家` 原有历史、当月历史、构筑、胜率、换备、录像六段继续保留，内部使用正式命令读取胜率，沿用原统计锁、档案与缺失回退；合并转发失败仍逐段发送。验证覆盖新旧名、空参数/含空格/超长玩家名、绑定提示、单卡胜率不受影响，以及玩家段落只出现一次胜率与转发回退。验证使用实际候选函数及查询/发送替身，未执行生产统计或 QQ 发送。部署状态只看 CURRENT_STATE。

发布前逐文件比较线上最新与本轮 baseline，存在差异先合并；备份后仅发布 commands.py、help.py、service.py，经维护者确认在录制及任务空档仅重启 ygo-qq。回滚按同样差异保护恢复本次生产备份，再经批准重启 QQ。本地候选可撤回至同目录 baseline，无生产回滚事项。

### 胜率与前排合并发布验证及回滚

合并候选通过语法和相关最小用例。生产实际 `handle_text` 读取已有名册得到有序前二十行；群免@入口识别“胜率 亚翁”和“前排卡组信息”。胜率入口用取数替身验证新旧名称与缺省绑定，玩家聚合沿用本地实际函数验证结果，不重复生产重算或发送测试消息。仅 QQ 重启并确认在线，Web/采集进程号未变，健康 200。systemd 提示其他磁盘 unit/drop-in 有变化，本轮未执行 daemon-reload。

本次生产原件备份 `/opt/ygobot/data/config-backups/winrate-front-20261127-102302`，包含三份原文、逐文件差异和部署回执。回滚先对比当前线上与本次发布版本，保全后续改动，再恢复备份的 commands.py、help.py、service.py，chown ygo:ygo，经批准在任务空档仅重启 ygo-qq。

## 当月历史翻页上限（2026-11-29）

维护者 2026-11-29 批准仅重启 QQ。月历史仍按 50 局/页顺取，`bot/player_history.py` 的 `MONTH_MAX_PAGES` 由 8 提高到 16（400 → 800 局）；统计口径、40 秒超时、缓存和提示语不变。起因是 WL无泪 11 月 461 局（11-29 已 489 局）超过 8 页上限，触发“对局过多或接口异常”的拒答；线上 trace `fdb54bb0bdad` 显示第 1–8 页全部成功、没有第 9 页。

验证：以线上部署文件（LF SHA16 `84d53eaf6ada9d49`）在服务器直接查询 WL无泪，4.5 秒返回 11 月 489 局、胜率 64.62%、分数 1596.35、排名 9；本机同文件旧上限复现原报错（14.2 秒），新上限返回完整月统计（17.4 秒）；461 局固定数据与月初边界用例、`py_compile` 通过。仅重启 `ygo-qq`（PID 1042470 → 1521458），NapCat 在线，Web/采集未动，健康 200。

回滚：从 `/opt/ygobot/data/config-backups/monthly-cap-20261129-221439/bot/player_history.py` 恢复，`chown ygo:ygo`，经批准仅重启 `ygo-qq`。
