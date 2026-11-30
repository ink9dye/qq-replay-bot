# 当前状态（唯一“现状”页）

**本轮范围（2026-11-30，前百构筑数字卡组显式入口；已上线）**　维护者确认“前百构筑60卡组”表示卡组名包含“60”。数字后加“卡组”直接解析为原卡组关键词入口，跳过名次消歧；裸60仍保留1/2消歧，原选人/取数/排序/缓存及其他命令规则不变。只发布commands/help两文件，帮助与手册/FEATURES/玩家专题同步，手册LF SHA16 `fa68e1f9e2e066f9`。

**本轮验证与回滚**　2源码语法与1个新增显式入口用例一次通过，未重跑旧组；17:57仅重启QQ（1734375→1736722），QQ在线/健康200，Web/采集PID未变。一次生产缓存入口确认关键词仅为“60”、匹配19位玩家、无消歧；未发QQ消息、未生成构筑图或扫描源数据，不再追加验证。备份 `/opt/ygobot/data/config-backups/qq-explicit-deck-20261130-175702` 原两文件，恢复并chown后仅重启QQ；LF SHA16 commands `e5cb10534602fa0c`、help `a07fd5f1fe5d2b28`。额度起点周已用48%，未提供五小时窗口；[本轮记录](../../workflow-results/qq-explicit-deck-20261130/acceptance.json)。

**本轮范围（2026-11-30，QQ帮助与前百数字消歧；已上线）**　按维护者建议更新总帮助热卡参数/分类提示、前百构筑双入口、起始手牌措辞；前百构筑1—100内数字同时命中卡组名时先1/2消歧，选2继续原关键词选人，范围外提示不变，热卡60始终是卡组关键词。仅service/help/card_usage_pie三文件，原取数、排序、胜率算法、缓存、表、Web/采集/NapCat和定时器不变。热卡Side说明改净换入人数/净换入者；手册3/4/5/9/10节在部署后一次性校准，并补续页硬约束、固定尾注、胜率总表/起手/n/小样本及真实选取依据。手册LF SHA16 `0ab6114cacb18326`。

**本轮验证与回滚**　3运行文件Python3.12.16语法及新增4项一次通过，未重跑旧组。17:43只重启QQ（1725997→1734375），QQ在线/健康200，Web/采集PID1706473/1646995未变，发布前QQ在途与发送队列为0。一次生产缓存handle_text入口走完60消歧→选2→原构筑入口解析，未发QQ消息、未生成构筑图或扫描源数据；入口断言完毕后的暂存报告写入因权限失败，已本地记录此事实，未重跑入口。备份 `/opt/ygobot/data/config-backups/qq-numeric-choice-20261130-174318` 原三文件，恢复并chown后仅重启QQ。LF SHA16：service `5237de36699bf991`、help `a3fae01ad5ca2e4a`、usage `a821d9772d900665`。起点/收尾周已用44%→47%，未提供五小时窗口；[本轮记录](../../workflow-results/qq-numeric-choice-20261130/acceptance.json)。

**上轮QQ命令手册（2026-11-30，仅文档）**　按维护者要求扩充现有manual/07_qq，覆盖帮助全文、公共命令/别名、权限与静默、解析和编号会话、等待/发送、统计口径及正常/多匹配/小样本/异常对话样例；源于当前QQ代码，未将未上线候选写成现状。原有手册导航同步；文档LF SHA16 `e31167c250963ab0`。本轮未运行测试、测速、健康检查、线上查询或重启，未生成新预览，沿用已保存结果。

**本轮范围（2026-11-30，前百热卡；仅QQ已上线）**　维护者授权接入、部署、上传master及文档，随后明确只是QQ新增一个命令。最终仅发布commands/help/service/card_usage_pie四文件：前50，每10名一个聊天记录文本节点，主卡/Side/卡组主卡三种用法；原使用量函数保持AST一致，原版本1快照、缓存字段、表、Web、采集、NapCat和定时器均未改。原四功能共用基座迁移及安卓/携卡胜率/UI候选未随本次发布，后续须合并本次四文件再准备，不能用旧候选覆盖。验证：18个当前命令用例已有通过结果（7版式/排序引用首组，范围收敛后仅8入口+3原快照读取用例）；4源码语法通过，旧基座/其他组不重跑。范围曾扩展后收回，造成额外验证，已按维护者要求停止追加测试、测速或巡检。额度起点/收尾周已用42%，未提供五小时窗口。

**生产验收与数据时间**　16:45仅重启QQ（1706471→1725997），QQ在线、健康200，Web/采集PID1706473/1646995未变；发布前QQ在途和发送队列均为0。生产数据经已部署handle_text的三种入口各验一次，未发群/私聊测试消息：主卡1.0834s（50名/5节点）、Side0.5257s（50名/5节点）、单卡组0.0598s（4节点/1人，仍列榜并注样本不足），不含QQ网络发送。用线上原成品：快照生成2026-11-30 16:42:06 +08:00，选中场次最新录像记录16:37:00；三张390px文字排版预览为当前数据，非QQ实机截图。证据及样图见[本轮产物](../../workflow-results/qq-hotcards-20261130/acceptance.json)。回滚备份 `/opt/ygobot/data/config-backups/qq-hotcards-20261130-164519`，恢复原4文件、chown后仅重启QQ，不回滚缓存或其他服务。

**QQ命令相关线上文件（LF SHA16）**

| 文件 | LF SHA16 |
|---|---|
| `bot/commands.py` | `e5cb10534602fa0c` |
| `bot/help.py` | `a07fd5f1fe5d2b28` |
| `bot/service.py` | `5237de36699bf991` |
| `bot/card_usage_pie.py` | `a821d9772d900665` |

**本轮范围（2026-11-30，前百共用基座批量读取；候选完成）**　维护者要求先改基座。在已有四功能共用基座候选上补全卡/指定玩家的批量取数：同一快照读取并校验一次，每卡直接复用使用量collect结果结构，流向仍共用逐人记录；候选含只在Side出现的卡，不受top_codes截断。缺失/过期按原build_snapshot补一次并写回同一路径，失败保留旧文件；不加表、字段或持久缓存，不接命令、不改安卓、不部署或重启。Python3.12.16对两源码及新用例文件语法通过，新增6项用例通过（本地夹具，非线上测速）；上轮39项不重跑。两源码和新用例已并入原候选包/摘要。后续是热卡命令与三张当前数据预览，以及原候选成品准备/加载授权；本轮未做生产验收。额度起点和收尾周已用41%，工具未提供五小时窗口。

**热卡展示定稿（已用于QQ命令）**　维护者最新展示要求（2026-11-30）：热卡取前50，使用一条合并转发聊天记录，每10名一个完整文本节点，最多5节点；不足50按实际条数，不补空节点。标题始终第一行，第二行写模式/人数/区间；序号连续，卡名与指标用｜分隔，投入率一位小数、平均张数两位小数，允许卡名自然换行。口径只在首节点，Side另说明第2/3局相对首局最大净换入；卡组不足3人仍列榜，只在首节点追加“注：该卡组样本不足”；末节点给随模式变化的命令提示。多匹配候选/编号选择和错误直接发，正式榜单为纯文本，不将预览图片当实际回复。每节点不超过15个显式文本行，手机自然折行另验；样图/汇报标注当前线上成品真实数据时间。取数和排序沿用原要求，本轮仅QQ命令已上线；独立四功能共用基座迁移仍未发布。

**API文档整合（2026-11-30，仅文档）**　已将精简安卓契约完整内嵌至QUERY_API：§11含能力、路由参数、返回重试、分页及ZIP；携卡字段归入原单卡胜率章节§10.4.5。导航、总表及配置示例同步，修正已改名的独立Markdown链接。仅核对新章节/链接/字段，沿用39项业务结果，不重跑代码测试；无部署或重启。QUERY_API LF SHA16：`d99aeca351608f9a`。

**本轮追加范围（2026-11-30，携卡卡组胜率；候选完成）**　维护者确认使用·总表、起手·总表的综合/主卡局/Side局标题下各加携卡卡组胜率及n，保留四条聊天记录、环境基准和原比较。沿用同一批双方当前前200视角、该小局实际主卡投入，不要求抽到或使用；Side按该局实际构筑，n=胜+负。现有build_payload各段追加同结构carried计数，shrink/QQ/Web/API共用，schema仍3。缺字段旧档案按原按需补算及后台分批更新，不手工全量。新增7项与4文件语法通过，上一批32项结果直接引用，累计39个当前用例均有通过记录。安卓Markdown已按维护者要求删成客户端接口契约，不含服务器实现、部署、测试或回滚细节。追加起点及阶段周已用41%，未提供五小时窗口；仍未上线或获得加载授权。

**本轮交付范围（2026-11-30，安卓统计接口与前百四功能基座；候选完成）**　维护者批准统一前百饼图、前百构筑、使用量、单卡流向基座，按需求接入安卓四项统计，并交付对接 Markdown。候选复用现有前百快照与统计网关；保留统计分母、Side 推断、历史前200口径与按需落盘；安卓源码未改。合并追加项后共27个运行文件（24 Python + JS/HTML/JSON）及配置模板已准备，32个当前用例均有通过记录，按变更分组验证未重复无关已通过组；JS及Python 3.12.3语法通过。线上25文件基线核对一致；按实际8443的conf.d/ygobot-query.conf在/tmp准备日志保护/超时差异，候选nginx -t通过，未安装或reload；生产运行目录未写入，业务服务未重启，新开关未开启。首份成品在/tmp受限准备时先因batch.lock占用退出，文档完成后仅重试一次又因I/O PSI 20.16%超过20%守卫让位（available467MB、load0.88），未强行补全量。待批次空闲准备成品、取得本轮Web/QQ/采集重启及nginx平滑加载授权，再做一次真实入口验收。额度周已用34%→36%，未提供五小时窗口。

**候选版本（非线上版本，2026-11-30）**

| 文件 | LF SHA16 |
|---|---|
| `tools/build_card_winrate_all.py` | `24e4fda1069b2685` |
| `bot/qq_card_cache.py` | `bef873411ac545fb` |
| `bot/card_usage_pie.py` | `f0c042b5bd82f996` |
| `bot/card_flow.py` | `25cfeeeb9d5ccfca` |
| `bot/statistics_dashboard.py` | `8a79a6dc9bece871` |
| `bot/qq_profile_cache.py` | `a294cd25f4a4fa03` |
| `bot/service.py` | `3c0ad8f626b75ef3` |
| `bot/query_stats.py` | `fca36ddc8422c51e` |
| `bot/query_core.py` | `6c8cce3373dfdd46` |
| `bot/statistics_portal.py` | `39e77fa5d2b0e8a6` |
| `bot/statistics_gateway.py` | `7b3c42cfba41f4bc` |

对接说明：[安卓统计接口与前百基座整合说明](../../workflow-results/stats-unified-20261130/安卓统计接口说明.md)；候选与基线清单：`.tmp-ops/stats-unified-20261130/manifest.json`。首次两项夹具错误已修正并定向补测；后续仅补受新改动影响项。最终ZIP成品沿用原ranked_key兼容规则，携带既有rank_membership_version并在生成前后校验，避免成员变更混用成品，两项定向用例通过。生产故障验证采用隔离替身，未停止Web。

**本轮交付范围（2026-11-30，排名资格与预存整合）**　维护者授权补齐前200成员变化后的缓存资格校验，要求定期刷新、沿用预存调度并整合现有实现；已允许本次重启QQ，Web沿用授权，NapCat/采集不动。保留历史录像/当时卡组、统计分母与按需落盘。排名资格版本统一到现有statistics_rank_scope，共用statistics-rank-cache.json；不新增并行缓存实体。检查限改动语法、15项相关回归与一次生产验收；额度起点周已用32%、阶段33%，未提供五小时窗口。已部署并加载Web/QQ，采集PID保持不变。

**前200资格版本与排名预存整合（2026-11-30 14:54）**　资格身份统一由statistics_rank_scope.membership_version生成：当前前100成员及已核实名次在1–200的集合；成员进出/核验过期才改变身份，同范围名次移动或仅更新时间不触发重算。当前范围资格最多接受6小时内核验的非前100名次；超龄/未知保留诊断、不猜排名；官方完整名单仍仅前100，101–200由逐玩家核验，不能宣称完整实时前200名册。statistics-rank-cache.json为唯一刷新写入，rank-scope-index.json仅兼容期读取；明确无排名的0会保存，防止旧索引把已退出者补回来。内存种子保留真实核验时间，不以读盘续鲜。

网页资格底座、卡报/矩阵成品和下钻样本、进程/落盘响应、候选、单卡详情、QQ人口底座/单卡档案共用同一rank_membership_version。成员不兼容即未命中，不拿仍在TTL内的旧人口当作stale兜底；缺失仍按原守卫计算一次并落盘。生成端也按该版本判断是否可跳过刷新，构建中成员变化不发布混合版本。QQ档案单卡/批量预热都调用同一winrate_put，保留schema=3与payload/payload20结构。候选优先复用现有资格与对手底座，历史录像/当时卡组不裁成最新构筑。

ygo-rank-refresh沿用原service/timer，改每15分钟触发；每批最多100人/120秒、最多2个网络请求并发，目标每人1小时核验，前200及250附近优先，按已完成条目续跑。共用batch.lock、资源守卫和P0状态账本，未完/守卫/失败退出75，3–30分钟退避；不是一次全量刷新。资格原15分钟、QQ底座原30分钟、卡报/QQ档案原周期继续负责生成，未新建平行调度。已观察首批99/100成功并落盘，后续批次100条成功；待办会随新录像和数据年龄变化，仍按预算补齐。

验证：16项本轮针对性用例分组通过（13+新增成品/下钻2+年龄边界1），改动Python语法及systemd配置通过，未重复已通过测试组。首次生产查询在成员变化后正确拒绝旧底座并走实时路径，未满足预存命中验收；随后资格发布成功（14:52数据、14950视角），带排除60与差值排序的真实卡报入口4.173秒且资格/事实均命中。QQ底座也已按原任务发布含新资格版本的数据（15:00、6582视角、75.6秒）；之后成员再次变化，读取正确拒绝该版本并等待下一轮刷新，不宣称始终命中。QQ单张档案首次按需计算75.22秒，写回并读取成功，已恢复ygo属主并以服务身份确认可读；未重跑测速。候选首次32.395秒，返回当前200/200范围历史名称。外层SSH状态包装器转义有误导致退出码报错，但Python验收日志已完成并记录health=200、三服务active，未为修包装器重跑请求。Web/QQ最终PID1706473/1706471，采集仍1646995，NapCat连接正常。

完整回滚：`data/config-backups/rank-membership-20261130-144658` 原18文件（16源码+2原unit），经核对后恢复bot/tools与/etc/systemd/system对应文件、正确属主权限、daemon-reload，经同意仅重启Web/QQ并恢复原排名timer。年龄边界的中间备份 `data/config-backups/rank-membership-age-20261130-145413` 仅供审计；完整回滚以18文件备份为准。LF SHA16：statistics_rank_scope.py `23a255cc7acdbeec`, eligible_snapshot.py `df332e9f6527ce3c`, qq_winrate_basis.py `69c85ff641d6b304`, qq_card_cache.py `ea3124ef0968c25e`, backfill_rank_cache.py `81a9f6f9b0dcb3b0`, ygo-rank-refresh.service `e5cbb3a94cf5f70d`。

**前200内战全入口统一（2026-11-30）**　维护者要求所有“前200内战／双方前200”按同一口径：双方当前名次均在1–200，保留期内历史录像按当时实际卡组匹配，包含同一玩家过去A和现在B，不以最新构筑裁剪。已固化到AGENTS与LOGIC_FREEZE，并由现有共用排名模块、预存校验和定期刷新落实；部署与验证见本轮记录。

**本轮交付范围（2026-11-30，网页反向胜率、差值及卡组匹配）**　维护者要求网页统计新增反向胜率与差值两列，确认补“使用后”标准，追加差值排序。后续明确：双方当前前200内战的历史录像及当时实际卡组均保留，候选也保留历史名称，不按玩家最新构筑裁剪。保留全部既有筛选、统计分母与按需落盘；仅重启Web，随后静态修复不重启。额度起点/阶段周已用32%，未提供五小时窗口；未重复执行已通过用例。

> 维护约定：**只在这里写“现在是什么”**。历史过程写 `docs/wrapup/`，最近改动写 `PROJECT_HANDOFF.md`（滚动 10 条），
> 具体子系统写 `docs/topics/`。代码/配置变更后先改本页与对应专题，再在 handoff 记一条；不要往本页追加新闻。
>
> 记录时间：2026-11-30 14:54（北京时间）。最近部署为前200资格版本与分批排名预存整合。

**网页反向胜率、差值排序与卡组匹配（2026-11-30 14:22）**　新增使用后标准；起手中/抽到后/使用后分别显示起手无/未抽到/未使用胜率与差值（当前减反向，pp），投入后两列为—。反向臂限定同一批投入卡片视角，未抽到/未使用要求过程完整，未知不当作否定；沿用网页胜负平分母、同一快照与既有win_rate结构；组合对比未同时起手。差值排序降序、无比较样本置尾，CSV同步两列。响应version=2、成品与两级响应缓存隔离旧格式；旧成品回退按需计算并落盘，未手工启动全量预热。一次真实快照对照核对四标准，原三标准正向数据不变；反向值与共用rates/win_rate一致；一次入口验收200；追加排序后以两卡定向验收降序200，相关改动仅各做必要语法检查。仅Web重启，三服务active、健康200。

候选取证：200/200资格快照覆盖200人、最大名次200；缓存我方含混沌64名、对手113名，区别来自保留期历史构筑及对手原始名称，不是113名玩家。维护者最终明确保留这些历史录像/卡组名，废止“按玩家最新构筑生成候选”的中间提议。超过100名时保留一个contains关键词条件而非展开超API名称数量上限；候选响应须与当前双方范围一致，切换范围清除旧候选与已展开名称。113名关键词流程专项一次通过，静态三文件直接部署、未重启。总功能回滚备份 `data/config-backups/web-reverse-20261130-141420/`（六文件，另恢复关键词静态备份中的autocomplete）；仅排序回滚 `data/config-backups/web-sort-20261130-141608/`；仅关键词回滚 `data/config-backups/web-deck-match-20261130-142236/`。代码版本LF SHA16：statistics_card_report.py `caf46ba72dcc8062`, statistics_cards_report.js `38c53465d9f4ac4c`, statistics_cards_report.html `4602e672c89a33bd`, statistics_refresh.py `e05cc38794a805b3`, statistics_report_intermediate.py `2a1be01ed7d3d251`, statistics_portal.py `b71c5ae30c8c3c2b`, statistics_autocomplete.js `1e9b86d69873e4b7`。

**卡报快照刷新与阻塞保护（2026-11-30 14:00）**　读取端快照当前完整覆盖15096视角，构筑/事实缺项均为0；修复 status 未返回 quality_enabled/has_card_sets 导致生成器兼容判断始终失败的问题，跳过新鲜快照前复用请求端元数据校验（含榜单/命名/排除/年龄/质量），不解码事实、不放宽口径。重报表单 worker、独立报表锁；轻查询另设单 worker/2项等待队列，保留既有合并、总缓存上限和按需落盘。页面超时明确旧表仍为上次成功结果，两页更新脚本版本。15项相关后端用例、2项新前端状态用例与改动文件语法通过；旧前端夹具5项因缺 clearInterval 在生产基线也失败，未修改旧断言。实际HTTP入口默认及我方/对手/双方排除60、叠加卡片+卡组均200，均命中同一资格/事实快照；重复条件复用同一落盘结果。全卡默认首次仍29.758秒（选择0.847秒、事实1.682秒，余下主要为报表计算），单卡筛选实际计算3.136/2.501/1.834/1.138秒；含轮询的入口耗时约4秒，不能宣称任意筛选秒返。仅Web重启，三服务active、健康200；首次验收赶在监听就绪前失败，启动日志确认就绪后完成原定入口验收。后台下次自然刷新仍待观测，不追加轮询。备份：`data/config-backups/report-reuse-20261130-140055/`；回滚恢复其中七文件、chown ygo:ygo并重启Web。版本LF SHA16：eligible_snapshot.py `c5347835428a4d05`, statistics_portal.py `fc7d9423925896d5`, statistics_refresh.py `f581b43679fa3988`, statistics_refresh.js `97185ac20fa21db6`, precompute_eligible.py `d063868a31a0cdfa`, statistics_cards_report.html `e452dc71342d82f6`, statistics_cards_extra.html `8ffcf544e8be3db5`。

**卡片统计“排除60”显示修复（2026-11-30 13:45）**　维护者反馈“排除60卡组”像失效。核查：服务端 `deck_matches(no60)` 正常，13:10:48 一次对手侧 `opponent_no60=1` 的卡报请求已算完（458 局/29 行）；失效感来自前端——已选中的 `60…` 卡组仍留在 chips 与结果摘要，13:30 前后带筛选查询又因共用查询锁排队 401 秒后 503。改动仅前端：`deckFilter` 增加 `onExclude` 钩子，`deckBatch` 开启排除60时从已选集合移除 `60` 开头名字并重绘；`summary()` 显示时剔除被排除的 60 名字；卡片统计页脚本版本升到 `20261130no60`。统计口径、取数、缓存未改；两 JS `node --check` 通过，线上静态资源与页面引用已确认，8787/8788 健康 200、三服务 active，未重启。LF SHA16：`statistics_autocomplete 0aa111a8a6c76f4d`、`statistics_cards_report af448f1a69a1dc24`、`statistics_cards_report.html c770d9f6ade931d6`；备份 `data/config-backups/no60-display-20261130-1344/`，回滚恢复三文件即可。

**本轮交付范围（2026-11-30）**　维护者要求将 DeepSeek 等会话已在服务器修改的内容同步到 GitHub `master`，并追加将单卡胜率分组标题「使用胜率较高卡组」改为「这张卡好打的卡组」。以线上最新文件为准整理源码与可公开的部署配置，保留运行行为；不纳入数据、备份、凭据与安卓代码。验收为改动文件一次语法检查、线上只读复核、LF 归一化摘要一致及推送成功；新增文案的线上加载须单独取得 QQ 重启同意。额度起点：可用周额度剩余 69%，未提供五小时窗口数据。

**GitHub 同步与单卡胜率标题（2026-11-30 11:31）**　以 GitHub `master` 的 `b86dcd0` 为基线，整理 166 个线上源码与部署配置差异，另同步工作区已整理的现行文档；源文件逐项与线上 LF SHA-256 一致。77 个 Python 文件使用服务器同版 Python 3.12.3 在 `/tmp` 隔离检查 `py_compile`，5 个 JavaScript 文件 `node --check` 通过；本轮不重跑既有业务测试。新增标题仅替换 `card_winrate.py` 一处字串，排序、口径和缓存结构不变。经维护者明确批准，在 `active_observations=0` 时仅重启 QQ（1662932→1665108），QQ online、三服务 active、8787 健康 200，Web/采集 PID 未变。文案版 LF SHA16 `6ce985847468b769`；备份 `/opt/ygobot/data/config-backups/card-winrate-label-20261130-113052/`。GitHub 同步不反向覆盖线上；回滚新文案恢复该备份，经同意仅重启 QQ。

**单卡胜率拆综合/主卡局/Side局（2026-11-30 10:40）**　维护者要求：既然结果已进一条聊天记录，就按局次拆开——一条聊天记录分 4 条：使用·总表 / 使用·卡组 / 起手·总表 / 起手·卡组。总表内 `【综合】【主卡局】【Side局】` 各三行（总体/先攻/后攻）纵向连续比较，顶部带有效小局、读法、差值定义与三段环境基准；卡组页只用综合，列「对前百饼图前5卡组」「使用胜率较高卡组」；差值写 `+6.5pp`，样本数写 `n=A|B`，任一侧 n<30 标〔小样本〕。口径：主卡局=该场第 1 局，Side局=该场第 2/3 局（沿「对局胜率」定义），局次未知只进综合；每段各自算全部前200先攻基准、对前百饼图前5卡组、最好打的卡组与样本数。实现：`card_winrate.build_payload` 用同一批人口/事实/对手算三段（`_split_rows` + `_baselines`），`shrink` 供档案 payload/payload20 复用；`messages()` 出 6 页，`_card_winrate_pages` 仍合并转发。档案 `schema=3`（`payload` 5 行与 `payload20` 20 行同结构，只差行数；QQ 与网页/查询 API 共用 `qq_card_cache.winrate_get`，按 `limit` 裁剪、`payload_key` 选档）；规则（维护者 2026-11-30 确认：预存没命中就现场补算一遍并写回）`schema!=3` 档案按未命中、现场按 `limit=20` 算一次并写回 `payload`+`payload20`，下次命中；同时 `ygobot-qq-card-winrate.timer` 每 2 小时一批按热门优先升级，并临时提前跑过一轮 `--max-seconds 5400`（flock+nice+ionice，日志 `data/logs/winrate-catchup.log`）。验证：4 文件 py_compile；专项 15 项中 5 项既有旧版式断言失败（与改前基线一致，未新增），新增 schema3 六页、schema2 两页、样本数、转发用例通过；生产以 ygo 身份读真实数据渲染灰流丽六页（基准 67.8/68.5/67.4%，综合样本 15457/14206、主卡 5755/5242、Side 9702/8964，档案 5.1 KB）。仅重启 `ygo-qq`（1632106→1650205），state=online、健康 200，Web/采集未重启。LF SHA16：`card_winrate 3444e0df5ccb3083`、`qq_card_cache d41549d6de02ac1a`、`service 6f4be286310ac236`、`statistics_portal 01ed2667d627ae74`、`build_card_winrate_all 234bd883af208aa6`、`precompute_qq_card c7ced2a535b925fd`；备份 `data/config-backups/winrate-split-20261130-1030/`（三文件）与 `winrate-split-20261130-1040/`（qq_card_cache、precompute_qq_card）。详见[单卡胜率专题](../topics/CARD_MATCHUPS_20261109.md#综合主卡局side局三段2026-11-30)。

**单卡胜率合并成一条聊天记录、差值后补样本数（2026-11-30 09:03）**　维护者要求：`单卡胜率` 原「使用」「起手」两条连发刷屏，改为合并成一条聊天记录；每行「差」后追加两臂样本数，形如 `（样本数：11|2）`。QQ 回复改由 `_card_winrate_pages` 返回带 `forward_cards`（两个节点）的 CardReply，合并转发失败仍退回逐条发送（与改前一致）；`卡片` 资料段优先读 `forward_cards`，内部仍是两条独立节点。样本数 = 胜+负，与胜率、差值同一分母，平局不计；无有效局也照写 0。慢命令提示改为「单卡胜率统计中，约几秒；完成后合并为一条聊天记录」。口径、`schema=2` 档案、缓存与统计队列均未改。验证：两文件 py_compile；新增用例通过，`test_card_winrate` 与改前基线同为 5 项既有格式用例失败（未新增失败）；服务层 15 项中 13 项通过、另 2 项为用例环境问题（缺 `test_bot` 路径、未注入 `card_extras`）；生产以 ygo 身份读真实档案渲染，`forward_nodes=2` 且每行带样本数。仅重启 `ygo-qq`（1543361→1632106），state=online、NapCat 已连接，Web/采集 PID 未变，健康 200。LF SHA16：`card_winrate 5a797b6c4ede2dd7`、`service dd04b72b6a769482`；备份 `/opt/ygobot/data/config-backups/winrate-forward-20261130-0902/`。详见[单卡胜率专题](../topics/CARD_MATCHUPS_20261109.md#单卡胜率合并成聊天记录与差值样本数2026-11-30)。

**暂停等待+重试推广到全部后台预计算（2026-11-29 23:40）**　按维护者「都推广」要求，全部资源守卫类预计算统一为：守卫/锁/失败退出 75，由 systemd Restart=on-failure + RestartSec=120s + StartLimitIntervalSec=0 每 2 分钟重试直到资源允许；同一 unit 不并行、新 tick 自动合并顶替。deck-options、qq-card-snapshot、qq-card-winrate、qq-profile-daily/refresh、qq-winrate-basis 六个 unit 的 flock 改为 -w 600 -E 75；roster、query-precompute、eligible-civil200 只加重试（roster 不排长任务队、后两者工具自带锁）。工具退出码 0→75：deck_options、eligible（守卫/锁/错误/慢）、query_cache（锁忙）、qq_card/qq_profiles（守卫中断）；预算到期仍算成功。卡报 min10 超时 180s→900s。qq_card 以隔壁会话回退后的线上版为底重做。验证：五文件服务器 py_compile、九 unit verify；卡报循环矩阵 23:18、200:200 23:07 落盘，min10 自动重试中。新 SHA16：deck_options `d966cd13a0444e2c`、eligible `1d039f406c3a2ac0`、query_cache `3cfd9d9f4aeeb166`、qq_card `bcc1e18316c2355a`、qq_profiles `eed3f148f94f3984`。备份 `data/config-backups/precompute-retry-rollout-20261129-2335/`。详见[网页观测专题](../topics/WEB_PERF_OBSERVATION_20261112.md#2026-11-29-卡报预计算暂停等待重试90-retry)。

**预存改为增量分批（2026-11-30）**　维护者确认：所有预存/预计算不追求一次性全量；有空跑一批、忙或到预算即停，保留已完成结果，下次继续。QQ 卡胜率每 2 小时 :23 起跑，单批 15 分钟；锁忙或资源守卫触发时进入「等待」（退出 75），3 分钟后自动重试；到预算同样等待下一批，全部完成后停止。

**预存调度统一规格（2026-11-30）**　三态（就绪/运行/阻塞）+ P0–P2 优先级 + 指数退避 + 状态账本 `data/cache/precompute-state/`。QQ 卡胜率 P1 已落地（Nice 10 / IO 6，3→30 分钟退避）；锁忙由 `tools/precompute_lock.py` 非阻塞抢槽并写 `blocked/batch_lock_busy`，00:23 定时实测自动进入等待。定时任务已切到 `tools/build_card_winrate_all.py` 批量构建器：预载构筑 + 分块批量 facts + 复用摘要，灰流丽/决斗者之力完整 payload 与 `collect` 逐字段 **0 差异**；实测单卡 42–77 秒、3 张 203 秒（受 I/O 压力影响），热门优先、跳过 24h 内 schema=2 档案，按增量批次跑。卡片快照 P0 已写状态；其余任务按规格逐步接入。详见[专题](../topics/PRECOMPUTE_SCHEDULING_20261130.md)。

**单卡胜率使用/没使用、起手有/无对比上线（2026-11-29 23:25）**　维护者批准网页与 QQ 同步增加反向臂。QQ 两条消息改为表格式：标题带该臂样本量，范围声明“带此卡构筑”与全部前200先攻基准，项目行列出两臂和 pp 差，差值始终计算、无有效局显示 —，样本量 <200 在标题标「（样本量少）」；卡组段同样带反向臂与差；去掉注、数据时间和整局口径。网页卡片详情保留整局口径，新增「没抽到时」「没使用时」两行及较基准差值。验证：隔离真实数据灰流丽/抹杀之指名者渲染、rates 夹具、py_compile；生产 Web card-metrics 返回新指标，灰流丽档案重建 67 秒/4,039 字节，生产消息渲染通过；旧档案（schema<2）由 `winrate_get` 按未命中处理，首次查询实时补算并写回 schema=2，决斗者之力重建 71 秒/3,808 字节后新版式通过。仅重启 Web 与 QQ，健康 200、NapCat 在线；预存工具因另一会话在改预存机制已回退，未触碰定时器。LF SHA16：card_winrate `823b7c85930b49ef`、card_statistics `75eee38904a5510a`、statistics_card_metrics.js `fb6d097004eb5437`、qq_card_cache `f5d5e017b91c89ac`；备份 `/opt/ygobot/data/config-backups/card-compare-20261129-231646`。前200卡号清单已扩到 937（top_codes 401 + 新增 536）；不要求一次性全量，按增量跑：首批已升级 4 张常用卡（42141493/10045474/97268402/23434538），定时从 00:30 调到 23:00，按热门优先、1 小时预算到点即停，忙时暂停。

**卡报预计算暂停等待+重试已上线（2026-11-29 23:15）**　页面默认 min10 成品自 11-28 20:09 起每轮 2 小时预计算都被守卫跳过（00:08/02:14/08:08 io、18:11 load、20:08 mem、22:08 load），8 小时 TTL 过期后默认查询走实时计算；22:24 那次又遇资格快照前 100 成员漂移被拒，回退全量源扫描 426 秒超 300 秒预算 → 503「查询失败」。现 precompute_card_report.py 所有守卫/暂停/锁/错误退出码 0→75，min10 与 200:200 同享「过期按请求端阈值放行」；主/force 两 unit 加 90-retry drop-in（等锁 600s、RestartSec=120s、StartLimitIntervalSec=0），同 unit 不并行、新 tick 自动合并顶替，与饼图 75-wait-retry 同模式。验证：服务器 py_compile、unit verify 通过；实际启动后 200:200 落盘（361s），min10/矩阵因 io 78/load 4.6 退 75 进 auto-restart 重试，待后续轮次落盘。LF SHA16 `e1fc17fc962ff674`；备份 `data/config-backups/card-report-defer-20261129-2325/`。详见[网页观测专题](../topics/WEB_PERF_OBSERVATION_20261112.md#2026-11-29-卡报预计算暂停等待重试90-retry)。

**当月历史翻页上限提高（2026-11-29 22:14:56）**　维护者批准仅重启 QQ。月历史仍按 50 局/页，`MONTH_MAX_PAGES` 8→16（400→800 局），统计口径、40 秒超时与提示不变。起因 WL无泪 11 月 461 局超过上限（11-29 已 489 局），线上 trace 显示第 1–8 页全部成功、没有第 9 页。线上以部署文件实测 4.5 秒返回 489 局、胜率 64.62%、分数 1596.35、第 9 名；本机旧上限复现原报错、新上限完整返回，461 局与月初边界用例及 `py_compile` 通过。仅重启 `ygo-qq`，NapCat 在线，Web/采集 PID 未变，健康 200。LF SHA16 `84d53eaf6ada9d49`；备份 `/opt/ygobot/data/config-backups/monthly-cap-20261129-221439`。证据 `.tmp-ops/monthly-history-cap-20261129/`。

**共用查询整理候选通过、按维护者要求暂停**　维护者要求合并 QQ、网页与查询 API 中等价功能，授权本轮越过保留线，并在无录制、无在途任务时加载 Web 与采集。单卡快慢路径共用整理，换备同条件沿用响应缓存落盘，构筑 API 缓存命中与回退统一校验并为同一录像补推测 Side。QQ 构筑程序与预热共用最新录像时间读取，档案任务跳过录像显示名称。五文件语法、7 项回归通过。已取消等待空档的发布进程。生产未写入，服务未重启。发布包、生产原件与摘要见 `.tmp-ops/shared-queries-20261128/`。起点额度 75%，发布阶段 88%。

**换备同条件合并已上线（2026-11-28 22:04:55）**　维护者要求开始复用 QQ、网页和查询 API 的重复功能，首项合并网页与查询 API 的换备计算后处理、卡名和同参数的 30 秒进程内响应缓存。QQ 沿用同一计算内核，保留按座位取最近一局的模式。本地覆盖两种请求顺序、筛选分离、权限与空构筑响应。实际入口网页 10182.6 毫秒、API 523.8 毫秒，均 200 且结果完全一致。仅重启 Web，健康 200，QQ 与采集 PID 未变。起点额度 63%。备份 `/opt/ygobot/data/config-backups/side-reuse-20261128-220453`，portal LF SHA16 `64acd8b6dfb76761`。见[换备专题](../topics/SIDE_ANALYSIS_20261106.md#网页与查询-api-共用换备结果)。

**换备与玩家搜索阻塞修复已上线（2026-11-28 21:54:43）**　维护者要求依据观测日志治本，保留现有换备与搜索口径。构筑补丁上线前换备曾耗时 225.5 秒并持通用查询锁 222.3 秒，玩家搜索曾持同一锁 348.9 秒。换备只执行匹配和逐局换入换出所需计算，搜索批量取候选构筑。两者用独立单槽。六文件语法、20 项本地测试通过。录制空档仅重启 Web，健康 200，实际接口 query-side-plan 200 / 9446.371 ms、player-search 200 / 2151.101 ms。访问日志分别为 9360.598 与 2148.746 毫秒，均记录各自专用锁。换备仍有 6.478 秒用于扫描未知结果局。回滚按备份 `/opt/ygobot/data/config-backups/web-stall-followup-20261128-215441` 中的清单恢复六文件，经批准在录制空档仅重启 Web。本轮额度起点 47%，阶段 55%。

**网页构筑慢请求修复已上线（2026-11-28 21:43:57）**　维护者要求按观测修复构筑慢查询，授权录制空档仅重启 Web。原定时预热经网页请求线程计算，同一玩家一次用时 101.771 秒、持构筑锁 94.360 秒。现由低优先级定时进程直接算，质量校验只解析目标与未知结果局的身份，单副构筑省去系列大缓存重写。保留统计规则、构筑输出与按需落盘。9 项本地测试通过。生产隔离同玩家冷算 8.688 秒、身份索引命中 2,292 次、系列标注 5.380 毫秒，路由读盘 53.287 毫秒。线上入口 200 / precomputed，访问日志 176.946 毫秒且未持锁。健康 200，QQ 与采集 PID 未变。原定时器首次自然运行待观测。起点额度 21%，上线前 44%。备份 `/opt/ygobot/data/config-backups/build-stall-20261128-214355`。详见[网页观测专题](../topics/WEB_PERF_OBSERVATION_20261112.md#构筑冷算与后台预热2026-11-28)。

**历史查询超时与观测修复已上线（2026-11-27 15:42:54）**：维护者批准本次越线及自由重启QQ，并明确正常QQ查询/网页请求/观战采集优先于后台维护更新。历史及玩家聚合中的历史改为正常业务优先级的单槽独立进程；不进入后台批锁或资源守卫，排队最多120秒、工作阶段60秒，超时/取消先终止并回收再释放槽位。保留取源、统计口径、最近100局文字/最近50局图、当月图及既有缓存/旧结果兜底。新增取数分腿/页次/重试错误、绘图等待/加载/绘制/编码、准备/排队/进程回收观测；异常取证保留未完成阶段的起点与观测时间，不伪造完成耗时。9项本地专项通过；观测增补按改动补测通过；Linux超时/取消2项通过，服务器隔离两玩家各100局及PNG、当月固定数据图、权限和绑定入口通过，QQ主进程未加载matplotlib。首次隔离缺根目录依赖修正后继续，阶段名含数字被白名单过滤后用固定数据验证修正，未重复真实取数。录制/查询空档仅重启QQ且已在线，Web/采集PID未变，健康200；未发测试QQ消息，真实群内收图待自然样本。备份 `/opt/ygobot/data/config-backups/history-timeout-20261127-154253`；证据 `.tmp-ops/history-timeout-20261127/`。LF SHA16：player_history `aaf1e733b4179c19`、worker `bc758bb176691e01`、service `ee6f3eb9f4eb5166`、diagnostics `b5ecaa1a1d9d1eef`、healthcheck `e96740073a4e1243`。额度起点87%、阶段92%，获本次越线授权；后续账户重置后阶段4%，未扩大授权范围。

**本轮进行中（2026-11-27，进度与查询等待）**：维护者要求修复进度条并定位前200内战筛选过慢，已允许本轮越过额度保留线；起点五小时已用75%。保留现有统计口径、缓存落盘及范围外回退。日志显示卡报计算2385ms、排队98957ms，队头deck-options扫描105852ms；候选目标为卡组列表复用覆盖快照、排队与计算分开展示并缩短结果轮询延迟。两Python与JS语法、5项后端用例、Edge 5项前端用例通过；生产隔离验证200/200及100/100默认与关键词入口，禁止全量扫描后均命中10:37:17快照，两次合计分别5.459s、2.371s。首次隔离验证遗漏进程质量过滤配置，按生产配置启用后通过，未改兼容性规则。阶段额度81%。候选位于 `.tmp-ops/progress-reuse-20261127/`，五文件已打包，尚未部署；等待仅重启Web授权。

**胜率命令与前排卡组信息已上线（2026-11-27 10:23:05）**：维护者批准本次仅重启 QQ 上线，并允许本次验收越过额度保留线。“胜率 [玩家名]”为正式命令，兼容“对局胜率”；“玩家”沿用原六段并统一内部命令，不重复增加胜率。前排指令按实际排名列出当前前20名及卡组。合并后的三文件语法和最小解析、绑定、玩家聚合/分段回退及前排读取用例通过。生产以 ygo 身份走实际命令处理和群免@入口，前排读取真实名册得到20行；胜率处理器以取数替身核对新旧名与绑定路由，未重新计算胜率、未发QQ消息、零联网。录制及任务空档仅重启 QQ，已在线，Web/采集 PID 未变，健康200。LF SHA16：commands `40d9fa8a0161183a`、help `ccf7279013fc8638`、service `0b118054c1da7c28`。备份 `/opt/ygobot/data/config-backups/winrate-front-20261127-102302`，证据 `.tmp-ops/winrate-command-20261127/deployment.json`。本次起点已用62%，获准越线仅完成上线验收。

**录像研究规划收紧（2026-11-27）**：维护者要求第十一版收紧后作为稳定开工基线。本轮主交付为同步桌面补订与项目内路线，修正连锁归因、终场时点、分组检验及未知结果边界，并补齐 S0.1 的业务观察与本次专属暂存目录。验收为正文和派工一致、两份路线全文一致、滚动交接不超过 10 条。研究各步骤仍待实际执行；后续仅按实现失败、新证据或维护者新要求修订。详见[录像研究路线](../topics/REPLAY_RESEARCH_ROADMAP_20261126.md)。

**禁限表每日缓存已上线（2026-11-26 10:00:53）**：复用每日 04:32 卡库任务，快照 `data/cache/card-limits.json`（首次核验 09:59:47，858,916 字节），含当前及历史表，失败保留旧数据。QQ 读盘、按文件变化重载；首次完全缺失保留按需来源兜底并落盘。10 项用例通过，生产隔离查当前表、2020-04 历史表和查卡展示均零联网；仅 QQ 经批准重启。LF SHA16：card_extras `0f32a06edc98a8b9`、refresh_card_library `69c71d0c921fb530`。备份 `data/config-backups/card-cache-daily-20261126/`。

**卡图补齐已完成（2026-11-26 12:19:32）**：05:40 原图预取已核实 15,307/15,307、缺失 0；独立 SC 清单现为 15,085/15,085，缺失 0、大小不符 0，合计 1,997,464,332 字节。本机离线补传 8,915 张，最后三张网络失败已补试成功。全覆盖核对复用服务器同步与上传时已验证的源摘要回执，未重复全量读图哈希；所有清单项均有有效摘要回执。恩底弥翁和三张补试卡在禁止联网的取图路径下全部命中 SC；恩底弥翁读取 1.551 ms（不含 QQ 发图）。原资源守卫、语种规则和增量 timer 保留，无需再次重启。证据 `workflow-results/card-cache-daily-20261126/final-coverage.json`；工作目录 `.tmp-ops/card-cache-daily-20261126/`，离线任务已结束。

**本轮授权范围（2026-11-26）**：维护者要求续补卡图、禁限表每 24 小时更新。保留现有语种判断、限速和正常服务优先；卡图验收看原图与 SC 清单覆盖分别记录，禁限验收含重启后读盘、过期/失败保留旧表、当前及历史表入口。五小时额度起点已用 2%，禁限上线阶段复查已用 26%，补图约 10 分钟复查已用 60%，达到保留线，维护者随后专项批准越过保留线，仅完成补齐和验收。检查计划：两份改动文件一次语法检查 → 禁限持久缓存及刷新失败最小用例 → 至多一次生产后台刷新与正常查询路径验证；维护者已批准仅重启 QQ；10:00:53 在录制空档重启完成，NapCat 已连接，Web/采集 PID 未变，健康 200。

**11 月 26 日 09:46 查卡延迟只读检查**：维护者要求解释预存储后仍慢；本轮交付为真实请求归因，保留现有查卡语种、回复及 QQ 链路，验收以原请求日志、目标缓存时间和同期资源采样为准。编号选卡最终确认 43.34 秒：handler 40.06 秒、结果发送 3.19 秒、等锁 3.84 毫秒。卡号 `9482987` 的旧原图在 11 月 23 日已有，独立简中图到本次 09:47:28 才落盘，未命中原图预取路径；简中同步已完成 6,145 / 15,085 个清单项，尚未同步此卡。同期 QQ 主缺页增量 15,222，09:47:35 I/O full PSI avg10 为 45.90%。取图和换页的精确时长没有独立打点，不能把 handler 全归于 CDN。已保存证据，未改生产或重启；后续处理见上方禁限上线与补图完成状态；处理阶段细分计时仍未新增。见[卡片专题](../topics/CARD_LOCAL_DATA_20261123.md#查卡慢请求只读核查2026-11-26)。

**QQ 回复改造第一批已部署**（2026-11-25 14:48:36 北京时间）。维护者 2026-11-25 批准：换备改为固定前百饼图前5卡组、各取最近一局；单卡胜率、对局胜率平局不计入胜率。`ygo-qq` 启动后已连接 NapCat，网页健康检查为 HTTP 200。在生产机以 ygo 身份从实际缓存走「单卡胜率 灰流丽」和「前百饼图」命令回复路径，两条胜率回复和饼图、明细 JPEG 均通过验证。维护者允许省略真实 QQ 消息发送。

**QQ 图样调整已上线**（2026-11-25 19:35:26 北京时间）。QQ 历史和当月历史恢复改造前绘图样式。普通历史图固定取已获取序列的最后 50 局，文字仍按原最近最多 100 局。当月沿用原完整月图。QQ 前百饼图切换为 1800×1350，明细与网页默认图保持原样。

QQ「查卡」精简上线。单卡先图后文，只显示首发日期及适用的 OCG 禁限。有图发送失败或无图时退回文字。多候选最多五个卡名，编号沿用会话实际序号，提示「注：回复编号选卡，或输入完整卡名」。

QQ 查卡语种已上线。按百鸽已生效的简中发行记录确定是否优先查 sc；独立语种缓存按卡保存验证后的 sc 或 jp，对已确认同图的卡保存 jp-after-sc，后续命中不再联网比对。旧原图无语种标记，先重新判定。日文图补【中文卡名】和中文效果，标点与前字绑定。

百鸽简中卡图同步已启动，首次补齐与后续增量都按 SC/JP 清单摘要筛选，缓存落在 `data/cache/qq-card-language/sc/`。和超先行同一日程，每小时 :03、:18、:33、:48。单线程每 5 秒最多请求一张，每批最多 12 分钟，资源守卫或 CDN 限流时暂停。 当前全覆盖结果见上方卡图补齐完成记录。

卡报默认「双方前 200、最少 10 小局」已命中预计算。07:30 线上接口 200，95 行，161 ms。首份成品沿用同条件成功结果，数据截至 03:28:16。资源守卫拒绝已纳入健康脚本分类。08:08 定时刷新因 I/O 压力 81–82% 被资源守卫跳过，沿用有效成品。

查询等待与构筑缓存合并补丁已发布。默认卡报 65 ms、默认矩阵 116 ms、有效构筑缓存 51 ms，均 HTTP 200。非默认双方前 200、单卡组矩阵首次 80 秒完成，76 格、971 视角，成品已按完整参数和版本落盘。等待提示采用后端状态和已等待时间。队列任务及计算 SQL 使用 300 秒预算，纯 Python 或文件读取阶段仍须自然返回后进入后续预算检查。

前 200 矩阵筛选复用已上线（09:25:51）。单卡组筛选 422 ms、先攻 391 ms、后攻 299 ms，均 200 / precomputed；默认矩阵 142 ms。数据截至 04:11:17，与默认矩阵共用同一快照。用户批准本次越过额度保留线完成发布与测速，发布起点已用 61%。

前 200 内战资格与卡片事实共用快照，支持范围内的卡组、卡片和组合筛选。100/all 后台资格 timer 已禁用，普通与 force 卡报预计算默认范围只保留 200/200。旧快照按原有效期供查询复用，访问过的条件结果仍落盘。质量过滤配置、数据时间及缺项回退继续沿用已验收实现。

限定卡组卡报已上线紧凑事实快照（12:26）。前 200 底座包含 14,692 个有效视角，卡片事实与构筑卡表覆盖无缺项。8 卡组、25 卡、4 组合首次 6.5 秒，重复 15 ms，返回 14 行、3,074 视角；实际计算 6.431 秒，其中资格选择 1.582 秒、事实读取 0.968 秒。进度条已于 12:40 恢复百分比与预计剩余秒数，见下方修复结果。续接额度起点已用 16%。

**超先行检索只读复核（2026-11-26）**：维护者要求在补图完成后检查候选遗漏，并讨论是否应本地实现搜索。保留现有取源、语种与匹配策略，本轮仅复核。超先行库含 `100274003`「圣魔之贤王 恩底弥翁」，原词「伟魔贤王 恩底」本地候选为 0；「贤王 恩底」及完整卡名均命中。代码已合并百鸽与超先行结果，遗漏根因是百鸽搜索容错与本地逐词子串匹配不一致，非超先行未收录。后续本地统一搜索已获维护者授权并上线，见本页上线记录。证据 `workflow-results/card-cache-daily-20261126/superpre-search-check.json`，验证零联网。

**本地统一查卡搜索已上线（2026-11-26 12:28:22）**：维护者授权合并本地百鸽卡库与超先行库的检索规则，保留卡号、来源、语种和选卡交互。各语种卡名/别名共用匹配；多关键词至少有一个两字以上的准确词，其余四至三十二字词才允许最多两次编辑的容错，容错结果保留候选确认；卡密严格匹配。本地无结果才走百鸽 API。原词「伟魔贤王 恩底」线上实际路径返回 5 个候选，第 4 项为 `100274003`「圣魔之贤王 恩底弥翁」，搜索零联网。10 项专项用例与一次真实卡库验证通过；QQ 经批准在录制及任务空档重启，NapCat 已连接，Web/采集 PID 未变，健康 200。`bot/card_search.py` LF SHA16 `e253228a342b5b29`，备份 `data/config-backups/unified-card-search-20261126-122755/bot/card_search.py`。额度起点 44%，验证后 57%；维护者另批仅上线验收可越过保留线。未发送测试 QQ 消息。证据 `workflow-results/unified-card-search-20261126/`。

**百分比进度及预计剩余时间已恢复（2026-11-26 12:40:55）**：维护者明确需要旧版百分比与预计剩余时间。仅发布共用 JS 与卡报/矩阵引用，未改统计口径或后端计算，无服务重启。首次请求、排队后计算和旧结果刷新均显示进度；每秒更新，初始按接口估算，同条件在本标签页参考上次非快速缓存响应耗时。明确标为估算；排队保持 0%，排队时长未知；超过估算撤下百分比与倒计时，说明剩余时间暂无法估算，保留现有等待上限。最终 JS 语法及 Edge 8 项浏览器用例通过，两页和新版脚本实际入口均 200、摘要一致，健康 200。脚本版本 eta1，已有页面需 Ctrl+F5。备份 data/config-backups/percentage-progress-20261126-124055/；证据 workflow-results/percentage-progress-20261126/。额度起点已用 71%、阶段复查 77%，沿用本任务越线授权。

**查卡同一身份候选合并已上线（2026-11-26 20:40:41）**：维护者授权修复并重启 QQ。候选复用现有已核验 `card-equivalence.json` 身份组，优先展示匹配到的公开资料；合并后仅一张直接回详情。正式号 `59128241` 与先行号 `101307048` 已合并；数字卡号查询仍返回指定记录，未核验同名卡不合并。一次语法检查、6 项专项用例通过；线上实际 `handle()` 查「百兽之王」在禁止联网条件下返回正式卡详情、卡图及发行日期，无候选会话；未发送 QQ 测试消息。录制/QQ 任务空档仅重启 QQ，QQ 已在线，Web/采集 PID 未变，健康 200。LF SHA16 `da079da26b8c7ae4`；备份 `data/config-backups/card-candidate-dedup-20261126-204031`；证据 `workflow-results/card-candidate-dedup-20261126/`。额度起点已用 47%，本地验证后 54%。

## 1. 运行环境

**前百饼图恢复上线（2026-11-26 13:03）**：维护者批准修改及重启，并明确批锁被占用应等待。新 drop-in 75-wait-retry.conf 等锁最多 600 秒，超时/资源守卫/生成失败均由 systemd 两分钟后重试；保留原资源与互斥限制。旧成品最多 24 小时，超过三小时明确标旧结果并显示时间；新成品记录实际数据时间。读取提示已修正。14 项缓存/守卫用例、Linux 等锁获取和超时返回 75 验证通过；13:02:30 qq_ok，实际回复路径生成饼图及明细两部分并带数据时间。录制空档 13:03 仅重启 QQ，NapCat 已连，Web/采集 PID 未变，健康 200。备份 data/config-backups/pie-recovery-20261126-130209/。LF SHA16：qq_pie_reply 74f74adeb879a4e8、service 1b710d1d5c4fa124、precompute_deck_pie a3f1d1c28f22edc1、unit 386b01e90cbc440a。额度起点 82%，沿用本任务越线授权。

**12:56 前百饼图失败只读定位（2026-11-26）**：维护者要求解释失败，未改代码、统计策略或重启服务。QQ 成品 qq-parts.zip 最后更新于 06:38:00，版本正确且饼图/明细两部分均存在，正常 load 入口因 MAX_AGE=3 小时返回 None，命令直接发送不可用提示。08:38、10:38、12:38 预计算均在同秒退出、无生成器日志，符合 service 外层 flock -n -E 0 抢不到批任务锁后静默跳过；无法由现有记录确认当时的持锁者。问题为刷新连续跳过叠加硬过期拒读，用户命令无刷新或旧结果兜底；“生成中”并未实际生成。后续修复应保留资源守卫，补有界补试、跳过留证及带数据时间的旧结果策略。

| 项 | 值 |
|---|---|
| 服务器 | 阿里云 2C2G，Ubuntu 24.04，公网 `101.201.108.188` |
| 代码 | `/opt/ygobot`（手工 scp，不是 git 仓库） |
| 服务 | `ygo-collector`、`ygo-web`（8788）、`ygo-qq`、`ygo-replay-api`（8792）、NapCat（Docker）、nginx（8787→8789） |
| 数据 | `/opt/ygobot/data/bot.sqlite3`（主库）、`data/replays/`、`data/cache/`、`data/logs/` |
| 健康 | `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/health`；8788 同理 |
| 资源 | web `MemoryMax=500M`；后台任务统一 `data/cache/batch.lock` 单槽 + 内存/PSI/load 守卫 |
| 磁盘维护 | `ygobot-disk-cleanup` 每小时 :41 清理 `/tmp` 暂存、`bot-before-*`、缓存迁移残留和旧 `config-backups`（2026-11-30 规则扩展，SHA16 `d880fea4cd15ec57`）。同日手动清 11-02~11-06 旧快照后 76% → 65%（可用 9.3G → 14G）。见[告警与磁盘专题](../topics/ALERTING_AND_WAL_20261106.md#磁盘自动清理) |

## 2. 数据怎么走

```text
萌卡观战/录像
  → ygo-collector 写 bot.sqlite3（对局、视角、构筑、卡牌事实）+ data/replays/
  → 规则层：构筑识别/命名、Side 推断、卡号身份、保留期（28 天窗口，每日 03:50 批量清理，实际 28~29 天）
  → ygo-web：按口径聚合、缓存、预计算、页面/JSON
  → ygo-qq：读同一份库/缓存，按命令出文字、图或链接
```

原则：**QQ 与网页共用业务实现**；缓存只复用结果，不改口径；快照必须带数据时间；缺缓存回原实时路径，不把“缺失”改成 503。

## 3. 目录与入口

| 路径 | 说明 |
|---|---|
| `bot/statistics_server.py` | web 入口 |
| `bot/statistics_portal.py` | web 路由、缓存、预计算读取 |
| `bot/statistics_dashboard.py` | 排名/名册/口径聚合 |
| `bot/statistics_card_report.py` | 卡片统计（读资格快照） |
| `bot/card_usage_pie.py`、`card_flow.py`、`card_winrate.py` | QQ 单卡使用量/流向/胜率 |
| `bot/card_search.py` | `da079da26b8c7ae4` |
| `bot/qq.py`、`bot/service.py` | QQ 收发、命令分发、后台任务 |
| `bot/qq_card_cache.py` | 前百人口 + 构筑卡量快照、单卡胜率档案 |
| `bot/qq_profile_cache.py` | 玩家构筑/胜率/换备档案 |
| `tools/refresh_card_library.py` | 每日同步百鸽卡库/发布日期 |
| `tools/precompute_qq_card.py` | 卡片快照 + 前 50 卡胜率 |
| `tools/precompute_qq_profiles.py` | 玩家构筑/胜率/换备 |
| `tools/precompute_eligible.py`、`precompute_card_report.py` 等 | 既有资格/卡报/矩阵/饼图预计算 |

## 4. 当前中间数据与缓存

| 数据 | 位置 | 谁写/何时 | 谁读 | 允许年龄/失效 | 缺失时 |
|---|---|---|---|---|---|
| 排名资格预存 | data/statistics-rank-cache.json | ygo-rank-refresh.timer 每15分钟；未完退避续批 | 所有双方前200资格/缓存版本 | 目标1h，资格核验上限6h；每批100人/120s | batch.lock+P0状态+守卫，未知不猜；旧索引仅兼容读取 |
| 资格与卡片事实快照 | data/cache/eligible-views-200-200.sqlite3 | ygobot-eligible-civil200.timer 每15分钟 | 卡报、候选与范围内筛选 | 目标25min、上限6h；另校验当前成员资格/质量/修订/排除 | 缺项按原守卫回退并落盘，成员变化不复用旧人口 |
| 卡报/矩阵成品 | `data/cache/card-report-*.json`（默认 `card-report-200-200-min10.json`）、`matrix-200-200.json` | `ygobot-card-report-precompute.timer` 每 2 小时 | web 页面 | 成品 TTL 8 h | 回原查询路径 |
| 名册缓存 | `data/cache/roster.json` | `ygobot-roster-precompute.timer` 每 10 分钟 | web 首页/饼图、QQ 饼图、QQ `前百构筑 关键词` | 约 10 min（QQ 读取上限 30 min） | 回实时名册/最新视角扫描 |
| 构筑查询缓存 | `data/query-cache/build/*.json` | 首次 `/statistics/api/build` 落盘 + `query-precompute.timer` 每 2 小时由独立低优先级进程至多补 20 人 | web/安卓构筑 | 有新录像即失效（按 mtime/最新录像） | 回实时构筑 |
| 本地卡库 | `data/cache/cards.json` + `cards.md5` + `cards.previous.json` | `ygobot-card-library-refresh.timer` 每日 04:32 | `statistics_card_names.public_index`、`card_search` | 每日；md5 不变跳过 | 保留旧文件；查询用旧库 |
| 本地发布日期 | `data/cache/card-release-dates.json` | 同上 | `card_search._local_release_lines` | 每日 | 回单卡页 `_page_release` |
| OCG 禁限表（含历史） | `data/cache/card-limits.json` | 每日 04:32 复用卡库刷新任务 | QQ 查卡及禁限查询 | 24 h 刷新；失败保留有效旧表与实际 checked_at | 完全缺失按需获取一次并落盘，失败不假称无限制 |
| 卡片人口底座 | `data/cache/qq-card-snapshot.json.gz` | `ygobot-qq-card-snapshot.timer` **每 2 分钟检查**（2026-11-24 下午起，原 10 分钟）；名册变化即重建 | QQ `使用量`/`流向`/`卡片`；web/安卓 query-card usage/flow（2026-11-24 起） | 上限 2 h；名册成员不符即未命中 | 回实时 `population()`（10–30 s） |
| 单卡胜率人口底座 | `data/cache/qq-winrate-basis.sqlite3` | `ygobot-qq-winrate-basis.timer` 每 30 分钟（:17/:47） | `card_winrate._compute` | 1 h；1.3 MB / 约 13k 视角 / Top5 卡组 | 回实时 `_matched_basis`+`_popular_decks` |
| 单卡胜率档案 | `data/cache/qq-card-winrate/<code>.json.gz` | `ygobot-qq-card-winrate.timer` 每 2 小时一批（top_codes 全量、按热门优先、单批约 15 分钟预算，锁忙/资源守卫退出 75 后自动重试）；首次实时也算完写回 | QQ `单卡胜率`/`卡片`（`payload`，Top5）；web/安卓 query-card winrate（`payload20`，limit=20 前缀切片，2026-11-24 起同文件） | 24 h | 回实时 `card_winrate.collect`（有底座约 2–45 s）；缺失/过期/schema 不符按未命中，现场补算一次并写回 |
| 玩家构筑档案 | `data/cache/qq-profiles/<hash>.build.json.gz` + `.png` | `ygobot-qq-profile-refresh.timer` 每 15 分钟（只算有新录像的） | QQ `构筑`/`玩家` | 1 h；`latest_recorded_at` 更新即重算 | 回实时构筑（约 5–15 s）后写回 |
| 玩家胜率/换备 | `data/cache/qq-profiles/<hash>.winrate.json.gz`、`.side.json.gz` | `ygobot-qq-profile-daily.timer` 每日 03:20 | QQ `对局胜率`/`换备`/`玩家` | 24 h | 回实时（约 5–15 s / 2–4 s）后写回 |
| 饼图/构筑图/卡图 | `data/cache/deck-pie/`、`qq-build-images/`、`card-thumbs/`、`card-images/` | 饼图/构筑图各自 timer；原图 `ygobot-card-image-prefetch.timer` 每日 05:40 补缺；缩略图按需派生 | web/QQ | 按文件 | 占位图或 CDN 兜底 |

写盘统一原子替换（临时文件 + `os.replace`），属主 `ygo:ygo`；后台重活必须拿 `batch.lock`，抢不到就跳过、保留旧产物。

## 5. QQ 命令的当前取数路径

| 命令 | 路径 |
|---|---|
| `使用量 卡名` | `card_usage_pie.render` → `qq_card_cache` 快照（毫秒）→ 缺/过期回 `population()` |
| `单卡流向 卡名` | `card_flow.render_flow` → 同一快照（含最近场次行） |
| `单卡胜率 卡名` | `card_winrate.collect` → `qq-card-winrate` 档案；缺/过期回实时并写回；实时先读 `qq-winrate-basis` 200:200 底座 + Top5，缺才扫人口；一条聊天记录 4 条：使用·总表 / 使用·卡组 / 起手·总表 / 起手·卡组；总表按 综合/主卡局/Side局 各三行连续排，卡组只用综合；`schema!=3` 现场补算一次后命中 |
| `卡片 关键词` | `card_search` 搜索/候选 + 本地卡库详情；使用量/流向同上，胜率同上；发布日期本地优先 |
| `构筑 玩家` | `_deck_build_text` → `qq-profiles` 构筑档案；分享链接/YDK 按当前用户实时生成 |
| `玩家 玩家` | 历史/当月历史实时（萌卡 API）；构筑/胜率/换备读档案；录像实时；合并转发 |
| `前百构筑 关键词` | `_top100_deck_text` → `roster.json` 的 100 人卡组索引（0.02s）；唯一命中再走构筑档案 |
| `前百构筑 名次` | `_top100_rank_build_text` → 构筑档案（分享链接实时） |
| `历史`/`当月历史` | `PlayerHistory.handle` / `handle_monthly`，外部 API，**不缓存**（维护者 2026-11-23 决定） |
| `录像` | `directory_message`，按用户订阅过滤 + 实时分享链接 |
| `前百饼图` | `ygobot-deck-pie-precompute.timer` 以共用名册生成 QQ 专用 `data/cache/deck-pie/qq-parts.zip`，请求只读落盘成品 |

快路径（`使用量`/`流向`/`单卡胜率`）在 QQ 统计锁外执行；未命中回原慢命令队列，不改变权限和发送逻辑。

## 6. 当前版本（最近一次部署；以线上 `sha256sum` 为准）

| 文件 | SHA 前 16 |
|---|---|
| `/usr/local/sbin/ygobot-disk-cleanup.py` | `5d74ce45732801d0` |
| `/etc/cron.d/ygobot-disk-cleanup` | `ca2d595cf204cd91` |
| `bot/qq_card_image_language.py` | `de9854fd2c5293b3` |
| `tools/precompute_deck_pie.py` | `a3f1d1c28f22edc1` |
| `bot/top100_pie.py` | `893ba1985f222568` |
| `bot/statistics_side_recent.py` | `43e5e21ee936ce58` |
| `bot/reply_format.py` | `64c88f4a74ed6998` |
| `bot/qq_side_reply.py` | `252a4d7cde29b2cf` |
| `bot/qq_pie_reply.py` | `74f74adeb879a4e8` |
| `bot/qq_history_reply.py` | `140202f40b987fb6` |
| `bot/qq.py` | `4dfbb0f801e2cee3` |
| `bot/player_history.py` | `05231732fc01115a` |
| `bot/help.py` | `ce77df15d0366c45` |
| `bot/game_winrate.py` | `283bac90bce9a1ec` |
| `bot/commands.py` | `50339b25eefb575e` |
| `bot/card_search.py` | `da079da26b8c7ae4` |
| `bot/statistics_portal.py` | `3a38533ed5a621ac` |
| bot/eligible_snapshot.py | 2e624038bb239b1b |
| bot/statistics_card_report.py | 65c0b61c6664b311 |
| 卡报预计算 80-200-only.conf | baea46605aed7913 |
| tools/precompute_eligible.py | 1d039f406c3a2ac0 |
| 前200资格服务 70-full-scope.conf | 5fdffd629e9dca95 |
| 通用资格服务 70-snapshot-memory.conf | 8fb4169aa8d20629 |
| statistics_refresh.py | 1ed22eefa064a16f |
| statistics_refresh.js | f68e69a1214a39ba |
| bot/statistics_matrix.py | dc72a67d5afb1f21 |
| statistics_matrix.html | 943d4235a5bad90d |
| statistics_cards_report.html | b593847a107ac07a |
| `tools/precompute_card_report.py` | `e1fc17fc962ff674` |
| `tools/healthcheck.py` | `cdf53a60fa3dfaed` |
| 卡报预计算服务附加配置 `70-card-report-min10.conf` | `e370014395c6b327` |
| `tools/precompute_qq_card.py` | `bcc1e18316c2355a` |
| `tools/verify_query_card_reuse.py` | 本地新增（部署在 `tools/`，LF sha 前16 `3ce18f619d1e41af`） |
| `bot/card_winrate.py` | `2f7d8947a11b50f1` |
| `bot/service.py` | `710753b4616aa76b` |
| `bot/qq_diagnostics.py` | `96871a1271a9aee6` |
| `bot/qq_card_cache.py` | `6cfa1940f50a8cb9` |
| `bot/qq_profile_cache.py` | `5bf52032e9e18b24` |
| `bot/qq_winrate_basis.py` | `6c5d4e52d7f465ed` |
| `tools/precompute_qq_card.py` | `d0210ed8b09d7ca4` |
| `tools/qq_weekly_report.py` | `a039029c1a192a44` |
| `tools/precompute_qq_profiles.py` | `eed3f148f94f3984` |
| `tools/precompute_deck_options.py` | `d966cd13a0444e2c` |
| `tools/precompute_query_cache.py` | `3cfd9d9f4aeeb166` |
| `tools/precompute_winrate_basis.py` | `1c2c3bae62e1e7bb` |
| `tools/prefetch_card_images.py` | `6e307aae11bd2388` |
| `tools/refresh_card_library.py` | `4939fc383b7b4ee4` |

首局命名切换基线：`bot/statistics_matrix.py` LF sha16 `dc54cedd42f95a99`、`bot/statistics_matrix_cell.py` `daec6dc77835e3c6`、矩阵 HTML `af666879b09c0774`；切换备份 `data/config-backups/web-ui-matrix-release-20261125-201650/`。

矩阵胜率配色上线（22:19:31）。矩阵 HTML LF SHA16 `c76e40530cd478a7`。

矩阵格子缓存上线（22:05:06）：矩阵 `4962687c83eddcf4`、格子 `b9c6a6941c670a5f`、Portal `935971fb00ac2d35`、后台预计算 `ac25573bb56fbeef`。备份 `data/config-backups/matrix-cell-cache-20261125-220503/`。仅重启 Web，8787 健康 200，QQ 与采集进程号未变。22:08 定时触发时共用锁被占用。受控单项补跑 300 秒超时，保留原矩阵。默认 200/200 实际 API 返回 200、219 ms、命中旧成品；格子索引未生成，留待 11 月 26 日 00:08 定时批次。

数据：`cards.json` 14,445 条（md5 `ea787bc9…`）、发布日期 14,445 条；玩家构筑 100/100、胜率 60/100、换备 92/100（余下 03:20 自动补）；单卡胜率档案 **455 份 = 快照全部 454 个卡号（100%）**。
定时器：卡片快照每 2 分钟检查（名册变化才重建）、玩家构筑每 15 分钟、单卡胜率底座每 30 分钟（:17/:47）、卡库 04:32、玩家胜率/换备 03:20、单卡胜率 00:30、卡图补缺 05:40、卡报 2 小时、资格 10/15 分钟。
备份：`/opt/ygobot/data/config-backups/qq-reply-20261125/`、`data/config-backups/qq-card-cache-20261123/`、`qq-profile-cache-20261123/`、`card-local-detail-20261123/`、`winrate-basis-20261123/`、`deck-index-20261123/`、`observation-20261123/`。

## 7. 硬规则（详版看 core）

- [`LOGIC_FREEZE.md`](LOGIC_FREEZE.md)：取源、卡图、构筑推断、Side、命名算法和参数冻结。
- [`QQ_OBSERVATION_PERIOD_RULES.md`](QQ_OBSERVATION_PERIOD_RULES.md)：不换号、不 PC 登录、不重启 NapCat/升级；改 QQ 链路并重启需维护者确认。
- [`DEPLOY.md`](DEPLOY.md)：改代码 → 编译 → 备份 → scp → chown → 重启 → 健康检查 → 记 sha；禁止旧工作树覆盖。
- 正常服务优先：后台预计算让路；缓存缺失回实时或明确不可用，不把全量重算塞进请求路径。
- 快照/档案必须带 `built_at`/数据时间；名册/修订不兼容时不得混用。

## 8. 当前待办/已知限制

1. 玩家胜率余 40/100、换备余 8/100，今晚 03:20 自动补齐；补齐前这些玩家首次查询走实时。
2. `历史`/`当月历史` 每次 2–3 s 外部 API；按维护者要求不缓存。
3. `卡片` 仍在 QQ 统计锁内组装（各段已读缓存）；极端排队时仍可能等锁。
4. 单卡胜率**已全量预热**：455 份档案覆盖快照全部 454 个卡号（主卡张数 100%）；夜间 00:30 刷新（1 h 预算），200:200 底座每 30 分钟。快照口径：前百主卡 454–462 个卡号随名册波动，Top 200 约 89.7%。
5. 卡图全量预取：bulk 23:30 到时限，补 13,791/14,359、0 失败，目录 14,776 张 / 1.2 GB；剩余约 500 张由每日 05:40 timer 续。以目录实际数量为准。
6. 百鸽 API v0 不稳定；同步/详情失败保留旧文件并回退。
7. 本轮改动未提交 git（环境无凭据）；线上 `/opt/ygobot` 已更新。
8. 安卓 query-card 治本已上线（2026-11-24 14:14）：usage/flow 读 QQ 快照底座、winrate 读新档案店（limit=20 前缀切片），均带实时回退；`generated_at` 为数据时间。复盘与回滚见 [`../incident/INCIDENT_2026-11-24_QUERY_503.md`](../incident/INCIDENT_2026-11-24_QUERY_503.md) 与 handoff 14:14 条。
9. 已知限制：winrate 档案切片的 `notes` 文案在「不足 limit 行」边缘情形会引用存储的 20（QQ 输出不使用 notes，无影响）；usage/flow 快照路径数据最旧约 1 h（名册变化 2 分钟内重建）；名册成员变化窗口内 usage/flow 仍回实时路径（可能排队，窗口已由 10 分钟缩到 ≤2 分钟）。
10. 既有观察（未改）：200:200 底座两次构建在同一冻结库上相差 12/5124 行（`eligible_views` 运行间非确定性）；底座每 30 分钟重建、档案按单次构建快照服务，无实际影响。
11. query-card 免锁快路径（2026-11-24 15:06）：快照/档案命中不经全局查询锁直接服务；重接口（card-metrics/build/decks）持锁期间安卓单卡请求不再 8 秒超时。
12. 胜率档案合一（2026-11-24 15:56）：QQ 档案同文件存 `payload`（Top5 前缀，QQ 不变）+ `payload20`（安卓 limit=20）；独立档案店与 01:30 timer 已删除，回填由 00:30 工具一次计算完成。
13. 矩阵首局命名和平局不计入胜率已于 20:16:50 切换。复用 19:57 暂存成品（1,321,122 字节，14,062 视角、7,031 小局），同卡组 13/13 为 50.0%，默认 200/200 命中 precomputed。首次试切格子详情冷查询超时并回滚；最终切换只验证默认入口，格子详情线上无本轮成功验证。20:20 连续三格探针未进入安全资源窗口，五小时额度查询为已用 99%，按 40% 保留线停止。格子后台成品与按需落盘已加载，首份格子索引与实际格子耗时待下一次成品生成后复核。前端等待提示另留待办。保留设备慢请求分段计时，等下次因其他事项重启再移除。见 [矩阵专题](../topics/MATRIX_FIRST_GAME_20261125.md)。

15. 网页 UI 第二批静态已上线，保留此前额外卡和设备手机热修。20:16:52 发布录像日期输入框和结束时间标签修复（LF sha16 `a9565d2ef90d62e0`），20:16:53 发布矩阵手机单选标签、小样本圆点及同卡组置底，静态发布无重启。[专题](../topics/WEB_UI_BATCH2_20261125.md)

16. 网页巡检按默认结果优先处理。卡组命名首次 API 实测 1.641 秒、100 行、旧快照；线上卡片统计预计算使用最少 0 局，页面默认最少 10 局。候选与预览在 [巡检工作目录](../../workflow-results/web-ui-patrol-20261125/)，线上应用代码未发布。续接时五小时额度已用 77%，超过停止线。卡组命名仅有暂存成品，未发布；已停止遗留的卡片统计暂存生成。后续优先发布卡组命名，再补其余成品和定时刷新。矩阵预览须用当前线上成品并注明数据时间。

## 9. 常用核对与回滚

```bash
systemctl status ygo-web ygo-qq ygo-collector --no-pager
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/health
systemctl list-timers --all --no-pager | grep -E 'ygobot|query-precompute|side-inference'
tail -n 20 /opt/ygobot/data/logs/qq-diagnostics.jsonl
sqlite3 /opt/ygobot/data/bot.sqlite3 'select count(*) from stat_current_top100;'
python3 /opt/ygobot/tools/qq_weekly_report.py --log-dir /opt/ygobot/data/logs --days 1
python3 /opt/ygobot/tools/qq_weekly_report.py --log-dir /opt/ygobot/data/logs --days 1 --since '2026-11-24T00:05'
```

观测报告（2026-11-24 起）：新增「每命令最近样本时间」（判断窗口是否覆盖变更后流量）、「锁等待归属」（statistics_wait→statistics_hold 谁在等谁）、「缓存命中率」（`cache_result` 打点：card_usage/flow/winrate、deck_build、top100_deck_index、side_plan、game_winrate）、「预存缓存新鲜度/数量」。数字/next 选择类消息会打上 `deck_select`/`card_select` 标签，不再一律 `unknown`。
内存版（2026-11-24 00:15）：改为**单遍流式聚合**（不再 `rows=list(...)` 整份载入），等待/持锁/样本各设上限，尾部打印本进程峰值 RSS；实测 1 天与 7 天窗口均 **33 MB**。`ygobot-qq-weekly.service` 加 `MemoryHigh=250M/MemoryMax=350M`、`Nice=15`。
打点修复（2026-11-24 09:20）：`cache_result` 的 `cache`/`code` 字段原先被诊断白名单丢弃（报告中显示 `cache=unknown`），已在 `qq_diagnostics.py` 加入白名单并重启 QQ；此后命中率可按缓存区分，未命中 Top10 会列出卡号。

QQ 单条异常取证已启用。现有心跳巡检将发送超时、发送异常和最终确认耗时 ≥15 秒的回复写入 `data/logs/alert-events.jsonl`，按命令追踪号去重。取证详见[分阶段观测专题](../topics/QQ_TIMING_OBSERVATION_20261115.md#单条回复异常取证2026-11-26)。

回滚按子系统：卡片快照/胜率见 [`../topics/CARD_LOCAL_DATA_20261123.md`](../topics/CARD_LOCAL_DATA_20261123.md)；
玩家档案见 [`../topics/QQ_PROFILE_CACHE_20261123.md`](../topics/QQ_PROFILE_CACHE_20261123.md)；
通用部署/回滚见 [`DEPLOY.md`](DEPLOY.md)。

## 10. 文档地图

- 总导航：[`../INDEX.md`](../INDEX.md)
- 全貌导读：[`INTRODUCTION.md`](INTRODUCTION.md)
- 规则/运维/部署：[`README.md`](README.md)
- 功能手册：[`manual/README.md`](manual/README.md)
- 具体专题：[`../topics/README.md`](../topics/README.md)
- 历史收尾：[`../wrapup/README.md`](../wrapup/README.md) + [`../wrapup/WRAPUP_LEDGER.md`](../wrapup/WRAPUP_LEDGER.md)
- 旧交接流水：[`../wrapup/HANDOFF_ARCHIVE_20261123.md`](../wrapup/HANDOFF_ARCHIVE_20261123.md)


