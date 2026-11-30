# 网页耗时观测候选（2026-11-12，**已于 15:20 部署**）

## 范围与产物

### 百分比进度与预计剩余时间（2026-11-26）

维护者明确要求恢复旧版百分比和预计剩余时间，上轮滑动等待动画不满足需求。共用 statistics_refresh.js 改为固定起点的蓝色填充条和每秒更新的百分比、剩余秒数，首次 HTTP 响应等待与旧结果后台更新也展示。页面明确标注为估算；接口默认估算可被当前标签页相同完整条件上次耗时替代，快速缓存响应不作为计算样本。sessionStorage 只保留最近一天最多 32 个条件，读写失败仍可查询。后端已知排队状态保持 0%，计算开始才起算，排队时长未知时明确说明；超过预计撤下百分比与倒计时，说明仍在等待且剩余时间无法估算，沿用原任务超时与客户端等待上限。

验证使用生产最新页面和依赖，离线 Edge 复现旧基线首个响应前缺条，并验证正常入口与再次提交、倒计时更新、相同条件历史、超出估算、排队到计算、旧结果刷新、取消及条件变更、客户端与服务端超时、手机布局。最终八项通过，无新增数据库请求；两页升级共用脚本查询版本以绕过旧资源缓存。上线核对两页和新版脚本入口及健康均 200，实际脚本摘要与候选一致，未重启服务。已有浏览器页面需 Ctrl+F5。

回滚备份为 data/config-backups/percentage-progress-20261126-124055/，核对后续差异后还原其中共用 JS 和两个 HTML，静态文件直接生效，无需重启业务；回滚或恢复后均需刷新浏览器缓存。证据见 workflow-results/percentage-progress-20261126/verification.json 与桌面/手机截图。

在原窗口报告后追加“网页耗时诊断”，复用访问日志和原观测JSONL，不增加轮询、HTTP探测、数据库连接或依赖。

- 可执行离线分析器：`tools/web_latency_report.py`。
- 请求隔离计时模块：`tools/web_perf_metrics.py`（候选部署位置为`bot/web_perf_metrics.py`）。
- 构建器：`tools/build_web_perf_candidate.py`，显式接收源码库、watcher基线和输出目录；仅生成候选。
- 输出：`workflow-results/web-perf-20261112/candidate/`、`web-perf.patch`、`manifest.json`。

## 记录与解释

排名成员变化的现行复用规则统一见[预存调度§9](PRECOMPUTE_SCHEDULING_20261130.md#9-排名资格与所有预存的共用版本)：资格/成品/响应/下钻按同一成员身份校验，候选读取复用共用资格底座；TTL内也不混用旧人口。以下较早记录保留其当时验证范围。

### 历史卡组候选与关键词上限（2026-11-30）

该口径已由维护者确认为所有“前200内战／双方前200”入口的统一规则，网页、QQ、查询API与预存共用定义见 [LOGIC_FREEZE](../core/LOGIC_FREEZE.md#前200内战的共用定义维护者-2026-11-30-确认)。

维护者最终明确：内战要求双方都在当前榜单前200；同一玩家过去用A、现在用B，保留期内A/B录像都保留，并按录像当时卡组名匹配。候选从对应排名范围的有效历史对局生成，不能按每人最新构筑裁剪。卡组名数量不等于玩家数；对手使用原始构筑名，同一玩家可产生多个历史变体。

候选加载核对响应self_range/opponent_range与当前表单，范围切换清除旧候选与已展开名称，保留输入关键词及排除60状态。名称匹配超过100时保留一个contains关键词条件，交由原报表先筛排名再匹配名称；不展开超过接口上限的显式名称列表，也不提升上限。113历史名称的实际前端流程以专项脚本一次验证。静态修复无需重启；浏览器Ctrl+F5加载新版。回滚核对后续差异后恢复 `data/config-backups/web-deck-match-20261130-142236/` 三文件。


### 卡报快照刷新与阻塞保护（2026-11-30）

快照 status 必须保留质量过滤与事实覆盖标记，供生成器判断同一格式是否可复用。准备跳过新鲜快照时，调用读取端同一元数据兼容性校验；榜单、排除、命名、格式或质量变化都触发重建。此检查不解码 rows/card_sets，不增加预存结构，也不延长数据有效期。现有资源守卫、失败保留旧版、预算和重试机制继续适用；本轮没有追加全量首建。

QueryRefresh 的重报表共用一个 worker 与独立报表锁；其余轻查询用一个 worker，等待队列最多两项。两路共享原有 pending、缓存总量、落盘与冷却机制，同条件仍只计算一次。资源吃紧时沿用原请求守卫；拆队列只消除队头阻塞，不代表消除CPU/I/O争用。前端超时明确说明现有表格属于上次成功结果，沿用既有任务跟踪和估算进度。

本轮验证：一次语法检查、相关后端15项及新增前端状态2项通过。旧刷新脚本夹具缺少计时器接口，5项在原生产脚本上同样失败。一次真实HTTP验收覆盖默认、双方各自/同时排除60、卡片与卡组叠加筛选，确认资格及事实均命中同一快照；相同条件再次访问复用已保存结果。没有重复执行已通过测试。真实默认全卡首次仍约30秒，后续优化应依据剩余聚合耗时另定范围，不据此次宣称任意条件秒返。后台自动刷新成功发布待自然样本。

回滚：从 `data/config-backups/report-reuse-20261130-140055/` 恢复七文件（保留目录结构），核对后续差异、chown ygo:ygo，仅重启 ygo-web。版本和实际耗时统一见 CURRENT_STATE。


### 2026-11-29 卡报预计算暂停等待+重试（90-retry）

页面默认条件（双方前 200、最少 10 小局）读 `data/cache/card-report-200-200-min10.json`，TTL 8 小时，由每 2 小时预计算维护。旧实现里 min10 在守卫挡下时无条件退出 0，且 unit 没有重试：2026-11-29 全天 6 轮（00:08/02:14/08:08 io、18:11 load、20:08 mem、22:08 load）全部跳过，成品自 11-28 20:09 起过期，默认查询全部走实时计算；22:24 一次计算又因资格快照前 100 成员变化判漂移不兼容（rev_delta=44=new_builds、members_eq=False）、通用底座超 6 小时判 age，回退全量源扫描 426 秒超 300 秒预算 → 503。

改为与饼图相同的暂停等待模式：`tools/precompute_card_report.py` 所有守卫/暂停/锁/错误退出码 0→75，min10 与 200:200 同享「成品过期按请求端阈值放行」；主 unit 与 force unit 各加 `90-retry.conf`（flock `-w 600 -E 75`、`Restart=on-failure`、`RestartSec=120s`、`StartLimitIntervalSec=0`、TimeoutStartSec 15min/30min）。同一 unit 不会并行，定时 tick 与重试循环自动合并（顶替），最终以最新数据落盘。验证：py_compile、unit verify；23:01 实际启动后 200:200 落盘（361s），min10/矩阵退 75 进 auto-restart 重试。回滚：恢复备份工具原件、删除两个 90-retry*.conf、daemon-reload。备份 `data/config-backups/card-report-defer-20261129-2325/`。

**同日 23:40 推广到全部后台预计算（维护者「都推广」）**：deck-options、qq-card-snapshot、qq-card-winrate、qq-profile-daily/refresh、qq-winrate-basis 六个 unit 同样改为 flock `-w 600 -E 75` + Restart/RestartSec/StartLimitIntervalSec（各自 TimeoutStartSec 上调覆盖 600 秒等锁）；roster、query-precompute、eligible-civil200 只加重试不套 batch.lock——roster 每 10 分钟必刷，不能排在 1 小时长任务后面；query-precompute 与 eligible 工具内部自带锁。工具侧退出码 0→75：deck_options（守卫）、eligible（守卫/锁/错误/慢）、query_cache（锁忙）、qq_card 与 qq_profiles（守卫中断）；各工具的 `--max-seconds` 预算到期仍按部分成功退出 0，不会变成「1 小时任务每 2 分钟重跑」。卡报 min10 的 180 秒超时实测被负载下全量扫描（约 6 分钟）掐死、白烧还丢活，放宽为 900 秒（整链仍有 15 分钟上限）。推送前发现 precompute_qq_card.py 被隔壁会话还原（8125→8004B），以其线上版为底重做，对方改动原样保留。验证：五文件服务器 py_compile、九 unit `systemd-analyze verify`；未重启业务服务。回滚：恢复备份工具原件、删除九个 90-retry.conf、daemon-reload。备份 `data/config-backups/precompute-retry-rollout-20261129-2335/`。未纳入的单元及理由：card-library-refresh / card-image-prefetch（网络同步，失败保留旧数据，无限重试会敲打外部源）、backfill×2 与 qq-weekly（每日维护/报表，非查询预存）。

### 2026-11-26 限定卡组卡报复用紧凑卡片事实

维护者要求仅预存前 200 内战数据，并优化限定卡组的该范围卡片统计，保留横向进度条。真实慢请求中，一笔限定卡组请求排队 29.36 秒，计算 10.59 秒，事实读取 8.33 秒；前一笔刷新计算 50.35 秒，其中事实读取 41.65 秒。复用资格名单后，仍有重复读取事实的成本。

现有 eligible-views-200-200.sqlite3 增加一项 card_sets 压缩数据，直接复制已有 stat_view_card_sets 与 stat_build_card_sets 中的紧凑 BLOB，沿用同一只读事务与快照时间。覆盖当前选中视角和构筑时，卡报直接解码存储数据，再按原指标、卡片、组合和卡组条件汇总。缺项或旧格式快照继续走原读取路径。carried 指标只需构筑卡表，直接卡号查询也优先使用已覆盖的存储数据。响应 data_quality.card_facts_snapshot_at 明示事实数据时间。资格生成器把 has_card_sets 纳入兼容性，旧快照会按原守卫重建。

七项对照通过，包括限定卡组、组合、未知起手、drawn/carried 指标、缺项回退和序列化往返。已通过原有组合参数四项测试结果继续引用。实际相同种类的八个卡组、25 卡与四组合请求，确认资格与事实快照均命中；首次和重复请求均返回 200。原横向等待条与两页新版脚本引用已核对，手机/桌面动画成功及超时清理沿用上轮结果。

后台预计算范围已收敛。停止并禁用 ygobot-eligible-snapshot.timer，原服务已退出；保留前 200 timer。卡报普通 service 用 80-200-only.conf 覆盖 ExecStart，仅生成 200/200 卡报、最少十局默认卡报和矩阵，force 工具默认范围也只含 200/200。保留原缓存读取与按需条件落盘。

三文件功能备份为 data/config-backups/card-facts-snapshot-20261126-122308/。回滚时先核对后续差异，恢复其中两个 bot 文件与 precompute_eligible.py，在录制空档经授权重启 Web，已有资格快照保留。范围配置的独立回滚点为 data/config-backups/precompute-scope200-20261126-102745/：恢复 precompute_card_report.py、移除卡报 service 的 80-200-only.conf、daemon-reload；恢复 100/all timer 需要维护者重新授权预存范围。AGENTS.md 已记录这次范围要求。


### 2026-11-26 卡报资格底座复用与等待动画

截图中的 25 张卡与四组合请求最终成功，但曾以 503 pending 等待。预计算存在两个未命中原因。旧 civil200 由 --scope 200:200 --internal 生成，额外要求前百对手，不能完整覆盖网页无 internal 的双方前 200 请求。另一个更普遍的问题是网站从配置启用了 statistics.quality_filter，资格生成器与卡报/矩阵预计算没有读取该配置，导致资格快照 quality_enabled=false。网页正确拒绝口径不匹配的快照后回退全量扫描。

现在两个生成器都按网站相同配置启用质量过滤。刷新器把质量标志纳入新鲜度兼容性，避免新鲜但口径不符的快照被误判为无需重建。保留兼容性检查、缺失时的原路径和成功结果落盘。

已有 civil200 定时器继续使用原日程，命令改成 --scope 200:200、去掉 --internal，发布到 eligible-views-200-200.sqlite3。读取端还可按当前前百成员及已存对手配对，从完整底座派生 100/100、100/200、200/100。100/all 的范围更大，继续使用独立底座。构建先确认资格与排名范围，再仅对保留构筑读取系列信息；系列计算仍使用原始构筑标注来源和状态，保留首局身份继承结果。保存缺失/待定排名信息，并在响应里恢复，避免把不完整排名误报完整。请求日志新增各类快照未命中原因的计数。

修复等待动画时保留了真实状态与等待秒数，使用不定量滑动条。动画无百分比值，结束、超时或取消时消失。卡报和矩阵的脚本版本更新到 20261126wait2。手机与桌面 Edge 分别验收成功、超时场景。后台首次完整底座生成曾受内存软限制换页并超时，相关进程均已停止。既有前 200 资格后台服务现采用 448 MiB 软限制、512 MiB 硬上限；保留负载、内存和 I/O 守卫及运行时限。

验证涵盖原始/手工系列来源、继承标签、四种排名范围复用及更宽范围隔离、缺失回退、质量配置与新鲜但不兼容快照的重建。线上按网站真实质量配置读取四种范围均命中。对 25 卡＋4 组合采用 1.0%（与截图 1% 等价）门槛，验证了新计算的资格快照时间和重复查询。首次查询的事实读取仍然较慢，尚不能声称任意筛选秒返或全面消除 503。

生产备份为 data/config-backups/card-snapshot-wait-20261126-093357/。回滚前核对后续差异，恢复其中四个 bot 文件和两个 tools 文件，移除 /etc/systemd/system/ygobot-eligible-civil200.service.d/70-full-scope.conf 后 daemon-reload，在录制空档经授权重启 Web。已有成功快照保留即可。维护者关于所有预存数据按覆盖范围复用的规则已写入 AGENTS.md。

通用 100/all 资格底座也已按网站质量配置刷新并验证命中。为避免该任务同样在原 260 MiB 软限制上反复换页，新增通用资格服务 70-snapshot-memory.conf，采用 448 MiB / 512 MiB，保留原共享批任务锁和资源守卫。回滚时也移除该文件，daemon-reload，并将本轮运行时 MemoryHigh / MemoryMax 覆盖恢复到原 260 MiB / 320 MiB（在后台任务退出后执行）。最终清单已更新到备份目录 manifest.json，全部摘要采用 LF 归一化。等待期间仍沿用现有 503 pending 协议；首次事实读取及等待响应协议仍有待后续优化。


### 2026-11-26 前 200 矩阵筛选复用上线

原 _precomputed_matrix 仅接默认筛选，改选行列或先后攻会重新跑 eligible_views。候选复用已有矩阵 JSON 和逐格 samples 压缩包，保持同一生成时间、文件发布标记和排名范围，再用原 matrix_win_rate 汇总。按来源 digest 去重计算唯一小局数，保留原样本字段。文件不一致或缺失时回原查询路径。24 组对照覆盖行列、多种先后攻、空结果与是否返回样本，另四项核对实际入口和范围隔离。实现及对照脚本位于 .tmp-ops/matrix-snapshot-filter-20261126/。两个文件经基线核对、备份后发布，在录制空档只重启 Web。线上单卡组、先攻、后攻和默认查询均返回 200 且命中成品。备份为 data/config-backups/matrix-snapshot-filter-20261126-092508/；回滚前核对后续差异，恢复其中 Portal 和 matrix 两文件，经授权重启 Web。


### 2026-11-26 查询等待与构筑合并发布

维护者明确批准合并补丁、直接发布并重启。保留默认成品及首次长尾查询落盘路径。共用等待脚本改为显示后端 queued / running 状态与已等待秒数；未知状态只提示等待后台结果。有上次结果时保留结果和数据时间。浏览器最多等待五分钟，并显示明确结束原因。矩阵与卡报 HTML 的脚本版本同步更新。

非默认矩阵原先忽略 samples=0，仍生成所有逐局明细。已将该参数传给现有计算器。矩阵查询的版本标记与成功响应一同保存，进程重启后可继续验证复用。相同条件继续共享已有任务。

排队超过五分钟的任务在轮到时结束，避免继续执行过期请求。刷新 worker 给每次计算设置五分钟 SQL 预算，SQLite 进度回调与 interrupt 中断超时 SQL，异常走原 finally 释放锁。纯 Python 计算和文件操作仍不能即时抢占，超出页面等待上限时明确告知任务可能仍在运行。无法复用的结果返回明确结束错误。后端 27 项、等待脚本 4 项及两种尺寸的 Edge 等待与超时提示通过。上轮构筑 20 项结果继续适用，涉及本轮变更的 Portal 用例已包含在本次测试。

发布前逐文件核对生产基线并备份。录制空档仅重启 Web，QQ 与采集进程号保持一致。实际默认卡报、矩阵、构筑缓存与脚本版本验收通过；一笔真实非默认单卡组矩阵完成并落盘。首查仍较慢，不能据此声称所有冷查询已提速。

回滚目录为 data/config-backups/query-wait-20261126-081150/。核对当前差异后还原其中五个 bot 文件，在录制空档重启 Web。此次未更改 systemd 或业务数据。


### 2026-11-26 网站稳定性巡检

维护者要求覆盖常用网站功能、修复能够复现的稳定性问题。线上串行单次探测通过 11 个页面、健康和未登录校验、榜单与矩阵预计算、构筑及玩家搜索空参数校验。重查询与并发使用离线用例。卡报沿用上轮已经验证的线上结果。

真实请求日志中，构筑接口一条响应耗时 749.5 秒、持锁 748.5 秒，响应发送未完成。既有分段无法解释大部分耗时。数据库查询计划还显示，构筑缓存每次查版本均扫描 replays，即使缓存文件不存在。

候选仅改 Portal。复用已有 8 秒查询锁等待上限，把构筑持锁标记为 build，记录查询、卡名、缓存版本及落盘耗时。无缓存文件时跳过版本扫描。写缓存使用计算所在的同一 SQLite 快照，避免并发写入的新录像使旧结果看似最新。命中缓存时复核选中来源的当前榜单成员资格、到期及排除状态。未调整构筑统计或取源算法。候选减少排队风险，首个长期阻塞的原因仍待查证。

最终构筑、Portal 与缓存 20 项离线用例通过，包括掉榜、排除和过期回归。第一轮其余 40 项通过，覆盖刷新队列、录像、命名和卡报。前端 18 项通过，3 项旧批量候选测试夹具缺少 parentElement 并使用旧调用约定。用生产脚本在 Edge 390 和 1280 宽度离线验证了键盘选择、展开、无匹配、排除开关及清空。

构筑候选已并入查询等待补丁并发布。录像及命名的线上冷查询留待单独排查。

### 2026-11-26 凌晨统计接口 503

当天卡报 166 次 503 中，143 次为 pending，23 次为 resource_busy。旧健康脚本将后者计入未标记原因。已发布的脚本明确区分资源拒绝，沿用原告警阈值。

卡报定时器沿用原资源限制和批任务互斥锁，为双方前 200、最少 10 小局单独生成成品。额外生成在资源紧张时跳过，单次最多 180 秒。发布用同条件的已成功结果初始化，并保留原数据时间。线上默认 API 已验证为预计算命中，非默认及缺失成品回退通过离线用例。systemd 已载入定时命令，实际刷新留待首轮定时运行验证。

回滚备份为 `data/config-backups/card-report-default-20261126-072954/`。还原 Portal、预计算工具与健康脚本，移除预计算服务的 `70-card-report-min10.conf`，重新加载 systemd，并在获准后重启 Web。

03:00–04:00 卡报 168 次响应中 166 次 503，多数约一秒。03:18–03:19 部分后台计算由资源守卫返回 resource_busy。访问日志只保留路径。页面默认双方前 200、最少 10 小局，预计算仅匹配 min=0，因此默认请求进入可触发实时计算的队列。

API请求新增elapsed_ms、route_ms、response_complete、明确响应头提供的response_state；两处全局查询锁新增lock_wait_ms/lock_timeout。计时包括响应写入，不含浏览器渲染和上游代理等待；route_ms仍混合内部排队、SQL与计算，不冒充纯计算时间。刷新worker线程不继承请求上下文，其内部锁等待不归到当前请求，缺失不能解释为零。

报告按接口与来源特征分组，展示请求数/计时覆盖、5xx、累计耗时、采样p50/p95、已测等锁、预计算响应及候选方向。回环Python程序单列，用途未知，不直接判为预计算或用户；内部重试没有唯一操作ID，不能去重为最终用户失败率。旧窗口原有card/build失败计数暂时保留，仍不可当最终失败率；QQ原报告计算口径未修改。

资源关联复用逐样本JSONL：慢请求与最近150秒以内采样关联；IO≥20%或可用内存<350MB为报告筛选线索，不改变服务门槛。未匹配数量、采样不足及缺计时均明示。WAL/后台任务暂按原探针报告时间人工对照，未实现自动根因归因。优化开发成本、风险与预计可省时间仍需人工审查。

读取每个文件末尾最多32MiB、最多256接口/来源分组；资源点保留1000个、每组p分位最多2000条蓄水池样本（估计值），p95需至少20条。累计耗时是读取范围内精确求和，不是可消除时间或CPU成本；不能用此表直接给出确定的性价比。部署重启前后需分窗口比较。

独立分析示例（只读输入，输出stdout）：

```bash
python3 tools/web_latency_report.py --access data/logs/web-access.jsonl.1 data/logs/web-access.jsonl --observations data/observation/card-precompute-watch.jsonl --hours 24
```

## 验证与部署边界

候选五文件语法检查通过。`python -m unittest discover -s tools -p test_web_latency_report.py -v`四项通过：请求计时/响应不变与断连日志、来源/隐私/缺计时/时间筛选、探针时间关联、请求上下文隔离及锁成功/超时。测试使用合成数据，没有发生产请求。

当前SSH仍被环境拒绝；server/portal基于`D:/pythons/qq-replay-bot`本地副本，watcher基于`workflow-results/observe-20261110/watch_card_precompute.py`（2026-11-10快照）。**候选不是生产最新版，禁止直接整文件覆盖上线。** 联网后先取生产最新版、核对LF哈希/差异，再用构建器重建及复核补丁，保留其他会话改动。运行中的watcher不会因本地补丁自动加载新功能。

上线需要另外批准：备份实际生产文件后部署；web新计时需要重启ygo-web，watcher集成需要重启观察服务并验证续接原状态。不重启NapCat/QQ/collector。回滚为恢复本轮生产备份并经批准重启对应服务；保留观测状态/日志，新日志字段可由旧代码忽略。不得用本地旧副本回滚。

本轮没有用量查询工具，无法核实6%额度消耗；按最小范围收尾，未部署、未重启、未推送未经生产基线核验的候选。

## 部署（2026-11-12 15:20–15:22，已上线）

- **生产基线核对**：`bot/statistics_server.py`（生产为 CRLF，LF 归一 `b683c94b…`）、`bot/statistics_portal.py`（`92d2c6e6…`）、`tools/watch_card_precompute.py`（`d9009755…`）与候选基线完全一致（与本地开发库相比仅 server 有 CRLF 差异）。用构建器以**生产文件**为基线重建（`workflow-results/web-perf-20261112/merged/`），产物与已审候选 LF 逐字节相同，未覆盖其他会话改动。
- **部署文件（LF sha256 前 16）**：`bot/statistics_server.py 8f6c20fd`（raw `d761c51a`，保留 CRLF）、`bot/statistics_portal.py f23edb2d`、`tools/watch_card_precompute.py 6f35ba55`、`bot/web_perf_metrics.py efc5fe16`、`tools/web_latency_report.py 5dbc9335`；归属 `ygo:ygo 644`；`compile()` 5/5 通过。
- **备份**：`/opt/ygobot/data/config-backups/web-perf-20261112/`（`statistics_server.py.bak`、`statistics_portal.py.bak`、`watch_card_precompute.py.bak`、`before.sha256`）。
- **安全窗口**：`active_observations=0`、`web-access.jsonl` 连续 4 秒无新行；只重启 `ygo-web`（1634392→1941319）与 `ygobot-card-precompute-watch`（1412079→1941405）。未重启 QQ/collector/NapCat，未做登录/扫码，未改安卓代码。
- **状态续接**：`window=4`、`started_at=1794408010.369` 不变；samples 200→201；`offsets`（access/timings/precompute/qq）保留并在重启后继续前移；无 Traceback。
- **计时实测**：走本机入口登录后请求 `/statistics/api/roster` → **200**、78,917 B、`X-Statistics-State: precomputed`；新增访问日志行含 `route_ms:5.54`、`response_state:"precomputed"`、`elapsed_ms:6.046`、`response_complete:true`。未带 Cookie 的同路径请求 **403** 同样带计时字段。
- **报告实测**：以真实 state 生成到 `/tmp`（不改 `data/observation/`）→ 含 `## 网页耗时诊断`，筛选起点=窗口起点，旧日志明确显示“缺请求耗时/0 已计时”，回环 Python 请求单列。诊断异常时保留原报告的分支已用注入异常验证。
- **unit 注意**：`ygo-web.service`、`ygobot-card-precompute-watch.service` 的 unit 在磁盘上有其他会话改动（`NeedDaemonReload=yes`）；本轮未 `daemon-reload`，重启沿用 systemd 已加载定义（watcher 仍 `--windows 0`）。
- **回滚**：覆盖 `data/config-backups/web-perf-20261112/*.bak` 回原位，删除 `bot/web_perf_metrics.py` 与 `tools/web_latency_report.py`，重启 `ygo-web` 与 `ygobot-card-precompute-watch`；观测状态/日志保留，旧代码忽略新字段。禁止用本地旧副本回滚。
- **下一份报告**：window 4 于 2026-11-12 22:40 结束，届时 `card-precompute-watch-report-w4-*.md` 首份含网页耗时诊断。
- **观察到的副作用（正向）**：重启 `ygo-web` 后 WAL 由 5.5GB 自动缩回 128MiB（15:25 `134,217,728 B`），盘可用 12GB→18GB；与 2026-11-10 15:42 同一机制（读者释放后 autocheckpoint reset + `journal_size_limit`），本补丁未触碰 WAL 相关逻辑。
- **采样续接确认**：15:26:01 samples 201→202，`offsets` access 46345→47600、qq 476642→482874，window 仍是 4。

## 构筑冷算与后台预热（2026-11-28）

- `web-access.jsonl` 的 `lock_task=build` 对应构筑专用闸。告警曾将其统称为全局查询锁。多笔构筑慢请求与 `query-precompute.log` 的生成时间逐笔对应，因为预热原先经网页请求线程执行。
- 先找所有结果未知的小局，再解析这些小局与目标玩家视角的身份。未知结果局仍可排除同场的已知结果局。单副构筑的系列标注保留进程内复用。定时脚本与网页复用取数、卡名和缓存资格判断，沿用资源限制并取得后台批锁。前后台按快照起点协调缓存原子发布。
- 冷算看 `build_quality_unknown_sql_ms`、`build_quality_identity_ms`、`identity_index_hits`、`build_series_ms` 和 `build_query_ms`。预热记录写入 `query-precompute.log`。实际缓存命中在访问日志为 `precomputed`，且无 `lock_hold_ms`。隔离样本的主要剩余开销是未知结果局扫描（6.740 秒）。沿用现有观测阈值。
- 回滚按[当前状态](../core/CURRENT_STATE.md)所列备份中的 `manifest.json` 和七份变更前文件。比对现网保留后续改动并恢复原件，经批准在录制空档仅重启 Web。原定时器和缓存格式继续兼容。

## 换备和玩家搜索阻塞（2026-11-28）

- 按访问日志回放，20:23:45 换备端点耗时 225.5 秒、持通用查询锁 222.3 秒，同期三次长请求之间有五次等锁 503。玩家搜索 00:36:44 持通用查询锁 348.9 秒。这些样本早于当天 21:43 的构筑上线。
- 换备复用原对局选取和逐局变化，只执行换备响应需要的构筑匹配，避免录像标题、单副完整 Side 推断与导出排序。玩家搜索按原搜索顺序批量选择同一批候选，统一校验资格和补名次。换备与玩家搜索各有一个计算槽，日志对应 `query-side-plan`、`side-recent`、`player-search`。
- 录制空档仅重启 Web，健康 200，实际接口 query-side-plan 200 / 9446.371 ms、player-search 200 / 2151.101 ms。访问日志分别为 9360.598 与 2148.746 毫秒，均记录各自专用锁。换备仍有 6.478 秒用于扫描未知结果局。回滚按备份 `/opt/ygobot/data/config-backups/web-stall-followup-20261128-215441` 中的清单恢复六文件，经批准在录制空档仅重启 Web。
