# QQ 命令分阶段耗时观测（2026-11-15，本地候选）

## 使用量绘图续修（2026-12-01）

真实使用量仍慢的续报已确认命中共用快照，主要耗时在绘图。缓存读取快不等同完整QQ出图快；绘图阶段还包含首次导入、字体、栅格化和编码，旧观测没有进一步拆分，不将全部耗时直接等同某个子步骤。

使用量三图现复用项目已有Pillow、字体及文字帮助函数，减少请求内加载依赖及工作集；取数和统计函数保持，三图含义、原文、颜色、未知项、百分比显示规则和PNG格式保持，不另造图像缓存或预热任务。实际ygo缓存出图只测一次，不发送QQ消息；资格快照不兼容时不绕过校验，以原后台发布为前置。时间、版本、原始证据及回滚备份统一见CURRENT_STATE和本轮结果（本地 `workflow-results/qq-slow-20261201/usage-render-results.json`），不将独立入口耗时冒充完整QQ网络回复。

## 缓存链路修复（2026-12-01，已加载）

QQ使用量/流向缺快照时共用原qq_card_cache的输入准备、构建及原子发布，进程内合并同条件工作，并获取原batch.lock和请求资源守卫；不能获得资源时返回现有暂不可用提示，不另走逐卡population。发布前复核当前前百成员，失败保留旧文件；usage/flow各自原场次规则保持。单卡胜率共用写入函数保持bool接口，诊断复用既有cache/code/outcome/reason字段，QQ处理拒绝结果，不在请求内无限重算。

玩家资料的受控任务持有统计锁直到真实线程结束；用户等待超时与后台结束分开，避免取消等待后提前释放计算名额。构筑、胜率、换备的有效缓存先读取，缓存缺失再进入原统计队列；保留私有分发、权限与绑定等待语义。新增用例与候选状态统一见CURRENT_STATE及合并验证（本地 `workflow-results/qq-slow-20261201/repair-results.json`）。已按维护者授权加载QQ/Web并完成必要缓存入口验收，未重跑本地组或发送QQ测试消息；具体生产证据和耗时边界见CURRENT_STATE。回滚先以部署时备份对比最新文件，只撤本轮修复，不回滚数据或其他服务。

## 多种命令变慢的只读归因（2026-12-01）

现有预存及按需落盘确实存在。续查以最新生产源码、实际loader和有限历史日志确认：单卡预热的名字解析异常会中止整批；非阻塞抢批锁与长退避使刷新错过窗口；成员变化后成品被正确拒绝，但补齐未及时衔接。QQ使用量/流向的快照缺失回退直接取人口并回复，没有接已有共用快照补写；不能把网页query-cache已落盘等同这两个QQ入口也已覆盖。单卡胜率则确有落盘，QQ忽略共用写入的False返回，历史无法精确还原每次拒绝原因。

玩家资料用wait_for等待线程，外层超时释放统计锁并不结束工作线程，后续统计可以与它重叠。修复应让计算名额覆盖真实工作生命周期，保持轻量缓存读取不排重计算队列。继续区分回执、最终发送与完整命令耗时；接口确认可对应错误或部分结果，嵌套/并行阶段不相加。

具体时间、版本、样本及未确认项统一见CURRENT_STATE和链路结论（本地 `workflow-results/qq-slow-20261201/cache-chain-findings.json`）。应在现有模块补断点，不新增同义缓存/调度器，不放松资格/G1/质量校验。本轮仅生产只读，无业务改动、部署、重启或业务测试；无生产回滚事项。

用户要求增加QQ命令各种耗时观测。已明确允许突破40%额度保留线，先追加5个百分点，后再追加5个百分点；本轮停止线77%，不以自动用量读数精确归属于当前聊天。未授权本任务线上重启，尚未部署/提交推送。

现有command_complete只到前台on_event返回，慢命令的后台工作可能尚未开始；不能把回执耗时称为完整查询耗时。新增记录复用qq-diagnostics.jsonl及原有8MiB×3份/90天边界，无新探针、定时器、依赖、数据库表或业务参数。

- foreground：前台入口（含回执）；background_job：慢命令/构筑/历史/玩家资料/查价后台总时长；handler/worker：命令处理及线程实际执行，executor_wait区分线程调度等待。
- statistics_wait/hold：统计队列等待与持锁时间，保持锁、FIFO与既有超时行为。取消等待者不释放别人的锁；超时回执后线程可能继续，worker只在真实结束时记录完成。
- card_search_total、card_flow_total、card_winrate_total、card_usage_total、top100_pie_total、deck_build_total；build_query、thumbnail_wait、card_winrate_query；使用量/流向内部statistics_collect与image_render分开。并非所有命令所有内部步骤均已拆分，命令分支标签不冒充全覆盖。
- reply_total/outbound_submit/send_wait/onebot_api：发送总计、提交、锁/节流/序列化等待和OneBot接口耗时。去重或拒绝时不执行回调，缺send_wait不解释成0；retcode成功不证明收件人看到。既有reply_complete success仍保留。
- 同一trace贯穿后台任务和to_thread，span/parent_span描述嵌套。所有计时为单调时钟墙钟耗时，包含子阶段/并行，不能相加。outcome ok/error/cancelled仅表示Python调用状态；捕获异常后返回错误文案仍可能ok，不能等同业务成功。
- 不记录命令文本、卡名、玩家名、群号、账号或凭据；白名单仅阶段/操作枚举、随机追踪编号和数值。计时写盘失败不改变业务结果。

## 汇总与验证

`tools/qq_weekly_report.py --log-dir <日志目录> --days 1 --out <输出文件>` 沿用既有只读日志周报入口，末尾增加按命令/阶段的完成数、采样数、p50/p95/样本最大值、异常/取消数，按p95排序；每组保留文件读取顺序末2000个样本、最多256组。旧日志/无字段显示未观测；不自动认定根因。现有脚本文件遍历/日志读取策略未在本轮重写，因此并非全新有界日志解析器。

本地Python3.14：新增7项专项测试+14项原命令/卡片回归共21项通过，编译和diff检查通过。覆盖上下文跨后台/线程、取消排队、锁释放、取消后线程继续、隐私、日志故障、旧字段缺失及样本上限。另跑QQ恢复回归有1个失败（recovery.failures为0、旧断言要求1），HEAD原qq.py隔离运行同一失败，未修改断言，未宣称全量通过。两出图文件剥离phase与观测import后AST与HEAD相同。

## 版本、上线与回滚

源码7文件清单、完整raw/LF SHA、候选副本及patch保存在 `D:/pythons/qq-replay-bot/workflow-results/qq-timing-20261115/`。qq_diagnostics候选rawSHA前16：e20b232d58695aca。未做线上查询/写文件/重启/发送消息，无生产回滚事项。安卓及其他未提交改动未动。

将来上线前重新diff生产最新7文件中实际已存在的6个代码文件与本地基线（测试不部署），有差异保全并合并；逐文件备份/chown/编译。仅QQ进程调用链加载观测，首次启用须用户另行授权重启ygo-qq，NapCat不动；共享service/出图文件无需为本次观测主动重启collector/web。服务器Python3.12验证、真实QQ自然样本和周报真实阶段排行仍待验收；不要主动发无业务测试消息。回滚先diff后恢复部署时实际备份并经授权重启QQ，保留日志/数据，不回滚数据库。

## 用户等待时间线补齐（2026-11-16，本地未部署）

用户强调接收/反应/发出的直观等待，授权53%起再用最多5个百分点，末次58%已停扩展。当前service此前观测接线已不在最新版，故在当前文件上重新接入handler、后台job、线程/队列观测，保留近期统计链接修复等业务代码，不用旧service覆盖。未改业务策略、线程/缓存/超时参数、安卓，未重启/部署/发QQ消息/提交推送。

新增command_timeline_start、reply_milestone、command_lifecycle_complete。起点为OneBot事件到达本机时的单调时间，不是用户手机点击发送时刻。首次反馈只计实际调用发送且返回确认成功；前台回执与result后台回复分角色，后台注册在create_task前完成，前台返回不结束整条命令；后台全部退出后输出生命周期结束。多页回复保留最后确认发送时间，不把首条回执充当最终结果。同步命令以最后确认发送作为最终回复；失败、拒绝、无确认结果单列；去重返回True但没有调用发送不计确认样本。任务异常/取消记录，超时后原线程仍按worker阶段真实结束记录，不称其已经停止。任务在协程尚未运行前即取消时无生命周期完成记录，报告视为缺样本，不虚构卡死结论。

周报新增timeline_summary，按操作类别列受理/生命周期结束计数，以及首次反馈/最终回复/生命周期结束的采样、p50/p95/样本最大。少于20个样本不显示p95数值，最多256类、每项文件顺序末2000值。旧command_complete不混作完整指令样本。开始/结束可能跨窗口，数量差不直接当卡死；含错误文案或候选列表的回复也不代表查询业务成功。API返回不证明用户收到/已读。日常排队/线程/部分绘图/OneBot阶段仍由phase_summary分列，不对嵌套阶段求和，不记录原文/玩家名/卡名/账号/凭据。

本机Python3.14：7项旧观测+4项新时间线+14项原卡片/命令测试=25项通过；编译/diff检查通过。新测验证回执不提前完成、多页保留末页、回执成功不掩盖结果发送失败、去重不虚构确认、同步回复及旧日志缺失。早先35项含继承重复发现，已修正测试发现后以25项为准。服务器3.12/真实收发/生产模块接线均未验证，不能声称已收集时间线。

候选源码/manifest/patch/validation：D:/pythons/qq-replay-bot/workflow-results/qq-timeline-20261116/。本次不授权上线；未来需重新下载生产并逐文件diff合并并行改动（尤其service），备份实际字节，验证服务器3.12，再另行授权仅重启ygo-qq；NapCat不动。不要把本次完整工作区patch当作可直接部署包，内含此前未上线QQ观测差异，需逐项审阅；既有card_usage_pie/card_flow观测候选也需核对。回滚只恢复届时实际部署备份，保全后续修改，不恢复数据库/日志。当前生产无回滚事项。

## QQ观测已部署（2026-11-16 11:35，北京时间）

用户明确授权部署QQ耗时观测、仅重启QQ、追加最多3个百分点。实际起点66%/停止线69%，末次69%，仅收尾。最新生产六文件下载至workflow-results/qq-timeline-deploy-20261116/baseline，service/card_usage_pie/card_flow剥离观测后的AST与生产一致，保留统计链接等近期修复。全部旧/新rawSHA写manifest，覆盖前再次逐文件核验；实际生产备份 `/opt/ygobot/data/config-backups/qq-timeline-20261116-113516/`（保持bot/tools相对目录）。编译通过、chown ygo:ygo；未覆盖配置/数据库。

服务器Python3.12在/tmp隔离候选目录运行25项相关测试通过；首轮因辅助test_bot未上传报导入失败，补齐测试夹具后25项全通过，非业务失败。无真实网络/QQ测试发送。只重启ygo-qq2690949→2706023，web2701349/collector2691371/watcher2684175均不变，NapCat未动、未daemon-reload；部署前active_observations=0。四服务active、8787/health200，qq-status online；新PID已接收1条自然消息并按原规则忽略。生产导入及后台包装接线通过，真实有业务指令的首次/最终回复样本尚待自然产生，不称完整时间线验收通过。

部署rawSHA前16：qq_diagnostics 6e09a7ddec82b3c2、qq 96dd1ce377c458c1、service be486247457f0d10、card_usage_pie 200bcc581964f4a5、card_flow 8274111592c4c8f2、qq_weekly_report 8db26720004c3d40。实际生产周报脚本只读已有日志生成/tmp独立报告并下载report.txt，未覆盖正式周报。阶段和时间线记录已启用，不能把旧日志凑成新版样本；报表沿用现有周一09:00定时，可手动生成，没有新增频率或探针。网页watcher不读取新版QQ时间线汇总，查看QQ专用报告，不能混同网页报告。

证据：D:/pythons/qq-replay-bot/workflow-results/qq-timeline-deploy-20261116/，含baseline/candidate/manifest/deployment/verification/report。未提交推送，未部署身份复用等性能候选或安卓。回滚先diff保全后续修改，只恢复上述备份六文件，chown/编译并经授权仅重启QQ；不恢复数据库/日志、不重启NapCat。与其他观测候选共用文件已审阅，仅部署本清单。

## deck_build 内部阶段（2026-11-16 16:47 已部署，仅重启 QQ）

用户要求 A+C 并行：A 补观测缺口，C 用只读数据做归因。部署范围仅 `bot/service.py` 一个文件，rawSHA `5a812283ceb341b62468ea7d4a1b77302920b211f206721d074d423665ebcc03`（前16 `5a812283ceb341b6`），前置版本 `be486247457f0d10` 与线上一致。

**A 的第一项其实是误报，已自愈**：核查发现 18 条 `operation` 缺失的样本全部来自旧进程（pid 2706023 共 15 条、2755663 共 3 条），当前进程 2760558 的 9 条样本 0 缺失。根因是磁盘代码更新后进程未重启，`operation` 由旧逻辑传入空值，重启即消失；`command_operation` 默认值为 `unknown`，`parse_command` 各分支返回值已逐项验证，均非 None。因此**没有为标签问题改代码**。剩余 `unknown` 是解析兜底（用户发了不认识的文本），属真实情况不是缺陷。

改动只有观测包装：`_deck_build_text` 内新增 10 个阶段 `deck_cache_hit`、`deck_index_replays`、`deck_recover_sessions`、`deck_visible_replays`、`deck_replay_ids`、`deck_share_link`、`deck_build_query`、`deck_thumb_wait`、`deck_image_render`、`deck_rank_lookup`。`deck_cache_hit` 是命中标记（时长≈0，用来数冷热比），其余为真实子阶段。`phase()` 原有 try/except 兜底，写盘失败不影响业务；未改业务分支、参数、冻结逻辑，未加探针/定时器/依赖。

等价性验证：`check_ast_equiv.py` 把新增 `with phase(...)` 展平后与线上基线做 AST 比对，`_deck_build_text` 签名完全一致；本地 py3.13 与服务器 py3.12 `py_compile` 通过。部署流程：备份 `/opt/ygobot/data/config-backups/qq-deck-phases-20261116-164714/bot/service.py`（sha 与线上一致）→ scp 至 /tmp → 编译 → `install -o ygo -g ygo` → 仅重启 `ygo-qq`（2760558→2769000）。web/collector 未重启，NapCat 未动。三服务 active、8787/health=200、qq-status online。部署前确认无进行中的慢命令（日志末三条仅 message_received/ignored）。

**尚未验证**：真实「构筑」自然样本的 10 个阶段是否落盘、各阶段时长分布。新阶段只在该命令真实执行时产生，不能用旧日志凑样本。

## C：现有数据的归因结论（只读，未上线任何性能改动）

1. **card_usage 的 41.8s 排队是真的等锁**。同一条 trace 顺序为：受理 3.4ms → 首反馈 631ms（发送 API 599ms）→ `statistics_wait` 41792ms → `statistics_hold` 32400ms（内含 `statistics_collect` 28845ms + `image_render` 1175ms）→ 结果发送 2831ms → 总计 77735ms。排队占 54%。对照 `statistics-query-timings.jsonl`：同期 web `refresh-worker` 的 `matrix` 任务持锁 49705ms、`cards-extra` 两次分别 114463ms 和 30139ms。**QQ 慢命令的排队时长直接由 web 后台刷新任务的持锁时间决定**，不是 QQ 自身算得慢。
2. **deck_build 不排队，是纯计算**。最差 trace：`statistics_wait` 1.2ms，`handler` 66212ms。web 侧同函数（`/api/deck-detail` → `statistics_build_detail.query`）实测 `elapsed 30754ms`、`eligible_sql_ms 5692ms`，SQL 只占 19%，其余 80% 在 `population()`（资格视图构建，含身份继承与源文件检查）等 Python 侧。**优化方向应是 population/身份/文件检查，不是加索引或加并发。**
3. **样本量仍不足以定细分参数**：`statistics-query-timings.jsonl` 仅 54 条、10:36 起，deck-detail 只有 1 条样本；QQ 侧每类 3–18 条。本轮结论只到「哪个阶段是大头」，不足以支撑「调到多少」。
4. 时间戳口径提醒：跨样本的 p50 不能相加（card_usage 的 wait 27.7s + hold 32.4s > background 48.9s 就是各取中位数的假象），只有同一 trace 内可相加。

回滚：恢复 `data/config-backups/qq-deck-phases-20261116-164714/bot/service.py`，`chown ygo:ygo`、编译、仅重启 `ygo-qq`；不恢复数据库/日志，不动 NapCat。证据：`.tmp-ops/qq-obs-a-20261116/`（baseline/candidate/check_ast_equiv.py）。未提交推送。


## population 分层剖析（2026-11-16 17:00，只读，未改任何代码）

手段：`/tmp/profile_population.py`（不入库），`nice -n 19`、sqlite `mode=ro`，在服务器上用生产代码跑三档：`eligible_views` 全量、`population` 全量、`statistics_build_detail.query`（与 QQ 的构筑同一函数）。样本为近 14 天录像最多的**真实**玩家（已排除 `系统问题` 占位名，脚本不打印玩家名）。

| 层级 | cProfile 墙钟 | 热缓存实测 |
|---|---|---|
| `eligible_views(full)` | 10.0s | — |
| `population(full)`（无 player） | 15.0s | — |
| `statistics_build_detail.query()`（带 player） | — | **7.3s**（SQL 6.9s） |

`population(full)` 内部：`sqlite execute` **7.6s（50%，133 次）**、`inherit_first_game_types` 3.3s、`card_series.annotate` 2.6s（其中 `_load_build_cache` 1.8s、**11,795 次 `json.loads`**）、`identity_metadata` 0.4s。

**关键结论一：算法层面没有 60 秒级单点。** QQ 里 deck_build 是 66s，但 `query()` 本体只有 7.3s；`recover_sessions_from_prefix` 是空实现（直接 `return 0`）。剩下近 59 秒在 `query()` 之外的步骤：`index_player_replays`（含 `all_replays()` 全表）、`visible_replays`、`replays_for_player`、`share.create_link`、`wait_for_thumbs`、`render_cached`、`_top100_rank`——正好是 16:47 新加的 9 个阶段，等真实样本才能定量。

**关键结论二：真正的放大器是 IO 冷热，不是算法。** 同一条 `SELECT * FROM replays ORDER BY recorded_at, id`（31,255 行）：冷缓存 **2017ms**、热缓存 **197ms**，差 10 倍。`SELECT rel_path` 热 77ms。这与 web 侧「空闲 22s / 压力 52s」、以及 C 里「deck-detail 30.7s 而 SQL 只 5.7s」是同一现象：2C2G 上同一份库被 web 刷新任务（`matrix` 持锁 49.7s、`cards-extra` 114.5s）抢 IO 时，QQ 的所有查询一起被放大。**因此 66s 长尾主要是环境性的，不是 QQ 代码写得慢。**

**确定可省的四处（都很小，合计约 2–4 秒/命令）**：
1. `_data_dir(db)` 每次调用都跑 `PRAGMA database_list`，一次 query 链路里出现 3 次（1.6s+0.9s+0.2s）。
2. `BotService.index_player_replays` 每 5 秒重建 `_known_replays`，用 `all_replays()` 取 **全字段 31k 行**，实际只需要 `rel_path` 集合（热 197ms→77ms，冷 2s→0.5s）。
3. `card_series._load_build_cache` 每次 11,795 次 `json.loads`（1.8s），无进程内缓存。
4. `inherit_first_game_types` 3.3s 每次重算，`stat_match_identity` 已有索引但仍在 Python 侧逐条处理。

按 L20 的次序（减少工作量 → 复用结果 → 才轮到排队/超时），前三项属于「减少工作量/复用」，风险低；**并发与锁改造仍不建议做**——排队是自己堵自己，但根因是单条命令要付 7–15s（IO 压力下 60s），拆并发只会让 2C2G 更挤。

## 单条回复异常取证（2026-11-26）

维护者要求单次长卡顿也有可回查的取证，并补齐现有巡检遗漏。现有 `ygo-health-heartbeat.timer` 每轮从 QQ 当前日志和上一轮转文件读取有界尾部。一次发送超时、发送异常，或最终回复经接口确认耗时达到 15 秒，即可留证。取证等待约 90 秒收集后续回复和采样，在最近 15 分钟内按命令追踪号去重，每轮最多记录 16 条命令。无追踪号的发送异常按事件时间保留。

`data/logs/alert-events.jsonl` 中 `kind=observation`、`id=qq_reply_latency` 的记录关联前台回执、最终回复、发送接口、最长处理阶段、锁等待及缓存命中。发送日志只存结构化字段，NapCat 日志只存计数。资源记录保留故障前后实际采样时间和 I/O PSI，并计算有效采样区间内的回收与交换计数差。网页刷新条目来自已写入日志且与故障窗口实际重叠的后台任务，重叠表示时间相关。日报有样本时列出留证条数。

验收通过本地编译和五项针对性检查。11 月 25 日 22:30 换备事件在服务器隔离回放中只产生一条留证，包含换备缓存命中、提示发送超时、两页正文确认及前后资源快照和同时运行的矩阵刷新。生产首次定时执行 08:10:04–08:10:06 成功，网页健康检查 HTTP 200。回放输出写在隔离目录。

回滚前核对线上版本，从 `data/config-backups/qq-reply-evidence-20261126-080938/healthcheck.py` 恢复 `tools/healthcheck.py`，属主 `ygo:ygo`。对应脚本随下一轮定时器加载，既有事件日志可保留。

### 前百饼图缓存过期导致失败（2026-11-26）

12:56 用户命令的处理与回复链路正常，service._top100_pie_reply 读取 qq_pie_reply.load 返回 None 后发送不可用提示。成品版本正确，饼图与明细均存在；读取器按文件 mtime 硬限制三小时，命令不生成、不补试也不发送带时间的旧结果。后台每两小时尝试一次，外层 flock -n -E 0 抢锁失败直接成功退出；连续跳过后，完整成品会被判为不可用。三轮预计算均同秒结束且无生成器日志，与该路径一致，但历史持锁者未记录，不能指认具体任务。只读取证，无版本变更或回滚；后续应保留批任务互斥和资源守卫，补跳过记录及有界补试，明确旧结果可接受年龄。
### 前百饼图排队与失败恢复上线（2026-11-26）

维护者批准修复和仅重启 QQ，明确批任务锁被占用应等待。服务新增 75-wait-retry.conf：flock --verbose -w 600 -E 75，单次等锁十分钟；失败由 Restart=on-failure、RestartSec=120s 继续重试，TimeoutStartSec=15min，禁用启动频率熔断，保留低优先级、原内存限制及批任务互斥。资源/暂停守卫、统计失败及 QQ 成品失败返回 75，保留成品并释放批锁后再试；等待前写 journal，获取锁后 flock 记录等待耗时，QQ 成功明确记录 qq_ok。不会转到用户命令里全量重算。

QQ 读取允许最多一天内的完整成品；三小时后标注上次结果与等待刷新。新归档存 generated_at 作为数据时间，旧归档仅称成品保存时间，避免冒充数据更新时间。超过一天、缺失、损坏、版本不符仍明确不可用。“生成中”改为“正在读取”，没有成品时说明后台排队刷新。该期限与等待重试为本次授权修复的一部分。

三份实际发布文件语法通过，11 项缓存用例及三项守卫用例通过；Linux 实验验证锁被占用时进程保持等待、释放后完成、超时返回 75。生产后台已生成新版饼图与完整明细，实际 _top100_pie_reply 返回两张图片及时间文本；未发送测试 QQ 消息。录制空档仅重启 QQ，NapCat 重新连接，Web/采集未重启，健康 200。备份 data/config-backups/pie-recovery-20261126-130209/ 含三份源码及 manifest/acceptance.json；回滚先核对后续差异，再恢复源码并移除本次 75-wait-retry.conf、daemon-reload，经授权仅重启 QQ，现有成品保留。
## 历史查询超时回收与分阶段观测（2026-11-27）

### 事故与边界

用户提供的两次命令对应空白dcd（14:26:06）和重生之赢不了骰的戏王人生（14:26:21）。第一条处理线程运行约71秒，外层60秒等待先返回超时，线程随后才退出并释放历史锁；第二条在NapCat已收到后约54秒才进入机器人，等历史锁约1秒后返回忙碌。同期主缺页及I/O停顿明显，但旧观测不能拆分取数、名字解析和绘图的耗时。该窗口内检查的主要预计算/刷新服务没有启停记录，不能据此指认后台任务为事故根因。

历史属于正常业务。代码中的 `background_job` 只表示先回执、异步发结果，不代表低优先级的后台维护；本次历史进程继承QQ服务优先级，不进入维护批锁，不使用维护任务的资源守卫。后台预计算、维护与更新仍按正常服务优先规则让路。本次没有增加统计或网络并发，也未改后台资源阈值。

### 实现

`BotService._history_reply` 经原命令处理器准备玩家参数，保留权限、绑定、名称规范化和上月参数。普通历史、当月/上月历史以及玩家聚合的两段历史均走该入口。`bot/history_worker.py` 以独立进程执行既有 `QQPlayerHistory` 取数与绘图，同一实例只允许一个工作进程；等待槽位最多120秒，工作阶段最多60秒。请求取消或超时，先终止进程、等待回收，必要时强制结束，再释放槽位，后续请求接着处理，不返回旧的一秒等锁忙碌提示。单条超时不会重启QQ或NapCat。

图片库仅由工作进程加载，进程退出后释放其绘图工作集。父进程保留既有五分钟命中和六小时失败旧结果兜底、容量上限、图片优先/失败文案与summary；来源、普通历史文本/图窗口、当月统计与图形样式不变。同步 `handle_text` 兼容入口仍保留。

### 观测与证据

沿用同一trace与白名单日志。记录 `history_resolve`、`history_queue_wait`、`history_slot_hold`、`history_process`、`history_worker_cleanup`；工作进程记录 `history_fetch_first/second/page/user`、每次页次/重试/错误类型，以及 `history_plot_wait/load/draw/hold`、`history_image_encode`、`history_base_encode`。线程池显式复制观测上下文。子进程结构化事件通过管道交给父进程写入现有日志，携带实际观测时间，不写玩家名、正文或响应数据。

取证脚本增加超时/工作失败信号、历史阶段和工作进程启动/结束/回收/放行事件，并复用原有资源样本关联。强制停止时没有结束事件的阶段只标记 `unfinished_phases` 的起点、观测时间与 `incomplete`，不能据后续回复时间伪造该阶段完成耗时。周报已按阶段名动态汇总，无需重复实现。阶段名须符合现有纯字母/下划线白名单。

### 验收与回滚

专项覆盖真实子进程超时/取消后回收、下一条查询成功、等待取消不误解锁、坏响应恢复、缓存/旧结果、QQ事件循环响应和日志隐私。服务器隔离通过实际命令准备路径查询两玩家并返回最近100局与PNG，固定数据验证当月入口与图片，保留权限及绑定，父进程未加载绘图库；Linux另验证超时与取消的实际进程回收。未发送QQ测试消息，线上真实收图待自然流量验证。

生产在录制及查询空档仅重启QQ，网页与采集PID未变；版本与备份路径以CURRENT_STATE为准。回滚先diff保全后续变更，恢复本轮备份中的四个原文件（player_history、service、qq_diagnostics、healthcheck），删除本轮新增history_worker，再经维护者授权在空档仅重启QQ。后续取证字段澄清只更新独立healthcheck脚本，不需业务重启。日志和既有缓存保留。部署时systemctl提示QQ unit有既存未加载差异；本轮未改unit、未擅自daemon-reload，按已加载服务配置重启并确认在线。
