# 录像筛选首屏等待优化（2026-11-13，HTML已上线）

## 候选争锁修复已上线（2026-11-13 11:08:14）

用户授权修复并追加5%，起点35%/停止线40%，收尾读数39%。本轮将deck-candidates/card-table及普通卡组列表group-list复用现有QueryRefresh单worker排队，groups入口不再先争全局锁；原计算仍在worker内按既有全局锁串行执行。相同key只算一次，不增加线程/并行度，不延长计算锁8秒等待。普通groups从原每次同步计算改为10秒有界复用；card-table原10秒、deck-candidates原30秒TTL保留，候选过期不返回，即使存在磁盘last-success也必须重新准备。其他统计的last-success策略不变。

StatisticsSamples.api仅对这三类候选的503/query_busy进行5秒起、最大30秒间隔、总10分钟的有界退避；鉴权/参数/其他503不重试，不影响录像等其他接口。候选原始数据、排序、筛选/权限计算不改。仍会有“准备中”的503作为内部协议，但页面不立即把它报为候选不可用，任务不中途丢弃。不是SQL提速；队列拥塞、任务超过10分钟或真正错误仍会显示失败，不能保证所有503消失。

18项测试通过：新排队/过期/合并2项、既有refresh12项、观测3项、JS重试/权限1项；Python/node语法通过。真实Edge1280/390视口使用同一实际samples.js与模拟API验证两类候选503后自动退避成功、每类2次请求、无pageerror；这是行为验证，无布局改动，不冒充线上冷计算测试。

最新生产4文件SHA核对并保存实际字节/diff至 `/opt/ygobot/data/config-backups/candidate-queue-20261113-110814/`，只原子替换portal/refresh/samples.js/web_latency_report.py，ygo:ygo/644。active_observations=0时仅重启web→2112179、watcher→2112180，QQ1933933/collector1989212未变，未daemon-reload。w5/started_at/offsets保留，samples150→151，健康8787/8788均200。报告补充候选worker完成项。生产raw SHA前16：portal e34ea49f9096c911、refresh5a98007d1f1a8bde、samples e0f60aab4a536f30、report7d97d9e506ea6e98。

真实同参数耀圣/recordings/100/all候选：首次准备中503约1秒（部署脚本沿用字段invalid_scope_status，实际请求已改为有效耀圣参数，并非无效参数）；后台deck-candidates200，queue0.087ms、等锁0.013ms、持锁22076.998ms、总22083ms；随后复核200/82ms，complete=true、我方9个/对手44个。与此前不同日期基准10个我方不做强行等同，线上数据持续变动；本轮未改候选计算函数。未重复触发重型card-table冷查以消耗资源，卡片真实200尚待自然完成；目前只能用队列/重试测试证明该路径正确，不能声称其冷计算已提速。原日志显示此前card-table曾持锁256秒，因此仍可能长等待。

证据 `D:/pythons/qq-replay-bot/workflow-results/candidate-queue-20261113/` 的deployment.json、live-verification.txt、browser-results.json、browser-check.cjs、deploy.py；测试test_candidate_queue.py/test_candidate_retry.js。已有页面Ctrl+F5，否则浏览器可能继续使用旧samples.js显示失败。未上线context-reuse候选、未改安卓/QQ或发测试消息、未提交推送。

回滚先diff生产最新并保留后续他人改动，仅恢复本次实际4文件备份，授权重启web/watcher，不动数据库/日志/观测状态；JS恢复后需强刷新。并非扩大缓存框架，只复用现有队列/缓存上限；实际web/QQ长期内存和延迟变化仍需现有观测验证，短时健康与PID不代表性能无影响。

## 锁与后台刷新观测已上线（2026-11-13 10:59:16）

首批真实证据已捕获：新报告中groups两次超时当刻持锁者均为recordings/refresh-worker，当刻已持锁最大14175.5ms；另有一个已完成录像后台任务排队5.8ms、持锁22742.5ms。这将本次阻塞定位到录像后台刷新占全局锁，尚未拆其内部SQL/Python/IO。不是故意制造竞争；此前10:44样本无owner字段，不能追溯归因为同一任务。当前用量33%，本次29%→33%，至34%停止线前收尾。

用户要求打上观测补丁，并新增5%额度：起点29%、停止线34%。本轮仅观测，不改变锁等待8秒、RLock重入语义、计算/缓存/线程/频率或统计口径。候选context-reuse优化仍未上线。

改动4文件：web_perf_metrics新增ObservedQueryLock包装，持锁元数据固定一份、短元数据锁；记录超时当刻及等待前的task/source/sequence/已持锁毫秒，释放时记录实际持锁时长。任务仅白名单，其他标签other，不含查询参数/令牌/玩家输入。statistics_portal两处埋点命名任务。statistics_refresh同线程独立ContextVar记录队列等待、等锁、持锁与执行耗时，补入原statistics-query-timings日志；完成前不产生完成项，不增加线程、探针或新日志轮询。web_latency_report新增持锁者关联、后台排队/等锁/持锁/执行统计，从访问日志同目录读取现有worker日志，仍按每文件32MiB、有限任务与分组读取。旧字段缺失保持未知，不把旧数据当零。

15项测试通过（新增3项：线程竞争超时关联/释放清空、重入异常与隐私、worker日志/报告；既有refresh12项），4文件py_compile通过。生产4文件实际SHA全部再次核对，保存实际字节并diff后原子替换，ygo:ygo/644。active_observations=0时仅重启web2106353→2110355、watcher1941405→2110356，QQ1933933/collector1989212不变，未daemon-reload，磁盘unit未激活。w5/started_at1794494471.007931不变，samples148→149、offsets保留，8787/8788健康200。鉴权无效范围请求返回400且实际日志含metric_source=request、lock_task=groups、lock_hold_ms40.599、lock_wait_ms0.028，证明新观测运行加载。没有压测或故意制造生产锁冲突。

实际备份 `/opt/ygobot/data/config-backups/lock-observation-20261113-105916/`。生产raw SHA前16：metrics39b798229c6f964e、portaldb2e88014aa92843、refresh3f125c3b17202291、reportaf4bfd0e5ac1a0f1。完整SHA、状态及埋点在workflow-results/lock-observation-20261113/deployment.json；实际日志生成报告live-report.md已留存，本窗口新样本不足时明确未知。补丁源码在D:/pythons/qq-replay-bot，部署脚本在其workflow-results/recordings-perf-20261113/deploy_observation.py。

限制：超时当刻快照不证明全程同一持锁者；持锁不是CPU时间，SQL/Python/IO仍未拆；不采集Python线程栈；worker完成前仅能从超时请求看到持锁快照。新日志从本次重启后才有，不回填w5此前。候选优化未部署，503根因仍需真实复发关联，不能称已修复。回滚先diff最新生产并保留后续改动，再恢复本轮实际4文件备份并授权重启web/watcher，不恢复数据库、日志或观察状态。未提交/推送。

## 503复发取证与追加5%结果（2026-11-13，优先于下面历史记录）

用户截图为“我方卡组”确定后报503（输入耀圣），后追加五小时5%。当前用量起点24%，停止线29%，阶段25/26/27%。10:45:56只读复核web PID2106353、active/running、NRestarts=0、8788健康200，QQ1933933/collector1989212均正常，web近10分钟无err级日志。访问日志10:44:40录像200/86.465ms；10:44:49、10:44:55、10:45:04 groups均503，lock_wait_ms=8000.094/8001.629/8000.308并lock_timeout=true。此次截图报错并非已证实重启，是卡组候选等全局计算锁超时；日志不记参数，不能仅凭这些记录独立证明每条对应截图，但代码确认“确定”走groups?candidates=1路径。

具体调用：statistics_autocomplete.deckBatch → groups?candidates=1 → _cached_query_reply(('deck-candidates',query)) → _cached_query_reply_sync → 全局_query_compute_lock，最多等8秒。该路径没有进入现有异步refresh名单。尚未取到持锁线程Python栈，不能指认是roster、matrix或card-table当前持锁，也未改锁/线程/缓存/等待时限。

发现并制作本地减少重复读取候选：top100.eligible_views已计算identity和alive，却不返回；录像命名decorate已有接收接口，因漏传又查身份/文件。新增reuse_context=False可选参数，仅录像snapshot显式True，复用同次请求数据，其他调用默认不携带上下文。不新增缓存副本/线程，不改TTL/名单/首局/排序/权限。新2项测试证明输出完全一致且减少身份读取、缺失文件及排除仍生效；原7项+10项及py_compile通过，合计19项。生产文件已另存，独立补丁context-reuse.patch。候选LF SHA：top100 b2eb518c4a3f1c52，filters 60342c186a6a59c4；生产基线top100 cb17cad374ce0e0b、filters19a7b7eb9dd76c2d。

真实生产数据只读QA子进程（非web）测量：nice15、地址空间上限400MiB、每次25秒超时、总55秒；每对在同一只读SQLite事务、同一now及同参数（耀圣/recordings/100/all），候选名单逐字段相等。正序原13.919秒→候选7.130秒；反序候选11.550秒→原11.925秒。顺序/系统缓存/外部负载影响明显，**不能声称稳定提速49%，也不能声称能解决等锁503**。进程ru_maxrss高水位正序133→142MiB、反序128→147MiB；同进程累计高水位不能作为每次独立峰值或web增量，未见地址空间上限触发，未证明生产内存/QQ延迟影响。

本轮没有部署新候选、重启、daemon-reload、QQ操作或发测试消息。生产仍是10:40:54部署版本。候选只能减少一处重复工作，现有证据不足以推荐其作为503根治补丁；下一步应定位全局锁当前持有任务、区分后台刷新与候选，再评估独立排队/复用已有有效候选，禁止直接扩大并行。若未来部署，须重新核对两个生产文件并备份，获得新部署/重启许可。暂不以重启作为修复。

证据目录沿用D:/pythons/qq-replay-bot/workflow-results/recordings-perf-20261113/：production-top100.py、production-context-filters.py、context-reuse.patch、measure_context.py、context-measurement.json、context-measurement-reversed.json；新增tests/test_recording_context_reuse.py。本轮后续仍应保留总预算，不换对话重置。

## 后端部署完成（2026-11-13 10:40:54，优先于下面历史记录）

用户明确授权部署并重启web。重新下载实际生产文件，原始SHA7c584028432fe85b2、LF SHA1738a15a724a0d80一致；active_observations=0，部署脚本再次检查后，实际备份到 `/opt/ygobot/data/config-backups/recordings-series-20261113-104054/statistics_recording_filters.py`，逐字节一致后仅原子替换该文件，ygo:ygo/644，服务器Python3.12 py_compile通过。生产完整SHA `19a7b7eb9dd76c2d81e28d82baf4bb9cd4d28e436cbfaf9d005ee2b37ed1b406`。

只重启ygo-web：1991394→2106353；QQ1933933、collector1989212未变，三服务active。没有daemon-reload，systemd仍提示磁盘unit已改但继续使用已加载定义。页面HTTP200/18993B/8ms，8788及8787健康200；默认录像接口HTTP200/263ms/1626292B，总视角13807、recording_filters_version=4。此响应可能复用既有磁盘缓存，不能以503→200或263ms证明冷计算提速、系列修复运行分支已实际执行，亦不能宣称排队/WAL问题根治。本地7/7与10/10证实修复行为，线上系列条件及QQ延迟长期对照尚未做，未追加重查询或测试消息。

证据 `D:/pythons/qq-replay-bot/workflow-results/recordings-perf-20261113/backend-deployment.json`、`predeploy-backend.py`、`deploy_backend.py`。回滚先diff最新生产，保留后续会话修改，仅恢复本轮实际Python备份，chown并经授权重启web；不要回滚HTML、数据库或其他文件。未提交/推送。当前用量读数19%，延续整个任务20%总预算，只保存收尾，不追加开发。

## 最新结果（10:36上线，以下优先于早期候选记录）

用户明确授权“部署再测试”。已重新下载生产HTML核对实际字节，SHA仍为5adfb233e7b57094；10:36:40备份至 `/opt/ygobot/data/config-backups/recordings-perf-20261113-103640/statistics_recordings.html`，备份与生产原字节完全一致。只原子替换该HTML，ygo:ygo/644，未上传任何Python或测试，未重启、未daemon-reload。部署SHA a5e3f795f3c7303a，运行中鉴权HTTP页面200、18993字节，完整SHA与候选一致，证明已实际读盘生效。8787/8788健康均200；web/QQ/collector PID保持1991394/1933933/1989212。

相同完整默认参数，部署前录像请求503/1.123秒，部署后503/1.010秒，稍后唯一一次复核仍503/query_busy/1.133秒。没有成功结果，不能宣称线上录像恢复可用、结果一致或秒出。此次HTML只消除候选前置阻塞，原后台队列/锁问题仍在；未反复请求或重启兜底。线上worker日志最新录像项仍为10:14的503/8010ms。

资源前后：web cgroup约295→301MiB、可用内存343→296MiB，swap1147→1156MiB；共享机器有其他任务，只有两次快照，不能归因本补丁或声称已证明无内存压力。QQ PID未变、部署后journal err级0条、faulthandler文件0字节；没有可用于前后比较的新QQ用户消息，不能宣称QQ延迟已实测不变。未发QQ测试消息。

### Python失败已查清并修复（本地，后端未部署）

用户追问后补充诊断：旧夹具未提供局次，当前冻结规则排除所有无局次录像；测试还共用跨临时数据库的进程缓存，并仍断言recording_filters_version=3。新增局部夹具 `tests/recording_filter_fixture.py`，为五场各加独立首局capture证据、隔离文件存活缓存，版本期望更新为4；不更改生产数据或冻结口径。

修正夹具后仍有两项系列条件测试失败，进一步确认真实缺陷：snapshot补读对手时无条件覆盖ids中的原候选行字典，系列标注更新了新字典，后续筛选却读取旧字典。最小修复为 `ids.setdefault(...)`，保留原候选行与分类元数据。使用下载的原生产snapshot配合修正夹具重跑，稳定复现仅两项系列失败；使用修复后实现，两套7/7与10/10全通过。另新增“删除局次证据仍全部排除”的回归，防止以放宽规则消除失败。py_compile通过。

后端生产LF基线1738a15a724a0d80，单独候选及完整SHA见证据目录 `backend-series-candidate.patch`。该修复涉及真实系列筛选行为，**尚未部署，也没有包含在HTML部署中**；若上线需重新抓最新生产diff/备份、确认重启web并避开在录。本轮未擅自扩展授权。

新增证据：`deployment.json`、`postdeploy-check.json`、`deploy_html.py`、`python-fixed-fixture-original-backend.txt`、`python-filters-fixed.txt`、`python-params-fixed.txt`。回滚HTML只恢复上面本轮实际备份，先审阅并保留后续他人差异，无需重启。五小时额度阶段读数14%→17%，起点未知；沿用整个任务20%总预算，未重置预算。

## 早期诊断与候选验证记录

本轮只修改 `D:/pythons/qq-replay-bot/bot/statistics_recordings.html` 的初始化与候选列表触发，调整两个相关前端测试。master 分支，未提交、未推送、未上传、未重启。实际仓库已有其他会话改动，全部保留；部署补丁以本轮下载的生产实际字节为基线，不以 git HEAD 整文件覆盖。

## 最新实测与时间边界

- 当前 Windows 源码可访问，SSH `-F NUL` 已成功，2026-11-13 10:27–10:32 只读取证。
- w4 已于 2026-11-12 22:41:10 生成，窗口 11-11 22:40:10 至 11-12 22:41:10；新请求计时只覆盖 11-12 15:22 部署后。w4 没有录像接口样本，不能套用其 roster/卡片结论。w5 实际已从 11-12 22:41:11 开始，尚无完成报告。
- w4 QQ 回复61条，p95 972ms、最大4720ms；发送100次、4次 delivery_uncertain。窗口内卡片请求14/失败12、构筑26/失败10，不能把回环程序5xx当成真实用户失败率。
- 10:31:47 三服务 active，web/QQ/collector PID 1991394/1933933/1989212；可用内存328MiB，swap1176MiB，load1.29/1.64/2.18。web cgroup约162MiB，当前加载的 MemoryHigh=480MiB、MemoryMax=560MiB，已不同于历史420/500。三个 unit NeedDaemonReload=yes，未 reload。
- WAL 1,992,024,152字节。web 主库fd5、WAL fd1、SHM fd1，仅单次快照，不能据此归因某路由泄漏。未 checkpoint、未修改连接生命周期。
- 无鉴权 `/statistics/api/recordings` HTTP403；8787 health HTTP200。本轮未发送QQ消息，未操作登录/扫码/安卓/NapCat。

## 确认的路径与瓶颈

`statistics_recordings.html → StatisticsSamples.api → /statistics/api/recordings → statistics_portal._cached_query_reply → statistics_refresh 单worker → _cached_query_reply_sync 全局锁 → statistics_recording_filters.query/_query → snapshot → top100.eligible_views → decorate → 条件筛选/排序 → 前端SS.list（每页25条）`。

原首屏代码先 `Promise.allSettled([loadDeckChoices(),loadCardChoices()]).then(load)`：候选 `/groups` 与 `/card-table` 均结束后才发录像请求。候选失败也要等到失败，候选仍占全局计算锁。这是可直接消除的前置等待。

| 环节 | 本轮证据 | 判断范围 |
|---|---|---|
| 候选与录像串行依赖 | 原始生产HTML与真实浏览器网络事件吻合 | 明确存在，可通过本补丁消除 |
| 候选计算 | 11-13 10:21:11 card-table 总耗时497172ms、route497115ms、等锁0.016ms、response_complete=false | 此样本主要在route内部，不是传输或等锁；未完整送达，不能当成功体验 |
| 候选排队 | 11-13 groups多次503、等锁约8000ms；成功样本18.0–31.9秒 | 全局锁压力明确；未拆SQL/计算阶段 |
| 录像后台刷新 | 11-13 10:14:03 worker recordings 503/8010ms；请求返回503约2.7–3700ms | 后台等待不计入请求锁字段；不能用快速503说明查询快 |
| 缓存 | 录像既有30秒TTL、异步刷新/磁盘last-success；当前请求response_state未知 | 无本次成功缓存命中对照，未调缓存/线程/频率 |
| SQL/筛选/系列/文件 | 默认无卡片事实读取，无系列条件不标注；eligible_views与decorate原样保留 | 尚无阶段耗时，不能断言谁是录像计算最大头 |
| 传输/渲染 | card-table上述elapsed与route差约58ms；本地真实浏览器模拟验证 | 不代表公网3Mbps传输或真实用户渲染时间 |

以上线上访问样本来自回环Python程序，用途未知。日志不记录查询参数，不能把相邻记录拼成同一次用户操作，也不能与本地基准组成生产前后对照。

## 本轮补丁及可审查证据

首屏直接 `load()`，只请求录像；卡组/卡片候选首次 focus 才加载，各类共享一个在途请求，成功后沿用当前页面已有候选，失败允许下次focus重试。不增加缓存副本或后台任务。原下载、过滤参数、结果版本校验、排名、排序、分页及权限入口不变。首次进入对应候选框仍可能等待慢接口，这是本补丁的边界。

证据目录：`D:/pythons/qq-replay-bot/workflow-results/recordings-perf-20261113/`。

- `production-statistics_recordings.html`、`production-statistics_portal.py`、`production-statistics_recording_filters.py`：生产原始字节。
- `manifest.json`：原始/LF/候选完整SHA。HTML基线 `5adfb233e7b57094` → 候选 `a5e3f795f3c7303a`；portal LF仍 `aff235de4573a781`；filters LF仍 `1738a15a724a0d80`，均与下载生产一致。
- `production-to-candidate.patch`：只含本轮HTML改动，排除其他会话既有差异。
- `live-evidence.json`：8MiB/文件的有界访问日志提取、资源、fd及worker原有计时；未保存查询参数/令牌/账号凭据。`w4.md` 为下载报告。
- `browser-check.cjs`、`browser-results.json`、`after-1280.png`、`after-390.png`：真实Edge测试及视觉检查。

## 验证与收益边界

相同机器、浏览器、页面资产、API参数、模拟数据及固定延迟（groups700ms/card-table1200ms，首个card-table故意503；每个页面全新上下文）。录像API立即返回相同26条样本，避免用不同服务端缓存/资源条件夸大结果。

| 视口 | 原始生产页首屏 | 候选首屏 | 首屏API请求 |
|---|---:|---:|---|
| 桌面1280 | 1392ms | 66ms | 3 → 1 |
| 手机390 | 1347ms | 69ms | 3 → 1 |

这是受控浏览器前后对比，证明消除了候选前置等待，**不是线上绝对耗时承诺，也不是SQL提速**。生产目前没有同参数/同缓存成功前后对照；尚未上线，不能声称QQ不变慢或生产内存收益已实测。本补丁减少未用候选请求，且不加进程/线程/缓存；实际资源变化仍需上线后观测。

- `node --check .../recordings-inline.js` 通过。
- `node --test tests/test_statistics_input_candidates.js tests/test_statistics_report_retry.js` 15/15通过；两项旧测试改为显式focus触发候选，仍检查失败隔离与原选择保留。
- 浏览器：默认完整参数相同；25+1分页、样本顺序、卡片/卡组选择、重置后默认参数完全一致、候选在途合并、503后重试、成功后不重复取、无pageerror、无横向溢出均通过；截图已查看。
- 原Python套件 `test_statistics_recording_filters.py` 6项中5失败1错误、`test_recording_filter_params.py` 10项中5失败1错误（均围绕样本为空等）；完整输出在 `python-filters.txt`/`python-params.txt`。本轮未修改任何Python/后端测试，不能声称后端回归全绿，也未修旧夹具或扩大业务范围。

## 待批准上线与回滚

只需更新 `bot/statistics_recordings.html`。静态页面逐请求读盘，**不需要重启任何服务，也不需要daemon-reload**；浏览器缓存需Ctrl+F5。用户尚未授权本性能补丁写生产，故未上线。

执行前重新下载最新HTML，保存实际字节/sha，审阅与本轮基线差异；若有并发改动，在最新文件上只应用本补丁，禁止覆盖整个旧候选。生产备份后替换、chown ygo:ygo，检查运行中HTTP HTML与候选一致，再通过真实页面取一次受控结果，复核资源及QQ原日志。避免额外高频探针/压测。

回滚同样先diff最新文件，恢复本次实际备份HTML，保留其后其他会话修改；无数据库回滚，无服务重启。未批准前只保留本地成果。

预算：首次用量读取失败，阶段复查五小时已用8%；总起点（含上一环境少量工作）未知，不能精确证明本轮百分比。按总20%保守控制，未开启服务器profiling/全量扫描/新部署。


11:00:45只读复核截图卡片候选：11:00:12 card-table HTTP503，等锁8000.129ms，前后持锁者均groups/request sequence4，超时当刻已持锁13379.505ms；该groups于11:00:16完成200，持锁17478.759ms。web2110355 active、NRestarts0。本次是卡组候选长计算阻塞卡片候选，并非重启，也不是已有证据表明灰流丽无数据；未新增修改/重启。


## 使用性复核失败（2026-11-13 11:14:48）

> **队列修复未达到使用目标（2026-11-13 11:14:48）**：用户反馈仍长加载，只读最新worker：card-table计算196986ms/排队0.166ms/持锁196680.927ms；recordings排队74096ms+计算26158ms；group-list排队98981ms+计算18706ms；deck-candidates排队110667ms+计算38716ms，合计149383ms。web2112179 active/NRestarts0/cgroup384122880B。证实重型card-table计算造成队头阻塞；该接口为下拉候选仍计算整份投入/抽卡/携带胜率，单队列+退避只减少立即报错，未修复实用性。上一轮未完成真实完整组合验收，不以32ms/82ms缓存响应宣称解决。下一步优先将候选从重型统计分离、保留候选集合/顺序/排名/权限并做同条件真实数据对照，不追加线程/长等待或缓存频率。当前读数43%超过前次40%停止线，本次未改业务/重启/部署，仅保存交接。


## 最新：轻量候选仍未达到使用目标（未部署）

> **轻量候选修复未达标、未部署（2026-11-13，本次停止线53%）**：用户追加10%，此前43%至53%止，首次成功读数45%，末次53%。新增statistics_card_overview.choices仅投影卡号/名/分区并按原最新玩家携带排序，不算抽卡胜率；2项与完整overview逐字段/顺序对照通过。portal候选独立串行gate（无新线程、与重计算隔离）及卡组q无关同范围缓存、recordings候选改card-options/范围卡组列表、samples识别新端点，均仅本地候选。生产QA受限子进程30/25/20秒限时未成功返回，先前nice低优先级40秒及cProfile45秒亦终止；不能称已提速。SQL跟踪确认COUNT/eligible行/文件清单及build_cards分块均有1-2秒等待；解释计划build查询走主键但含copies需回表，候选改成只读覆盖索引并单次流扫仍20秒未完成，尚未证明最终瓶颈/总收益。没有上线/重启/daemon-reload或改变生产；生产仍11:08单队列版本，长等待未修好。源码与独立UNDEPLOYED.patch/manifest/实际生产四文件保存在D:/pythons/qq-replay-bot/workflow-results/light-candidates-20261113/；新测试test_light_card_choices.py。未完成真实生产前后等价/性能及浏览器组合验收，不得拿本地通过称上线可用，不得直接部署。保留此前context-reuse等候选，未夹带上线。


## 用户新增授权：允许预存储与中间数据

> **用户新增架构授权（2026-11-13，优先于此前“不得新建中间层/直接加缓存”的默认限制）**：用户明确“允许预存储和中间数据，只要不影响流畅性和cpu使用”。授权用于解决录像筛选/卡组卡片候选慢，可设计并验证预存储、派生中间数据，不再限定每次实时全量扫描。验收必须含前台流畅性、CPU/内存及QQ影响，保留原统计口径与权限、明确数据版本/更新/失效，不能将允许存储理解为允许无限缓存、增加高频预计算或未经验证承诺零开销。该授权不等于部署已完成，也未明确追加额度；本任务当前用量53%已到上一10%停止线，未继续开发/部署。后续优先评估小型候选投影/原有预计算产物复用，避免让用户查询反复扫描事实和参与重统计队列。


## 最新：预存候选交互通过，但实际组合筛选90秒未通过

> **预存候选交互通过，实际筛选仍未达标（2026-11-13）**：新增8%从53%至61%停止线，起点首次读数56%，中间多次用量查询失败，恢复63%，现停止新增工作。11:28:34仅上线portal/card_overview/samples/recordings/autocomplete/report六文件，实际备份data/config-backups/stored-options-20261113-112834，原始SHA/diff保留，web2116850/watcher2116852、QQ1933933/collector1989212未动，未daemon-reload，w5/offsets保留samples155→156。候选沿原计算一次预存：卡片从已有card-table成功结果精确投影1091行约120KB，卡组同范围完整名单生成约28秒/35KB；关键词共享范围结果。沿现有单worker、至多10分钟且有空余才刷新，显示更新时间，实际筛选不改。真实生产Edge1280/390：耀圣查找383/284ms，灰流丽候选2300/2299ms，实际选中成功，全API200/pageerror0，live-browser.json及截图。web约222MiB、MemAvailable491MiB、QQ进程未变，不证明长期CPU零影响。随后真实选耀圣+必须未抽到灰流丽应用筛选90秒超时，不能宣称整体修好。已本地制作先按卡组筛后读取事实helper，7+10回归通过，但仅暂存/tmp，**未部署filters**。候选持久化收尾refresh采用labels-前缀、7天有日期旧候选供给、10分钟让位刷新，避免旧30分钟通用淘汰；仅refresh追加实际备份与重启web，见lifetime-deployment.txt。该收尾不放宽统计结果有效期。核心性能还需真实同条件验证后部署，严禁把候选缓存命中当录像查询提速。证据D:/pythons/qq-replay-bot/workflow-results/stored-options-20261113/。


## 最新：真实组合首次20秒、复用2.86秒，结果一致

> **组合录像筛选已完成首次/复用实测（2026-11-13 11:39:58部署）**：用户新增5%，承接此前63%至68%停止线，首次工具65%。仅statistics_recording_filters.py实际生产基线19a7b7eb9dd76c2d核对/逐字节备份data/config-backups/selected-facts-20261113-113958后替换，SHA c6a8bde081bb59d1，服务器编译通过，active_observations0时只重启web2119605；QQ1933933/collector1989212不变，未daemon-reload，健康200。将卡组条件前移到卡片事实加载之前，并仅读取条件涉及卡号及等价号的事实，沿stat_card_facts_extra索引，不改判定/排序/证据理由。17项回归通过。生产QA25.112秒返回2654视角（参数与浏览器UI细节不同，不直接比较总数）；真正运行中的Edge完整操作“耀圣+必须未抽到灰流丽”复用请求2.858秒，新增无语义验证参数verify_selected_facts=cold-1139确保新请求键，首次20.000秒返回，均2565视角/1427胜/分母2565/抽卡过程不完整214/确认不满足1299；API503仅准备协议，最终200、无pageerror。此前同UI90秒未返回，此次首次20秒，不能称所有组合秒出。卡组查找267ms、卡片候选2300ms。证据D:/pythons/qq-replay-bot/workflow-results/stored-options-20261113/selected-facts-deployment.txt、filtered-qa.txt、live-apply.json、live-apply-cold.json、两脚本及截图。回滚先diff最新生产，仅本轮实际filters备份并授权重启web，不回滚预存候选/数据库。预算读数可受其他会话影响且工具曾失败，按承接停止线收尾，不继续扩大实现。

此前问题在于把观测、队列可用性和实际全链路性能混为一个验收：单队列只减少立即争锁失败，原重型card-table仍堵住队头；候选预存恢复交互后，实际带卡片条件的录像查询仍先全量加载事实、后过滤卡组。本轮只修事实筛选顺序及只读相关卡号，不增加线程/频率，不再把单个缓存命中响应宣称为首次耗时。观测成功提供排队/持锁证据，但不能替代同参数真实端到端验证。资源影响的长期结论继续依赖既有观测，不以健康200或QQ PID不变证明零影响。


## 用户复核：筛选已快，详情/下载仍慢

> **用户确认筛选变快，详情/下载仍慢（2026-11-13，待修）**：用户最新反馈筛选很快，但点击录像后的页面与下载仍慢。只读源码确认statistics_portal.py两入口/api/sample与/sample/<digest>均先调用statistics_samples.details；details先eligible_views(player)再statistics_build_detail.query，只从完整构筑结果取标题/文件名，随后才返回原始卡片或读取源文件。下载因此在传输前也重算完整构筑，不能先归因带宽。尚未测这两个入口实际TTFB/总传输，未改动/部署/重启。下一目标去掉样本详情/下载不需要的构筑计算，保留同等到期/排除/源文件/权限检查及命名；对照详情内容、文件字节哈希、首字节/传输耗时。用户要求最终上传master、部署、写含教训的收尾，仍有效；当前master e81bf35，远端同，工作树混有其他会话已部署批量卡组/布局/命名改动及未上线top100候选，不得git add -A夹带。全链路未完成，暂不作全部完成收尾。


## 起手条件与详情下载完成上线/上传（仍保留冷查限制）

> **起手条件/详情下载已上线并上传收尾（2026-11-13）**：起手条件opening已加入并为双方及重置默认，card_filters_version3，原drawn仅MSG_DRAW含起手/后续抽卡，不含检索回收MOVE；initial_count缺证据独立提示。details/download去掉为命名而重算完整构筑/Side，复用原decorate，保留资格/过期/排除/路径，sample API绕开重统计全局锁。19项Python+15项JS相关测试通过。11:53:16备份data/config-backups/opening-sample-20261113-115316后仅部署samples.py0c9351cfd60501df/filters0ed29db1103e076f/portal3920ace9e0ec9946/HTMLccf48f0c8e799885，active_observations0时仅重启web2122293，QQ1933933/collector1989212/watcher2116852未动，未daemon-reload，健康200/w5偏移保留。真实Edge1280/390双方默认与reset=opening，详情4812/4309ms，下载2658/617ms、711/641字节，SHA等于digest，无pageerror；起手结果2874视角/1794胜/分母2874/起手缺证据1056，复用2336ms，首次worker90123ms，初轮80秒UI超时，冷查仍慢，未掩盖。master cc7be0b7c5be7bb36d96082bc50f23aa5b715e47已push，ls-remote一致；11线上相关源码LF核对一致后上传，保留已部署必要前置，未上传top100/context-reuse候选、命名、安卓/其他工具修改。收尾docs/wrapup/WRAPUP_RECORDINGS_OPENING_SAMPLE_20261113.md含教训/回滚/限制，两份INDEX已加；证据D:/pythons/qq-replay-bot/workflow-results/opening-sample-20261113/。回滚先diff最新，再恢复本轮四文件实际备份并授权重启web，不动数据库/预存/观测状态。最后成功用量80%，到停止线后只结束已启动验收与保存上传；不再新增开发。
