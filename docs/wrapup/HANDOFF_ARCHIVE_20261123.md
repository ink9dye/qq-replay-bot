> **归档：2026-11-02 至 2026-11-23 的交接流水，原样保存，只作追溯。**
> 当前状态看 [`../core/CURRENT_STATE.md`](../core/CURRENT_STATE.md)；最新滚动日志看 [`../../PROJECT_HANDOFF.md`](../../PROJECT_HANDOFF.md)。
> 本文件接收从滚动交接移出的最旧条目。原文中的相对链接是按旧的根目录 `PROJECT_HANDOFF.md` 写的，归档后可能无法直接打开；按文件名到 `docs/` 下检索即可。

# 项目交接（原文件，已归档）

### 2026-12-03 满盘故障回收与备份失败防护

- 定位凌晨压缩失败遗留整库临时件，按原年龄规则清过期备份，并定向回收已确认失败/无人使用的两件中间产物；保留原录像、修复材料及此前完整备份。空间/内存、后台cgroup OOM与未完项只见CURRENT_STATE；未重启业务。
- 备份shell补退出清理、压缩成品原子发布及空间预算；一次语法和成功/失败/不足三项隔离通过，生产一次入口按预算退出75。当前空间不足新备份预算，不宣称当天备份恢复；录像worker内存与证据生命周期仍待处理。
- LF SHA16 `57282eba55868624`，先diff最新后仅退`data/config-backups/resource-backup-20261203-085958/backup.sh`至`tools/backup.sh`，ygo:ygo/0755，无需重启；实际回收不重建。证据`workflow-results/resource-incident-20261203/`，无Git提交/推送。

### 2026-12-02 容器引用核查与小型冗余实际回收

- Docker只读核查未发现闲置镜像/卷/构建缓存，NapCat现用镜像、写入层及登录数据保留。独立清理补旧测试字节码、保留每模块最新一份的过期备份、持APT原锁的旧下载包；正常业务/数据策略保持。
- 变更语法及6项相关定向通过，非root夹具问题仅补受影响项；原测试组不整组重跑，无health追加。新入口资源忙由程序守原保护等待，取得公平槽后实际回收一批，数量/分类只见CURRENT_STATE与回执。安装SHA16 `c9eccbbf8e517f56`，后续原cron接续。
- 回滚先diff最新，仅恢复`/opt/ygobot/data/config-backups/disk-cleanup-small-20261202-222824/ygobot-disk-cleanup.py.bak`，root:root/0644，无需重启；冗余副本不重建，业务和证据保留，无Git提交推送。

### 2026-12-02 其他磁盘冗余盘点与旧测试源码分批清理

- 已识别四个临时测试沙箱的过期源码/代码备份，新增严格文件白名单及进程引用保护，复用原P2槽与执行预算；报告/数据/未知目录保留，卡图、备份、浏览器和容器保留策略不变。盘点及范围只见CURRENT_STATE。
- 原12项用例复用，仅补语法和4项新增安全用例；一次实际入口因批锁忙退让，不重复追跑或health。安装SHA16 `4357fc4e04f8710f`，后续原每小时cron接续，业务PID保持。
- 回滚先diff最新，仅恢复`/opt/ygobot/data/config-backups/disk-cleanup-extra-20261202-221417/ygobot-disk-cleanup.py.bak`，root:root/0644，无需重启；不干涉并行录像/安卓/QQ登录，无Git提交推送。

### 2026-12-02 融合怪兽二次确认等价转换与自动发布

- 将经维护者授权的同卡确认合并接入常规PC恢复和按材料重试。独立重放逐份核对原始双响应、当前实际揭示、移动、召唤与记录终点。原生验证器 `8dede42844376737`，新生成器 `8717f42fa9e1bd72`。
- 生产经既有保护导入并取得逐份回执，仅结算对应的PC队列记录。其余录像的原始选择、当前判定与后续重试条件已存档。交付见 CURRENT_STATE 和录像专题；本批回滚取 `pc-20261202-fusion12/before-import`，保留后续批次。

### 2026-11-28 网页与查询 API 换备同条件复用上线

- 两入口共用计算、卡名及同筛选缓存，QQ 继续共用计算内核。入口权限、参数和空响应口径保留。
- 本地专项通过。实测网页 10182.6 ms、API 523.8 ms，结果一致，均 200。仅重启 Web，健康 200。
- portal LF SHA16 `64acd8b6dfb76761`。回滚 `/opt/ygobot/data/config-backups/side-reuse-20261128-220453` 内原件，经批准仅重启 Web。

### 2026-11-27 录像研究路线收紧为开工基线（仅文档）

- 主交付为同步桌面补订与项目内第十一版，保留研究范围和分期；正文与派工一并收紧灰生效正反例、逐环归因、终场字段覆盖、独立分组检验及两组未知边界。后续按实现失败、新证据或维护者新要求做必要修订。
- S0.1 使用本次专属暂存目录并复用已有业务状态作为中止依据；研究步骤仍待执行。验证为两份路线全文一致、关键条款与派工一致、导航有效及滚动交接最多 10 条。
- 路线 LF SHA16 `6b7fd5409a2ea6d2`；回滚按 `.tmp-ops/roadmap-tighten-20261127/` 的六份原文逐文件恢复。本轮交付为本地文档。

### 2026-11-27 查询进度与卡组候选阻塞修复（待Web重启授权）

- 维护者授权修复进度和前200内战等待过长，并允许本轮越线；卡报计算2.385s、排队98.957s，队头卡组候选106s。候选改复用覆盖快照；排队不展示假0%/计算ETA，计算阶段保留估算百分比，轮询3秒。
- 语法、5项后端与Edge 5项通过；生产隔离200/200和100/100默认/关键词均禁全扫命中快照。质量过滤按生产配置初始化，未改兼容性。尚未部署，等待仅重启Web批准；额度75%→81%。
- SHA16：groups `21cd1ad4bb01f583`、refresh.py `dbd81cbc841e5ca2`、refresh.js `93d8761f18c625f4`；完整五文件manifest/改前原件与回滚依据见 `.tmp-ops/progress-reuse-20261127/`。

### 2026-11-27 10:23:05 胜率命令与前排卡组信息上线

- 维护者批准两项一起上线、仅重启QQ和本次验收越线。正式命令“胜率”，旧名兼容；玩家保留原胜率段并统一内部命令；前排读取共用名册列出前20名。
- 合并候选三文件语法及相关最小用例通过；生产实际处理入口前排返回20行、群免@可识别，胜率取数替身核对新旧名/绑定路由；未发QQ消息。录制/任务空档仅重启QQ并在线，Web/采集PID未变，健康200。
- LF SHA16：commands `40d9fa8a0161183a`、help `ccf7279013fc8638`、service `0b118054c1da7c28`；备份 `/opt/ygobot/data/config-backups/winrate-front-20261127-102302`；证据 `.tmp-ops/winrate-command-20261127/deployment.json`。回滚须保全后续差异再恢复三原件，经批准仅重启QQ。额度起点62%，沿用本次越线授权。

### 2026-11-27 09:44 录像研究路线主文档入库，第十一版（仅文档）

- 维护者同意把《从游戏王录像到环境理解》放进仓库：`docs/topics/REPLAY_RESEARCH_ROADMAP_20261126.md`（第十一版，320696 字节），`docs/topics/README.md` 新增「研究」一节登记。第六版起改由 DeepSeek 一次性出理解、数据验证，总预算 30 元，只发压缩证据包（§4.7、试点 §7.8、DA / DB §7.10）；第八版细化标注规则（§3.2）；第九版细化第 2 层局面采集（§5.2）；第十版细化第 4–5 期（§7.9、§9.11）；第十一版细化 DA / DB（检出下限、四道筛、验证段账本）。维护者要求先把文档写详细，具体执行之后再定。
- 仅本机仓库文档：未改代码、未部署 /opt/ygobot、无重启；CURRENT_STATE 无现状变化未改。SHA16：路线文档 `948a2fe17172291d`（LF）、topics README `2a02f6d36b387076`（CRLF，原 `51b99a171e5f5cfa`）。回滚删除路线文档并移除 README「研究」一节；第五–十版与改前副本在 `.tmp-ops/handoff-roadmap-20261126/`。

### 2026-11-26 20:40 查卡正式号与先行号候选合并上线

- 维护者授权修复并重启 QQ；复用已核验身份组，匹配的公开资料优先，合并后唯一直接回详情；数字卡号查询和未核验同名候选保留。
- 一次语法与 6 项专项用例通过；线上禁止联网的实际查卡路径返回「百兽之王」正式卡、卡图及发行日期。录制/任务空档仅重启 QQ，已在线，Web/采集 PID 未变，健康 200；未发测试消息。
- LF SHA16 `da079da26b8c7ae4`；回滚 `data/config-backups/card-candidate-dedup-20261126-204031/card_search.py`，保全后续差异并经批准仅重启 QQ。证据 `workflow-results/card-candidate-dedup-20261126/`。

### 2026-11-26 10:25 卡报资格复用与等待动画验收

- 修正资格生成器及卡报/矩阵预计算未读取网站质量过滤配置的问题。完整前 200 底座、三种更窄排名范围及通用 100/all 底座均在网站质量配置下确认命中。25 卡＋4 组合等价 1% 查询首次 44.98 秒、重复 9 ms；事实读取仍占 30.24 秒。等待动画已恢复上线。
- LF SHA16：eligible_snapshot febc349441a98cd6、资格工具 aaeea9f880309921、卡报工具 6a46477b553de177、等待 JS 12b62ece2165f44e、矩阵/卡报 HTML 5c05113dee2a667d / 65c782bcbb97cfab、unit 5fdffd629e9dca95，通用内存附加项 8fb4169aa8d20629。备份 data/config-backups/card-snapshot-wait-20261126-093357/。
- AGENTS.md 已补所有预存数据按覆盖范围复用的维护者规则。用户允许越过额度保留线及完成后重启。多次首次生成因压力跳过或超时，均已退出；最终底座质量配置一致，后续筛选首次计算仍有进一步减负空间。

### 2026-11-26 09:25 前 200 矩阵筛选复用上线

- 用户批准本次越过保留线发布与测速。录制空档只重启 Web，QQ 与采集 PID 未变。单卡组 422 ms、先攻 391 ms、后攻 299 ms，均 200 / precomputed；数据与默认矩阵同为 04:11:17。
- Portal 3a38533ed5a621ac、matrix dc72a67d5afb1f21。24 组对照及四项入口检查通过。回滚备份 data/config-backups/matrix-snapshot-filter-20261126-092508/。其他范围和缺失成品仍走原查询路径。

### 2026-11-26 凌晨统计接口 503 排查

- 03:00–04:00 卡报 166 次 503，录像、命名和分组选项同期受影响。07:17 Web 健康 200，卡报恢复待验。线上只读，无版本更新或回滚。

### 2026-11-25 22:19 矩阵小样本配色修复

- 维护者允许本次越过额度保留线，仅修复并上传矩阵配色。33.3 按 ≤35 档着色并保留小样本圆点。脚本语法、分档和线上健康检查通过。
- 静态 HTML 已发布，LF SHA16 `c76e40530cd478a7`。回滚恢复 `data/config-backups/matrix-color-20261125-221931/statistics_matrix.html`。

### 2026-11-25 20:20 格子详情探针待资源窗口

- 三格首次与重复探针尚未发出，启动前内存 291 MiB、I/O PSI 51.19%；五小时额度已用 99% 后停止。未改生产，无需回滚，矩阵 HTML 仍为 `af666879b09c0774`。
- 已核对重算按钮和格子详情的现有机制。格子预计算、15 秒提示、小号按钮与重复提示留待续接，详见矩阵专题。

### 2026-11-25 20:16 矩阵切换与手机补丁上线

- 20:16:50 复用暂存成品切换，健康检查与默认 precomputed 通过。20:13 的首试因格子详情冷查询超时回滚，最终发布未再主动触发格子详情；非默认筛选首试返回了结果。仅 ygo-web 参与重启。
- 矩阵 Python `dc54cedd42f95a99` / `daec6dc77835e3c6`，HTML `af666879b09c0774`，录像 HTML `a9565d2ef90d62e0`。矩阵回滚点 `data/config-backups/web-ui-matrix-release-20261125-201650/`，两次静态备份及验收见专题。

### 2026-11-25 百鸽简中卡图后台同步启动

- 百鸽简中卡图同步已启动，首次补齐与后续增量都按 SC/JP 清单摘要筛选，缓存落在 `data/cache/qq-card-language/sc/`。和超先行同一日程，每小时 :03、:18、:33、:48。单线程每 5 秒最多请求一张，每批最多 12 分钟，资源守卫或 CDN 限流时暂停。
- 首次任务已确认落盘首张，现有 QQ 和网页继续运行，网页健康 HTTP 200。 线上 SHA-256 前 16 位 `tools/prefetch_sc_card_images.py 77899b7b82fcc151`。
- 暂停或回滚时停止 `ygo-sc-card-image-sync.service` 并禁用 `ygo-sc-card-image-sync.timer`，已下载缓存可保留。

### 2026-11-25 20:08 矩阵成品核验完成，等待录制窗口

- 暂存 1,321,122 字节，旧成品 804,539 字节；同卡组格 13/13 为 50.0%，含平样例验证分母为胜加负。矩阵两张预览及录像日期控件本地通过。
- 远端在录 9–12 路，未切换。矩阵线上 SHA16 仍为 `3874c6dec220aacb` / `ace1780af6f9a1f7`，设备计时保持上线。后续备份与回滚见矩阵专题。

### 2026-11-25 20:03:02 QQ 查卡语种上线

- QQ 查卡语种已上线。按百鸽已生效的简中发行记录确定是否优先查 sc；独立语种缓存按卡保存验证后的 sc 或 jp，对已确认同图的卡保存 jp-after-sc，后续命中不再联网比对。旧原图无语种标记，先重新判定。日文图补【中文卡名】和中文效果，标点与前字绑定。
- 生产验证「无穷方界器 生祖」缓存命中仍附译文、零 CDN 请求。仅重启一次 ygo-qq，NapCat 重连正常，网页健康 HTTP 200。
- 线上 SHA-256 前 16 位：`bot/card_search.py 6ebf852abb4cb64e`、`bot/qq_card_image_language.py de9854fd2c5293b3`、`bot/service.py 710753b4616aa76b`。
- 从 `/opt/ygobot/data/config-backups/qq-card-language-20261125/` 恢复 `card_search.py` 与 `service.py`，移除新增的 `qq_card_image_language.py`，经确认后只重启 ygo-qq。

### 2026-11-25 QQ 查卡图片语种候选

- QQ 查卡语种候选待审。以百鸽已生效的简中首发记录决定是否优先查 sc，未收录时直取 jp；sc 和 jp 字节相同视为日文。日文图下按现有数据附中文卡名和效果，无中文译文时只附约定提示。
- 抽查五张未收录简中首发的新卡，线上原图缓存与通用 ygopro 原图 SHA-256 相同，sc 与 jp 文件逐字节相同，百鸽五张均有中文译文。语法和离线取图优先级、缓存、图文分支检查通过。 样例见 `workflow-results/qq-card-language-20261125/`。
- 候选 SHA-256 前 16 位：`card_search.py 935291f5798270e4`、`qq_card_image_language.py 3631e7631223865a`、`service.py 710753b4616aa76b`。
- 上线时备份 card_search.py 和 service.py；回滚恢复二者并移除 qq_card_image_language.py，经确认后只重启 ygo-qq。

### 2026-11-25 19:57 设备计时上线与矩阵暂存测量

- 仅重启了一次 ygo-web。设备看板、路由、HTTP 服务 SHA16 分别 `c91677cdde76e06e`、`1273100795086e1e`、`8d767b5710255795`。回滚用 `data/config-backups/web-device-timing-20261125-195541/`。
- 暂存生成 115.36 秒，旧成品未切换。设备探针最大 822.6ms，超过 2 秒的分段日志 0 条。资源和测量详见矩阵专题。

### 2026-11-25 19:47 录像手机筛选热修，矩阵暂停

- 局面和胜负全宽上下排列，隐藏胜负列表框，仍用原查询参数。320/390/1200 Edge 验证、线上强刷 SHA 一致，`statistics_recordings.html` LF sha16 `45e12bba44c7b328`。回滚至热修前恢复 `data/config-backups/web-ui-batch2-20261125-194649/statistics_recordings.html`。
- 设备探针 2 秒，慢请求路由 2054.7ms；线上留存未记录分段计时，I/O 压力存在，具体归因未证实。矩阵未重跑。

> **17:54 玩家构筑/胜率/换备中间数据上线（重启 `ygo-qq` 一次）**。新增 `bot/qq_profile_cache.py`、`tools/precompute_qq_profiles.py`、`ygobot-qq-profile-refresh.timer`（每 15 分钟，只补构筑，活跃玩家）、`ygobot-qq-profile-daily.timer`（每日 03:20，胜率/换备 24h）；`bot/service.py` 构筑优先读盘、分享链接仍按当前用户实时生成，胜率/换备读盘，首次实时后写回。**历史/当月历史按维护者要求不缓存，仍每次取萌卡 API**。首次构筑全量 100 人 2m55s（单玩家 1.5–10s，热后 1.5–3s），缓存 100 份 / 23 MB；胜率已手动预热 60/100、换备 92/100，余下 03:20 自动补。实测缓存构筑文字 0.03s、胜率 15.4→0.00s、换备 3.43→0.00s。修复 `latest_record` 从 `saved_at` 改为 `recorded_at`，避免每次下载录像都重算（验证 99/100 跳过）。QQ PID 200842→202203（18:05 去发布日期备注后再重启为 204507），NapCat 未动，8787/8788 均 200。SHA：`qq_profile_cache 9c5de100597201a7`、`service 50ce81dee237e702`、`precompute_qq_profiles ed498af4c2830e9f`；备份 `data/config-backups/qq-profile-cache-20261123/`（原 `service 44d4bd...`）。**待办**：胜率/换备全量预热（03:20 自动；当前手动跑第一段）、玩家 `历史` 仍 2.6s/次（接口约束）、未提交 git。回滚：停两个 profile timer、删 `data/cache/qq-profiles/`、恢复 service 备份并重启 QQ。
>
> **17:39 卡片详情/发布日期改为本地优先（重启 `ygo-qq` 一次）**。`bot/card_search.py`：`_detail` 先用合并索引（本地 `cards.json`）覆盖名称/别名/`text`；`_reply_detail` 先读 `data/cache/card-release-dates.json`（`_local_release_lines`），有本地首发日期就不抓单卡页，缺才回 `_page_release` 原路径。发布日期显示改为 `OCG/TCG/简中 <卡包名> (<日期>)`，**不再加“本地首发日期；再版见百鸽页”**（百鸽批量本身也只有首发）。实测青眼白龙 0.33 s、灰流丽 0.02 s，本地日期 3 条/卡；QQ PID 最终 204507，NapCat 未动，8787/8788 均 200。SHA：`card_search aa9033e212e37996`、`service 44d4bdb02887bedd`（含胜率“数据时间”标签）；备份 `data/config-backups/card-local-detail-20261123/`（含 `card_search.before-note-removal.py`）。回滚：恢复两文件并重启 QQ；不删 `cards.json`/`card-release-dates.json`。
>
> **玩家侧设计修正（未实施）**：`历史`/`当月历史` 走萌卡 API（`PlayerHistory.handle`），不是本地库；100 人每小时预计算 = 200+ 次外部请求/小时，不能照原计划做。改为：历史/当月**按需磁盘缓存 1 h**（不后台全量）、构筑本地增量 1 h（只算有新录像的活跃玩家）、胜率/换备 24 h、录像实时；`玩家` 预计 6–8 s。待确认后实施。
>
> **17:35 本地卡库改为每日增量同步百鸽（未重启任何服务）**。新增 `tools/refresh_card_library.py` + `ygobot-card-library-refresh.timer`（每日 04:32，`flock -w 120`、`MemoryMax=350M`）：先取 `cards.zip.md5`，与本地 `cards.md5` 相同就跳过 2.5 MB 卡库下载；变化时下载 `cards.zip`（内含 `cards.json`）、校验条数/字段后原子替换 `data/cache/cards.json`，旧版留 `cards.previous.json`；另取 `releaseDates.json`（约 3.1 MB）写 `card-release-dates.json`（旧版 `.previous`）。首次实跑：`cards.json` 14,445 条 / 13,899,519 B / md5 `ea787bc9...`（旧 14,423 条、11-16）；发布日期 14,445 条 / 3,147,907 B；12.1 s。二次 systemd 实跑只取 md5 + 日期，3.2 s。`cards.json` 由 `statistics_card_names.public_index` 按 mtime 自动重载，别名/详情/类型**无需重启**即生效；`releaseDates` 目前只落盘，尚未接入详情读取（下一轮改 `card_search` 后重启 QQ 才用本地日期）。磁盘增量约 17 MB（含 previous）；回滚：停 timer，用 `cards.previous.json` 覆盖 `cards.json`、删 `cards.md5`/`card-release-dates*.json`，无需重启。
>
> **16:45 QQ 卡片快照/胜率档案已上线（只重启 `ygo-qq` 一次）**。目标：`使用量`/`单卡流向`/`单卡胜率`/`卡片` 不再每次现场扫前百人口。新增 `bot/qq_card_cache.py`：前百人口 + 选中场次构筑卡量（canonical 合并异画）+ 卡名映射，任意卡毫秒级算使用量/流向；胜率按卡落盘，命中 24h 内档案直接出文字。新增 `tools/precompute_qq_card.py` 与两个 timer：快照每 10 分钟检查（年龄<50min 且名册未变则跳过，名册变或过期才重建，6–18 秒）；胜率每日 05:07（`flock` 单槽、`--max-seconds 3300`）。`bot/service.py` 加锁外快路径（`card_usage`/`card_flow`/`card_winrate`），`卡片` 内使用量/流向也优先读快照；未命中回原实时路径，不清空、不 503。
> 验证：生产同库固定 `now` 对照 4 张卡（灰流丽/增殖的G/黑魔导/神碑之泉）使用量+流向逐字段一致；快照 188,114 B / 20,899 视角 / 260 构筑 / 约 1,100 别名（systemd 实跑 7.45s）；生产 handler 实测 灰流丽 usage 2.57s、flow 1.05s，黑魔导 0.53s/0.11s，定时器重建后 灰流丽 1.44s/0.56s；单卡胜率档案每张约 1.4–1.6 KB（`14558127` 生成 62s）；手动预热 16 张（+ `14558127` 共 17 张），单张命中 0.88s。QQ 重启 PID 6845→183729，NapCat 未动，8787/8788 均 200，QQ online；快照由 `ygo` 写入，胜率目录已 chown。
> 版本：`bot/qq_card_cache.py 6cfa1940f50a8cb9`、`bot/service.py 0ac70d545659e6a1`、`tools/precompute_qq_card.py 82c9ab8bbf745884`；备份 `data/config-backups/qq-card-cache-20261123/`（原 `service.py bf97916c448efdc7`）。
> **未做/待办**：胜率全量前 50 预热留给 05:07（本轮已手动预热 17/50，当前缓存目录 18 个文件；余 33 张仍走实时，无回归）；`service.py` 的“数据时间”标签小改在本地 `44db...` 未部署（等下次自然重启并入）；网页侧未接入、前 50 图未预渲染。全量预热会持 `batch.lock` 约 50min（05:07 凌晨，eligible/roster 会跳过数轮，06:01 后恢复）。
> 回滚：停 `ygobot-qq-card-snapshot.timer`、`ygobot-qq-card-winrate.timer`；删 `data/cache/qq-card-snapshot.json.gz` 与 `data/cache/qq-card-winrate/`；恢复备份 `service.py`；重启 `ygo-qq`。不动数据库、采集、NapCat。
>
> **23:48 网页移除“榜单 vXXXX”版本号（静态文件，未重启）**。构筑页（`statistics_build.js`）、卡片指标（`statistics_card_metrics.js`）、卡表、投入、矩阵、待核对页不再输出 `roster.version`；「过期名单」提示保留。两个 JS 的引用版本串改为 `?v=20261123noversion`，避免浏览器继续用缓存旧脚本。备份 `data/config-backups/noversion-20261122-234803/`。验证：构筑/矩阵/卡表页 200 且无「榜单+数字」（矩阵仅剩「榜单玩家视角，默认前200」的范围说明），两个 JS 资源 200 且 `roster.version` 出现 0 次；8787/8788 health 200。提交 `70558ef` 已推送 master。QQ 消息本来就没有该版本号，未动。

> **23:45 四个页面刷新脚本版本统一到 `progress5`（静态文件，未重启）**。`bot/statistics_portal.html`（首页/饼图）、`statistics_matrix.html`、`statistics_cards_extra.html`、`statistics_recordings.html` 原先分别引用 `statistics_refresh.js?v=20261105/20261106`，而构筑页已是 `?v=20261122progress5`；旧版本号会让浏览器继续用缓存里的旧脚本（没有 `resource_busy` 重试与进度条）。只改版本串：portal `a1414520`→`de65540a`，matrix `c6e6a411`，cards-extra `b4b2a462`，recordings `11f48f72`。验证：`/statistics`、`/statistics/matrix`、`/statistics/cards-extra`、`/statistics/recordings` 均 200 且引用 `progress5`；8787/8788 health 200。备份 `data/config-backups/pie-version-20261122-234013/`（portal）与 `page-version-20261122-234440/`（三页）；提交 `4c29ed1`、`c0c0630` 已推送 master。
> **QQ 侧核对**：QQ 代码里没有 `?v=` 版本串；饼图消息只有「有档案 X/Y 人，已识别 N 类」，构筑消息有「观测小局：时间」，没有可对齐的“版本”字段。QQ 发出的链接指向同一套 `/stats/<token>/statistics/...` 页面，已随本次更新到 `progress5`。**复核**：用 `statistics_proxy._rewrite` 模拟令牌改写，五个引用 `statistics_refresh.js` 的页面（portal、cards_report、matrix、cards_extra、recordings）改写后均为 `/stats/<token>/statistics/assets/statistics_refresh.js?v=20261122progress5`——网页端与 QQ 链接端一致。若要给 QQ 消息补数据时间/版本，需要改 `service.py` 并重启 `ygo-qq`（观察期内需维护者确认），本轮未动。

> **22:17 安卓录像 502 已修复：`ygo-replay-api` 被误停，已重新启用**。19:29 内存清理时按“今日 0 请求”停用了 `ygo-replay-api`，但安卓录像页（`/replay-api/matches?player=...`，okhttp）是按需调用；22:14–22:15 nginx 连续 `connect() failed (111: Connection refused)` → 502。已 `systemctl enable --now ygo-replay-api`：PID 35639、监听 127.0.0.1:8792、索引 16,728 场 / 12.6 s、`MemoryCurrent ~240MB`；补 `MemoryHigh=320M` drop-in（只回收、不设 Max，避免被 OOM 杀）。**实证修复**：安卓 22:18:10 `matches?player=葬夜` → **200 / 13,044 B / 5.2 s**，22:19:10 `download?id=41600` → 200；无令牌探测经 8787 返回 401（网关已通）。当前 available 543MB、swap 553MB，需盯余量。**不要再把它当“空闲服务”停用**；其余 20:10 停用的观测/OS 服务保持不变。

> **22:15 安卓端查构筑 503/504 修复（已上线并推送 `f76951b`）**。原因：`/statistics/api/build?player=` 冷启动走 `QueryRefresh` 单 worker，等 **4 秒**拿不到就回 `query_busy`；worker 被 50 秒的卡报占住时首查必失败（安卓 10 次 1 次成功，网关侧表现为 504）。改法：`bot/statistics_portal.py` 的 build 分支改为**请求线程内计算**（独立 `_build_lock`，最多等 30 s），算完写 `data/query-cache/build`（与 `precompute_query_cache` 同格式），后续同一玩家与网页构筑页直接读缓存；长尾仍按需计算，不改成拒绝。实测 12 个榜上玩家**全部 200**，0.0–4.9 s（多数 <0.5 s），构筑缓存 **47→54**；`build + build-detail` 合计 0.9 s（缓存命中）。**22:10:56 重启 ygo-web**（PID 33026，8787/8788 均 200，QQ/采集/nginx 未动）。回滚：`data/config-backups/build-fast-20261122-221042/`（原 `d5a8ea4b`）覆盖后重启 web。详见 `.tmp-ops/build-504-20261122/README.md`。

> **22:10 真正收尾：git master 已推送（`afb725e`），deck-options 预生成上线（未重启 web）**。
> ① **git**：用 21:55 的生产快照在干净 clone 上按主题提交并推送，`master 4edda0e → afb725e`（8 个提交）：`perf(snapshot)` 资格快照/卡报预计算、`perf(web)` 缓存/414/进度、`perf(pie)` 饼图成品、`perf(qq)` 系列/概览、`chore(ops)` 泄压/巡检、`chore(tools)` 补图/构筑预计算、`chore(systemd)` side-inference 每小时、`perf(web)` deck-options 预生成。提交前 `py_compile`/`node --check` 26 个文件全过，工作区干净；未提交 `data/`、备份、日志或临时产物。
> ② **deck-options**：新增 `tools/precompute_deck_options.py` `6f24e134` + `ygobot-deck-options-precompute.{service,timer}`（每 20 分钟 `:19/:39/:59`，共用 `batch.lock` 单槽，`MemoryHigh=300M/Max=400M`）。把页面默认范围 **100:all / 100:100 / 200:200** 的候选提前算好，写进网页本来就读取的 `query-cache/last-success/labels-*`；未预存的长尾范围仍走原按需计算并落盘，**没有改成“缺失即拒绝”**。实测接口 **22 / 8 / 11 ms**（原冷启动 14.4 s，并让 card-report 排队 8.7 s）；预生成一轮 24 s（8.1/3.3/12.1 s）。**未重启 web、未改请求路径、未动 portal**。
> ③ 现存：页面级 503 只剩 card-report 冷查询的 `query_busy`（前端已重试并显示进度条）；deck-options 不再占用 worker，因此不再把 card-report 排到 8.7 s。计时器下次 `22:19`，与卡报 `22:08`、饼图 `22:38`、资格 `:03/:13/...` 错开，撞上 `batch.lock` 会跳过本轮。
> ④ **22:05 按维护者要求重启 `ygo-web`**（PID 24124→30786，8787/8788 均 200，QQ/采集/nginx 未动）。冷进程实测：deck-options 100:all **14.7 ms**、100:100 **6.4 ms**、200:200 **8.4 ms**（均读磁盘预生成缓存）；默认卡报 100:all **7.8 ms / `X-Statistics-State: precomputed`**。非默认查询（缺少 phase 等参数）仍会走按需计算并落盘，首次可能 503 后由前端重试。

> **22:00 今日收尾：服务正常，I/O 与等待体验改动全部在线**。最终状态：`ygo-web/ygo-qq/ygo-collector/nginx` active，8787/8788 均 200；`io some avg10 0.18 / avg300 4.87`、available **765 MB**、swap 425 MB；100:all 快照 **21:43**（20,351 视角 / 21.4 s），前 200 内战快照 **21:53**（7,854 视角 / 48.5 s，unit `ygobot-eligible-civil200`；`civil200` 只作文件名/unit 内部标识，文档统一叫“前 200 内战快照”），卡报 20:28、饼图 21:30、名册 21:46，均在有效期内；21:43 的 gate 内构建正常，单槽未饿死快照。
> 今日改动：单槽 gate（4 个 unit 的 `60-batch-gate.conf`，备份 `batch-gate-20261122-213005`）、进度服务端估算 + progress5（21:35 重启 web，PID 24124，备份 `estimate-20261122-213456` / `progress5-20261122-213530`）、side-inference 每小时 :12（备份 `side-cadence-20261122-202459`），以及 20:15 条目的守卫/节奏/内存上限。
> 清理：89 MB `side-inference.tmp`、1.6 MB `eligible-views-civil200.batch.*`、无引用的 `tools/probe_snap_tmp.py` 已移到 `data/config-backups/wrapup-20261122-215442/`（移动前确认无引用、无进程句柄）；磁盘 22G/40G。
> 已知未解：页面级 `/stats/<token>` 在 `deck-options`（约 14 s）计算期间偶发 503（21:27 4 次），属现有单任务排队设计，前端不会自恢复；下一步是把 `deck-options` 搬进中间数据（aux 候选已验证，需重启一次 web），维护者暂缓。**git master 仍未同步**：本环境无 GitHub 凭据（`SEC_E_NO_CREDENTIALS`，无 gh/token/SSH key）；同步清单、提交主题与流程见 `.tmp-ops/git-sync-20261122/README.md`，`sync_snapshot.sh` 可在生产侧一键打包待同步文件。

> **21:40 三项收尾：单槽 gate 上线、进度估算服务端化（已重启 web）、git 同步未完成（凭据 + 并行改动）**。
> ① **单槽**：用 `flock` 把 4 个后台重活包成同一把锁（`data/cache/batch.lock`，`-n -E 0` 抢不到就跳过本轮、保留旧产物）：`ygobot-eligible-snapshot`、`ygobot-card-report-precompute`、`ygobot-deck-pie-precompute`、`side-inference`；**roster 故意不包**（读者 TTL 只有 15 分钟，跳过一轮会让网页回退现场重算）。drop-in `60-batch-gate.conf`，原 unit 未改。验证：外部持锁时启动饼图 **0.03 s 退出、无日志、mtime 不变**；释放后正常构建 5.5 s。备份 `data/config-backups/batch-gate-20261122-213005/`。注意：手动 `systemctl start` 撞锁会**静默跳过**（exit 0），排查先看是否有人持锁。
> ② **服务端进度**：`bot/statistics_refresh.py` `29359c0a`→`5cebd698`，503 的 `query_busy`/`resource_busy` 现在带 `estimate_ms`（同 key 上轮耗时，夹在 15–600 s）和 `queue_position`；`statistics_refresh.js` `97ce8fa8`→`2923168d` 优先用服务端估算，并在前面有任务时显示「还有 N 个任务」；`statistics_cards_report.html` `1148c8bf`→`be5ee3b1`（`?v=20261122progress5`）。离线 `test_estimate.py` 通过（默认 75/45/30 s、队列位置、上轮耗时）。**21:35 重启 ygo-web**（PID 19147→24124，8787/8788 均 200，QQ/采集/nginx 未动；模块 mtime 21:34:59 早于进程启动 21:35:13）。备份 `data/config-backups/estimate-20261122-213456/`、`progress5-20261122-213530/`。
> ③ **git 同步：未完成**。本环境没有 GitHub 凭据（`git ls-remote` 报 `SEC_E_NO_CREDENTIALS`，无 gh/ token / SSH key），且 `D:\pythons\qq-replay-bot` 有 **81 个**其他会话的未提交改动；同时另一对话 21:09–21:22 仍在改 `eligible_snapshot.py`/`precompute_eligible.py` 并新增 `ygobot-eligible-civil200.{service,timer}`（每 20 分钟 :07/:22/:37/:52，单轮 41 s / 16.7 s CPU，不在本 gate 内，与 eligible 共用 `eligible-snapshot.lock` 自身串行）。此时打包会截到移动目标。建议等双方收尾后，用有凭据的机器按「拉生产文件 → LF 归一 → 按主题逐个提交 master」一次完成；生产文件清单与哈希可由 `sha256sum` 现取。
> ④ 观察：22:08 卡报、22:12 side-inference、22:38 饼图；eligible 现为 :03/:13/:23/:33/:43/:53，side 在 :12–:15 持锁时 :13 那一轮会跳过（下一轮 :23，年龄 20 min < FRESH_AGE 25 min，仍命中）。**21:43 实测 gate 内正常构建**：`built views=20,351 seconds=21.4`、`ok bytes=4,300,800`，PSI 1.34；说明单槽没有饿死 100:all 快照。任一环节压力异常先停 gate 内任务，不改业务代码。

> **20:47 卡片统计等待体验：`resource_busy` 不再当失败 + 网页进度条（哈希已被 21:40 条更新为 progress5）**。用户反馈正常查询会弹「当前资源紧张，统计暂不可用；请稍后重试。」——该文案来自 `statistics_refresh.js` 对 `503 code=resource_busy` 的终态处理（服务端 `statistics_card_report.py:229` 在快照不可用且 `available<200MB / PSI≥80 / load>4` 时抛 `ResourceBusy`）。已上线：① `bot/statistics_refresh.js` `d3b0fb50` → `97ce8fa8`：`resource_busy` 改为可重试（10 s 间隔，正好跨过服务端 30 s error 冷却），card-report 等待上限 180 s → 300 s，超时才给明确提示；② 新增进度条 `#statistics-progress`（`role=progressbar`，百分比 + 预计剩余秒数；超过估算时间后改为「95%，已等待 X 秒，即将完成」，不再报越来越大的 ETA；用户改条件/取消时自动隐藏）；③ `bot/statistics_cards_report.html` `4241cc4a` → `1148c8bf`，引用改为 `?v=20261122progress4` 破缓存。本地 4 用例 harness 全过（query_busy 重试、**resource_busy 重试后成功**、超时文案、civil 不重试）；线上 asset 200/9,291 B/sha16 `97ce8fa8`，页面引用新版本，8787/8788 health 均 200，web 未重启。备份 `data/config-backups/progress-20261122-204529/`（原版，回滚用）与 `progress2/3/4-20261122-*`（中间版）。回滚：还原两文件，无需重启，浏览器 Ctrl+F5。未做：服务端资源阈值未放宽（只把“失败”改成“排队”）；进度是客户端估算，未加服务端 `estimate_ms`；App/QQ 未改；未同步 git master。详见 `.tmp-ops/query-progress-20261122/README.md`。

> **20:31 I/O 收尾：side-inference 由 20 分钟降到 60 分钟（另一对话未动的最后一个高占空比扫描）**。实测重启后 `side-inference` 单轮 **185 s / 181 s 连续两轮**（CPU 81 s、峰值 177 MB）——`--max-seconds 180` 每轮都跑满，加上 20:20 的 timer 在上一轮未结束时排队，20:17–20:23 实际接近满负荷，是剩余后台 I/O 里最大的一项（约 15–30% 占空比）。已改为 **每小时 :12 一轮**、`OnBootSec=45min`，错开卡报 :08/名册 :06/:16/饼图 :38/资格 :04/:24/:44。只改 `/etc/systemd/system/side-inference.timer`（`2cb6701e`），未动另一对话 20:10–20:28 写的任何文件；备份 `data/config-backups/side-cadence-20261122-202459/`（原件 `10ca426a`，11-17 版）。验证：20:20 之后再无 :40 触发，下次 20:52，此后 21:12/22:12…；8787/8788 均 200；20:27 卡报轮 100-all 38.8 s + 100-100 11.0 s，200-200/matrix 按 age 跳过。回滚：恢复备份 → `daemon-reload` → `restart side-inference.timer`。
> **I/O 基线（采样器每分钟一行，`data/logs/memory-samples/`）**：重启前 1,144 个样本 `io full avg10` p50 **34.7** / p90 **64.3** / 58.9% 的分钟 ≥30；重启后 15 个样本 p50 **17.2** / p90 **25.2** / 仅 6.7% ≥30。降频后需 2–3 天确认 p90 是否落到 15 以下；采样器已含 `io_psi_full_avg10`、available、swap、各 cgroup pgmajfault/pgscan_direct，无需另加探针。未同步 git master（本地工作树仍是 11-11 旧版，与另一对话同一待办）。

> **20:15 内存/IO 止血已部署（本轮含一次生产事故）**。19:41 我在生产机跑分 scope 卡报重建（200:200+matrix，当时 available 仅 290MB），把整机拖进 fork 堵死：SSH banner 超时、公网 HTTP 超时，20:09 由维护者在阿里云控制台重启恢复。教训：全量生成必须离线，或至少限内存 + 忙时跳过 + 一次一个成品。重启后 available 958MB、swap 203MB、8787/8788 双 200、三服务 active。
> 已部署（重启后）：① `bot/statistics_portal.py` `d5a8ea4b`：矩阵成品可接受年龄 1800→28800s；`/statistics/api/deck-pie.png` 加成品快路径（`statistics_pie_image.serve_latest` `2d7cf20a`），实测 **0.010s / 835KB**，此前每次现场渲染 2–17s。② 卡报 timer 改 2 小时 `cf152509`，service 改 4 个 `--only` 独立进程 `ae07f6eb`（每 scope 一个进程，内存彻底归还）+ drop-in `MemoryHigh=280M/MemoryMax=384M`。③ 新增 `tools/precompute_deck_pie.py` `a4f65154` 与 `ygobot-deck-pie-precompute.timer` `eee7053d`（每 2 小时 :25），饼图/图例/元数据落盘 `data/cache/deck-pie/`。④ eligible/roster/side-inference drop-in 分别 260/320M、260/320M、300/360M。⑤ 重启前已停的 replay_api、观测服务、multipathd、ModemManager、udisks2、tuned、fwupd 保持停用。
> 守卫死锁修复（重启前部署，保持）：`precompute_eligible.py` `2b584310`、`precompute_card_report.py` `88b4896a`——快照/成品已过期时改用请求端阈值（200MB/PSI80/load4.0）重建，构建中 I/O 只兜 95/load8（原 50/3.5 会被构建自身尖峰杀掉，11-22 连续 12 轮 0 成功）；`memory_relief.py` `98af521c` 不再重启 ygo-web，改为写 `/run/ygobot-batch-pause`（240/310）。
> 实测：四个卡报成品 20:12–20:14 全部重建（100-all 32,293B / 100-100 28,114B / 200-200 28,300B / matrix 654,132B），总耗时 2m05s，期间 available 925MB、io PSI 未升高；饼图 20:11 重建 835,441B/17.5s。
> 回滚：`data/config-backups/postreboot-20261122-201004/`（两个 timer、卡报 service、三个 service 原件、portal 原件）、`data/config-backups/pie-<ts>/`（pie 模块 + portal）、`data/config-backups/mem-io-20261122-191645/`（三个 tools 原件）；停新 timer `systemctl disable --now ygobot-deck-pie-precompute.timer`；portal 还原后重启 ygo-web。
> 20:22 QQ 已按维护者指令重启（NapCat 容器未动）：`statistics_pie_image.py` `4a0baf56` 把饼图/图例复用窗口 600s→10800s（与 2 小时刷新配套），重启后 3 秒连上（“NapCat 接口已连接，正在接收 QQ 事件”），新 PID 6845，常驻 20.6MB / swap 0，名单刷新到 v18952（20:20）。未做：zram 重启后未自动回来（原为手工配置），现仅 2GB swapfile，观察 2–3 天再定；本次改动未同步 git master（本地工作树仍是 11-11 旧版，需单独同步）。

> **21:36 新增规则：访问过的筛选结果必须落盘复用（维护者确认）**。已写入 `AGENTS.md §3.3.1`：首次访问同条件可以计算一次并写入 `data/query-cache/`（`last-success/`、`build/` 等），之后直接读缓存；**不得**把请求路径改成“缺失即 503、既不计算也不落盘”。后台预计算与按需落盘两条都保留（前者预热高频、后者覆盖长尾）。随之约束 `web-aux-offload` 候选（deck-options）上线时必须保留“首次访问计算并落盘”，不能照候选原样切成纯只读。现场核对：`last-success/` 21:27 仍有新写入，`build/` 今晚 8→47 份，机制正常。

> **21:15 前 200 内战快照自动化并接入读取端（已上线）**。命名统一：**前 200 内战快照**（本局双方都在前 200 名次范围内）；文件和 unit 名沿用 `civil200` 只作内部标识，不是另一套需求。上一轮 `civil200` 候选线（3,050 视角 / 1,525 局）是更保守的成员确认规则做的 A/B 实验，**未采用**。实现：`bot/eligible_snapshot.py` `8ff6697b`：新增 `CIVIL_FILE_NAME`，`path/status/age_seconds/publish` 支持文件名参数，`_load` 在内战请求时先读 200 独立快照、不兼容再回退 100:all（原派生逻辑未改）；`tools/precompute_eligible.py` `99ca1185` 增 `--target`。新增 `ygobot-eligible-civil200.service/.timer`（:07/:22/:37/:52，15 分钟，`MemoryHigh=260M/MemoryMax=320M`），产物 `data/cache/eligible-views-civil200.sqlite3`，与 100:all 分开存放互不覆盖。首建 21:14 `views=7834 seconds=39.1`，诊断链：全部 20,833 → 名次范围内 7,977 → 去无 game_no 后 **7,834**，`missing_source_views=0`（即线上同一口径，非派生）；读取端探针：`200:200` → **命中独立快照**（`derived=False`，age=127s），`100:100` 仍按原路径回退（名册成员/修订漂移时命中失败，属既有安全规则）。同时把资格快照周期从 20 分钟调回 **10 分钟**（实测新建仅 10.8 秒；20 分钟会让快照在名册变更后的后半段失效）。备份 `data/config-backups/civil200-20261122-211247/`（两文件原件）；回滚：还原两文件 → `systemctl disable --now ygobot-eligible-civil200.timer` → 重启 ygo-web。

> **20:30 构筑预计算解除死锁并首跑成功（已上线）**。`tools/precompute_query_cache.py` `f42f9c0a`：守卫 PSI 40→80、available 400→250MB、load 2.5→4.0，并加 `/run/ygobot-batch-pause` 检查（原 11-21/11-22 两次 05:3x 均 `stop_guard available=328/347MB<400MB`，`processed=0`；缓存停在 11-19 的 8 份，等于每次 `/statistics/api/build` 都现场全量算）。`query-precompute.service` 改 `--limit 20`、timer 由每日 05:30 改 `00/2:48` + `OnBootSec=30min`（原 `Persistent=true` 导致重启 timer 时补跑一轮，正好用作首跑验证）。实测 20:27:35–20:28:20 一轮：`ok=20 busy=2 failed=0 processed=20`，缓存 **8→27**，available 565→762MB，io PSI ~21%，8788 健康 200。回滚：`data/config-backups/query-precompute-20261122-202728/`（unit+timer）、`data/config-backups/precompute_query_cache.py.before-guard`；`systemctl disable --now query-precompute.timer` 即回到每日 05:30。

> **18:48 前百构筑单人小批仍无窗口；门禁从 load 转为 available**。18:47 实测 memory PSI some avg10 **15.20**、available **287MB**、IO some 77.31；web RSS 213MB、collector 140MB、QQ renderer 266MB。现有 query-precompute 守卫要求 available≥400MB，单人 liberal 的 query-cache 仍未生成，App 首次点击未验证；未改生产构筑代码、未装构筑 timer、未重启。内战保持暂停、2,920 行进度保留；100:all 未额外运行。

> **18:48 前百构筑 App query-cache 快路径：选人完成，小批被现有 load 门禁挡住**。按 App 已有 /statistics/api/build + data/query-cache/build 路径，选前 100 第 39 名 liberal（有效最新录像 1795318312，cache 不存在）。现有 query-precompute 守卫：memory PSI **33.88**（<40）、available **427MB**（>400），但 load1 **5.18 > 2.5**、IO some 92.83；守卫会拒绝，故未启动单人取数，未写 cache，未做 App 首击。第 3 名“混沌球体”17:44 /statistics/api/build 两次 **404** 已单列（非 503/504）；现网 query-cache 仍仅 8 份，query-precompute.timer 每日 05:31。正常业务 active；100:all 定时构建 18:44 skip_guard io_pressure 77（未加压）。内战保持暂停、2,920 行进度保留。下一步只差 load<2.5 的窗口。

> **18:50 前百构筑 P0：先验条件被 400MB 预计算门禁挡住，未启动小批**。实际失败样本：前 100 第 3 名「混沌球体」在 17:44 /statistics/api/build 两次 404（curl，登录不可用/无有效构筑），证明现网确有前 100 构筑查询失败；但未获得 503/504 的 App 原始请求。现有 data/query-cache/build 仅 **8** 份，query-precompute.timer 每日 05:31、limit 60、启动要求 available≥400MB；build-detail 仍在线计算。11-21 全榜候选实测 227s/peak 234MB/read 586MB；当前生产 available **336MB**，低于现有预计算门禁，单批小批也**未获得启动窗口**，故没有可靠的小批实测/落盘/App 首击链路结果，也未改生产构筑代码或重启。需要 ≥400MB 的低 IO 窗口（或明确接受更小的启动门槛）；其余自行推进。

> **18:45 内战首建已暂停；前百构筑 P0 仍被资源/现有缓存覆盖阻断**。已停止内战 supervisor 并还原 6 文件（e98fa097/aca1656f/a8635766/46b56d44/cbbc72d4/69335a01），无内战快照/timer，Web 未重启；2,920 行有效 identity 进度留在 cache。正常业务：ygo-web/采集/QQ active，8788/8787/8789 health 200，采集继续。P0 核对：App/门户构筑查询有两条链——/statistics/api/build 读 data/query-cache/build/*.json（现仅 **8** 份，query-precompute.timer 每日 05:31、limit 60、guard available≥400MB），uild-detail 仍在线计算；11-21 前百构筑预生成候选实测 99 有效/91 完整图、**227s/234MB peak/586MB read**，生产当前 available 约 336MB，守卫不放行；完整图/构筑详情尚未接入。**本轮未改生产构筑代码、未装构筑 timer、未重启**；需要低压力窗口或更小批的分批预生成方案，当前 P0 未完成。

> **18:10 加回 population_scope 后离线全量/分批精确一致；生产 context 续跑被“每次全量复核”卡住，未出快照**。离线 200:200 **3,050/1,525**、100 **1,896** 与全量逐字一致；准备到 800 行时守卫中止，名册变化后恢复：有效 context 800 保留（无归零），按新名册最终 **3,028/1,514** 与全量新名册逐字一致，100 派生 **1,874** 一致；事件日志有 paused_guard/progress_kept_roster_changed/progress_kept。生产 17:51 起在短窗口把 context 推到 **2,920 行**，但之后每次续跑都对 2,920 行逐条重算 fingerprint/closure，窗口内再次被 SQLite 中断，进度不再前进；**无快照、未切读取、未装 timer、未重启 Web**，已从 civil200-batch-window-20261122-173803 还原 6 文件并移除工具。有效 context/progress 仍留在 cache（未发布）。阻断是“恢复时全量复核”成本，不是名册口径或新资源。

> **17:30 续跑重构离线出现 200 覆盖回归，未部署**。按新要求实现 digest 稳定键/依赖指纹 context、按 staged digest 续跑、构建锁内 progress、发布前最新名册复核；离线干净夹具一次运行 **2,398 视角/1,450 配对**，全量 **3,050/1,525**；100 派生仍 1,896 逐行一致，缺的 652 集中在 200 的 101–200 侧。根因尚未定位（不是此前时钟问题；全量 context 旧版仍可 3,050）。**未发布、未切读取、未装 timer、未重启 Web**；生产仍原文件，网页冷查询修复保留。下一步需定位 staged/最终 filter 的 101–200 差异后再上线。

> **16:56 context 分批已在离线跑通，但生产多窗口进度被名册变化重置，未出快照**。离线：context 分小批保存/续跑，paused_guard io_pressure 99 时 context 2,300 行、目标不存在；续跑后 3,050/1,525 与全量逐字一致，200/100 报表/分母一致；事件日志含阶段/原因/IO/mem/load/RSS/read_bytes/progress。生产 16:38–16:55 在短窗口内多次启动：context 曾推进到 2,060/1,880，随后因 civil100_members/civil200_members 名册变化被工具按兼容性丢弃（回到 1,000/0），17:55 窗口在首 context 批前被守卫跳过并还原。多窗口无法在一个名册周期内完成 context+chunks，故**无完整快照、未切读取、未装 timer、未重启 Web**；已从 civil200-batch-window-20261122-163600 还原 6 文件并移除 batched/context 工具。阻断是名册变化与短窗口，不是统计逻辑；需要更长连续安静窗口，或明确接受“冻结构建时名册”的快照语义（当前读取端会按名册判不兼容，不能直接用）。

> **16:26 低 IO 窗口启动后仍被守卫中止：生产保持原样，本轮结束**。16:24:02/16:24:34 连续两次满足 IO 39.98/40.45、available 319/340、load 2.38/2.91，安装分批文件后 16:24:36 启动首建；context/identity 准备阶段（sqlite3 行迭代）被守卫中断，**未进入任何 chunk、无 progress、无快照**。/usr/bin/time -v：wall 13.98s、max RSS **97,304 KB（95.0MB）**、File system inputs **154,728 个 512B 块（约 79.2MB）**；退出 1。已按窗口备份还原 6 文件（e98fa097/aca1656f/a8635766/46b56d44/cbbc72d4/69335a01），移除 batched 工具，未切读取、未装 timer、未重启 Web。离线补测：已有 progress **516 行**时中止、目标不存在；续跑后 3,050/1,525 与全量逐字一致，200/100 报表/分母一致，无漏算/重算/半成品。阻断是 context 准备仍读约 79MB/95MB 并自推 IO；需要更长安静窗口，或把 identity/context 预计算也分批/持久化；无需先加内存。网页冷查询修复仍在线上。

> **15:58 统一离线时钟后全量/分批完全一致；生产首建被 IO 守卫拦住，未切换**。按最新范围只做 200:200/100:100。干净双夹具统一 
ow/系统时钟、名次缓存、etch_profile 禁网、check_files=False：分批 **3,050 视角/1,525 配对**，与全量原始 rows/opponents/meta 逐字一致；200:200 报表 selected **2,858**/base 2,854，100:100 **1,738**/1,896，逐行一致；中止后续跑恢复 3,050/1,525。15:56 安装分批文件后首次生产构建 **skip_guard io_pressure 83**（start IO some 82.86，mem305，load2.53），无 progress、无快照；为不把未验证内战读路径留在线上，已从备份 civil200-batch-20261122-155617 还原 6 文件并移除 batched 工具，未切读取、未装 timer、未重启 Web。网页冷查询修复仍在线；100:all/all:all 不再处理。下一步只缺一个安静 IO 窗口；现有守卫下无窗口，需授权窗口或调整 IO 守卫。

> **15:50 内战分批：改为全局一次排名过滤后仍 2,626/3,050，未发布**。按 session 分组 staged **15,422** 行（重复观察者），去重后仍 15,422；把 ilter_rows 从每批移到最终一次，结果 **2,626 视角/1,313 配对**，全量 **3,050/1,525**；差异第一处落在最终 ilter_rows 的候选/重复观察者上下文，尚未修到与全量一致。未安装、未切读取、未装 timer；生产内战仍原文件。100:all 与本轮新增范围无关，已记录 192s 为范围外已知慢查询；网页冷查询修复保留。

> **15:45 100:all 长筛选按 refresh_id 对齐：10 次 POST 同一任务，worker 172.1s，页面 192s 仍未取到结果**。页面 10 次 POST 都是同一 8,124 字符查询；唯一 worker 
efresh_id bfda27b083d74b91bb13bcd2dccf14d0，elapsed_ms=172112、queue_wait_ms=1.5、eligible_sql_ms=49059、card_report_select_ms=162646、结果 200。页面到 192s 仍显示“已等待 168 秒，最长 180 秒”、0 行，未手动重载，harness 到上限结束；worker 结果已缓存但页面未取到。15:43 尝试刷新 100:all 快照被 **skip_guard memory_low 249MB**（IO some 77）拦截；现有快照 uilt_at 14:44 / 20,405 视角 因前 100 名册已变化而不兼容，长查询继续走 172s 全量。**100:all 实际少等未完成**；网页自动等待保留。内战分批补全量 identity context 后仍 2,612/3,050，未发布。当前线上仍只有网页冷查询修复；内战无快照/timer。

> **15:50 发布后真实长筛选：192s 仍未出表，线上长筛选验收未确认**。网页修复已上线；用同一条 8,124 字符（80+80 卡组）真实页面、一次导航、无手动重载：10 次 POST、每次 body 8,124；到 192s 页面仍显示“统计任务已受理，正在计算（已等待 168 秒，最长 180 秒）”，0 行，未出现报表；CDP 轮询到 harness 上限后结束。生产 worker 记录仍是 80.9–164.7s 全量；这次请求未在 192s 内完成，故“一次提交出表”只有离线证据，线上标**未确认**。100:all 冷查询仍走全量，未有好转。内战分批补全量 identity context 后仍 2,612/3,050，未发布；当前线上仍只有网页冷查询修复。

> **15:40 内战低读量分批构建：补全量 identity context 后仍 2,612/3,050，未发布**。按授权尝试“按 session/replay 分批 + staging/progress 续跑 + 现有守卫”，只给 `eligible_views` 加可选 `digest_values`；11-02 夹具 200:200 全量 **3,050 视角/1,525 配对**，分批最好只有 **2,606/1,303**（按 session + 一级 `previous_game` 闭包），其余 2,148/2,360/2,346/2,418；缺行集中在 `deck_type/opponent_deck=None` 的 later games，identity/重复观察者上下文跨 chunk 未完整复现。**未达到“前 200 覆盖、派生前 100 分母、报表一致”门槛，故不发布**：未安装 batched 工具、未切读取、未装 timer、未动 Web/内战文件。原 v7 全量首建 14:18:46–14:19:33 仍 `abort_guard` 47s、无快照，之后未再试跑。当前线上只有网页冷查询修复（`statistics_refresh.js d3b0fb50` + HTML `4241cc4a`）；内战仍走全量，200/100 无快照，`100:all` 冷查询仍 80–164s（生产 13:24–13:31 worker 记录，快照名册不兼容），无可比线上提速。
>
> 详情与证据：`civil200-batch-20261122/README.md`（分批失败）、`civil200-v7-20261122/README.md`（v7 补丁/首建方案）。下一步若继续，需要把 identity/重复观察者上下文纳入持久索引，或按完整 identity 闭包分批；这比按 digest 切分更大，未在本轮实现。

> **15:30 内战低读量分批构建：离线覆盖对账未通过，未发布**。按授权尝试“按 session/replay 分批 + staging/progress 续跑 + 现有守卫”，只给 `eligible_views` 加可选 `digest_values`；11-02 夹具 200:200 全量 **3,050 视角/1,525 配对**，分批最好只有 **2,606/1,303**（按 session + 一级 `previous_game` 闭包），其余 2,148/2,360/2,346/2,418；缺行集中在 `deck_type/opponent_deck=None` 的 later games，identity/重复观察者上下文跨 chunk 未完整复现。**未达到“前 200 覆盖、派生前 100 分母、报表一致”门槛，故不发布**：未安装 batched 工具、未切读取、未装 timer、未动 Web/内战文件。原 v7 全量首建 14:18:46–14:19:33 仍 `abort_guard` 47s、无快照，之后未再试跑。当前线上只有网页冷查询修复（`statistics_refresh.js d3b0fb50` + HTML `4241cc4a`）；内战仍走全量，200/100 无快照，`100:all` 冷查询仍 80–164s（生产 13:24–13:31 worker 记录，快照名册不兼容），无可比线上提速。
>
> 详情与证据：`civil200-batch-20261122/README.md`（分批失败）、`civil200-v7-20261122/README.md`（v7 补丁/首建方案）。下一步若继续，需要把 identity/重复观察者上下文纳入持久索引，或按完整 identity 闭包分批；这比按 digest 切分更大，未在本轮实现。

> **14:20 网页冷查询修复已上线；内战首建仍被守卫拦截**。14:16:56 仅重启 `ygo-web`（采集持续录制），备份 `data/config-backups/cold-query-20261122-20261122-141650`；安装 `statistics_refresh.js d3b0fb50` + `statistics_cards_report.html 4241cc4a`（引用 `?v=20261122cold`）；8788/8787/8789 health 均 200；真实页面 `100:all` 默认成品 99 行、200，新 asset 200；采集 active、waiting 6、failed 0，14:17/14:19 仍有新录像；QQ/采集/回放未重启。14:18:46–14:19:33 按现有守卫尝试内战首建（v7 四文件临时安装、ygo + `MemoryMax=500M`、无 `--force`），**`abort_guard` 47s，无 civil 快照落盘**；四文件已还原 `e98fa097/aca1656f/a8635766/69335a01`，**未切换内战读路径、未安装 timer、未再试**。网页修复独立保留；v7 补丁/首建方案仍在 `civil200-v7-20261122/`，等下一次安静窗口。证据 `workflow-results/card-query-20261122/post-deploy-web.json`。

> **14:20 离线修复与重出补丁（未部署）**。①冷查询：只改 `bot/statistics_refresh.js`（live `56ae8ee4` → 候选 `d3b0fb50`，补丁 `9006a79adfca213a`）；真实离线门户+浏览器提交 8,124 字符（80+80 卡组），100:all/100:100 均一次提交、`enqueued=1`、无需手动重载、约 4.0s 自动出表，payload 与参考一致（468/317、329/178）；超时 5.1s 出“统计等待超时…”notice，无“查询中”悬挂。**自动等待只解决显示，不减少计算**。②耗时：生产 13:24–13:31 的 card-report worker 记录 `queue_wait_ms` 0.2–2.5ms、`eligible_sql_ms` 12.5–23.1s、`card_report_select_ms` 66–148s、`elapsed_ms` 80.9–164.7s；慢在**全量资格 + 报表 select 聚合**，不是队列。100:all 快照 built_at 09:27、age 3.87h，12:59/13:01/13:13 前 100 刷新后名册不兼容，冷查询走全量；09:28 的 4.3s vs 31.9s 不能当现状。前 200/前 100 新快照未上线，线上耗时待验证；all:all 仍 20–31s、无成品，单列未解决。③内战 v7：按线上 `69335a01`（LF `8ab80060`）重出，候选 `eligible_snapshot a2e6c004` / `report 30e2064c` / `precompute e40fce32`（保留 08:56 `build_guard`/120MB）/ `js 01fdfd4e`；补丁 **`e199d8701665f7f6`**，26,463 B/530 行；工具路由/名册/WSL 锁（`wsl-lock-v7.json`）/HTTP 回归通过。首建仍受守卫：13:08:59 `abort_guard io_pressure 59`，13:14 100:all `skip_guard 87`；最低成本方案=安静窗口（无录制、低 IO、避开 100:all :04/:14）以 ygo + `MemoryMax=500M` 只跑一次，不用 `--force`、不放宽守卫、不反复试跑；若仍 abort 再评估两层构建。**生产未部署、未重启、未装 timer、未改 100:all timer、未跑全量探针/压测**；冷查询与 v7 的部署/首建/重启等明确授权。证据 `cold-query-20261122/`、`civil200-20261122/civil200-v7-20261122/`。

> **2026-11-22 复盘入库（文档更新）**。把真实页面首次冷查询、目标快照命中与测速对照、线上基线和实际发布文件摘要、首份快照与自动刷新验收、Web 重启与录制的授权边界补入 [教训库](docs/core/LESSONS.md)，并从 [部署手册](docs/core/DEPLOY.md) 接入。维护者已明确授权本次在持续录制时只重启 `ygo-web`，后台首建继续执行原有资源守卫。生产状态见下方本轮验收与部署记录。本次文档更新无生产改动或回滚项。

> **13:30 真实线上长筛选验收：414 消失，但冷查询首次 503 反复，网页报错验收未完成**。通过本机 SSH 隧道 + owner 入口，真实页面提交 8,124 字符（80 我方 + 80 对手卡组）：①100:all（threshold 3）冷查：第一次 **503 `query_busy`**；15s 后重载仍 **503 `query_busy`**，页面一直“查询中…”，无报表。②100:100（threshold 2）冷查：第一次 503 `query_busy`；重载后 **POST 8,124、200、69 行**，显示约 30.0s。③100:all 缓存后重载：200、91 行、显示 1.2ms。**没有 414；POST/8,124/80+80 完整**。按“正常使用反复 503 即未完成”，网页报错验收**未完成**；触发条件是冷查询 1s 内算不完（refresh wait=1s，前端对 `query_busy` 不自动重试）。查询耗时：**200/100 新快照未上线，无同口径线上样本，待验证**；离线候选 200 51.2 vs 391.5 ms、100 50.8 vs 230.4 ms 不能当线上结论。原慢路径：100:all 冷/宽筛选仍首次 503（缓存后 1.2 ms/91 行），all:all 无成品仍 20–31s；100:100 旧派生路径冷查约 30s（不是新快照结果）。定时刷新：100:all timer 13:14 `skip_guard io_pressure 87`；内战 timer 未安装；**无成功刷新，稳定性检查待验证**。只做真实页面查询，未跑全量探针/压测，未改生产。证据 `workflow-results/card-query-20261122/live-414-summary.json`、`live-414-100all.json`、`live-414-100100.json`。

> **13:18 轻量复核（未部署，生产原样）**：8787/8789/8788 `/health` 均 200（13:17 曾短暂 000，未重启任何服务后自行恢复）；`ygo-web/ygo-qq/ygo-collector/ygo-replay-api` 均 active。100:all 快照 **20,285 视角 / built_at 09:27 / age 3.87 h**（15:27 到期），默认成品 `card-report-100-all.json` 最后 12:34；内战 civil 快照不存在；`card-report-all-all.json` 不存在。最近 5,000 行 nginx 无 card-report、无 `self_range=all/opponent_range=all` 请求；QQ 60 分钟无新命令；采集 active=0 / waiting=5 / queue_overflow=0 / 失败=0，13:14–13:15 日志仍有进场/刷新。**自然流量样本不足，100:all、all:all、QQ、用户实际等待均标待验证**。回滚点：`data/config-backups/civil200-v6-20261122-130834`（4 文件已恢复，web 未重启）；内战 timer 未安装；补丁/service/timer 仅 `/tmp` 暂存。

> **第六轮收尾版部署：守卫连续拦截，暂停并保持生产原样（2026-11-22 13:17 CST）**。13:08:59 首建 `abort_guard io_pressure 59 scope=200:200`（无落盘）；13:14:08 100:all 定时构建 `skip_guard io_pressure 87`；13:11–13:16 观察窗 PSI 24–84、available 267–408，没有满足现有守卫的窗口。100:all 快照 built_at 09:27（约 3 h 50 m，15:27 到期）；civil 快照不存在。已恢复 `eligible_snapshot e98fa097`/`precompute 69335a01`，报告/JS 未动，**web、100:all timer、QQ、采集、回放均未重启或修改**；内战 timer 未安装。**timer 触发成功刷新与上线验收未达成，标待验证**；守卫生效，未用 `--force`。备份 `data/config-backups/civil200-v6-20261122-130834`；补丁/服务文件只在 `/tmp` 暂存。下一阶段需无录制、低 IO 的窗口重试首建；或先决策 A/B 守卫/容量方案。

> **第六轮收尾版部署尝试：首建被现有守卫中止，未切换（2026-11-22 13:09 CST）**。按授权把补丁应用到线上基线（`eligible_snapshot`/`report`/`js` 结果与候选一致；`precompute` 因保留线上 08:56 的 `build_guard` 修复，结果为 `e40fce325edfd289`，不是候选包内的 `edc63eb3`）；备份 `data/config-backups/civil200-v6-20261122-130834`，四个文件 `sha256sum -c` 通过。13:08:59 以 ygo 用户、`MemoryMax=500M`、现有守卫、无 `--force` 首建，结果为 `abort_guard io_pressure 59 scope=200:200`，未落盘；已恢复 `eligible_snapshot e98fa097`/`precompute 69335a01`，报告/JS 未动，**web、100:all timer、QQ、采集、回放均未重启或修改**。当前 100:all 快照 built_at 09:27（约 3 h 43 m），civil 快照不存在；继续等无录制、低 IO 窗口重试。若守卫继续拦截，timer 触发成功刷新与上线验收标待验证，守卫生效。

> **第六轮收尾版部署预检：暂停，未动生产（2026-11-22 13:05 CST）**。按授权核对线上四文件：`eligible_snapshot e98fa097`、`statistics_card_report aca1656f`（LF `577ee3ac`）、`statistics_cards_report.js a8635766` 与补丁基线一致；但 `tools/precompute_eligible.py` 线上为 `69335a01`（LF `8ab80060`），补丁基线是 `ff0dfc39`（LF `048f62bc`）。线上已含 2026-11-22 08:56 的 `build_guard`/`MEMORY_HARD_FLOOR_MB` 修复，补丁候选 `edc63eb3` 不含它；补丁 `d647bc1f` 虽可应用到线上基线，但 `precompute` 结果是 `e40fce325edfd289`（LF），不是验证过的 `edc63eb3`，因此暂停切换。另：13:04:30 available 379MB、IO PSI some avg10 35.77，但 13:04 的 100:all 定时构建刚 `abort_guard io_pressure 58`，12:42–13:03 仍有新录像/采集进场；现有守卫下首份构建不稳。**生产未写任何文件、未生成快照、未装 timer、未重启 web、未动 100:all timer**；QQ/采集/回放未重启。下一步二选一：A) 按线上 `69335a01` 重新生成补丁并重跑受影响验收（推荐）；B) 明确授权将当前补丁应用到线上基线、接受 `precompute` 结果 `e40fce32`，先离线验证该组合。部署/回滚继续等授权。

> **第六轮收尾（2026-11-22 12:55 CST）：三项补强、更新补丁，仍未部署**。①快照还新但 200 名册已变时，`precompute_eligible` 的 `skip_fresh` 现在做只读名册校验：`civil200_members` 与当前有效 200 名册不一致时打 `rebuild_roster_changed`、不跳过，继续走现有守卫尝试重建（实测名册改动后不再 skip、构建被守卫中止；恢复名册后正常 `skip_fresh`）。②快照 meta 记 `rank_unknown/rank_pending`，civil200 命中时写回 `rank_scope`：200 响应从 `complete=True/unknown=0` 变为与全量路径一致 `complete=False/unknown=2`，页面“名次未补齐”语义保留；200/100 HTTP 响应除 `data_quality` 外指纹与对照一致（`payload_diff=[]`）。③用本机 WSL Ubuntu 24.04 / Python 3.12.3 真实 `fcntl.flock` 争锁：持锁进程 + 实际 `precompute_eligible` → `already_running`，快照 sha `0dc1312038233a2f` 前后不变，`status` 读到 3,050 视角 / `rank_unknown=2`；替换 Windows msvcrt 替身证据。④HTTP 200 中位 51.2 vs 391.5 ms、100 50.8 vs 230.4 ms；并发 p50 47.4→48.1 ms（+1.5%）、p95 54.4→54.1 ms（噪声）；构建 0.57 s / 82.6 MB / 151.3 MB。⑤候选 LF sha16：`eligible_snapshot a2e6c004` / `card_report 30e2064c` / `precompute edc63eb3` / `js 01fdfd4e`；补丁 `d647bc1f`（530 行 / 26,463 B）；timer `5fbc2d32` / service `ac63ec57`。**未部署**；生产首份构建、timer 实跑、自然流量仍待授权/上线后验证。详见 `patchset/v6-tree/README.md`。

> **第六轮（接手第五轮候选）：前 200 内战快照离线修正与验收完成，候选待授权（2026-11-22 12:02 CST；哈希/并发/锁证据已被 12:55 收尾条更新）**。生产未动：未部署、未重启、未改生产定时器、未拉生产全量库、未跑生产全量探针。①四个阻断点已修：按页面真实参数（只发 `self_range`/`opponent_range`，前 100 内战也不带 `internal=1`）选路；200 构建改双边前 200（`internal_only=False`，不再要求对手在官方前 100）；兼容性检查构建时实际 200 名册（官方 100 ∪ 名次索引 1–200）；对手配对不再裁前 100，100 派生按实际对手 + 构建时前 100 名册判定。②11-02 副本（7,711 局）200 内战 **3,050 视角 / 1,525 局**（旧候选 2,398/1,450；+75 局是双方都在 101–200 的对局；新增 652 视角 = 既有对局补 502（493 局混合对局补齐另一侧 + 9 行补全）+ 75 局新对局各 2 视角），100 派生 **1,896/948** 不变。③真实门户 HTTP（同一副本/时点/筛选，排除成品与响应缓存）：200 对手卡组筛选快照 **54.6 ms** vs 线上基线全量 **425.6 ms**，100 **53.8 vs 241.6 ms**；局/视角/分母/卡片行完全一致；读字节 1.7/1.8 MB vs 62.8/34.7 MB；进程峰值 43/42 MB vs 96/69 MB。④缺失/过期连续两次 503 `civil_snapshot_unavailable`，门户入队 1 次、全量资格计算 0、构建启动 0；构建中止/锁竞争后旧快照 sha 不变且可读。⑤真实 Edge 提交 8,000 字符长筛选走 POST，服务端收到 80+80 个卡组参数并渲染报表；诊断缺值显示「—」、真实 0 保持 0 已用浏览器打桩验证。⑥交付 `patchset/v6-tree/`：4 文件补丁 `b9992fa8e0350af2`（459 行）、候选 `eligible_snapshot 16baf205` / `card_report 30e2064c` / `precompute d1ef6de5` / `js 01fdfd4e`、timer `5fbc2d32` / service `ac63ec57`。**未部署**；首份生产构建、生产 timer 实跑、自然流量收益与 6 h 过期风险待授权/上线后验证。详见 `patchset/v6-tree/README.md` 与 `patchset/v6-logs/`。

> **卡片统计目标校正（2026-11-22，维护者确认）**。主交付是提前生成、落盘并定时刷新「前 200 内战」中间数据。前 100 内战从同一份数据按现有口径筛出双方均在前 100 的对局后计算，离线核对对局、视角、分母和结果。`200:all` 是容量实验，旧前 100 快照是现有实现，均不代表主交付已完成。「全部 vs 全部」继续保留现有查询行为。年龄告警移出本轮；长筛选 414 单独复现，验证筛选完整提交并取得报表。按实际查询完整耗时、结果和后台对正常服务的影响验收。偏离原因和防复发规则见 [教训库](docs/core/LESSONS.md#交接时核对任务范围)。本次仅改文档，无生产变更或回滚项。

> **卡片统计收敛目标与 414 只读复核（2026-11-22 11:15 CST）**。本轮目标回到可复用中间数据、真实查询耗时和报错处理，年龄告警不作为交付项。用户截图显示卡报 GET 414。线上 JS SHA256 前 16 为 `a8635766396283cf`，查询串超过 6000 字符才走 POST；本次扫描近期 nginx 日志未找到对应卡报记录，截图请求是否使用该版本仍待复现。无生产变更或回滚项。

> **第六轮开工核对：第五轮候选有阻断性缺陷，禁止发布（2026-11-22 11:40 CST，未改生产；已被顶部 12:02 条取代）**。本轮额度在开工核对阶段即不足，未做实现与验收；只记录问题与下一步，**生产未动**。维护者指出的四个缺陷均成立：①页面只发 `self_range/opponent_range`，候选却以 `internal_only=True` 作为读内战快照的条件，而门户只有 `internal=1`（前 100 语义）；200 内战从页面到不了快照。②`internal_only=True` 会附加“对手在官方前 100”的 SQL 条件，双方都在 101–200 的对局被整体排除，现有 1,450 局/2,398 视角不代表 200 内战覆盖。③`_anchors()` 读官方前 100，200 快照的兼容性检查用错名册。④构建时对手配对被裁成前 100，200 对手卡组筛选会漏样本；100 派生也必须按构建时名册与实际对手判定，而不是复用 100 的裁剪结果。**结论：`candidate/civil200/` 仅作草稿，不得部署；其 1,450/2,398、948/1,896 只能作为旧探针条件下的历史数字，需在 11-02 副本上按“双边 200 名册 + 页面真实参数”重跑受影响范围。** 下一步顺序：先修取数口径（200 用双边 200 名册，不用 `internal_only` 的 100 条件）→ 修 `_anchors` 与对手配对 → 再补真实门户 HTTP 验收（含入队/全量/构建计数）→ 最后才谈发布。本轮无补丁、无定时器、无部署、无回滚项。
>
①100 派生现在返回 `derived=true`（补丁重生成：`eligible_snapshot 5048cea3`，`civil200.diff` 245 行/10,648 B）。②并发：前台带卡组筛选查询 alone p50 19.7 ms → 与后台 200 内战构建重叠 p50 23.9 ms（+21%），构建 241.8 ms、进程峰值 68.6 MB；后台构建与前 100 共用 `eligible-snapshot.lock`（Linux `flock`），中止/跳过时只在成功后 `publish`，旧快照保留。③**未完成**：真实门户 HTTP 入口两条内战查询与“缺快照不排全量”的门户级验证未做（只到报表函数层），因此**不满足发布条件，未部署、未加 timer、未重启**。④页面缺 `data_quality` 键时不得显示 0，需前端按“—”处理；本轮未改前端。覆盖对账沿用上一轮：200 迭代 1,450 局/2,398 视角、100 派生 948 局/1,896 视角，漏/多/重复均为 0。
>
授权范围为离线实现；离线验收**未全部通过**，故未发布、未加 timer、未重启。①独立文件 `eligible-views-civil200.sqlite3`，meta 记录构建时前 100/前 200 名册与 `built_at`；100:100 内战从同一份快照筛“双方都在前 100”的行并裁剪对手配对，不建第二套数据；名册变化分别用 `civil100_members`/`roster_members` 校验。②`precompute_eligible` 支持 `--scope 200:200 --internal` 输出到该文件，`skip_fresh` 读同一文件，与 100:all 共用 `eligible-snapshot.lock`，两个构建不会并行。③两个内战入口在无兼容快照时抛 `ResourceBusy('civil_snapshot_unavailable')`，不回退全量；100:all/all:all 不变。④离线（11-02 副本）：构建 0.25–0.32 s / 2,398 视角 / 1,450 局 / 336 KB；200 内战与全量路径逐字节一致（`db8f6d0b`）；100 派生 1,896 视角/948 局，业务计数一致，`data_quality` 少两个全量诊断键；缺失/过期/连续两次均明确失败。⑤**未验证**：真实门户 HTTP 入口、后台构建与前台查询并发、Linux unit 实跑。补丁 `candidate/civil200/civil200.diff`（250 行），合并后 `a597bc73 / e441914a / b2471923`，部署顺序与回滚见同目录 README。**部署待授权（且需先补齐上述三项验收）**；QQ/采集不重启。
>
> **第四轮离线验证：前 200 内战构建成本与 100 派生一致性（2026-11-22 11:25 CST，未部署）**。按维护者最新范围：主交付是前 200 内战中间数据；前 100 内战由同一份数据派生；`200:all` 只作容量参考；all:all 保留现状；年龄告警与 A/B 移出本轮。本轮只做离线验证，**未改生产文件、未加定时器、未重启**。①构建（11-02 副本，7,711 局，`population_scope('200','200')` + `internal_only`）：**0.32 s / 2,398 视角 / 1,450 局 / 1,450 组对手配对 / 峰值 62 MB / 读盘 93 MB / 文件 336 KB**。②200 内战查询：读快照与全量路径逐字节一致（同指纹 `db8f6d0b`，2,398 视角 / 1,450 局）。③100 派生：按构建时前 100 名册保留“双方都在前 100”的行，得 **1,896 视角 / 948 局 / 948 组配对 / 248 KB**，查询结果与旧 100:100 全量路径逐字节一致（同指纹 `5919903a`）；两路径离线耗时 213 vs 226 ms、176 vs 168 ms，说明离线热副本看不到收益，生产收益来自省 I/O（参考已记录 100:all 4.3 s vs 31.9 s，属外推）。④414：9,828 字符 GET 已过 nginx（应用 403，非 414），49,028 字符仍 414；线上 JS `>6000` 改 POST（`statistics_cards_report.js:723`），9 KB 表单 POST 到应用 403（非 413/415）；**带令牌的真实浏览器报表显示未验证**（无浏览器/令牌样本）。⑤落地差距：单快照文件名与 meta 仅记 200 名册，需第二文件+按 scope 选路、meta 记构建时前 100 成员、`precompute_eligible` scope 参数与独立 timer、门户只路由内战且缺失不排全量——本轮未写、未部署。详见 `workflow-results/card-query-20261122/readonly-check-1006.md` 第四轮；证据脚本 `.tmp-ops/card-query-20261121/offline200/civil200_probe.py`。
>
> **第三轮：补丁集重建 + C 的 ENOSPC + all:all 真实查询 + A/B 分开评估（2026-11-22 11:05 CST，离线，未部署）**。生产只读 `scp` 了两个源码文件对齐基线，未部署/未重启/未改定时器/未拉库/未跑探针；前 200 扩容继续暂停。①**旧 patchA/patchB 作废**：patchA 中文是乱码（diff 按 GBK 读 UTF-8），patchB 因 CRLF 退化成整文件 diff，且 A 的 precompute 基线是旧工作树（`8ab80060`，线上已 `69335a01`）。以线上四文件（`eligible_snapshot e98fa097`、`portal b6867075`、`js a8635766`、`precompute 69335a01`）为基线重做 LF 补丁：`01-expiry`（10 hunks/21,901 B）、`02-A`（4/2,943）、`03-B`（1/538，仅 `available_mb` 300→380）、`04-C`（1/1,047）。`git apply` 按 01→02→03→04 全过、结果与合并候选逐字节一致；expiry 与 A 在 `eligible_snapshot.py` 的交叉改动不冲突（合并后同时有 `_compatible/state` 与 `_service_io_pressure/GLOBAL_IO_MAX`）。合并候选：`eligible_snapshot 457de1c9`、`portal 299ecdfc`、`js c534557b`、`precompute 9d71acf7`。②**C 已实测**：模拟 `os.replace` 抛 ENOSPC，无 C 时旧版可读但残留 `eligible-views.sqlite3.tmp`；有 C 时旧快照 sha16 仍 `56821f0b84669f80`、`built_at` 仍可读、无残留，错误照常抛出。③**合并候选回归**（不是分支单独跑）：`test_expiry_gate` 7/7、`test_gate_flow` A–F 全 PASS、`test_guards` 9/9、`node --check`/`py_compile` 通过；`test_expiry_gate` 的 python 用例本机 3.12 下 `[3,12]` 反而匹配，复跑改用 `[9,9]` 副本。④**all:all 仍不算完成**：成品直返条件已含 `('all','all')` 且只在双方 all + 无筛选 + 默认参数 + 8 h 内 + 文件存在时命中，但线上**没有** `card-report-all-all.json`；自定义筛选走闸门→缓存→行数预算→`_all_range_limited_reply()`（**仍返回 None**）→503 + 上次数据时间，全程不引用 `_refresh/_cached_query_reply`（FakePortal 已验证）。离线真实查询（11-02 副本）：all:all 无筛选 2.19 s/228.8 MB/读 288.4 MB，加卡组「盈彩月夜」0.52 s/86.9 MB/读 158.4 MB——受限查询在预算内可行，但本轮未接线；无筛选线上 20–31 s 仍是已知限制。⑤**A**：合并候选前台查询与构建重叠 p50 128.1→209.1 ms（+63%）、p95 339→413 ms、读盘 340→464 MB（+36%）、进程峰值 81.8 MB；构建 513 ms/发布 73 ms。守卫单测覆盖服务级取最大、缺 cgroup 回退全局、全局 85→`io_global`、request 档仍按全局 psi 80、可用 110 MB→`memory_critical`。**`GLOBAL_IO_MAX=70` 把 refresh 档的整机门槛从 50 抬到 70**：全局 50–70 从“中止”变“放行”（正是构建自推区间，服务级 9.35/9.88 vs 全局 40–60），整机兜底还在但保护强度未验证；`os.nice(10)` 不是磁盘限速。中止成本按线上 52.6 s/425 MB、10–30 s 中止估每次白读 80–240 MB，今日 24 次。⑥**B**：沿用 73%/39%/29%（≥300/360/380）；同 591 采样复算为样本级 70/33/23、定时器分钟 81/34/24、整窗最小值 8/0/0，量级一致但整窗维持 380 的极少；240+120=360 MB 下 380 只剩约 20 MB 余量，且该常量同时是 `build_guard` 的外部增长上限，300→380 会放宽构建期保护 80 MB——B 不是纯预检对齐，需拆常量才能两全，本轮按要求保持一行并标注。⑦**年龄告警**：`built_at` 取快照数据时间；同状态 30 分钟去重、`expiring→expired` 为新事件、恢复发 `self_healed`；快照只读，只写状态与 `alert-events.jsonl`，不触发构建；独立测试 ALL PASS；**missing 分支静默**（只写状态不发事件）。接入为独立 unit+timer 每 10 分钟、不新增构建，**未安装**。回滚：还原四文件后重启 `ygo-web`；告警停 timer + 删 `data/cache/snapshot-age-alert.json`。详见 `workflow-results/card-query-20261122/readonly-check-1006.md` 第三轮与 `.tmp-ops/card-query-20261121/candidate/{patches,merged}/`。**下一步**：部署需单独授权；all:all 要么生成成品、要么实现真正的受限聚合；B 若要只动预检需先拆常量。
>
> **第二轮只读核对（2026-11-22 10:45 CST，未部署）**。三项结论：①**前 100 刷新失败的根因是守卫自我推穿，不是任务重叠**——今日 53 轮只成功 1 次；47 次失败里仅 8 次与其他任务重叠（2 次真重叠：roster 94s、card-summary-backfill 294s），24 次构建中止中 **21 次没有任何其他任务**；中止都发生在启动后 10–30s，构建自己把全局 io some 推过 50，另有 4 次是自身 240MB 峰值压穿 120MB 硬底线。预检 300MB 低于“峰值 240+底线 120”，所以“能启动”几乎等于“会中止”。可用内存 p50 330MB、p85 394MB；按 10 分钟轮次 ≥300 占 73%、≥380 占 29%——内存门槛只是噪声中位数，IO 才是真闸门。②**213s 锁等待完全可归因**：09:50:49–09:52:59 命令 A 持 QQ 进程内 `_statistics_queue_lock` 130.4s，09:52:59–09:54:55 命令 B 再持 115.9s，09:51:22 开始等的命令 C 在 09:54:55 拿到锁（97+116≈213s）；与卡报预计算/web 锁无关。web 侧同 key 复用 `pending` 不重复入队，前端 `resource_busy` 后不自动重试；QQ 无自动重试，用户重发即新排队。快照缺失/过期时请求线程 1s 内返回 503 `query_busy`，但 worker 仍会跑一次全量（可到 180s）——与“不得因快照缺失触发全量重算”仍有差距，候选做法待产品确认。③**前 200 单文件在当前预算内不可行**：本地副本只到 11-02（7,711 局），受控对照 100:all 5,991 视角 / 0.56s / 64.4MB / 读 125MB，200:all 7,413 / 0.78s / 88.2MB / 读 191MB（1.24× / 1.39× / 1.37× / 1.52×）；按 11.9KB/行外推线上 34,222 行 ≈ **407MB 峰值、880MB 读盘、5.3MB 文件、95–100s**，超“不得比 240MB 多太多”，380MB 预检也起不来 → 应拆批或独立 200 文件 + 单独窗口。tier100 一致：100 快照 5,991 行全在 200 内、逐字段 0 差异；发布失败旧版可读。**候选补丁（未部署）**：A `_service_io_pressure` 构建期只看 web/qq/collector 的 cgroup io.pressure（同一时刻 9.35/9.88 vs 全局 40–60）+ 发布失败清 `.tmp`；B `REFRESH_LIMITS.available_mb` 300→380（可单独取舍）；外加 `tools/snapshot_age_alert.py`（4h 临近/6h 过期，区分持续跳过与构建中止，已过 4 分支测试）。回滚：代码还原后重启 `ygo-web`；告警只停 timer + 删 `data/cache/snapshot-age-alert.json`。详见 `workflow-results/card-query-20261122/readonly-check-1006.md` 第二轮与 `.tmp-ops/card-query-20261121/candidate/`。
>
> **上一条：卡片统计 v3：跨修订复用已上线（2026-11-22 09:28 CST）**。修订号被证实是“新构筑首次命名”的计数器（3–6 分钟一局、约 34–40 次/小时），所以 v2 的“revision 必须完全相等”让快照白天必然失效。v3 改为只放行“新增对局能解释的变化”：`revision 增量 ≤ stat_builds 的 MAX(rowid) 增量`（改名不插行）、`stat_exclusions` 条数不变、前 100 **成员集合**不变、系列目录 revision/status 不变、年龄 ≤ 6 h。全部是单行/小表读取（热态 <2 ms）。v2 快照无这些锚点 → 按未命中处理，等刷新重建。**本轮上线 3 个文件**：`eligible_snapshot e98fa097`（VERSION=3）、`statistics_card_report aca1656f`（5 分钟以上命中标注“资格数据截至…”）、`statistics_cards_report.js a8635766`（`resource_busy` 不再自动重试）。首份 v3 快照 **09:27:56** 用生产 3.12 在独立路径 `data/cache-staging/` 构建（52.6 s、**20,285 视角**、**17,941 组对手配对**、meta `version=3 revision=559935 builds_rowid=57836 catalog=ready`），校验后原子替换，09:28 重启 `ygo-web`（health 200，QQ/采集/回放未动）。**离线场景矩阵**（同一副本 v2 vs v3）：正常新增 5 局 v2 回退 759 ms → v3 命中 349 ms；连续跳过刷新（70 分钟前 + 新增 3 局）v2 回退 737 ms → v3 命中 345 ms 并标注数据时间；重分类 v2/v3 都正确失效；删档与榜单成员变化 v2 原本**漏判**（命中），v3 才失效。结果一致性：默认 / 对手 8 行用例 / 100:100 派生 / 内战四组业务字段逐字节一致。**线上实测（09:28–09:30）**：按卡组筛选 227 样本 **快照 4.3 s vs 全量 31.9 s**（全量里 `eligible_sql 14.3 s` + 身份 10.2 s + 源校验 4.1 s）；先手筛选 9,615 样本 11.9–17.7 s；“全部卡 + 无筛选”20,242 样本 28–31 s —— 后两者瓶颈是事实读取（默认查询读约 **300 MB**）与逐卡聚合，与快照无关，本轮未改。**自然流量 01:03 起为零 → 已上线，用户实际等待时间待验证**（未用缓存命中替代）。回滚：`data/config-backups/snapshot-drift-v3-20261122-092503`（3 文件 + v2 快照 `3e186b72`）一起还原并重启 `ygo-web`；v2 代码读不了 v3 快照，两者必须同时回滚。详见 `.tmp-ops/card-query-20261121/PLAN.md` 第 9–14 节。
>
> **上一条（已被取代）：卡片统计 v2（2026-11-22 02:26 上线，09:00 复核）**。v2 文件 `eligible_snapshot e5ce2551`、`statistics_card_report 037166fe`、`statistics_report_intermediate c93d6201`、`statistics_refresh 29359c0a`、`precompute_eligible ff0dfc39`、`statistics_portal b6867075`、`statistics_cards_report.js d0520251`。构建中守卫已按“相对基线”修正（`precompute_eligible 69335a01`）：05:34:35 定时器自建成功（`views=20,019`、32.1 s、available 334 MB）。但命中条件要求 revision 完全相等，而白天 2 分钟一变 → 快照建好即失效，这是“白天慢”的结构性原因（v1 同一套判定）。当轮验收：自然流量零，用户等待时间待验证；`POST >32 KB` 返回 413 证明门户分支在线；默认 GET 410 是令牌轮换。
> **v2 上线时的明细（2026-11-22 02:26）**：7 个文件在线上：`eligible_snapshot e5ce2551`、`statistics_card_report 037166fe`、`statistics_report_intermediate c93d6201`、`statistics_refresh 29359c0a`、`precompute_eligible ff0dfc39`、`statistics_portal b6867075`（414 治本）、`statistics_cards_report.js d0520251`（>6000 字符改 POST）。v2 快照 `data/cache/eligible-views.sqlite3` 于 **02:26:15 发布**（sha16 `510ba564217f1783`、3,956,736 B、**19,585 视角**、**17,360 组对手配对**、meta `version=2 / python=[3,12] / scope=['100','all'] / revision=559669`）。按真实路径端到端复核：默认 `hit=True rows=19,585`、`100:100 derived=True rows=4,450`、内战 `rows=4,450`；`ygo-web` 02:26 起加载新代码，health 200，QQ/采集/回放 API/定时器均 active。**回滚**：`/opt/ygobot/data/config-backups/card-query-v2-20261122-001538`（5 文件 + v1 快照 `7bc73e7a`，`sha256sum -c` 全 OK）、门户与前端改动前副本在 `.tmp-ops/http-414-20261122/remote-check/`、nginx 备份 `data/config-backups/nginx-header-20261122-010247`。
>
> **必须知道的遗留问题（下一轮优先修）**：上一轮加的“构建中守卫”在构建期间拿**系统剩余内存**和 300 MB 比，而构建自身就要占约 240 MB，本机基线只有 400 MB 左右 → 指标被自己推穿，**01:54–02:22 共 12 次构建全部 `abort_guard`，定时刷新在这台机器上永远无法成功**。对比证据：v1 时代只在构建前检查（`skip_guard`），22:24 / 23:05 / 23:44 三次都成功（38.7 s / 77.5 s / 25.9 s，收尾可用内存 149–271 MB）。本轮首份 v2 快照是**一次受控手动构建**产出的：停 web、`systemd-run --scope -p MemoryMax=400M` 兜住 OOM、构建 115 s（日志见 `/tmp/build_v2_run.log`、`/tmp/manual_build.py`）。因此**快照不会自动续期**：25 min 后进入 stale（响应标注数据时间）、6 h 后（约 08:26）失效回全量路径。建议改法（需授权，属阈值变更）：构建中内存判定改为“相对基线”或绝对下限降到约 120 MB，IO/load 维持原值；或直接由 cgroup `MemoryMax` 承担 OOM 保护、去掉构建中内存检查。
>
> **本轮实测与验收**：①定时器 02:02–02:26 暂停以腾出独占窗口，02:26 恢复，02:26:35 那轮被 `skip_guard io_pressure 54` 跳过（快照未被覆盖，sha 前后一致）；②自然流量 01:03 之后无卡报请求，**已上线，用户实际等待时间待验证**（不做轻量缓存命中去替代）；③快速功能冒烟：`POST` 超 32 KB 返回 413 → 新门户分支确实在线上；默认 GET 走的旧令牌已轮换，返回 410“统计链接已过期”，需在 QQ 重发“统计”拿新链接后才能用浏览器复核；④过程中定位并排除两个误判：`ids backup`（阿里云整机备份，17 MB/s，跑了约 20 min）与 web 内置 `draw-analysis`（可用内存 300 MB 即恢复、250 MB 才暂停）是 IO/内存波动的主要外因。
>
> **卡片统计 v2 部署前状态（2026-11-22 01:35 CST，已被上条取代）**。5 个文件已上传并逐字节核验（`eligible_snapshot e5ce2551`、`statistics_card_report 037166fe`、`statistics_report_intermediate c93d6201`、`statistics_refresh 29359c0a`、`precompute_eligible ff0dfc39`），备份 `data/config-backups/card-query-v2-20261122-001538`（含 v1 快照 `7bc73e7a`）。**没有重启 ygo-web、没有切换快照**：v2 首份快照必须在生产用 3.12 生成（本地只有 3.13，marshal 不兼容；离线库只有 5,933 视角且缺回放文件，不能当生产快照）。00:19–01:34 共 10 次按现有守卫的尝试全部被拦（`skip_guard memory_low 227–283MB`、`abort_guard io_pressure 59–61` 或 `memory_low 297MB`），**一次都没发布**，线上 v1 原样。卡住的原因不是快照本身：v1 于 00:09 过期，旧代码 25 分钟硬过期，此后每个卡报请求都走全量路径，单次读盘约 50 MB/5 s，IO PSI 60–90、load 3–4，构建必然在 6–12 s 内被守卫中止——查询越慢→压力越大→越建不出来。定时器已恢复原节拍（每 10 分钟 :04/:14/:24/:34/:44/:54，01:28 触发的那次也是 `memory_low`）。**下一步只需一次安静窗口**：查询停 3–5 分钟后下一轮 timer 会用 30 s 左右建出 v2（日志 `ok scope=100:all views=≈20.7k`），随后 `scp` 门户与前端两个文件 + `systemctl restart ygo-web` 一次完成切换与 414 治本；回滚为还原 5 文件与 `eligible-views-v1.sqlite3` 再重启。

> **卡片统计 414：根因已定位，治标已生效，治本待同一次重启（2026-11-22 01:05 CST）**。现象：`/statistics/api/card-report` 返回 414，页面“查询失败”。根因：前端按选择逐项拼参数，卡组/对手各一个 `deck=`/`opponent=`（中文名 URL 编码后约 100–150 B），选 60 个对手时请求行 **8,189 B**，超过 nginx 默认 8 KB → 请求根本没到应用。已在 443 与 8787 两个 server 块加 `client_header_buffer_size 4k; large_client_header_buffers 4 32k;`（备份 `data/config-backups/nginx-header-20261122-010247`），`nginx -t` 通过、`systemctl reload nginx`，实测 9 KB/20 KB URI 已能到应用（返回参数校验 400，不再 414），`/health` 200。治本：查询串 >6,000 字符时前端改 POST（`bot/statistics_cards_report.js`），门户 `post()` 接受 `application/x-www-form-urlencoded`，按原路径走同一路由/请求锁/缓存（`bot/statistics_portal.py`，>32 KB 返回 413、非表单 415）。22 项既有回归全绿（含门户改动），分支单测覆盖转发/413/415/403。**两处都要随 ygo-web 重启才生效**：只发前端会让长查询 POST 打到旧门户得 403，所以与 v2 一起发。

> **卡片统计慢请求只读复核（2026-11-22 00:17 CST）**。线上仍为 v1，资格快照与卡报代码摘要前 16 分别为 `2966c1a41d5990fe`、`3a2a82968d622c2c`。00:13 完成的卡报后台任务计算 180.7 s、此前排队 120.2 s，选行 128.7 s。同 refresh_id 对应两次 Python-urllib 请求返回 503，未见浏览器端成功样本。默认 100:all 成品 23:53 更新。只读检查，无生产变更或回滚项。

> **卡片统计：自定义查询整链定向复用（2026-11-22 00:10 CST，离线完成，待授权部署）**。用同一份离线快照（5,933 视角）拆整条链：快照读入 / 筛选 / 对手配对 / 事实与构筑读取 / 聚合，单个用例独立进程记首次查询，同进程第二轮记连续查询。线上当前版本（`2966c1a4` + v1 快照）→ 本轮：默认 100:all opening **724 → 365 ms**，drawn 959 → **586**，100:100 732 → **149**，按卡组 82 → **57**，按对手 155 → **55**，时间窗 635 → **318**，先手 446 → **205**，内战 572 → **147**，单卡 262 → **122**，五卡 286 → **249**；前 200 仍是 2.1 s（快照未覆盖）。做法：①指定 ≤2 张卡时按 `code` 索引直接读事实与构筑，不再解码全部 24 万条摘要（单卡 copies 139,197 → 2,394）；②快照行 `zlib+marshal`（3.5 MB → 0.98 MB，读入 60–67 → 32–39 ms，meta 记 Python 版本，损坏/跨版本回退）；③构建时用**同一个** `_report_opponents` 把对手配对结果随快照发布（5,003 组 / 277 KB），缺失 digest 仍回原 SQL，此前少 8 行用例载荷逐字段一致；④去掉请求内 raw 缓存与 32 桶分片（键几乎每轮失效，首轮反多花约 340 ms）。28 组输入逐字段比较：行数/样本/人数/分母/rate 全一致，26 组字节一致，仅内战与 100:100 少 3 个无法确证的 `data_quality` 诊断键。构建峰值 70 MB、查询峰值 105 MB（重叠），构建 0.52 s 离线；`abort_guard` 中止保留旧版，22 项回归全绿。**待授权：部署 5 个文件并重启 `ygo-web`（`eligible_snapshot e5ce2551`、`statistics_card_report 037166fe`、`statistics_report_intermediate c93d6201`，另需上一轮 `statistics_refresh 29359c0a`、`precompute_eligible ff0dfc39`），部署后等下一轮 timer 重建 v2**。自然流量仍为零（23:31 后无卡报请求），线上收益待观察；200:all 快照 2.6× 构建成本、查询 2.1 s → 0.37 s，暂不启用。详见 `.tmp-ops/card-query-20261121/PLAN.md`。

> **卡片统计：过期行为与冷热分离（2026-11-21 23:55 CST，离线修正完成，待授权部署）**。线上只读核对：22:22 后 `/statistics/api/card-report` 共 37 次请求（3×200 / 34×503），全部是 `127.0.0.1` + `Python-urllib` 的环回探测，**没有浏览器样本**；`statistics-query-timings.jsonl` 上线后无新行（成品/缓存命中不写该日志）。**1.8 ms 是进程内读 `card-report-100-all.json` 的时间**，不是接口 `route_ms`，也不是浏览器首屏。刷新时间线：22:24 发布 → 22:34/22:44 跳过 → **22:49 过期** → 23:05 重发（77.5 s）→ 23:14/23:24 跳过 → **23:30 过期**；一次成功构建后可用内存落到 149–271 MB，后两轮必被 300 MB 门槛跳过，这是常态而非偶发。离线修正：`FRESH_AGE` 25 min 与 `MAX_AGE` 6 h 分开（跳过/失败时继续读最近成功快照并显示数据时间）；100:100 与内战改由 100:all 快照派生（1,860 行逐字段 0 差异，线上 23:07 的查询正是这个范围）；未命中先查请求级资源预算，超出返回 503 `resource_busy` + `Retry-After: 60`；刷新工具支持构建中守卫中止并保留旧版。离线 6 种快照状态 × 9 类查询、54 组行集合指纹 51 组一致（3 组是旧 200 路径既有 ±2 行抖动）、对手 8 行用例 81 行一致、22 项回归全绿。**待授权：部署 4 个文件并重启 `ygo-web`；建议把卡报预计算从 :12/:32/:52 挪到 :08/:28/:48（只改节拍，不放宽守卫）**。详见 `.tmp-ops/eligible-expiry-20261121/PLAN.md`。

## 2026-11-22｜前 200 内战：第六轮收尾（三项，未部署）

- 范围：只补三项受影响的收尾，不扩范围：①`skip_fresh` 名册校验；②快照响应的构建时名次缺失状态；③WSL Linux `flock` 实跑。生产未部署、未重启、未改定时器、未拉库、未跑生产探针。
- ① 名册变化不再 `skip_fresh`：`tools/precompute_eligible.py` 对 civil 目标在年龄/scope/internal 都“新鲜”后，再用只读 `civil_members()` 对比 `civil200_members`；不一致时打 `rebuild_roster_changed`，**不跳过**，继续走顶部已有的 `guard()`、锁和构建中止逻辑（不绕过守卫）。`v6_tool_test` 实测：首次 `ok`；第二次 `skip_fresh`；把一名 101–200 玩家改成 500 名后不 skip、打印 `rebuild_roster_changed`、构建被 `abort_guard` 中止且文件不变；恢复名册后 `skip_fresh`。读取端仍按 `civil200_members` 判不兼容、给 503，不跑全量。
- ② 构建时名次缺失状态保留：`eligible_snapshot.build()` 在 `population_scope` 内捕获 `rank_unknown=2` / `rank_pending=0` 写进 meta；`_load_one` 在 civil200 命中时把缺口写回当前 scope。`probe-function.json` 显示 `build.rank_unknown=2`、`load200.scope_unknown=2/scope_pending=0/complete=False`；HTTP 200 快照的 `rank_scope` 与全量路径一致（`complete=False/unknown_rank_players=2`），100 仍 `complete=True/0`；200/100 的 `same_fingerprint=true`、`payload_diff=[]`（仅 `data_quality` 仍有快照诊断键）。
- ③ WSL Linux `flock`：`wsl-lock.json`（Ubuntu 24.04、Python 3.12.3、内核 6.18）：真实 `fcntl.flock` 持锁进程 + 实际 `precompute_eligible --scope 200:200 --force` → `already_running`；快照 sha `0dc1312038233a2f` 前后不变；`status` 3,050 视角 / `rank_unknown=2` / 240+100 名册。Windows `two-build-lock.json` 降为同调用点回归，不再作为 Linux flock 证据。
- 受影响回归（只重跑这些）：`v6_probe`、`v6_tool_test`、`v6_http_accept`、`v6_http_negative`、`v6_http_concurrency`、`v6_regress_100`、`v6_coverage_diff`、`v6_browser_414`，以及新增 `v6_lock_wsl`；全部通过。`v6_browser_diag` 的 JS 未改，沿用上轮结果。
- 新数字：200 覆盖仍 1,525 局 / 3,050 视角；构建 0.50–0.59 s / 82.6 MB / 151.2–151.3 MB；HTTP 200 中位 51.2 vs 391.5 ms、100 50.8 vs 230.4 ms；读字节 1.7/1.8 MB vs 62.9/34.6 MB；峰值 42.8/42.6 MB vs 96.1/69.5 MB；并发 p50 47.4→48.1（+1.5%）、p95 54.4→54.1（噪声）。第五轮 +21%（19.7→23.9 ms）仍是函数层观测，单列。
- 交付：候选 LF `eligible_snapshot a2e6c004`（27,046 B）、`card_report 30e2064c`、`precompute edc63eb3`（11,930 B）、`js 01fdfd4e`；补丁 `d647bc1fcfad0f31`（26,463 B / 530 行），LF 基线 `git apply` 通过并逐字节一致；timer/service 不变。证据 `patchset/v6-logs/` 与 `v6-tree/evidence/`。
- 未完成/风险：仍未部署；生产首份构建、timer 实跑、守卫通过率、名册变化后的重建成功率、6 h 过期风险、自然流量收益均待上线；QQ 无新样本；年龄告警/A-B/全范围预计算不在本轮。
- 回滚不变：还原 4 文件 → `systemctl disable --now ygobot-eligible-civil200.timer` → 删除/保留内战快照 → `systemctl restart ygo-web`；QQ/采集不重启。

## 2026-11-22｜前 200 内战快照：第六轮离线修正与验收（未部署）

> 说明：本节是 12:02 初版记录；哈希、HTTP/并发数字、锁证据与 rank_scope 诊断差异已被上面 12:55 收尾条更新，保留作过程记录。

- 范围：接手第五轮 `candidate/civil200/`；只做离线修正、验收、打包。生产未部署、未重启、未改定时器、未拉生产全量库、未跑生产全量探针。主交付是 200 内战落盘快照；前 100 由同一份快照按构建时名册派生；`100:all` 与「全部 vs 全部」保留现有行为；年龄告警、A/B 守卫调整、全范围预计算不在本轮。
- 入口修正：页面只发 `self_range/opponent_range`（前 100 内战也不带 `internal=1`）。`_load` 改为按范围选路：200 读 `eligible-views-civil200.sqlite3`，100 先由同一份 200 快照派生、无兼容 200 快照时回退旧 100:all 派生；不再以 `internal_only=True` 作为读快照条件。200 构建固定 `internal_only=False`（双边前 200），不再附加“对手在官方前 100”的 SQL 条件。
- 名册与配对：构建 meta 记 `civil200_members`（官方 100 ∪ 名次缓存/索引 1..200）与 `civil100_members`（构建时官方前 100）；读取时用同一 `civil_members()` 复核 200 名册，官方 100 变化仍由 `_drift` 拦截。构建保留全部实际对手；100 派生逐行要求实际对手存在、唯一且都在构建时前 100，不再复用构建时裁剪结果。
- 可观察状态：`data_quality.snapshot_derived` / `snapshot_source` 让 HTTP 响应可直接确认派生；缺失/过期/不兼容返回 503 `civil_snapshot_unavailable` + `Retry-After`，前端不自动重试；页面诊断缺值显示「—」，真实 0 保持 0。
- 覆盖（11-02 副本 7,711 局；名次索引用 11-21 线上索引并把 `saved_at` 对齐副本 now 的夹具，名册 240 人 vs 线上当刻 202 人）：200 内战 **3,050 视角 / 1,525 局 / 1,525 配对 / 392 KB / 0.59 s / 峰值 82.6 MB / 读盘 151.2 MB**。旧候选 2,398/1,450；新增 +75 局（双方都在 101–200，旧 `internal_only` 整体排除）、+652 视角（既有对局补 502：493 局混合对局补齐另一侧 + 9 行补全；75 局新对局各 2 视角 = 150；旧行集合是新集合子集，removed=0）。100 派生 **1,896/948**，与旧 100:100 全量逐字段一致；逐行排除 502 个“本方前 100、实际对手不在前 100”的行（派生中 0 行），不再复用构建时裁剪的对手表。
- 真实门户 HTTP（线上基线树 + 生产门户 `b6867075` 为对照；每样本独立进程并清空响应缓存）：200 对手卡组「混沌道化」快照 54.4/54.6/55.0 ms vs 对照 417.6/425.6/428.6 ms，54 局/57 视角/57 分母/1 行完全一致；100 对手卡组「奥艺耀圣」快照 44.0/53.8/54.9 vs 对照 232.3/241.6/255.4，69/69/69/1 一致。读字节 1.7/1.8 MB vs 62.8/34.7 MB；进程峰值 43/42 vs 96/69 MB（Windows 进程级计数，含导入与 SQLite 页读）。
- 缺失/过期：连续两次均 503 `civil_snapshot_unavailable`、`Retry-After: 60`；门户入队 1 次（第二次命中 30 s 错误冷却）、旧全量资格计算 0、构建启动 0。构建被守卫中止（`abort_guard`，0.31 s）与两构建争锁（`already_running`）后，快照 sha 均不变且仍可 200 读取。
- 并发：真实 HTTP 前台 10 次冷查询 p50 48.5 ms，与后台构建重叠 p50 49.1 ms（+1.2%）、p95 54.1→56.5 ms（+4.4%）、门户峰值 44.1→44.3 MB、读盘 17.2 MB 不变；构建 0.59 s / 82.6 MB / 151.2 MB。第五轮 +21%（19.7→23.9 ms）是函数层同进程观测，单列，不与 HTTP 客户端耗时混算。
- 414：真实 Edge（headless）提交 8,000 字符筛选（80 我方 + 80 对手卡组）走 `POST /statistics/api/card-report`，body 与查询串一致；服务端收到 `application/x-www-form-urlencoded`、`deck=80`/`opponent=80`、8,000 B；页面渲染 1 行报表、无 JS 异常。短筛选仍走 GET 的规则未改，本轮未单独用浏览器复验短筛选。
- 可接受诊断差异：快照组多 `snapshot_*` 键；100 派生只留 `after_game_no_filter_views`；200 快照命中时 `rank_scope.complete=True/unknown=0` 而对照为 `False/2`（快照不在请求内重跑名次解析；2 名未知玩家未进入结果，业务计数一致；属既有快照行为，未改）；响应字节数因此不同。
- 交付：`patchset/v6-tree/`（4 文件 + `civil200-v6.diff` `b9992fa8e0350af2` 459 行 + `deploy/` timer/service + README + `patchset/v6-logs/` 证据）。候选 LF sha16：`eligible_snapshot 16baf205`、`card_report 30e2064c`、`precompute d1ef6de5`、`js 01fdfd4e`；生产基线 raw：`e98fa097` / `aca1656f` / `ff0dfc39` / `a8635766`。补丁已在 LF 归一化基线上 `git apply` 通过并与候选逐字节一致。
- 未完成/风险：**未部署**；生产首份构建（线上约 6,249 局/12,498 视角估计）未实测，失败时 200 会 503（不回退全量），所以必须先建快照再重启 web；200 timer 未在 Linux 实跑，与 100:all 共用守卫/锁，连续跳过与 6 h 过期风险待观察；名册变化会让快照在下一次构建前不命中；QQ 本轮无新生产样本（沿用 09:50–09:55 的 2.45 s/132.9 s/222.3 s 与 `statistics_wait` 213 s，属 QQ 进程内排队，另列）；自然流量收益、首屏与后台对正常业务的影响待上线后验证。年龄告警按用户要求不在本轮。
- 回滚（待授权）：还原 4 文件 → `systemctl disable --now ygobot-eligible-civil200.timer` → 删除/保留内战快照 → `systemctl restart ygo-web`；QQ/采集不重启。

## 2026-11-22｜卡片统计：自定义查询整链定向复用（离线）

- 基线：`offline/code-prod` 为线上当前版本（`eligible_snapshot 2966c1a4`、`statistics_card_report 3a2a8296`、`statistics_report_intermediate 03b7f487`）；`offline/code` 为上一轮候选（含 25 min/6 h 分开、内战派生、资源预算）。三组对照原始数据：`evidence/chain-{old-prod,prod,new}.jsonl`，载荷：`evidence/payload-{prod,new}/`。
- 分段（本轮首次，ms）：默认 opening 365 = 快照 35 + 筛选 4 + 事实/构筑 170 + 聚合 156；单卡 122 = 34 + 4 + 51 + 33；按对手 55 = 33 + 8 + 配对 2 + 3 + 11。整表瓶颈已是事实/构筑读取（20 万级行）与聚合；窄查询的固定成本只剩快照读入（32–39 ms）。
- 改动一（定向读）：`needed_codes ≤ 2` 时直接按 `stat_card_facts(code,partition,digest,player)` 与 `stat_build_cards(code,partition,build)` 索引读选中视角，不再先解码全部摘要；3 张以上仍走摘要（逐 code 扫索引反而慢）。窄读的 NULL 起手查询也加了 code 过滤。
- 改动二（快照格式）：VERSION=2，行数据 `zlib+marshal`；5,933 行文件 0.98 MB、读入 32–39 ms（旧 JSON 3.5 MB、60–67 ms）。meta 增加 `python` 版本；解释器不符、blob 截断、marshal/zlib 异常都回原路径（损坏用例 464 ms，行数不变）。直接 JSON 解码 `rows` 的旧运维脚本需改用 `_blob`。
- 改动三（对手复用）：构建时调用原 `_report_opponents(Filters())`，把 5,003 个 digest 的双方 `{player,deck_type,series}` 一并发布（277 KB）；读取命中直接用，缺失 digest 仍走原 `stat_views × stat_builds` 回退。8 行用例（奥艺耀圣）新旧载荷一致；`opponent_series` 因缓存未存 series 而整段跳过缓存（离线无系列库，未覆盖）。
- 改动四（去缓存）：选中集合随新对局/保留期变化，raw 缓存键几乎每轮失效，整表又超过 16k 行上限；32 桶分片让默认首轮多花约 340 ms。卡报改 `use_cache=False`，窄读首轮少 45 ms identity 开销；生产响应缓存（600 s）与默认成品不变。
- 一致性：28 组输入（默认/ drawn / 200 / 100:100 / 内战 / 卡组精确与包含 / 对手与 8 行 / 时间窗 / 先手后手 / 单三四五卡 / 起手 / 组合 / 起手排除 / 卡组+卡 / 对手+时间窗 / carried / 额外卡 / 空窗 / 卡组+先手）逐字段比对：行数、selected、people、分母、rate/interval 全同；26 组字节一致，2 组（内战、100:100）只差 `data_quality` 中无法从 100:all 快照确证的 3 个诊断计数。派生范围只保留 `after_game_no_filter_views=1,860`，不再冒充 100:all 的 6,018。
- 并发：仅查询 p50 113 / p95 363 ms、峰值 93 MB、读盘 339 MB；查询+构建重叠 p50 221 / p95 378 / max 462 ms、峰值 105 MB、读盘 461 MB；仅构建 0.52 s / 70 MB / 127 MB。300 MB 是整机可用门槛，500 M 是后台 service 上限，560 M 是 web 上限；构建/查询峰值均低于上限，但整机可用只有 300–365 MB，守卫保持 300 MB 不降。构建中连续两次超限仍会中断 SQL、不发布、保留旧版（离线 sha 前后一致）。
- 200：离线 200:all 快照 1.99 s / 5,997 行 / 995 KB，查询 2,066 → 366 ms、结果一致；成本约 2.6×，当前 10 分钟轮次已常被跳过，**不启用**；若自然流量稳定出现 200，再单独 30 分钟 timer + 独立文件。
- 刷新仍是整份重建，不是逐条增量：资格取决于名次/分类修订，增量合并会混用两个修订；每 10 分钟约 3 局，整份重建更稳。真正增量需“digest 变更集 + 修订号”设计，留下一轮。
- 未覆盖：卡报没有“玩家”筛选参数（玩家维度只体现在 `rows[].people`，本轮全部一致）；`opponent_series`、`all:all`；自然浏览器样本为零，线上收益待观察。
- 候选摘要：`eligible_snapshot e5ce2551`、`statistics_card_report 037166fe`、`statistics_report_intermediate c93d6201`、`statistics_refresh 29359c0a`（上一轮）、`precompute_eligible ff0dfc39`（上一轮）；基线为 `2966c1a4` / `3a2a8296` / `03b7f487` / `d5aa1208` / `08ff7567`。未部署、未重启、未改定时器；回滚为还原 5 文件并重启，或停 timer 并删 `data/cache/eligible-views.sqlite3`。**v1/v2 不兼容：只重启 web 不重建会先回原路径，下一轮 timer 成功后才恢复命中。**

## 2026-11-21｜卡片统计：过期行为与冷热分离（离线）

- 线上路径事实：快照过期后，默认页/自定义筛选/其他范围/内战全部回原路径；全量选行在 `statistics_refresh` 单 worker 里跑，**请求线程不重算**，但 worker 在 web 进程内，仍占 web 的 CPU/内存。请求等 1 s 拿不到就返回 503 `query_busy`，前端自动重试。生产同段选行为 39 / 153 / 316 s（三个后台任务）。
- 修正一：`eligible_snapshot` 三条轴分开——`FRESH_AGE=1500 s`（刷新目标）、`MAX_AGE=6 h`（业务年龄，默认成品本来允许 8 h）、版本/范围/internal/分类修订/名册/质量开关（不兼容一律不用）。旧快照在报表 `notes` 里显示"资格数据截至 …"，前端原样渲染。
- 修正二：100:all 快照里同局双方都在前 100 时两行都在，因此**内战与 100:100 可在内存按 digest 派生**，不必第二份构建；200:all/all:all 没有这个保证，仍回原路径。派生结果与原 `eligible_views` 逐字段一致（1,860/1,860，0 差异）；`observed_match_players` 的元组类型已还原，`series` 保持列表。
- 修正三：请求级资源预算（200 MB / PSI 80 / load 4.0）不满足时抛 `ResourceBusy`，worker 转成 503 + `code=resource_busy` + `Retry-After: 60`，30 秒内复用；既有 500“未知错误”不再出现。快照命中类任务 50 ms 完成时首次请求直接 200，没有 503。
- 修正四：`precompute_eligible` 增加 `skip_fresh`（快照还新就不算）与构建中守卫（每 2 s 采样，连续两次超限 → `set_progress_handler` 中断 SQL → 不发布，旧版原样保留）。离线模拟超压：`abort_guard io_pressure 99`，快照 sha256 前后一致。
- 冷热实测（离线 5,933 行）：只读 p50 67 ms / p95 69 ms / 5.5 MB 读盘；只构建 357 ms / 91 MB 峰值 / 86 MB 读盘；重叠时读取 p50 +2%、p95 +7%、max +22%，构建被拖慢 2.2×，进程峰值 111 MB。生产重叠最坏约 229 MB（web 峰值）+ 47 MB（构建）≈ 276 MB，低于 `MemoryMax=560M`；300 MB 是整机可用门槛，给 swap 留余量。
- 候选摘要：`eligible_snapshot effbc7e2`、`statistics_card_report f46278da`、`statistics_refresh 29359c0a`、`precompute_eligible ff0dfc39`；基线分别是 `2966c1a4` / `3a2a8296` / `d5aa1208` / `08ff7567`。未部署、未重启、未改定时器、未跑生产探针。
- 未决：自然流量收益待观察；6 h 是否偏长（可降 2–3 h）；200:all 快照离线成本 2.2× 时间 / 1.6× 内存，建议等内存余量改善；`cards-extra` 暂不显示数据时间。

> **卡片统计耗时只读复核（2026-11-21 22:40 CST）**。默认 100:all 成品 22:33 已更新，发布验收记录命中耗时 1.8 ms。发布时资格快照读入实测 1.64 s；本次检查最近 100 条耗时日志未见上线后自定义卡报样本，端到端收益仍待自然流量验证。资格快照仍为 22:24 版，22:34 因可用内存 296 MB 跳过。本次无生产变更或回滚项，发布摘要及备份见下条。

> **卡片统计上线状态只读复核（2026-11-21 22:36 CST）**。线上资格快照、卡报和回放判定代码摘要分别为 `2966c1a41d5990fe`、`3a2a82968d622c2c`、`46b56d44f7589975`，与已发布版本一致。资格快照 22:24 已发布，22:34 因可用内存 296 MB 跳过；默认 `100:all` 成品 22:33 更新。Web、QQ、采集及快照定时器均 active，Web 健康检查 200。仍按 25 分钟失效，过期保护未上线。本次无生产变更或回滚项。

> **卡片统计提速已上线（2026-11-21 22:31 CST）**。三件事一起生效：①回放文件存活判定改列目录（15,422 次 `stat` → 0，256 次 `scandir`）；②资格视角快照 `data/cache/eligible-views.sqlite3`（20,774 行 / 3.5 MB，后台每 10 分钟刷新，有效期 25 分钟）——报表与额外卡统计的选行段从**生产中位 286 s 降到实测 1.64 s**；③默认范围 `100:all` 纳入卡报预计算，默认页直接读 `cache/card-report-100-all.json`（29 KB，**1.8 ms**），该成品全量计算 **33.9 s**（历史记录 327–382 s）。未新建数据库表，删快照文件即回滚。线上摘要：`eligible_snapshot 2966c1a4`、`statistics_card_report 3a2a8296`、`statistics_portal 6d05160e`、`top100 46b56d44`、`precompute_eligible 08ff7567`、`precompute_card_report b9d30142`；unit/timer `2b21c6ce` / `97521b8f`；备份 `data/config-backups/eligible-snapshot-20261121-222152`。详见 `.tmp-ops/eligible-snapshot-20261121/{PLAN.md,ROLLOUT.md}`。

## 2026-11-21｜资格视角快照 + 默认范围成品（已上线）

- 机制：`tools/precompute_eligible.py` 每 10 分钟跑一次真实 `eligible_views`（构建前查 MemAvailable ≥ 300 MB、IO PSI < 50、load < 3.5，不满足整轮跳过并保留上一版），把视角行 zlib 压成 `data/cache/eligible-views.sqlite3`；`bot/statistics_card_report._selected_rows` 先读快照，未命中（无文件/过期/范围不符/internal 不符/分类修订变化/名册不可用/质量开关变化）一律回原路径，请求里不做全量重算、不返回半份结果。
- 只搬资格段：对手配对仍由原 `_report_opponents` 实时算，避免上一轮发现的"朴素派生少 8 行"口径分裂。
- 离线验收（副本库 5,933 行）：8 组筛选行集合与字段**全一致**；默认/按卡组/对手卡组报表载荷**逐字节一致**；一次选行的文件系统调用 151 次 stat + 144 次 scandir → 2 次 stat；冷启动首查 462 → 59 ms；构建 0.7 s、峰值分配 37.5 MB。未命中 6 项、发布失败保留旧版、残留 `.tmp`、前台 30 次查询与后台并发发布、守卫三项、超时中止——全部实测通过；既有网页/门户/服务端回归 22 项全绿。
- 生产实测：构建 38.4 s / 20,774 行 / 3.5 MB（服务峰值内存 46.9 MB），读取 1,639 ms、峰值 RSS 229 MB；默认报表全量 33.9 s；默认页成品命中 200、29,497 字节、1.8 ms。
- 过程中修掉自己的两个问题：①构建后再查内存守卫会因快照自身占用而必然判低（204 MB）→ 永远不发布，改为只记录不拦截；②字符串驻留降内存无效且 +30% 耗时，已回退。
- 未做：`200:200` 与矩阵成品仍被内存守卫跳过（可用 200 MB）；快照只覆盖 `100:all`，其它范围与内战走原路径。

> **统计查询改走「中间数据 + 索引」：路线已修正（2026-11-21，离线验证完成，未上线）**。作废"缺成品就 503"：卡片统计会出现大量新组合，不能把"没预存"当成"不可查"。修正后的瓶颈判断：同一数据规模（7 711 局 / 63.4 万条事实 / 352 MB）离线整段选行 0.52 s，生产 286 s，差 550 倍，执行计划全是索引 SEARCH——慢在**每次请求触达的页数 × 磁盘排队后的单页延迟**，不是某段 SQL。第一刀定为"回放文件存活判定改列目录"：15 422 次 `stat` → 0 次 `stat` + 256 次 `scandir`，判定 12 条用例一致、全表 7 711 digest 结论一致，离线选行 513 → 483 ms（`eligible_source` 段 124 → 70 ms），无新表、无刷新进程、无数据滞后。候选在 `.tmp-ops/aux-materialize-20261121/candidate/`。资格物化（第二大）离线已验证字段逐行一致、读表 45 ms vs 旧 216 ms，但对手维度必须整段快照 `_report_opponents`（朴素派生 81 → 73 行，差 10%），且全量刷新在生产要 100–300 s，需先做增量键。生产未改、未重启。

## 2026-11-21｜统计查询：打点补齐 + Linux 复核（离线）

- 更正上一轮"残差 183 s / 64%"：那是中位数相减。逐条相减后 **残差中位 74.8 s / 30.7%**（合计占 38.0%），两条算法相差 83.1 s（选行的 29.1%）。最坏一条 219 s 同时也是文件阶段最重的一条，说明残差与磁盘压力同向放大。
- 打点补丁 `candidate-instrument/`（独立于第一组）：新增 `eligible_catalog_ms`（`series_reference`）、`card_report_filter_ms`（选行内存筛选）、`eligible_annotate_ms`、`eligible_quality_ms`、`eligible_finish_ms`。日志无需改，`statistics_refresh._worker` 写的是 `**metrics`。离线验证：残差 3.2% → **1.2%**（默认）、2.1%（对手筛选）；空 `measure` 0.77 µs，一次选行新增 4–5 段约 3 µs。摘要 `top100.py 441105f07f2da295`、`statistics_card_report.py 32a4475625c6dba9`。
- **本地复现不出生产的 30.7% 残差**（本地同数据整段 0.5 s vs 生产 286 s，500 倍），所以残差构成只能靠自然流量采样确认，不再离线推断。
- Linux 复核第一组（`linux/alive_check.py`，生产机 `/tmp/alive-test-1795269980`，Python 3.12.3，原型从 `/opt/ygobot/bot` 只读导入）：17 条用例在 root 与 ygo 两个用户下 **不一致 0 条**，含符号链接指向根内/根外/断链、父目录是链接、父目录是普通文件、父目录不可读（chmod 000）。扫描期间移走文件：旧 state 仍是 True（请求内复用）、新 state 立刻 False。9 条走纯列目录、8 条回退原函数；回退只发生在父目录无法列举、目录项是链接、`..`/反斜杠、绝对路径。
- 调用数归属：每个父目录在一次选行内只列一次；7 711 digest / 9 002 条 `rel_path` → 256 个父目录 → 256 次 `scandir`。`_ALIVE_CACHE` 结论缓存（alive 30 分钟 / dead 60 秒）命中的 digest 不会触发列目录。
- **调用入口核对**：`eligible_views` 是网页与 QQ 共用实现，QQ 的 `card_statistics` / `card_winrate` / `game_counts` / `player_statistics` / `statistics_samples` 与网页卡报、矩阵、看板、Side、命名、录像筛选走同一条路径，第一组改动两边同时生效。
- 对手卡组少 8 行已定位：这 8 个对手都不在有效视角里，`_report_opponents` 回退到 `stat_views × stat_builds` 取构筑标签；朴素派生看不到他们。报表层样本 81 → 73 视角 / 81 → 73 局（9.9%），首行人数 3 → 2。
- 增量设计：新增/补录按 digest（补录还要带同 session 后续局次）、删档只改 `source_alive`、榜单变化重算受影响玩家 + 全表 rank、过期用查询条件过滤。新增平均 550 局/天、峰值 1 534 局/天，10 分钟通常 < 10 个 digest。
- 结论：**第一组值得单独发**，但按"文件阶段 -40% 左右、整条请求个位数百分比"验收，不按"秒开"验收。全程未部署、未重启、未建表、未改定时器、未跑生产全量探针。

## 2026-11-21｜统计查询：中间数据 + 索引（离线验证）

- 目录 `.tmp-ops/aux-materialize-20261121/`，`PLAN.md` 为完整记录（含告警时间线、7 条 card-report 分段中位数、三组对比、待验证清单），`evidence/` 为原始证据。
- 告警更正：探针（`profile_extra.py`，跑了 4 分 53 秒）已 `kill -9`。逐分钟样本显示 21:15–21:31（探针未运行）`io full avg10` 已 11–79%、21:10:46 已发 40% 告警，压力早于探针；探针的实际影响是 swap 1523 → 1857 MB、可用内存最低 205 MB。此后不在生产跑全量统计剖面。
- 分段中位数（7 条，含嵌套关系）：请求 326.7 s，选行 285.9 s（资格 SQL 47.2 / 文件是否存在 15.7 / 配对 6.4 / 身份 32.7 / 排名 1.0，已分段合计 103.0，**未分段约 182.9 s 占 64%**），原始表 24.3 s。`eligible_source_index_ms` 嵌在 `eligible_source_ms` 内，不可相加。
- 第一组候选：新增 `bot/replay_alive.py` `1ae7e5da924c391e`、`bot/top100.py` `46b56d44f7589975`（基线 `57b8576ffc589b98`），补丁 `candidate/top100-replay-alive.patch` 21 行两处。上线需上传两文件 + 重启 `ygo-web.service`；回滚还原 `top100.py` 基线即可。符号链接用例在 Windows 无权限建链，需在 Linux 补测。
- 第二组结论：物化表 19 列 5 933 行、2.5 MB（对比库 352 MB）；默认/按卡组/时间窗/先手四个筛选与旧逻辑逐行字段全同（5 933/456/145/2 770 行），下推 SQL 0.9–25.8 ms。增量可行性：新增平均 550 局/天、峰值 1 534 局/天，10 分钟通常 < 10 个新 digest；建议 10 分钟增量 + 每小时全量兜底，但增量键设计未验证。
- 索引结论：`stat_card_facts` 覆盖索引 1.6x 提速换 61 MB（库 17%），不划算；`stat_views(build)` 样本只命中 1 行，证据不足。两者都不作为第一刀。

> **网页辅助查询移出请求路径（2026-11-21，离线验证完成，未部署；策略已作废，勿部署）**。cards-extra、deck-options、card-options、group-list 四类共享产物不再占网页 worker 和计算锁：请求只读已落盘的成品，缺失就立刻返回 `query_busy`（前端按现有退避自动重试），由新增 oneshot 进程按需求单计算。历史 281 条查询的单队列模拟：card-report 总等待 1.1h → 0.6h，P90 82.3s → 51.8s，最长 733s → 464s。生产未改。

## 2026-11-21｜网页辅助查询移出请求路径（离线）

- 候选：`bot/statistics_refresh.py` `7f8150a7bd11d52b`（基线 `d5aa12085e1b3e5f`）、`bot/statistics_portal.py` `1cc72513f7b4f58d`（基线 `cbb871c3ff4e445e`）、新增 `tools/aux_precompute.py` `6c7f52e390635ad0`。全部在 `.tmp-ops/web-aux-offload-20261121/`，含两份 systemd unit 与 `ROLLOUT.md`。
- 机制：`QueryRefresh.get(serve_only=True)` 只读内存/落盘成品，缺成品时写 `data/query-cache/demand/<sha>.json` 并返回 503 `query_busy`（Retry-After 10），不排计算。`StatisticsPortal._aux_offload()` 以 `data/aux-precompute-state.json` 的 mtime 15 分钟为准：文件缺失或过期即回退原有排队，避免后台挂掉后页面永远“准备中”。后台进程复用同一 `portal.route` 与统计口径，写回同一 `last-success`，不写数据库。
- 验证：`run_scenario.py` 两版对照（冷请求计算次数 1→0、并发 20 次 0 次计算、只有状态新鲜时才写需求单、非辅助的 card-report 行为不变）；`verify_kinds.py` 三类产物与网页原路径结果对照（deck-options 完全一致，cards-extra/group-list 仅 `generated_at` 时间戳不同）；`verify_e2e.py` 覆盖需求单→后台产出→网页只读命中 200、内存门槛跳过；`run_regressions.py` 既有 22 项网页测试两版均通过。
- 未部署、未重启。上线需新增 timer 并重启 `ygo-web.service`，步骤与回滚在 `ROLLOUT.md`。已知边界：card-report 之间仍共用一把锁，互斥排队未解决；cards-extra 峰值内存未在 2C2G 实测，首轮需观察 `MemoryMax=900M` 是否触发 OOM。

> **网页查询队列隔离离线验证（2026-11-21）**。辅助查询（cards-extra、deck-options、card-options、group-list）改为独立队列与独立 worker，只在交互队列空闲且 MemAvailable ≥ 220MB 时启动，最长让路 90 秒后放行。模拟对照里用户查询 1.06 → 0.31 秒；但全局计算锁未拆时收益归零（1.06 秒），说明真隔离必须同时拆锁，2C2G 下有并发内存风险。未改生产。

## 2026-11-21｜网页查询队列隔离离线验证

- 候选 `.tmp-ops/web-queue-isolation-20261121/candidate/statistics_refresh.py`，SHA256 前 16 位 `abd2316577be7757`；基线为线上 `/opt/ygobot/bot/statistics_refresh.py`（`d5aa12085e1b3e5f`，同目录 `baseline/`）。Python 3.9 编译通过。
- 对照脚本 `verify_queue.py`，用假 compute 模拟 0.9 秒辅助任务与 0.3 秒用户查询：单队列 1.063 秒；双队列 + 共享计算锁 1.063 秒；双队列 + 按类拆锁 0.297 秒。单飞、缓存落盘、503 pending 三项与基线一致；内存门槛能阻断辅助任务，用户查询不受影响。
- 结论：只做队列隔离不会提速，门户的 `_query_compute_lock` 是第二道串行点。下一步二选一：拆锁真并发（需评估 2C2G 内存），或把辅助查询移出请求路径、改由空闲预计算刷新。未改生产、未重启。

> **卡片统计缓存只读核对（2026-11-21 20:54，北京时间）**。默认前 100 对前 100、前 200 对前 200 报表快照已落盘，文件分别更新于 20:10、17:35，现有报表预计算定时器已排程。自定义报表的原始统计数据按查询落盘，复用期限 15 分钟。查询缓存当时只有 1 条已过期的原始统计数据。前 200 卡组候选仍使用上次成功的名单，独立定时生成未上线。本轮仅只读检查，无部署或回滚项。

> **网页卡组批量选项已上线（2026-11-21）**。卡片统计中输入关键词后点「确定」只展开匹配卡组，叉掉后再点页面底部「查询」。静态发布后鉴权 GET 页面及两份 JS 均返回 HTTP 200 且逐字与线上文件一致。Web PID 3779707、双健康 200。

- 线上 `statistics_autocomplete.js`、`statistics_cards_report.js`、`statistics_cards_report.html` SHA256 前 16 位分别为 `9acf8f8ef1fbab388`、`8b1635cbcad1e930`、`0640234fea149d23`。本地 Edge 1280/390 宽度用真实前 200 快照验证耀圣展开 12 项、叉掉 1 项后提交仅 11 项，编辑期间无报表请求。未重启、未触发线上统计、未推送。定时刷新仍暂停。备份 `/opt/ygobot/data/config-backups/web-deck-batch-20261121.OwDCwK`，回滚前核对摘要后原子恢复三份静态文件及属主权限，无需重启。

> **网页卡组关键词批量展开已离线修正（2026-11-21）**。确认线上旧按钮直接调用报表查询。卡片统计候选改为「确定」从当前名单展开匹配项，支持叉掉后再点总查询，清完匹配项时不会把范围误扩大到全部。真实候选快照在本地 Edge 1280/390 宽度输入耀圣均展开 12 项，移除 1 项后报表只收到 11 个精确卡组；确认和移除均未发报表请求。已编译检查 JS。候选在 `.tmp-ops/web-deck-options-20261121/batch-candidate/`，未动生产或推送。按用户此前指示，前 200 定时刷新仍暂停，本轮无线上回滚项。

> **卡片统计前 200 候选读取快照已上线并上传 master（2026-11-21）**。本轮仅发布已验证的前端读取与协作规则。前 200 定时生成、前百构筑预生成、QQ 占位图候选仍未部署。

## 2026-11-21｜前 200 卡组候选静态发布

- 生产 `statistics_cards_report.js` 与 `statistics_cards_report.html` SHA256 前 16 位分别为 `227f8db2a78f3062`、`516c6906eae0b667`。Node 专项验证范围切换、重试和缓存；本地 Edge 实际页面宽 1280/390 均用真实快照 fixture 看到 138/225 个候选。逐字核对备份后原子替换。生产已鉴权只读核对页面版本和脚本 HTTP 200，双健康 200，Web PID 3779707 未变。未触发生产重型统计验证。
- 上传 `master` 提交 `57a460a`（网页）和 `4edda0e`（协作规则）。提交前两份静态文件经 LF 归一化与生产一致。工作区完整运维说明和交接保留在本地。
- 生产备份 `/opt/ygobot/data/config-backups/web-deck-options-20261121.CfrPWe`。回滚先核对线上摘要，用备份原子恢复两份文件及属主权限，验证页面及脚本，静态回滚无需重启；Git 可反做网页提交。正常页面已有浏览器缓存时刷新后加载新脚本。前 200 已有磁盘名单仍沿用现有后台刷新逻辑，定时生产及资源保护待实现。

> **业务中间数据按周期提前生成（2026-11-21，维护者确认）**。前百构筑及前 200 卡组候选只是实例。所有用于首次查询提速的持久中间数据都要定时后台刷新，周期由数据变化、可接受数据年龄、计算成本和业务负载决定，高压力可跳过，禁止转到正常查询全量重算。已更新 AGENTS 与运维规则。未新增生产定时器、改业务代码或重启，无回滚项。

> **前 200 卡组候选须定时提前刷新（2026-11-21，维护者确认）**。与前百构筑同样要求首次请求直接读已准备的数据。本项只保存按我方、对手范围区分的卡组候选和数据时间。设计上与报表正文隔离，优先复用现有预计算结果；后台按资源余量刷新，压力高时跳过并保留有效快照，前端读不到快照时允许手输，禁止临时触发全量统计。前端改读现有候选快照已离线验证，定时产生并发布前 200 名单尚未实现。五小时用量 62% 超过项目 60% 停止线，只更新交接。本轮无生产变更或回滚项。

> **卡片统计前 200 卡组候选可直接读现有快照（2026-11-21，前端候选离线通过）**。20:26:14 访问卡片统计，20:26:43 至 20:27:04 旧 `/statistics/api/groups` 三次 503，20:27:20 才成功。当前前端用完整卡组统计填两个下拉框，绕过了独立的候选缓存。随后卡报正文另有 503。

## 2026-11-21｜卡片统计前 200 候选避开完整统计

- 现有 `groups?candidates=1&page=cards&self_range=200&opponent_range=200` 对应磁盘上次成功结果，检查时约 78 小时，含我方 138 个、对手 225 个候选。使用真实缓存内容与生产版 QueryRefresh 在本地挂起卡报任务时测试，返回标记 stale 的 HTTP 200，约 0.46 毫秒，未排入新后台任务。这是本地缓存读取，不是线上端到端耗时。
- 候选前端改用现有按范围保存接口，分别填入我方、对手，标题显示数据时间，切换范围取消旧请求。未改卡报统计、后台刷新或数据权限。Node 语法及真实缓存、重复聚焦、503 重试、取消旧范围响应专项通过。JS/HTML 候选 SHA256 前 16 位分别为 `227f8db2a78f3062`、`516c6906eae0b667`，生产基线为 `38c96d70070f9373`、`e371d9e8fbdb95b1`，保存在 `.tmp-ops/web-deck-options-20261121/`。
- 本轮未上线或在生产触发新统计。现有候选刷新仍会在队列空闲时后台运行，高 I/O 下暂不触发生产验证。若发布静态修复，先核对/备份两份线上文件并确认生产压力。回滚恢复这两份静态文件即可，无需服务重启。

> **追忆的阿莱斯特仍可能命中旧占位图（2026-11-21，只读复核）**。生产 57294268 真图 JPEG 校验通过，85,663 字节，20:19:26 补齐。正在运行的 QQ PID 3713045 自 10:16:43 未重启，仍用 card_search.py 生产基线 7f55f833326994f0。修复候选 063b7ec75d46c097 未加载。未改生产或重启，无回滚项。

> **网页重启后常规访问成功，重型查询仍待回归（2026-11-21 20:26，只读）**。当天单卡报表记录 56 次 HTTP 503，末次在 16:18:41。16:05 的额外卡统计计算约 922 秒，16:11 完成的一次单卡报表排队约 452 秒、计算约 379 秒。Web 自 18:49 重启后到 20:26 共 37 条访问记录，含 2 次名册 HTTP 200，无 503、无单卡报表回归样本。20:26 两处健康 200，但宿主 I/O full PSI avg10 为 63.04%，未再触发重型查询。无变更或回滚项。

> **查卡占位图失效问题已离线修正（2026-11-21，待 QQ 加载）**。用户指出 `100274003` 首条查卡无图、`57294268` 返回「图暂缺」。两张真实图片均已在生产本地存在，隔离新进程可生成/读取有效预览。旧 QQ 进程可能继续复用占位图。网页卡顿尚无恢复证据。

## 2026-11-21｜查卡样本与网页卡顿复核

- 超先行 `100274003` 冷查先回文字，19:59:02 生成 78,806 字节同版本 JPEG。普通卡 `57294268` 20:19:26 由自动补图生成 85,663 字节原图，隔离新进程可读出 65,450 字节 JPEG 预览。旧版把占位图当正向内存缓存，可以遮住后来已经落盘的真图。专项复现旧版返回同一占位图，候选返回真图并正常缓存真图。未查看或修改在运行 QQ 进程的内部缓存。
- `.tmp-ops/card-image-auto-20261121/qq-candidate/card_search.py` SHA256 前 16 位为 `063b7ec75d46c097`，生产基线 `7f55f833326994f0`。Python 3.9/3.14 编译、占位图恢复专项、使用生产 QQ 模块的消息结构测试通过。候选未部署，QQ 未重启、未主动发测试消息。上线前重新核对并备份生产基线，需取得该修复的 QQ 重启授权。
- 20:21 复查最近两小时 5 条查卡均有 OneBot 结果回执，从机器人入口到结果回执中位约 2.56 秒，最大 7.31 秒。截图的 13 张构筑卡均有校验通过的缩略图。网页双健康 200，但 18:49 重启后访问日志只见 3 条请求，无卡报样本。当天卡报日志有 56 条 503，最近一条 16:18:41。20:21 整机 I/O full PSI avg10 43.7%，未触发新的重型页面查询。前百构筑预生成及网页长尾仍待验收。本轮没有生产代码或进程变更，无线上回滚项。

> **萌卡更新后的卡图保养已上线（2026-11-21）**。独立后台约每 5 分钟从缺图台账和超先行清单选择最多 2 张。源目录每 15 分钟复核，发现新增或换图源会优先补图；资源压力过高则跳过。首轮生产已自动补回 2 张原图并校验。QQ、网页、采集未重启。

## 2026-11-21｜卡图自动补图和清单刷新

- 截图 13 个灰格从缺图台账还原为 8 张普通卡、5 张超先行卡。一次实际 HTTP 对照原地址均返回可校验图片，当晚生产已查到 13/13 有本地缩略图。萌卡清单在生产网络 HTTP 200，201 张与本地同源，无增删和图源版本差异。历史缺图时的上游状态未能回证。
- 新 `tools/maintain_card_images.py` SHA256 前 16 位 `dfbe1149e1c46899`。自动服务及定时器 `8fb74d65d04b2639`、`9e2bc6c855ee4b83`，超先行服务与定时器 drop-in `fec204caacccdb4b`、`7da12aa46615ad79`。Python 3.9/3.14 编译、离线专项和实际图片测试通过；生产首轮 2/2 成功、两个 JPEG 校验，超先行刷新 201 张未变化。双健康 200，QQ/Web/采集 PID 3713045/3779707/3034841 保持。
- 高负载延后，异常内容保留已有缓存。发现超先行同一卡号名称变化时只生成带确切版本的 QQ 预览，保留共享历史图并记冲突。产物是本地候选与生产定时任务，未推送。本轮回滚见卡图专题，原超先行单元备份 `/opt/ygobot/data/config-backups/card-image-auto-20261121.tGHXOp`。

> **生产正常服务优先已写入工作区规则（2026-11-21）**。用户要求缓存、预计算和旁路验证均不能让 QQ、网页或采集服务卡住。已更新 `AGENTS.md §3.3.1` 及 `docs/core/OPERATIONS.md §6.4.1`，明确高负载全量放独立环境、同机抽样须可立即中止、遇资源告警停非核心任务，缓存失败不得触发请求内全量重算。

## 2026-11-21｜磁盘压力与查卡回图复核

- 15:53:49 磁盘告警与第二轮构筑旁路重叠，告警记录磁盘 I/O full 为 63%；此前已观测到高 I/O。三轮均为临时任务，最后一轮约 16:01 结束，物理读约 559 MiB。旁路可能加剧压力，现有数据无法分摊各进程对告警的贡献。当前未见残留测试单元。晚间只读复核 QQ、Web、采集均 active，8787 和 8788 均 HTTP 200，QQ PID 3713045。QQ 查卡、取图、服务代码摘要与旁路前一致。近期群聊有带图出站。19:58:31 私聊查的是超先行卡，首条答复无图片出站，符合冷预览先回文字的既有分支。同一来源的预览在 19:59:02.594 写成，78,806 字节、JPEG 校验通过。未主动发 QQ 消息复验客户端。未重启或发布生产代码，无生产回滚项。

> **真实前百构筑旁路已跑完，未通过整包上线条件（2026-11-21）**。100 个名次按现有逐人逻辑确认 99 份有效构筑，落盘 91 张完整图，均通过 JPEG 校验。另有 8 份因 28 种卡缺本地可用图片未出完整图。99 份中 78 份找到当前分享规则要求的同玩家、窗口内且文件仍存在的所选录像来源。

## 2026-11-21｜真实前百构筑旁路验证

- 第一轮复用全榜人口但仍算完整历史，详情阶段前 20 人 110.94 秒，主动结束独立任务。第二轮跳过图片不用的历史装饰，真实数据在第 80 人后发现榜单首尾空格与逐人查询输入的边界差异。第三轮仅对该类名字走原逐人规则，并将 Side 查卡范围缩到共享推断规则可能使用的来源。20,010 视角本地测试中 100 人旧版与候选的展示数据和已验证 YDK 一致，榜单批量详情约 4.74 → 0.39 秒。本地候选均未加载到生产。
- 第三轮真实旁路用同一只读事务，两个 QQ/网页进程均沿用原入口。真实 100 人的数据准备 50.72 秒、详情 131.00 秒、出图 45.17 秒，脚本总计 227.45 秒。CPU 33.21 秒、进程物理读 586,170,368 字节（约 559 MiB）；systemd 内存峰值 234.0 MiB、交换峰值 32.0 MiB。91 张图合计 19,809,014 字节，同机 JPEG 打开校验合计 0.277 秒。尚无真实增量刷新下的稳态资源测量。
- 旁路输出 `/tmp/ygobot-qq-build-focus.55npYy`，缺卡编号只存该临时目录，未向 QQ 发送。日志见 `.tmp-ops/qq-build-latency-20261121/shadow-focus-run.txt`，本地报告 `shadow-focus-bench-final.json`。21 份未找到可直接绑定到所选构筑的分享源，原因尚未细分，不能用其他玩家录像补权限。下轮先核对缺图和失配来源，再评估只刷新变化项及 QQ 快路径。
- 用户已授权确定可行后部署、立即重启 QQ、上传与写收尾，无需等业务空闲。因完整图、链接覆盖和稳态资源尚未通过，本轮未部署、推送、重启或变更线上服务文件。QQ PID 3713045，双健康 HTTP 200。测试后检查现有 `service.py bf97916c448efdc7` 和观测脚本 `f256a88f277c86e9` 不变，无线上回滚。

> **前百构筑刷新节奏已离线验证（2026-11-21）**。沿用名册每 10 分钟的完成时点，正常以 15 分钟新鲜度为目标。高负载跳过一轮时，27 分钟比 25 分钟更能覆盖历史波动。增量原型仅重画绘制输入变化的图片，沿用图片前先验证内容。

## 2026-11-21｜前百构筑刷新与增量离线回放

- 36 小时内 216 次真实名册发布。以上一轮开始估算数据生成，215 个正常窗口在下次发布前的年龄中位 632.2 秒、P95 737.0 秒、最大 940.4 秒。假设每轮新增 60 秒，正常 P95 797.0 秒；214 个分别跳过一轮的场景，最大 1,586.5 秒，25 分钟超出 1 次，27 分钟全覆盖。连续跳两轮且未追加耗时的 213 个场景有 210 个超 27 分钟。回放不代表线上上界。证据 `.tmp-ops/qq-build-latency-20261121/precompute-schedule-bench.json`。
- 20,010 视角的本地夹具，100 个完整构筑结果同库一致，批量取数 4.772 → 2.484 秒。增量发布按张处理图片，冷建 100 张 3.838 秒，新 JPEG 4,449,287 字节；无变化 0 张 0.176 秒、新 JPEG 0 字节；5 份变更只重画 5 张，0.357 秒、新 JPEG 223,361 字节。增量与重建快照逐项一致，预生成 100 张首次读取合计 0.102 秒。关键词和名次读取、回数字遇名次互换、过期、损坏图片修复和同构筑 YDK 权限对照通过，Python 3.9 编译通过。原型 SHA256 前 16 位 `443309077153fbbe`，证据 `precompute-incremental-bench.json`。
- 这轮验证的是离线刷新和出图。真实前百卡图覆盖、生产 I/O/内存、生产调度和 QQ 首查入口仍需接线及实测。报表和服务未部署、未推送、未重启，无线上回滚项。五小时用量复查 80%，在用户追加的 83% 上限内。

> **刷新节奏离线验收待续（2026-11-21）**。维护者要求验证现有名册约 10 分钟完成一次、正常 10–15 分钟、高负载容许约 25 分钟的设计。验收依次回放实际发布时间与跳过一轮，检查首查匹配全榜成品，再对少量变化和无变化两种刷新比较查询次数、重画次数和资源占用。用量 75%，超上一轮授权 73%，预计北京时间 14:12 刷新。尚无新一轮验收结果。

> **前百构筑刷新建议（2026-11-21，待同包验收）**。复用现有每 10 分钟的名册完成时点，正常以 10–15 分钟新鲜度为目标，只给变化项出图。数据年龄按最后一次实际核验计。现有 18 轮的最大上版数据年龄估算为 764.2 秒（12 分 44 秒），高负载跳过一轮按同样耗时估算约 22 分 44 秒。因此建议以 25 分钟作为高负载时沿用上版图的上限，同时展示数据时间。优先验证能否不重复全榜扫描，实际刷新间隔以整榜图片覆盖、内存/交换和 I/O 观测决定。用户的重点是首查快、数据及时及服务器减压。五小时仍到授权停止线，本轮只记录建议，未部署、推送或重启。

> **前百构筑预生成通过离线原型验证，未上线（2026-11-21）**。用户确认目标是首查快、数据及时、服务器负载可控。10 分钟和 25 分钟是讨论中的刷新参考值。要求榜上每位有有效构筑的玩家提前生成完整图，并与此前的构筑查询减读、录像扫描及 QQ 命令观测修复合并交付。

## 2026-11-21｜前百构筑预生成离线验证

- 原型与证据在 `.tmp-ops/qq-build-latency-20261121/`。20,010 视角测试库逐人与批量取数的 100 份完整返回一致，耗时 4.743 → 2.427 秒。100 张 55 卡网格用本地模拟缩略图提前生成，出图 3.682 秒，目录落盘 0.081 秒，100 次首读 0.028 秒。通过快照原子发布、过龄、换人和无构筑检查。真实夹具中，两位请求人使用不同录像权限都能导出同一指定构筑的含推测 Side YDK，未获授权的构筑源返回 404。原型使用 1,500 秒鲜度边界测试，未作为线上固定方案。
- 生产只读查看现有名册任务近 18 次，查询中位 41.75 秒、最慢 165.1 秒，最大发布间隔 724 秒。一轮内存峰值约 321 MiB、交换峰值约 87 MiB。适合优先验证单份共享数据、变化项增量出图和负载退避，避免叠加另一轮全榜扫描。生产数据的完整图覆盖率、真实刷新耗时、稳定运行占用及 QQ 首查入口尚待验证。
- 五小时额度 65% → 73%，已到本轮授权上限。原型、既有耗时候选和验证脚本已保存。现有观测报表仍为 `f256a88f277c86e9`，QQ `service.py` 仍为 `bf97916c448efdc7`，PID 3713045。本轮未达到合并发布条件，未部署、未推送 master、未重启，无线上回滚项。用户已授权整体验收后立即在安全窗口重启 QQ。

> **前 100 构筑图须提前生成（2026-11-21，维护者确认）**。用户明确要求覆盖榜上全部 100 人，有有效构筑的提前生成并保存完整图，首次查询也直接读取，允许数据最多延迟 10 分钟。关键词、名次及回数字选人共用该预计算数据，回复的图与按请求人权限生成的 YDK 链接取同一构筑。

- 实现应在已有名册预计算基础上验证增量刷新，先构建全榜，再按变化重算，避免每轮重复计算全榜；原子发布前应区分无有效构筑、生成失败和有效图。离线验收要覆盖整榜首次查询命中、入榜换人、过期、排除、侧牌/YDK 对齐，并实测刷新耗时和服务器资源。新一轮五小时额度前，仅完成需求交接，未改代码或生产。用量 64%，项目停止线 60%，预计北京时间 14:12 刷新。

> **前百构筑中间数据可复用名册快照（2026-11-21，只读核对）**。用户接受 10 分钟延迟。生产已有每 10 分钟生成的 `data/cache/roster.json`，本次样本约 88 KB，含 100 人的名次、玩家、构筑名称和观测时间。读取时应按数据生成时间验收 600 秒上限，不能直接沿用网页的 900 秒窗口。本次曾读到 628 秒的快照，当轮生成仍在运行。

- 优先离线对照关键词候选名单、顺序、未识别处理和回数字选人。等价后，新鲜快照可让关键词列表绕过全榜计算及共享统计锁；单人出图仍有构筑和 Side 取数，后续可按需缓存共享构筑数据。按名次现有入口已直接读榜单。无候选改动、生产写入、重启或回滚项。

> **QQ 观测覆盖报表已更新到生产（2026-11-21）**。按维护者指示仅替换观测脚本。从生产日志以 ygo 用户执行 `--qq-operation all` 和 `deck_build`，分别回放 616 和 29 条命令开始记录，覆盖及分段断言通过。QQ PID 仍为 3713045，服务 active，两处健康均 HTTP 200。

## 2026-11-21｜上线 QQ 观测覆盖报表

- `/opt/ygobot/tools/watch_card_precompute.py` SHA256 前 16 位为 `f256a88f277c86e9`，属主 `ygo:ygo`，权限 644。旧版 `967663dfc9284821` 备份于 `/opt/ygobot/data/config-backups/qq-build-observer-20261121.C84gyk/watch_card_precompute.py`。上线前逐字核对备份与线上，核验候选摘要及 Python 编译后原子替换。
- 全命令回放识别 102 条缺命令名和 477 条最终结果回执，找到 103.6 秒持锁记录。构筑 29 条有结果回执，27 条记录了构筑取数。QQ 诊断记录器没有更换，历史及后续由旧记录器漏记的前百构筑命令名仍无法由脚本补回。未重启服务或发 QQ 测试消息。
- 回滚前核对线上摘要，经确认后从上述备份原子恢复脚本，保持 `ygo:ygo` 和 644，复查 SHA 与 CLI。仅回滚脚本无需重启。

> **QQ 观测覆盖报表已离线验证（2026-11-21，未替换生产脚本）**。新增 `--qq-operation all`，按命令名汇总开始、生命周期记录、最终结果确认、来源时间戳和持锁阶段。空命令名单列。历史回放识别 616 次开始，其中 102 次缺命令名、90 次记为 unknown；找到了持锁 103.60 秒的原日志轨迹，命令名仍缺失。

## 2026-11-21｜补查 QQ 观测覆盖

- 新候选 `.tmp-ops/qq-build-latency-20261121/candidate/watch_card_precompute.py` SHA256 前 16 位 `f256a88f277c86e9`。Python 3.9、3.14 编译，原报表专项和脱敏历史日志全量回放通过。报告 `all-report.json`。覆盖分母是日志中有命令开始事件的请求。
- 生产脚本基线 `967663dfc9284821` 已备份并逐字比对于 `/opt/ygobot/data/config-backups/qq-build-observer-20261121.C84gyk/watch_card_precompute.py`。同目录 `.candidate` 文件是暂缓部署的旧候选 `e97b4c88f9c51c71`，禁止误认成新版。本轮线上运行路径和进程未替换。五小时已到项目 60% 停止线，仅保存并交接。新报表脚本可独立更新，日志记录器须单独核对并经授权加载。

> **QQ 构筑共用查询已进一步离线减读（2026-11-21）**。复用一次批量对手卡组查询，替代匹配列表中逐局查询。20,010 视角测试库的 7 组完整结果一致，逐局查询由 4 次降到 0 次。合并前一轮资格减负后，单玩家查询中位 21.55 → 9.93 毫秒。

## 2026-11-21｜构筑查询批量读对手及队列回放

- 候选 `.tmp-ops/qq-build-latency-20261121/candidate/statistics_build_detail.py` SHA256 前 16 位 `d6993d0c9c9ec992`，生产基线 `d614de0cfe76227c`。Python 编译、5 组交替同库和 7 组完整返回对照通过。结果在 `bench-batched.json`。本地规模和分布无法估计生产节省。
- 两条历史慢样本为 122.81 和 104.89 秒。固定当时排队及其他阶段，仅把各自构筑取数和补索引的时间归零，回放仍为 105.92 和 87.79 秒。这是孤立请求模型，未给上游持锁任务假定收益，不能作为部署预测。长尾仍需定位并缩短当时持锁的任务。
- 本轮沿用五小时累计上限 58%。未修改生产或重启服务，无生产回滚事项。

> **QQ 构筑录像路径扫描已做离线减负（2026-11-21）**。生产补索引阶段中位 3.45 秒、P95 14.82 秒。Linux 本地 5,000 个已索引录像的路径扫描中位 199.3 → 33.2 毫秒，六组交替跑，非跟随路径元数据调用 70,118 → 5,080。线上节省未实测。

## 2026-11-21｜QQ 构筑减少重复解析录像路径

- `.tmp-ops/qq-build-latency-20261121/candidate/service.py` SHA256 前 16 位 `5feabc8316266813`，基线 `bf97916c448efdc7`。POSIX 每个目录解析父路径一次，符号链接和根外目录仍检查最终目标，新增录像继续调用原索引逻辑。Windows 继续逐文件解析，复用根路径。
- 本地编译，Ubuntu 24.04 上用同一批目录交替对照原版和候选。已有录像、待补录像、共享目录其他玩家、根目录别名、指向根内和根外的符号链接得到相同索引判定及路径。证据为 `verify_index.py` 和 `index-bench.json`。跑分预先填入已知路径集合，未覆盖库读取、真实录制压力、共享统计锁或 QQ 送达。
- 本轮五小时用量复查为 56%，沿用当轮累计上限 58%。未写入生产或重启，无生产回滚事项。若后续上线，先核对生产基线和备份。真实改进须看两条命令的索引、统计等待和最终结果三个分段。

> **QQ 构筑观测已离线改好（2026-11-21）**。报表新增每个命令的统计锁等待、持锁、查录像、构筑取数、出图及最终结果确认的分布。诊断日志允许操作名含数字，在模拟中补齐了 `top100_deck` 和 `top100_rank_build`。生产服务和报表仍在旧版本。

## 2026-11-21｜QQ 构筑观测和减负离线验证

- 观测候选在 `.tmp-ops/qq-build-latency-20261121/candidate/`，`watch_card_precompute.py` SHA256 前 16 位 `e97b4c88f9c51c71`（生产基线 `967663dfc9284821`），`qq_diagnostics.py` 为 `2b09f0e965562bf1`（生产基线 `c8b2e4c0d560a8e8`）。Python 3.9、3.14 编译，模拟日志与报表专项通过。历史回放中 29 条构筑的旧字段全部一致，最终结果 OneBot 回执 p50/p95 约 25.17/104.89 秒，统计锁等待 p95 71.71 秒，取数 p50 11.51 秒，出图 p50 0.49 秒。历史缺失命令名的样本无法按两种前百构筑入口回填。
- 另在 20,010 视角的本地测试库，取数候选省去一次全库资格诊断扫描。五组交替对照中，单玩家查询中位 21.20 → 9.82 毫秒，前百关键词分支的全榜取数 205.14 → 193.65 毫秒。7 组完整构筑返回、100 人榜单一致。52 项相关回归中两版各通过 48 项，另有同一项旧 ZIP 断言失败和 3 项旧首局夹具错误。测试库耗时不可代替真实 QQ 提速，长队列和录像索引仍有实测优化空间。
- 观测专项 `verify_observer.py`，既有日志回放 `candidate-report.json`，取数对照 `verify.py`、`bench.json`，均在上述临时目录。五小时额度从 48% 到 54%，在本轮追加的 10 个百分点内。无生产写入或回滚项。后续若部署报表本身无需重启 QQ，命令标识修复需 QQ 进程加载，经授权在空闲窗口操作。

> **QQ 构筑耗时已核对（2026-11-21，只读）**。11 月 20 日 20:26 至 21 日 10:28 的 4 条明确标为「构筑」的样本，从机器人入口到结果获 OneBot 确认约 30.8、60.2、104.9、122.8 秒。后两条等待共享统计锁 71.7 和 95.1 秒，期间前一个未分类任务持锁 103.6 秒。四条取数 11.5–24.2 秒，补录像索引 0.24–7.79 秒，拼图 0.04–1.25 秒，最终回复 OneBot 回执 2.95–6.16 秒。两条超 100 秒的样本首条提示回执超时，最终结果有回执，用户端实收未测。

## 2026-11-21｜QQ 前百构筑与构筑耗时排查

- 「前百构筑」按名次、选人后复用同一构筑处理。关键词分支先取全榜最新有效视角，冷查还计算该分支不使用的资格汇总；生产诊断窗口无明确标为 `top100_deck` 或 `top100_rank_build` 的样本，无法单独量化关键词和名次耗时。优先核对同库下省去资格汇总、减少构筑查询重复读和全库录像路径扫描的收益；队列继续约束重查并发，已有结果若要在队列前复用须先核对权限和失效规则。
- 只读对照线上诊断日志与调用路径，`service.py`、`statistics_build_detail.py`、`deck_naming.py` 生产 SHA256 前 16 位分别为 `bf97916c448efdc7`、`d614de0cfe76227c`、`81138a9d591d4151`。无运行代码修改、生产写入、重启或回滚项。

> **QQ 卡图预览提速已上线（2026-11-21）**。用户确认离线通过后正式部署。生产隔离专项再次通过，同一现网卡图 340,523 → 88,889 字节。空闲时仅重启 `ygo-qq`，PID 3709656 → 3713045，QQ online，8787 和 8788 均 HTTP 200。真实送达提速待自然样本。

## 2026-11-21｜QQ 卡图预览上线

- 生产 `bot/card_search.py` SHA256 前 16 位 `7f55f833326994f0`，原件备份于 `data/config-backups/qq-card-preview-20261121/card_search.py`。已推送并复核 GitHub `master` 为 `b8bdb2ac4e7d0657815d1bc00f02e0d5e9066dfd`，暂存区文件与生产 LF 归一化 SHA 一致。回滚及验证见 [预览图收尾](docs/wrapup/WRAPUP_QQ_CARD_PREVIEW_20261121.md)。
- 五小时额度自本轮优化开始 36% → 43%，累计约 7 个百分点。部署未改观测脚本，未主动向 QQ 发测试消息。

> **QQ 卡图预览提速已离线验证（2026-11-21，待授权上线）**。普通卡复用当前卡图来源并发送预览图。超先行按萌卡图源版本缓存预览，冷图先回详情和原图链接，后台补图。Windows 23 项回归及服务器隔离 OneBot 消息结构专项通过，真图样本 340,523 → 88,889 字节。未测实际 QQ 送达。用户要求离线通过后再确认是否立即重启，当前生产文件及进程未改动。

- 候选 `.tmp-ops/qq-card-preview-20261121/candidate/bot/card_search.py` SHA256 前 16 位 `7f55f833326994f0`，生产基线 `088ddd53c0495384`。五小时额度 36% → 39%，在用户授权的 10 个百分点内。上线须核对最新生产基线、备份并在空闲窗口只重启 `ygo-qq`，当前无生产回滚事项。
- 随后按现有 QQ 进程复核，累计 6 次查卡，3 次服务端确认的结果耗时分别约 1.825、3.599、3.727 秒，另 3 次 OneBot 约 8 秒回执超时，实际收件未知。查询处理 6 毫秒至 2.383 秒，发送排队 0–5 毫秒。卡图预览候选仍待确认，核对时五小时额度 41%，累计消耗约 5 个百分点。

> **QQ 查卡提速与详情对齐已上线（2026-11-21）**。萌卡精确命中和发售资料有效的百鸽精确命中可走本地。普通查卡直接发结果，超先行补齐类型及攻守。用户要求先比较日期来源，已确认两个生产 CDB 都无发售日期字段。

## 2026-11-21｜QQ 查卡提速

- 服务器隔离对照中，超先行按卡密 350 → 4.7 毫秒、普通卡发售缓存命中 457 → 1.5 毫秒。Windows 23 项回归和生产专项通过。只重启 QQ，PID 3706440 → 3709656，QQ online，双健康 200。真实带图送达耗时待自然验证。
- 生产 SHA256 前 16 位为 `card_search.py 088ddd53c0495384`、`service.py bf97916c448efdc7`、`refresh_superpre_cards.py af444c5b1105d604`、超先行快照 `21548fc1fc6b0a6f`。回滚按 [收尾](docs/wrapup/WRAPUP_QQ_CARD_FAST_20261121.md)，备份在 `data/config-backups/qq-card-fast-20261121/`。
- 已推送并复核 GitHub `master` 为 `0e4acae3d49f68d5ef5d3f875e68549baf0cea8a`。五个上线文件与暂存区 LF 归一化后的 SHA256 一致。发售批量接口仅做只读对照，未接入生产。
- 上线后的只读耗时复核有 4 次查卡。处理 6–1,330 毫秒，发送排队均约 0–1 毫秒，OneBot 一次 2.38 秒确认、三次约 8 秒回执超时，实际送达未知。同窗另有一条非查卡发送回执超时。观测未区分纯文字、原图或预览图，暂不能归因于卡图。此次无代码、生产文件或进程变更。

> **萌卡超先行卡每日同步及 QQ 查卡已上线（2026-11-21）**。服务器首次同步 201 张，systemd 每天北京时间 06:00 刷新，下一次 11 月 22 日 06:00。QQ 精确命中优先，百鸽的精确结果优先于同名萌卡数据。萌卡的精确结果可以优先于百鸽模糊结果，其余超先行候选可补进同一列表。

## 2026-11-21｜萌卡超先行同步与查卡

- 用户明确暂缓效果文本检索。复核线上 SHA、既有 QQ 重启时间和在线状态，卡名可以命中且详情显示效果文本，超先行快照按既定时刻刷新。此次复核无生产写入或再次重启。

- 服务器的 `ygo-superpre-refresh.timer` 已启用，服务以 ygo 执行 `/opt/ygobot/tools/refresh_superpre_cards.py`，从萌卡超先行页使用的公开 JSON 原子更新 `data/cache/superpre-cards.json`。异常输入保留旧快照。首次执行状态为 success，脚本、service、timer、快照 SHA256 前 16 位分别为 `c030487e209f8983`、`42dfa32fcb1c2b90`、`7cae2ee39daf1259`、`d27144cd907731d8`。桌面定时任务已撤销。
- `bot/card_search.py` 生产 SHA256 前 16 位为 `9ec0b0352c818fb8`，候选源在 `.tmp-ops/qq-superpre-search-20261121/candidate/bot/card_search.py`。本地及生产编译、专项查卡验证通过。旧本地回归中基线和候选均为 13 通过、2 项旧断言失败。百鸽卡密 100275009 返回 0，部署后服务器用实际来源按卡密、全名、多词三种方式均命中「高速咏唱」，有中文效果和萌卡卡图地址，样本卡图下载 HTTP 200。未主动发送 QQ 测试消息。
- 用户授权后在无录制、无 QQ 在途命令时只重启 `ygo-qq`，PID 3639154 → 3706440，QQ 恢复 online，8787 与 8788 均返回 200。QQ 回滚先核对线上最新文件，再恢复 `data/config-backups/qq-superpre-search-20261121/card_search.py`（`b63f09646062945a`）及属主，经授权择空闲重启。独立同步可用 `systemctl disable --now ygo-superpre-refresh.timer` 停用。

> **卡图与效果文本来源已核对（2026-11-21，只读）**。QQ 远程查卡可优先走百鸽，本地 YGOPro 卡库可兜底效果文本。卡图已有本地及 CDN 取源规则，百鸽也参与部分图号映射。依据本地冻结规则、近期查卡与卡图收尾文档核对。无代码或生产版本变更，无需回滚。

> **QQ「本月历史」别名已完成离线验证（2026-11-21，待部署）**。单发「本月历史」查已绑定的自己，带玩家名则查指定玩家，两种写法均走原有「当月历史」处理。

## 2026-11-21｜QQ 当月历史别名

- 候选在 `.tmp-ops/qq-current-month-alias-20261121/candidate/bot/commands.py`，SHA256 前 16 位 `0e5c7968071b0015`，生产基线 `6eed23104612a9a2` 已通过 SSH 只读核对。
- `py_compile` 和 7 项别名检查通过，覆盖省略玩家名、带空格的玩家名和群聊免 @。历史与 QQ 回归 16 项通过，1 项因本地缺少 matplotlib 跳过。
- 生产文件与进程未改动。本地回滚可恢复上述基线的 `commands.py`。

> **QQ 与网页名册读取减负已上线并推送（2026-11-21 01:31）**。替换两份文件后立即重启 `ygo-qq` 和 `ygo-web`。QQ 在线，8787 与 8788 均为 HTTP 200，名册接口 HTTP 200、预计算命中、100 人全覆盖。采集和 NapCat 保持原进程。GitHub `master` 已核对为 `8d5c0657b0fcc273b10229e6e3e6b74734496910`，运行文件暂存版本与生产 SHA256 一致。

## 2026-11-21｜共享名册减少重复读取

- 共享前百统计将四项诊断计数合并为一次扫描，名册及 QQ 前百饼图仅为最终选定的构筑补系列字段。同库系列标注从 21,006 个视角降到 100 个，名册和饼图结果相同。诊断同库四个计数相同，`rchar` 从约 234 MB 降到 117 MB。客户端可见群发恢复和物理读盘降幅待自然流量核验。
- Windows 与生产 Python 编译通过。补齐旧名册用例里的已确认首局字段，基线和候选各通过 9 项检查。重启时无录制，无在途 QQ 命令。QQ PID 3621691 → 3639154，Web PID 3565991 → 3639157。提交中的 `top100.py` 也同步了生产旧版已有的身份上下文复用入口。
- 生产 SHA256 前 16 位为 `statistics_dashboard.py 9f2afd4272f4d12b7`、`top100.py 57b8576ffc589b98d`。备份位于 `/opt/ygobot/data/config-backups/roster-shared-io-20261121/`，验证细节和回滚见 [收尾](docs/wrapup/WRAPUP_ROSTER_SHARED_IO_20261121.md)。
- 01:36:24 首轮线上定时预计算用新版本生成名册缓存，耗时 22.8 秒，100 人全覆盖并包含诊断和饼图。同期 QQ 在线、发送队列为 0，重启后已收 18 条入站与 5 次心跳，未发生业务群发。

> **QQ 群发复发条件复核（2026-11-21 01:18，只读）**。调高 NapCat 上限后，01:14:50–01:15:53 两次采样的直接扫描计数持平，但宿主 01:16:54 磁盘 I/O PSI full avg10 仍达 71.75%。10 秒采样内名册预计算物理盘读约 77–83 MiB，Web 约 47–62 MiB，采集也出现换页。故障早于当晚这轮名册预计算，现有证据指向多服务争抢资源，不能将故障单独归因于名册。当前规格下优先在同一数据快照查名册和 Web 读放大，用结果等价、物理读下降及压力窗口群发回执共同验收，并守住名册缓存 900 秒有效期。至 01:18:43 调整后有 67 条自然入站和 4 次心跳，仍无群发验收样本。本轮无生产变更、重启或新增回滚项，线上代码版本和容器配置沿用上一条。

> **QQ 群发回执超时已在线缓解（2026-11-21 01:14）**。01:03 起 13 次群发中，7 次等待 OneBot 回执超时，6 次返回成功。NapCat 同期也记录 `sendMsg` 超时。将 NapCat 内存上限由 450 MiB 调至 514 MiB，交换空间额度仍为 62 MiB。QQ 保持在线，实际群回复待自然业务验证。

## 2026-11-21｜QQ 群发超时处置

- 01:03、01:08–01:11 的系统采样同时出现明显内存和 I/O 等待，NapCat 多次逼近 450 MiB 内存上限。变更前 12 秒抽样记录 77 次触顶、5,245 页直接扫描。回执超时的消息实际是否送达未知，未补发。
- 01:14:33 使用 `docker update --memory 514m --memory-swap 576m napcat` 在线调整。调整前可用内存约 375 MiB。NapCat PID 7980、启动时间及重启计数保持，QQ、Web、采集进程 PID 均保持。QQ 状态 online、队列 0，8787 与 8788 健康均返回 200。01:14:52–01:15:52 五次采样中 NapCat 无新增触顶、直接扫描或 OOM，宿主可用内存 347–396 MiB。该窗口有自然入站、无业务发起群发。本轮未主动发测试消息。
- 生产代码未变，`qq.py`、`service.py`、`reliability.py` SHA256 前 16 位分别为 `af459a4b1e064f94`、`19092e582e0748e4`、`cc0c1d0b0f465a6a`。回滚前核对容器现行配置和内存占用，恢复命令为 `docker update --memory 450m --memory-swap 512m napcat`，随后复核进程、内存回收和 QQ 状态。
- 截至 01:16:47，调整后记录 36 条自然入站和 2 次心跳，发送队列为 0，NapCat 无新增 `sendMsg` 超时。该窗口仍无群发请求，尚无实际送达证据。

> **QQ 查询提示与处理并行已上线（2026-11-20）**。两项旧群聊录像回归改为在同一事件循环内等待后台结果，修正后基线和候选各通过 8 项群聊测试。服务器编译和提示阻塞时的并行烟测通过。经授权在无录制和无 QQ 在途命令时仅重启 `ygo-qq`，PID 3617475 → 3621691，QQ online，Web 和采集 PID 保持，双健康 200。线上 `service.py` SHA256 前 16 位 `19092e582e0748e4`，回滚见 [收尾](docs/wrapup/WRAPUP_QQ_JOB_LATENCY_20261120.md)。

- GitHub `master` 已核对指向 `5a865b81ad1905c2c7e5b0723b0582afb78ac7bc`。上传前核对七个运行文件的生产 SHA256 和暂存区 LF 归一化一致性，包含当前服务依赖的已上线骰子与上月历史代码。

> **QQ 慢查询发布与上传待办（2026-11-20）**。用户要求修复两项旧群聊录像回归后，一并部署、重启、上传和写收尾。先修正测试夹具，使它们在同一事件循环内等待录像后台任务并保留原断言，再用生产基线和候选分别验证。通过后核对线上最新文件、备份并择零录制无在途命令窗口只重启 `ygo-qq`。复核线上加载与健康，记录摘要和回滚，按 `master` 协作规则上传。本轮用量已到此前授权的 81% 上限，预计北京时间 11 月 21 日 00:14 刷新，未修测试、部署、重启或上传。

> **QQ 慢查询与提示并行的离线候选已验证（2026-11-20，未上线）**。查卡、历史、构筑、玩家资料、录像等原本在「查询中」提示的 OneBot 调用完成后才开始工作。候选在发送提示时启动查询，结果和合并转发仍等提示发送流程结束，原查询逻辑和统计锁保持。按近三小时样本，在忽略资源争用与后续发送排队的模型中，查卡 6 条预计中位节省 1.950 秒、最多 3.074 秒，历史 3 条中位 0.688 秒、最多 4.767 秒，唯一构筑样本预计节省 0.287 秒。其约 24.246 秒的构筑查询另待同库分段定位。

## 2026-11-20｜QQ 慢查询离线减时

- 候选位于 `.tmp-ops/qq-job-latency-20261120/candidate/bot/service.py`，SHA256 前 16 位 `19092e582e0748e4`，基于与生产摘要一致的 `ff65b5a52380da60`。Python 3.9 和 3.14 编译，7 项并行专项、17 项历史及 QQ 回归、5 项骰子专项通过。另有 26 项 QQ 发送、时间线和群聊回归中 24 项通过，2 项群录像用例在基线与候选中均因未等后台结果而失败。新增录像专项等候后台任务并通过。
- 骰子离线回放仍处理 5/5、重复事件仍去重。空闲模拟 1,000 次从机器人分发至传输 p95 约 1.181 毫秒。23:20 的线上样本主耗时在机器人收到之前及 QQ 最终送达，离线样本不能证明用户看到结果在 1 秒内。
- 五小时用量授权前 73%，本轮验收时 78%。本轮未写生产或重启，无在线回滚事项。后续部署须重新核对生产基线并备份 `bot/service.py`，经授权择空闲重启 `ygo-qq`。

> **QQ 命令压耗时离线验收待做（2026-11-20）**。用户要求继续降低骰子耗时，并把其他命令纳入离线验证。先用既有真实时间戳回放入口延迟、发送回执超时及连发样本，再按已分发命令的排队、处理和发送耗时找瓶颈，优先处理样本支持且可离线复现的部分。普通群消息的到达耗时不能代替其他命令的端到端耗时。五小时额度已到 73%，超过此前授权的 68% 上限。本轮只确认用量并交接，未执行离线测试、改代码或部署。额度预计北京时间 11 月 21 日 00:14 刷新。

> **骰子入站延迟对照（2026-11-20，只读）**。23:19:20–23:21:30 的 5 条私聊骰子入口估算中位 5.839 秒，最长 10.151 秒，4 条超过 2 秒。同窗 7 条普通群消息中位 0.767 秒，最长 1.156 秒，记录两次心跳。样本的会话和消息内容均不同，不能据此断定私聊普遍慢。下一步用同一发送端、同一指令对照群聊和私聊，再按原始消息时间、NapCat 入站、机器人入口、OneBot 发起和用户可见时间定位。此轮无生产变更或重启。

> **骰子上线后 23:20 实测（2026-11-20，只读）**。用户确认五条私聊骰子收到五条回复。生产接收并发起五次发送，入站丢弃为零。OneBot 消息时间至机器人入口估算为 0.885、2.929、5.839、10.151、6.659 秒，入口至发起发送均约 4–10 毫秒，发送排队为 0.204–3.160 毫秒。五次发送中两次 API 确认、三次等待确认超时，用户实收全部结果，说明确认超时不能作送达失败计数。按五条同序入站与容器日志对照，NapCat 的入站记录至机器人入口约 0.025、0.011、0.758、1.234、2.020 秒，其余大部分估算入站延迟已在 NapCat 记录前出现。NapCat 日志记录时间及 OneBot 原始消息时间各有局限。真实端到端 1 秒目标尚未达到。本轮无生产变更或重启。

> **QQ 骰子连发与入站观测已上线（2026-11-20）**。独立骰子消息各自入队，同一事件重投去重。骰子保留全局 1 秒发送间隔并免除同会话 2 秒限制。报表新增入站丢弃和入口延迟。生产旧日志回放检出 2 条骰子及 3 条无法按命令归类的限频丢弃。

## 2026-11-20｜骰子连发部署

- 服务器 Python 3.12 编译和 5 项模拟专项通过。零录制、无在途 QQ 命令时仅重启 `ygo-qq` 一次，PID 3612502 → 3617475，QQ online，Web 和采集 PID 保持，8787 与 8788 均 200。真实 QQ 端到端 1 秒目标待验证。
- 生产 SHA256 前 16 位 `qq.py af459a4b1e064f94`、`reliability.py cc0c1d0b0f465a6a`、`qq_diagnostics.py c8b2e4c0d560a8e8`、`watch_card_precompute.py 967663dfc9284821`。备份位于 `/opt/ygobot/data/config-backups/qq-dice-burst-20261120/`，回滚按 [收尾文档](docs/wrapup/WRAPUP_QQ_DICE_BURST_20261120.md)。未推送。

> **骰子已在离线候选中免除同会话 2 秒发送间隔（2026-11-20，未上线）**。按用户更正，骰子只受全局 1 秒发送间隔，普通回复仍受同会话 2 秒间隔。五条同会话骰子在模拟时钟第 0、1、2、3、4 秒发起，随后普通回复在第 6 秒发起。5 项专项和编译通过，空闲路径 1,000 次模拟 p95 0.580 毫秒。更新后的候选 SHA256 前 16 位为 `qq.py af459a4b1e064f94`、`reliability.py cc0c1d0b0f465a6a`，其余两个候选文件沿用上一条记录。本轮无生产文件写入或重启。

> **QQ 骰子连发和观测的离线修复已验证（2026-11-20，未上线）**。按 23:02 的五个到达时间回放，旧版接收 2/5，候选接收 5/5，同一消息 ID 重投仍去重。骰子在保留全局 1 秒、同会话 2 秒发送间隔的前提下，最多 8 条并行等待 OneBot 确认，前一次确认不会阻塞后续骰子的可用发送时点。报表增加入站丢弃原因、旧日志无法归类的丢弃、事件原始时间到机器人入口的估算延迟和命令处理结果。

## 2026-11-20｜骰子连发及 1 秒目标离线验收

- 5 项专项、18 项 QQ 发送和时间线回归、17 项历史与 QQ 回归通过。Python 3.9 和 3.14 编译通过。空闲路径从机器人分发到模拟 OneBot 传输写入，1,000 次 p95 0.636 毫秒，最大 1.621 毫秒。模拟同会话五条连发在 0、2、4、6、8 秒发出，发送确认可乱序。真实消息在到达机器人前的延迟和 QQ 端实际送达仍未验证。
- 候选及复现位于 `.tmp-ops/qq-dice-burst-20261120/`。候选 SHA256 前 16 位为 `qq.py 8c134024da14bdc3`、`reliability.py 081d474821db693a`、`qq_diagnostics.py c8b2e4c0d560a8e8`、`watch_card_precompute.py 967663dfc9284821`。
- 按用户授权使用五小时额度 60% → 64%。本轮为离线交付，未改生产文件、未重启、未产生线上回滚事项。上线前重新核对生产基线并保留备份，经授权空闲时重启 `ygo-qq` 后核对状态与健康。

> **QQ 骰子离线修复待验证（2026-11-20）**。用户要求离线测试并修复连发无回复。复现 23:02 的消息到达时间，检验不同消息 ID 的骰子请求不被同文案去重吞掉、同一事件重投仍去重、原有发送限频，以及入站延迟和丢弃的报表计数。区分机器人可控的入站处理与发送等待，以及消息到达机器人前的延迟。用量仍为 60%，本轮按项目停止线只交接，未改代码、未运行修复测试。配额页面显示北京时间 11 月 21 日 00:13:54 刷新。

> **QQ 观测漏计入站丢弃（2026-11-20，待改）**。现有回放从 `command_timeline_start` 建立命令样本，入站 `message_ignored` 的限频事件没有命令类型。下一轮先让只读脚本按时间窗口统计限频、事件去重和分发容量丢弃，旧日志中的未知命令类型单列。再让机器人为已识别命令的丢弃事件记录操作类型和原因，仅保留诊断字段，不记录消息正文或账号。在 OneBot 事件提供可信消息时间时记录入口延迟，无时间戳的事件单列。报表按实际观察到的事件计数，无法单靠机器人日志统计从未到达的请求。23:02 窗口验收以 2 次骰子进入处理、3 次同批限频为参照，旧日志不能自动把三次限频归类为骰子。五小时用量已到 60% 停止线，本轮只核对和交接，未改脚本或生产。

> **QQ 骰子连发复核（2026-11-20 23:02，只读）**。23:02:15 的私聊骰子两侧日志都及时记录，NapCat 同秒记录 4 点，OneBot 确认约 4.59 秒。后四条在机器人的 WebSocket 日志集中于 23:02:28.618、28.662、33.564、33.566；第一条分发并在约 1.06 毫秒后发起发送，另外三条被入站 `command_rate_limit` 丢弃。NapCat 于 23:02:35 记录 5 点，23:02:36 返回成功。默认按到达机器人时间执行 0.8 秒请求冷却和 8 秒同指令去重。证据定位到入站延迟和去重，延迟的具体上游环节尚未定位。QQ 仍 online，队列为 0，本轮未改生产文件或重启。

> **QQ 上月历史与骰子发送排队调整已上线（2026-11-20）**。按北京时间只接受上一个月的数字月份，11 月发 `10月历史 [玩家名]`，1 月可发 `12月历史` 查上年 12 月。省略玩家名查已绑定的自己。回复沿用当月历史的场次、胜率和积分图，分数取该月最后一场结算分，历史排名显示暂未取到。骰子在原发送间隔满足后可与一条普通回复同时等待 OneBot 确认。

## 2026-11-20｜QQ 上月历史与骰子发送

- Windows Python 3.9 和 3.14、生产 Python 3.12 编译通过。13 项历史和 QQ 回归、4 项上月专项，以及本地和生产模拟 OneBot 均通过。覆盖跨月跨年、翻页、缓存、群聊免 @、私聊、同会话限频、图片失败回退、回执乱序和骰子确认超时。真实群内送达耗时待自然使用观测。
- 补跑的 13 项发送和时间线测试中 12 项通过，重连退避的同一断言在原生产基线和候选均失败。
- 经用户授权及零录制、无 QQ 在途命令检查后仅重启 `ygo-qq` 一次，PID 3605556 → 3612502，QQ 状态 online，Web 和采集 PID 保持，8787 与 8788 健康均为 200。未推送。
- 线上 SHA256 前 16 位为 `commands.py 6eed23104612a9a2`、`help.py 94cce1579d54a90c`、`player_history.py 275b11778c67943e`、`qq.py dfcf2682eb4cb947`、`reliability.py e3967138986bb313`、`service.py ff65b5a52380da60`。逐文件核对并备份至 `/opt/ygobot/data/config-backups/qq-history-dice-20261120/`。回滚前核对现行文件，恢复六份备份及原属主，编译后经授权择空闲重启 QQ，复核 online 与双健康。候选、验证和部署日志均在 `.tmp-ops/qq-last-month-history-20261120/`。

> **QQ 骰子发送排队已离线验证（2026-11-20）**。现行队列和本地原型分别重放 18 次样本中的 3 个有在途发送的场景。按同群假设，查卡超时时骰子排队从约 6.675 秒降至 0.397 秒，少 6.278 秒。两次骰子等骰子仍分别排队约 1.17 和 1.01 秒。QQ 线上版本不变。

## 2026-11-20｜骰子发送排队离线验证

- 用生产 `OutboundGate`（SHA256 前 16 位 `ab626ee70c211646`）与仅骰子额外允许一个在途发送的原型对比。回放不含会话 ID，两种假设均跑。同群原队列还原值与线上记录相差不超过 3.1 毫秒，异群时查卡样本的模拟排队接近零。收益只计进入 OneBot 调用前的等待。
- 保留全局 1 秒、同会话 2 秒间隔，含图片失败后的回退尝试。验证同请求成功去重、同点数不同请求、超时不重发、取消释放容量。用生产 `qq.py`（`fd61630d3364bf30`）和模拟传输验证不同请求的乱序确认、旧确认迟到及超时后仍可继续。真实 NapCat/QQ 在两个发送在途时的表现待验证。
- 本地脚本及结果在 `.tmp-ops/qq-dice-queue-trial-20261120/`，脚本 SHA256 前 16 位 `0b2746290d2ef10b`，结果 `bd9816f2d91bbf8a`。Python 3.14 编译、回放和模拟通过。仅离线实验，无生产应用文件改动、发送、重启或新增回滚事项。五小时共享用量 49% → 53%。

> **QQ 骰子样本复核（2026-11-20 22:32，只读）**。22:10 至 22:32:25 共有 18 次，16 次确认、2 次未确认。15 次发送排队不超过 2.004 毫秒。仅 1 次被其他命令的在途发送拖住 6.68 秒，另 2 次在另一条骰子发送期间入队，等约 1.01 和 1.17 秒。现有样本足以做离线验证，尚不足以判断线上调整共享发送队列的收益。

## 2026-11-20｜骰子扩样后评估

- 16 条确认样本中，OneBot 返回耗时中位数 1.21 秒，最长 4.35 秒。两次确认超时中，一次几乎无排队。生产全局发送间隔 1 秒、单会话间隔 2 秒，两次相邻骰子的等待须结合会话间隔判断可节省部分。回放在 `.tmp-ops/qq-latency-observation-20261120/replay-latest.json`。
- 本轮只读，生产版本、服务与回滚事项无变更。

> **QQ 发送延迟观测已更新（2026-11-20）**。现有 `tools/watch_card_precompute.py` 新增只读回放，可按命令与时间窗列出接收至入队、排队时在途发送、OneBot 返回及未确认次数。生产窗口回放重现 3 次骰子和 2 次超时。QQ 发送行为保持原样。

## 2026-11-20｜QQ 延迟分段观测

- `--qq-latency-since` 和 `--qq-latency-until` 接受含时区偏移的 ISO 时间，`--qq-operation` 默认 `roll_dice`。回放当前和轮转日志，原观察状态和定时行为不变。用法见 [QQ 卡顿专题](docs/topics/BOT_FREEZE_TODO_20261110.md)。回放证据位于 `.tmp-ops/qq-latency-observation-20261120/replay.json`。
- Windows Python 3.14 和 Linux Python 3.12 编译、跨压缩轮转、未写完 JSONL、筛选和超时专项通过。旧 `--status` 输出逐字节一致。安装后回放原窗口，三次排队分别 6677.911、1.334、0.752 毫秒，前两次 OneBot 超时、第三次首条确认 1289.78 毫秒。首次入队时在途的查卡发送也超时。API 超时未确认实际是否送达。
- 线上 SHA256 前 16 位 `ea413589097e6e137`，原件在 `/opt/ygobot/data/config-backups/qq-latency-observation-20261120/watch_card_precompute.py`。回滚时核对现行文件，恢复备份和属主并编译，无需重启。QQ、Web、采集 PID 保持，8787/8788 健康均 200。未推送。五小时共享用量 45% → 47%。

> **QQ 骰子真实延迟复核（2026-11-20，只读）**。用户发出指令至收到结果约 16 秒。NapCat 日志中入站到结果记录相隔 16.28 秒。机器人收到后约 11 毫秒进入发送队列，一条查卡消息的 OneBot 调用仍在途，骰子等待 6.68 秒。随后自己的 OneBot 调用等了 8.00 秒没有收到确认，群内实际已收到。另一次骰子只排队 1.33 毫秒仍超时，第三次被机器人确认送达约 1.29 秒。NapCat 同时段记录两次 sendMsg 超时。

## 2026-11-20｜QQ 骰子真实回复慢

- 证据来自 `data/logs/qq-diagnostics.jsonl` 和 NapCat 容器日志。当前共享发送队列保留发送间隔并串行等待 OneBot，前一条发送超时会拖延下一条。同次观测也出现空队列时发送超时。下一步若改共享发送队列，需先验证现有限频、重复回复防护和异常处理，并评估对其他 QQ 命令的影响。
- 本轮只读，生产文件及版本未变更，无重启或新增回滚事项。

> **QQ 骰子已上线（2026-11-20）**。`骰子` 和 `掷骰子` 随机掷出 1 到 6 点，走现有 QQ 发送路径，绕过统计队列、工作线程和读库。经维护者授权，在无录制和无 QQ 在途指令时只重启了 `ygo-qq`，新进程已在线。

## 2026-11-20｜QQ 骰子

- 以 SSH 只读获取并核对的生产源码为基线，候选和验证在 `.tmp-ops/qq-dice-20261120/`。候选和生产 SHA256 前 16 位为 `commands.py 3155d04a4c6d02d4`、`help.py 0f036a1ca2b71e9e`、`service.py a7ae898527cd5f74`。
- Python 3.9 和 3.14 编译、8 项相关回归及骰子专项通过。覆盖免 @ 群聊、@ 机器人、私聊、权限、同点数连续回复和重复事件去重。1,000 次本地模拟从 QQ 分发到模拟发送的 p95 为 0.042 毫秒。此值未计生产发送限频、NapCat 和 QQ 网络耗时。完整可靠性套件的 3 项重连退避断言在生产基线和候选中均失败。
- 线上 Python 3.12 编译及两种指令的模拟发送均通过。首次校验因手填摘要前缀长度不符，在写入前退出，改用本地文件自动取摘要后通过。已逐文件对照并备份原件，部署文件与候选字节一致，`ygo-qq` PID 3538422 → 3605556，Web 和采集 PID 保持，8787 与 8788 健康检查均为 200。真实 QQ 消息耗时待自然使用验证。

- 回滚前核对线上现行文件，从 `/opt/ygobot/data/config-backups/qq-dice-20261120/` 恢复三个原件及属主，编译后经授权择空闲重启 `ygo-qq`，复核 QQ 在线及双健康。未推送 GitHub。

> **网页等待告警归因与卡片候选分段观测已部署（2026-11-20）**。同一 `refresh_id` 的等待轮询合并为一个任务。回环部署验证请求单独计数，真实任务等待达到 60 秒、后台失败或窗口内达到 5 个等待任务仍告警，原有前台等锁分类保留。卡片候选记录资格、读卡表、名称索引、组装和总耗时，跳过该接口不使用的资格诊断计数。

## 2026-11-20｜网页等待告警与卡片候选观测

- Windows 和服务器编译及 6 项告警专项通过。回放 16:49 生产窗口，旧版 11 次等待触发告警，新版全部识别为部署验证请求。服务器 5 项卡片回归通过，含同数据的完整候选结果与过期结果对比，以及 5 个计时字段断言。未主动触发线上冷算，新计时待真实查询样本。
- 两个文件部署前逐字节对照在线原件并备份。巡检按现有短时定时器自然加载。经授权确认零录制和网页空闲后仅重启 `ygo-web`，PID 3562432 → 3565991，QQ 和采集 PID 保持，8787、8788 和公网 HTTPS 健康均 200。生产 SHA 前 16 位 `healthcheck.py e1d5bce86436a94b`、`statistics_card_overview.py 16f1e257afe8c143`。
- 回滚前对照现行文件与 `/opt/ygobot/data/config-backups/web-pending-20261120/` 中对应原件，恢复文件与原属主并编译。巡检脚本下一次定时自然加载，卡片候选须经授权择空闲重启网页。候选、回放和部署脚本在 `.tmp-ops/web-pending-20261120/`，未推送。录像冷算和全局锁减负待同库验证，当前版本没有调整录像查询。

> **网页等待后台结果告警复核（2026-11-20 16:52，只读）**。16:49 告警的 11 个等待响应全部来自部署烟测（录像 10 次、卡片候选 1 次）。两项任务都已产出，16:50:43 鉴权复测均为 200。录像计算 92.83 秒、持全局查询锁 92.78 秒，其中资格 54.05 秒、对手数据 17.95 秒、命名 15.80 秒。卡片候选排队 34.55 秒，计算 77.87 秒。建议按后台任务关联验收及区分自有探测告警，优先缩短录像资格链路和全局锁占用。五小时用量 69%，本轮只读复核与交接，无部署、重启或新回滚事项。

> **网页录像筛选 500 与卡片候选未调度已修复（2026-11-20，已部署）**。16:39 告警由录像筛选 1 次 500、卡片候选 5 次 503 触发。线上只读复现确认录像筛选传入生产 `eligible_views` 缺失的参数。修复补齐同次查询的身份与来源上下文接口。无可用快照的卡片候选进入既有有界队列，首次计算仍可能返回带重试提示的 503。

## 2026-11-20｜网页录像与卡片候选修复

- Windows Python 3.14 和生产 Python 3.12 编译通过，两地各通过 34 项回归，覆盖筛选、录像归档、结果等价与队列繁忙时冷候选入队。初次测试混用了旧本地依赖，补齐生产依赖及服务器测试夹具后通过。
- 经授权确认零录制、网页 worker 空闲后仅重启 `ygo-web`，PID 3528183 → 3562432。启动中一次探测遇到端口尚未监听，随后 8787、8788 与公网 HTTPS 健康均 200。QQ 与采集 PID 保持。
- 线上鉴权复测两接口最终均返回 HTTP 200，录像筛选返回 2,000 条、卡片候选返回 1,096 条，均读到刚生成的快照并标记 stale。录像冷算 92.83 秒，卡片候选排队 34.55 秒后计算 77.87 秒。冷算期间烟测仍产生带重试提示的 503，历史玩家搜索与单卡使用查锁超时另有记录。五小时共享额度 42% → 63%，收尾后停止扩展。
- 生产 SHA256 前 16 位 `top100.py 6c8af3c4ce953bde`、`statistics_refresh.py d5aa12085e1b3e5f`。回滚前核对现行文件与实际备份 `/opt/ygobot/data/config-backups/web-api-errors-20261120/`，恢复两份文件及属主，编译后经授权择空闲时重启网页并检查健康。候选和验证脚本位于 `.tmp-ops/web-api-errors-20261120/`，未推送。

> **管理员版 PC 观战器 v1.6.5 布局修复（2026-11-20）**。保存设置固定在右上角，下载路径输入框优先让出宽度给浏览和恢复默认。帮助窗口为按钮预留底部空间，主窗口为导航预留宽度，录像库横向空间不足时将下载操作另起一行，玩家查询预留提交按钮的位置。

## 2026-11-20｜设置主按钮及高 DPI 回归

- 单独发送 `exports/MoeCardWatch-Admin-v1.6.5-update-win64.exe`（3,485,696 B，SHA256 前 16 位 `0bcf75fa1fc1fc8c`，内置主程序 `3f940b61da6ce0a2`）。v1.6.2、v1.6.3、v1.6.4 三套独立旧版副本分别实测更新和启动，配置、自定义下载目录内的测试录像和运行库校验一致。回滚时退出并将更新自动备份的 `MoeCardWatch.exe.*.bak` 复制回 `MoeCardWatch.exe`。
- 编译及 36 项回归通过。新用例在 Tk 200% 缩放下检查设置两个标签页、最小窗口的主界面、帮助、录像库和玩家查询的按钮尺寸与可见性。仅改 Windows 客户端布局，线上服务无部署或重启。五小时共享额度 36% → 40%。

> **管理员版 PC 观战器 v1.6.4 已复测并打包（2026-11-20）**。后续沿用此产品名。v1.6.2 和 v1.6.3 可用独立更新 EXE 原地升级，配置、录像、日志和下载目录原样保留。修复录像库跨页勾选、批量下载停止、传输中途断线重试、玩家查询重复提交和停止观战阶段提前结束等问题。

## 2026-11-20｜管理员版 PC 观战器回归与增量交付

- 老用户发 `exports/MoeCardWatch-Admin-v1.6.4-update-win64.exe`（3,379,200 B，SHA256 前 16 位 `74527fb5ef8dd822`）。关闭观战器，把更新 EXE 放在旧版程序旁边，运行后选择旧版目录。更新程序校验原 EXE 和配套运行文件，替换前保留备份。回滚可关闭程序，将同目录的 `MoeCardWatch.exe.*.bak` 复制回 `MoeCardWatch.exe`。后续兼容更新用 `clients/MoeCardWatch/build_update.py` 生成。
- 新安装用 `exports/MoeCardWatch-Admin-v1.6.4-win64.zip`，SHA256 前 16 位 `6eb7fcfedd8a6d7e`。新旧运行文件不兼容时使用完整包。
- Windows 11 上 Python 编译和 35 项回归通过，覆盖本地模拟服务的登录、并发任务、上传、停止及上报，Tk 设置、日志、玩家查询和录像库操作。验证完整 ZIP 启动及两版旧包更新、运行中拒绝、缺文件拒绝、重复执行、旧程序回滚。升级前后配置、录像、运行文件及外部下载目录逐文件校验一致。线上公开健康 200，真实萌卡账号及鉴权后的远程接口尚未实测。仅在独立副本验证，生产服务未重启，五小时共享额度 23% → 35%。

> **Windows 观战助手 v1.6.3 已打包（2026-11-20）**。主窗口集中显示观战状态、任务和日志，提供账号管理入口。设置包含连接与账号、下载与常规。支持连续添加账号、验证全部账号、选择录像库下载目录或恢复默认。路径按下载批次固定，旧配置默认沿用 `data/downloads`。

## 2026-11-20｜Windows 观战助手设置与界面

- 交付 `exports/MoeCardWatch-v1.6.3-win64.zip`，SHA256 前 16 位 `857a0ab3b891bebf`。Windows Python 3.14 编译、26 项单测、隔离窗口的设置和账号操作、模拟跨批次下载路径、ZIP 完整性和解压后的 EXE 冒烟通过。现有双账号并发用例首次断言失败，复跑通过。实际萌卡登录及远程下载未实测。
- 旧 ZIP SHA256 前 16 位仍为 `481b8f1ba8c36475`，可直接用旧包回退。使用已有配置时建议先备份 `data`。旧版使用其原默认下载目录，新目录内已下载文件可在原目录查看。本轮无生产部署或重启，五小时共享额度 4% → 22%。

> **QQ 最新单局换备已部署（2026-11-20）**。每个对手卡组各取最新可比较的先攻与后攻 Side，单局与同场首局比较。零录制、无 QQ 在途时仅重启 ygo-qq（3537246 → 3538422），QQ 在线、双健康 200。真实命令待验。[收尾](docs/wrapup/WRAPUP_LATEST_SIDE_20261120.md)

## 2026-11-20｜最新单局换备部署

- 代码 `794ad65`、收尾 `e61d9f0` 已推送 master，远端核对一致。连同候选开发，五小时共享额度 86% → 93%。
- 生产 SHA 前 16 位 `service.py 9b9fadd799e91148`、`statistics_side_recent.py 337993d45b6ce38d`。回滚先核对生产，恢复 `data/config-backups/latest-side-20261120/` 两份实际备份及属主，经授权择空闲重启 QQ。20 项回归、单局选择和 QQ 入口专项通过。

> **QQ「换备」改按最新 Side 单局（2026-11-20，本地已改）**。每个具体对手卡组在现有 28 天当前构筑、对手前 200、按场次取前 6 的范围内，按换边局自身时间及座位独立选最新可比较的先攻和后攻，逐局使用同场首局差分。输出时间、局次和全量换入／换出张数，缺方向提示暂无可用录像。QQ 用新参数，网页最近五场沿用默认参数。Windows 与服务器 Python 3.12 编译、20 项现有测试及最新单局专项通过；实际 QQ 命令入口模拟通过。候选 SHA 前 16 `service.py 9b9fadd799e91148`、`statistics_side_recent.py 337993d45b6ce38d`，候选与验证在 `.tmp-ops/latest-side-20261120/`，已核对生产基线。额度读数 86% → 89%。本轮仅授权修改，尚未安装、重启、提交推送；暂无生产回滚。

> **QQ「换备」并发修复已部署；最新 Side 单局口径待实施（2026-11-20）**。零录制、无 QQ 在途时仅重启 ygo-qq，3369614 → 3537246，在线、双健康 200。旧共享字典迭代异常复现，候选在本地和服务器 Python 3.12 的 20 项系列和换备测试通过。用户要求按具体对手卡组分别给出最近一局先攻 Side 和最近一局后攻 Side，逐局和同场确证首局对比，保留当前构筑及对手资格，缺槽如实显示。现有多局聚合仍在，先后攻按各自换边局实际座位。新口径待开发，五小时共享读数 74% → 85%，较本轮 10 个百分点上限多约 1。

## 2026-11-20｜换备并发修复部署

- `card_series.py` 生产 SHA256 前 16 `8435f8f52d864953`，旧 `d04dc012062a9a30`。先核对生产差异，恢复实际备份 `data/config-backups/card-series-race-20261120/card_series.py` 及属主，经授权在空闲时重启 QQ。Web 和采集未重启，不能视为已加载修复。首次部署脚本的旧摘要前缀多一位，校验退出后修正并复测部署。未推送，线上报错无完整堆栈，真实换备请求待验。

> **QQ「换备」字典并发异常（2026-11-20，本地候选）**。13:33:28 慢命令处理失败，`side_plan` handler 57.83 秒。线上仅有 RuntimeError 文本，无完整堆栈。旧版系列标注落盘遍历共享字典时插入条目，可复现同样的异常。候选以加锁快照落盘、每次查询独立分块数据、独立临时文件替换。Windows 与服务器 Python 3.12 均复现旧行为，候选通过并发时序复现和 20 项 Cache／换备回归。候选 SHA 前 16 `8435f8f52d864953`，生产原件 `d04dc012062a9a301`。候选在临时目录，等待维护者授权在零录制、无在途时重启 QQ。未写线上文件、重启或推送，暂无回滚。

> **强制卡报预计算改为高压力时让行（2026-11-20，已部署）**。12:10 强制预计算与 QQ 183.5 秒心跳间隔、540.21 秒胜率长尾重叠。运行时 I/O PSI full 中位 69.0%，结束后 15 分钟为 13.5%。本轮只改 `tools/precompute_card_report.py`，`--force` 仍跳过缓存年龄限制，启动、卡报及矩阵每个子任务均遵守原有 I/O、内存、负载守卫。仅处理一处有证据的资源争用，发送超时与自然指令延迟仍须跟踪。

## 2026-11-20｜强制预计算让行

- 生产 SHA256 前 16 `9cc457ac3fc515ec`，原件备份 `/opt/ygobot/data/config-backups/precompute-guard-20261120/precompute_card_report.py`。本地和服务器 Python 编译、隔离验证高 I/O、低内存、低压可进入及阶段间压力变化通过。初次 Windows 验证夹具未适配 os.nice，补齐模拟后通过。脚本已逐字节核对，QQ 与 Web PID 不变，双健康 200。强制定时器下次 20:10 按新脚本执行，未主动跑生产预计算；无 QQ 链路变更，未推送。本轮获追加额度后账户读数 69% → 72%。
- 回滚先核对线上脚本，再恢复上述实际备份及属主，编译验证即可。下一轮定时执行自然加载脚本，无需重启。

> **QQ 卡顿复核（2026-11-20 13:33，只读）**。过去 24 小时 OneBot API 200 次、错误 11 次。12:10 后的一笔单卡胜率首次回执 0.47 秒、最终 540.21 秒，统计锁内 537.36 秒，其中前 200 资格 204.83 秒、热门卡组 247.29 秒；12:15:30 至 12:18:34 心跳间隔 183.5 秒。强制卡报预计算绕过资源守卫并于 12:10:00–12:21:55 运行，同窗 I/O PSI full 中位 69.0%、内存 full 21.4%、最低可用 157 MiB，结束后 15 分钟内对应中位 13.5% 和 0.4%。重叠支持资源争用，尚不能确认单一来源。13:33 QQ PID 3369614 在线，Web 健康 200。计划优先给强制预计算保留压力让行，再用自然命令验证；五小时用量 64% 超过保留线，等待维护者额度决定。未修改代码、定时器或重启，无新版本和回滚事项。

> **QQ 分享链接已切换 HTTPS（2026-11-19）**。SSH 恢复，零录制且无 QQ 在途指令时仅重启 ygo-qq，3336297 → 3369614，新进程在线。统计、录像链接生成隔离验证均用 HTTPS，HTTP 和 HTTPS 健康 200。真实 QQ 指令待自然验收。

## 2026-11-19｜QQ 分享地址启用 HTTPS

- 只更新生产 `config.json` 的 `share.public_base_url`，SHA256 前 16 位 `68650e6e4ecfb00b`。回滚前核对现行配置与备份 `data/config-backups/qq-https-20261119-ktteb_jl/config.json`，恢复对应配置值，经授权择空闲重启 ygo-qq，核对新进程在线和双入口健康。

> **SSH 握手故障复核（2026-11-19）**。维护者确认入方向 SSH 规则已允许当前地址。客户端成功建立 TCP 22 连接，发出本地 SSH 版本后、收到服务端版本前连接被重置。公网 HTTPS 健康 200。待从 ECS 控制台查看 SSH 服务和日志，本轮无生产变更或回滚事项。

> **QQ 切换 HTTPS 已授权，待恢复 SSH（2026-11-19）**。再次通过 SSH 别名检查，TCP 22 握手仍被重置，当前会话查询的公网 IPv4 与上轮一致。公网 HTTPS 健康 200。本轮未改配置或重启，无生产回滚事项。恢复 SSH 后须重新核对实时录制数和 QQ 在途命令，再切换并重启 ygo-qq。

> **免费公网 HTTPS 已上线（2026-11-19）**。现有公网 IPv4 的 TCP 443 由 Nginx 提供统计及录像分享，Let’s Encrypt IP 短期证书当前有效至北京时间 2026-11-26 09:41，未新增付费资源。保留 8787 及 QQ 原有链接配置，未重启业务服务。公网证书校验通过，健康 200；临时链接实测首页、排名、设备页 200，撤销后 410。

## 2026-11-19｜公网 HTTPS 和续期

- ACME 客户端为 `/opt/ygobot-acme/acme.sh` 3.1.7，使用 TCP 80 的专用 HTTP-01 路径及 Let’s Encrypt `shortlived` 配置。续期 timer 已启用，每六小时检查；手动启动返回尚未到续期时间，首次实际换证待观察。换证后由部署钩子执行 `nginx -t` 和平滑重载。
- 线上配置 SHA256 前 16 位，HTTPS 站点 `2dbe8aabdcba6338`、续期 service `574d13c9819d7137`、timer `a488729603c054ac`。原 8787 配置 `36b666b0e0678a4f`。回滚时停用续期 timer，将 `/etc/nginx/sites-enabled/ygobot-https` 和 `/etc/nginx/conf.d/ygobot-acme-http.conf` 移至 Nginx include 路径之外，再经语法验证平滑重载。
- 本机到公网 HTTPS 健康接口一次抽查，首请求 218 ms，连接复用后 52 ms。该数据只验证连接复用，未做业务查询基准对比。五小时窗口读数 61% → 62%。

> **免费 HTTPS 续做至证书签发（2026-11-19）**。SSH 已恢复，公网 TCP 80 验证文件读取成功。新增 Nginx ACME 专用配置 SHA256 前 16 `f2ae9075f9868dc9`，其他 80 路径返回 404。原统计入口健康 200。Certbot 5.9.0 请求 CA 超时；acme.sh 3.1.7 完成免费 CA 账户注册，后续请求挂起，已中断挂起的 curl。尚无证书、443 监听、自动续期或 QQ 地址切换，未购买服务。五小时窗口已用 60%，按保留线交接。回滚时停用新增 `/etc/nginx/conf.d/ygobot-acme-http.conf`，经 `nginx -t` 后平滑重载。

> **零费用 HTTPS 实施受阻（2026-11-19）**。已获维护者授权。公网统计健康 200，生产 SSH 两次连接超时，当前会话无可用阿里云控制台管理通道。待恢复服务器管理访问并核对 80/443 入站。未签发证书或修改生产配置，无费用变化及回滚事项。

> **零费用 HTTPS 前置检查（2026-11-19）**。维护者要求长期无额外费用。Let’s Encrypt 公网 IP 证书签发及续期免费，需自动续期。服务器临时监听 80、443 时，外部访问两端口均超时。临时监听已退出，统计 8787 健康 200。待核对云侧入站规则，无签发、付费开通、生产配置变更或回滚事项。

> **卡报筛选和事实读取减负已部署（2026-11-19 16:43）**。依用户授权，首次状态检查未通过后等待下一空闲窗口，确认零录制及 Web worker 空闲，仅重启 ygo-web（3336299 → 3345719）。Web、QQ、采集 active，8787/8788 均 200，QQ 与采集 PID 保持。候选在生产 Python 3.12 编译、30 组完整同库对照、400 视角缓存交替及读取专项均通过。首次启动探测遇到端口尚未监听，随后双健康通过。部署后首次只读复核尚无新自然卡报样本。

## 2026-11-19｜卡报读库减负部署

- 生产原件备份 `/opt/ygobot/data/config-backups/card-report-read-speed-20261119/`。生产 SHA256 前 16 位 `statistics_card_report.py 42a1823e475b4d75`、`statistics_report_intermediate.py 03b7f4877eeeefea`，两份均与候选逐字节一致。新磁盘缓存键隔离旧形状，旧条目按现有规则回收。
- 回滚前核对生产最新文件，恢复本次两份实际备份和属主，编译后经授权择空闲重启 Web 并验证两个健康接口。无数据库迁移。代码 `5454929`、收尾 `3258f63` 已推送 master，远端核对一致。[收尾文档](docs/wrapup/WRAPUP_CARD_REPORT_READ_SPEED_20261119.md)

> **卡报减负已通过服务器隔离验收（2026-11-19）**。两份候选已核对生产 SHA 基线并暂存服务器临时目录，Python 3.12 编译、30 组整表对照、400 视角缓存与 SQL 检查通过。未写生产代码、未重启、未触发线上冷查。上线脚本预备了原件备份、零录制及 Web 空闲检查，等待维护者授权重启 ygo-web。候选及复核脚本在 `.tmp-ops/card-report-opponents-20261119/`，暂无生产回滚。

> **公网统计链接恢复设备页查看（2026-11-19）**。按维护者确认撤下设备页拦截规则，保留分享地址与来源页日志脱敏。线上实测统计首页、设备页和设备接口 GET 均 200，设备接口 POST 返回 403。临时验收链接已撤销。

## 2026-11-19｜恢复设备页查看

- Nginx 配置 SHA256 前 16 位 `36b666b0e0678a4f`，`nginx -t` 通过并平滑重载。回滚前核对线上配置，再恢复 `data/config-backups/statistics-device-view-20261119-s1oh62dv/ygobot.nginx` 并校验重载。

> **公网统计链接基础防护已部署（2026-11-19）**。Nginx 访问日志对统计及录像分享地址和来源页做脱敏，保留来源 IP、状态码和耗时。公网统计链接访问设备页及其接口返回 404，统计首页、排名和静态资源正常，撤销返回 410。保留现行限流和缓存，平滑重载后公网健康 200。公网分享仍使用 HTTP，历史及错误日志未处理。

## 2026-11-19｜公网分享链接防护

- Nginx 配置 SHA256 前 16 位 `f26350015abef95d`，`nginx -t` 通过。回滚前核对线上配置，再恢复 `data/config-backups/statistics-link-hardening-20261119-218jfdga/ygobot.nginx`，校验后平滑重载。
- 临时测试链接已撤销。公网通过正常统计页、排名、设备拦截、无效访问、撤销及访问日志脱敏检查。同机健康接口 5 次取中位数，直连 1.61 ms、经 Nginx 3.03 ms。该结果含现有代理成本，不是部署前后的耗时比较。

> **按既有观测扩展卡报减负（2026-11-19，本地）**。7 个既有完成样本执行 73.12–139.84 秒，样本筛选 39.47–94.76 秒、原始事实读取 11.61–43.50 秒，最长样本另排队 122.47 秒。候选保留上一轮对手视角复用，普通投入后不读卡片事实，其他指标一次按选中主键连摘要，宽查询缓存按事实投影区分，混合缓存补齐未知起手证据。30 组完整结果同库一致，400 视角缓存冷热交替断言、混合缓存和 SQL 读取专项通过，编译与 diff 检查通过。候选 SHA 前 16 `statistics_card_report.py 42a1823e475b4d75`、`statistics_report_intermediate.py 03b7f4877eeeefea`。源码、基线、复核脚本在 `.tmp-ops/card-report-opponents-20261119/`。未触发线上冷查、部署、重启或推送，暂无生产回滚。验收沿用 refresh_id 和原耗时字段，按相同范围、指标和冷暖状态比较。

> **外部长期只读统计链接已废弃（2026-11-19）**。应维护者要求已撤销链接，分享后端实测 410，专用入口活跃链接数为 0。已撤下专用 Nginx 规则并恢复签发前的配置，`nginx -t` 通过，平滑重载后公网健康 200。

## 2026-11-19｜撤销外部长期统计分享

- Nginx 恢复后 SHA256 前 16 位 `bfc46f6556d3260c`。撤下前的配置备份位于 `data/config-backups/retired-external-stats-20261119-ihe4_b6h/ygobot.nginx`。如需恢复该配置，可核对现行版本后备份、恢复并平滑重载。仅恢复配置不会恢复已撤销的链接。

> **GitHub 分享链接暴露核对（2026-11-19）**。从 GitHub 刷新后检查 5 个远端引用可达的提交，完整只读分享凭据在文件差异及提交消息中均为零命中。公开 README 仍列有服务器 IP、端口和链接格式。仅只读核对，无生产变更或回滚事项。

> **卡报对手筛选减负候选（2026-11-19，本地）**。普通对手卡组筛选（包括排除 60）在资格结果中已有双方视角时，直接用小局原始构筑标签，减少二次数据库读取；缺任何一方或启用系列筛选时保留原查询。新增对手阶段计时。14 项同库完整报表与生产版逐项一致，专项确认首局继承、缺一方回读和 SQL 跳过，另 10 项小局计数测试及编译通过。候选 SHA256 前 16 `d5c1450626073b01`，基线 `d1329380b980c4ac`，证据 .tmp-ops/card-report-opponents-20261119/。待授权空闲重启 Web 部署，实盘耗时待验。未部署、推送或覆盖生产，无生产回滚。

> **外部只读统计入口减少信息暴露（2026-11-19）**。组合编辑、设备接口及无效入口公网实测 404，撤销与不存在的入口首页响应一致。首页、排名和健康检查 200，新请求的 Nginx access log 保留状态和耗时并省略分享凭据。现有分享仍通过 HTTP，8443 为独立查询服务且使用自签证书。旧访问日志及错误日志未迁移。

## 2026-11-19｜外部统计入口访问控制与日志

- Nginx 配置 SHA256 前 16 位 `6244509812dee771`，`nginx -t` 通过并平滑重载。回滚前核对线上文件，再恢复 `data/config-backups/external-stats-disclosure-20261119-hzz8r2ly/ygobot.nginx`，通过 `nginx -t` 后平滑重载。回滚会恢复原访问日志格式和状态码。

> **卡片统计慢查复核（2026-11-19 16:25–16:29）**。同一后台刷新关联显示，后一条卡报先排队 101.59 秒，再执行 125.86 秒，查询锁等待 0.14 毫秒；16:29:25 网页收到同 ID HTTP 200。前一任务计算 102.17 秒。后一任务样本筛选 90.66 秒、原始统计读取 25.11 秒，主机同期 I/O PSI full avg10 54.71%，单点无法分解压力来源。仅只读复核，未改文件、重启或触发新查询，无版本与回滚变化。

> **外部长期只读统计链接已签发（2026-11-19）**。单条独立链接无自动过期，可撤销。公网首页、排名接口和构筑页 200，组合编辑 POST 405，设备接口 403；临时链接撤销后 410。单独探测玩家搜索返回 503。仅平滑重载 Nginx，业务服务未重启。

## 2026-11-19｜外部只读统计链接

- Nginx 线上文件 `/etc/nginx/sites-enabled/ygobot`，SHA256 前 16 位 `58064f5c79db47ee`，`nginx -t` 通过。规则仅匹配专用链接，拦截写请求、设备页面、组合编辑页面和直接下载路径。
- 撤销定位 `stats_links.user_id=external-stats-readonly-20261119`，用既有 `Store.revoke_stats_link` 撤销，交接不记录链接。回滚时先撤销该链接，再核对现行文件后恢复 `data/config-backups/external-stats-ro-20261119-7nb80e06/ygobot.nginx`，执行 `nginx -t` 后平滑重载。

> **两项查卡旧测试已修复（2026-11-19）**。精确查卡验证卡密和 base64 图片，远程断网验证本地多词命中、效果及无结果提示。查卡 12 项、卡名索引 3 项、卡片资料 11 项通过。仅测试与文档，master `1934162` 已推送，无生产版本、重启或回滚操作。五小时共享账户 75% → 77%。[测试补记](docs/wrapup/WRAPUP_CARD_SEARCH_SHARED_20261119.md)

> **QQ 与网页本地查卡复用已部署（2026-11-19）**。共用本地名称匹配，保留网页选卡和 QQ 远程及多词兜底。14 项相关回归与线上隔离冒烟通过，完整查卡旧测试 2 项失败在生产基线同现。空闲重启 QQ 与 Web，QQ 在线、双健康 200。[收尾](docs/wrapup/WRAPUP_CARD_SEARCH_SHARED_20261119.md)

## 2026-11-19｜本地查卡复用部署

- 代码 `ea9ab15`、收尾 `406f509` 已推送 master，远端一致。五小时账户读数 68% → 74%，增加约 6 个百分点。
- 生产 SHA 前 16 为 `card_search.py b63f09646062945a`、`statistics_card_names.py 04c497b08fa1cb49`。回滚恢复 `data/config-backups/card-search-shared-20261119/` 两份原件及属主，经授权空闲重启 QQ 与 Web。真实指令和网页登录态待验收。

> **QQ／网页本地查卡统一待实施（2026-11-19）**。用户要求部署、推送与写修改文档。已只读核对现有代码和生产基线，SSH 可用、QQ 和 Web active。计划复用本地候选匹配，保留网页别名搜索及按名合并、QQ 多词匹配及远程失败兜底。五小时已用 66%，达到 AGENTS.md 的保留线；本轮未改业务代码、部署、重启或推送。待额度恢复或维护者明确允许突破保留线。生产基线 SHA 前 16 为 `card_search.py 0aacedd80b5e9e58`、`statistics_card_names.py 301f2e632dd6e0d4`，无新版本或回滚事项。

> **QQ／网页复用核对（2026-11-19）**。排位小局四种范围、构筑详情、最近五场换备、前百饼图、玩家历史和精确单卡查询已共享相应业务入口。查卡共用部分卡库和卡图缓存，但本地候选匹配仍各写一套，优先对齐这里；QQ 远程补查和网页候选展示各有入口用途。网页全部历史换备及矩阵和最近五场的先后攻规则存在已登记差异，合并前先明确座位参数及同口径回归。前百构筑按卡组检索和网页按玩家名检索是不同筛选条件，可复用底层构筑结果。仅核对 master 源码并记交接，本轮无生产变更及回滚事项。

> **前 100／200 参与数与网页统一已部署（2026-11-19）**。四种排位小局统计共用录像资格、范围判定和指纹去重。固定库两端均为 5 局，视角随符合条件的双方名次为 5 或 10。19 项本地、3 项服务器专项通过。零录制、无在途，仅重启 QQ（3329240 → 3331464），QQ 在线、双健康 200。[收尾](docs/wrapup/WRAPUP_RANK_PARTICIPATION_20261119.md)

## 2026-11-19｜排位参与数部署

- 代码 `271d9ec`、收尾 `c97cab9` 已推送 master，远端一致。五小时账户读数 43% → 46%，增加约 3 个百分点。
- 生产 SHA 前 16 为 `game_counts.py 6fcd3d604f4f14f04`、`service.py fe04734c0d2491ee`。回滚恢复 `data/config-backups/rank-participation-20261119/` 两份实际原件及属主，经授权空闲重启 QQ。真实 QQ 指令待验收。

> **前 100 内战与网页统一已部署（2026-11-19）**。双方前 100／200 内战共用资格、名次和去重。前 100 固定库两端均 5 局／10 视角。本地 11 项、服务器专项 3 项通过。零录制、无在途时仅重启 QQ，3326722 → 3329240 在线，双健康 200。其他功能复用状态见[收尾](docs/wrapup/WRAPUP_INNER100_PARITY_20261119.md)。

## 2026-11-19｜前百内战部署

- 代码 `3efc365`、收尾及导航修正 `9d1f19d` 已推送 master，远端核对一致。五小时共享账户读数 24% → 29%，增加约 5 个百分点。
- 生产 SHA 前 16 为 game_counts.py `51a2df38af9c6d02`、service.py `ccb4ff36bbaa41e5`。恢复 `data/config-backups/inner100-20261119/` 两份实际原件及属主，经授权空闲重启 QQ 并验证。自然指令待验收。

> **前 200 内战计数统一已部署（2026-11-19）**。QQ 与卡报共用对局资格和名次过滤，网页并列去重局数和视角，QQ 保留今日首次入库和未判定。固定库两端均 5 局／10 视角。QQ 3326722 在线、Web 3326724、双健康 200。[验证、SHA 与回滚](docs/wrapup/WRAPUP_INNER_COUNT_20261119.md)

## 2026-11-19｜前 200 内战部署

- 代码 `5e9a037`、收尾 `ace143a` 已推送 master，远端核对一致。五小时共享账户读数 3% → 15%，增加约 12 个百分点，超过本轮 10 个百分点上限。
- 备份 `data/config-backups/inner-count-20261119/`。恢复六份原件及属主，经授权择空闲重启 QQ 与 Web。真实 QQ 指令和网页登录态显示待验收。

> **QQ 与网页共用业务实现（2026-11-19）**。按维护者要求登记到 AGENTS.md。同义功能以更完整的现有实现为准。已核对构筑详情、最近五场换备、前百饼图、玩家历史和精确卡片查询 API 已复用相应组件。首项待对齐为前 200 内战：沿用网页较完整的资格及名次判断，同一结果同时输出去重小局数和玩家视角数，QQ 的未判定与今日首次入库保留。先对同一快照、同筛选验数，并评估 QQ 快速命令的计算开销。本轮仅登记规则与核对入口，无业务或生产变更，无回滚事项。

> **卡报与 QQ 小局统计口径核对（2026-11-19）**。卡报按录像指纹和玩家计视角，使用榜单、名次缓存及有限补查，再套局面和双方卡组筛选。QQ 小局统计按指纹去重，只用新鲜房间名次与榜单，未知另列。因此截图 5458 个视角和 QQ 已确认 2270 局不能直接换算。只读核对代码，未重跑生产查询，无版本或回滚变化。

> **QQ 卡片资料减负已部署（2026-11-19）**。使用量和单卡流向共用一次前百数据读取，两份完整结果对照一致。生产基线重合后本地 32 项、服务器 Python 3.12 专项 5 项通过。零录制、无 QQ 在途指令时仅重启 ygo-qq，3209179 → 3322723，QQ 在线，双健康 200。自然指令耗时待核验。[收尾文档](docs/wrapup/WRAPUP_QQ_PROFILE_REUSE_20261118.md)

## 2026-11-19｜QQ 卡片资料生产交付

- 生产 SHA256 前 16 位为 `card_usage_pie.py 2b88b0f422a2bfd3`、`card_flow.py f391c120d79506c1`、`service.py 14ad89e6411117e2`。代码提交 `c99765f`。回滚先对照生产，恢复 `data/config-backups/qq-profile-reuse-20261119/` 三份实际原件及属主，空闲时重启 QQ 并验证。
- 已推送 master，远端核对为收尾提交 `97edaf2063e57d28`。五小时账户窗口 94% → 96%，约消耗 2 个百分点，剩余约 4%。

> **卡组筛选统一已上线并推送（2026-11-19）**。9 个网页支持片段候选、确定匹配、对应侧独立排除 60 前缀。94 项相关回归通过；生产 Web 3258543 → 3319428，双健康 200，源文件与 GitHub master `b18d9f013e459d77` 一致。生产浏览器查询待实用验收。[收尾文档](docs/wrapup/WRAPUP_DECK_FILTERS_20261119.md)

## 2026-11-19｜卡组筛选部署

- 生产 SHA256 前 16 位：statistics_portal.py `cbb871c3ff4e445e`，statistics_autocomplete.js `fd8a6bc8e2b98a3f`。空闲时仅重启 Web。回滚核对当前线上原件及 `data/config-backups/deck-filter-20261119/` 下对应备份，经授权恢复并重启 Web。

> **卡组筛选第二次回归（2026-11-19）**。修复历史录像缺少代表构筑时报错，同组 48 项测试 47 通过。剩余构筑接口在全部对局标记排除后仍返回 HTTP 200。五小时账户额度 76%→81%，到本轮授权上限。已只读保存生产基线包，仍待合成、复测、部署及推送。[收尾文档](docs/wrapup/WRAPUP_DECK_FILTERS_20261119.md)

## 2026-11-19｜卡组筛选第二次回归

- 生产 Web active。未改线上文件，暂无生产回滚。候选新增历史录像详情保护与测试修正，尚无经生产基线验证的版本摘要。


> **卡组筛选回归复查（2026-11-19，未部署）**。修正测试首局证据和保留期，录像查询复用身份上下文。重跑 48 项，44 通过，另 2 失败、2 错误。生产 SSH 和健康接口只读正常。账户已用 76%，到本轮 5 个百分点上限，未切线上文件、重启或推送。[阶段收尾](docs/wrapup/WRAPUP_DECK_FILTERS_20261119.md)

## 2026-11-19｜卡组筛选回归与交付状态

- 初步核对剩余四项涉及统计源存活缓存、构筑掉榜访问、首局排除和缺源归档。完整 94 项待复跑。未取得与生产逐文件一致的部署候选，版本与生产回滚信息沿用下条。

> **网站卡组筛选统一（2026-11-19，本地已验证）**。录像筛选、单卡对比、额外卡、卡片详情、卡片总表、单卡投入、名册、卡组分组、卡组命名均使用统一卡组输入。输入片段显示候选，点「确定」或回车直接按包含关键词匹配；我方和对手各自可切换「清除60」，在对应样本或列表中排除名称以 60 开头的卡组，默认关闭。

## 2026-11-19｜统一卡组输入与排除 60 系列

- 本地开发目录 D:/pythons/qq-replay-bot（master 工作区，有其他任务未提交改动），未提交、推送、部署或重启。录像 ZIP 沿用最近成功查询，卡报分享链接保存开关，任一侧启用时绕过默认预计算。现有卡组、卡片和排名条件仍参与筛选。
- 核验：Edge 隔离控件通过候选、回车、独立开关、双开和重置。两个离线专项通过，覆盖样本分母、正负条件交集、前缀和预计算。Python 编译、Node 语法和 diff 检查通过。94 项相关回归有 25 项失败或错误，按受影响模块切回本地 HEAD 的对照也复现这 25 项，且另有 5 项旧版本候选用例失败。生产网页尚未验证。
- 本地关键文件 SHA256 前 16 位：statistics_autocomplete.js 75e3387eb7bd254d、statistics_portal.py f08bf3b1ea114cfc、card_statistics.py 28b9cd69b5464d4f、statistics_card_report.py 199f770283b20c1c、statistics_recording_filters.py 4e953d46cd1404fd。上线前需逐文件与当时生产版本核对并保留其他任务改动，备份后经授权在空闲窗口重启 Web。现在无生产回滚事项，若上线后回滚，用该次实际备份。
- 用户本轮允许五小时额度使用 7 个百分点，账户读数从 64% 至 71%，到线收尾。

> **网站卡组筛选「清除60」（2026-11-19，待实施）**。所有卡组筛选输入均提供可独立开关的「清除60」。我方、对方各自排除对应侧显示名称以 `60` 开头的卡组，可单独或同时启用。五小时额度已用 64%、剩 36%，按 AGENTS §2.5 本轮仅交接。

## 2026-11-19｜网站卡组筛选排除 60 系列

- 后续从录像筛选、单卡统计页面入手，逐项核对其余卡组筛选入口及对应请求路径。筛选应在生成样本、汇总、分页及适用的导出前生效，并和原有卡组条件取交集。验证默认关闭、分别开启、双开、清空及名称前缀匹配。
- 已只读核对入口和额度。业务代码未修改，暂无候选 SHA、测试结果或生产回滚事项。额度预计北京时间 15:30:59 重置。

> **SSH 复试（2026-11-19 01:00 后）**。生产 22 端口仍连接超时，公开健康 200（约 89 毫秒）。最新 QQ 日志、线上文件和空闲状态仍无法核验，未部署、重启或推送，无生产变更或回滚事项。

> **QQ 观测后续（2026-11-19，仅评估）**。现有时间线和阶段埋点足以验收卡片资料减负。后续优先用同一 trace 串起最终回复、锁等待和子阶段，并按实际部署窗口分组；等完整构筑预存方案确定后，再利用已有构筑缓存命中标记补齐可判定的未命中原因和负载。SSH 仍连接超时，未核验新增生产样本，无脚本变更或部署。

> **QQ 卡片资料减负（2026-11-18，本地已验证，部署阻塞）**。同一指令的使用量和单卡流向共享前百人口、卡片身份和主卡张数读取；各自选场及完整统计结果与独立查询一致。32 项回归通过，另 1 项旧用例缺表在基线同现。线上 SSH 持续超时，公网健康间歇 200，控制台需要登录。用户已授权满足空闲条件后仅重启 QQ。本轮未部署、重启或推送。详见[收尾文档](docs/wrapup/WRAPUP_QQ_PROFILE_REUSE_20261118.md)。

## 2026-11-18｜QQ 卡片资料共用前百快照

- 五小时账户用量从 23% 到 30%，共享窗口约增加 7 个百分点，低于本轮 30 个百分点上限。
- 候选 LF SHA256 前 16 位 `card_usage_pie.py 2b88b0f422a2bfd3`、`card_flow.py f391c120d79506c1`、`service.py 2de68a848e24c4ac`。补丁、基线及验证入口在 `.tmp-ops/qq-profile-speed-20261118/`。继续时先对照当前线上原件，并用服务器 Python 3.12 测试，再按零录制、QQ 在线且无在途的窗口部署。回滚使用实际生产备份；此刻无需线上回滚。

> **QQ 耗时观测复核（2026-11-18，仅评估）**。已有自然样本足以确定减负方向：旧版单卡胜率 31 条确认结果，中位 47.22 秒，单条 90.9 秒样本中前 200 资格 43.2 秒、热门对手卡组 34.1 秒。热门卡组减负及资格对局配对复用随后均已上线。下一轮先按部署版本分组核验同一 trace 的最终回复、资格、持锁和卡片资料三个子阶段，再选剩余重复工作做同库等价对照。QQ 进程内统计锁与主机 I/O 争用需分别看。两种现有 SSH 入口均在握手时被重置，公开健康接口 200，本轮未读到部署后的新日志。仅更新交接，无业务版本、部署或回滚变更。

> **网页补测（2026-11-18）**。生产验证设备历史翻页、命名组列表与详情、小世界示例／文件／粘贴／推荐、录像单局下载；隔离库验证命名组新建、改名、删除及无效输入。矩阵总表通过，点开格子生产复测返回 503，系列注解与高 I/O 压力仍在，隔离单格计算通过。137 项补充 Python 回归 126 通过，其余 11 项基线同现；5 项 JS 重试测试通过。无代码、版本、部署或回滚变更。证据与范围见 [收尾文档](docs/wrapup/WRAPUP_INNER_PAIRS_BUILD_20261118.md)。

> **内战配对和网页构筑减负已上线（2026-11-18）**。同一份对局参与者数据供身份与榜单过滤使用，前 100、前 200 名次边界验证一致。单玩家构筑只注解选中的最新确证首局并跳过未返回的诊断计数。同库 50 张卡结果完全一致，14.37→5.18 秒（候选后跑）；上线冷任务 11.98 秒。构筑告警四个任务最终都拿到完整 200。

## 2026-11-18｜内战与网页构筑部署

- Web 3165834→3209162，QQ 3170847→3209179，零录制、无在途命令时按授权依次重启，双健康 200，QQ 在线。master `b7eb857`、`9b292ef`。生产 SHA、原件备份和恢复步骤见 [收尾文档](docs/wrapup/WRAPUP_INNER_PAIRS_BUILD_20261118.md)。
- 浏览器默认卡报 92 行。截图条件出表 1 行，冷查 162.72 秒、重查 0.50 秒；组合、还原、CSV、卡片选择、窄屏通过。额外卡、矩阵、录像首轮 45 秒内未出表，后台完成后分别显示 374 行、137 行、25 条。命名、设备、小世界通过入口检查。冷查长尾及只完成入口检查的范围见文档。

> **单卡胜率内战中间数据设计（2026-11-18，仅查现状）**。现有前200资格缓存只在 QQ 进程内复用 30 秒，有效场次指纹变化即失效。可先量化资格 SQL、录像来源、小局身份和排名过滤，再评估跨 Web/QQ 共享轻量对局候选索引。复用现有首局身份摘要，查询时按当前榜单分别判定前100、前200及未知名次，保留原身份上下文、过期、排除和来源规则。无代码、版本、部署或回滚变更。

> **QQ「单卡胜率」提速已部署（2026-11-18）**。用户授权后确认零录制、零在途命令，仅重启 ygo-qq，PID 3133696→3170847，新进程已在线。8787 和 8788 均 200，Web 与采集 PID 保持，未操作 NapCat。

## 2026-11-18｜单卡胜率提速上线

- 生产 `card_winrate.py c089f5d3499e4c2e`、`statistics_dashboard.py 945fca31f6e18517`，与验证候选一致，服务器 Python 编译通过。12 项专项已通过。热门卡组同事务对照 5 项一致，19.95 秒到 1.83 秒为单次顺序对照，可能含热缓存收益。
- 备份在 `/opt/ygobot/data/config-backups/qq-winrate-speed-20261118/`。回滚先核对生产差异，再恢复这两个文件及属主，并获授权后择空闲重启 ygo-qq。未提交推送。未发送测试消息，完整指令提速待自然指令日志。

> **QQ「单卡胜率」减负候选已验证（2026-11-18）**。最新自然指令 90.9 秒，用于双方前 200 资格查询 43.2 秒、热门对手卡组 34.1 秒、首条结果发送 API 7.7 秒。候选去除两处无用全表诊断计数，热门卡组仍复用饼图的最新确证首局规则，只读取计数所需字段。

## 2026-11-18｜QQ 单卡胜率延迟

- 候选在 `.tmp-ops/qq-winrate-speed-20261118/candidate/`，生产基线在同目录 `baseline/`。SHA256 前 16：`card_winrate.py c089f5d3499e4c2e`、`statistics_dashboard.py 945fca31f6e18517`。资格、前 200、冷热结果 TTL、胜率分母与两段回复口径沿用原实现；默认 dashboard 调用仍读取完整详情。
- 本地及服务器 Python 编译通过，11 项单卡胜率相关回归与 1 项最新首局候选对照通过。线上同一只读事务比较热门卡组，5 项名称、人数、占比和排序一致，基线先跑 19.95 秒、候选后跑 1.83 秒，可能含数据库页缓存收益，暂无完整指令优化后耗时。尚未安装生产文件、提交或重启。若后续上线，先核对与备份当前两个文件，获授权后择无录制且无在途命令时只重启 ygo-qq。回滚恢复备份并按同样条件重启。

> **卡报积压修复已部署并推送 master（2026-11-18）**。Web 在零录制、统计队列空闲时只重启一次，PID 3132440→3165834，8787/8788 均 200。卡报缓存保留真正的完成时刻，候选改走批量选择同一按范围接口，刷新后可还原组合与全不选局面。GitHub `e23fa25`，访问观测基线 `d192c18`，8 个 Web 文件与生产 LF 摘要一致。

## 2026-11-18｜卡报截图故障部署收尾

- 旧版日志记录一笔卡报排队 400.2 秒、计算 127.1 秒。同队列出现一次整份分组计算 170.8 秒。卡报 JS `ee2e4147f598b2df`、HTML `b0070c77af99f64e`，资源版本 `20261118scope`。其余摘要、5 项专项验证及备份见 [收尾文档](docs/wrapup/WRAPUP_CARD_REPORT_QUEUE_20261118.md)。
- 生产 Edge 已通过新版页面、默认前 200（HTTP 200、93 行）、CSV 下载、重置、单卡搜索和对手批量选择（12 项）。按用户指示暂停全量浏览器验证，组合筛选请求的最终前台结果与其余功能待验。线上巡检脚本仍为 `d09d85e14301842e`，因其中有另行交付的 QQ 取证变更，本轮 GitHub 提交只同步 Web。
- 回滚备份 `data/config-backups/card-report-incident-20261118/`，先核对生产最新差异。静态文件可直接恢复，Web Python 回滚后仍须获授权并择空闲窗口重启。

> **卡报 503 已定位，巡检分类已上线（2026-11-18 14:14）**。14:00:29 告警窗口 68 笔请求中 20 笔为卡报等待响应，关联 4 个任务。后台最终全部产出，窗口内确认完整 HTTP 200 两个。巡检现按任务 ID 报告后台完成、前台交付、队列等待和查询锁各自的证据。Web 缓存修复及首查埋点候选已验证，因生产统计 worker 检查期间仍忙且达到额度保留线，未替换运行代码、未重启。

## 2026-11-18｜卡报后台等待与重复计算

- 告警时点无前台锁超时。四个任务获取锁均低于 0.03 毫秒，后台运行 36.2／43.9／56.1／74.6 秒，最后一个额外排队 40.4 秒，持锁 74.5 秒。13:55:25、13:58:00 各观察到一份完整结果。第三个任务未见对应前台结果；第四个后台于 14:00:35 结束，同秒前台 200 被旧代码标作 refreshing，日志不足以证明那一笔载荷的版本。14:00:29 回放见三个后台结果，14:00:40 回放见四个。
- 代码存在两个可复现的复用缺陷。后台按不断变化的采集库/WAL 文件状态标记失效，磁盘卡报缓存用固定十分钟时间桶，跨桶的计算可能无法写入。候选保留 600 秒完成后有效期、参考配置与证据库失效条件，保留原保存时刻跨重启读取，消除这两处重复工作的诱因。录像存活判定全命中时延后且跳过路径索引扫描。补资格筛选、事实读取和卡报整体时长。筛选、胜率和分母口径沿用原实现。
- 巡检生产版本 `d09d85e14301842e`，原版 `2458a67ec0c73109`。保持 5xx 告警阈值，仅将带有效任务 ID 的等待响应另报 P2，失败、队列满、锁超时仍计入错误。按 ID 对照实时和轮转计时；已按两个历史时点回放，root 身份 dry-run 可读且 heartbeat Result=success/0。巡检脚本写入后现有定时器重新读取，无需重启。
- Web 候选在 `.tmp-ops/card-report-incident-20261118/candidate/`，从生产源码独立构建。SHA256 前 16：`statistics_portal.py 49c7d6509e4993df`、`statistics_refresh.py dd574840d5b4f718`、`statistics_report_intermediate.py e2272b427af2bf15`、`statistics_card_report.py cc8f917c3ea6edbc`、`top100.py 0ffe2f9f1ab5d55f`。本地与线上 staging 编译通过，专项 5/5；37 项回归含 8 失败和 1 错误，与生产基线同用例复现。未触发新的生产冷查，冷算真实耗时仍待上线后核验。未提交或推送。
- 维护者已授权零录制且队列空闲时仅重启 Web 一次。部署守卫未取到安全窗口，旧 Web PID 3132440，8787/8788 健康均 200，三服务 active。生产备份 `data/config-backups/card-report-incident-20261118/`，Web 临时安装文件形如 `bot/.statistics_portal.py.card-incident`；正式文件未切换。巡检回滚先核对现行 SHA，再恢复备份中的 `tools/healthcheck.py`。Web 若后续部署后需回滚，恢复备份中 `bot/` 五文件并经授权重启 Web。


> **QQ 前百饼图发图提速已上线（2026-11-18 09:50）**：机器人用的饼图/图例由 PNG 改 JPEG（饼图 q85、图例 q90），两张合计 2,160,670B→389,289B（18%），拆图 2.05s→0.75s，QQ 侧取图 0.079s；旧 PNG 仍可读作过渡。经授权重启 ygo-web 与 ygo-qq（NapCat 未动、未扫码），三服务 active、心跳正常。

## 2026-11-18｜QQ 前百饼图发图提速

- 诊断（只读）：QQ 取图命中缓存 0.03s，TTL 过期时同步请网站重算 2.07s；但 `qq-diagnostics` 里 result 阶段实测 9.6–21.6s，`onebot_api` 8–10s 且 outcome=error、`command_lifecycle_complete` 为 send_failure。原因是两张 PNG 共 2.17MB，3 Mbps 出口（375KB/s）理论 5.8s、实际 8–12s，正好压在 OneBot 8s 超时上；超时后 NapCat 往往仍把图发完，表现为“久等后图突然出现”。
- 改动：`bot/statistics_pie_image.py` 的 `_parts()` 输出 JPEG（pie quality=85、legend quality=90，progressive+optimize），`_parts_paths()` 改 `latest-pie.jpg`/`latest-legend.jpg`；新增 `_legacy_parts_paths()`/`_valid_parts()`，`_load_parts()` JPEG 优先、旧 PNG 兼容、600s 过期判定不变。不动出图内容、分辨率、统计口径与 QQ 发送链路。
- 验证：线上拆图 2.05s→0.75s；pie 1,725,544→250,380B、legend 435,126→138,909B（18.0%）；QQ 路径 `render_parts` 0.079s、base64 519,052 字符（原 2,880,914）；饼图卡图与 13px 图例目视清晰。新增 `tests/test_pie_parts_jpeg.py` 3 项与 `test_pie_rep_image`/`test_pie_intersections` 5 项全部通过。
- 部署：`bot/statistics_pie_image.py` raw sha256 前 16 `cc270ed1035fb9bc`（备份 `aae0f207fa5bc661`，`data/config-backups/pie-jpeg-20261118/`）。py_compile 通过后 install，先重启 ygo-web（新 PID 3132440，双健康 200），再经用户二次授权重启 ygo-qq（3129517→3133696，NapCat 未动、未扫码，09:50:33 心跳正常）；ygo-collector 未动，0 录制中。已触发一次 deck-pie.png（0.42s）生成新 JPEG，旧 PNG 留在盘上作过渡/回滚。
- 注意：出图模块在 ygo-qq 进程内也被加载，只重启 web 不会改变 QQ 发送的图（旧进程仍读 PNG）。本次已重启 ygo-qq，QQ 侧才会拿到 JPEG。
- 版本：master `de68781`，已推送。回滚：恢复备份文件 + 授权重启 ygo-web 与 ygo-qq；旧 PNG 仍在盘上，回滚后立即可用。QQ 端到端实发耗时待下一次自然指令确认（预期 result 阶段由 12–22s 降到 3s 内）。

> **QQ 统计热路径与回收观测已上线（2026-11-18 09:34）**：单卡胜率仅给主卡实际投入的视角读取卡片事实及对手；构筑刷新录像索引只取路径列；单卡胜率及卡片资料加分阶段计时。现有内存采样与发送超时告警增加 I/O PSI、换页、各服务和 NapCat 直接回收增量、同期已完成 Web 后台任务。经用户确认仅重启 ygo-qq，0 录制、0 在途任务，新进程在线且已收自然消息。真实慢命令耗时和压力触发方待后续自然事件验证。

## 2026-11-18｜QQ 统计热路径与内存取证部署

- 单卡胜率先按原主卡 copies>0 条件筛选，再读取事实和逐局对手；前200资格、起手与使用判定、热门卡组和结果格式保持原口径。卡片资料三个子查询各有阶段耗时，流程及既有分母未更改。构筑的录像路径集合改用单列 SQL，保留原刷新周期、文件扫描和索引规则。service.py 用生产版本合成只含本轮两处改动，保留已在线的构筑逻辑。
- 39 项专项测试通过（单卡胜率 11、卡片资料 11、查询扩展 12、采样 4、回收增量 1），本机及线上 Python 3.12 编译通过。30,000 个模拟视角的完整双结果与生产基线相同，进入事实读取的候选 30,000→2,500；该比例为测试夹具。录像历史 14 项有 1 失败、8 错误，切回原录像路径读取方式复现同组失败。未主动触发生产冷查或发送测试消息。
- 观察版继续用现有定时器，新增 NapCat 容器定位的 Docker 查询最长 1 秒。计数根据相邻采样取差，跳过长间隔、倒退或更换 cgroup 的计数。09:33→09:34 两次自然采样已写入全部新字段，实证换入 32,909 页、换出 4,196 页，四个被观测 cgroup 无新增直接回收。该时段 PSI 低于早先事故，不能据此归因 09:21 压力峰值。新告警取证回路已做隔离测试，自然告警尚未复发。
- 部署只重启 ygo-qq 3036816→3129517，web、collector PID 未变，NapCat 未操作，三个服务 active，8787/8788 健康均 200。版本 SHA256 前 16 位：card_winrate.py `1b48ad0f720d9a3f`、service.py `60c31e23e97b0534`、store.py `1e34bda8b48159d9`、memory_sample.py `ba5b66c4db41f400`、healthcheck.py `2458a67ec0c73109`。未提交或推送。用户允许突破额度保留线，实施结束查得五小时额度已用 93%。
- 线上备份 `data/config-backups/qq-statistics-latency-20261118/` 和 `data/config-backups/qq-reclaim-observation-20261118-0932/`。回滚先核对线上最新差异，仅恢复对应备份并保留 ygo:ygo；统计代码回滚需授权且空闲时重启 ygo-qq，观测脚本随下轮定时器加载。

> **QQ 延迟优化与补观测已授权，待额度恢复（2026-11-18）**：启动检查五小时已用 82%、剩 18%，达到 AGENTS §2.5 停止线，预计北京时间 12:11:59 重置。只保存交接，未启动修改、测试或部署。范围为降低 QQ 统计锁占用、查明内存压力触发源、补现有采样和告警取证；未获得本项线上重启授权。

## 2026-11-18｜QQ 延迟优化实施交接

- 代码初查：单卡胜率的使用与起手已经共享入选对局、卡事实、对手和饼图分组，后续先量化资格扫描、事实读取、饼图分组和两份汇总的耗时，再选择可去掉的重复工作。卡片资料在同一任务串行跑使用量、单卡流向、单卡胜率，先区分三个子阶段再验证可复用数据及输出等价。保持统计口径。
- 观测沿用现有 memory_sample.py 与 healthcheck.py，候选补主机 I/O PSI、换页计数和服务及 NapCat cgroup 的直接回收计数，按采样间隔取增量并标记数据缺失或计数重置，再与 QQ 发送和后台任务时间关联。当前开发仓库已有其他工作对 service.py、healthcheck.py 等的改动，实施前与线上基线逐项核对。
- 本轮验证仅为额度与本地代码入口核对。无新生产版本、无生产回滚事项。

> **QQ 回复慢与内存回收只读复核（2026-11-18 09:21 起）**：ygo-qq/ygo-web active，QQ 状态 online，09:22 仍在接收自然消息。主机 memory PSI full avg10 两次为 41.26%/34.46%，可用内存约 347 MiB、已用 swap 1116 MiB；09:17 有 1 次发送异常。后续采样 memory PSI full avg10 44.95%、I/O full avg10 82.03%；NapCat cgroup 约 450 MiB，3 秒内 pgscan_direct 增加 86876，说明该容器遇到直接回收，单次采样无法判定最初由谁触发压力。最近 24 小时单卡胜率最终确认 31 条，中位 47.22 秒、最长 105.31 秒；该最长样本锁内 96.97 秒，同一时段一条对局胜率等 QQ 统计锁 103.07 秒。卡片资料最长 206.06 秒，锁内 193.15 秒，已记录两个采集阶段合计 73.01 秒，仍有锁内耗时未定位。构筑最长 39.26 秒，构筑查询 20.02 秒、录像索引 7.75 秒。优先压缩锁内重复计算并验证产出等价，同时在压力窗口观察各服务回收与换页增量；QQ 统计锁为进程内锁，不能用它直接归因到 Web。仅 SSH 只读日志和系统指标，未改变生产版本，无部署 SHA 或回滚。

> **网页轮询关联与 QQ 超时取证已上线（2026-11-18 08:14）**：网页后台任务、轮询和返回结果共用随机 ID，告警拆分准备中/队列满/锁超时/后台错误等原因，保留告警阈值。QQ 发送超时达到告警时附带同期内存采样及 NapCat 日志标记计数。授权后仅重启 ygo-web，双健康 200；QQ、采集和 NapCat 保持运行。

## 2026-11-18｜网页与 QQ 复发取证

- 网页：在 web-access.jsonl 与 statistics-query-timings.jsonl 增加 refresh_id / refresh_outcome，沿用 queue_wait_ms / elapsed_ms / lock_wait_ms。巡检按 5xx 响应拆分原因，统计窗口内可关联的准备中任务数，以及其中有完整 HTTP 200 结果回包的任务数。旧日志为原因未标记；磁盘旧缓存没有任务 ID。一个任务可由多个客户端共享，计数代表任务及响应，不代表独立用户。未改筛选、队列、缓存和告警阈值。
- QQ：仅实际触发发送告警且有 TimeoutError 时，将发送起止时刻、邻近内存压力和 NapCat 有限日志扫描计数写进 alert-events.jsonl 的 evidence。NapCat 读取限 120 行、3 秒，不记录原文、账号或消息。缺数据显式记为空或不可用。07:14 事件回放识别 3 个超时时段、邻近峰值 memory PSI full avg10 37.74%；该范围的 NapCat 日志未提供可归因的发送错误标记，历史根因仍未确认。
- 验证：12 项刷新回归、窗口分类/去重、证据缺失及告警入账专项通过；隔离运行生产 HTTP handler 验证 503→503→200 与 worker 共用随机 ID，未写入 URL 查询条件。巡检已有三项状态测试断言失败，对照上一生产版本一致。线上只读核对 active_observations=0、队列等任务、起手分析空闲且无在途连接；经用户授权重启 ygo-web 一次（3034845→3117781），双健康 200，线程栈确认新版模块已加载。08:14:58 巡检正常退出。未发 QQ 测试消息或触发生产冷查，完整生产样本待自然查询或复发。
- 版本与回滚：SHA256 前 16 位 statistics_refresh.py=bb507d8e9977f47c、healthcheck.py=96fc53c908a781cf。备份 data/config-backups/observation-20261118/。回滚前核对最新线上差异，恢复实际备份并保持 ygo:ygo；巡检下轮生效，web 文件回滚另需授权重启 ygo-web。未提交或推送。

> **11-18 网页 503 与 QQ 发送告警复核（2026-11-18）**：07:14/07:24 两条告警均已自行解除。单卡统计页改为首次聚焦卡组筛选框时加载分组，两个输入框共享请求；计算中自动重试。巡检区分发送异常、超时与完整回复未确认，网页告警说明重试响应也计数。三文件已上线，无需重启。

## 2026-11-18｜07:14 QQ 发送与 07:24 网页 503

- 网页告警窗口 65 个请求中 21 个 503，card-report 16、groups 5。503 多在约 1 秒后返回，旧日志响应状态为 unknown。同段后台 group-list 19.6–31.2 秒、card-report 50.3–97.1 秒，所见任务均完成 200，card-report 最长排队 35.9 秒。之后两接口均返回 200。日志无查询关联 ID，无法逐条对应前后端；07:34 主告警解除，07:45 次级告警解除。单卡页原来打开即发完整分组请求，本轮改为按需加载；仅对 query_busy 按 5/10/15 秒间隔重试，最多等 120 秒，保留手输。
- QQ 三次 send_group_msg 超时均为 delivery_uncertain，涉及两条完整回复未确认的指令。07:17 和 07:58 均有真实群回复回执，07:23 告警解除。07:14 同时记录 38% 的内存回收压力，发送超时根因尚未确认。保持告警阈值，未重发、扫码、发测试消息或操作 NapCat。
- 部署备份 data/config-backups/cold-groups-alert-20261118/；SHA256 前 16 位 statistics_cards_report.js=89c0c2a314290980e、statistics_cards_report.html=8f0530c21f726b78、healthcheck.py=b9b9cb83c88df7d7。Node 语法、5 项刷新回归、卡组焦点/合并/重试专项、Python 编译、混合发送错误专项和线上历史窗口回放通过。旧巡检测试三项断言失败，生产基线同样失败。线上 8787/8788 健康 200，认证页面及 JS 200 且内容一致，巡检退出 0，web/QQ/collector PID 不变，QQ online。未主动触发生产冷查，实际提速待自然使用验证。未提交/推送。
- 回滚先核对最新差异，再恢复本次三文件实际备份并保持 ygo:ygo。静态文件下次请求加载，可强刷；巡检下轮加载，无需重启。

> **ourygo构筑链接修改/部署/上传/收尾已授权，额度阻塞（2026-11-17）**：用户明确要求按已确认方案修改、部署、上传master、写收尾文档；本轮授权包含完成该改动所需的ygo-qq服务重启（仍须避开录制及在途任务），无需重复索取同项部署许可；NapCat不动。方案仍为复用ourygo编码逻辑、同份构筑主卡/额外/Side、保留图及原推断规则。启动检查五小时用量97%，未恢复；AGENTS §2.5要求至少保留40%，到停止线仅保存成果/交接，尚无明确额度例外。未启动业务修改/测试/部署/上传，不能宣称完成；待用户明确允许本轮突破额度限制或额度恢复再实施。版本/线上状态/回滚仍沿用既有版本。

> **QQ构筑YDK改用ourygo链接已授权、待实施（2026-11-17）**：用户澄清不需要QQ附件，并明确同意今后“构筑”YDK使用deck.ourygo.top编码网址。当前service._deck_build_text仍生成/s/<token>/build-ydk；现有deck_links.ourygo_url可复用。最小改动仅替换构筑命令YDK链接生成及相应提示，保留构筑图、当前选定构筑与推测Side冲突规则；需核对同一结果主卡/额外/Side编码一致性，不改取源/命名/推断算法/安卓/NapCat。外站本轮连接失败，自动下载实际行为尚未验证，不承诺外站可用性。最新五小时用量96%，按AGENTS §2.5停止开发，仅保存已确认需求，未改业务代码/部署/重启/提交。待额度恢复实施测试；上线ygo-qq重启仍需明确授权。此前“直接发送附件”条目已被本条用户澄清取代。

> **QQ构筑直接发送YDK待实施（2026-11-17）**：用户反馈链接下载为txt，希望直接收到ydk附件。只读核对开发目录D:/pythons/qq-replay-bot：service.py构筑当前返回CardReply（图片+build-ydk链接），qq.py发送只组装文本/图片，未实现文件上传；share_build.py下载类型text/plain; charset=utf-8，已设Content-Disposition的.ydk文件名（statistics_build_detail.ydk_filename）。文本类型及无扩展名URL可能触发QQ下载器按txt保存，尚未抓取实际响应/客户端复现，不作已实证根因。需求最小范围：复用同次构筑结果与现有ydk/ydk_filename生成附件，群/私聊文件发送、失败回退链接，沿用推测Side规则；不改算法/安卓/NapCat。五小时用量95%，按AGENTS §2.5停止新增开发，本轮仅排查与交接，未改业务代码/部署/重启/QQ发送/提交；业务版本与回滚保持原状。待额度恢复后开发测试；生产QQ重启仍须明确授权。

> **QQ单卡胜率使用/起手双结果已部署上传（2026-11-17）**：用户授权最多6%。代码master `aaf1ee93eb502669`，收尾版本`a9a0bd5ac0690fb0`已push/远端一致。单卡胜率按【实际使用】→【起手抽到】分别发送；双方当前前200，总体/先后攻/两个Top5均保留。起手按initial_count>0，抽到未用计入、过程抽到/未知起手不计，一局多张仍计一次；平局进分母。人口/事实/对手/热门卡组各读一次，两份结果仅内存聚合；综合卡片资料新增独立起手节点。只改card_winrate.py/service.py，未改数据库/事实提取/取源/使用量/流向/卡组口径。33项本地测试、3项服务器Python3.12专项、编译通过；最终提交diff --check通过（首版收尾EOF空行已规范）。上线前两文件与HEAD、部署后与候选LF归一核对一致。备份`data/config-backups/card-opening-20261117-2210/`；rawSHA前16 card_winrate=`951b606f83a4b387`/service=`52aad1845f6fba55`。录制0、无QQ在途任务时仅重启QQ；首进程3036641因Store初始化数据库锁失败，systemd一次自动重试后3036816在线，qq-status process_id与MainPID一致；旧PID3034847。其他三服务active，8787健康200/28天；NapCat未动。回滚diff后恢复本次两文件备份、chown，重新授权仅重启QQ；无需DB回滚。未发测试消息/全库重查询，真实群双条回复与耗时待用户使用验收；拆分不代表首条能提前返回，不声称67秒瓶颈已优化。用量60%起→64%末（约4个百分点，账户整数读数），在最多6%内。详见[收尾](docs/wrapup/WRAPUP_CARD_WINRATE_OPENING_20261117.md)。


> **QQ单卡胜率双口径待实施（2026-11-17）**：用户新增需求：单卡胜率分两次发送，分别为实际使用、起手抽到；双方当前前200沿用，使用量/流向/卡组范围不动。已只读检查card_winrate/service/card_identity，起手不能直接用drawn（含过程抽到），应核对initial_count证据和未知值语义；两份结果需共用人口/事实/对手/热门组数据，避免重复全库扫描。service当前返回单字符串，card_profile组合及实际双条发送机制也需覆盖测试。未改代码/部署/重启。五小时用量59%，按§2.5至少保留40%且余量不足安全收尾时不启动非平凡开发，等待额度恢复或用户明确调整本轮额度约束。


> **QQ单卡胜率慢请求只读核验（2026-11-17 21:39:32请求）**：trace=13774580799c，部署后的QQ PID3034847处理；首次反馈386.507ms，统计锁等待0.315ms、执行器等待0.773ms，handler=67437.693ms，结果发送455.520ms，21:40:40最终成功发送，生命周期68301.871ms/reply_confirmed。不是在队列中久等，也未因部署重启丢任务；瓶颈已定位到统计计算整体，现有QQ埋点不能继续拆SQL/身份/事实/饼图各段，不能宣称其中某段已实证。代码路径：前200人口的eligible_views先扩大读候选并处理源/身份，后筛双方排名；此外热门卡组榜再次调用前百population/eligible_views。结果缓存与人口缓存只有30秒，重启后为空；28天改动并未立刻补出已删除历史，不应声称库已翻倍。未新增业务查询、未改生产或重启；“约几秒”提示与此次68秒实测不符，性能修复另行评估。此轮起用量58%，保留至少40%要求仍生效。


> **28天保留及QQ单卡胜率前200已部署上传（2026-11-17）**：代码master `67ca730f69676d95`已push，远端一致。用户明确仅单卡胜率双方当前前200；使用量/流向/卡组及饼图选组维持前100；标题“对前百卡组胜率最高的5个（使用后）：”。28项测试与Python/JS语法检查通过，15生产文件提交前LF归一核对全一致。备份`data/config-backups/retention28-20261117-2138/`，旧到期值JSON已保存，32,287条未到期记录延长至28天，旧14天到期0条；已删除数据不能恢复。QQ/web/replay-api/collector在录制0且状态新鲜时重启，四服务active、8787/8788健康200、健康保留期28、QQ state=online，NapCat未动。新PID：collector3034841/replay-api3034843/web3034845/QQ3034847。rawSHA前16 retention=f156872e646564fa/card_winrate=173aa3b314b36ae1/card_statistics=629aecfcab08358a/migration=3118810221553ad7。保留share.py线上既有修复，未纳入其他会话脏文件或安卓改动。回滚：diff后恢复本次实际备份与old-deadlines条件匹配恢复，重新授权相关服务重启。真实QQ业务回复及28天增长后性能待使用验收；未发测试消息。详见[收尾](docs/wrapup/WRAPUP_RETENTION28_CARD200_20261117.md)。用量55%→56%（中途读数，非精确计费）。


> **28天保留及QQ单卡胜率双方前200（2026-11-17，本地完成，未部署）**：仅单卡胜率总体、先后攻、对阵使用双方当前前200；使用量、单卡流向、卡组统计及前百饼图选组维持前100。标题为“对前百卡组胜率最高的5个（使用后）：”。统一保留期28天；query_core读取统一常量，相关文案同步，名次缓存新鲜度不改。新增tools/extend_retention_28.py默认只读，带--backup新路径才保存旧到期值并迁移尚未到期的旧14天stat_games记录，幂等；已清理数据不能恢复。28项测试通过（胜率8、保留5、迁移1、卡组11、人口3），Python编译与JS语法检查通过。线上只读核对14文件：13与HEAD一致，share.py的线上matchup_labels传self.store._db修改已保留合并。未提交推送/生产写入/迁移/重启，其他会话脏文件未动。部署需再diff最新生产、备份/chown，批准相关Python服务QQ/web/collector/replay-api重启加载新规则，避开录制；NapCat不动。迁移需避免旧清理进程竞争。回滚恢复实际生产文件备份与迁移JSON旧到期值（仅匹配迁移后的值，保护后续修改），再授权重启。容量/查询成本及线上真实命令验收待部署后核验。 retention_policy.py SHA=f156872e646564fa bot/card_winrate.py SHA=173aa3b314b36ae1 bot/card_statistics.py SHA=629aecfcab08358a tools/extend_retention_28.py SHA=3118810221553ad7

> **matrix-cell 摘出全局查询锁（2026-11-17 15:57，重启 ygo-web；提交 `b2c9e52`）**：把上一轮定位到的真凶处理掉。**①改动**：`bot/statistics_portal.py` 的 `route()` 把 `/statistics/api/matrix-cell` 加进“不抢全局 `_query_compute_lock`”的豁免名单，另建 `self._cell_lock`（独立 `ObservedQueryLock`）只保证“同时最多一个 matrix-cell”；等闸超时仍回可重试的 `query_busy`（503 + `Retry-After: 3`）。`bot/web_perf_metrics.py` 的 `task_label()` 白名单补 `matrix-cell`，锁标记不再写 `other`。**②为什么这么切**：该接口与矩阵网格同样跑全库 `eligible_views`，冷算百秒级；它挂全局锁时把 matrix/roster/card-report 一起堵到 8 秒超时，14:10–14:49 的 47 次 503 由此而来。**③代价**：不再与其他重查询串行，最坏会同时跑两个 `eligible_views`（2 vCPU / available 330MB，可接受，但要盯着 PSI）。**④验证**：连发三次无效参数请求，`web-access.jsonl` 记到 `lock_task=matrix-cell`、`lock_wait_ms≈0.01`、`lock_hold_ms` 正常归还，无 `query_busy` 残留；`/health` 200、`ygo-web` SubState=running、重启后 5xx=0。**⑤回滚**：`data/config-backups/matrix-cell-lock-20261117/`（portal `cc85413…`、metrics `74d6536…`），scp 回去后 `systemctl restart ygo-web`。**⑥没做**：真实的矩阵格重算一次都没打（怕在 330MB 余量上再堆一次全库扫描）；首个人工点格子才是真正的耗时测量，新观测判据会在 ≥60 秒时记 `web_stall`。

> **观测补齐第二轮：接口级判据（2026-11-17 15:45，只换 `tools/healthcheck.py`，未重启任何服务）**：用户问“为何观测脚本没查到这些东西”。答案是**观测层次不对**，不是漏了一次采样。**①结构性失明**：`/health` 在 `bot/statistics_server.py:40` 被 `raw in ('/health','/favicon.ico')` 直接短路返回，**根本不碰库**，所以数据库/全局查询锁这一层怎么坏它都是 200；旧判据（unit active、8787/8789/8788 端口、`/health`、可用内存、PSI、QQ 登录、发送失败）全在进程/机器层，14:10–14:49 那 40 分钟里**一条都不会响**（`data/health.log` 实测该时段零记录，`health-state.json` 无 active 项）。**②信号一直在，只是没人读**：`data/logs/web-access.jsonl` 每行都有 `status`、`elapsed_ms`、`lock_wait_ms`、`lock_hold_ms`、`lock_task`，matrix-cell 那条写着 `elapsed_ms=163043`、`lock_hold_ms=163037`、`lock_task="other"`——直到人工翻日志才发现。**③计数口径被 503 语义污染**：全库 15 处 `_reply(503,…)`，既有真错（`sqlite3.Error`）、也有'统计正在计算，请稍后重试'（`_query_busy_reply`，带 `Retry-After:3`）、还有'暂无卡组档案'，单看次数会全天误报。**改法**：新增 `recent_web_trouble()` 只读访问日志尾部（2MB，不连库不发探测）+ `web_issues()` 产事实，按"次数 + 占比 + 耗时"分四档：`web_5xx`（P1，≥20 次/10min 或 占比≥50% 且 ≥10 次且总请求≥30）、`web_5xx_mild`（P2，≥5 次）、`web_stall`（P1，单请求或单次持锁 ≥60s）、`web_slow`（P2，≥30s）；`hold` 分别 0/300/0/60，`repeat` 7200/7200/3600/3600，日报加"网页接口：最近 30 分钟 5xx N 次，最慢请求 X"。**回放验证**（用真实日志按 10 分钟窗口重放 169 个窗口、按 repeat 去重）：11-16 全天 10 封（该日白天 23 个窗口确有 5xx，card-report/groups/recordings 反复 503）、11-17 截至 14:46 共 4 封，其中 **14:40 命中"网页接口卡死：/statistics/api/matrix-cell 单次请求用了 2 分 43 秒（持全局查询锁 2 分 43 秒，锁标记 other）"**，正是上一轮人工翻出来的那一笔；01:00 那次占比 73% 但总量只有 15 个请求，按新规则降为 P2 走日报，不半夜叫人。**部署**：备份 `data/config-backups/healthcheck-webprobe-20261117/healthcheck.py.bak`（sha256 `4b0f2d89…`），新文件 sha256 `8e78fd06…`、`ygo:ygo 644`、`compile()` 通过；定时器每次重新 exec python，**无需重启任何服务**。`--check` 干跑 `issues=[]`、`--resources --dry-run` 正常。**踩坑**：`--check` 不是合法参数（脚本只认 `check`/`dry-run`），传 `--check` 会落进正常巡检分支（非 DRY）——本轮因此误跑两次完整巡检，实测无副作用（服务全 active、`issues=[]`、未发信、`health.log` 与 `alert-events.jsonl` 无新行）；以后干跑一律用 `python3 tools/healthcheck.py check`。**仍缺**：`bot/web_perf_metrics.py:49` 的 `task_label()` 白名单没有 `matrix-cell`（所以 `lock_task` 记成 `other`），改它要随 ygo-web 一起重启，与 `/statistics/api/matrix-cell` 摘全局锁那笔合并做。

> **WAL 只读事务根治 + 只读连接加 128MB mmap（2026-11-17 14:31/14:38，只重启 ygo-web）**：承接 14:15 的 IO 治理，本轮做原计划的第 1、2 步。**①WAL 530MB 的准确根因**：`bot/store.py:55` 只读分支建连后 `execute('BEGIN')` 再无人提交，`statistics_server.py:178` 的 `ShareApp(Store(readonly=True))` 是常驻单例 → 整条连接从启动起一直握着读快照 → checkpoint 永远越不过读标记，`journal_size_limit=128MB`（`store.py:67` 确实设了）形同虚设。`get_link` 里的 `COMMIT`+`BEGIN` 是当年为“QQ 新建分享链接要可见”打的局部补丁，只覆盖打开分享页那一条路径。**改法**（`store.py`）：只读分支改 `isolation_level=None` 自动提交、去掉常驻 `BEGIN`、去掉 `get_link` 的 COMMIT/BEGIN 补丁、给 `fact_details` 的 5 条 SELECT 单独包 `BEGIN…rollback`（一致性只保留在一次调用内）；同时加 `PRAGMA mmap_size=134217728`。**②mmap 覆盖**：`statistics_portal.py` 新增 `open_readonly()` 统一入口（`mode=ro` + `row_factory` + 128MB mmap），把 12 处请求级只读连接全部切过去（原来 11 处是裸 `sqlite3.connect`，默认 `cache_size=2MB`/`mmap=0`，2.3GB 库每次查询真读盘）。**踩坑**：第一版在 `open_readonly` 里加了 `PRAGMA query_only=ON`（原代码没有），结果 `statistics_recording_filters.py:96` 的 `CREATE TEMP TABLE` 被禁写，`recordings` 每次抛 `sqlite3.Error` 被 `except` 吞成 503「统计暂时不可用」，而且 503 会被 `QueryRefresh.errors` 缓存、`COOLDOWN` 内每次秒回 503，看起来像接口全挂——已去掉 query_only，仅靠 `mode=ro` 保证只读。**实测**：重启前 `wal_checkpoint(TRUNCATE)` 返回 `busy=1`（130,179 页只写回 121,906）；重启后同一命令返回 `(0,0,0)`，WAL **530MB → 0**，磁盘剩余 15G→16G；随后稳态 **7.7–18MB**，`PASSIVE` 全 `(0, n, n)` 无残留。`io pressure full`：改前 `avg10` 21–42%、`avg60` 24–34%，改后 `avg10` **1.2–12.3%**（`card-report-precompute` 落在 `:12/:32/:52` 时会短时冲到 32%），`load` 6.16 → **0.6–1.4**，可用内存 271–405MB → **359–432MB**，web RSS 202MB → 145MB。接口验收：`/statistics/api/recordings` 200（1.6MB，命中缓存 0.2s）、`/deck-naming` 200、`/card-report` 200、分享页 `/s/<token>` 200 且“分享链接有效至”文案正常；`ygo-web` 重启后 journal 无 error/locked/traceback。**部署**：备份 `/opt/ygobot/data/config-backups/mmap-wal-20261117-143050/`（store.py 35,100B、statistics_portal.py 86,634B 原件）；`store.py` sha `937f1402…`、`statistics_portal.py` sha `cc854137…`；仅重启 `ygo-web` 2935250→2973152→**2975323**（两次：第一次修 query_only 回归），**QQ 2937666 与 collector 2793834 未动**，三服务 active、8787/health 200。**未做**：`recordings`/`card-report` 冷算仍要 31s/51s（`recordings_eligible_ms` 18.9s、`eligible_sql_ms` 7.2s，是查询成本不是 IO，需另开一轮）；collector 自身持续读 4.8MB/s，写入连接未加 mmap（要重启 collector，观察期不动）；QQ 侧 `deck_naming.connect` 同样未加（要重启 QQ）。回滚：恢复备份两文件 + `chown ygo:ygo` + 重启 web（WAL 会重新涨，不影响正确性）。

> **IO 饱和治理第一步：三个全库扫描任务降频并错峰（2026-11-17 14:15，只改 systemd 单元，未重启任何服务）**：用户问“CPU 卡死有没有办法修”，实测结论是**CPU 从来不是瓶颈**——`/proc/pressure/cpu` 的 `full avg10/60` 全程 `0.00`，而 `io full avg60` 常态 **24.5%**（13:32 卡顿时 34.75%）。三个定时任务的墙钟时间与 CPU 时间严重倒挂：`side-inference` 单轮 **302.8 秒墙钟 / 78 秒 CPU**（扫 2,883 玩家、considered 863、skipped_cached 783、`inferred` 仅 **5** 条，`reason=max_seconds`），`roster-precompute` 每 **4** 分钟一轮、单次 12–55 秒而 CPU 仅 6–13 秒，`card-report-precompute` 35 秒墙钟 / 13 秒 CPU。**占空比合计峰值 64%（side 50% + roster 10% + card 4%），且 5/10/15 分钟周期几乎每轮重叠**。往下再查一层发现 IO 慢的物理原因：全项目**只有 `game_counts.py` 设了 `cache_size=-2048`（2MB）**，`mmap_size` 全程为 0，而库 2.3GB / 602,822 页、`buff/cache` 只剩 369MB——每次全库扫描都是真读盘。**本轮改动（纯调度，零代码、零口径）**：`side-inference` 周期 10→20 分钟、`--max-seconds 300→180`（`--limit 20` 保留，实测它本来就凑不满）、相位 `:00/:20/:40`；`roster-precompute` 周期 4→10 分钟、相位 `:06/:16/:26/:36/:46/:56`；`card-report-precompute` 周期 15→20 分钟、相位 `:12/:32/:52`；同时删掉 `side` timer 的 `RandomizedDelaySec=60`（它会破坏相位）。**踩到的坑**：`statistics_portal.py` 的 `PRECOMPUTED_ROSTER_SECONDS = 900`，最初按 15 分钟周期改会正好卡在 TTL 边界，每轮留约 25 秒“过期空窗”，期间页面回落到 30–90 秒同步慢路径、反而更卡——已改回 **10 分钟**（周期 600s + 单次最长 55s = 655s，余量 245s）；`PRECOMPUTED_CARD_REPORT_SECONDS = 28800`（8 小时），20 分钟周期余量充足。**校验**：脚本验证 60 分钟窗口内三者**零重叠**，占空比合计 64%→24%；`daemon-reload` + 三个 timer restart，`systemctl show side-inference` 确认 `max-seconds 180`、`CPUQuotaPerSecUSec=500ms` 均保留；下次触发 roster 14:14:59 / side 14:20 / card 14:32。**回滚**：备份 `/opt/ygobot/data/config-backups/io-throttle-20261117-141128/`（6 个单元原件），恢复后 `daemon-reload` + restart 三个 timer 即可，无需重启服务。**未做**：`mmap_size`/`cache_size` 需改代码并重启 web/QQ/collector（QQ 在观察期），留下一轮；WAL 已从 344MB 涨到 **434MB**，`journal_size_limit=128MB` 依旧失效，长读事务 P1 未修。

> **观测补齐：PSI 压力与 QQ 发送失败判据（2026-11-17 13:47，只换脚本、未重启服务）**：用户报“机器人忽然没反应”，查得 13:32–13:35 群回复连续 `send_group_msg` 8 秒超时（`delivery_uncertain`，NapCat 侧 `Timeout: NTEvent ... sendMsg`），而当时三个服务 active、端口全在、`/health` 200、可用内存 300–450MB、磁盘 56%，**所有旧判据全绿**。根因是整机资源被压住：load 6.16、io pressure `full avg60=34.75`、swap 用到 1.1GB，`memory full avg10` 13:31 的 0.23 飙到 13:32/13:33 的 43.39/46.39，同期 `ygo-qq` cgroup 6MB→220MB（进程被换出），叠加 13:29–13:35 `side-inference` 全量扫描 2880 玩家。**旧观测的盲区**：`memory_sample.py` 每分钟采 PSI 但文件头写明“供事故复盘”、无人判读；`healthcheck --resources` 只有 available<80MB/磁盘>85%/WAL stall 三条；`--heartbeat` 的 `check_qq` 只看在线+有无群消息（群里正活跃，全绿）；`qq-diagnostics.jsonl` 里的 `api_error/TimeoutError` 没有任何计数判据。**改动**（仅 `tools/healthcheck.py`，rawSHA 前16 `4b0f2d8915420140`）：①新增 `read_psi()` 与 `psi_memory`/`psi_io` 判据（full_avg10 > 35，hold 60s ≈ 连续两次巡检）；②新增 `recent_send_failures()` 读诊断日志尾部 512KB，5 分钟内 send 超时 ≥3 次或 `send_failure` ≥2 次报 `qq_send_fail`（P1，hold 0、repeat ≥1h）；③`observation` 增加 swap 与 PSI 双值，日报可见趋势；④补三条 CHECK_META 文案（人话版影响/动作/后果）。**阈值依据**：回放 11-17 全天采样，白天常态 15–25、凌晨有 36/48 单点，只有 13:32–13:33 连续两跳；"连续两次超标"语义下阈值 30/35/40 均只命中本次 1 次，取 35 留余量，不产生夜间噪音（且 P2 在 23:00–08:00 静默）。**验证**：本地 py_compile；线上 `--resources --dry-run` → `issues: []`，observation `PSI 内存 full 1.1（60s 1.8）、PSI 磁盘 full 24.5（60s 15.4）`；`healthcheck check` → `issues: []`；回放 45 分钟窗口 `({'send_group_msg': 4}, 3)`、当前 5 分钟窗口 `({}, 0)`；真实触发 `ygo-health-resources`/`ygo-health-heartbeat` 均 `status=0/SUCCESS` 且无新告警；`render_alert` 两条正文渲染通顺。**部署**：备份 `/opt/ygobot/tools/healthcheck.py.bak-20261117-134712`（42164B，线上原版），`install -o ygo -g ygo`，线上 sha 与本地 LF 归一化逐字节一致；**未重启任何常驻服务**（oneshot timer 每 60 秒重读脚本，改完即生效），NapCat 未动。回滚：恢复该备份文件即可，无需重启。遗留：`side-inference` 与 `card-report-precompute` 未错峰（本次卡顿的直接触发源，属调参、需授权）；WAL 仍有 371MB 高水位（未写回 34MB，已知 P1 长读事务）。**提交（13:57）**：master 两个提交已 push —— `2740536` chore 落地线上 healthcheck 基线（仓库内该文件停留在 11-03 的 17KB 版，线上已跑 11-11 的 41161B/LF 版，按部署前实际字节 `30e76dc1` 补交，仅记录事实、不改行为），`240b4f6` fix 本次三条判据（增量 167+/9-，blob 与线上 LF sha `4b0f2d89` 逐字节一致）。**注意**：`PROJECT_HANDOFF.md` 与 `docs/core/LESSONS.md` 不在 GitHub 仓库内（仓库 `docs/` 仍是平铺结构，从未收录这两份），本轮只有 `tools/healthcheck.py` 入库；`tests/test_healthcheck.py` 的 3 项失败为基线既有（`update_alerts` 返回由二元组改四元组，测试未跟上），本次未新增失败。

> **对局胜率回复移除构筑指纹（2026-11-17，已部署）**：按用户反馈，QQ正文仅保留最新构筑名和录像范围说明，不再显示内部指纹；统计逻辑不变。11项测试/编译通过，生产输出断言通过。SHA前16 `8c328676ca7aa837`，备份 `data/config-backups/game-winrate-display-20261117/game_winrate.py`，录制数0时仅重启QQ 2936622→2937666，health200/三服务active。回滚先diff再恢复该实际备份、chown、编译，经授权重启QQ。收尾补记于 [最新构筑修复收尾](docs/wrapup/WRAPUP_GAME_WINRATE_BUILD_20261117.md)。

> **对局胜率最新构筑范围修复已上线（2026-11-17 11:10）**：用户授权新增五小时8%完成修复、部署、上传及收尾。game_winrate直接复用statistics_build_detail.query(scope=build)的matches，与当前构筑录像同一范围，含同场换备局；总体/四分项/Top5大局/未知计数全部限定，回复显示基准，无可靠首局不回退全历史。亚翁验收8场23局、14胜9负60.9%（旧261局混入其他构筑）；四分项3/5/8/7局。11项胜率测试（含真实SQLite/录像范围回归）+5项单卡胜率通过，本地/生产编译通过；线上候选13.81秒、部署后11.89秒，缓存命中。生产SHA前16 94c4d7d5769611c8，先diff旧版并备份data/config-backups/game-winrate-build-20261117/game_winrate.py，录制数0时仅重启QQ 2935248→2936622，NapCat未动且已连接，web/collector未操作，三服务active/health200。master `25b7d73f476462d3` 已提交并push，ls-remote一致；额度63%→68%，约5个百分点。回滚先diff最新，再恢复上述单文件实际备份、chown、编译，经授权重启QQ；不回滚数据库。详见[收尾](docs/wrapup/WRAPUP_GAME_WINRATE_BUILD_20261117.md)。

> **QQ 新命令「对局胜率 [玩家名]」已上线（2026-11-17 10:43，已重启 ygo-qq）**：用户需求——主卡局先攻/后攻、Side局先攻/后攻胜率 + 对前百饼图占比最高 5 个具体卡组的大局胜率（xx=玩家名，用户确认）。新模块 `bot/game_winrate.py`：复用 `eligible_views(player=…)` 资格路径（与构筑/换备同源，14 天保留窗）、`card_statistics._opponent_rows` 逐局对手、`card_winrate._popular_decks` 饼图人数口径（与「单卡胜率」同源），30 秒结果缓存。口径：主卡局=该场第1局、Side局=第2/3局；先后攻按该小局自己座位；平局进分母；胜负/座位未知单独计数不进分项；大局=同一场 BO3（observed_session_id）按已收录小局汇总，胜局多即胜；**对手卡组按该场第1局命名**（实测同场各小局构筑推断与命名会微差，如「鹰身亚马逊」/「亚马逊」，严格唯一判定会误伤 35/99 场，改为第1局优先+缺失回退后误伤清零）；无法判定/对手不唯一单独报数不计入。接线：`commands.py` 解析、`service.py` 分发+慢命令提示+统计队列名单、`help.py`【🔍查玩家】补一行。测试：新增 `tests/test_game_winrate.py` 9 项 + parse 3 例，连同 `test_card_winrate` 共 19 项通过；服务器 3.12 py_compile + 线上只读冒烟（亚翁：261 小局、4 分项、Top5 大局 12/2/5/6/3 场，15–22 秒/次冷算）。**部署**：备份 `data/config-backups/game-winrate-20261117/`（service/commands/help 原件）；4 文件 scp+chown，线上 sha 与工作树逐字节一致（service `64896657…`、commands `a6b55947…`、help `06706f7e…`、game_winrate `cdd93c84…`）；10:43:35 经用户确认重启 `ygo-qq 2793752→2930570`（NapCat 未动、已连接收事件，web/collector 不动，8787=200，三服务 active，重启时 active_observations=0）。**提交**：master `50e5496`（chore：落地另一会话已部署未提交的 QQ 观测基线 qq/qq_diagnostics/service phase 埋点，内容与线上逐字节一致，否则新 service.py 无法入库）、`23c4ae8`（feat：命令本体 6 文件）、`aac81a0`（docs/features），已 push、ls-remote 一致。回滚：恢复备份 3 文件 + 重启 ygo-qq（game_winrate.py 多余文件可删）。注意：本地工作树 `bot/service.py` 此前缺失线上 phase 埋点，本轮已按线上基线重建再叠加改动，勿用旧备份覆盖。遗留：无。

> **卡图串卡治本 + 台账巡检补图已上线（2026-11-17 09:30，只重启 web）**：承接昨日卡图保底轮 §六遗留 1、3，用户授权继续。改动集中在 `statistics_local_cards.py` `954efdbbe4e860b1`：**写入侧**——`_schedule` 大图不再按 ±1e8 猜号循环请求/落盘 `ygopro/pics/`（11-09 串卡根因），只按卡号本身下载落盘，超先行 ≥1e8 只认 super-pre 优先，CDN 全 404 转交 `ensure_full`（百鸽映射，按卡密落盘 `card-images/`）；`_schedule_thumb.try_thumb` 缩略图一律落盘 `thumbs/<卡密>`（11-10 串卡根因），删除恒假的 mapped 分支。**读取侧**——`_thumb_file`/`_existing_picture`（新增 data_dir 参数）读序统一为「本卡号 → 可信映射号 → 猜号旧文件兜底」，历史错图不再优先于可信来源；`prefetch`/`wait_for` 补认 `card-images/`（新 `_cached_full`），避免 QQ 构筑白等 30 秒。**新工具** `tools/card_image_miss_audit.py`：聚合缺图台账按卡补图（独立进程不受 web 冷却影响、每卡间隔 1s、`--limit/--json`），**首跑即把台账 2 张全部补全**——`23133136` 昨日走占位图，现 200 真图 163,171B jpeg + 7,816B thumb，占位→台账→补图→真图闭环。验证：本地 `test_card_naming_safety.py` 17 项（mock 网络零外联）+ `test_card_placeholder.py` 18 项回归全过；线上真图回归 4 项字节不变（`100268010`/`58406693`/`99522650`/`100268010` thumb）；web health 200、RSS 66MB；QQ/collector 未动（在录 + 观察期，跑昨日前版本，零影响，下次自然重启生效）。备份 `data/config-backups/card-image-naming-20261117/`。回滚：恢复该备份 + 重启 web、删巡检脚本。遗留：`resolve()` 全面接管 `page_urls`/`top100_pie`（低优先级）、历史猜号错图文件未清（读序已隔离，属数据治理）、巡检暂不设定时。详见 [专题](docs/topics/CARD_IMAGE_NAMING_SAFETY_20261117.md)。

> **卡图统一入口与保底已上线（2026-11-16 19:08，只重启 web）**：用户要求"卡图逻辑统一化，并且有保底"，明确授权实施。本轮做**统一冷却 + 占位图保底 + 缺图台账 + `resolve()` 统一入口**，不改取源优先级、不动缩略图候选号命名（串卡治本=按卡密落盘，留下一轮）、不动饼图与 `page_urls`。改动三文件：`card_image_cache.py`（新增 `resolve()`：本地→网络→占位图；`placeholder_path` 生成 240×330 灰蓝"图暂缺"WebP 落盘 `data/card-images/_placeholder.webp`；`cooling/mark_cooling` 同卡同用途失败后 600s 不再打源站；`log_miss` 台账 `data/logs/card-image-misses.jsonl` 同卡同入口 10 分钟去重；`ensure_full/ensure_thumb` 接入冷却）`15117e0c6f0ea228`、`statistics_local_cards.py`（`picture/web_thumb` 已确认取不到时返回占位图 200、不再 302 到会 404 的 CDN，并记台账；`thumb_picture` 缺图仍 None 交拼图画灰块、missing 统计与"不进 1 小时缓存"语义不变）`635d2254a84db5b5`、`card_search.py`（QQ 查卡全链失败发占位图 bytes，不再发慢链 URL）`7d5eefc898d4bd78`。首次请求缺图卡仍 302 CDN（省带宽），后台失败进冷却后稳定 200 占位图。验证：真图 `100268010` 200 jpeg 340,523B、`99522650` thumb 200 webp 不变；缺图卡 `23133136` 首请求 302→super-pre 映射号、二次请求 **200 webp 2,048B 占位图**、thumb 走映射号 101307047 得 7,816B 真图（正确兜底）；台账记 `portal-card-image` `cooling_placeholder`；本地自测 18 项全过（`.tmp-ops/card-image-unify-20261116/test_card_placeholder.py`）。web 重启 RSS 87MB 正常；**`ygo-qq`/`ygo-collector` 18:51 重启（早于本轮上传），QQ 查卡占底待其下次自然重启生效**，观察期不主动重启，旧进程行为不受影响（纯增量接口）。备份 `data/config-backups/card-image-placeholder-20261116/`（三原件）。回滚：恢复备份三文件 + `chown ygo:ygo` + 重启 web；占位图与台账文件可留可删。详见 [专题](docs/topics/CARD_IMAGE_PLACEHOLDER_20261116.md)，遗留（`resolve` 全面接管 `page_urls`/`top100_pie`、命名收口、台账巡检补图）见其 §六。

> **主卡 60 张加「60」卡组名前缀、且不做饼图大类（2026-11-16 19:05 部署，web/QQ/collector 三个服务都重启）**：用户要求“主卡数量为 60 时加一个『60』的卡组名前缀，这东西不参与饼图碎片的大类合成”，即不能出现「60」这个内环大类，但 60 张与非 60 张必须是两个卡组、不再被当成同一种。实现放在**命名层**，所有展示（饼图内/外环、卡组命名页、卡报、胜率榜、玩家页、QQ 出图）因此自动一致：`series_naming` 新增配置 `size_prefix_total`（默认 60，设 0 关闭）与 `size_prefix_label`（默认「60」，空串=用张数），`compose_name()` 在最外层（例外前缀之外）插入前缀；判定用**主卡实际张数**，不能用 `counted['total']`（它含额外卡 ×0.5 折算，60 主卡 +15 额外会算成 67.5，实测确实会漏判）。饼图侧 `deck_pie.group_names()` 把**纯数字**排除出字段集（官方标签里理论上可能出现数字标签），所以「60」永远不会升为大类，而 `match_fields` 靠子串匹配，「60烙印」与「烙印」仍同归「烙印」大类、只是外环各自成片。前缀不进 `basis['fields']`、不进 `stat_build_series`，字段明细/系列筛选/AI 口径都不受影响。**存量重算**：配置指纹变化会让全库 36,546 副都变“待重算”，而后台 `naming_loop` 每 2 分钟只走 200 副、且 backlog 只取“每人最新一场”口径（历史构筑根本进不去）——新增 `tools/recompute_series_names.py`（复用 `plan/apply_plan`，按 `--chunk` 分批提交、`nice -n 19` 跑），线上全量 **36,546 副约 2 分钟**跑完（6,540 副 38 秒实测）。**必须三个服务都换代码**：命名循环在 `ygo-qq`（`service.py`）、入库即命名在 `ygo-collector`、页面在 `ygo-web`；只重启 web 时实测残留 10 副旧版本构筑（其中 2 副 60 张没前缀），因为这些构筑不在“最新一场”口径里，后台 loop 永远追不到，只能靠脚本按 `scope=everything` 补。线上核对：**6,280 副主卡 60 张构筑全部带「60」前缀、非 60 张构筑 0 副被加前缀**、36,546 副版本串统一为 `…07931218a7cb5199`；真实库饼图实测 **71 个内环大类、无「60」**，1,399 个外环片里 512 个带前缀，`烙印` 大类 2,219 人（`烙印星辰` 924、`60死狱乡烙印` 478、`60艾克莉西娅教导死狱乡烙印` 312），卡组命名页前 100 里 18 人显示 60 前缀（`60混沌闪刀`、`60死狱乡烙印` 等）。新增用例 7 条（60/40 张、额外卡不触发、可关闭/改标签、前缀在例外之外；饼图两条），`test_series_naming`/`test_deck_pie` 仍是既有 2 失败 1 错误（HEAD~1 相同）。备份 `data/config-backups/size-prefix-20261116-1900/`（4 个原文件 + MANIFEST），重启 web **2788817→2791949**、QQ **2769000→2793752**（NapCat 已自动重连，日志有“正在接收 QQ 事件”）、collector **2753518→2793834**（重启时 `active_observations=0`），三服务 active、8787/health=200。rawSHA 前16：`series_naming 81c3cef633cb830c`、`deck_pie d2080886e6867685`、`series_naming_admin cf7065c13ec55cd8`、`statistics_deck_naming.html 438664ead43a5ba5`。master **`c199df6`** 已 push。**注意**：卡组命名/组合快照与饼图结果仍有 10 分钟缓存，部署后最多 10 分钟内页面还是旧名字；以后改 `size_prefix_*` 都要重新跑一次 `tools/recompute_series_names.py`（配置指纹变了全库都会待重算）。回滚：恢复备份 4 个文件 + `chown ygo:ygo` + 重启 web/QQ/collector，再跑一次重算脚本（名字会退回无前缀）。

> **「卡组命名」标签页治本：后台快照 + 注册表一次查表（2026-11-16 18:33 部署，只重启 web）**：承接上一轮遗留（`/api/deck-naming` 同步重算、无缓存，线上实测 6.1s，且一样会被 8 秒计算锁顶成 `query_busy`）。只读剖析定位到两处：①`list_rows` 每条请求都跑 `_latest_views`——`eligible_views` 全量扫（`inherit_first_game_types`→身份索引 2.5s + 确认表 1.7s）、再加一遍全量玩家视角，scope=200/all 还要为 2757 个榜外玩家查名次；`detail` 对榜内玩家走同一条全量路径（2.8s）；②`build_registry` 在 `detail` 里每次重建，且原文每张成员卡都调用一次 `card_identity.reference`（读等价表 + 2 次 `stat`），线上单次构建 **300ms+**。改法（**命名算法/口径零改动**）：新增 `statistics_deck_naming.snapshot()`，把“前 100 口径视角 + 全部已采集视角 + 未识别有效构筑 + 榜外名次”各算一次，交给现有 `QueryRefresh` 单 worker（key `('deck-naming',)`，`DECK_NAMING_STATS_SECONDS=600`）后台重算并落盘 last-success（1.3MB，读回有解析缓存），`list_rows/detail` 增 `stats=` 参数，不传时行为与旧实现一致；请求里只做筛选/排序/单人卡表读取，**不再抢全局计算锁**。`build_registry` 改为 `_identity_reference()` 取一次索引、按类查表（函数 `_identity_codes/_identity_expand` 已无调用方，删除）；`detail` 复用 `series_naming_admin._registry` 指纹缓存；榜内玩家改 `TRIM(player)=?` 匹配名单表——修掉 `'chatLDS '` 这类带尾部空格玩家点详情先 404、再走 1 秒网络查名次的既有问题。线上实测：列表 **6.1–9.4s → 0.06–0.13s**（scope 100/200/all/unnamed/搜索/卡组名搜索全量测），详情 **2.8s → 0.18–0.3s**，后台快照重算 17.5s（不在请求路径），`build_registry` 线上 300ms+→本机 27ms。等价性：真实 61k 视角库上 `list`（6 种 scope/查询）与 `detail` 与旧路径逐字节相等，差异只有榜外**名次**（快照冻结 10 分钟的 Arena 名次，实测相邻两次差 1 名）；`build_registry` 609 组输出哈希与 HEAD 完全一致（`f6cde9b8…`）。新增用例 `NamingSnapshotTests`（快照 vs 同步逐条比对、榜内外视角不串、榜内无视角不复活）。部署：备份 `data/config-backups/naming-snapshot-20261116-1830/`（deck_naming.py/portal/html/series_naming.py 原件），重启 web **2782207→2787501**（18:28）与 **2787501→2788817**（18:33，补 TRIM 修复），collector/QQ 未动，三服务 active、8787/health=200。rawSHA 前16：`statistics_deck_naming 9252515fc0591e61`（TRIM 版 `ccca71c6b1180c2e`）、`statistics_portal 58596b753880e79a`、`statistics_deck_naming.html 797ecec343480446`、`series_naming db3e1c6a7b72832a`。master **`a4b88a0`** 已 push。**注意**：名单/最新构筑/未识别集合与名次最多旧 10 分钟（页面状态行显示“统计基于 hh:mm”）；进程重启后首个请求仍会是 503 `query_busy`（页面自动退避重试，落盘快照能立即接上则直接 200）；`X-Statistics-State` 常显示 `stale`，因为 WAL 指纹在录制中一直在变，只是标签，不代表数据在重算。已知既有失败用例与本轮无关（`test_series_naming` 2 项、`test_statistics_portal` 2 失败 1 错误、`test_statistics_deck_naming` 1 错误，均与 HEAD~1 相同）。回滚：恢复该备份四个文件 + `chown ygo:ygo` + 重启 web。

> **组合编辑治本：后台快照 + 注册表缓存（2026-11-16 17:56/17:59 两次部署，均重启 web）**：用户反馈组合编辑“耗时特别长、经常 `读取失败 query_busy`”，随后追加“其他操作也很卡”。只读定位到三个叠加原因：①`/api/deck-naming/groups` 与 `/groups/<name>` 每次请求都全量重算——`usage_counts` 逐个最新构筑跑 `count_fields`，详情再重算一遍并全表读 `stat_builds`；②每步都重建 609 组注册表（`build_registry`），而 `card_identity.reference` 每次调用都 `Path.resolve()`+重读等价表，生产实测 **425ms/次**，一次保存要建 2–3 次；③这些请求排在同一条全局计算锁后只等 8 秒，撞上 roster/card-report 就 503，而命名页 `api()` 没有 `query_busy` 重试（主统计页有）。改法（**命名算法/参数/口径零改动**）：新增 `series_naming_admin.combo_stats()` 把“每构筑命中字段”算一次产出 `usage + used_by` 快照，组列表与单组详情都读它，由现有 `QueryRefresh` 单 worker 后台重算、落盘 last-success（`COMBO_STATS_SECONDS=600`），交互请求不再抢计算锁也不再同步重算；`list_groups/group_detail` 增 `stats=` 可选参数，不传时行为与旧实现逐字节一致（新增用例 `test_combo_snapshot_matches_direct_computation` 在真实 595 组数据上与旧路径比对 list/detail 全等）；`_catalog`/`_registry` 按文件指纹缓存；`_validate` 复用同一份注册表；`card_identity.reference` 记住 `resolve()` 结果、`_identity_db` 不再每次解析包目录；命名页 `api()` 对 GET 的 `query_busy` 按退避重试（最多 ~2 分钟，POST 不重试），列表状态行显示“使用数基于 hh:mm 的统计(十分钟刷新)”。线上实测：组列表 **25.5s（11-07 审计）→ 冷 1.3s / 热 32–37ms**，单组详情 **9ms**，搜索 29ms，后台快照重算 18.3s（不在请求路径），保存校验 557ms 冷、0ms 复用；`build_registry` 本机 2.7s→0.26s、线上 425ms。备份 `data/config-backups/combo-snapshot-20261116-1758/`（portal/admin/html 原文件）与 `combo-ops-20261116-1805/`（card_identity/series_naming 的 HEAD 副本 + admin 原文件）；重启 web 2741179→**2781468**（17:56）与 2781468→**2782207**（17:59:09，只重启 web，collector/QQ/NapCat 未动），三服务 active、8787/health=200、8788 接口 200。rawSHA 前16：`statistics_portal f3a59a7ea27c49ee`、`series_naming_admin c0a04d74724d6793`、`statistics_deck_naming.html 5f0104ac04769dd8`、`card_identity 2c85bdbcac66f906`、`series_naming b7b6eec661dc736e`。**遗留/注意**：组合统计最多旧 10 分钟（页面有标注）；进程重启后首次打开需等后台重算（页面会自动重试，冷启动约 18–60s）；「卡组命名」标签页（`/api/deck-naming`）仍是同步重算且无缓存，未在本轮范围。已知与 HEAD 相同的既有失败用例（`test_series_naming` 2 项、`test_statistics_portal` 2 失败 1 错误、`test_statistics_deck_naming` 1 错误）未受影响。回滚：恢复两份备份里的对应文件 + `chown ygo:ygo` + 重启 web。

> **QQ 构筑耗时加内部阶段 + 三条归因结论（2026-11-16 16:47 已部署并重启 QQ）**：QQ 观测数据已有 77 条完整生命周期，够定位层级但不够定参数。本轮只改 `bot/service.py`（rawSHA `5a812283ceb341b6`，前置 `be486247457f0d10`），在 `_deck_build_text` 内加 10 个阶段（`deck_cache_hit` 为命中标记，其余 `deck_index_replays/recover_sessions/visible_replays/replay_ids/share_link/build_query/thumb_wait/image_render/rank_lookup`）。**业务逻辑零改动**：AST 展平新增 `with phase(...)` 后与线上基线完全一致，py3.13/3.12 编译通过，未碰冻结逻辑与参数。原先担心的“38% 样本无 operation 标签”经核查是旧进程残留（2706023 共 15 条、2755663 共 3 条），当前进程 0 条，重启自愈，未为此改代码。备份 `data/config-backups/qq-deck-phases-20261116-164714/`，仅重启 ygo-qq **2760558→2769000**（web/collector/NapCat 未动），三服务 active、8787/health=200、qq-status online 且 process_id 已同步新 PID。
> **归因（只读，未上任何性能改动）**：① card_usage 首反馈 631ms 已够快，慢在 `statistics_wait` **41.8s**（占 54%），因为同期 web `refresh-worker` 持统计锁 `matrix` 49705ms、`cards-extra` 114463ms——QQ 排队时长由 web 后台刷新决定；自身 `statistics_collect` 28.8s、结果发送 2.8s。② deck_build 不排队（`statistics_wait` 1.2ms），66s 全在 `handler`；web 侧同函数 `/api/deck-detail` 实测 elapsed 30754ms 而 `eligible_sql_ms` 仅 5692ms（19%），**80% 在 `population()` 等 Python 侧，优化不该先加索引或加并发**。③ 样本仍薄：`statistics-query-timings.jsonl` 仅 54 条、deck-detail 1 条、QQ 每类 3–18 条，只够判断“哪个阶段是大头”。详见 `docs/topics/QQ_TIMING_OBSERVATION_20261115.md`。**待验**：真实「构筑」样本的 10 个阶段是否落盘。**population 剖析（17:00，只读，未改代码）**：`eligible_views(full)` 10.0s、`population(full)` 15.0s（sqlite execute 7.6s 占 50%，`inherit_first_game_types` 3.3s，`card_series.annotate` 2.6s 含 11,795 次 `json.loads`），而 `build_detail.query()` 带 player 只 7.3s——**算法层没有 60 秒级单点**，`recover_sessions_from_prefix` 是空实现；deck_build 的 66s 里有近 59s 在 query 之外的索引/可见范围/链接/缩略图/出图/排名，正等新阶段样本。同一条 `SELECT * FROM replays`（31,255 行）冷缓存 2017ms、热缓存 197ms，**差 10 倍**，说明长尾是 IO 争用放大（web 刷新 `matrix` 49.7s、`cards-extra` 114.5s 抢同一块盘），不是 QQ 代码慢。按 L20 只做「减少工作量/复用」：`_data_dir` 重复 `PRAGMA database_list` 三次、`all_replays()` 只为取 rel_path 却拉全字段、`_load_build_cache` 无进程缓存、身份继承每次重算，合计约 2–4s/命令。**并发/锁改造仍不建议**。回滚：恢复备份 service.py + 仅重启 ygo-qq。证据 `.tmp-ops/qq-obs-a-20261116/`，未提交推送。

> **卡报跳过资格诊断 + 剖析定位（2026-11-16 16:34 已部署并重启 web）**：`eligible_views` 每次查询都跑两条全表 COUNT 只为了填 `data_quality`（`current_unexpired_views` 等四个字段），卡报页面并不展示它们。新增 `with_diagnostics=True` 开关，`statistics_card_report._selected_rows` 传 `False`，卡报/`cards-extra`/`combo` 不再付这笔钱；`card_statistics`、`player_statistics` 等仍默认计算。同库 A/B（同一 `now`、16,815 个视角）：**21.6s → 13.0s**（当时 I/O 压力 31%），视角集合完全一致；代价是卡报 `data_quality` 少了那四个计数（页面未使用）。部署备份 `data/config-backups/card-diag-skip-20261116-1635/`，重启 web **2741179→2764999**（QQ 2760558、collector 2753518 未动），三服务 active、8787/8788=200。另新增 `tools/profile_card_report.py`（已部署，`nice -n 19` 跑）并完成一次剖析：安静时 100/100 默认报表 **22.4 秒**，其中 `eligible_views` 9.35s（内含身份继承 3.41s、源文件检查 0.94s）、`raw_tables` 事实读取 5.80s、`query` 自身聚合 5.28s、sqlite 执行合计 7.77s/413 次。结论：之前的 52 秒中位数主要是 I/O 压力放大，空闲只有 22 秒；下一刀应落在身份继承（3.4s）和事实 BLOB 读取（5.8s），而不是再加资格快照。master **`8c188c9`**（诊断开关）、**`d676878`**（剖析脚本）已 push。回滚：恢复备份两文件 + 重启 web。

> **身份索引每日回填定时器（2026-11-16 16:25 已上线）**：补上 15:59 记的遗留——`stat_match_identity` 只有手工回填工具、没有定时任务，旧进程/手工导入留下的缺口会一直累积，查询只能回退解析 `payload_json`（冷查约 14 秒，I/O 紧张时 178 秒）。新增 `ygobot-match-identity-backfill.{service,timer}`（单元文件已入库 `deploy/`）：每日 **04:50** 以 `ygo` 身份跑 `tools/backfill_match_identity.py --root /opt/ygobot`，`Nice=15`/`best-effort`，`Persistent=true`；只补缺失 digest、不重算已有行。16:25 试跑：**30,784 条录像全部已有索引、待回填 0，2.7 秒，Result=success/exit 0**；timer 已 enable，下次 11-17 04:50。与摘要的 04:40 错开 10 分钟，避免同时写库。回滚：`systemctl disable --now ygobot-match-identity-backfill.timer` 并删两个单元文件 + `daemon-reload`（不影响已有数据）。

> **帮助封存卡价 + 连续查卡各回一次（2026-11-16 16:14 与 16:19 两次部署，均已重启 QQ）**：①用户要求 `帮助` 文本不再出现卡价，代码全留：`bot/help.py` 删掉【💰卡价】整段（含查价示例），四行原文以注释保存在文件顶部，恢复时插回“订阅推送”之后即可；`查价 / 预定 / 我的预定 / 取消预定` 的实现（`commands.py`、`price_quote.py`、`price_reservations.py`、`service.price_watch_loop`）一律未动，`docs/FEATURES.md` 的“查价”小节标注为已封存。②修“连发多条卡片命令只回第一条”：根因是 `OutboundGate.submit` 只用 `(目的地, payload 摘要)` 做去重键，两次**不同**提问若结果文本相同（典型是都命中“没有找到卡片”）第二条被当成重复静默丢弃；改为键里再加请求标识 `trace_id`，同一请求内重试仍只发一次。改 `bot/reliability.py`、`bot/qq.py`（只提交 `request=trace_id.get()` 一行，工作树里另一会话的 phase/timing 改动未带上）、`tests/test_reliability.py` 新增一条用例。部署：备份 `data/config-backups/help-seal-20261116-1613/`，`help.py` rawSHA 前16 **`f362a1ee738c9e77`**；16:14:44 重启 QQ **2755663→2758715**（同时把 16:10 装好但未加载的去重改动一起激活），web/collector/NapCat 未动，三服务 active、8787/8788=200。③按用户要求把四个入口做成“敲门砖”：`parse_command` 开头短路 `查价 / 预定 / 我的预定 / 取消预定`，一律回 **“该功能已下线。”**，不再触发集换社设备或预定库（实现仍完整保留，删掉短路即恢复）。验证：线上 `HELP` 54 行且 `查价/卡价/预定` 均为 False；线上 `parse_command` 四个入口全回下线、`帮助` 仍解析为 `help`；线上代码直跑 `submit`——同一 payload 两个不同 request 两条都发、同 request 重试只发一条；进程启动时间晚于各文件 mtime。部署备份 `data/config-backups/price-offline-20261116-1620/`，16:19:54 再次重启 QQ **2758715→2760558**，三服务 active、8787/8788=200。master **`7bd2622`**（去重）、**`17f81ec`**（帮助）、**`92e97ac`**（文档）、**`9e62dea`**（下线提示）已 push、ls-remote 一致。回滚：`git revert` 或恢复备份 `help.py`/`commands.py` + 重启 QQ；`reliability.py` 兼容旧调用（`request=None` 时退回旧键），但单独回滚 `qq.py` 会重新吞第二条。

> **卡片统计 BLOB 摘要表（2026-11-16 14:35 部署、15:59 重启 collector 使钩子生效）**：索引建完后事实读取已降到 0.14 秒，但 **构筑卡覆盖索引 123MB、NULL 索引 95MB 冷读一次仍要十几到二十秒**。改为两张 6 字节/条的摘要表：`stat_build_card_sets(build,data)` 8.4MB（36,366 副）、`stat_view_card_sets(digest,player,data)` 14.3MB（61,292 个视角），编码 `partition(1)+code(4)+flags/copies(1)`。报表优先读摘要，**缺失键局部回退原表**（不整体降级）；opening 的 NULL 抑制直接从摘要解码，不再查 27 万行。回填工具 `tools/backfill_card_summary.py` 已跑：builds 43.2s、views 356s，抽检 60 条 **0 不一致**；新增 `ygobot-card-summary-backfill.timer`（每日 04:40 全量重刷）。A/B 同快照、关闭缓存：单卡 **57.6s→21.7s**、组合 **45.5s→23.5s**、默认全表双向 **SAME**；隔离测（cache 关）单卡 23.5s，线上默认页仍 0.01s 预计算。缓存键版本 4→5；入库钩子已装进 `statistics_facts.import_replay`（刷新该 digest 的构筑/视角摘要）。**15:59:20 已在 `active_observations=0` 时重启 `ygo-collector`（2691371→2753518，web 2741179/QQ 2706023 未动）**，钩子此后在采集进程内生效：重启后入库 12 条小局摘要条数与 `stat_views` 完全相等、0 处不一致，16:00:23 起收到的 6 个 `.yrp` 均已落表；顺带补掉旧进程 4 小时的漏账——身份 37 条（0.6 秒，抽查 10 条 0 不一致）、摘要 16 个 digest（0.3 秒，missing 0）。**遗留**：身份回填只有手工工具、无定时器（摘要那套有 04:40 timer），建议下一轮加每日增量。库 2211→**2257MB**（15:59 回填后 2262MB，WAL 419MB），磁盘剩 16GB；web PID **2741179**，三服务 active、8787/8788=200；master **`7ba11e0`** 已 push。剩余瓶颈是资格 SQL 约 9s + 身份继承约 5s，要压到 10 秒内需缓存 eligible 快照。收尾 [WRAPUP_CARD_REPORT_FASTPATH_20261116.md](docs/WRAPUP_CARD_REPORT_FASTPATH_20261116.md)。回滚：恢复 `card-summary-20261116/` 两文件 + 重启 web（摘要表可保留，旧代码不读）。

> **卡片统计覆盖索引 + opening 窄读（2026-11-16 14:00 已部署并重启 web）**：在 12:57 的预计算保鲜/诊断合并之上，建了三个索引并改事实读取：①`stat_build_cards_cover(build,partition,code,copies)` **123MB**，构筑卡表读取 26.6s→**4.32s**；②`stat_card_facts_opening(digest,player,code,partition) WHERE initial_count>0` **28MB**、291,097 行，opening 事实 55s→**0.14s**（80,279 行，索引内完成）；③`stat_card_facts_unset(... ) WHERE initial_count IS NULL` **95MB**、999,378 行，用于把 271,890 条 NULL 行找回来。**关键口径**：旧逻辑同一 `(digest,player)` 只要有一行 `initial_count` 为 NULL，合并结果就是“未知”并排除；窄读只取 `>0` 会把“1+NULL”误判为“有”，实测三卡/默认各多 20 局。修法是按卡号+分区把受影响视角存成整数集合，逐卡只弹出受影响的键（NULL 查询 1.33 秒），三卡与默认全表在**双向、同一读事务快照**下均 **SAME**。索引构建耗时 56.3s/70.9s/86.0s，均在 I/O 压力 5.7 的窗口完成，读请求未中断；库 1996→**2211MB**，磁盘剩 16GB。原始表缓存版本 3→4。线上实测：200/200 单卡 **111.1s→26.8s**（首次冷缓存 50.7s），100/all 全表 113.4s→**46.8s**，默认页仍 0.01s 命中预计算，同条件重查 0.01s。备份 `data/config-backups/card-report-indexes-20261116/`；重启 web 2721974→**2732531**，三服务 active、8787/8788=200；master **`63d1a8a`** 已 push。**内存无法升级（服务商限制 2GB）**，加内存路线取消；要继续压冷查只能做“每局卡号压缩小表”（约 2MB，需新表+回填）。收尾 [WRAPUP_CARD_REPORT_FASTPATH_20261116.md](docs/WRAPUP_CARD_REPORT_FASTPATH_20261116.md)。回滚：恢复两个 py + `DROP INDEX stat_build_cards_cover/stat_card_facts_opening/stat_card_facts_unset` + 重启 web（旧代码不依赖索引）。

> **卡片统计减负与预计算保鲜（2026-11-16 12:57 已部署并重启 web）**：观测显示今天 78 次 card-report 请求 **69 次 503（88%）**，预计算 **47 次全部 skip**（PSI 55–83，阈值 50），最后成功 03:49，而结果只保鲜 3600 秒——默认页从 04:00 起 **0 次命中**，全部现算。实测拆解：同一资格 SQL 空闲 2.7s、11:54 负载下 **90.8s**；692,926 行事实连跑两次 54.7s/57.8s（页缓存不热）；构筑卡表 344,547 行 26.6s；Python 合并 10.4s + 逐卡 20.5s。物理条件：库 1996MB、内存 1740MB、可用 572MB、swap 627MB、`vda` 约 5MB/s。改法：①`PRECOMPUTED_CARD_REPORT_SECONDS` 3600→**28800**，新增 `ygobot-card-report-precompute-force.{service,timer}`（04:10/12:10/20:10 强制跑）；②资格诊断 4 条 COUNT 合并为 2 条；③卡片报表事实 12→8 列、逐卡聚合改单遍、`fraction` 直接构造；④原始表缓存版本 2→3（列数变化必须作废）。旧新实现同库对比：单卡 opening/drawn、三卡、组合 opening/carried 全部 **SAME**。线上实测：100/100 与 200/200 默认页均 **0.01s，`state=precomputed`**（原 50–111s）；200/200+单卡 **46.2s**（原 111.1s，`eligible_sql=9.6s`）；同条件重查 0.00s；预计算 100/100 57.6s、200/200 **121.2s**（03:22 夜间 191.9s）、matrix 40.8s。备份 `data/config-backups/card-report-fastpath-20261116/`；重启 web 2710308→**2721974**，三服务 active、8787/8788=200。master **`13bbcf6`** 已 push，远端一致；`top100.py` 用线上内容单独构造提交，只含存活 TTL + 诊断合并，工作树里另一会话的 `reuse_context` 未带上。收尾 [WRAPUP_CARD_REPORT_FASTPATH_20261116.md](docs/WRAPUP_CARD_REPORT_FASTPATH_20261116.md)。未做：两个覆盖索引（`stat_build_cards(build,partition,code,copies)`、`stat_card_facts(...) WHERE initial_count>0`）、内存 1.7→4GB、每局卡号压缩小表。

> **小局身份落表（2026-11-16 11:48 已部署并重启 web）**：卡片统计每次冷查都要把 `stat_evidence` 三万条 `payload_json` 解一遍再跨会话合并，只为回答“哪一场/第几局/是否从开局录”。实测拆解（30,688 digest）：`json_extract` 0.8s、`json.loads` 6.0s、上传台账 2.0s、旧场次 join 1.2s、跨会话合并 1.1s、首局确认 0.4s，合计 **14.0 秒**；I/O 压力 72% 时 **177.9 秒**（即 544 秒那次卡片统计里的 `identity_read_ms`），线上日志另有 13.95s/19.07s 两次。改法：新增 `bot/statistics_match_index.py` 与表 `stat_match_identity(digest PK, session_id, game_no, captured_from_start, parent, resolved, computed_at)`，**入库时算一次、查询只读表**，推导仍复用 `statistics_match_identity`，判定口径零变化；`stat_evidence` 的 INSERT/UPDATE/DELETE 与 `stat_games` 删除各有触发器同步删行，绕过 `import_replay` 的写入也不会读到旧身份；`import_replay` 仅在证据真的新增（`rowcount>0`）或未建索引时重算，并按 `parent` 反向刷新后续小局（深度≤20），顺带修了“首局比后一局晚入库”。`capture_metadata` 先读索引、未索引才回退旧路径。回填工具 `tools/backfill_match_identity.py` 已跑：30,682 条 / 9.7 秒，有身份 28,845、明确无身份 1,837；**全量核对 30,682 条与现算 0 条不一致**，抽查 200 条同 0。线上 `card-report?code=14558127&self_range=200&opponent_range=200` 冷算 50.1s（此前同范围 108.1s，`id=19.07s`），埋点 `identity_index_hits=59033` 且不再出现 `identity_read_ms`；同条件再查 0.01s。回填后新增 3 条录像，索引行同步 +3，写入链路正常。`tests/test_match_identity_index.py` 8 项通过，`test_statistics_facts` 13 项通过，与旧实现逐用例对比无新增失败。备份 `data/config-backups/match-identity-index-20261116-1150/`（原 SHA 前16 `37489d3dc12b3d38`/`e58ad3ea649ac4ef`），重启 web 2706992→2710308，三服务 active、8787/8788 健康。**`bot/statistics_facts.py` 未提交**：工作树该文件还含另一会话未提交的 `_name_imported_builds`（入库即命名，线上已生效），整文件提交会带上别人的在途工作；新模块、`statistics_match_identity.py`、回填工具、测试与收尾文档 [WRAPUP_MATCH_IDENTITY_INDEX_20261116.md](docs/WRAPUP_MATCH_IDENTITY_INDEX_20261116.md) 单独提交。回滚：恢复备份两文件 + 重启 web（索引表旧代码不读，可保留）。

> **card-report 缓存被采集写库击穿 + 存活判定 TTL（2026-11-16 11:36 已部署并重启 web）**：观测数据（`data/observation/card-precompute-watch.json`）显示当轮 24h 内 card 请求 66 次仅 5 次成功（92% 失败），预计算 22 成功/49 跳过（io_pressure 24、memory_low 17、load_high 8），MemAvailable 最低 174MB、swap 最高 1813MB、web 被 memory-relief 重启 2 次。定位两处每查必算：①`statistics_report_intermediate.response_identity` 把 `bot.sqlite3`/`-wal` 的 `mtime_ns/size` 写进缓存键，实测 WAL **20 秒内必变**，`response_get` 的 `max_age` 又被压成 `min(10,ttl)`——一次 544 秒的计算结果 20 秒后即作废；②`top100._ALIVE_TTL=60` 让 2.8 万次文件存活 `stat` 每分钟重做（io_pressure 80 时 44.8 秒）。改法：缓存键改 `RESPONSE_BUCKET_SECONDS=600` 时间桶 + 仅保留配置 json/首局确认库物理状态，`max_age=min(MAX_AGE,ttl)`、`MAX_AGE 300→900`、card-report `ttl=600`；存活判定拆正负（文件在 1800 秒、判不在仍 60 秒，路径索引仍 60 秒）。新增 `tests/test_card_report_cache_identity.py`(7) 与 `tests/test_card_report_combo_limit.py`(4)，本机 13 项通过；服务器 3.12 `py_compile` 通过、`parse_combos` 直调 99 通过/100 报错。已部署 4 文件（含 `statistics_card_report.py` 组合上限 99），备份 `data/config-backups/card-report-cache-20261116-1136/`，重启 web 2701349→2706992、8788 健康 200、QQ/collector 未动。实测同一 card-report 首次后台 55.3 秒（`src 2.7s`/`id 6.9s`），随后两次均 **0.00 秒**返回同一份结果。`bot/top100.py` 工作树混有另一会话 `reuse_context` 候选，线上只落“存活 TTL”补丁、**未 git 提交**。收尾见 [WRAPUP_CARD_REPORT_CACHE_20261116.md](docs/WRAPUP_CARD_REPORT_CACHE_20261116.md)。下一步治本：身份继承落表（178s→ms）、预计算别被 guard 全跳过、加内存/加核。

> **QQ耗时观测已部署（2026-11-16 11:35）**：用户授权六文件/仅重启QQ，66%起69%止，末次69%。最新生产基线校验，service/两出图剥离观测AST一致，保留近期修复；备份data/config-backups/qq-timeline-20261116-113516。服务器3.12共25项通过/编译通过。录制0时QQ2690949→2706023，web2701349/collector2691371/watcher2684175不变，NapCat未动，active/health200、QQ online，新PID已自然接收消息。启用首次反馈/后台/最终结果时间线；尚无真实业务命令完整新样本，待正常使用。rawSHA前16 diagnostics6e09a7ddec82b3c2/qq96dd1ce377c458c1/servicebe486247457f0d10，完整六文件manifest/验证/独立周报在workflow-results/qq-timeline-deploy-20261116。未提交推送/性能候选未部署；详情docs/topics/QQ_TIMING_OBSERVATION_20261115.md末节。回滚先diff恢复实际六文件备份并授权仅重启QQ，不回滚日志/库、不动NapCat。

> **卡片统计组合上限 4→99（2026-11-16，前端已上线、后端待重启）**：用户要求去掉“最多 4 个组合”。已改 `bot/statistics_cards_report.js`（新增 `MAX_COMBO_DEFS=99`，`combo-run`/`addComboCards` 两处闸门与提示文案改用常量）与 `bot/statistics_card_report.py`（`MAX_COMBO_DEFS=99`、`parse_combos` 上限与报错文本），并新增 `tests/test_card_report_combo_limit.py`（99 可、100 拒、单组合 2–8 张规则不变，本机 4/4 通过）。前端 `statistics_cards_report.js` rawSHA 前16 `e2b71d8fb1cf797c`（原 `8eaa31312d1cab76`）、`statistics_cards_report.html` `09f233ee226af3f4`（脚本地址升 `?v=20261116combo99`，否则浏览器吃 1 小时 `max-age=3600` 旧缓存），已部署且首页 200/`private, no-store`、资源已含 `MAX_COMBO_DEFS`，备份 `data/config-backups/card-combo-99-20261116-1123/`。**后端未部署**：用户选择“先不重启”，`/opt/ygobot/bot/statistics_card_report.py` 仍是 4 个上限，加第 5 个组合会在查询时报“一次最多设置 4 个组合”。生效只差一次 `ygo-web` 重启（备份后 install + 重启 + 健康检查）。该两文件在工作树里还混有另一会话已部署未提交的“卡组自动补全”改动，未提交 git。耗时提醒：99 个组合每个都要在 2.8 万视角上算交集，2 核机器上会更慢。

> **录像页卡组候选/确定报错已修并上线（2026-11-16 11:02，未重启）**：用户反馈对手卡组输入后点确定即报“部分玩家排名尚未核验，请稍后重试”，卡组下拉也长期没有名字。只读定位两处：①`statistics_autocomplete.js` 旧版 `if(!result.complete) throw` 在取名字之前就把整批候选丢弃；线上 labels 缓存（11-16 10:52:56，我方前200/对手前200）实测 `complete=false, pending=0, deck=142, opponent=230`——名字其实算得出，`complete=false` 只因 `statistics_rank_scope.ranks_for` 核验名次只等 1 秒、在飞上限 32、失败冷却 60/120 秒，前200 几乎不可能全绿；②候选走 `QueryRefresh(background=True)`，仅 TTL 600 秒内缓存命中才秒回，冷缓存立即 503、后台 34–75 秒才算完（同期 card-report 65–142 秒、group-list 38–71 秒占满单 worker）。改法只动前端两文件：`deckBatch` 不再因未核验整批拒绝（改为提示“这些对局不计入筛选结果”），超过 100 个上限时按上限加入并报出还有多少未加入；`statistics_recordings.html` 候选改按“范围串”判缓存、页面主查询之后再延迟预取一次、范围变更自动重取、对手下拉改用 `groups.opponent`（原先把**我方**卡组名填给了对手）。统计口径/筛选/命名/采集参数均未改。`node --check` 与内联脚本检查通过；DOM 桩实测 142 个名字 → 加 100 个 + “另有 42 个未加入” + 未核验提示。线上 rawSHA 前16：`statistics_autocomplete.js 61bd89c0aa0d58aa`、`statistics_recordings.html 86545271b49e0a57`（原 `ffe1dd0ab2b974a4` / `ccf48f0c8e799885`），备份 `data/config-backups/deck-batch-candidates-20261116-1105/`；静态文件逐请求读盘，**未重启任何服务**（web 仍 2690952，三服务 active，8787/8788=200），页面 `Cache-Control: private, no-store`、脚本地址升为 `?v=20261116batch`。master `58466d8` 已提交并 push、ls-remote 一致；索引按“HEAD+本文一行”单独写入，工作树其他会话未上线改动未提交；收尾文档 [WRAPUP_DECK_BATCH_CANDIDATES_20261116.md](docs/WRAPUP_DECK_BATCH_CANDIDATES_20261116.md)。回滚：恢复备份两文件 + `chown ygo:ygo`，用户 Ctrl+F5。遗留：前200 候选每次冷算仍需 34–75 秒、且要被后台队列让路，属后台标签刷新优先级问题，未在本轮扩大范围。

> **QQ用户等待时间线（2026-11-16，本地完成，未部署）**：用户追加53→58%最多5个百分点，末次58已收尾。在当前service重接QQ后台/队列/线程观测，新增受理/逐次回复/完整生命周期记录，区分首次反馈、前台回执与最终结果，多页取最后确认发送、去重无实际发送不冒充反馈，失败/无结果单列。周报按操作p50/p95等汇总；少于20样本不展示p95，API确认不证明用户看到。25项相关测试/编译/diff通过，无服务器/真实收发验收；旧QQ候选仍未上线。qq_diagnostics rawSHA前16 `6e09a7ddec82b3c2`，完整manifest/候选/patch在workflow-results/qq-timeline-20261116；详见docs/topics/QQ_TIMING_OBSERVATION_20261115.md末节。未部署/重启/发消息/提交推送；未来重新diff尤其service保全并行修复、备份、3.12验证，另行授权仅重启QQ，NapCat不动。

> **统计链接恢复、首局关联修复（2026-11-16，已部署并恢复接单）**：链接旧代码吞异常，深层根因未定；service.py增脱敏异常链与短连接恢复，本机/服务器各5项通过，授权重启QQ后用户确认恢复。rawSHA a37977c2b6bd8f11，备份data/config-backups/stats-link-recovery-20261116-103031。4例首局均存在；3例多端session冲突/拆场，依同digest/局次/玩家及显式前驱链修复；ywkk现正常、此前断点未知。identity本机9+4+6项、服务器9项通过，真实12digest对照及单独查询一致；rawSHA e58ad3ea649ac4ef，备份data/config-backups/first-game-link-20261116-103442。用户授权web/QQ并明确允许立即重启collector：最终web2690952/QQ2690949/collector2691371；NapCat未动，8787/8788已200，collector任务板恢复，7端在线、已认领3任务，capture新PID且2.3秒新鲜。真实HTTP构筑详情先25秒超时、恢复后再测503，未称完整业务接口验收。未改安卓/采集参数。回滚先diff保全后续、恢复实际备份、chown、授权重启，不恢复数据库。详情docs/topics/STATS_LINK_FAILURE_20261116.md及CARD_USAGE_SESSION_TODO_20261115.md §4。


> **新版耗时分析脚本已部署（2026-11-16 10:06）**：用户授权，仅web_latency_report.py rawSHA4b6e283ee0fd9743（旧79dd150f40b410c2）；生产基线与HEAD LF归一一致，实际备份data/config-backups/execution-analysis-20261116-100629。服务器3.12共9项测试/编译通过。仅重启watcher2482479→2684175，web2570511/QQ2567631/collector2570524不变，未daemon-reload，active/health200。w8起点/截止保留，所有日志inode/offset不倒退，samples135→136。部署脚本读真实已有日志生成独立报告并验证新段落，未覆盖正式报告或state；下个自然报告尚未生成。未部署性能/QQ候选，未发业务查询/消息、未提交推送。详情docs/topics/WEB_PERF_PHASES_20261114.md末节，证据workflow-results/execution-analysis-20261116/deployment；回滚只diff后恢复实际脚本备份并授权重启watcher，禁止恢复状态/日志/数据库。

> **耗时分析脚本增强（2026-11-16，本地完成，未部署）**：只改web_latency_report.py+4项新增测试。常规报告增最慢5条单次构成/未解释余额；--compare-probe离线对照；缺字段未知、嵌套不相加，明确不是继续性能修改的批准。现有候选再次100.457秒=资格58.610+对手9.024+未解释32.824；稳定提速/浏览器阻塞仍未证实。9项测试/编译/diff通过；rawSHA前16 `4b6e283ee0fd9743`，真实离线报告workflow-results/execution-analysis-20261116/compare-report.md。未部署/重启/发查询/推送，不夹带性能或QQ候选；未来上线须备份并授权仅重启watcher，不改观察状态/日志。详情docs/topics/WEB_PERF_PHASES_20261114.md末节。用量初次不可用，末次15%/周2%，35%既定停止线保留。

> **网页身份复用第一阶段（2026-11-16，本地审阅版，未部署）**：仅录像页deck-options，资格获取本来只有一次；生产实测同次身份重复14919个digest，接通已有请求内上下文后归零、范围外408个仍补读，保留命名层新鲜源文件检查。相同参数/只读事务/now下三次完整JSON一致（双方74标签）：基线107.193秒/CPU25.451秒→候选首次78.044秒/CPU18.728秒→候选再次完整计算100.457秒/CPU21.341秒；后两次不是HTTP缓存命中，不承诺稳定端到端提速。进程RSS高水位101.2→109.4MiB为同进程顺序样本，不能视作服务稳态增量。本机25项相关测试通过；top100旧测试4失败/5错误已在新下载生产版本复现；服务器Python3.12候选内存执行、输出一致。master本地仅修改filters/groups/names和新增六项测试，top100既有reuse_context候选字节保留并审阅采用；未夹带QQ候选或安卓，未提交推送、生产覆盖/重启。候选LF SHA前16：top100 ec3f3e0cd8df3f94、filters ed76450802dbe70c、groups 5aa7cb01f69a0e74、names 51fa17121167c044；生产四文件前后rawSHA不变，三服务active/health200。完整补丁、基线、同参数据、版本与回滚：`D:/pythons/qq-replay-bot/workflow-results/request-reuse-20261116/REVIEW.md`。生产回滚无需执行；本地只撤销本轮小块，保留top100既有候选。将来生产写入前重新diff/实际备份，重启须另行授权。用户新额度起点5%、本轮停止线35%，不因窗口重置重新起算。

> **观测数据只读复核（2026-11-16约09:36）**：watcher/QQ active；7个完整窗口，w8进行中129采样。最新w7为11-14 22:48→11-15 22:52、290采样；累计QQ回复配对622条、发送API1074条/28次错误或超时；旧回复指标可能仅回执，不能替代后台完整耗时。w7 deck-options资格6条占配对执行78.9%，card-report后台排队17条最大95.27秒、deck-detail身份读取16条占46%；足够决定优先核查资格/身份复用与后台队列，不代表根因或修法已证实。w7录像完成0轮，旧证据不可当新版本验收。生产qq_diagnostics无phase函数，近24h phase_start/complete均0（命令125、api_error9），新增QQ分阶段观测仍未上线，故该部分样本不足；单纯继续等待无法补齐。只读，无改代码/生产/重启/消息，不产生新部署SHA或回滚。

> **改名分三条速度已上线（2026-11-15 20:05）**：master `1c942fb` 已push、ls-remote一致。用户定调「全量的都不急、慢慢改；只有前端页面相关的才立刻改」，据此把改名拆成：① 网页改名只立刻重算前端口径构筑（`visible_builds` = 每人最新一场 ∪ 前百名册/饼图 ∪ 近 `RENAME_FRONT_DAYS=3` 天有对局），② 其余写进新表 `stat_naming_queue`（持久队列），由 `naming_loop` 空闲 200 副/2 分钟、忙时 50 副/30 分钟慢慢追，消费后 `drop_naming_queue`，③ 改阈值/系列归属仍走版本串全量，同样只在空闲时追。线上实测 `地机ftk` 820 副里只有 31 副在页面上，789 副入队（原来一次全改要 183 秒并抢 CPU）。本机 7/7、服务器 Python3.12 7/7、py_compile 通过；备份 `data/config-backups/rename-tier-20261115-1955/`（5 文件）；重启 web+collector 前 `active_observations=0`（QQ/NapCat 未动），三服务 active、`/health` 200、新表已建；队列消费线上实测：入队 1 条 → 取出 → 重算 → 归零，`组合命名维护失败` 日志 0 条。回滚：恢复备份 5 文件 + `chown ygo:ygo` + 重启。详见 [WRAPUP_RENAME_TIERED_20261115.md](docs/wrapup/WRAPUP_RENAME_TIERED_20261115.md)。

> **组合改名两通道已定稿并上线（2026-11-15 19:35）**：master `927d4d3`（含 `5faea66`）已push、ls-remote一致。改名不再走全站重算：网页改名后 `rename_targets` 只取「名字含该字段」的构筑（线上 818 副），`rename_builds` 按 100 副一批在后台线程重算，进度写 `data/logs/naming-rename.log`；沙盒实测 820 副 34 秒、线上 818 副 183 秒。全量重算搬进独立 `naming_loop`（120s/次），空闲（load < 核数×0.6=1.2）每轮 200 副、忙时每半小时 50 副——原挂在 `sync_replay_facts` 末尾，启动重扫 498 个录像 15 分钟不返回，命名日志一条不出。本机与服务器 Python3.12 各 5 项测试通过、编译通过；备份 `data/config-backups/rename-targeted-20261115-1915/`；用户授权后重启 web+collector（QQ/NapCat 未动），三服务 active，`地机ftk` 820 副，日志实证「机器正忙…忙时小步更新 0 个；剩余 2617 个」。回滚：恢复备份三文件 + `chown ygo:ygo` + 重启。详见 [WRAPUP_SERIES_AUTO_REFRESH_20261115.md](docs/wrapup/WRAPUP_SERIES_AUTO_REFRESH_20261115.md) 第 6–7 节。

> **单卡使用量漏人已部署并上传（2026-11-15）**：master `30acf9219e36afe5` 已push、ls-remote一致。只改card_usage_pie选场和标题，新增_selected_sessions复用population已选首局所属场，主卡取共用结果、换入仅同场；不改共享_latest_sessions/采集/安卓。线上同批旧96→新100，与卡组图100一致；标题有效100/100、排除0，预览已检查。本机8项、服务器Python3.12新增4项通过及编译；未称全量通过。生产原始SHA前16 `a6f120fa37aaa695`→`958b1f2223620dc1`，备份 `data/config-backups/card-usage-session-20261115/card_usage_pie.py`，部署前逐字节/摘要复核，ygo:ygo 644。用户已授权部署重启与临时额度83→91%；无录制时仅web2562561→2567629、QQ2526629→2567631，collector2566914/NapCat未动。三服务active、8787/8788=200、新QQ进程已连接收事件，未发QQ测试消息，真实回复待用户查询。开发库他人观测改动保留、索引只提交实际生产候选，未夹带。T01完成，T02首局缺失仍待查。[收尾与回滚](docs/wrapup/WRAPUP_CARD_USAGE_SESSION_20261115.md)；回滚先diff最新、恢复实际备份并授权重启web/QQ，不动数据库。

> **待办总入口已统一（2026-11-15，仅文档）**：按用户指定，将本轮单卡图/首局缺失及其他散落待办汇总至根目录 [QQ观战统计系统_未来修改计划.md](QQ观战统计系统_未来修改计划.md) 顶部：T01–T12共12项与V01–V04共4项待核验范围。专题保留证据并回链，总导航增加入口；已部署的Side连接/查卡锁修复明确标为完成，不再按旧台账重复立案。历史候选/额度/分工不覆盖当前AGENTS及新指示。未改业务代码/生产/重启/提交，无代码SHA变更或生产回滚事项；仍处额度停止线，仅整理交接。

> **QQ分阶段耗时观测（2026-11-15，本地完成，未部署）**：用户允许突破40%保留线并两次各追加最多5个百分点，67%起、停止线77%、阶段末次76%。复用qq-diagnostics，新增trace/span关联前台/后台、队列/线程等待、计算/部分出图/发送/API；周报按命令阶段汇总p50/p95等，嵌套不可相加、旧字段未知。21项专项+回归通过、编译/diff通过；恢复测试1失败已在HEAD原版复现，未宣称全量通过。qq_diagnostics rawSHA前16 `e20b232d58695aca`，完整清单/候选/patch在workflow-results/qq-timing-20261115。未部署/重启/发送/提交推送；Python3.12与真实自然样本待验收。详情docs/topics/QQ_TIMING_OBSERVATION_20261115.md；首次启用需另行授权重启QQ，NapCat不动，回滚先diff恢复实际部署备份。

> **单卡图修复已授权、首局缺失已登记待办（2026-11-15，未实施）**：用户同意统一使用卡组饼图选中的有效比赛、同场比较换备、标题显示有效人数/榜单人数；另要求将 WL无泪、ywkk、一只鸮、此恨绵绵无绝期 最新场只有第2/3局的问题登记排查。详见 [待办](docs/topics/CARD_USAGE_SESSION_TODO_20261115.md)，含4场 session 与必要验证。用量接口现可用：五小时已用73%、剩余27%，触及 AGENTS §2.5 保留40%停止线，故本轮仅保存文档，尚未改业务代码/测试/部署/重启/提交。开发库已有其他任务对 card_usage_pie 等文件的改动，后续需先查差异；不得覆盖。生产 SHA沿用下条，无生产变更，无需回滚。

> **单卡使用量与前百饼图分母不一致已确认（2026-11-15，线上只读）**：同一只读事务比对生产 `population(resolve_rank=False)` 与 `card_usage_pie._latest_sessions`，榜单100人、卡组饼图可用档案100人，单卡图按现行筛选仅96人。被排除的 WL无泪（第5）、ywkk（第27）、一只鸮（第47）、此恨绵绵无绝期（第63）均有更早的有效确证首局，但最新一场只有第2/3局。根因：共用 `latest_views` 取最近一场有确证首局的比赛，单卡图另取绝对最新场再过滤，导致已有可靠构筑的玩家被排除；标题 current 又使用过滤后人数，隐藏原始100。截图97/97为此前时点，本次未追溯其具体3人。建议单卡图以共用已选首局所属场次做主卡与换入比较，并显示有效人数/榜单人数，不得跨场比较换备。本轮仅确认，未改代码/部署/重启/提交。生产 raw SHA前16：`card_usage_pie.py a6f120fa37aaa695`、`statistics_population.py ef96f12df31f6590`；无需回滚。

> **组合改名不生效已治本：命名改按批自愈（2026-11-15 18:32 部署）**：用户把组合「地机」改名成「地机ftk」后饼图/卡组识别仍是「地机」。根因不是缓存：`sync_replay_facts` 旧逻辑「待重算 > 5000 就跳过」且**跳过时不记配置签名**，而改名必然让全站版本串变化、待重算稳定 5,400+，于是每分钟重试、每分钟跳过，名字永远停在旧版（`stat_builds.deck_type` 里 `地机ftk` 为 0）。改法：`bot/series_naming.py` 新增 `pending_series_builds` / `apply_names_chunk`，`bot/store.py` 加两个薄封装，`bot/service.py` 去掉 5000 闸门，改成「签名一变就落笔 → 取一次待办 → 每轮最多重算 800 副（实测 10.4s）→ 日志写剩余量」。新增 `tests/test_naming_chunk_refresh.py` 3 项（本机 + 线上 3.12 均 3/3）。线上 raw sha 前16：series_naming `b4cbcb9c79df7cef`、store `fd276dded3ad85b0`、service `bef301f941cbde77`；备份 `data/config-backups/series-auto-refresh-20261115-1830/`（原 `6adcdf6717d3905d`/`1e2393828bffd0e1`/`b638f35f88baa538`）。经用户同意只重启 **ygo-collector**（2554670，`active_observations=0`，QQ/NapCat 未动），三服务 active、8787/8788 健康 200。重启瞬间 `_fact_signatures` 清空会把窗口内录像重扫一遍（既有行为），重算由「入库命名 + 按批重算」两条路径共同完成；地机ftk 命名数从 0 持续上涨。**已知未做**：`card-series-reference.json` 摘要仍未进版本串（改系列归属仍需手动重算一次）；阈值压线构筑（该组 3 卡恰好 5.0）投入更少时会掉字段。详见 [收尾](docs/wrapup/WRAPUP_SERIES_AUTO_REFRESH_20261115.md)、教训 L44。回滚：恢复三文件 + 授权重启 collector。

> **功能详解手册已建立并完成复核（2026-11-15 17:55）**：仅文档，未改代码、未重启、未部署、未推送（本工作区不是 git 仓库）。`docs/core/manual/` 共 12 份：总纲 `README.md`（功能地图 + 功能→入口→代码索引 + 六个核心机制）+ 11 章 `01_capture` / `02_analysis_facts` / `03_deck_and_naming` / `04_side` / `05_statistics` / `06_web` / `07_qq` / `08_replay_library` / `09_jobs_and_resources` / `10_data_model`（附录：库表与文件布局）/ `11_query_api`（新增：客户端账号、双令牌、两把闸门、门户适配层、签名下载、与 `QUERY_API.md` 的实现差异）。写法统一为「定位→用户可见→代码位置→流程→参数阈值→失败模式→核实记录→相关文档」，关键结论带 `文件:行号`（依据本地部署源 `D:/pythons/qq-replay-bot`）。**章末「未确认」已全部逐条回查并改写为「核实记录」表格**（✅ 成立 / 🔧 原判断需修正 / ⏳ 仍需线上），共 49 条：35 条确认成立、10 条修正、4 条仍需线上（实为 3 个问题：`side-inference.timer` 的 unit 内容、线上 `query` 配置取值、`ocg_pie` 首抓耗时）。主要修正：`max_concurrent` 实际日间上限就是 25 且会生效、`side-analysis/side-recent` 的 range 由 query 决定（非写死 200）、`report_version` 有版本级防回退、饼图「其他」不固定末位、`share.public()` 只在「remote_only + 进程内 portal」组合才崩。
>
> **已核实可当结论的关键项**：8787 → share **8789**（仓库 nginx 模板锁定）；`statistics_prewarm` 无生产调用方；`query-*` 内部端点的唯一调用方是 `query_core.PortalClient`；`m3_client` 无任何调用方；`sample_threshold.py` 未接线；`_deck_build_job` 的 `except TimeoutError` 是死分支；`memory-relief` 是「250MB×3 次 → restart ygo-web」；`share_links` 无清理任务。`QUERY_API.md` 与代码的 5 处差异（同键单飞实为直接 429、旧端点繁忙返回 503、`opponent_range=0` 在门户层转换等）集中在 `docs/core/manual/11_query_api.md` §13。

> **QQ「前百饼图」无垢纯蓝已修（2026-11-15 16:45）**：根因是 16:20 `c7d4865` 等价类展开后，无垢大艺术组成员多出 canonical `23133136`（对应印刷号 `101307047` 无垢协奏 耀圣诗团），`deck_pie.first_cards` 取最小编号取到它；该号在 `ygopro/pics`、`data/card-images`、momobako/super-pre 均无图，出图回退到扇区色 `#0072B2`。修法三层：`first_cards` 优先组内“本地有图”的最小编号（无垢回到 `36270527`）；`top100_pie._render_single_payload` 代表卡仍无图时用同片人数最多的嵌套卡图兜底；`statistics_pie_image._key` 纳入各切片/嵌套卡图的可用性签名，图补上后自动生成新图（L21）。只动代表卡与出图兜底，不改命名/统计口径。master `88a020e`（代码）+ `1799015`（收尾文档）已 push，远端一致；新增 `tests/test_pie_rep_image.py` 3/3 通过，原 pie 测试 10/11（`test_deck_pie` 1 个既有中文编码错误，与本次无关）。生产三文件先备份 `data/config-backups/pie-art-fallback-20261115-1640`（raw sha 前 16：`6463a5872976b041`/`eedd854dd6ad9253`/`d10dbe7d87adbc43`），只重启 `ygo-web`（2526627→2536080），8787/8788 健康 200；手动重建 roster 后无垢 `image=36270527`，`/statistics/api/deck-pie.png` 200（807,628B/2.48s，数据刷新后 811,223B/2.22s），`latest-pie.png` 最终 1,740,992B（sha `b00e7ff7`），蓝色采样像素 33,948→12（16:45 定时重建 roster 后仍为 36270527）；QQ/NapCat 未重启，下次「前百饼图」取新图。回滚：恢复上述三文件并授权重启 web，再重建 roster/饼图。详见 [收尾](docs/wrapup/WRAPUP_PIE_REP_IMAGE_20261115.md)。

> **卡号口径统一已部署并上传（2026-11-15 16:20）**：master `c7d4865b3bd1` 已 push，远端一致，只含两文件。`bot/card_identity.py` 增 `codes/canonical/expand`（复用 `reference` 的缓存与校验，另加 `reference_version` 读等价表元数据）；`bot/series_naming.py` 在 `build_registry` 里把 members 按等价类闭包展开、核心卡改为按等价类判定（`core_classes` + `isdisjoint`），版本串加入等价表版本 `series-fields-v3+b1e1c0ea3565:e75075536978af74`；阈值、候选、选择、拼接逻辑未动。自测：T1 44001994↔44001993 同名、T2 用例名含混沌且混沌=4(2+1+1)、T3 20/20 一致。备份 `data/config-backups/card-code-unify-20261115-1559`；重启 web/qq/collector（collector 旧进程会把版本串改回旧口径，必须一起重启），健康 200。全量重算 36,333 副/变名 2,256/失败 0/峰值 144.1MB，补跑 417 后旧版本串 0 且 60 秒保持 0。日志 `data/logs/card-code-unify-20261115-155334/`。备注：optional 也按等价类判定，52 副「幕帘→黑魔术」是同卡异画被正确识别，非误伤。回滚：停脚本→备份覆盖两文件→chown→重启 web/qq→revision 改回 534652→再重算。

> **自动诊断已部署并上传（2026-11-15 11:07）**：master83e497fce87020ad已push/远端一致。仅report脚本+5新增测试+现有专题文档；12项相关测试/编译通过。生产旧版再次下载逐字节核对，备份data/config-backups/auto-diagnosis-20261115-110702，候选/生产rawSHA79dd150f40b410c2。用户追加最多3%并授权完成；仅watcher2283816→2482479 active/退出状态0，web2451469/QQ2414471/collector2277149不变，无daemon-reload/业务重查询，健康200。w7起点/截止不变、所有日志inode相同且offset未倒退，samples148→149。生产脚本离线报告已验证含自动诊断及下一步验证；后续自然窗口将使用新版，未声称下个窗口已生成。按成功任务同条配对排序资格/身份/排队证据，提示嵌套/缺字段/样本时效/详情下载缺口，不自动宣称根因或提速。证据D:/pythons/qq-replay-bot/workflow-results/auto-diagnosis-20261115/deployed-report.md；部署、回滚、教训见docs/topics/WEB_PERF_PHASES_20261114.md。回滚先diff恢复本次实际脚本备份并授权仅重启watcher，禁止回滚观察状态/日志/数据库。本轮用量23%→24%，约1个百分点（账户整数读数，非精确任务计费）。

> **自动诊断脚本已完成本地验证，待部署（2026-11-15）**：仅tools/web_latency_report.py+5项新增测试；12项相关检查通过，真实日志候选报告自动排序资格/身份/后台排队，配对占比、少样本/旧样本/缺字段、嵌套不求和、详情下载缺口明确；不增加探针/频率/业务逻辑。候选rawSHA79dd150f40b410c2，生产基线ccc535931dc401a3。未替换生产、未重启、未提交推送；自动日报加载需仅重启watcher，待确认，web/QQ/collector不需重启。部署/回滚及教训见docs/topics/WEB_PERF_PHASES_20261114.md，证据D:/pythons/qq-replay-bot/workflow-results/auto-diagnosis-20261115/。用量19%起/阶段21%，后续接口不可用；未扩大工作。

> **观测只读复核（2026-11-15 10:54–10:57）**：最新完整w6为11-13 22:43:58→11-14 22:48:10，291采样；w7继续运行146采样。新埋点后录像6轮7.921–51.709秒，末次11-14 10:58:20，今天尚无新完成录像样本；51.709秒任务资格26.126秒/命名13.895秒/事实5.519秒/起手1.073秒/最终Python筛选10.813ms，身份12.629秒为嵌套不可重复相加。11-15候选deck-options后台最长122.097秒，其中身份59.267秒；card-report排队最高95.266秒。构筑deck-detail 08:01完成55.571秒（非录像详情），身份26.370秒/资格SQL14.616秒。w6可用内存低114MB、Swap高1515MB、IO full峰75.9%；w7 IO full峰81.49%、预计算48成功50跳过（IO40/内存10）、QQ27回复无≥8秒，但1发送不确定/15心跳缺口，不能称无影响。现场三服务active，可用435MB、swap1146MB、WAL574MiB，WAL根因未证实。原始HTTP5xx含轮询/回环/测试，不是用户最终失败率。未发新业务查询、未改代码/部署/重启。w6报告存workflow-results/observation-review-20261115/w6-report.md；后续优先资格/身份读取复用及后台重任务队头阻塞，无需继续等待数天才能定位方向。

> **名册页「搜索玩家假空结果」已立案待办（2026-11-15 00:5x，仅文档）**：用户反馈 `/statistics` 输入 `重生之赢不了骰的戏王人生` 显示「显示 0 / 100 名玩家 · 没有符合条件的玩家」。只读定位：该玩家**不在当前前100**（stat_current_top100 无匹配），前端 `render()` 只过滤已加载的 100 人 → 输入瞬间 0 条并亮出 empty；真正的「前100+订阅」搜索走异步 `player-search`，等待期**无任何“搜索中”占位**，截图正是这段空窗。直连 8788 带 owner 会话实测：正确名 200/1 人（observed=true，圣音ftk荷鲁斯刻魔无垢大艺术光道，confirmed_first_game），冷 16.1 s / 热 7.7 s / 再热 2.5 s；把「骰的」换成「の」则 200/0 人 0.19 s。数据侧 subscriptions 1 条、stat_views 有该名，输入无误。结论：不是数据缺失，是“本地先过滤 + 无加载提示”的呈现缺陷。方案：仅改 `bot/statistics_portal.html`（pending 态 + 失败态），不改口径/不动 Python/不重启。**未改任何代码、未部署**；待用户确认后实施。详见 docs/topics/PLAYER_SEARCH_EMPTY_20261115.md；已同步 WRAPUP_LEDGER §5、topics/README、INDEX 计数。

> **单卡胜率饼图人数Top5已部署（2026-11-14 22:36）**：master `839dc51fc661a195` 已push，远端一致，QQ状态online；用户授权部署/上传/收尾；仅替换card_winrate.py，rawSHA5907baf4e972a8f6，备份data/config-backups/card-winrate-popular-20261114-223650。录制0时仅重启QQ2277147→2414471，三服务active/健康200；本地17项与服务器Python3.12专项5项通过。受控真实库+旧版对照55秒未完成，未声称运行结果一致或QQ回复验收；新增population成本待复核，未重复重查询。原总体/先后攻/胜率Top5保留；未动NapCat/安卓/数据库。额度1%→6%已到累计5个百分点上限，仅收尾。详见docs/wrapup/WRAPUP_CARD_WINRATE_POPULAR_20261114.md；回滚需diff后恢复实际备份并授权重启QQ。

> **单卡胜率新增饼图人数Top5（2026-11-14，本地完成，未上线）**：按用户要求保留原总体/先后攻/胜率Top5，新增前百饼图人数最多5个具体卡组的使用后胜率；复用dashboard.population（每人最新有效首局），不合并大类/其他，未识别保留占比分母但不占具体卡组名额。逐小局历史对手卡组、双方当前前100、主卡实际使用、平局进分母；不足10局标样本少、0局显示暂无样本。候选rawSHA前16 `5907baf4e972a8f6`。17项相关测试/编译/diff检查通过；旧card_statistics测试基线与候选同10失败1错误，未称全量通过。未部署/重启/发送QQ消息；服务器负载高未做生产重查询。最后用量1%→5%，本轮上限增量5个百分点。详情见下方同日条目。

> **资格SQL/源文件缓存观测补齐（2026-11-14 09:37:19）**：用户最多5%，起59%/止64%，末次64%。master3ef83e4c6467a9f9已push/远端一致。生产top100基线单独生成，仅计时/计数；去掉观测后AST一致，未夹带本地reuse_context候选。新增SQL获取/物化、源文件检查、路径索引（嵌套）计时与digest缓存/索引缓存命中未命中；不改口径/策略/频率，2新增+4原阶段测试及编译通过。备份data/config-backups/eligible-observation-20261114-093719，rawSHA top100aac2c80dc2d29fb1/metrics74d6536c91159fe7/reportccc535931dc401a3。仅web2283814/watcher2283816重启，QQ2277147/collector2277149不变，未daemon-reload，健康200；w6起点/offsets保留，samples132→133。受控查询后台18.933秒，eligible11.730秒/SQL3.800秒/source0.469秒（索引0.129秒）/身份读取4.127秒为嵌套；存活缓存0命中/12950 digest未命中，索引未命中。最终200/101视角/11ms是结果复用，不作提速结论。证据D:/pythons/qq-replay-bot/workflow-results/eligible-observation-20261114/，详情docs/topics/WEB_PERF_PHASES_20261114.md。回滚先diff，仅实际三文件备份并授权重启web/watcher，不回滚观察状态/日志/数据库。已停止本轮实现，后续先用数据优化。

> **录像分阶段/轮转观测已上线并上传（2026-11-14 09:14:55）**：master427ddf59a1122f55已push/远端一致。仅观测4文件；ordinary/.1/.gz/previous自动展开，每族8份编号轮转、同槽选plain、物理文件去重，普通尾32MiB/gzip前32MiB解压上限，覆盖时间/截断/错误可见。录像阶段total/eligible/identity子项/opponent/naming/facts/opening/filter/sort，嵌套不重复相加、旧缺字段未知，无SQL文本/参数/凭据，无新探针/频率变化。26项相关测试通过、业务AST剥除观测后与生产基线一致、编译通过。最新生产raw核对备份data/config-backups/phase-observation-20261114-091455，active_observations0时仅重启web2280468/watcher2280469，QQ2277147/collector2277149不变，无daemon-reload，健康200；w6起点不变/offsets保留，samples127→128。真实一次受控起手查询后台25.926秒，eligible21.420秒、identity6.404秒为嵌套、facts2.425秒/opening1.438秒、Python筛选1.743ms；最终复用200/18视角/17ms，不能称提速。下一步优先拆eligible内部SQL/源文件/身份，不代表昨日全范围90秒完全归因。rawSHA metrics ea63951970fe7146/identityde3e7cb729e30b9f/filters9b12b12c34dc60a4/report512aabab4b095b21。详情docs/topics/WEB_PERF_PHASES_20261114.md，两份INDEX/topics README已加，证据D:/pythons/qq-replay-bot/workflow-results/phase-observation-20261114/。回滚先diff，仅本轮4文件实际备份并授权重启web/watcher，不动数据库、日志或观察状态。用量33%起，阶段41/46%，最终49%；未夹带未上线top100或其他会话修改。

> **观测只读复核（2026-11-14 09:04–09:07）**：最新完整w5于11-13 22:43:58生成，w6进行中/125采样。读取实际轮转worker .jsonl.1/.2.gz后，最终部署11:53:18以后recordings9轮均200，执行7.903–90.123秒，最大排队25.534秒；90秒任务排队0.18ms/持锁90.050秒，当前主疑点为计算/读取，非仅锁等待。最后录像worker完成11-13 12:04:44，之后所读相关日志未见新的录像样本，不能以等待天数替代真实查询。11-14 03:51有deck-detail完成，不能混作录像筛选。w5混多版本/重启/回环验证，5xx计数不等于用户最终失败；QQ85条p95 893ms但有3次发送不确定、心跳最大缺口240秒。当前web/QQ active，MemAvailable668MiB/Swap342MiB/WAL128MiB仅瞬时，不能称WAL根治。报告worker自动文件名与实际logrotate轮转不一致需注意，人工补读避免漏项。只读取证，未改代码、部署、重启或新增探针；无代码回滚事项。证据workflow-results/observation-review-20261114/w5-report.md。

> **两项P2已部署（2026-11-14，维护者已授权）**：GitHub master `dd9088fc4e8021b4` 已推送并核对远端一致，QQ状态已确认online；Side连接与查卡共享锁修复上线，备份 `data/config-backups/side-card-fix-20261114-085923/`；原始SHA前16 side_cache `7b835acf0eadd46f`、card_search `f8a6934e0b450414`。无录制窗口重启web/qq/collector，PID2277150/2277147/2277149均active、8787/8788健康200；NapCat未动。12项新增测试本机/服务器均通过，旧回归28/30通过且同基线2失败。详见 [收尾](docs/wrapup/WRAPUP_SIDE_CARD_RESOURCES_20261114.md)；QQ真实业务回复待使用验收。回滚先diff再恢复本轮实际备份并授权重启，不恢复数据库。

> **Side 连接与查卡跨用户阻塞已本地修复（2026-11-14，待部署授权）**：开发目录 `D:/pythons/qq-replay-bot` 的 master，未提交/推送。Side 读/计数/提交显式关闭连接，初始化失败也关闭，保留事务回滚和已有键不覆盖；查卡网络/图片等待移出共享状态锁，同用户串行、同搜索/同卡发售刷新合并，缓存时效、取源与 Side 推断保持原样。候选 SHA 前16：side_cache 原始 `7b835acf0eadd46f`，card_search 原始 `f8a6934e0b450414`；完整原始/LF SHA 见 `workflow-results/side-card-fix-20261114/manifest.json`。新增12项本机 Python3.14 / 服务器 Python3.12.3 隔离测试均通过；30项既有回归受控对照，改前/改后同为28通过、相同2项失败（旧离线提示断言、群聊异步首条回复断言）；py_compile/diff --check通过。线上基线先只读核对与本地LF一致，服务器仅 `/tmp/ygobot-side-card-fix-20261114` 暂存运行测试，无生产文件或业务数据写入、无服务/NapCat重启、无QQ发送。上线前仍须重新diff最新线上、备份、授权后无录制窗口重启及健康/加载验收。用量起13%，阶段复查20%，本轮上限23%。

> **docs 已按分类物理分层（2026-11-13，维护者允许移动后）**：74 份文档 + 1 份清单归入 `core`(11) / `topics`(20) / `wrapup`(23) / `incident`(1) / `archive`(19+1 表)，`docs/` 顶层只留 `INDEX.md`；每层一份 `README.md` 作该类清单。全库 **262 处 md 链接 + 16 处非 md 链接**改写、265 处 `docs/xxx.md` 路径串同步；19 份归档件加「归档于 2026-11-13，不代表现状」头部提示。**校验**：76 份 md 一份不少（与搬移前 tar 比对文件名集合全等），总行数 11,265→11,307（+42 = 19×2 横幅 + INDEX 重写 6 行），53 份仅链接字符串变化、23 份逐字节未变；全库相对链接 372 个，失效 **1**（既有的 `docs/RANK_SCOPE_200_20261107.md`，本地从未存在）。**未改业务代码**（仅 `tools/healthcheck.py` 两条提示文案跟随路径）、未动线上、未重启。备份 `archive/docs-pre-move-20261113b.tar.gz`。

> **文档分类导航已建立（2026-11-13 12:25，仅文档）**：`docs/` 75 份文档**全部保留在顶层、未删未搬**；新增 `core/` `topics/` `wrapup/` `incident/` `archive/` 五份分类导航页（每目录仅一份 README，**不复制正文**），`docs/INDEX.md` 重写为总导航（覆盖 75/75，导航页失效链接 0），`readme.md`/`AGENTS.md`/`docs/core/INTRODUCTION.md` 各加一行入口。工作区整理方案的批次 4 原为「物理分层 + 批量改链接」，因维护者要求「只增不删」改为**导航层分类**；首次执行时已移动的 50 份已按 `archive/docs-restructure-backup-20261113.tar.gz` 逐字节还原（75/75 sha 全等，根文件与 `tools/healthcheck.py` 未变），生成的副本隔离在 `_tmp/docs-restructure-copies-20261113/`。未改代码、未动线上、未重启服务。

> **起手条件/详情下载已上线并上传收尾（2026-11-13）**：起手条件opening已加入并为双方及重置默认，card_filters_version3，原drawn仅MSG_DRAW含起手/后续抽卡，不含检索回收MOVE；initial_count缺证据独立提示。details/download去掉为命名而重算完整构筑/Side，复用原decorate，保留资格/过期/排除/路径，sample API绕开重统计全局锁。19项Python+15项JS相关测试通过。11:53:16备份data/config-backups/opening-sample-20261113-115316后仅部署samples.py0c9351cfd60501df/filters0ed29db1103e076f/portal3920ace9e0ec9946/HTMLccf48f0c8e799885，active_observations0时仅重启web2122293，QQ1933933/collector1989212/watcher2116852未动，未daemon-reload，健康200/w5偏移保留。真实Edge1280/390双方默认与reset=opening，详情4812/4309ms，下载2658/617ms、711/641字节，SHA等于digest，无pageerror；起手结果2874视角/1794胜/分母2874/起手缺证据1056，复用2336ms，首次worker90123ms，初轮80秒UI超时，冷查仍慢，未掩盖。master cc7be0b7c5be7bb36d96082bc50f23aa5b715e47已push，ls-remote一致；11线上相关源码LF核对一致后上传，保留已部署必要前置，未上传top100/context-reuse候选、命名、安卓/其他工具修改。收尾docs/wrapup/WRAPUP_RECORDINGS_OPENING_SAMPLE_20261113.md含教训/回滚/限制，两份INDEX已加；证据D:/pythons/qq-replay-bot/workflow-results/opening-sample-20261113/。回滚先diff最新，再恢复本轮四文件实际备份并授权重启web，不动数据库/预存/观测状态。最后成功用量80%，到停止线后只结束已启动验收与保存上传；不再新增开发。

> **用户确认筛选变快，详情/下载仍慢（2026-11-13，待修）**：用户最新反馈筛选很快，但点击录像后的页面与下载仍慢。只读源码确认statistics_portal.py两入口/api/sample与/sample/<digest>均先调用statistics_samples.details；details先eligible_views(player)再statistics_build_detail.query，只从完整构筑结果取标题/文件名，随后才返回原始卡片或读取源文件。下载因此在传输前也重算完整构筑，不能先归因带宽。尚未测这两个入口实际TTFB/总传输，未改动/部署/重启。下一目标去掉样本详情/下载不需要的构筑计算，保留同等到期/排除/源文件/权限检查及命名；对照详情内容、文件字节哈希、首字节/传输耗时。用户要求最终上传master、部署、写含教训的收尾，仍有效；当前master e81bf35，远端同，工作树混有其他会话已部署批量卡组/布局/命名改动及未上线top100候选，不得git add -A夹带。全链路未完成，暂不作全部完成收尾。

> **组合录像筛选已完成首次/复用实测（2026-11-13 11:39:58部署）**：用户新增5%，承接此前63%至68%停止线，首次工具65%。仅statistics_recording_filters.py实际生产基线19a7b7eb9dd76c2d核对/逐字节备份data/config-backups/selected-facts-20261113-113958后替换，SHA c6a8bde081bb59d1，服务器编译通过，active_observations0时只重启web2119605；QQ1933933/collector1989212不变，未daemon-reload，健康200。将卡组条件前移到卡片事实加载之前，并仅读取条件涉及卡号及等价号的事实，沿stat_card_facts_extra索引，不改判定/排序/证据理由。17项回归通过。生产QA25.112秒返回2654视角（参数与浏览器UI细节不同，不直接比较总数）；真正运行中的Edge完整操作“耀圣+必须未抽到灰流丽”复用请求2.858秒，新增无语义验证参数verify_selected_facts=cold-1139确保新请求键，首次20.000秒返回，均2565视角/1427胜/分母2565/抽卡过程不完整214/确认不满足1299；API503仅准备协议，最终200、无pageerror。此前同UI90秒未返回，此次首次20秒，不能称所有组合秒出。卡组查找267ms、卡片候选2300ms。证据D:/pythons/qq-replay-bot/workflow-results/stored-options-20261113/selected-facts-deployment.txt、filtered-qa.txt、live-apply.json、live-apply-cold.json、两脚本及截图。回滚先diff最新生产，仅本轮实际filters备份并授权重启web，不回滚预存候选/数据库。预算读数可受其他会话影响且工具曾失败，按承接停止线收尾，不继续扩大实现。

> **预存候选交互通过，实际筛选仍未达标（2026-11-13）**：新增8%从53%至61%停止线，起点首次读数56%，中间多次用量查询失败，恢复63%，现停止新增工作。11:28:34仅上线portal/card_overview/samples/recordings/autocomplete/report六文件，实际备份data/config-backups/stored-options-20261113-112834，原始SHA/diff保留，web2116850/watcher2116852、QQ1933933/collector1989212未动，未daemon-reload，w5/offsets保留samples155→156。候选沿原计算一次预存：卡片从已有card-table成功结果精确投影1091行约120KB，卡组同范围完整名单生成约28秒/35KB；关键词共享范围结果。沿现有单worker、至多10分钟且有空余才刷新，显示更新时间，实际筛选不改。真实生产Edge1280/390：耀圣查找383/284ms，灰流丽候选2300/2299ms，实际选中成功，全API200/pageerror0，live-browser.json及截图。web约222MiB、MemAvailable491MiB、QQ进程未变，不证明长期CPU零影响。随后真实选耀圣+必须未抽到灰流丽应用筛选90秒超时，不能宣称整体修好。已本地制作先按卡组筛后读取事实helper，7+10回归通过，但仅暂存/tmp，**未部署filters**。候选持久化收尾refresh采用labels-前缀、7天有日期旧候选供给、10分钟让位刷新，避免旧30分钟通用淘汰；仅refresh追加实际备份与重启web，见lifetime-deployment.txt。该收尾不放宽统计结果有效期。核心性能还需真实同条件验证后部署，严禁把候选缓存命中当录像查询提速。证据D:/pythons/qq-replay-bot/workflow-results/stored-options-20261113/。

> **用户新增架构授权（2026-11-13，优先于此前“不得新建中间层/直接加缓存”的默认限制）**：用户明确“允许预存储和中间数据，只要不影响流畅性和cpu使用”。授权用于解决录像筛选/卡组卡片候选慢，可设计并验证预存储、派生中间数据，不再限定每次实时全量扫描。验收必须含前台流畅性、CPU/内存及QQ影响，保留原统计口径与权限、明确数据版本/更新/失效，不能将允许存储理解为允许无限缓存、增加高频预计算或未经验证承诺零开销。该授权不等于部署已完成，也未明确追加额度；本任务当前用量53%已到上一10%停止线，未继续开发/部署。后续优先评估小型候选投影/原有预计算产物复用，避免让用户查询反复扫描事实和参与重统计队列。

> **轻量候选修复未达标、未部署（2026-11-13，本次停止线53%）**：用户追加10%，此前43%至53%止，首次成功读数45%，末次53%。新增statistics_card_overview.choices仅投影卡号/名/分区并按原最新玩家携带排序，不算抽卡胜率；2项与完整overview逐字段/顺序对照通过。portal候选独立串行gate（无新线程、与重计算隔离）及卡组q无关同范围缓存、recordings候选改card-options/范围卡组列表、samples识别新端点，均仅本地候选。生产QA受限子进程30/25/20秒限时未成功返回，先前nice低优先级40秒及cProfile45秒亦终止；不能称已提速。SQL跟踪确认COUNT/eligible行/文件清单及build_cards分块均有1-2秒等待；解释计划build查询走主键但含copies需回表，候选改成只读覆盖索引并单次流扫仍20秒未完成，尚未证明最终瓶颈/总收益。没有上线/重启/daemon-reload或改变生产；生产仍11:08单队列版本，长等待未修好。源码与独立UNDEPLOYED.patch/manifest/实际生产四文件保存在D:/pythons/qq-replay-bot/workflow-results/light-candidates-20261113/；新测试test_light_card_choices.py。未完成真实生产前后等价/性能及浏览器组合验收，不得拿本地通过称上线可用，不得直接部署。保留此前context-reuse等候选，未夹带上线。

> **队列修复未达到使用目标（2026-11-13 11:14:48）**：用户反馈仍长加载，只读最新worker：card-table计算196986ms/排队0.166ms/持锁196680.927ms；recordings排队74096ms+计算26158ms；group-list排队98981ms+计算18706ms；deck-candidates排队110667ms+计算38716ms，合计149383ms。web2112179 active/NRestarts0/cgroup384122880B。证实重型card-table计算造成队头阻塞；该接口为下拉候选仍计算整份投入/抽卡/携带胜率，单队列+退避只减少立即报错，未修复实用性。上一轮未完成真实完整组合验收，不以32ms/82ms缓存响应宣称解决。下一步优先将候选从重型统计分离、保留候选集合/顺序/排名/权限并做同条件真实数据对照，不追加线程/长等待或缓存频率。当前读数43%超过前次40%停止线，本次未改业务/重启/部署，仅保存交接。

> **候选争锁修复已上线（2026-11-13 11:08:14）**：追加5%以35%起/40%止，阶段39%。groups候选/普通列表及card-table复用既有单worker队列，页面对query_busy退避等待最多10分钟，权限/参数错误不重试；候选TTL不延长、过期不返回，无新线程。18测试及编译通过，Edge1280/390两候选忙后自动成功通过。生产最新SHA校验并备份data/config-backups/candidate-queue-20261113-110814，active_observations0时仅重启web2112179/watcher2112180，QQ1933933/collector1989212不变，未daemon-reload；w5起点/offsets保留、samples150→151、健康200。耀圣有效候选首请求准备中503，worker22.083秒完成，复核200/82ms/complete/我方9对手44；卡片重冷查未主动再发，真实200待自然完成，不称冷计算提速。rawSHA portal e34ea49f9096c911/refresh5a98007d1f1a8bde/samples e0f60aab4a536f30/report7d97d9e506ea6e98；证据D:/pythons/qq-replay-bot/workflow-results/candidate-queue-20261113/，详情docs/topics/RECORDINGS_PERF_20261113.md。用户需Ctrl+F5；回滚先diff、本次实际4文件备份并授权重启web/watcher，不动数据库/观察状态。未提交推送。

> **卡片候选503已关联（2026-11-13 11:00）**：11:00:45只读复核截图卡片候选：11:00:12 card-table HTTP503，等锁8000.129ms，前后持锁者均groups/request sequence4，超时当刻已持锁13379.505ms；该groups于11:00:16完成200，持锁17478.759ms。web2110355 active、NRestarts0。本次是卡组候选长计算阻塞卡片候选，并非重启，也不是已有证据表明灰流丽无数据；未新增修改/重启。

> **新观测已捕获持锁者（2026-11-13 11:00前后）**：真实报告groups两次超时当刻均recordings/refresh-worker持锁，已持锁最大14.18秒；一个完成录像worker持锁22.74秒、排队5.8ms。明确本次后台录像刷新阻塞卡组候选，尚未拆SQL/Python/IO，不追溯指认10:44旧日志。证据workflow-results/lock-observation-20261113/live-report.md。观测补丁部署及回滚见下条；无追加性能变更。用量29%→33%，本轮追加5%的停止线34%。

> **锁与后台刷新观测已上线（2026-11-13 10:59:16）**：用户授权打补丁并追加5%，29%起/34%止。4文件仅观测，RLock/8秒/缓存/口径不变：持锁task/source/sequence/年龄及持有时长、worker队列/等锁/执行，窗口报告新增关联与后台汇总，旧日志未知。15测试和编译通过，生产最新SHA核对并备份data/config-backups/lock-observation-20261113-105916；active_observations0时仅重启web→2110355/watcher→2110356，QQ1933933/collector1989212不变，未daemon-reload。w5起点/offsets保留、samples148→149，健康200，实际groups400埋点task=groups/hold40.599ms生效。rawSHA metrics39b798229c6f964e/portaldb2e88014aa92843/refresh3f125c3b17202291/reportaf4bfd0e5ac1a0f1。详情docs/topics/RECORDINGS_PERF_20261113.md，证据workflow-results/lock-observation-20261113/。仅观测加载，未修复503、未上线context-reuse；待真实复发关联。回滚先diff、仅本轮4文件实际备份并授权重启web/watcher，不回滚观察状态或数据库。

> **卡组候选503复发已定位到等锁（2026-11-13）**：用户追加5%，起点用量24%/停止线29%。10:45:56web2106353正常、NRestarts0/健康200，10:44:40录像200/86ms，随后groups3次503均等全局锁约8秒，非已证实重启；持锁任务尚未取栈，不能指认。发现eligible_views漏传identity/alive，制作仅录像启用reuse_context的本地2文件候选；19项及编译通过，真库同事务同参数候选名单一致，正序13.919→7.130秒、反序11.925→11.550秒，受缓存/负载影响，不承诺稳定49%或消除等锁。新候选未上线/重启，不改锁策略，生产仍19a7b7eb9dd76c2d。候选SHA top100 b2eb518c4a3f1c52/filters60342c186a6a59c4；证据context-reuse.patch及两组context-measurement*.json，详情docs/topics/RECORDINGS_PERF_20261113.md。下一步先定位持锁者，不扩大并行或机械重启。无安卓/QQ操作、无提交推送。

> **卡组输入上下布局已上线（2026-11-13）**：按用户要求卡片统计我方/对手卡组各占整行、上下排列；录像筛选卡组框独占各自分组整行。仅两HTML布局，筛选JS/条件不变。最新生产基线与本地LF吻合，备份data/config-backups/deck-input-layout-20261113后原子替换、ygo:ygo/644，无需重启。Edge桌面1280/手机390两页4组几何及现有交互回归通过，线上实际HTML及8787/8788健康200。LF SHA前16 cards_report.html cd9f9507f0d6b344、recordings.html 86d283ada10f6431。回滚先diff再恢复实际两文件备份，无需重启；缓存Ctrl+F5。未提交/推送、未改其他任务/安卓。证据D:/pythons/qq-replay-bot/workflow-results/deck-input-layout-20261113/REPORT.md。

> **录像筛选后端已部署（2026-11-13 10:40:54）**：用户授权；最新生产raw7c584028432fe85b2/LF1738a15a724a0d80一致，实际备份data/config-backups/recordings-series-20261113-104054，active_observations=0时只部署statistics_recording_filters.py，SHA19a7b7eb9dd76c2d、ygo:ygo/644、服务器py_compile通过。仅重启web1991394→2106353，QQ1933933/collector1989212不变，未daemon-reload，三服务active。页面200/18993B、8787/8788健康200，默认录像200/263ms/13807视角/version4，可能复用磁盘缓存，不能称冷查提速或后台/WAL根治；线上系列冷路径及QQ延迟对照未补。HTML已沿用a5e3f795f3c7303a。本地两套7/7、10/10通过。证据backend-deployment.json及详情docs/topics/RECORDINGS_PERF_20261113.md；回滚先diff，仅实际Python备份并授权重启web，不动HTML/数据库。用量19%，延续总20%预算，只收尾，未提交/推送。

> **录像筛选HTML已上线（2026-11-13 10:36:40）**：用户授权部署；最新生产原字节SHA5adfb233e7b57094一致后备份data/config-backups/recordings-perf-20261113-103640，只替换HTML、ygo:ygo/644，线上HTTP200/18993B及完整SHA匹配候选a5e3f795f3c7303a，健康8787/8788均200，三服务PID未变，未重启/reload。默认录像部署前后及一次后续复核均503/query_busy（1.123/1.010/1.133秒），后台队列/锁仍未解决，不能称线上恢复秒出。Python失败已修：局次/缓存隔离/版本夹具修正后暴露真实snapshot覆盖原候选行导致系列标注丢失；本地setdefault最小修复，原生产snapshot仍复现2失败，候选7/7+10/10及编译通过，新增无局次仍排除回归。后端仅本地未部署，需另行确认重启web；未改口径/安卓/QQ。详情docs/topics/RECORDINGS_PERF_20261113.md及D:/pythons/qq-replay-bot/workflow-results/recordings-perf-20261113/。QQ无新增journal err，但无消息延迟对照；资源快照不足归因。用量14%→17%，沿用总20%预算。回滚先diff再恢复本次实际HTML备份，无需重启。

> **录像筛选首屏候选（2026-11-13，未上线）**：Windows源码/SSH可用；w4于11-12 22:41完成，w5已开始。回环日志card-table 497秒未完整送达、groups约8秒等锁503，录像worker亦8010ms/503，尚未拆SQL/Python。只改recordings.html首屏立即查询、候选首次focus加载，首屏API 3→1。Edge同模拟延迟桌面1392→66ms、390px 1347→69ms；参数/排序/分页/选择/重置通过，非线上收益。JS15项与语法通过，原Python两套件各5失败1错误，后端未改。HTML生产LF SHA 5adfb233e7b57094→候选a5e3f795f3c7303a；已保存实际字节/独立补丁。无需重启，待批准单HTML上线，部署前重新diff/备份，回滚仅实际HTML备份。未上传/重启/daemon-reload/提交/安卓/QQ操作。详情docs/topics/RECORDINGS_PERF_20261113.md；证据D:/pythons/qq-replay-bot/workflow-results/recordings-perf-20261113/。起点用量不可读，阶段8%→11%，总20%预算保守控制。

> **饼图交集已上线并上传（2026-11-12）**：维护者授权部署/上传/收尾。四文件生产LF与HEAD基线相同，已备份data/config-backups/pie-intersection-20261112并逐字节核对；capture-status active_observations=0时仅重启web1989213→1991394，QQ1933933/collector1989212不变，未daemon-reload。现有roster预计算21.8秒成功；运行中roster HTTP200/precomputed，最新无垢/狱神共同18人、display_players=10；真实PNG HTTP200/810913B，共用饼图/图例刷新，8787/8788健康200、三服务active。之前17人/两片9.5%为旧缓存复现，最新数据变动非口径修改。4项测试及语法通过；桌面/390px手机与实际PNG验收、7条主路径完全一致；旧12项中1失败2错误HEAD同现。生产LF SHA前16：deck_pie d6b13a226a211cf6、top100_pie 3898a2f353956fce、statistics_portal.html aa23ac3b3aee2898、statistics_pie_image e99bfb2ef3753a51。master提交e81bf35，push成功edf3944..e81bf35，仅7个本轮文件。收尾docs/wrapup/WRAPUP_PIE_INTERSECTIONS_20261112.md已加入两份INDEX；回滚先diff最新生产，再恢复本次实际四文件备份、chown、经授权重启web并重建旧代码预计算，不回滚数据库。未改安卓/QQ链路/NapCat。

> **饼图交集补充验收完成（2026-11-12，未上线）**：用户追加5%额度；首次成功用量65%，阶段复查67%，停止线70%。候选只在服务器独立/tmp/ygo-pie-qa-H3ZyXVpw的QA子进程加载，现有rsvg-convert真实出图805136B，未替换生产文件或重启。桌面/390px真实手机视口截图及PNG已视觉检查，网页与PNG的7条主切片路径逐字符串完全一致；无垢/狱神17人交集阶梯恢复、两片各9.5%不变。补齐上一条欠缺的PNG和视觉验收；现待维护者许可部署4文件并仅重启web，避开在录，不动QQ/NapCat。候选LF SHA前16：deck_pie d6b13a226a211cf6、top100_pie 3898a2f353956fce、statistics_portal.html aa23ac3b3aee2898、statistics_pie_image e99bfb2ef3753a51；生产最新14546d2feb0c6e27/dfaed08ee8f62f46/87583c383761e77a/ce567966897d084d，部署时须重新diff并备份；回滚只恢复实际备份并经授权重启web，不回滚数据库。证据及预览D:/pythons/qq-replay-bot/workflow-results/pie-intersection-20261112/REPORT.md、preview.png、desktop.png、mobile-390.png。未提交/推送。

> **自动命名入库触发修复已上线（2026-11-12 20:20:30）**：用户追加6%并明确授权本次远程13场在录重启collector/web。仅statistics_facts.py生产LF SHA76bc0d67033a0ff9，最新基线LF ecaa5316ba563d5d吻合后备份data/config-backups/naming-ingest-20261112并原子替换、ygo:ygo/644、Python3.12编译通过。collector1979336→1989212、web1986406→1989213，QQ1933933/NapCat未动，未daemon-reload。8787/8788健康200。共用事实入库自动调用原规则命名本局双方pending构筑，SAVEPOINT隔离命名失败且不自行commit，重复/旧版本规则沿既有版本判定；37项针对性测试通过。真实collector20:20:35–39接收古贺朋绘/ZreaKenny三局旁证facts_updated，重复unchanged，6份均当前版本且命名正确，无naming deferred/Traceback、无手动补算；后续真实新录像验收通过：id31371/31372共6视角，3个构筑不在部署前集合，均自动auto_series当前版本，盈彩月夜2份/怒怒怒雷火沸动1份，unassessed=0；未手动补算，live-ingest-rows/checks已留证。重启后远程offer/claim各2、report2、failed0，仅重启后计数，不宣称原13场无影响。回滚先diff再恢复本轮实际单文件备份并授权重启collector/web，不整库回滚分类。未提交/推送/改其他任务。首次成功用量61%、最近66%；证据D:/pythons/qq-replay-bot/workflow-results/naming-ingest-20261112/REPORT.md及deployment.json。

> **饼图交集本地候选（2026-11-12，未上线）**：最终均摊排序后按全部字段汇总可见切片两两交集，网页与图片共用bands；真实人数保留，展示宽度限于两侧切片，图片缓存版本22。线上缓存复现无垢/狱神17人、各片人数不变；Python/JS语法、2项针对性回归通过，Edge桌面/手机headless DOM均PASS 14路径。旧12项有1失败2错误，HEAD同现。尚缺截图视觉QA及rsvg实际PNG验收。未改生产、未重启、未提交。用量57%起，复查62%已触停止线，仅保存。源码、完整候选LF SHA前16、补丁及报告在D:/pythons/qq-replay-bot/workflow-results/pie-intersection-20261112/REPORT.md；涉及deck_pie.py、top100_pie.py、statistics_portal.html、statistics_pie_image.py和新增tests/test_pie_intersections.py。部署须补齐验收、重新diff/备份最新生产并取得重启web许可；不动QQ/NapCat，回滚只恢复本轮实际备份文件，不回滚数据库。

> **自动命名入库触发候选（2026-11-12，本地完成未上线）**：仅statistics_facts.import_replay新增本局双方pending构筑命名，复用固定规则plan/apply_plan，不改变算法/配置；SAVEPOINT隔离失败，commit=False保留事务边界，已评估跳过，失败后后续导入重试。覆盖Store、远程旁证直连及分析worker。新增5回归＋旁证19＋事实13共37项服务器Python3.12隔离通过；命名25项原有2失败为未改源码的父子组吸收，未修口径。候选SHA前16 76bc0d67033a0ff9，基线LF ecaa5316ba563d5d；生产原始74a1b6475f4837f5。尚未部署/重启/提交/推送，须重新diff最新生产后备份，加载collector和web；避开在录，远程在录重启须本次明确例外授权，未做线上自动新录像验收，不能声称已根治。预算读数52%→58%，超过57%停止线，已停止新增仅保存。证据D:/pythons/qq-replay-bot/workflow-results/naming-ingest-20261112/REPORT.md；线上仍为上一条UI及E珹三份补算。

> **饼图交集缺失诊断（2026-11-12，仅生产只读，未修）**：线上缓存重算与截图百分比吻合，无垢大艺术/狱神共同17人（middle分组10+1+1+1+3+1），数据未丢。后端按均摊前顺序生成相邻bands，当时两类中间隔亚马逊/三幻魔；渲染按均摊后人数重排使两类相邻，但网页及QQ补画只接受extras长度=1，共同构筑extras长度3–4，全部跳过。后续应修最终排序后的交集展示及多字段投影，不改命名/统计均摊，验证网页与图片一致。生产LF SHA前16：deck_pie 14546d2feb0c6e27、top100_pie dfaed08ee8f62f46、statistics_portal.html 87583c383761e77a。未改生产文件/数据、未重启、未提交，无代码回滚事项。

> **卡组UI已上线＋E珹三份补算（2026-11-12）**：用户追加五小时5%并授权部署，起点43%→48%已到上限。六文件部署前与生产LF基线一致，备份data/config-backups/deck-batch-20261112；仅重启web→1986406，QQ/collector/NapCat未动，未daemon-reload。三服务active，8787/8788健康200，两页和新JS真实HTTP200；运行中web候选HTTP200/version1/匹配闪刀5个/complete=true，复核11.28秒，首次12秒客户端超时（冷查仍慢）；同生产Portal候选路由cards/recordings均200/version1/complete=true。原规则定点补算E珹最新3份：15:47 f94917379c348607=米底乌斯无垢大艺术狱神神艺，065ebfa9aacbf678同名，e10c608424941893=米底乌斯无垢大艺术神艺狱神，均auto_series；字段前值已备份，未改命名算法/配置。**远程旁证直接写facts未触发命名，自动触发链路未持久修复，后续仍可能出现；本轮仅修这三份数据。** 生产LF SHA前16：groups d0608c08418f9027、portal aff235de4573a781、autocomplete 012512a3b011afad、cards_report.html 45c854961c0326ce、cards_report.js a31e9bdf321fdaf6、recordings.html 5adfb233e7b57094。回滚先diff再恢复本轮实际6文件备份并授权重启web，不整库回滚；补算建议保留。未提交/推送，证据D:/pythons/qq-replay-bot/workflow-results/deck-batch-20261112/REPORT.md。

> **E珹卡组未识别初查（2026-11-12，仅生产只读）**：用户贴QQ构筑15:47:13显示未识别。SQL核实该局及当日最新连续3份stat_builds均deck_type=NULL / classification_status=unknown / classification_source=unclassified；前一天部分构筑已有“米底乌斯无垢大艺术狱神神艺”或顺序变体。确认不是单纯QQ把已有名称显示丢失；为什么这些新构筑未分类尚未定位，不可直接沿用昨日名称。未改命名算法/数据/生产文件、未重启。额度当前五小时42%，相对本轮起点34%已达8%上限，按约定停止实现，仅保存交接；UI仍为上一条本地待部署候选。粘贴的分享令牌未写入文档。

> **卡组批量确定本地完成（2026-11-12，未上线）**：用户明确“确定后所有匹配卡组全部加入”，保留其他功能，只做加法；预算更正为五小时8%。两页/双方加确定与清空、批量标签与去重/逐项移除；旧文本/候选/条件保留。groups路径增加范围候选分支，沿现有排名/录像首局名称；无新依赖、未改安卓/QQ/NapCat。15项JS+3项Python、语法及Edge桌面/手机4组模拟数据验收通过；原分组6项旧夹具失败在HEAD同现。6文件HEAD与线上LF一致，未部署/重启/提交。候选SHA前16：groups d0608c08418f9027、portal aff235de4573a781、autocomplete 012512a3b011afad、cards_report.html 45c854961c0326ce、cards_report.js a31e9bdf321fdaf6、recordings.html 5adfb233e7b57094。用量34%→41%（五小时），停止线42%。待同意仅重启web后部署，须再次diff最新生产并实际备份；回滚仅实际备份6文件并授权重启web，不回滚数据。证据 D:/pythons/qq-replay-bot/workflow-results/deck-batch-20261112/REPORT.md。用户随后报E珹卡组未识别，先只读诊断。

> **卡组输入交互评估（2026-11-12，仅只读评估，未实现）**：维护者询问8%周额度能否支持卡片统计/录像筛选卡组输入增加“确定/清空”、展示范围内匹配卡组名。确认两页现有文本按contains筛选，候选groups接口固定使用当前榜单，直接复用不能完整覆盖前200/不限；严格范围候选需小段服务端支持，尚未修改业务代码/安卓、未部署或重启。待明确“确定后展示候选供逐项选择”还是“确定后全部加入”；已发可选澄清。用量工具起始周已用29%、5小时已用31%，复查工具暂失败，未声称精确消耗。代码版本及线上状态沿用上一条，无代码回滚事项。

> **API文档已整合（2026-11-12，仅文档）**：完整新增接口契约并入docs/topics/QUERY_API.md §10，§2总表补齐7端点及认证下载；原安卓专题文档保留跳转入口，索引/收尾链接同步。按当前代码纠正录像link=null/短期签名、不创建share_links、轻重闸门及已上线验证状态，删除旧“全未上线”的歧义。新增JSON示例解析与相对链接检查通过；统一文档UTF-8/LF SHA前16 f51b1decb4e6bf0d；GitHub master已推送edf3944。未改代码/安卓、未部署或重启，服务端沿用076ada2。回滚为恢复本次文档提交的父版本，不涉及业务数据。提供Downloads/服务端API对接-整合版.md。

> **安卓API补齐已上线（2026-11-12 19:33:39）**：用户授权部署/上传/收尾，并明确允许本次13路远程在录时重启collector。7端点已提供，安卓胜率默认Top20/limit1–20、QQ默认Top5。备份data/config-backups/query-api-android-20261112；只重启web1941319→1979333、collector1905841→1979336，QQ PID1933933/NapCat未动。Python3.12隔离48项通过；公网可信证书TLS、临时身份绑定往返共享读取、卡牌三接口及换备200、Top20/Top5总体与先后攻一致、缓存时间及401/400/404通过，测试身份已清理。冷查usage/winrate各有503后重试成功，未扩超时。健康8787/8788=200，三服务active；新派发/认领/上报/上传各2、失败0、启动后无Traceback。代码076ada2，已部署观测依赖归档7536876；完整raw/LF SHA前16及回滚见[收尾](docs/wrapup/WRAPUP_QUERY_API_ANDROID_20261112.md)。版本：query_api 6e3904af6be5a660、core c3c1631502c131b6、portal ce9fb755a8f10312、usage a6f120fa37aaa695、flow 0aa7a6999c131b1b、winrate 3ece18f8af9f69a1。回滚需先diff线上最新再恢复本轮6文件备份，经授权重启web/collector，不恢复数据库。没有修改安卓或追加优化；GitHub master已推送7536876/076ada2/63cfe86，ls-remote确认63cfe861148b9b4ab3ed63ce831a22c62ded99f6；用户追加4%额度上限后仅完成文档与推送。

> **安卓API补齐本地完成（2026-11-12，待部署/重启同意）**：按修订契约补7个服务端端点；胜率API默认Top20/limit1–20，QQ默认Top5不变。精确卡号与既有身份合并、绑定共享表及限流、门户内部鉴权、缓存时间/截断/错误码已接入。候选SHA256前16：query_api 6e3904af6be5a660, query_core c3c1631502c131b6, statistics_portal ce9fb755a8f10312, card_usage_pie a6f120fa37aaa695, card_flow 0aa7a6999c131b1b, card_winrate 3ece18f8af9f69a1。Python3.12.3服务器隔离48项通过，本地新增12项通过及语法检查；旧查询76项的7项失败在改前线上基线完全同现，无新增失败。保留线上portal耗时观测及其web_perf_metrics前置依赖；未改安卓、未改其他任务文件。生产摘要首尾一致、三服务active、8787health200；未部署/重启/提交推送。需授权后避开在录仅部署6文件并重启web/collector，QQ/NapCat不动；公网/真实数据/冷查验收仍待上线。回滚以实际部署备份恢复6文件并经授权重启，不回滚数据库。用量7%→17%。[证据与回滚](workflow-results/query-api-android-20261112/REPORT.md)，[接口契约](docs/archive/QUERY_API_ANDROID_20261112.md)。

> **预定桌面入口再次无响应：确认运行时根因（2026-11-12）**：快捷方式原指向 `D:/Anaconda3/pythonw.exe`；去掉Conda激活PATH后，`import ssl`稳定报 `_ssl` DLL加载失败，发生在入口main异常处理前，故无界面且无startup-error.log。独立Python在同环境通过SSL/SQLite/Tk检查。安装脚本现优先探测本机独立Python，在最小PATH下通过依赖与Tk检查后再生成桌面/Startup两个快捷方式；已重装并替换本工具worker，当前两入口使用 `LOCALAPPDATA/Python/bin/pythonw.exe`。安装脚本SHA256前16 `f8582133cf459ac5`，采价入口仍为 `cd0e62cb5be27440`，业务代码未改。验证：PowerShell语法0错误；去除Conda/Python环境变量、使用最小PATH后，通过实际桌面快捷方式启动，窗口可见，UI与worker均使用新运行时；没有重跑无关业务测试。预定库/目标/通知标记未改；未动云端/QQ/NapCat/安卓源码。用量4%→5%约1个百分点。回滚仅涉及安装脚本及两个快捷方式；如需停用，移除本工具Startup快捷方式并结束专属worker，保留预定库；不要恢复到未激活的Anaconda入口。

> **网页耗时观测候选（2026-11-12，本地完成，未部署）**：维护者授权最多6%额度的最小改动，并要求结合探针。新增 `tools/web_latency_report.py`（按API/来源分组统计耗时、5xx、采样分位数、已测等锁、预计算响应及候选方向；与原观测JSONL按时间匹配资源压力）；`tools/web_perf_metrics.py` 请求隔离计时；构建器输出server/portal/watcher等五文件候选和补丁至 `workflow-results/web-perf-20261112/`。server新增请求/路由计时及断连日志，portal只测原两处锁、不改锁策略；watcher追加报告，失败时保留原报告。server候选SHA前16 `8f6c20fd16b6d73a`、portal `f23edb2d8f448526`，完整LF基线/候选哈希见manifest。五文件语法及四项针对性测试通过。**SSH仍Permission denied；server/portal为本地库基线，watcher为11-10快照，禁止整文件直接覆盖生产，需抓最新线上文件重建。** 原card/build重试计数、QQ口径暂未改；WAL/后台任务仍人工按时间对照，worker等锁不归入请求。部署/重启必须再确认（web及观察服务，保留状态）；回滚只能使用本轮实际生产备份。没有可用用量接口，未声称核实6%消耗；本轮已收尾，未部署/重启/推送。详见 `docs/topics/WEB_PERF_OBSERVATION_20261112.md`。

> **网页耗时观测补丁已上线（2026-11-12 15:20–15:22）**：只部署观测，不做性能优化。生产三个基线文件与候选基线完全一致（server 生产为 CRLF，LF 归一 `b683c94b`；portal `92d2c6e6`；watcher `d9009755`），用构建器以生产文件重建，产物与已审候选 LF 逐字节相同。
> 上线 5 个文件（LF sha 前 16）：`bot/statistics_server.py 8f6c20fd`、`bot/statistics_portal.py f23edb2d`、`tools/watch_card_precompute.py 6f35ba55`、`bot/web_perf_metrics.py efc5fe16`、`tools/web_latency_report.py 5dbc9335`；`ygo:ygo 644`、`compile()` 5/5。备份 `data/config-backups/web-perf-20261112/`。
> 安全窗口（`active_observations=0`、access 日志 4 秒无新行）只重启 `ygo-web`（1634392→1941319）与 `ygobot-card-precompute-watch`（1412079→1941405）；未动 QQ/collector/NapCat。观察续接：`window=4`、`started_at` 不变、samples 200→201、offsets 四项保留并继续前移、无 Traceback。
> 实测：本地入口登录后 `/statistics/api/roster` **200**（78,917 B、`precomputed`）→ 日志 `route_ms 5.54 / elapsed_ms 6.046 / response_state precomputed / response_complete true`；未授权同路径 403 也带计时。手工以真实 state 生成报告（/tmp）含 `## 网页耗时诊断`，旧日志显示“缺请求耗时”。窗口 4 于 **22:40** 结束并出首份含该节的报告。
> 未做：`daemon-reload`（两个 unit 有他人在磁盘上的改动，沿用已加载定义）、未改锁/缓存/口径/算法、未做根因归因与 SQL/绘图拆分。回滚见 `docs/topics/WEB_PERF_OBSERVATION_20261112.md` 部署节。无用量查询工具，未核实 6% 额度。
> **副作用（正向）**：重启 `ygo-web` 后 WAL 由 **5.5GB 自动缩回 128MB**（15:25 实测 134,217,728 B），盘可用 12GB→**18GB**；与 11-10 15:42 同因（读者释放→autocheckpoint reset）。`wal_guard` 与 `wal_stall` 未改。

> **观测状态核查（2026-11-12 15:05，只读；未改代码、未重启）**：`ygobot-card-precompute-watch` 仍在跑（PID 1412079，11-10 12:12 起、`NRestarts=0`；window 4 已采 196/288，今晚 22:40 出报告；w3 报告 11-11 22:40 在 `data/observation/`）。
> WAL 回涨到 **5.5GB**、盘可用 12GB（69%）；`wal-guard` 在 **11-11 和 11-12 两次 04:15 都 27 次尝试全 busy**（1544→1557MB、3651→3658MB；11-11 那条已轮转到 `wal-guard.jsonl.1`）；新 `wal_stall` 已按预期发报（11-12 11:58：连续 24h 未回落、4.6GB、未写回 1.8GB）。实测 gap 可在 2 分钟内从 2.5GB 回填到 16MB，但文件不 reset → 仍属“读者不停、拿不到 reset 窗口”，不是回填失败。
> QQ：w3 窗口 35 次心跳缺口（max 180s）、7 次发送超时；11-12 04:19–10:59 healthcheck 报「QQ 接口无响应」（10:54:53 重连，NapCat 容器未重启）；13:04/13:18 两次 `send_group_msg` 超时（9.2s/8.8s，`delivery_uncertain`）；14:36/14:44 的两次 QQ 重启是当天两批上线（管理员代开通、保密群临时私聊），不是观测动作。
> 证据：`workflow-results/observe-20261112/`（`diag*.sh`、`gapstats.py`）、`data/observation/`、`data/logs/wal-guard.jsonl*`、`data/health-watch/watch.log`。

> **PC 进行中计数显示排查（2026-11-12，仅本地只读代码核查）**：用户反馈 QQ 1347226440 的 PC 截图任务列表有2项、进行中0/2。客户端 `_spawn_job` 新增任务后只发 jobs 事件，`_update_job` 同样只发 jobs；UI jobs 分支不更新 stat_active，计数仅 stats 事件刷新，存在领任务后继续显示旧0的缺陷。列表含历史任务，截图缺状态列，不能仅凭2行断言两场实际在录；未核实该设备实时状态。未改代码、未部署、未重启；版本sha/回滚不适用。

> **保密群临时私聊补修已上线（2026-11-12 14:44:31）**：GitHub master提交 `9e0347c` 已推送；用户反馈1174338198临时会话被拒；线上个人两项授权实际均True，截图拒绝未在当前版本复现，未断言具体原因。确认原事件路径丢弃临时来源，补充仅两条保密命令的实际群成员核实，已有个人授权直接通过；group_id存在仅查该群，缺失仅查配置保密群，不猜target_id，失败/超时不放行。临时上下文只在本次私聊有效，不扩大其他权限。18项测试、py_compile、diff --check通过。部署前比对线上最新LF摘要与备份；service原始SHA前16 `b638f35f88baa538`（LF `fe873b855bb931fd`）、watch_token_command `8478754524e5b580`（LF `80df9d8f89904f54`）。备份 `/opt/ygobot/data/config-backups/confidential-temp-private-20261112/before/`。按用户授权仅重启QQ，PID1932140→1933933，online/failures=0、新PID接收事件、三服务active、8787/8788=200，无启动Traceback。未重启NapCat/collector/web，未换发既有令牌，手机实际临时回复待用户业务使用验收。回滚：恢复上述2文件备份/chown/编译，经授权重启QQ，保留数据库及既有授权。收尾 docs/wrapup/WRAPUP_QQ_DELEGATION_TEMP_PRIVATE_20261112.md 已纳入索引。额度要求剩余42%停止，本轮开始剩余48%、阶段复查46%、收尾复查43%，在42%停止线前结束。

> **管理员代开通上线（2026-11-12 14:36:23，用户批准仅重启QQ）**：GitHub master提交 `0233e042c7aa54d8` 已推送，ls-remote核对一致；QQ `1278389701`、`3572605808` 可私聊或在原保密群@机器人使用 `令牌分发 QQ号` / `开通查询 QQ号`。目标持有令牌/查询账号，结果只私聊命令发送者；对应自助权限分别写入不含凭据的 `data/confidential-grants.json`，重启后有效，不授予代办或其他权限。兼容槽位1–9、原冷却/吊销/重发，停用查询账号不恢复。验证：py_compile、diff --check、新增10项/查询鉴权21项全过；原令牌21/23、查询core18/19通过，3处报错在HEAD基线同样复现（缺_bind_pending fixture、旧群内公开令牌断言、录像链接fixture）。线上旧文件与HEAD的LF摘要相同，部署前逐字节比备份；候选原始SHA前16：commands `2de227091ce617a6`、service `b56495c0f667173c`、watch_token_command `f575128a199a96fe`（LF分别 `0bd270ccf92fa893`、`0ec28ea2e42601bc`、`19341edb7f34554f`）。备份 `/opt/ygobot/data/config-backups/confidential-delegation-20261112/before/`。仅ygo-qq PID1717436→1932140，三服务active，8787/8788=200，新PID在线且已接收群事件，无启动Traceback，未发测试QQ消息，真实代办回复待管理员使用。NapCat/web/collector未重启。systemctl提示磁盘unit有外部变动，本轮未daemon-reload或改unit。回滚：恢复上述3文件备份、chown ygo:ygo并经授权重启QQ；授权JSON可保留但旧代码忽略，已发账号/令牌另用既有disable/revoke撤销。

> **本轮账号发放（2026-11-12）**：按请求给QQ `1347226440` 签发槽位1观战令牌（14:31，客户端android-1347226440，有效至12-12 14:31）；给QQ `1174338198` 开通查询并签发24小时一次性码（14:36，有效至11-13 14:36:22）、槽位1观战令牌（客户端android-1174338198，有效至12-12 14:36），后者两项自助权限已保存并只读核对。凭据仅交付请求者，未写文档或证据文件，未消费激活码或代登录。未宣称真实设备使用已验收。

> **安卓查询账号开通（2026-11-12 14:28，北京时间）**：按维护者明确要求，通过线上现有回环管理接口为 QQ `1347226440` 首次开通查询账号并签发一次性激活码，期限至2026-11-13 14:28:46。接口返回ok=true；只读查询独立query-auth库确认status=active、role=user（沿用默认权限）。激活码只交付当前请求者，不写入文档或证据文件；未消费激活码，真实安卓登录待朋友使用。无源码/配置变更、无服务重启；沿用线上query_auth.py SHA256前16 `690814630cd88d13`。回滚：如需撤销，通过现有admin/disable停用该账号；本轮未执行撤销。

> **原安卓1.9.1已恢复（2026-11-12，维护者明确授权）**：维护者确认“恢复原来的1.9.1，交给开发者继续”。撤销此前回退6d0a7b3，生成 `6aa057e889e8ce12` 并普通push至usertools_android，ls-remote确认成功。完整Git tree与原 `6c17e4e2879a9889` 一致（tree `192b6175e3dc0451`），git diff为空。master仍 `34c7febe89c7d0e7`；未构建/安装APK、未改生产或重启。安卓后续交给开发者；AI只能改master且不得改安卓代码的常规约束继续有效，本次恢复为用户单独授权。下方当前1.9的记录仅为此前历史状态，由本条取代；不得自行再次回退。

> **安卓修改已撤回 / 边界重申（2026-11-12）**：维护者明确要求安卓端代码一律不改，开发只能使用master；已将两处AGENTS.md的“默认master/可自行开分支”改为硬约束，明确覆盖clients/android、独立分支、本地源码及修改补丁/APK。按维护者本次单独撤回指令，在隔离detached worktree追加撤销提交 `6d0a7b3d0b373855`，普通push至usertools_android；远端ls-remote确认成功。撤销 `6c17e4e2879a9889` 后，完整Git tree与v1.9 `81cf73d43b32b817` 一致（tree `7c0d8842e296bb1a`），git diff为空；未构建/安装APK、未改master安卓代码或线上服务，master远端仍 `34c7febe89c7d0e7`。本地reflog对原6c17e4e仅见fetch，不能据账号字段归责具体操作者；此前推断执行越界的证据不足，予以纠正。保留历史不force；若要恢复被撤销内容，必须维护者另行明确授权。本次规则文档只在本地更新，未提交推送master。


> **PC端观战器用户版（2026-11-12，本地封装）**：基于v1.6.2独立副本，移除下载全部，改为下载本页（每页100场），下载函数拒绝超过100场；附创建桌面快捷方式CMD/PS1（完整解压后双击，无需管理员）。原源码/原ZIP保留，原ZIP SHA前16 `481b8f1ba8c36475` 未变。交付 `exports/pc端观战器用户版.zip`，SHA前16 `d95efe8e9715ee74`。验证：25项原测试+3项边界测试、compileall、EXE smoke exit=0、ZIP CRC通过；快捷方式脚本语法检查通过，未在本机桌面创建指向临时构建目录的快捷方式。构建/测试证据 `workflow-results/pc-user-20261112/`，变体源码 `.tmp-ops/pc-user-20261112/source/`。无线上变更/重启；回滚=使用保留原ZIP。本轮未提交推送（根目录非git仓库）。

> **前200内战最高优先级已上线（2026-11-12 11:25:57）**：维护者明确授权立即部署/重启/上传。双方有效名次均为1–200的对局排在所有其他候选之前，各档内保留5分钟分批与排名和排序；不抢占在录任务。py_compile与相关33项测试通过。部署前线上最新文件与基线LF归一一致、已备份并逐字节比较后覆盖；`watch.py` 原始SHA前16 `babc1208ecc0df78` → `6bc9bdfd6013585d`。仅重启collector（1260687→1905841），QQ/web/NapCat未动；健康8787/8788=200、三服务active、新PID状态新鲜、8端心跳恢复、实际新派发并认领1任务、启动后无Traceback。操作时有远程在录，按“现在直接”授权继续，未停止客户端；后续复核已派发/认领5个新任务、收到3份录像上传、失败0，启动后仍无Traceback。备份 `data/config-backups/watch-top200-20261112/watch.py.bak`；回滚=比对最新文件后恢复备份、chown并经授权重启collector。systemd提示单元磁盘有其他变更，本轮未daemon-reload。详见 [收尾文档](docs/wrapup/WRAPUP_WATCH_TOP200_PRIORITY_20261112.md)。GitHub功能提交 `800b1fb`、验收文档 `34c7feb` 已推送master；本地/线上候选LF归一SHA前16均为 `3912f874deff1107`。

> **前200内战最高优先级（2026-11-12，本地已完成，待重启授权）**：按用户指示修改 `D:/pythons/qq-replay-bot/watch.py`，双方有效排名均≤200的候选优先于其他所有候选，各档内沿用5分钟切批与排名和排序；不抢占已派发任务，入场延迟/冷却/空位限制保持原有行为。线上基线原始SHA前16 `babc1208ecc0df78`、LF归一前16 `c959991d2bffdf03`，与改前仓库一致；候选原始SHA前16 `6bc9bdfd6013585d`。验证：py_compile通过；优先级新增10项及排名窗口/已有房间/统一观战/远程相关共33项测试通过，git diff --check通过。候选、线上原始副本与manifest保存在 `.tmp-ops/watch-top200-20261112/`。线上尚未写入或重启；需用户同意后选无在录窗口，仅部署watch.py并重启ygo-collector，健康及实际派发验收后提交推送master。回滚：部署时先备份线上最新文件，恢复该备份并重启同服务。仓库其他未提交改动未动。

> **观战优先级只读核对（2026-11-12）**：核对线上 `watch.py`（SHA256前16 `babc1208ecc0df78`）与 `bot/service.py`：候选按最早开局起每300秒切批，早批优先；批内双方排名和升序，同和按开局时间/房间key，未知或无效名次每人按100000。QQ订阅与独立名单进入同一候选队列，无独立插队优先级；`current_rules()` 将独立条件关注合为关注名单并返回空排名规则，不能将旧 `watch_vs_top` 配置误述为当前服务仍按对手前N筛选。自动排名窗口启用时扩至前200。实际派发另受延迟、空闲槽位、冷却/去重等约束。本轮仅线上只读，无代码/配置修改与重启；无需回滚。

> **QQ扫码后已自动恢复（2026-11-12 10:55，只读确认）**：用户完成NapCat登录后反馈机器人未恢复。NapCat OneBot服务10:53:10启动，3001响应426（WebSocket升级），机器人当时仍在300秒探测等待中；下一轮后已自动回online，10:55:12状态更新时间、重连失败次数0、10:55:23诊断心跳success=true，已重新接收群消息。ygo-qq PID仍1717436，三服务active，本轮无代码改动、无服务/NapCat重启、无人工发送测试消息，无需再次扫码。已确认接口/接收/心跳恢复，用户业务指令回复仍由实际使用验收；本次未确认登录失效的更深原因。版本沿用当前部署，未产生新SHA或回滚操作。

> **QQ便捷入口读取失败加固（2026-11-12）**：用户截图报Cannot read existing cloud WebUI token。原脚本统一吞掉错误，无法追溯此次具体原因，当前未复现；已固定Windows OpenSSH/用户SSH配置、读取20秒超时、网络类失败仅重试一次、错误分类及不含凭据的阶段日志 `data/qq-login/launcher.log`。实际桌面快捷方式复测记录10:52:32 start→10:52:35 token-read-ok/browser-opened，随后最终脚本CheckOnly页面200/现有token认证成功、PowerShell语法通过；本轮浏览器插件连接不可用，未完成最新页面可视复核，真实扫码及QQ在线恢复仍待用户。SHA256前16 `c48414684be9801b`。仅本机脚本/文档更新，无线上改动或服务重启，不重复QQ登录。回滚：恢复GitHub `15e54be` 同名脚本；脱敏日志可保留，不含凭据。新增代码单独提交推送master，未动其他改动。

> **预定185元/2张漏报修复（2026-11-12，本地已生效）**：根因实证为旧采集只读首屏：首屏179/180元店铺均x1，滑动一次可见 `yyq` 单价185、库存x2，旧实现未读取。独立工具新增向下扫描，命中或页面到底停止，重叠报价不累计；最多30屏，未到底明确提示结果不完整；同时支持没有城市分隔符的店铺。每条预定保存最近判定JSON供核查，原jhs_ui/QQ/线上未改。版本SHA256前16 `cd0e62cb5be27440`。验证：py_compile、17项隔离测试通过；真实预定#4（185元/至少2张）第2屏命中yyq，SMTP于 **2026-11-12 10:49:41 +08:00** 接受邮件，`notified_at`同步保存、error为空；这次已完成真实采价→条件触发→SMTP接受的端到端验证，收件箱送达仍需用户确认。新后台已启动，目标价/数量未改。用量5%→14%（约9个百分点，按用户10%上限收尾）。证据及改动前源码：`workflow-results/reservation-miss-20261112/`；回滚：停止本工具专属worker，将该目录 `reservation_app.before.py` 还原为入口后再启动；不恢复数据库或清除通知标记，避免重复发信。说明见 `price-watch/docs/reservations.md`。

> **QQ入口自动验证token（2026-11-12，扫码待用户）**：用户明确要求免手填token，已更新桌面入口调用的 `tools/open_cloud_qq_login.ps1`，每次SSH隐藏进程在内存读取云端现有WebUI配置，调用NapCat原生token链接自动认证并跳转QQ登录页；不将token写入代码/快捷方式/日志，不关闭认证，不改服务器文件，不重启NapCat或服务。SHA256前16 `11b273fbd3feea54`。验证：PowerShell语法通过，CheckOnly页面200且现有token认证成功；实际启动桌面快捷方式后Edge自动到 `/webui/qq_login`、地址栏无token，已切到扫码登录并留页。QQ账号仍须用户原手机原网络扫码，未宣称恢复在线；启用2FA时仍需用户验证码。回滚：GitHub上一提交 `400dae5` 的同名脚本即只打开页面版本；无需线上回滚。新增代码已单独提交并推送GitHub master：`15e54be`；其他未提交改动未动。

> **QQ登录失效排查与便捷入口（2026-11-12，尚未恢复）**：11-11 22:15:10（北京时间）NapCat记录 `KickedOffLine`：“你的账号当前登录已失效，请重新登录”，22:15:11账号离线；用户明确确认没有其他设备登录。不能据此认定互踢、封号或进一步平台原因。22:39:40重连150次后转人工，每300秒自动探测仍工作，11-12 10:39:53仍失败；机器人状态 `manual_attention`。三服务active、NapCat容器连续8天运行、RestartCount=0/OOMKilled=false，6099页面正常、3001接受连接后reset；公网health200。新增本地 `tools/open_cloud_qq_login.ps1`（SHA256前16 `cb6d2eda921abc84`）及桌面 `QQ重新登录.lnk`：SSH隧道127.0.0.1:16099到云端6099，重复点击复用、端口冲突拒绝、失败弹窗；不含凭据、不自动登录/扫码/重启。验证PowerShell语法无错、两次CheckOnly均HTTP200、快捷方式目标存在、Edge实际显示WebUI登录页；首次仍需WebUI密钥，再由用户原手机原网络扫码，真实恢复未验收；探测24小时上限预计11-12 22:39后到期。观察期规则未解除，本次未改线上文件、未重启服务、未发QQ消息，未满足换号判据核实条件。回滚：移除新增快捷方式/脚本；若需关闭隧道，仅结束命令行含上述16099转发且目标ygo的专属SSH进程。使用说明已补 `docs/core/OPERATIONS.md` §6.3；本工作区无Git仓库，已将新增脚本单独同步至实际开发仓库 D:/pythons/qq-replay-bot，GitHub master提交 `400dae5` 已推送，其他未提交改动未动。

> **单卡胜率先后攻拆分（2026-11-11 17:05，已上线）**：QQ新增总体/先攻/后攻使用后胜率及胜负平、样本数；逐小局座位，未知只计总体，不足10局标样本少，Top5保持原样。用户授权部署，仅重启ygo-qq（MainPID 1717436），NapCat未动；QQ/web/collector active，8787 health=200。SHA256前16 `65f5348715e50454`（旧 `5b76161321195f90`）；7项相关测试通过，真实库灰流丽总体53.9%/672局、先攻67.4%/331局、后攻40.8%/341局，新旧总体/Top5完全一致。回滚备份 `data/config-backups/card-winrate-order-20261111/card_winrate.py`，保全后续改动后恢复、编译、无录制时重启QQ。未主动发群测试，端到端回复待用户使用验收。GitHub `0a4d99d` 已推送 master；重启后QQ状态online。详见 `docs/wrapup/WRAPUP_CARD_WINRATE_ORDER_20261111.md`。


> **预定数量条件及增删改（2026-11-11，本地已生效）**：新增“数量≥”（正整数，原预定默认1）；同店单条报价单价≤目标且库存≥数量才发邮件，不跨店求和，未知库存不触发，集换价仅展示。库存取卖家行明确 `xN`，只检查可见店铺（后页可能漏检）；原 `jhs_ui.py` 未改。界面分为新增/更新/删除/取消监控；更新按卡名+罕贵+语种+数量匹配，不同数量可并存，相同键新增报重复，不存在的键更新提示新增。删除只移除选中项，采价期间删除不会发旧通知。入口SHA256前16 `b3a89153c6cbfc67`。验证：py_compile、13项隔离测试通过；历史真实页面5店均x1，要求2张时0命中；当前3条用户预定在迁移前后目标/状态/通知标记/数量完全一致；新后台及界面已替换并实际查看。新库存条件下真实到价发信仍待验收。用量50%→54%（约4个百分点，低于用户10%上限，余量46%）。备份 `price-watch/data/reservations/before-quantity.db`、`before-identity-key.db`；回滚可停用本工具快捷方式及专属进程，保留当前库，需恢复备份时先保全新增记录，避免覆盖用户后续修改。未动云端、QQ或NapCat。说明见 `price-watch/docs/reservations.md`。

> **预定工具桌面启动复核（2026-11-11）**：用户反馈点击 `JHS-Reservations` 无反应；原验证漏测桌面入口。本轮通过实际快捷方式启动，确认窗口可见；未复现用户当时失败，不能定论其根因。已补窗口首次前置、重复点击恢复已有窗口，以及启动异常写 `data/reservations/startup-error.log` 并弹出错误提示。入口SHA256前16 `256112a28dc80ad3`。验证：py_compile通过；实际桌面入口启动后窗口存在/可见/位于前台均True；再次打开UI进程数1→1。仅关闭本轮创建的两个测试界面，修正后界面已打开；未改或重启生产/QQ/NapCat。回滚：撤销本次desktop窗口前置与入口异常处理即可，预定数据库不受影响。之前完整采价与到价邮件尚未验收的边界不变。

> **本地独立预定管理（2026-11-11）**：新增 `price-watch/reservation_app.py` 桌面界面、独立后台、MuMu 实例拉起及到价邮件；桌面及 Windows 登录自启快捷方式 `JHS-Reservations.lnk` 已安装，只读导入旧库3条预定，新数据隔离在 `price-watch/data/reservations/`。集换价或最低在售≤目标即提醒，SMTP接受后标记已通知，失败重试；复用探针 notify.env，不复制凭据。用户反馈弹窗频繁后，ADB子进程改为隐藏窗口并替换本工具后台。SHA256前16：入口 `8de735e1a51610a3`、安装脚本 `16d87f91bcefcadd`。验证：py_compile、PowerShell语法、7项隔离测试通过；Tk界面已查看；SMTP TLS认证通过但未发测试信；MuMu实例1及ADB连接恢复，**完整采价与真实到价投递尚未验收**。用量接口两次失败，无法准确核实本轮15%额度上限，保持最小范围。未改原机器人/采价文件，未动云端/QQ/NapCat。回滚：删除本工具桌面及Startup快捷方式，结束命令行含 `reservation_app.py --worker` 的专属进程；旧库未改。说明：[独立预定工具](price-watch/docs/reservations.md)。

> **2026-11-11 卡片模糊搜索已上线**：31项测试通过，唯一命中直接输出，多候选保留原命令；卡片 xxx 合并详情/使用量/流向/胜率。用户授权部署，仅重启 ygo-qq，active/health200。service LF SHA前16 d97bc2f686884d7b。

### 2026-11-16 QQ观测部署与收尾

按用户授权上线；六文件版本/验证/回滚详见[QQ观测专题末节](docs/topics/QQ_TIMING_OBSERVATION_20261115.md)，以本次已部署状态取代下方历史候选记录。当前仅确认在线/接线/单测，不冒充自然指令完整时间线验收。

### 2026-11-16 QQ接收至回复时间线（本地候选）

范围、版本、验证、已知缺口与回滚见[QQ观测专题末节](docs/topics/QQ_TIMING_OBSERVATION_20261115.md)。仅本地实现，无真实时间线样本，不应混同线上网页分析脚本已部署状态。

### 2026-11-16 耗时分析脚本部署

用户已授权，仅分析脚本及watcher加载。完整生产SHA、测试、状态接续、证据与回滚见[专题部署验收](docs/topics/WEB_PERF_PHASES_20261114.md)。下方本地未部署记录为历史阶段；性能候选仍暂停。

### 2026-11-16 耗时分析增强（本地候选）

实现/验证/版本/回滚详见[观测专题末节](docs/topics/WEB_PERF_PHASES_20261114.md)。报告不能解释的32.824秒继续保留为证据缺口，不能把脚本完成或观察2–3天当作性能修改验收。无生产变更。

### 2026-11-16 网页单次查询身份复用（本地完成，未部署）

本轮只处理录像页候选接口的重复身份读取；一次资格获取没有重复，不改SQL/锁/线程/频率。基线与候选同快照完整输出一致，重复14919→0；首次/再次完整计算、CPU与RSS、旧测试失败对照、SHA和可审阅四文件补丁详见顶部摘要及性能专题末节。证据和回滚清单位于 `D:/pythons/qq-replay-bot/workflow-results/request-reuse-20261116/REVIEW.md`。没有生产代码写入或服务重启。query_core同键报忙策略只读核对，不纳入本轮修改。

收尾用量10%（周2%），用户新上限起点5%→停止线35%，约使用新授权额度5个百分点；整数读数不是精确任务计费。

### 2026-11-16 观测样本覆盖复核（只读）

结论：网页数据足够启动定点排查；QQ新阶段尚未部署、没有阶段样本。当前尚缺慢命令后台全链路、录像新版本代表查询及同参冷热对照，不能称全面定位或提速验收。来源为生产w7报告、watch-state与近24h QQ诊断计数；本轮未发业务查询或操作服务。

### 2026-11-15 QQ命令分阶段耗时观测（本地候选）

实现、测试、版本清单和回滚见[专题](docs/topics/QQ_TIMING_OBSERVATION_20261115.md)。仅本地修改，本轮未操作生产；不要将前台回执或单测通过当作真实后台完整耗时验收。

### 2026-11-14 单卡胜率饼图人数Top5部署与收尾

用户已明确授权，部署记录、验证边界、版本及回滚以[收尾文档](docs/wrapup/WRAPUP_CARD_WINRATE_POPULAR_20261114.md)为准。下方未上线条目保留为历史。

### 2026-11-14 单卡胜率：前百饼图人数最多5个具体卡组（待上线）

- 源码：`D:/pythons/qq-replay-bot/bot/card_winrate.py`；新增 `popular_matchups`，QQ展示占比/人数/胜率/胜负平/样本数，旧matchups与order不改。查询API共用collect会附带新字段，未修改安卓源码。复用既有matchups聚合与事实/对手，不写业务数据库，无新依赖/表。每次结果缓存未命中时额外读取一次population，生产耗时尚未实测。
- 验证：`py -3.14 -m py_compile bot/card_winrate.py tests/test_card_winrate.py tests/test_query_extensions.py`；`PYTHONPATH=.;tests py -3.14 -m unittest tests.test_card_winrate tests.test_query_extensions` 17项通过；git diff --check通过。覆盖人数排序/同数按卡组名、具体混轴不合并、未识别分母、低样本/0样本、平局、未使用/未知结果/榜外/不唯一对手排除、原先后攻/总体兼容。扩大检查的旧test_card_statistics在生产原文件与候选下均10失败1错误，日志及比较JSON保留，未改旧断言掩盖失败。
- 基线：线上card_winrate.py原始SHA前16 `3ece18f8af9f69a1`，与改前本地LF归一一致；候选原始SHA前16 `5907baf4e972a8f6`，完整raw/LF摘要与可审阅源码在 `D:/pythons/qq-replay-bot/workflow-results/card-winrate-popular-20261114/`。仓库其他未提交改动未动，未提交推送。
- 上线待用户明确授权：本轮仅线上只读sha/服务/资源检查，ygo-qq active；未写生产代码、未重启服务/NapCat、未发送QQ测试消息。部署前重新diff线上最新文件、备份，仅部署card_winrate.py，经授权重启ygo-qq并检查健康/在线及实际查询。生产实际回复、Python3.12验证及新增人口读取成本待上线阶段验证。
- 回滚：当前线上无需回滚；本地保留改前 `card_winrate.online.py`，LF归一一致。若上线，先保全后续修改，再恢复部署当时实际备份并经授权重启ygo-qq；不恢复数据库、不重启NapCat。

### 2026-11-14 两项P2部署与收尾

用户已授权部署、重启、上传与收尾。部署、验证、原始/LF SHA及回滚见[收尾](docs/wrapup/WRAPUP_SIDE_CARD_RESOURCES_20261114.md)，证据见workflow-results/side-card-fix-20261114/deployment.txt。下方“未部署”条目保留为历史阶段记录。

### 2026-11-14 Side 缓存连接与查卡跨用户阻塞修复（本地完成，未部署）

- 背景：修复 `BOT_FREEZE_TODO_20261110.md` §11 两项已复现 P2；不扩展为既有卡死根因结论。
- 代码：`D:/pythons/qq-replay-bot/bot/side_cache.py` 使用 `closing(connection)` 外层、事务上下文内层，提交/回滚后关闭；初始化异常也显式关闭。`bot/card_search.py` 将用户会话串行、同搜索合并、同卡发售刷新合并的锁按键隔离，持有者/等待者引用计数归零移除；共享状态锁只保护短操作，搜索/重试/发售请求/图片下载均不持共享状态锁。仍按原缓存时效和容量，无新增依赖、表或策略参数。
- 版本：线上原始 SHA 前16 side_cache `105874e5772c9748`、card_search `5217520b0d5e76e8`，与改前本地LF归一一致；候选原始分别 `7b835acf0eadd46f`、`f8a6934e0b450414`。完整原始/LF SHA 与基线副本见 `workflow-results/side-card-fix-20261114/`。
- 验证：`py -3.14 -m py_compile bot/card_search.py bot/side_cache.py tests/test_side_card_resources.py` 通过；`git diff --check -- bot/card_search.py bot/side_cache.py tests/test_side_card_resources.py` 通过。新增12项 `test_side_card_resources` 在 Windows Python3.14 / 服务器 Python3.12.3 均通过，服务器仅从 `/tmp/ygobot-side-card-fix-20261114/bot` 加载候选，其他依赖来自 `/opt/ygobot`，使用临时数据库/受事件控制的fetch，无真实外网查卡或QQ消息。覆盖GC关闭下重复20次读取/计数后连接全关闭、事务失败回滚、初始化/JSON异常、并发提交不覆盖；A网络等待期间B候选/翻页/独立搜索可返回、图片/发售等待隔离、同用户purpose与候选串行、同请求合并和锁释放。
- 既有回归边界：初跑41项3失败；其中图片测试依赖真实下载路径，控制 `_card_image_blob` 返回空字节及本地卡库空夹具后，对照线上基线/候选各30项均28通过，同2失败（离线提示旧断言、异步首条回复旧断言）。不是全量回归通过；未改旧测试掩盖失败。
- 影响/限制：待部署代码涉及QQ查卡与Side缓存调用者；未改安卓、取源/算法/统计口径、线上文件/配置/数据，未重启任何服务。未提交推送，不夹带仓库其他工作。实际QQ收发及长期资源表现待上线后验收。
- 回滚：本地可用本轮证据目录的 `side_cache.online.py` / `card_search.online.py` 恢复本轮两文件（先保全后续修改）；线上当前无需回滚。将来部署必须重新diff最新生产、逐文件备份；回滚只恢复部署时实际备份并经授权重启受影响服务，不恢复数据库、不重启NapCat。

### 2026-11-13 12:40 docs 按分类物理分层（维护者允许移动后执行）

**背景**：先按「只增不删」做成导航页方案，维护者随后明确**允许移动**，于是按 `WORKSPACE_CLEANUP_PLAN_20261109.md` 批次 4 真正落地目录分层。

**结构与数量**
| 目录 | 份数 | 内容 |
|---|---|---|
| `docs/` | 1 | `INDEX.md`（总导航） |
| `docs/core` | 11 + README | 结论与规则：架构/运维/部署/功能/问题/冻结/口径/网页清单/观察期/导读/教训 |
| `docs/topics` | 20 + README | 现行专题：接口/录像/Side/卡图/卡号身份/性能观测/容量/带宽/待办 |
| `docs/wrapup` | 23 + README | 历史收尾（含 `WRAPUP_LEDGER` 台账） |
| `docs/incident` | 1 + README | 事故复盘 |
| `docs/archive` | 19 + README + 1 表 | 一次性方案/部署记录/候选补丁/迁移建议；每份加归档横幅 |

**链接改写**：md 链接 262 处（其中 15 处按仓库根解析修正，含 `HISTORY_README_20261102.md` 那批一直失效的存档链接，已一并修好）、非 md 链接（zip/txt/json/jpg/py）16 处、`docs/xxx.md` 散文路径 265 处。落地时补了一轮「源文件下移、目标未动」的定向修复（22 处），否则 `../PROJECT_HANDOFF.md`、`INDEX.md` 这类会集体断链。

**验证**
- 76 份 md 与搬移前 tar 比对：**文件名集合全等，无缺失无新增**；总行数 +42 全部来自 19 份归档横幅（2 行/份）与 INDEX 重写；
- 53 份仅链接字符串变化、**23 份逐字节未变**；
- 全库相对链接 372 个，失效 **1**：`PROJECT_HANDOFF.md` 第 789 行指向 `docs/RANK_SCOPE_200_20261107.md`，该文件本地从未存在（2026-11-07 条目遗留，未改历史正文）；
- 目录计数与各 README 声明一致（11/20/23/1/19）。

**回滚**：`archive/docs-pre-move-20261113b.tar.gz` 覆盖 `docs/` + 3 个根文件 + `tools/healthcheck.py`；搬移映射见 `_tmp/docs-move-manifest-20261113b.tsv`（old_rel / new_rel / sha 前后）。

**影响面**：纯文档 + 1 个提示字符串。未改 `.js`/`.html`/`.json`，未动 `/opt/ygobot`，未重启任何服务，未触碰 `bot/`。Git 仓库未提交（本工作区不是 git 仓库）。

### 2026-11-13 12:25 文档分类导航（仅文档，先按「只增不删」做的版本）

**背景**：`docs/` 已从 58 份长到 75 份平铺，`WORKSPACE_CLEANUP_PLAN_20261109.md` 批次 4 的原方案是「物理分层 + 批量重写链接（预计 150–200 处）」。本轮执行时维护者明确约束：**只增加和修改，不删除**。移动会让旧路径消失、并让 200+ 处相对链接同时失效，因此改为**导航层分类**。

**产出**
- 新增五份分类导航页（正文不复制，仅索引 + 一句话结论 + 状态）：
  `docs/core/README.md`（11 份：架构/运维/部署/功能/问题/冻结/口径/网页清单/观察期/导读/教训）、
  `docs/topics/README.md`（20 份现行专题）、`docs/wrapup/README.md`（23 份收尾 + 写收尾的规矩）、
  `docs/incident/README.md`（1 份事故复盘）、`docs/archive/README.md`（19 份 + 1 表，注明每份的「现在的替代品」）；
- 重写 `docs/INDEX.md`：从 7 节混合清单改为「一分钟入口 → 五类导航 → 必读顺序 → 环境速查 → 外部入口 → 维护约定 → 目录约定」；
- `readme.md`、`AGENTS.md` §1、`docs/core/INTRODUCTION.md` §13.1/§13.2 各加一行入口，并把 13.2 里已失效的「INDEX 第 3 节」改为指向 `topics/` 与 `wrapup/`。

**验证**
- 75/75 份文档被导航页链接覆盖（0 遗漏）；6 个导航页共 85 个有效链接、**失效 0**；
- 还原核对：备份内 75 份 md 与当前 `docs/*.md` **sha256 全等**，`PROJECT_HANDOFF.md`/`readme.md`/`AGENTS.md`/`tools/healthcheck.py` 当时未变；
- 未删除任何用户文档：本轮生成的 50 份副本移入 `_tmp/docs-restructure-copies-20261113/` 保留，未清理。

**回滚**：文档改动均为新增或改写索引；如需完全回到 12:10 之前，解包 `archive/docs-restructure-backup-20261113.tar.gz` 覆盖 `docs/`、`readme.md`、`AGENTS.md`。

**影响面**：纯文档。未改 `.py`/`.js`/`.html`/`.json`，未动 `/opt/ygobot`，未重启任何服务，未触碰 `bot/`（线上逐字节对应）。

**未做**：`PROJECT_HANDOFF.md` 分卷（4,599 行）—— 需要把正文从主文件移出，属「删除原文」范畴，按维护者约束搁置；如后续允许，再按 `docs/handoff/2026-11.md` + `history_pre_20261102.md` 两卷执行。

### 2026-11-11 卡片查询收尾

版本、验证、影响与回滚见 [收尾文档](docs/wrapup/WRAPUP_CARD_PROFILE_20261111.md)。


> **待办增补（2026-11-11，仅文档）**：按维护者要求，将线上基准测试确认的两处P2写入 `docs/topics/BOT_FREEZE_TODO_20261110.md` §11：Side缓存连接未显式关闭（线上SHA前16 `105874e5772c9748`）、查卡网络等待持共享锁导致跨用户阻塞（`e503e0a7e14dd109`）。已注明服务器隔离复现证据、影响边界、修复方向及验收条件，均待修复，未认定为既有卡死根因。验证：章节、报告链接及两个版本摘要核对；未改业务代码、未部署或重启。回滚：删除本次文档增补即可。

> **线上基准测试（2026-11-11，只读检查，未修未部署）**：以 `/opt/ygobot` 实际文件/API为准，确认两处P2：`side_cache.py` SQLite连接未显式close、依赖GC（SHA前16 `105874e5772c9748`）；`card_search.py` 网络请求持全局锁导致跨用户候选检查阻塞（`e503e0a7e14dd109`）。均在服务器Python3.12用临时数据/受控fetch复现，无真实QQ发送。七个HTML入口200、前百100/100；录像/矩阵冷查503后预热200；无凭据后台403、无效公开token/公网后台路径404。WAL约1.49GiB，不能据短采样判根因。未重启、未改业务数据/代码、未提交推送，回滚无需业务操作。开始额度11%→收尾前15%（约4个百分点，低于本轮15%上限）。报告与限制：[线上基准测试报告](workflow-results/bug-audit-20261111/REPORT.md)。本地旧用例失败不作为线上bug数。

> **集换社小程序查价探测（2026-11-11，按用户要求停止）**：目标卡「决斗者之力」；本机微信 4.2.0.13、WMPF 目录 26073，使用 evi0s/WMPFDebugger 自动识别偏移成功，Frida 临时 hook 附加成功，本机桥接曾收到一次 miniapp 连接；未读取商品价格、未验证查询响应、未预定/下单。用户表示「暂时打不开，算了」后立即停止 Python 注入进程和 Node 桥接，确认 127.0.0.1:9421 / :62000 无监听；未重启微信、未接触生产服务或 QQ 链路。临时源码/隔离依赖在 `.tmp-ops/jihuanshe-probe-20261111/`，不提交；兼容性结果 SHA256 前16 `4ab0fae7def48918`。验证：Python AST 语法及 `node --check` 通过。回滚：临时进程已停止，未部署业务代码。用量接口两次失败，无法核实额度百分比；后续需用户重新发起才继续。

> **单卡流向改 1500px 两张图（2026-11-11 11:12，已上线）**：10:56 的 720px 分页（9 张）不符合预期，维护者要「1–2 张、足够大和清晰」。改为 PIL 画 **两张 1500px 宽**：第 1 张 = ≥3 人卡组条形图（每卡组一段，主卡/换入/合计三条，条内人数），第 2 张 = ≤2 人卡组全量明细表（三列，`3张×2人 /2`）；≤2 人为空时只发 1 张。`card_flow.py 94ea0070 → bf1c9391`、`service.py c8f6fa70 → b1df3026`；备份 `data/backup/flow-2big-20261111/`；11:12 只重启 `ygo-qq`（active、NapCat 已连接、health=200）。线上实测 `决斗者之力`：2 张（1500×2004 / 1500×2074），文本「共 2 张…」。`collect_flow` 未改。GitHub `09661ae`。回滚：`cp -a` 备份两文件 + 重启 `ygo-qq`。

### 2026-11-11 单卡流向窄版分页（已部署）

- **变更**：只改 `card_flow.render_flow` 的图片排版及 `service._card_flow_reply` 多图回复；每张图限宽720，大字、按内容分页，卡组名独立放置并按实际字宽换行；条形主卡/换入/合计纵排，不重复左右长名称；小卡组按三列展示全部投入档位和各自分母。`collect_flow` AST 完全不变，不调整取源/推断/分类/排序/统计口径。≥3人卡组中的每栏直接展示本栏实际分母及分布，包括本栏换入证据不足3人的情况，不再用空条隐藏。
- **验证**：两文件 `py_compile` 通过；`verify.py` 用已有生产 payload 验证决斗者之力41个卡组、圣枪10个卡组：分别9张/3张，PNG合计777453/217228字节；全部图宽720、高≤900；payload 渲染前后不变、采集函数 AST不变；实际回复方法注入渲染结果验证两张 base64 图片和分页文案；已查看360px缩略图及明细页。离线产物不能代替QQ客户端实际缩略图验收。
- **候选 SHA256（本地原始字节，部署比较应LF归一化）**：`card_flow.py 94ea0070d9081f36…`；`service.py c8f6fa7010c964e4…`。补丁 `workflow-results/flow-chat-20261111/flow-chat.patch`，构建/验证脚本 `.tmp-ops/flow-chat-20261111/{edit.py,verify.py}`；实际源码在该目录 `candidate/bot/`，根目录 `bot/card_flow.py` 仍是旧副本，切勿用它部署。
- **部署（已完成 10:56）**：先核对生产最新两文件（`card_flow.py 1202e600`、`service.py ee61b5f6`）与候选基线差异，确认候选只替换 `render_flow`/`_card_flow_reply`、`collect_flow` 逐字节一致；`active_observations=0` 时备份 `data/backup/flow-chat-20261111/` → scp → `chown ygo:ygo` → `py_compile` → 只重启 `ygo-qq`（未动 NapCat）→ 8787/8788 health=200、日志无 Traceback；线上 SHA `card_flow 94ea0070d9081f36…`、`service c8f6fa7010c964e4…` 与候选一致；实际调用 `_card_flow_reply` 得到 9 张图与「共 9 张…」文案，实抓页面与 preview-01/04 一致。GitHub `d03fef2`。回滚用上述备份两文件 + 重启 `ygo-qq`。
- **回滚**：本轮没有线上改动；实际部署时将本轮生产备份两文件恢复并重启`ygo-qq`。不要拿根目录旧文件或GitHub基线代替生产备份。

> **使用量 / 单卡流向 口径收尾（2026-11-11 10:35，全部已上线）**：三条入口（QQ `使用量`、QQ `单卡流向`、网页按人）统一为「每人最近一场**有确证首局**比赛的第 1 局」；备牌用「第 2/3 局相对首局的净换入」作证据（录像没有备牌表，且**只有录像、没有卡表上传**）；**没有局次信息的录像全局忽略**（`eligible_views` 过滤 892/13,860 = 6.4%）。`单卡流向` 定稿为**一张图**：上半三栏条形（只有 ≥3 人的卡组，条内=玩家数，左右都标完整卡组名，栏标题写「总数 · 图内 N 人」），下半全量列出 ≤2 人卡组的三档人数（不省略、不截断）；字号整体放大（轴 9pt、明细 9pt），图幅 1727×1449（决斗者之力）。文件：`top100 c1ddf246`、`statistics_population ef96f12d`、`card_usage_pie 4422f243`、`card_flow 1ef2bb4d`、`service ee61b5f6`；备份 11 个目录见文档；09:33 重启 `ygo-web`+`ygo-qq`，09:47/09:52/10:05/10:20/10:25/10:35 再重启 `ygo-qq`，health=200。GitHub `0939594`。收尾文档：[`docs/wrapup/WRAPUP_CARD_USAGE_GAME1_20261111.md`](docs/wrapup/WRAPUP_CARD_USAGE_GAME1_20261111.md)。


> **单卡流向 拆成主卡/Side/合计（2026-11-11 09:47，已上线，只重启 `ygo-qq`）**：原来单栏 `main+side`（side 恒 0）改成同一张图三栏：主卡（确证首局）/ 备牌（换入证据）/ 合计，每栏按卡组大类横向堆叠（1/2/3 张及以上），只显示合计有人带的大类。实测 `单卡流向 古遗物-圣枪`：主卡 1 人 / 备牌换入 10 人 / 合计 11 人，显示 11 类（共 54 类）。`card_flow.py a6f87aed`、`service.py 4838ef0d`；备份 `data/backup/flow-side-20261111/`；09:47 重启 `ygo-qq`、8788 health=200；回滚 `cp -a` 两文件 + 重启。文档 §11（同下）。

> **没有局次信息的录像全局忽略（2026-11-11 09:34，已上线，重启 `ygo-web`+`ygo-qq`）**：维护者要求「没有首局的录像直接忽略，不管在哪个统计里」。`top100.eligible_views` 统一丢弃 `observed_game_no` 缺失的视角（线上 **892/13,860 = 6.4%**），`statistics_population.latest_views` 只保留有确证首局的场次并取最近一场；`card_flow`/`card_usage_pie` 分母同步。效果：`使用量` 不再有「未知」桶；原先 3 个未知（ZreaKenny/米宝躺平ing/闲人123）改用更早的有效场次；`米宝躺平ing` 被误算成「主卡 2 张圣枪」的那场 `upload-job:` 无局次录像已被忽略。实测：圣枪 主卡 1 张（1 人）/ 备牌换入 **19 张（≥10 人）** / 总 20 张；灰流丽 主卡 198 张 / 换入 0；网页小局指标 12,474 → **11,675**（带卡 544 → 490）。部署：`top100.py c1ddf246`、`statistics_population.py ef96f12d`、`card_flow.py 6a194a13`、`card_usage_pie.py 4422f243`、`service.py d9d93632`；备份 `data/backup/no-gameinfo-20261111/`；09:33 restart web、09:33:55 restart qq，三服务 active、8787/8788 health=200。回滚：五个文件 `cp -a` 回去 + 重启 `ygo-web`、`ygo-qq`。文档见 `docs/wrapup/WRAPUP_CARD_USAGE_GAME1_20261111.md` §10、`docs/core/DECK_BUILD_SIDE.md` §1、`docs/core/KNOWN_ISSUES.md` P3。

> **「使用量」与「单卡流向」口径不一致（2026-11-11 08:30，已上线）**：`使用量 古遗物-圣枪` 报 8 人主卡 16 张，`单卡流向` 报 2/100。根因：`card_usage_pie._latest_builds` 按 `replays.recorded_at` 取「最近一局」，通常落到 BO3 第 2/3 局的换备构筑（`stat_build_cards` 只有 `main`/`extra`，换备后的牌进 `main`），把 Side 换入算成主卡、换出直接抹掉；`card_flow` 走 `population`/`latest_views`（优先 `game_no=1`），与网页、换备、构筑一致。11-02 生产快照实测：同卡 A 5 人 / B 1 人；6 个「有卡」的人 A 全部取到 `game=2/3`、B 全部取 `game=1`（同一 session）。改法：`card_usage_pie.collect()` 改用 `population()`（净 −18/+22 行）。部署：备份 `data/backup/card-usage-game1-20261111/card_usage_pie.py.20261111-0832`，`sha256 296582dfa6351df7 → 481c9e3079241053`，`py_compile` 通过，08:30:29 只重启 `ygo-qq`（`active`，NapCat 已连接，无 Traceback），8787/8788 health=200。生产只读复核：圣枪 使用量 2 人/3 张 ↔ 单卡流向 2/100、灰流丽 99/198 ↔ 99/100、增殖的G 100/100 ↔ 100/100，三条全部一致。网页核对（同一张卡、前100、主卡）：卡片表「投入人数」/ 卡片详情「投入分布·按人」/ 投资页 `confirmed=2`、`bins 0:98・1:1・2:1`、`unknown=0`，与 QQ 完全一致（这三处本来就走 `latest_views`，不需要改）；卡片详情「小局指标」是另一种单位，`544/12474` 局（4.36%，含换备局 game2 237・game3 174、涉及 34 个玩家的某些局），页头已写明“每人一次 / 胜率按真实小局，两种分母分别展示”。耗时：`使用量` 与 `单卡流向` 相当（实测 28–33s / 29s，其中约 19s 是 `resolve_card` 的卡名全表 normalize 扫描，属两条命令的既有开销，非本次引入）。回滚：`cp -a` 备份回 `bot/card_usage_pie.py` 并重启 `ygo-qq`。GitHub `e4ea73f`（`04a5fae..e4ea73f`：`e429a1b` 代码修复、`6d4fea6` 文档标注、`c867029` 备牌文案、`7cd189d` 备牌换入证据、`aec85d7` 数据来源说明、`fc50faa` 主卡未知、`669495e` 全局忽略无局次录像、`e4ea73f` 单卡流向三栏；含 `bot/card_usage_pie.py`、`bot/service.py`、`bot/card_flow.py`、`bot/top100.py`、`bot/statistics_population.py`、`docs/core/DECK_BUILD_SIDE.md`、`docs/core/FEATURES.md`、新文档 `docs/wrapup/WRAPUP_CARD_USAGE_GAME1_20261111.md`、`docs/INDEX.md`；`docs/core/KNOWN_ISSUES.md`、`docs/core/ARCHITECTURE.md`、`docs/core/INTRODUCTION.md` 只在工作区）；备牌口径已治本（09:14 / 09:26）：录像卡表块无 side 数组，改按「换入证据」——每人最近一场第 2/3 局相对第 1 局的净增；`使用量` 现输出「主卡（仅确证首局）/ 备牌换入 ≥N 人 / 总投入（下界）」，圣枪实测 主卡 1 张（97 人确证首局）、换入 17 张（≥9 人）、未知 3 人（`upload-job:` 会话无局次：ZreaKenny、米宝躺平ing、闲人123，主卡与备牌都记未知）；`service.py 03f95cf8`、`card_usage_pie.py 07ed8efd`，备份 `data/backup/card-usage-sideevidence-20261111/`、`card-usage-mainunknown-20261111/`，09:26:52 重启 `ygo-qq`（active、NapCat 已连接、health=200），线上文本与饼图已确认。**数据来源只有录像**：客户端只上传 `.yrp`，系统没有卡表/YDK/构筑上传接口（小世界 YDK 只在浏览器内算），已写进 `docs/core/DECK_BUILD_SIDE.md` §0、`docs/core/ARCHITECTURE.md`、`docs/core/INTRODUCTION.md`、`docs/core/KNOWN_ISSUES.md`、本条目。

> **卡图串卡（2026-11-10 21:55，已上线）**：QQ 构筑图 Side 的 `99522650 沉默斗者` 又显示「永恒混沌」——这次是**普通卡映射到先行图号**（99522650→100268010）后，旧缩略图调度仍去 momobako 取 `100268010.jpg!thumb2`（200 但是另一张卡），并按候选号覆盖了正确缩略图。已修：≥1e8 的候选/映射号不再走 momobako（`ensure_full` super-pre 优先），`page_urls` 同改；`100268010.webp`/`99522650.webp` 已用正确原图重缩。详见 [`docs/topics/CARD_IMAGE_SUPERPRE_20261109.md`](docs/topics/CARD_IMAGE_SUPERPRE_20261109.md) §八。

> **新对话从这里继续（2026-11-10 16:35）**：本对话上下文已很长，维护者要开新对话；现状与下一步如下，细节在下方各条目与文档。
> **线上状态**（11-11 08:06 更新）：web / qq / collector / replay-api 全部 active，8787/8788 health=200；`ygo-web` MainPID **1515728**（11-10 21:55:15 起未再重启）、0 Traceback；**WAL 文件 2.0GB**、`nb` 又冻结（gap 86–93MB），磁盘可用 **16GB**；web `sqlite` fd **5**；`data/health-watch/watch.log` 每 2 分钟正常。11-10 的改动：录像库玩家名空格/URL 编码修复（`f709ae1`/`66da415`）、nginx `/replay-api/` 独立限流 + 客户端 v1.6.2、WAL 守卫 + 停滞告警（16:07）、本机探活口径（16:30）、**WAL 僵尸读事务定位 + 重启止血（21:52，见下条）**。
> **仍在跑**：`ygobot-card-precompute-watch.service`（`--windows 0` 长期观测，含 QQ 回复时长/心跳/PSI，每日 22:3x 出窗口报告）、三个预计算 timer、`side-inference.timer`（`--min-available-mb 350`）。
> **下一步（按优先级）**：① **周末批量修网页性能**——清单 [`docs/topics/WEB_ISSUES_20261109.md`](docs/topics/WEB_ISSUES_20261109.md)（P0 访问日志加 `elapsed_ms` → P1 `pt-history`/`deck-pie` 锁豁免与缓存、`side-analysis`/`side-recent` 120s 缓存、构筑预计算加频 → P2 `recordings` 预计算、`groups`/`player-search` 限额 → P3 matrix 刷新频率）；② **QQ 卡死**——[`docs/topics/BOT_FREEZE_TODO_20261110.md`](docs/topics/BOT_FREEZE_TODO_20261110.md)（H1 内存/swap 最可疑；先用观测数据定案再改）；③ **WAL 长读事务**——**已于 21:52 定位**（`ygo-web` 里 11 个僵尸读连接，不是慢查询；py-spy 证据见下条），周末按「close 前 commit/rollback + finalize cursor」修，验收看 `sqlite` fd 是否长期 1–2 个；仍别盲改查询。
> **边界**：改线上代码/重启服务都要先取得维护者同意；`tools/server_health_watch.ps1` 必须保留 UTF-8 BOM；WAL 相关**不要**删 `-wal` 文件、不要 `VACUUM`。

> **WAL 僵尸读事务定位 + 重启止血（2026-11-10 21:52，维护者批准；只重启 `ygo-web`）**：16:44 那次「`nBackfill` 冻结在 72」到 21:50 已变形为「`nb` 推到 373435、但每轮 checkpoint 都停在某个 ~17 分钟旧快照上」，WAL 文件 6.1 小时涨到 **1540.7MB**（≈250MB/h）。`py-spy dump` 连拍两次：**8 个线程全部 idle、没有线程在执行 SQL**，而 `/proc/<pid>/fd` 挂着 **11 个 `bot.sqlite3*`**（总 16）→ 钉住 WAL 的是**没人用、也没真正关闭的读连接**（`conn.close()` 不 finalize 挂起 cursor 的典型形态），不是慢查询。21:52:46 `active_observations=0` 时只重启 `ygo-web`（1455882→**1514595**，rc=0、8787/8788=200、0 Traceback、collector/qq 未动）：sqlite fd **11→1**、`mx` 归零、gap 0–0.6MB，checkpoint 恢复。**21:55:15 另有一次不是本对话发起的 `ygo-web` restart**（同 IP 39.170.111.11 的 ssh 会话，期间两次 `sudo -u ygo python3 -` 探针不是本对话执行），WAL 文件随后在 **21:56:35 回收至 128MB**，21:56–22:03 稳定：WAL 常量 128MB、sqlite fd 1、RSS 128–138MB、health=200、`mx` 周期归零（56→876）。证据 [`workflow-results/observe-20261110/FINDINGS.md`](workflow-results/observe-20261110/FINDINGS.md) §4；py-spy 0.4.3 `/usr/local/bin/py-spy`（sha256 `a41205d4925beafd…`，删该文件即回滚）。

> **healthcheck 加「网页 DB 连接」观察 + ALERTING §E 复盘（2026-11-11 08:12，已部署，不重启任何服务）**：`tools/healthcheck.py` 新增 `read_web_db_fds()`（读 `ygo-web` 的 `cgroup.procs` + `/proc/<pid>/fd`，只读、不连库、不起 `systemctl` 子进程，失败返回 `None` 不影响告警）；`--resources` 观察行追加 `网页 DB 连接 N 个`，日报【当前状态】多一行「正常 1–2；持续上涨说明读事务没关，会把 WAL 钉大」。验证：`py_compile` 通过；dry-run `has_fd=True`、`5 个`，与 `ls -l /proc/1515728/fd | grep -c 'bot.sqlite3$'`=5 一致；日报与旧版逐行比对（数字归一化）**只多这一行**、subject 不变；08:12:33 定时器自然运行 `Result=success / ExecMainStatus=0`、state 推进、无新通知。sha `healthcheck.py b45069fe2b05fec8… → cc2aa658355b1705…`（40,727→42,164 B，root:root 644），备份 `data/config-backups/fd-observe-20261111/healthcheck.py.bak`，回滚只需 `cp -a` 回 `.bak`。同批把 04:15 守卫实测写进 [`docs/topics/ALERTING_AND_WAL_20261106.md`](docs/topics/ALERTING_AND_WAL_20261106.md) §E：**27 次 TRUNCATE 全 busy**、`walgap` 锯齿（checkpoint 追得上但 reset 从不发生）、结论是只能重启 `ygo-web`、不要自动重启。

> **隔夜复核（2026-11-11 08:06，只读）**：WAL 按预告涨到 **2.0GB**（`mx=484474 / nb=460540`，gap 86–93MB，`nb` 又被 web 读锁钉住）；本机 `walgap` 锯齿 111MB→16KB→78MB→3MB→169MB→588KB→83MB，说明 checkpoint 能追上但**每次追上都有读者，reset/truncate 从不发生**，只有重启才回到 128MB。**04:15 `wal_guard.py` 第一次真跑：27 次 TRUNCATE 全 busy**（`wal-guard.jsonl` 第二行 `busy:1|395118|391377:attempt=27`，before 1544MB → after 1557MB），印证「自动回收对 web 僵尸读者无效」；备份本身成功（`bot-2026-11-11.sqlite3.gz` 423.7MB）。**05:5x `wal_stall` P2 已触发**（quiet，随日报），告警链路可用。只读 fd 探针 22:48→01:18（149 样本）**只抓到 1 次泄漏**：23:28:53 `db 4→5`，紧邻 `/statistics/api/build` 两次 503 与 `deck-pie.png` 200（全部内网 `Python-urllib/3.12`），给周末审计一个方向但仅单样本；08:06 `db` fd=5。QQ 隔夜：缺口 5 次（全 90s）、发送超时 3 次（23:27、23:54、01:56），`ygo-qq` cgroup 只剩 **8MB**（整片 swap）。磁盘可用 **16GB**，四个服务 active、0 Traceback。详见 [`workflow-results/observe-20261110/FINDINGS.md`](workflow-results/observe-20261110/FINDINGS.md) §6。

> **本机探活口径改写（2026-11-10 16:30，仅本机文件，未动线上服务）**：`tools/server_health_watch.ps1` 的 WAL 告警从「需要压缩」改成「需要回收（不是压缩）」，正文改为最轻处置顺序（先看 `wal-guard.jsonl` → 无在录时只重启 `ygo-web` → 仍不缩才停双服务手动 `TRUNCATE`）；探针多读一行 `-shm` 头，告警证据与每 10 分钟 `probe ... walgap=` 都带上**未写回主库字节数**。验证：5.1 `Parser::ParseFile` 0 错误、`-DryRun` 实跑 `walgap=256KB`、正式 16:30 probe `walgap=7MB`；BOM 仍为 `EF BB BF`，sha256 `9ac2d9c63eadd1af…`（28,899 B）。详见 [`docs/topics/ALERTING_AND_WAL_20261106.md`](docs/topics/ALERTING_AND_WAL_20261106.md) §E。

> **WAL 守卫 + 停滞告警（2026-11-10 16:07，已上线，未重启服务）**：把"04:15 截断失败但没人知道"变成可见、可重试。
> ① 新增 `tools/wal_guard.py`（ygo:ygo 755）：无在录且 WAL >256MB 时，10 分钟窗口内反复抢 `wal_checkpoint(TRUNCATE)`（`busy_timeout=3s`、间隔 20s），结果写 `data/logs/wal-guard.jsonl`；退出码 0=成功/跳过、1=一直 busy。
> ② `tools/backup.sh` 备份后改为调用它，抢不到在 `backup.log` 留一行（不再 `|| true`）。
> ③ `tools/healthcheck.py`（root 644）在 `--resources`（每 30 秒）里多读一次 `-shm`，新增 **`wal_stall` P2 判据**：WAL >512MB 且连续 6 小时没回落 → 邮件（夜间静默、随日报），正文带"尚未写回主库 X MB"以区分"被读事务钉住"与"checkpoint 没跑"；日报的 WAL 行也带上未写回量。
> 验证：`--resources --dry-run` 输出 `WAL 128MB（未写回 2MB）`；停滞判据用伪造 2GB/7h 单测通过（消息、id=`wal_stall`、能进 `update_alerts`、回落即清）；两个 timer 手动 `start` 均 `Result=success`；`wal_guard` 以 ygo 跑 → `skip:small`、jsonl 写入成功。sha256：`healthcheck b45069fe…`、`wal_guard 32d2a583…`、`backup.sh 9a20ebc3…`；备份 `data/config-backups/wal-guard-20261110/`。
> 回滚：覆盖两个 `.bak` + 删 `wal_guard.py`，无需重启。详见 [`docs/topics/ALERTING_AND_WAL_20261106.md`](docs/topics/ALERTING_AND_WAL_20261106.md) §E。

> **WAL 4.4GB 已恢复（2026-11-10 15:47）**：11-09 16:48 后 WAL 再没回到 128MB，11-10 08:50、14:58 各报一次「WAL 过大」；15:28 达 4.2GB、盘只剩 14GB（约 2 天见底）。
> 只读取证（15:35–15:39，未 checkpoint、未重启）：`-shm` 的 `nBackfill` 恒定在 **1,092,825**、`aReadMark[1]` 与之相等，而 `mxFrame` 从 1,111,460 涨到 1,117,679 → checkpoint 每轮只推进到一个长读事务的位置；4.4GB 里只有约 **98MB** 未写回主库，其余是文件高水位。
> 持锁排查：`ygo-web` 持有两把 WAL 读锁（其中一把只有它持有）、`ygo-qq`/`ygo-collector` 各一把且全程不放；`side-inference` 只在 5 分钟批次内持有。
> 处置（用户批准）：15:42:17 只重启 `ygo-web`（1275131→1455882），15:42:39 `nBackfill` 追平，15:42:54 WAL **4,398MB→128MB**、盘回到 **19GB**，**没有用手动 TRUNCATE**；之后 WAL 恒定 134,217,728B（`journal_size_limit`），8787/8788=200、无 Traceback。
> 结论：autocheckpoint + `journal_size_limit` 没坏，是被 web 的长读事务挡住；`wal_checkpoint(TRUNCATE)` 需独占，04:15 备份那次在服务常开时本来就难成功（`|| true` 藏了失败）。下一步是定位 web 侧跨整个计算持有读事务的查询。证据 `workflow-results/wal-diag-20261110/`。

> **录像库同一人被拆成两方（2026-11-10 14:20，已修复）**：用户截图一行显示 `米宝躺平ing vs 有事进side速点 vs 米宝躺平ing`、比分 `0:0:2`、卡组三份（首份“未知”）。
> 原因：录像头/上传账本里的玩家名带**尾随空格**（`"米宝躺平ing "` 与 `"米宝躺平ing"` 被当成两个人），种子名与 `stat_views.player` 对不上，合并后出现 3 个“边”、空卡组和按 3 边计算的比分。
> 修复：`bot/replay_api.py` 统一 `strip()` 归一（种子名、证据玩家名、`_merge_players` 忽略大小写去重、`_player_deck` 按归一后名字匹配）；不改原始数据、不影响分组键。
> 验证：该场现在 `players=["米宝躺平ing","有事进side速点"]`、`decks={"米宝躺平ing":"绚岚混沌闪刀","有事进side速点":"混沌轮回虫龙"}`、`score=2:0`、winner 正确；`/match` 详情两局都在。录像库服务端 23 项测试通过。
> 部署：仅 scp `replay_api.py` 并重启 `ygo-replay-api`（8792），collector/web/qq 未动。GitHub `f709ae1`（`1abeb79..f709ae1`，含 `docs/topics/QUERY_API.md` 说明与变更记录）。客户端无需更新，重开录像库即可。
> **追加修复（14:45）**：全量复核发现同类还有 46 场，是上传账本里 URL 编码的名字（`久+远` vs `stat_views` 的 `久 远`）。`_merge_players` 现在以本场 `stat_views.player` 的原名为准，`+`/`%xx` 能解开就用原名；`unquote_plus` 已导入。24 项服务端测试通过。
> **全量审计（14:50）**：直接走 `ReplayStore.matches()` 复核 **9,710 场**——尾随空格 0、重复边 0、三方 0、比分分段不一致 0、胜者不在双方 0、卡组键不一致 0；抽查 `s:bb418a…` 与 `d:bbc159…` 的 `/match`、`match.zip`（players/decks/score/文件夹名）均正确；客户端 25 项测试通过。部署同上，GitHub `66da415`（`f709ae1..66da415`）。

> **PC 客户端 v1.6.2（2026-11-10 15:05，已打包）**：在 **v1.6.1 基础上**继续改良，不是重做——
> 保留 429/503 重试 + 每场 0.05 秒节流，新增**连接超时/断连重试**（`WinError 10060`、`URLError` 等“网络请求失败”同样重试 3 次，退避 1/2/3 秒）。
> 背景：用户 v1.6 批量下载里 1 场报 `[WinError 10060]`，1.6.1 只重试 429/503 不覆盖网络错误；现已覆盖。
> 验证：客户端 25 项单测通过（含新增“首次断连、重试成功”用例；`test_two_accounts...` 为原有时间敏感用例，重跑通过）；exe `--smoke-test` OK。
> 交付：`exports/MoeCardWatch-v1.6.2-win64.zip`（13.2MB，sha256 `481B8F1B…26C99066`），v1.6.1 包已删；服务端本轮无改动、未重启。

> **录像批量下载 429（2026-11-10 13:00，已修复）**：用户「下载全部」出现 33 场失败“请求太频繁，稍后再试”。
> 原因：nginx `/replay-api/` 复用了 `zone=api`（5r/s，burst 20），客户端逐场下载（每场 1 个 zip 请求，小文件几十毫秒）瞬时速率超过 5r/s，超出部分被 nginx 直接 429。
> 处理：① nginx 新增独立 `zone=replay`（20r/s，burst 60），`/replay-api/` 改用该 zone，`nginx -t` 通过后 reload；备份 `/root/nginx-backups/ygobot.bak-replay-rate-20261110`。② 客户端 v1.6.1：`download_match` 对 429/503 重试 3 次（0.6/1.2/1.8 秒退避），下载循环加 0.05 秒节流。
> 验证：同一令牌 50 次快速请求 `/replay-api/matches` → **200×50，4.54 秒，无 429**；客户端 24 项单测通过、exe `--smoke-test` OK。
> 交付：`exports/MoeCardWatch-v1.6.1-win64.zip`（13.2MB，sha256 `9C26C416…1335C72`），旧 v1.6 已删。collector/web/qq 未重启，只 reload nginx。
> 文档：`docs/topics/QUERY_API.md` 7.7/7.8 改为独立 `zone=replay`；GitHub `b46e256`（docs，rebase 到 `8d4bb84`）。用户旧客户端也可重试（新限流下顺序请求约 11r/s，通常不再触发）。
> 收尾文档：`docs/wrapup/WRAPUP_REPLAY_429_20261110.md`（现象/根因/nginx+客户端修复/验证/回滚/影响面；已加 `docs/INDEX.md`）；GitHub `1abeb79`。

> **决斗者之力全是 0（2026-11-09 17:15，已上线）**：前100构筑写的是先行号 `101307067`、正式号 `71599345` 一条记录都没有，而「使用量/单卡流向」按卡名解析时取**最小卡号**，正好落到空号 → 全是 0。已改为：同名多号优先取**有记录的号**，并按 `card_identity` 身份组汇总；同时首次生成 `data/card-equivalence.json`（478 组 / 1102 个卡号，同名+同效果+同卡面属性才合，其中 202 组数据分散在不同号），全站启用异画/先行号合并（网页卡片表、单卡胜率、抽牌/对阵/投资/矩阵/Side 一并统一）。决斗者之力 0 → 67/100 人带、主卡 171 张；灰流丽主卡 120 → 200 张。`card_usage_pie 296582dfa6351df7`、`card_flow 73b8c3de275b40c9`、`card_winrate 5b76161321195f90`、`tools/build_card_equivalence 95e29ab1612c7279`、`card-equivalence.json 42c519f488207553`（identity_version `42c519f4…`）；17:05 空号修复、17:11 身份合并，两次都只重启 `ygo-qq`（MainPID 1287868），8787/8788 health=200，web/collector/replay-api 未重启；备份 `data/backup/card-code-fix-20261109/`、`data/backup/card-code-identity-20261109/`。GitHub `736fec9`（代码）+ `8d4bb84`（文档）已推送 `master`（基线 `23ce102`）。详见 [`docs/topics/WRAPUP_CARD_CODE_IDENTITY_20261109.md`](docs/topics/WRAPUP_CARD_CODE_IDENTITY_20261109.md)。

> **PC 玩家查询（2026-11-09 17:10，已上线）**：按用户要求给 PC 端加「玩家查询」页（萌卡官方当月战绩）。
> 服务端 `bot/replay_api.py` 新增 `GET /replay-api/player?name=`：`arena/user`（`arena_rank`、`pt`）+ `arena/history`（type=1，两页50条）→ `bot.player_history.monthly_stats`，60 秒缓存，单次约 1–3 秒；鉴权同录像库设备令牌。
> 客户端 **v1.6**（`exports/MoeCardWatch-v1.6-win64.zip`，13.2MB）：主窗口新增「玩家查询」按钮，卡片显示 排名/分数/本月场次/胜-负-平/胜率，下列本月每场对手、结果、积分变化。
> 生产验证：`捏爆你的小旺仔` → rank 427、score 1195.0、本月 6 场 5 胜 1 负 0 平、胜率 83.33%；`s9hy_sky` → rank 10、score 1450.0、50 场 36/14/0、72.0%。
> 服务端 21 项、客户端 24 项单测通过；exe `--smoke-test` OK、`app.player_query` 已打进包。
> 只重启 `ygo-replay-api`（8792），collector/web 未动；`/opt/ygobot/bot/replay_api.py` sha `7e77d569…` 与仓库一致。提交 `23ce102`（rebase 到 `b49fe92` 后推送）。文档：`docs/topics/QUERY_API.md` §7.13；客户端 README/使用说明已更新。

> **卡图串卡（2026-11-09 11:25，已上线）**：构筑页 `#100268010 沉默斗者-沉默魔术师` 曾显示「永恒混沌」——超先行号段（≥1e8）换包后会改指别的卡，momobako 同号图返回 200 但内容是另一张卡，弹窗写死 momobako 大图所以永远回退不到正确源。已改：大图先走 `/statistics/card-image/`、≥1e8 的远端源只认 super-pre；`_schedule` 对 ≥1e8 先 super-pre；`card_image_cache` 映射只认可信值/超先行不读不写；数据侧用 super-pre 原图重写 `100268001/003/010` 的 `pics`+`card-images`+缩略图。内存零增量，当时只重启 `ygo-web`；`ygo-qq` 已在 11:31:44 本批次重启。详见 [`docs/topics/CARD_IMAGE_SUPERPRE_20261109.md`](docs/topics/CARD_IMAGE_SUPERPRE_20261109.md)。

> **QQ/网页批次上线（2026-11-09 11:31:44）**：`绑定mc`、订阅空格、`换备`、`玩家`、网页“最近5场 Side”已部署；`ygo-web` MainPID 1215409、`ygo-qq` 1215412，8787/8788 health=200，QQ `online`、无 Traceback、RSS 70→145MB（`memory.events` 全 0）；GitHub `fd08c2c`（含 `bdb5687` 代码 + 文档/帮助修正）。
> **帮助文案修正（2026-11-09 12:34:51，已上线）**：`绑定mc` 行去掉错误的“下面四条”总述（实际六条，且每行已单独说明）；`help.py 2b1ac56c`，仅重启 `ygo-qq`（MainPID 1222756），active、无 Traceback；GitHub `b2f288c`，最终收尾 `fd08c2c`。
> **换备先/后攻口径修正（2026-11-09 13:52，已上线）**：`换备` 与网页“最近5场 Side”原来用**首局座位**给整场贴先/后攻，但换入换出生效在第 2/3 局（BO3 里座位常与首局相反），于是“先攻”栏装的其实是该局后攻的备牌（亚翁第 1 组出现 `先攻 +原始生命态 尼比鲁×3`，先攻 12进/13出、后攻 12进/14出）。改为按**该换边局自己的座位**分桶，基准仍是主卡局（第 1 局）的主卡+额外；亚翁同数据变为先攻 4 局 9/9、后攻 5 局 5/5。`statistics_side_recent 6b277e7c`、`statistics_build.js bddbcdd4`、`statistics_build.html fefe6b1d`；13:52:51 重启 `ygo-web`（1238402）/`ygo-qq`（1238415），8787/8788 health=200、QQ `online`、无 Traceback；备份 `data/config-backups/side-seat-20261109/`。GitHub `339a600` + `19fab5f` + `453bd32` 已推送 `master`。详见 [`docs/wrapup/WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md`](docs/wrapup/WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md) §8。
> **换备只看对手前200（2026-11-09 14:03，已上线）**：`换备` 与网页“最近5场”**只统计对手在当前前200名内的场次**（榜单前100 + 名次快照，未核验的对手不计入），对手卡组排行与“该对手共N场”同口径。亚翁示例：当前构筑 50 场 → 23 场（网页因 quality filter 41→20），第 1 组变成 3 场 5 个 Side 局。`statistics_side_recent 14e18590`、`statistics_rank_scope 6a7163ea`、`statistics_build.js ccab448a`、`statistics_build.html 1f36f381`；14:03:02 重启 `ygo-web`（1243256）/`ygo-qq`（1243270），8787/8788 health=200、QQ `online`、无 Traceback；备份 `data/config-backups/side-top200-20261109/`。详见 [`docs/wrapup/WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md`](docs/wrapup/WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md) §9。
> **换备名次快照 14 天（2026-11-09 14:10，已上线）**：`换备` 的名次快照新鲜度 7→14 天（对齐对局窗口），`load(ttl=)` / `_stored_ranks(max_age=)` 参数化（14:22 起全站默认也是 14 天）；`rank_scope.rank_snapshot_days=14`。当前索引约 1.7 天，数字当天不变。`statistics_rank_cache e64e9f4f`、`statistics_rank_scope 2cc7f1fc`、`statistics_side_recent 6117278e`；14:10:24 重启 web 1247439 / qq 1247453。
> **单卡胜率 + 对前百卡组 Top5（2026-11-09 14:24，已上线）**：网页卡片详情新增“对前百卡组 · 使用后胜率 Top5”；QQ 新增 `单卡胜率 卡名`。口径固定为**双方当前前100、主卡实际使用、平局进分母**；每行≥10局，不足5个用5–9局补足并标“样本少”。详见下方 14:24 条与 `workflow-results/card-matchups-20261109/`。
> **名次快照默认改 14 天（2026-11-09 14:22，已上线）**：按用户要求全站统一，`statistics_rank_cache.TTL` 与 `_stored_ranks/stored_ranks` 的 `max_age` 默认都改为 14 天（矩阵/前200、dashboard 排名解析、卡组命名一并生效）；换备仍显式传 14 天。21 项测试通过；矩阵 200/200 仍 6/6 场、`complete=true`。`statistics_rank_cache 22937345`、`statistics_rank_scope a8d183de`；14:22:54 重启 web 1249947 / qq 1249964。GitHub `5dfa993`/`36217fb`。
> **换备默认口径确认（2026-11-09 14:49，已上线）**：默认就是**对手前200的“每个卡组最近5场”**（网页/QQ 同一份）；`opponent_range=None` 保留为关闭开关（14:47 曾短暂改为不过滤，14:49 已恢复）。`statistics_side_recent b7b33995`；14:49:03 重启 web 1257463 / qq 1257476。
> **单环饼图成片阈值改 ≥5%（2026-11-09 14:37，已上线）**：按用户要求，正好 5% 也单独成片（原判定严格 >5%，5/100 会并进「其他」）。线上现有 6 片，`鹰身亚马逊 5.0%` 已从「其他」拆出（其他 39→33，同批 roster 刷新另有无垢大艺术 +1）；`deck_pie 14546d2f`、`statistics_portal.html 3a463727`；14:34:06 重启 `ygo-web`（1253405），health 200；GitHub `5026d0e`。详见下方 14:37 条。
> **饼图超先行卡图（2026-11-09 14:50，已上线）**：新拆出的「鹰身亚马逊」扇区是灰的——该卡组代表卡 101307074（≥1e8 超先行），网页饼图卡图固定走 momobako，`momobako/…/101307074.jpg` 404，只剩 22% 遮罩色。已把 `statistics_portal.html` 8 处 `cardArtUrl` 改成与 `statistics_build.js` 同规则：**≥1e8 走 `cdntx.moecube.com/ygopro-super-pre`**，普通卡仍 momobako；静态文件，无需重启。`statistics_portal.html 363648ae`；GitHub `cb7c63d`。详见下方 14:50 条。
> **卡图统一入口＝治本（2026-11-09 15:00，已上线）**：页面不再各自拼 CDN，`cardArtUrl` 只请求 `/statistics/card-image/<code>`；portal 缺本地图时 404→**302**（Location 由 `card_image_cache.full_url` 决定，≥1e8→super-pre），公开 token 代理透传该 302 且只放行 momobako/super-pre。顺带补回线上已有、仓库缺失的 `+` 编码修复（空格玩家名）。`statistics_portal.py a0ca6eb0`、`statistics_proxy.py ea3d9491`、`statistics_portal.html 87583c38`；15:00 重启 web 1260661 / collector 1260687（当时 active_observations=0），health 200；GitHub `ba4cec5`+`9961d5d`。详见下方 15:00 条。
> **QQ 饼图纯蓝扇区（2026-11-09 15:06，已修复）**：`鹰身亚马逊` 在 QQ 图里是纯蓝色块——出图时代表卡 101307074 的原图还没下载完（超先行，momobako 404），`top100_pie` 先用扇区色铺底、无图就不贴，并把纯色版写进 `latest-pie.png` 缓存。已改为**出图前有界同步补图**（3 秒 deadline），并清缓存重生成；当前 `latest-pie.png` 已带卡图。`top100_pie dfaed08e`；GitHub `9258567`。详见下方 15:06 条。

> **当前状态（2026-11-09 11:31）**：web / qq / collector 全部 active，8787/8788 health=200；`ygo-web` MainPID 1215409、`ygo-qq` 1215412（11:31:44 批次），QQ `online`、无 Traceback；GitHub 已同步 `0678c89`。
> **名次自动刷新**：`ygo-rank-refresh.timer` 每 6 小时整轮/增量补 `data/rank-scope-index.json`（2125 人），下次 00:21；`ygo-web` 另有 3 次重启（21:30 / 21:44 / 21:52）用于本次修复。
> **replay-api 21:01 重启**：`17ad811b…`，7853 场索引 6.4s；卡组名按 classification revision 实时刷新，ZIP 目录带当前卡组名。
> **分享页卡组名 22:04 已生效**：`deck_links/page_ui/share` 优先取统计库；`ygo-web` 22:01:57、`ygo-collector` 22:04:07 均已重启，public 8789 + 8787 health=200。
> **QQ 已重启生效**：`daily_card/probability`、`card_extras/commands/help`、`qq.py 04481eaf`（保密命令必须@）、`service.py 0a295348`（名单外静默、帮助过滤、先提示后处理、一次性私聊重发许可、饼图双图）。
> **当月历史 22:29 上线**：QQ 新指令「当月历史 玩家名」= 当月场次/胜率/当前分数排名 + 当月积分走势图；`ygo-qq` 22:29:36 重启（MainPID 1080568），active、无 Traceback。
> 关键版本（sha256 前 16）：deck_pie 420a547f、statistics_portal.html 3010ba01、card_series 7a09fe28、statistics_build.js fbfffba3、statistics_build.html b0fc383d、statistics_side_analysis 3dc1b41f、statistics_portal.py f99b6ba9、statistics_samples bfeb95b8、statistics_build_detail fdd769d4、statistics_dashboard c000fa48、top100 fbb9b8b7、statistics_proxy 0f9514a3、statistics_gateway 088aa4ba、top100_pie 4e28d762、statistics_pie_image 80184ce2、daily_card 4819eccf、probability b9e10434、card_extras e756f1cc、commands 2e70023b、help 04d457e1、qq 04481eaf、service 259921d5、player_history 2b2d44fd。
> **文档导航**：`readme.md` → docs/INDEX.md → 本文件顶部（最新条目）→ 核心文档（ARCHITECTURE / OPERATIONS / DEPLOY / FEATURES / KNOWN_ISSUES）。
> **阅读约定**：下面按时间倒序；只读最新 1–2 条，需要时再检索；历史条目不作为现状依据。
> **告警 v2（2026-11-08 21:55）**：服务器巡检 160 对/天 + 本机 9 条/天 → 正常每天 1 封日报；P1 才弹窗，P2 不发恢复；正文为「发生了什么/影响/需要你做什么/不处理会怎样」。详见 `docs/topics/ALERTING_AND_WAL_20261106.md` §D。
> **构筑页提示（2026-11-09 09:10）**：`build-detail` 无可用来源时改为醒目说明卡（19px 标题/14.5px 正文、深色、含 14 天保留期与质量过滤原因、可重新读取）；静态文件已换，未重启；`statistics_build.html 8decbcce`、`statistics_build.js 2ced559e`。
> **带空格玩家名（2026-11-09 09:22/09:26）**：`/stats/` 代理和 `/s/` 网关都把空格编码的 `+` 二次转成 `%2B`，带空格玩家名（如「久 远」）网页查不到、QQ 直连正常；两处 `quote` 的 safe 加 `+` 并重启 `ygo-collector`，plus/`%20` 均 200；`statistics_proxy 0f9514a3`、`statistics_gateway 088aa4ba`。
> **首尾空格 + 502 提示（2026-11-09 09:35）**：7 个玩家名带首尾空格（rank 71 `chatLDS ` 等），构筑页用未 strip 的名字查 latest/person 返回 null；已统一 strip + `TRIM` 兜底并重启 `ygo-web`；Side 分析 502 是 collector 重启瞬间，前端改为可读提示，不再显示 nginx HTML。
> **Side 当前构筑范围（2026-11-09 09:58）**：构筑页 Side 换入/换出原来混入该玩家全部卡组（久 远 83 场）；`side-analysis` 新增 `digest`/`scope`，默认按当前构筑（主卡相同）过滤，切“该玩家全部有效小局”才统计全部。
> **web 内存修复（2026-11-09 10:04，已生效）**：根因是 web 进程内每 5 分钟 `side_inference.run()` 整份加载 171 MB 的 `side-inference.json`（RSS 162→480 MB）；已删除该进程内循环，批次继续由 `side-inference.timer` 执行；另将卡片统计预计算 TTL 放宽到 1 小时、200/200 改为 45 分钟一轮。`statistics_server.py 72fb1abf`、`statistics_portal.py 3347a499`、`precompute_card_report.py df723e79`；重启后 10 分钟 RSS 73–77 MB、`memory.events high=0`。
> **绑定 MC + 订阅空格（2026-11-09 10:52，已上线）**：QQ 新指令 `绑定mc`，绑定后 `历史`/`当月历史`/`构筑`/`录像`/`换备`/`玩家` 不带名字默认查自己；`订阅 久 远` 这类带空格名字可直接写，并自动对齐真实名字（含首尾/双空格）。已随 11:31:44 批次上线。
> **换备 + 最近5场 Side（2026-11-09 11:10，已上线）**：QQ `换备 [玩家名]` = 当前构筑对手场次前 6 × 各取最近 5 场 × 先/后攻换入换出；网页构筑页 Side 默认“最近5场”，保留“全部历史”。已随 11:31:44 批次上线。
> **玩家资料（2026-11-09 11:30，已上线）**：QQ `玩家 [玩家名]` 把历史、当月历史、构筑、换备、录像合并成一条聊天记录（合并转发）；`qq.py` 转发节点支持图片，失败回退纯文字/逐段。已随 11:31:44 批次上线。
> **项目介绍文档（2026-11-09 23:50，仅文档）**：新增 `docs/core/INTRODUCTION.md`（全貌导读：四块拼图 / 数据流 / 口径 / 性能与容量 / 已知风险 / 上手路径），并在 `docs/INDEX.md`（快速入口 + 核心文档 + 必读顺序）、`readme.md`、`AGENTS.md` 三处挂入口，方便所有对话直接读到。未改代码、未动线上、未重启任何服务。
> **教训库 + 收尾台账（2026-11-13 12:15，仅文档）**：新增 `docs/core/LESSONS.md`（47 条「现象→根因→规矩→出处」，覆盖部署/口径/性能/验收/QQ/协作，附一页速查）与 `docs/wrapup/WRAPUP_LEDGER.md`（22 篇 `WRAPUP_*` 按主题归类，含一句话结论、现行状态、未完成项）；`INDEX.md`、`readme.md`、`AGENTS.md` 均已加入口。内容只从既有文档提炼，未改代码、未动线上。
> **QQ「又没反应」排查（2026-11-10 11:50，只读未改）**：不是掉线，是**进程级卡顿约 90 秒**＋2 次发送超时。`前百饼图`（11:38:41）只回了「生成中」，出图的发送 11:38:55 超时 8.8s（NapCat 无发送记录，图确实丢了）；`前百构筑` 的确认语 11:39:03 超时 8.0s（结果 11:39:43 正常送达）。心跳（60s 一次）11:41:45→11:43:33 断 109s，11:42:28–11:43:18 的消息全部堆到 11:43:34 才处理，11:43:37–44 集中回复，之后正常（回复 0.4–1.3s）。同刻 NapCat 记 `NTEvent sendMsg` 超时（11:39:13）；宿主 PSI full 35%（今日唯一 ≥20 的分钟）、available 中位 390MB/最低 180MB、swap 0.8–1.4GB、`ygo-qq` cgroup 从 8MB 涨到峰值 342MB 又被换出、`ygo-web` 中位 201MB（峰 414）、`ygo-collector` 中位 275MB（峰 473）。结论：2C2G 内存/IO 打满时 QQ 进程工作集被换出卡住；今天共 8 次 ≥90s 心跳间隔、11-09 有 6 次发送超时。未重启任何服务、未动 NapCat，处置待维护者决定。
> **已立案待办（2026-11-10 12:10，未修）**：维护者指定以「机器人偶尔卡死」为名义、在**新对话**里修；问题单见 [`docs/topics/BOT_FREEZE_TODO_20261110.md`](docs/topics/BOT_FREEZE_TODO_20261110.md)（现象/证据/根因假设/修复候选/取证命令/验收/观察期边界），`docs/INDEX.md` 已加入口。本轮仅写文档，未改代码、未动线上。

---

### 2026-11-11 08:12 healthcheck 观察行加「网页 DB 连接」+ ALERTING §E 复盘（不重启服务）

- **动机**：11-10 的结论是「WAL 被 `ygo-web` 里没人用、也没真正关闭的读连接钉住」（py-spy 8 线程全 idle、`/proc/<pid>/fd` 挂 4–11 个 `bot.sqlite3`）。这个量之前只能手工 `ls -l /proc/<pid>/fd` 看，需要进日报。
- **改动**（`tools/healthcheck.py`，root:root 644）：
  - 新增 `read_web_db_fds()`：从 `/sys/fs/cgroup/system.slice/ygo-web.service/cgroup.procs` 取 pid，数 `/proc/<pid>/fd` 里 `readlink().name == 'bot.sqlite3'` 的条目（`-wal`/`-shm` 不计）；只用 `pathlib`，不连库、不起子进程，任何 `OSError` 返回 `None`。
  - `--resources`（每 30 秒）观察行末尾追加 `，网页 DB 连接 N 个`；`web` 不在运行或读不到时不追加，不改变原有 issues 判定。
  - 日报 `build_digest`【当前状态】多一行：`· 网页 DB 连接：5 个（正常 1–2；持续上涨说明读事务没关，会把 WAL 钉大）`。
- **验证**：`python3 -m py_compile` 通过；部署后在正式路径 `--resources --dry-run` → `issues=1`（仍是 `wal_stall`）、`has_fd=True`、`fd_tail='5 个'`；与 `ls -l /proc/1515728/fd | grep -c 'bot.sqlite3$'` = 5 一致；日报渲染与旧版逐行比对（数字归一化）`residual_diff=0`、`subject` 不变、只多那 1 行；08:12:33 `ygo-health-resources.service` 自然运行 `Result=success / ExecMainStatus=0`、`data/resource-health-state.json` mtime 推进；`alert-events.jsonl` 无新增（上一条仍是 05:55 的 `wal_stall` quiet）。
- **版本/回滚**：`b45069fe2b05fec8…（40,727 B）→ cc2aa658355b1705…（42,164 B）`；备份 `data/config-backups/fd-observe-20261111/healthcheck.py.bak`（sha 与旧版一致）。回滚：`cp -a /opt/ygobot/data/config-backups/fd-observe-20261111/healthcheck.py.bak /opt/ygobot/tools/healthcheck.py`，timer 触发、无需重启。
- **踩坑**：线上该文件是 **CRLF** 且含中文，用 PowerShell `Get-Content | WriteAllText` 做换行归一化会把 UTF-8 中文读坏（首次尝试直接 `SyntaxError`）。本批改为「用 Python 按字节打补丁、锚点全 ASCII、插入文本自己带中文」，不再经过 PowerShell 往返；本地仓库副本已按线上覆盖（`tools/healthcheck.py` sha 与线上一致）。
- **文档**：`docs/topics/ALERTING_AND_WAL_20261106.md` §E 新增「2026-11-11 复盘」：04:15 守卫 27 次 TRUNCATE 全 busy（`busy:1|395118|391377:attempt=27`，before 1543.7MB → after 1556.8MB）、`walgap` 锯齿（03:50 111MB → 04:00 16KB → 06:52 169MB → 07:02 588KB → 08:02 83MB，**checkpoint 追得上但 reset 从不发生**）、`wal_stall` 05:55 首次按真实条件触发，结论是「守卫保留但别自动重启 web，人工顺序仍是先看 jsonl 再重启 web」；「未解决」改为「具体哪条路由泄漏未定死，留在周末 S1」。
- **未做**：没有改任何告警阈值、没有加自动重启、没有动 `ygo-web`/`ygo-qq`/`ygo-collector`；WAL 仍是 2.0GB 高水位（等周末修完再决定要不要重启回收）。

### 2026-11-10 21:52 WAL 僵尸读事务：py-spy 定位 + 只重启 ygo-web 止血（已批准）

- **背景**：16:44 首次判定「WAL 被 web 长读事务钉住」（`nBackfill` 冻结 72）；到 21:50 形态变了但结论同向——`mx=392127 / nb=373435`、gap 73MB，`aReadMark=[0, 392127, 373435, 387700, 387274]`，每轮 checkpoint 都停在一个约 17 分钟的旧快照上，永远等不到 `nb == mx`，WAL 文件因此从 128MB 单边涨到 **1540.7MB**（15:48→21:50 共 6.1h，≈250MB/h，盘 17GB）。
- **取证（只读，维护者已批准装 py-spy）**：
  - `py-spy 0.4.3` 从 PyPI 阿里云镜像取 wheel 手工解包，`install -m0755` 到 `/usr/local/bin/py-spy`（sha256 `a41205d4925beafd…`），未动系统 site-packages；
  - `py-spy dump --pid 1455882 --nonblocking` 连拍两次（21:52:09 / 21:52:29）：MainThread `serve_forever`、`statistics-refresh` 在 `Queue.get`、`_roster_keepwarm`/`draw-analysis` 在 `Event.wait`、4 个 `statistics-rank_*` 在线程池——**全 idle，无任何线程在跑 SQL**；
  - 同时 `/proc/1455882/fd`：**11 个 `bot.sqlite3*`**、总 fd 16；`/proc/locks` 该次是 **byte 125**（16:44 那次是 124），qq/collector 始终只有 byte 128，`aReadMark[2] == nBackfill`。
  - → 结论改写：钉住的不是慢查询，是**僵尸读连接**（`bot/statistics_portal.py` 全用 `with closing(sqlite3.connect(...))`，但 close 不保证 finalize 挂起的 cursor/未取完的结果集；6 小时积 11 个）。这也解释了 11-09 16:48→11-10 15:42 那 22.5 小时「反复钉住」。
- **处置（21:52:46，先确认 `capture-status.json` 的 `active_observations=0`）**：`systemctl restart ygo-web` 单服务，rc=0；collector/qq 未重启（PID 1260687 / 1287868 不变）。
- **结果**：MainPID 1455882→**1514595**、8787/8788=200、0 Traceback；sqlite fd **11→1**；`mx` 归零后 1367→1828，`nb` 紧跟，gap **0.2–0.6MB**，`aReadMark[3..4]=2^32-1`（已复位）。重启后约 3 分钟文件仍是 1551.5MB（`mx` 归零只代表逻辑代重启，文件大小是高水位）。
- **第二次重启（非本对话）**：21:55:15 又出现一次 `systemctl restart ygo-web`（journal `Result=success`、`NRestarts=0`，即外部 restart 而非崩溃；来源是 39.170.111.11 的 root ssh 会话，同期还有 `sudo -u ygo /usr/bin/python3 -` 探针，均非本对话命令）。之后 **21:56:35 观测到 WAL 回收至 128.0MB**；21:56–22:03 连续采样：WAL 恒 128MB、`mx` 周期归零（56→876）、gap 0–3MB、sqlite fd 1、RSS 128–138MB、health=200。两次重启都只是 `systemctl restart ygo-web`，无代码改动，回滚面为零。
- **待确认**：21:55:15 那次重启与同期 `sudo -u ygo python3 -` 探针来自哪一路（另一对话/另一台机器同一出口 IP）。若是并行对话在动同一台机器，后续改动前必须先对齐，避免互相覆盖。
- **对周末 S1 的影响**：修法从「查哪个查询挂住事务」改为「**保证每个连接在 close 前 commit/rollback 并 finalize cursor**」，重点在 `statistics_portal.py` 的 11 处 `with closing(...)` 块（211/224/260/357/669/687/697/711/740/858/1012 行）与任何返回 generator/延迟取行的路径；验收口径 = `ls -l /proc/<web pid>/fd | grep -c bot.sqlite3` 长期稳定在 1–2、`nBackfill` 能在一天内至少一次追上 `mxFrame`。
- **回滚**：py-spy 直接 `rm /usr/local/bin/py-spy`（无其它改动）；web 重启本身无代码变更，回滚面为零。

### 2026-11-10 16:30 本机探活：WAL 告警改「回收」口径，并带上未写回量（本机文件）

- **动机**：告警写「数据库 WAL 过大，需要压缩」是误称——WAL 没有压缩动作，只有 checkpoint + 自动 reset 才缩回 128MB；正文给的动作也只有「手动 TRUNCATE / busy 就重启 web」，与本轮已确认的机制（重启 `ygo-web` 37 秒自动缩、collector 不用停）不一致。
- **改动**（只动 `tools/server_health_watch.ps1`，本机计划任务 `YgoServerHealthWatch` 下一轮即生效，无需重注册、不触发服务重启）：
  - 标题/弹窗：`【需处理】数据库 WAL 过大，需要回收（不是压缩）`；正文首句说明「SQLite 要等没有读事务钉住快照时才会自动 reset」。
  - 动作顺序：① 先看 `data/logs/wal-guard.jsonl` 昨晚 ok/busy；② 确认 `active_observations=0` 后**只** `systemctl restart ygo-web`；③ 仍不缩才停 collector+web 手动 `TRUNCATE`，并注明不要删 `-wal`、不要 `VACUUM`。
  - 探针新增 `WALHDR`（`od` 只读 `-shm` 的 offset 14/16/96，共 10 字节、无锁）：告警证据段与 `probe ... walgap=` 都给出**未写回主库字节数**；页大小不在合法集合或 `nBackfill > mxFrame` 时回退 `未知`，不污染告警。
  - 磁盘告警里顺带把「先按 WAL 的步骤压缩 WAL」改成「按 WAL 告警里的步骤回收（先只重启 ygo-web 最轻）」。
- **验证**：`[Parser]::ParseFile` 0 错误（`5.1.26100.9444`）；`-DryRun` 在临时 `-DataDir` 下强制 probe（不写正式 state）→ `probe ... wal=128MB ... walgap=256KB`、`exit=0`；正式 `watch.log` 的 16:30 定时 probe 已带 `walgap=7MB`（说明计划任务确实加载了新文件）；首字节仍 `EF BB BF`（5.1 `-File` 无 BOM 会按 GBK 解析，是本项目踩过的坑）。
- **版本/回滚**：`tools/server_health_watch.ps1 9ac2d9c63eadd1af…`（28,899 B，原 27,558 B）。回滚直接 `git`/备份覆盖即可——本轮只改本机脚本，线上无对应文件；`docs/topics/ALERTING_AND_WAL_20261106.md` §E 与 `docs/core/OPERATIONS.md` §6.8 同步了用词与 `walgap` 读法。
- **未做**：线上 `healthcheck.py` 的 `wal_stall` 判据（512MB/6h）是先前的 16:07 批次，本机这条 P1（2GB）保留兜底，两者不重复告警。

### 2026-11-10 16:07 WAL 守卫 + 停滞告警（已上线，未重启任何服务）

- **背景**：15:47 那次定位确认"`journal_size_limit` 只在 reset 那一刻截断，而 reset 需要没有读事务钉住"，但 04:15 备份里的 `wal_checkpoint(TRUNCATE)` 仍用 `|| true` 静默失败，且 2GB 告警太晚（当天 2.6GB 才报）。
- **改动**（三处，均不触发重启）：
  - `tools/wal_guard.py`（新增，ygo:ygo 755）：仅当 `active_observations == 0` 且 WAL >256MB 时动手；10 分钟窗口内反复 `wal_checkpoint(TRUNCATE)`（`busy_timeout=3s`、间隔 20s），每轮结果写 `data/logs/wal-guard.jsonl`（`ts/before_mb/after_mb/result`）；退出码 0=成功或跳过、1=窗口内一直 busy。
  - `tools/backup.sh`（ygo:ygo 755）：备份 + gzip + 清理后调用 `wal_guard.py`，失败只补一行提示、不影响备份；`set -eu` 下用 `if !` 包住。
  - `tools/healthcheck.py`（root:root 644）：`--resources` 每次多读一次 `-shm` 头（offset 14 页大小、16 `mxFrame`、96 `nBackfill`，只 `open/read`，不连库不加锁）；新增 `wal_stall`：WAL >512MB 且连续 6 小时没回落 → P2 邮件，正文带"尚未写回主库 X MB"；`issue_id` 映射 + `CHECK_META` 文案（动作里写着"重启 ygo-web 会 37 秒缩回 128MB"）；日报 WAL 行加上未写回量。判据回落（<256MB）即清 `_wal`，不误报恢复。
- **验证**：`--resources --dry-run` → `{"issues": [], "observation": "可用内存 350 MB，磁盘使用 49.0%，WAL 128MB（未写回 2MB）"}`；停滞判据单测（伪造 2GB + 7h）消息为 `WAL 连续 7 小时未回落（当前 2.0GB…尚未写回主库 40MB（典型的长读事务钉住））`、`issue_id=wal_stall`、能被 `update_alerts` 置 active、降到 128MB 后 `_wal` 清除；`systemctl start ygo-health-resources.service` 与 `ygo-health-heartbeat.service` 均 `Result=success`/`ExecMainStatus=0`；`runuser -u ygo -- python3 tools/wal_guard.py` → `skip:small before=128MB`、jsonl 写入成功；`python3 -m py_compile`、`bash -n` 通过。
- **版本**：`healthcheck.py b45069fe2b05fec8…`、`wal_guard.py 32d2a5832823853b…`、`backup.sh 9a20ebc30a146eb9…`；备份与 before sha `data/config-backups/wal-guard-20261110/`。
- **回滚**：`cp -a data/config-backups/wal-guard-20261110/{healthcheck.py.bak,backup.sh.bak}` 覆盖回 `tools/`，删 `tools/wal_guard.py`；两者都是 timer/cron 触发，无需重启。
- **影响面**：`healthcheck.py` 每 30 秒多读 20 字节 `-shm`（无锁、无 DB 连接）；`wal_guard` 只在低峰且 WAL >256MB 时动作；告警新增一类 P2（只邮件、夜间静默）。
- **文档**：`docs/topics/ALERTING_AND_WAL_20261106.md` §E、`docs/core/OPERATIONS.md` §4 与 §6.8。
- **未做**：web 侧长读事务的代码定位——等 `wal-guard.jsonl` 与 `wal_stall` 跑一周再归因，避免无证据改查询。

### 2026-11-10 15:47 WAL 涨到 4.4GB：读事务钉住 checkpoint，重启 web 后自动缩回 128MB（已恢复）

- **告警**：08:50、14:58 各一次「数据库 WAL 过大，需要压缩」；15:28 `wal=4.2GB`、盘可用 14.0GB。11-09 16:48 回到 128MB 之后就没再回落，约 190–240MB/h 单边上涨（~2 天耗尽）。
- **只读取证（15:35–15:39；未 checkpoint、未重启，只读 `-shm` 头与 `/proc/locks`）**：
  - `mxFrame` 1,111,460 → 1,117,679，而 `nBackfill` **恒定 1,092,825**，且 `aReadMark[1]` 恒等于它 → checkpoint 每轮只推进到某个长读事务的位置就停。
  - 未回写主库的只有 24,854 帧 ≈ **98MB**；其余 4.2GB 是文件高水位（帧已写回，但 `nBackfill != mxFrame` 不能 reset）。
  - 持锁：`ygo-web`(1275131) 两把读锁，其中字节 124 只有它持有；`ygo-qq`(1287868)、`ygo-collector`(1260687) 各一把，跨 6 次采样不变；`side-inference`(1442252) 只在 5 分钟批次内持有。锁字节语义用 `/tmp` 对照实验在 `sqlite 3.45.1` 上校准（`shm_lock_probe.py`），不碰生产库。
- **处置（用户批准；当时 `active_observations=0`）**：15:42:17 `systemctl restart ygo-web`，MainPID 1275131→1455882，`restart rc=0`、`NRestarts=0`；collector/QQ 未动。
- **结果**：15:42:39 `nBackfill` 1,092,825→1,120,635；15:42:54 WAL **4,398MB→128MB**、`mxFrame` 归零、盘 14GB→**19GB**，**全程未执行手动 `TRUNCATE`**；15:47 `bot.sqlite3-wal` = 134,217,728B（正好 `journal_size_limit`），之后在 128MB 内循环（`mx` 几十~一千帧，`nb` 追上即 reset）。8787/8788 health=200、8 分钟内 0 条 Traceback。
- **结论**：自动链路（`wal_autocheckpoint=1000` + `journal_size_limit=128MB`）一直是好的，前提是"没有读事务钉住快照"；被挡住时它只会静默地不缩。`wal_checkpoint(TRUNCATE)` 需要独占，04:15 备份里那次在服务常开时本来就几乎不可能成功，`|| true` 把失败吞了。
- **口径限定（16:10 补）**：15:15–15:42 那次钉住是实测证实的；但 11-09 16:48 → 11-10 15:15 这 **22.5 小时没有任何一次 reset**，单次 25 分钟的读事务解释不了，只能说明"反复钉住"或"每个 checkpoint 时刻都有读者"。在装上停滞观测前，不要据此断定是某个具体接口。
- **未做/下一步**：① 定位 web 侧哪个查询/连接把读事务跨整个计算持有（11-09 16:22 matrix 预计算、`recordings`/`deck-detail` 这类 25–40s 接口都在候选）；② ~~04:15 的 TRUNCATE 改成失败可见~~ → 已由 16:15 条目落地（`wal_guard` + 停滞告警）；③ 探活 WAL>2GB 判据保留，本次正是它报出来的。
- **证据**：`workflow-results/wal-diag-20261110/`（`diag2.sh` 现场采样、`watch_nb.sh` 连采、`shm_lock_probe.py` 锁字节校准、`restart_watch.sh` 重启前后对比）。

### 2026-11-10 12:22 观察脚本扩展到 QQ 响应时长（已生效）

- 需求：把「机器人偶尔卡死」纳入持续观测（回复时长/发送超时/心跳缺口/资源现场）。
- 改动：`tools/watch_card_precompute.py d9009755` 增量解析 `qq-diagnostics.jsonl`：`message_received`/`command_start`→`reply_complete` 端到端时延、`api_response.elapsed_ms`、`command_complete.elapsed_ms`、`api_error`/`delivery_uncertain`、心跳间隔 >90 s；每样本记录 PSI io full/mem some、MemAvailable/Swap、`ygo-qq` cgroup current/peak 与 RSS。窗口报告新增「QQ 机器人（反应时长/卡顿）」一节，累计表新增 QQ 列。
- 部署：安装脚本后 12:12 重启 `ygobot-card-precompute-watch.service`（状态保留 window 2；QQ 从当前文件末尾起算，不把 12:12 前事件算进窗口）；`--windows 0` 继续跑，当前窗口 22:32 出报告。
- 初测（12:17 样本）：2 条回复 p50 **1.38 s** / p95 1.85 s，发送 568/1090 ms，无超时、无心跳缺口；PSI io full 已记录到 22% 的瞬时峰值。
- 未改任何业务代码/配置，未重启 `ygo-web`/`ygo-collector`/`ygo-qq`。
- 文档：`docs/topics/BOT_FREEZE_TODO_20261110.md` §3.1、`docs/wrapup/WRAPUP_CARD_REPORT_PRECOMPUTE_20261108.md` §8。

### 2026-11-10 11:50 QQ「又没反应」只读排查（未改线上、未重启）

- **现象**：11:43 前后群内反馈「感觉卡住了」；11:38:41 `前百饼图` 只回了「生成中，约几秒…」，图没到。
- **证据链**：
  1. 服务全部 active，8787/8788 `/health` = 200，QQ `online`、`queued=0`、`reconnect_failures=0`；11:43:37 起恢复收发，单条回复 0.4–1.3s。
  2. 11:38:55 / 11:39:03 两次 `send_group_msg` `TimeoutError`（8.8s / 8.0s，`delivery_uncertain`）：前者是饼图（NapCat 日志无对应发送，确实丢失），后者是「前百构筑请求已收到」确认语（NapCat 11:39:02 有发送记录，结果 11:39:43 送达）。
  3. NapCat 11:39:13 `Timeout: NTEvent serviceAndMethod:NodeIKernelMsgService/sendMsg`；容器 284MiB/450MiB、`OOMKilled=false`、`RestartCount=0`，即没有崩、也没重启。
  4. 心跳间隔 60s：11:41:45 → 11:43:33 断 **109s**；11:42:28–11:43:18 收到的消息在 11:43:34 一次性进入处理并集中回复 —— 进程级卡顿，不是单个指令慢。
  5. 同期资源：`/proc/pressure/io` full avg10 = 35%（今日唯一 PSI≥20 的分钟）、available 最低 180MB（中位 390）、swap 0.78–1.40GB（zram 活跃）、`ygo-qq` cgroup 8MB→342MB；`ygo-web` 中位 201MB / p90 245 / 峰 414（>`MemoryHigh=420M` 的 `high` 计数已 417）；`ygo-collector` 中位 275MB / 峰 473。
  6. `roster-precompute` 约 4 分钟一轮、`card-report-precompute` 约 15 分钟一轮，与上述峰值同段；`side-inference` 走独立 oneshot。
- **结论（待确认）**：2C2G 上内存/IO 到顶 → QQ 进程工作集被换出，WS 读与命令线程一起卡住约 90 秒；`玩家`/`构筑` 这类一次性拉起大批数据的指令触发概率最高（11:41:51 的 `玩家` 前后 cgroup 正好冲到 280MB+）。
- **次要发现**：今日 318 条 `findfont: Font family 'Noto Sans CJK JP' not found`；`/home/ygo/.cache` 不存在（matplotlib 无缓存），root 的 `fontlist-v330.json` 停在 11-02。图表里非显式 `fontproperties` 的中文可能变方框；重建缓存或渲染前 `addfont` 可消除，需重启才生效。
- **未做**：未改任何代码/配置、未重启任何服务、未动 NapCat 容器；只读日志、`/proc` 与一次性探针（`/tmp`）。
- **可选处置（待维护者决定）**：① 先观察；② 降常态占用（precompute 频率 / 侧推断时段）给 QQ 让内存；③ 重启 `ygo-qq` 释放峰值（需许可，不涉及扫码重新登录）；④ 修字体缓存（需重启生效）。
- **立案（2026-11-10 12:10）**：按维护者要求登记为待办 [`docs/topics/BOT_FREEZE_TODO_20261110.md`](docs/topics/BOT_FREEZE_TODO_20261110.md)（关键词「机器人偶尔卡死」），并在 `docs/INDEX.md` §0 快速入口与 §3 当前专题各挂一行；本轮**不修**、不动线上，留待新对话按该文件的 §5/§6 执行。

---

### 2026-11-13 12:15 教训库 + 收尾台账 `docs/core/LESSONS.md` / `docs/wrapup/WRAPUP_LEDGER.md`（仅文档，未上线）

- **背景**：`docs/` 已有 22 篇 `WRAPUP_*`（11-06 → 11-13），`INDEX.md` 只按行罗列、无结论；教训散落在各篇的 §根因/§6/§8/§10，新对话要读七八篇才能拼出「哪些坑不能重踩」。用户明确要求「所有对话都知道之前踩了什么坑」。
- **产出 1 `docs/core/LESSONS.md`（371 行，43 条）**：每条固定「现象 → 根因 → 规矩 → 出处」。分七组：部署与变更 L01–L09、数据与口径 L10–L18、性能与资源 L19–L29、验收与测试 L30–L34、QQ 链路 L35–L39、文档协作 L40–L43；开头是「最贵的十条」，末尾是「一页速查（打印版）」。
- **产出 2 `docs/wrapup/WRAPUP_LEDGER.md`（96 行）**：22 篇收尾文档按「网站与统计 / QQ 与客户端 / 采集录像 / 资源稳定性」四组登记，每条给一句话结论 + 状态（现行 / 现行（部分替代）/ 历史 / 待办）；§5 汇总 11 项未完成事项（QQ 卡死、起手首次 90 秒、card-table 长计算、WAL 来源、异地备份、HTTPS、Side 口径差异等）。
- **入口（3 处）**：`docs/INDEX.md` §0 新增「踩过的坑」行、§1 动手前提示、§2 核心文档表两行；`readme.md` 加一段；`AGENTS.md` §1 加一行（随项目上下文注入每个对话，确保「所有对话都能知道」）。
- **验证**：`WRAPUP_LEDGER.md` 33 个相对链接全部指向真实文件（脚本校验无 miss）；`LESSONS.md` 引用的 43 条对应文档名逐一比对 `docs/` 实存；所有结论、数字均来自既有文档（11-06 覆盖事故、429、卡号身份、使用量差 4 倍、RSS 480MB、matrix 59s、起手 90s 等），未新增未经证实的判断。
- **回滚**：删除两个新文件 + 撤回 `INDEX.md` / `readme.md` / `AGENTS.md` / 本文件的新增行。
- **影响面**：纯文档，不影响服务、接口、UI 与线上文件；无需重启。

---

### 2026-11-09 23:50 新增项目介绍文档 `docs/core/INTRODUCTION.md`（仅文档，未上线）

- **背景**：工作区根目录 419 个条目、`docs/` 60 份文档，此前只有 INDEX 的目录式导航，缺一篇「从定位到口径的连续导读」；新对话要通读全貌得翻 5–6 份文档。
- **产出**：`docs/core/INTRODUCTION.md`，13 节 —— 三分钟速览 / 解决什么问题 / 整体架构（文本拓扑 + 服务端口表 + 「采集与统计分进程」「单账号单房间」两个决策）/ 一条数据走完全程（含 0.2% 重放失败等已知失败点）/ 数据与统计口径（含三个最易误解点）/ QQ 能力 / 网页路由与三种链接权限 / 性能与容量 / 代码位置与部署六步 / 已知限制（P1 四条 + 资源红线）/ 三条纪律红线 / 名词表 / 文档地图与按角色上手路径。
- **入口（4 处，保证「所有对话都能读到」）**：`docs/INDEX.md` §0 快速入口首行、§1 必读顺序前置说明、§2 核心文档表首行；`readme.md` 文档入口段后一段；`AGENTS.md` §1 加一行（该文件随项目上下文注入每个对话）。
- **验证**：正文 11 处相对链接均指向 `docs/` 下真实存在的文件；内容只复述既有文档事实，未新增未验证数字；未触碰任何 `.py/.js/.html/.json`。
- **回滚**：删除 `docs/core/INTRODUCTION.md` + 撤回上述 4 处入口新增行（`git checkout -- docs/INDEX.md readme.md AGENTS.md` 亦可）。
- **影响面**：纯文档，不影响服务、接口、UI 与线上文件；无需重启。

---

### 2026-11-09 17:15 决斗者之力/使用量全是 0：同名多卡号身份合并（已上线）

- **根因**：同一张卡两个号——公开卡库 `71599345`（正式）、本地 `expansions/test-release.cdb` `101307067`（先行 `1013xxxxx`）。前100构筑的 `stat_build_cards.code` 全是先行号（10,557 行/27,304 张），正式号 0 行；`card_usage_pie.resolve_card` 同名多号取**最小卡号** → 落到空号。全库同类：131 个卡名的数据只在先行号上，另有 71 个卡名多个号都有数据（异画）。
- **改动**：① `resolve_card(data_dir, query, db=None)` 同名多号时改取有记录的号（原号有记录则不动，不影响本来正常的卡）；② 新增 `identity_codes()`，`card_usage_pie.collect` / `card_flow.collect_flow` 按身份组 `code IN (...)` 汇总；③ `card_winrate` 卡名解析带 db；④ 新增 `tools/build_card_equivalence.py`（公开卡库 + 本地 YGOPro，按 卡名+效果文字+type/atk/def/level/race/attribute 全等合并，核不上不合），生成 `data/card-equivalence.json`（478 组/1102 号）——`bot/card_identity.py` 的机制一直存在但文件从未生成，全站 `identity()` 此前都退化成单号。
- **影响（口径）**：从「单个印刷号」改为「这张卡」，约 202 张卡数字变大。决斗者之力 0 → 67/100 人带、主卡 171 张（0张33/1张7/2张16/3张44）；灰流丽主卡 120 → 200 张（30484+14271+6625 合一），前100 全部 2 张。网页卡片表合并为一行（灰流丽 `14558127`、决斗者之力 `71599345`，确认 67 人，与 QQ 一致）。
- **验证**：单测 `tests/test_card_code_resolve.py` 5 项通过（空号回落/有记录不动/无记录不动/不传 db 旧行为/按组汇总）；生产只读复核 `collect`（决斗者之力 67/100、灰流丽 100/100）、网页 overview 1,005 行无重复码；`card_identity.reference` 加载 1102 码、status `verified_same_name_effect`。
- **回滚**：删 `data/card-equivalence.json`（立即回到按单号，空号修复仍有效）；代码回滚 `data/backup/card-code-identity-20261109/` → 重启 `ygo-qq`；彻底回滚用 `data/backup/card-code-fix-20261109/`。
- **维护**：卡库更新后重跑 `/usr/bin/python3 /opt/ygobot/tools/build_card_equivalence.py`（无需重启，按 mtime 重读）；不重跑也不会再出现全 0。
- **提交**：`736fec9` 代码（`bot/card_usage_pie`、`bot/card_flow`、`bot/card_winrate`、`tools/build_card_equivalence`、`tests/test_card_code_resolve`）、`8d4bb84` 文档（`docs/topics/WRAPUP_CARD_CODE_IDENTITY_20261109.md` + `docs/INDEX.md`），已推送 `master`（基线 `23ce102`）；只提交实际部署的改动，未带 PC 工作树其它在改文件。

### 2026-11-09 16:40 网页问题清单（只读排查，未改代码）

- 排查范围：portal 全部 49 条路由的锁/缓存/计时分类 + 今日 1,105 条访问日志 + 只读探针；产出 `docs/topics/WEB_ISSUES_20261109.md`（周末批量修复输入）。
- 今日 API 281 次：`build` 66（2 失败）、`build-detail` 60（2×403 cookie 过期）、`side-analysis` 31（**12.1 s**）、`pt-history` 25（**4.95 s，6 次 503**）、`side-recent` 25（3.34 s）、`roster` 28（已预计算）、`deck-pie.png` 7（3.06 s，1 次 503）、`matrix` 6（4 次 503，部署前/非默认）、`recordings` 2（**25.9 s，2 次 503**）、`card-report` 4（自定义 15.8 s）。
- 结构性问题：① `pt-history`/`deck-pie`/`deck-naming`/`groups`/`player-search`/`matrix-cell` 不在锁豁免名单，重计算时等 8 s 后 503；② 单 refresh worker 串行；③ `web-access.jsonl` 无耗时字段、timings 只覆盖 5 类（其余接口靠手工探针）；④ 卡片预计算 39% 轮次被守卫跳过；matrix TTL 边界回落；构筑预计算每日一次、活跃玩家命中不到；⑤ 今日 `ygo-web` 启动 24 次（6 次内存触发均在 10:04 修复前 + 18 次人工部署），每次清空进程内缓存。
- 已解决对照：roster/card-report 默认/matrix 默认/build 预计算 5–45 ms；10:04 后 `memory-relief` 重启 0 次。
- 周末建议顺序：P0 访问日志加 `elapsed_ms` + 排行脚本 → P1 `pt-history`/`deck-pie` 锁豁免与缓存、`side-analysis`/`side-recent` 120 s 缓存、构筑预计算加频 → P2 `recordings` 预计算、`groups`/`player-search` 限额 → P3 matrix 刷新频率。
- 未做：任何代码/配置修改；线上未重启。
- 观察改为**长期运行**（16:35）：`watch_card_precompute.py 4576f8f7`，`--windows 0` 不设上限，可一直跑到周末；每日 22:32 左右出窗口报告，并维护跨窗口累计表 `data/observation/card-precompute-watch-cumulative.md`；当前窗口 18.1 h（skip 39%、build 73 次/7 失败）。

### 2026-11-09 16:22 卡组胜率（matrix）提速：关标注 + 默认视图预计算（已生效）

- 问题：页面默认是 **200/200**（最重组合），冷启动 14–17 s；实测 200/200 计算 **59 s**，其中 `card_series.annotate` 占 44.7 s——matrix 页面/代码完全不用 `series` 字段。
- 改动：① `bot/statistics_matrix.py` 调 `eligible_views(..., annotate_series=False)`（100/all 15.3→3.52 s，输出对拍 `equal=True`；200/200 59→8.1 s）；② `bot/statistics_portal.py` 新增 `matrix_precomputed_scope` / `_precomputed_matrix`，默认参数命中 `data/cache/matrix-200-200.json`（TTL 1800 s）；③ 预计算工具每 30 分钟追加 matrix 200/200（8.2 s / 408 KB），沿用现有 15 分钟 timer。
- 部署：`statistics_matrix.py 26de2d49→3874c6de`、`statistics_portal.py a0ca6eb0→92d2c6e6`、`precompute_card_report.py df723e79→a7f19bec`；备份 `data/config-backups/matrix-precompute-20261109/`；`ygo-web` 16:22 重启（`active_observations=0`），health=200。
- 验收：默认 matrix **44.4 / 24.9 ms** `precomputed`（sha 与文件一致，1,827 格 / 408,836 B）；100/100 与 first=first 首次 503@1 s，随后 **4.1 s / 3.6 s** 完成；web RSS 123 MB、`memory.events high=0`。
- 回滚：`config-backups/matrix-precompute-20261109/` 三个文件覆盖 → `py_compile` → 重启 `ygo-web`。
- GitHub：`b49fe92` 已推送 **master** 与 `delivery/web-perf-20261109`（4 个提交：matrix 预计算、side 移出 web、side SQLite、docs）；`ls-remote` 与本地 HEAD 一致。
- 文档：`docs/wrapup/WRAPUP_MATRIX_PRECOMPUTE_20261109.md`；后续可选：`inherit` 短 TTL 缓存、文件存活批量检查、matrix 缓存 TTL 放宽。

### 2026-11-09 14:37 单环饼图成片阈值 >5% → ≥5%（已上线）

- 用户口径：单环饼图上「正好 5%」的卡组也要单独成片；原判定是严格 `>5%`，5/100 会并进「其他」。`MIN_SLICE_PERCENT` 仍是 5.0，只把边界从「严格大于」改成「大于等于」；外环嵌套仍为 `>4%`，交集、取源、命名、卡图均未动。
- 改动：`bot/deck_pie.py` `single_ring()` 三处边界（成片、其他并入判定、其他 parts）由 `> / <=` 改为 `>= / <`，docstring 与 `note` 同步「≥5% 单独成片」；`bot/statistics_portal.html` 饼图下方提示改为「≥5% 单独成片」。
- 测试：`tests/test_deck_pie.py` 新增 2 项——`5.0%` 单独成片、`4.92%` 仍进「其他」；改后 6 项通过（同一文件里既有的 `test_primary_category_prefers_the_most_repeated_field` 在 HEAD 上也 ERROR，与本次无关）；`py_compile` 通过。
- 线上核对：`/statistics/api/roster` 的 `deck_single` 现为 6 片——无垢大艺术 23.5、混沌 14.5、三幻魔 11、盈彩月夜 7、地机水晶机巧 6、**鹰身亚马逊 5.0**，其他 33；`note` 为「≥5.0% 单独成片」。`/statistics/api/deck-pie.png` 重新生成 1600×2000 图，视觉上第 6 片与图例均已出现（本地证据 `.tmp-ops/pie-ge5-20261109/deck-pie.png`）。
- 同批数据变化：重建 roster 时 `无垢大艺术` 22.5→23.5、其他 39→33（一名玩家构筑更新，与阈值改动无关；鹰身亚马逊拆分占 5 个百分点）。
- 版本（sha256 前16）：`deck_pie 14546d2f`、`statistics_portal.html 3a463727`；基线 `deck_pie 4e1d3925`（LF 归一，原线上文件为 CRLF，原始 sha `bf484097`）、`html e707b06c`。
- 部署：备份 `data/config-backups/pie-ge5-20261109/`（before/after sha256）；`scp` → `install -o ygo -g ygo -m 644` → 服务器 `py_compile`；14:34:06 重启 `ygo-web`（MainPID 1253405），8787/8788 health=200；14:34 手动触发一次 `ygobot-roster-precompute.service` 重建缓存（文件 86,843 B）。
- 回滚：`cp -a data/config-backups/pie-ge5-20261109/{deck_pie.py,statistics_portal.html} /opt/ygobot/bot/` → `chown ygo:ygo` → `py_compile` → `systemctl restart ygo-web`（html 静态免重启）。
- 影响面：只影响单环饼图哪些卡组单独成片/并入「其他」；QQ「前百饼图」下次取图自动用新口径（图由网站生成并落盘，`ygo-qq` 未重启）。网页静态资源有 1 小时缓存，用户需 Ctrl+F5。
- 未做浏览器截图：本机 Edge 在沙箱内起不来（mojo/命名管道拒绝访问，`platform_channel.cc` Check failed），网页 SVG 未做真实浏览器验收；已用接口数据 + 服务端 PNG 核对。
- GitHub：`5026d0e` 已推 master（`deck_pie.py`、`statistics_portal.html`、`tests/test_deck_pie.py`、`docs/core/FEATURES.md`）。

---

### 2026-11-09 15:06 QQ 饼图「鹰身亚马逊」纯蓝扇区（已修复）

- 现象：QQ「前百饼图」里 5% 的鹰身亚马逊是**纯蓝色块**（同一份数据的网页已正常出卡图）。
- 原因：QQ/网页的饼图都由网站渲染。`top100_pie._paste_wedge` 先用扇区颜色铺底，再在本地有原图时贴卡图；**没有原图就保持纯色**。14:47 生成那版图时，代表卡 101307074（超先行 ≥1e8，momobako 404）的原图还没下载完（同分钟才落到 `ygopro/pics/`），于是该版被渲染成纯蓝并写入 `latest-pie.png`（按 payload 键缓存），数据不变就一直发这张。
- 修复：
  1. `bot/top100_pie.py`：`_card_file` 本地找不到原图时，先**有界同步**取一次（工作线程 + 3 秒 deadline 调 `card_image_cache.ensure_full`），拿到就贴图，超时/失败才回退后台补图——避免「首次出图纯色、之后长期缓存」。
  2. 清空 `data/cache/deck-pie/latest*` 后重新生成；当前 `latest-pie.png`（15:04，1,819,580 B）已包含鹰身卡图。
- 验证：`_card_file(100268002/100268004)` 0.0–0.46s 命中；`100268006/100268007` 3.0s 放弃（后台继续下载）；`tests/test_pie_card_art.py` 2 项通过；`/statistics/api/deck-pie.png` 冷缓存重建 2.95s；目视确认 1600×1600 分图中鹰身扇区为卡图。
- 版本（sha256 前16）：`top100_pie dfaed08e`（基线 `b1a47c2e`，LF `1a49c8b0`）；重启 `ygo-web`（15:0x 批次），`ygo-qq` 未重启（QQ 直接读网站生成的 `latest-pie.png`）。
- 回滚：`cp -a data/config-backups/pie-ge5-20261109/top100_pie.py.before-bounded bot/top100_pie.py` → `chown ygo:ygo` → `py_compile` → `systemctl restart ygo-web`。
- 影响面：只在“本地缺原图”时多等最多 3 秒；已有原图的出图速度不变；数据口径、缓存键、QQ 链路未动。
- GitHub：`9258567`。

---

### 2026-11-09 15:00 卡图统一入口（治本，已上线）

- 背景：14:50 只是把饼图 8 处取图规则补成「≥1e8 走 super-pre」，根因是**页面各自拼 CDN**：同一个 html 里有 8 份 `cardArtUrl`，服务端 `/statistics/card-image/<code>` 缺本地图时返回 404（不是 302），公开 token 页还要经过 collector 的代理。
- 改动（3 个文件）：
  1. `bot/statistics_portal.html`：8 处 `cardArtUrl()` 统一为 `/statistics/card-image/<code>`，页面不再认识 CDN；图源策略只留在服务端。
  2. `bot/statistics_portal.py`：`/statistics/card-image/<code>` 缺本地图时 404 → **302**，`Location=card_image_cache.full_url()`（≥1e8→super-pre、普通卡→momobako；后台仍异步落本地，之后走 200）；非法卡号仍 400/404。
  3. `bot/statistics_proxy.py`：`_fetch` 对 card-image 也不跟随后端 302（避免带 owner cookie 代下图片）；`route` 把 card-image 的 302 透传给浏览器，**只放行 momobako / super-pre 两个图源**（新增 `IMAGE_SOURCES` / `IMAGE_PATHS`）。同时**补回线上已有、仓库缺失的 `+` 编码修复**（`quote(..., safe='/?&=%:+')`），否则本次部署会把带空格玩家名（如「久 远」）回退成查不到。
- 验证：
  - `tests/test_web_thumb_cache.py` 新增 4 项（super-pre/普通卡 302、本地 200、代理透传、未知图源丢弃）→ **11 项通过**；`test_share_build` / `test_statistics_portal` 仍各 1 个既有失败（在 HEAD 上同样失败，与本次无关）。
  - 线上实测：`/statistics/card-image/101307074` **200 / 235,171 B**（已缓存）；冷卡号 `101307061` → **302 super-pre**、`12345678` → **302 momobako**、`0`→404、`abc`→400；`/statistics` 页面 8 处 card-image、**0 处 momobako**。
  - 重启 `ygo-web`（MainPID 1260661）与 `ygo-collector`（1260687），重启时 `active_observations=0`；三个服务 active，8787/8788 health=200，QQ `online`，collector 14:59:55 已恢复观战。
- 版本（sha256）：`statistics_portal.py a0ca6eb0…`、`statistics_proxy.py ea3d9491…`、`statistics_portal.html 87583c38…`；基线 `5cdd9ca8`（LF `8c93c156`）、`0f9514a3`（LF `cbd999eb`）、`363648ae`。
- 回滚：`cp -a data/config-backups/pie-ge5-20261109/rootfix/{statistics_portal.py,statistics_proxy.py,statistics_portal.html} bot/` → `chown ygo:ygo` → `py_compile` → `systemctl restart ygo-web ygo-collector`。
- 影响面：网页卡图（饼图/明细/旧饼图）改由服务端选源；普通卡行为不变；token 页 302 由代理透传；QQ 图与统计口径未动。静态 html 有 1 小时缓存，用户需 Ctrl+F5。
- GitHub：`ba4cec5`（统一入口 + 测试）+ `9961d5d`（补回 `+` 编码修复）。
- 备注：部署前 diff 发现线上 `statistics_proxy.py` 比仓库多 `+` 编码修复，已先并回仓库再部署，避免回退。

---

### 2026-11-09 14:50 饼图超先行代表卡改走 super-pre（灰扇区，已上线）

- 现象：14:46 用户截图，新拆出的「鹰身亚马逊 5%」扇区整块浅灰、无卡图（其他 35%、三幻魔 9% 是 roster 又刷新了一次，数据正常波动）。
- 根因：`statistics_dashboard.deck_images` 给该卡组选的代表卡是 **101307074**（超先行，≥1e8）；网页饼图 `cardArtUrl()` 固定拼 momobako `https://cdn.233.momobako.com/ygopro/pics/<code>.jpg`，而 momobako 对 ≥1e8 **404**（超先行只在 super-pre）。`<image>` 加载失败后扇区只剩 `#0a1812` 22% 遮罩 → 浅灰。QQ/服务端 PNG 走 `card_image_cache` 有 super-pre 兜底，所以同一份数据出图正常。
- 修复：`bot/statistics_portal.html` 里 8 处 `cardArtUrl()` 统一改为与 `statistics_build.js` 相同规则——`code>=100000000` → `https://cdntx.moecube.com/ygopro-super-pre/data/pics/<code>.jpg`，否则仍 momobako。没有改代表卡选择逻辑（选卡仍按构筑内投入最多），也没有改缓存。
- 验证：`101307074` 的 super-pre 图 200 / 235,171 B，momobako 404；线上 html `ygopro-super-pre` 出现 8 处；8787/8788 health=200。仍无法做浏览器截图（本机 Edge 在沙箱内起不来），需用户 Ctrl+F5 复核。
- 版本（sha256 前16）：`statistics_portal.html 363648ae`；基线 `3a463727`（即 14:37 的 ≥5% 版，已备份）。
- 部署：静态文件 `install -o ygo -g ygo`，**未重启任何服务**；备份 `data/config-backups/pie-ge5-20261109/statistics_portal.html.artfix-before`（3a463727）。
- 回滚：把 `.artfix-before` 覆盖回 `bot/statistics_portal.html` + `chown ygo:ygo`（免重启）；或 git 回退 `cb7c63d`。
- 影响面：只影响饼图/旧饼图里 ≥1e8 代表卡的取图源；普通卡仍走 momobako；QQ 图与后端数据不变。
- GitHub：`cb7c63d` 已推 master。

---

### 2026-11-09 14:24 单卡胜率 + 对前百卡组 Top5（已上线）

- 需求与口径：用户确认要“单卡胜率 + 这张卡对前百卡组最高的五个卡组及各自胜率”，方向是“打这五个卡组好用”；最终口径为**双方当前前100、主卡实际使用后、平局进分母**。对手卡组未知、对手不在当前前100、对手不唯一的对局不计入本表；每行至少 10 局，不足 5 个时用 5–9 局补足并标“样本少”。
- 网页：`/statistics/cards?code=…` 新增面板（标题、口径说明、总体使用后胜率、对手卡组/胜率/胜负平/样本/95% 区间）；固定按双方前100重算，不受上方“双方范围”下拉影响，其余筛选（卡组/先后攻/分区）仍生效。
- 后端：`card_statistics.query` 新增 `matchups_enabled`，`matchups()` 只读聚合；`card_identity.facts` 对选中集改为 `stat_card_facts f CROSS JOIN 选中集`，避免整卡事实全表回连（单卡查询从约 60s 降到约 20–46s；QQ 专用路径 3.8s 冷 / 0.17s 热）。
- QQ：新增 `单卡胜率 卡名`（命令解析、慢命令提示、统计队列、帮助）；`bot/card_winrate.py` 复用同一口径，带 30 秒双方前100人口快照与结果小缓存；输出总体使用后胜率与前五。
- 验证：`test_card_statistics` 新增 2 项、`test_card_winrate` 2 项、`test_qq_new_commands` 1 项通过；`py_compile` / `node --check` 通过；线上 `/statistics/api/card-metrics?...&matchups=1` 200（灰流丽：总体 274 局/52.2%，5 行）；headless Edge 桌面 1400 与移动 390 均无 JS 错误，截图/JSON 在 `workflow-results/card-matchups-20261109/`。
- 已知测试噪音：`test_card_statistics` 整套里的既有 `missing_source_views` 用例会受 `top100._ALIVE_CACHE` 跨测试污染，单跑通过；与本次改动无关。
- 版本（sha256 前16）：`card_statistics 2542e9ae`、`card_identity 156fab6d`、`card_winrate b0fd8278`、`statistics_portal 5cdd9ca8`、`service 27d52288`、`commands 6d794674`、`help 195a865f`、`statistics_card_metrics.html 5c7cfb6b`、`statistics_card_metrics.js 6dd91a97`；基线 `card_statistics 7554146d`、`card_identity f88cfa85`、`portal 90948229`、`service 42321cd1`、`commands b8f5b1a4`、`help 2b1ac56c`、`html b105e860`、`js 46957a3a`。
- 部署：备份 `data/config-backups/card-matchups-20261109/bot/`；`scp` + `chown ygo:ygo` + 服务器 `py_compile`；14:22:54 重启 `ygo-web`（1249947）、14:22:59 重启 `ygo-qq`（1249964），与另一会话的 14:22 名次快照部署同批；8787/8788 health=200、QQ `online`、无 Traceback；web RSS 约 133MB、qq 约 30MB。QQ 重启已获用户确认（观察期）。
- 回滚：`cp -a data/config-backups/card-matchups-20261109/bot/* /opt/ygobot/bot/`，删除 `bot/card_winrate.py`，`chown ygo:ygo`，`py_compile`，`systemctl restart ygo-web ygo-qq`。
- 影响面：新增只读接口字段、网页面板与 QQ 命令；既有卡片统计口径、排序、命名、取源不变；未改 NapCat/QQ 链路。网页冷查询仍受 600s 缓存影响，首次约 20–46s。
- 文档：`docs/topics/CARD_MATCHUPS_20261109.md`（口径/实现/验证/回滚）、`docs/core/FEATURES.md`、`docs/core/LOGIC_FREEZE.md` 已同步；证据 `workflow-results/card-matchups-20261109/`。
- GitHub：`664a7af`（代码 + 测试）+ `799268d`（冻结清单授权记录）已推送 `master`。

---

### 2026-11-09 14:49 换备默认口径确认：只看对手前 200（已上线）

- 用户确认：默认就是**对手前 200 的「每个卡组最近 5 场」**（网页与 QQ 同一份）。中途 14:47 曾按另一条指示把默认改为“不过滤”，14:49 已恢复；`query(opponent_range=None)` 保留为可选关闭开关。
- 代码：`statistics_side_recent.query` 默认 `opponent_range=OPPONENT_RANK_LIMIT`（200），docstring 写清开关；测试断言默认值=200。
- 验证：`test_statistics_side_recent` + `test_rank_scope_freshness` 共 **22 项通过**；上线后 `side-recent` 返回 `rank_scope.opponent_range=200`、页面文案“只统计对手在当前前200名内”；当前该玩家（亚翁）前 6 与“共 N 场”都按前 200 计。
- 版本：`statistics_side_recent b7b33995`；部署 2026-11-09 14:49:03，重启 `ygo-web`（1257463）/`ygo-qq`（1257476），8787/8788 health=200；备份 `data/config-backups/side-top200-default-20261109/`。
- 回滚：`cp -a data/config-backups/side-top200-default-20261109/{statistics_side_recent.py,statistics_build.html} bot/` → `chown ygo:ygo` → `py_compile` → `systemctl restart ygo-web ygo-qq`。
- GitHub：`4181cb3`（`docs(side): 明确换备默认只看对手前200（保留关闭开关）`，含代码注释与测试默认值断言），已推送 `master`。

---

### 2026-11-09 14:22 名次快照默认改 14 天（全站，已上线）

- 用户在“换备按 14 天”之后要求全站统一：`statistics_rank_cache.TTL` 7→14 天，`statistics_rank_scope._stored_ranks/stored_ranks` 的 `max_age` 默认 7→14 天；矩阵/前200 等 `filter_rows` 入口一并生效，换备仍显式传 14 天。
- 验证：`test_statistics_side_recent` + `test_rank_scope_freshness` 共 **21 项通过**（默认 10 天前快照接受、15 天丢弃、`TTL=14 天`、换备常量=14 天）；上线后 `side-recent` 的 `rank_scope.rank_snapshot_days=14`、`side-analysis` 矩阵 200/200 仍 6/6 场、`rank_scope.complete=true`、`unknown/pending=0`。
- 版本（sha256 前16）：`statistics_rank_cache 22937345`、`statistics_rank_scope a8d183de`；基线 `e64e9f4f` / `2cc7f1fc`。
- 部署：2026-11-09 14:22:54 重启 `ygo-web`（1249947）、`ygo-qq`（1249964）；8787/8788 health=200、active、无 Traceback；备份 `data/config-backups/side-rank14-global-20261109/`。
- 回滚：`cp -a data/config-backups/side-rank14-global-20261109/{statistics_rank_cache.py,statistics_rank_scope.py} bot/` → `chown ygo:ygo` → `py_compile` → `systemctl restart ygo-web ygo-qq`。
- 影响面：名次缓存条目最长可存活 14 天（原 7 天）；正常每 6 小时刷新，只有官方查询失败时才会用到 7–14 天的旧名次。
- GitHub：`5dfa993`（代码+测试+文档）、`36217fb`（补记提交号），已推送 `master`。

---

### 2026-11-09 14:10 换备名次快照改 14 天（已上线）

- 用户追问“不能14天新鲜度吗”：名次快照原来固定 7 天，比对局窗口（14 天）短，快照 7–14 天时会把整批对手判成未核验。
- 改动：`statistics_rank_cache.load(data_dir, now, ttl=TTL)` 与 `statistics_rank_scope._stored_ranks(..., max_age=)` / `stored_ranks(..., max_age=)` 参数化，**默认仍是 7 天**；`statistics_side_recent` 传 `RANK_SNAPSHOT_SECONDS = 14*86400`，`rank_scope.rank_snapshot_days=14`，notes 写“14天内名次快照”。矩阵/其它入口行为未变。
- 验证：`test_statistics_side_recent` + 新增 `test_rank_scope_freshness` 共 **20 项通过**（7 天默认丢弃 10 天前快照、14 天窗口接受、15 天仍丢弃、换备常量=14 天）；上线后接口 `rank_scope.rank_snapshot_days=14`、QQ 文本同；当前索引 11-08 19:08（约 1.7 天），当天数字不变。
- 版本（sha256 前16）：`statistics_rank_cache e64e9f4f`、`statistics_rank_scope 2cc7f1fc`、`statistics_side_recent 6117278e`；基线 `c0678014` / `02b349b0`（LF归一）/ `14e18590`。
- 部署：2026-11-09 14:10:24 重启 `ygo-web`（1247439）、`ygo-qq`（1247453）；8787/8788 health=200、QQ `online`、无 Traceback；备份 `data/config-backups/side-rank14-20261109/`。
- 回滚：`cp -a data/config-backups/side-rank14-20261109/{statistics_rank_cache.py,statistics_rank_scope.py,statistics_side_recent.py} bot/` → `chown ygo:ygo` → `py_compile` → `systemctl restart ygo-web ygo-qq`。
- GitHub：`5fc729c`（代码+测试+文档）、`c5d2475`（补记提交号），已推送 `master`。

---

### 2026-11-09 14:03 换备只看对手前 200（已上线）

- 用户要求：`换备` 列出的卡组应是“它打前 200 的卡组”，对局数量也只算前 200 的对手。
- 实现：`statistics_side_recent.query` 先照常取 `build_detail`（当前构筑仍是该玩家最新构筑，不因过滤退化），再用 `_rank_map`（`stat_current_top100` + `statistics_rank_scope.stored_ranks` 的两份名次快照，7 天新鲜度）给每场对手定名次，`_scope_groups` 只保留名次已知且 ≤200 的场次；名次缺失不猜、不计入，计数进 `rank_scope`（`excluded_matches` / `unverified_matches` / `matches_before_scope`）。新增 `stored_ranks(db, now)` 只读封装（`statistics_rank_scope.py` +5 行）。
- 展示：QQ 首行口径加“对手限前200”；网页 meta 显示“对手限前200”，面板说明与 notes 同步。
- 示例（亚翁）：50 场 → 23 场（26 场对手名次在前200外、1 场未核验）；前 6 卡组变为 x剑削手…(3)/三幻魔(3)/雷盟(3)/死狱乡烙印(2)/幕帘味美喵(2)/米底乌斯…(2)；第 1 组 3 场、5 个 Side 局（先攻 2 / 后攻 3）。
- 验证：本机 `test_statistics_side_recent` **16 项通过**（新增 4 项）；服务器 `/tmp` 影子副本跑亚翁；上线后接口 `side-recent?player=亚翁` 带 `rank_scope`、页面含“只统计对手在当前前200名内”、静态 JS 含“对手限前/rank_scope”。
- 版本（sha256 前16）：`statistics_side_recent 14e18590`、`statistics_rank_scope 6a7163ea`、`statistics_build.js ccab448a`、`statistics_build.html 1f36f381`；基线 `6b277e7c` / `6c88ad07` / `bddbcdd4`（LF 归一 `1aa2989b`）/ `fefe6b1d`。
- 部署：2026-11-09 14:03:02 `systemctl restart ygo-web ygo-qq`；MainPID 1243256 / 1243270，均 active；8787/8788 health=200；QQ `state=online`；日志无 Traceback；备份 `data/config-backups/side-top200-20261109/`（4 文件 + before/after sha256）。
- 回滚：`cp -a data/config-backups/side-top200-20261109/{statistics_side_recent.py,statistics_rank_scope.py,statistics_build.js,statistics_build.html} bot/` → `chown ygo:ygo` → `py_compile` → `systemctl restart ygo-web ygo-qq`。
- 已知差异：`ygo-web` 开 quality filter、`ygo-qq` 不开，同一玩家网页 41→20、QQ 50→23；“共 N 场”分母不同，属既有差异（本次未动 quality 开关）。
- GitHub：`50bf472`（代码+测试+`DECK_BUILD_SIDE`/`FEATURES`/`WRAPUP` §9）、`dd5705b`（补记提交号），已推送 `master`。

---

### 2026-11-09 13:52 换备先/后攻改按“该换边局座位”（已上线）

- 用户反馈：`换备 亚翁` 第 1 组（x剑削手米底乌斯无垢大艺术狱神耀圣，6 场/最近 5 场/9 个 Side 局）“先攻”栏出现 `+原始生命态 尼比鲁×3`、`-小丑与锁鸟`，看着不像先攻换备，问是不是机器人坏了。
- 真因（不是采集/卡表/推断错）：`statistics_side_recent.build_plan` 用**首局** `first_player` 给整场贴先/后攻标签，而 `changes` 是第 2/3 局相对第 1 局的差量、生效在**第 2/3 局**。BO3 里第 2/3 局座位常与首局相反——亚翁这 5 场第 2 局全部相反（如 22:43 首局先攻、第 2 局后攻，该局换入尼比鲁×3），于是后攻备牌被整场算进“先攻”。旧口径两方向进出也不平衡：先攻 12进/13出、后攻 12进/14出。
- 改动：分桶座位改为该换边局自己的 `first_player`；基准仍是主卡局（第 1 局）主卡+额外，第 2/3 局各自和主卡局比、不链式；同场多局同卡取最大张数不变；座位缺失的局不计入方向，新增 `seat_unknown_games` 并写进 notes。代码 3 个文件：`bot/statistics_side_recent.py`、`bot/statistics_build.js`（证据栏显示 `side_seats`、表头“换边局先后攻”）、`bot/statistics_build.html`（说明文案）。
- 验证：本机 `tests.test_statistics_side_recent` **12 项通过**（新增 3 项：第 2 局座位与首局相反、一场两局分别进两个方向、座位缺失不猜）；服务器 `/tmp` 影子副本跑亚翁与祈祈巧真实数据；上线后带 owner cookie 请求 `side-recent?player=亚翁&top=6&recent=5` 返回先攻 4 局/后攻 5 局、`seat_unknown_games=0`、`side_seats` 正确；构筑页与静态 JS 均为新文案。
- 结果（亚翁第 1 组）：先攻（4局）`+神之警告×2、朱诺白化精、神之宣告、红莲之指名者、朔夜时雨、净化与腐败、神幻学都、尼比鲁×1 ／ -泡影×3、山雀×3、G、遮蒙者、锁鸟`（9/9）；后攻（5局）`+尼比鲁×3、朔夜时雨、幽鬼兔 ／ -狱神精、狂想曲、预幻视、预幻使、决斗者之力`（5/5）。
- 部署：备份 `data/config-backups/side-seat-20261109/`（3 文件 + before/after sha256）→ `install -o ygo -g ygo` → `py_compile` → 13:52:51 `systemctl restart ygo-web ygo-qq`。`ygo-web` MainPID 1238402、`ygo-qq` 1238415，均 active；8787/8788 health=200；QQ `state=online`、`expected_self_id=3528698561`；`bot.log` 最近 200 行 Traceback=0；`ygo-web` RSS≈191MB、`memory.events` low/high/max/oom 全 0。
- 版本（sha256 前 16）：`statistics_side_recent 6b277e7c`、`statistics_build.js bddbcdd4`、`statistics_build.html fefe6b1d`；基线 `5e0cc48b` / `8a956d7b`（CRLF，LF 归一 `fbc236c4`）/ `cc288a32`。
- 回滚：`cp -a data/config-backups/side-seat-20261109/statistics_side_recent.py data/config-backups/side-seat-20261109/statistics_build.js data/config-backups/side-seat-20261109/statistics_build.html bot/` → `chown ygo:ygo` → `py_compile` → `systemctl restart ygo-web ygo-qq`。
- 边界：第 3 局也按“对主卡局”取净差，第 2 局换入且第 3 局保留的卡会同时出现在两个方向（亚翁 `尼比鲁×1`），属口径必然结果，不是重复计数。
- 待办：无。GitHub `339a600`（代码+测试+`DECK_BUILD_SIDE` §2.6+`WRAPUP…` §8）、`19fab5f`（补记提交号）、`453bd32`（收尾文档：`FEATURES`/`INDEX`/`DECK_BUILD_SIDE`/`WRAPUP…` §8；`KNOWN_ISSUES` 为工作区文档未入库），均已推送 `master`；提交前核对 3 个线上文件的 LF 归一 sha256 与暂存内容一致（`6b277e7c` / `1aa2989b`↔部署 CRLF `bddbcdd4` / `fefe6b1d`）。

---

### 2026-11-09 12:35 QQ 帮助文案修正（已上线）

- 用户指出 `help.py` 的 `绑定mc` 行写“之后下面四条不带名字就默认查自己”不对：实际有六条（历史/当月历史/构筑/录像/换备/玩家），且每一行已经单独写了“不写默认查自己”。
- 改动：该行改为 `绑定mc：绑定你的 MC 玩家名`；其余帮助不变。
- 部署：`help.py 2b1ac56c`，备份 `data/config-backups/qq-batch-20261109/help-fix-20261109/help.py.before`；仅重启 `ygo-qq`（12:34:51，MainPID 1222756），active、QQ `online`、最近 100 行无 Traceback；`ygo-web` 未重启。
- GitHub：`b2f288c`（`fix(qq): 修正绑定mc帮助里的错误总述`），已推送 `master`；`docs/wrapup/WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md` 版本表同步 `help.py 2b1ac56c`。
- 回滚：恢复 `help-fix-20261109/help.py.before` → `chown ygo:ygo` → `py_compile` → `systemctl restart ygo-qq`。

### 2026-11-09 11:30 QQ `玩家` 合并资料（已上线）

- 需求：QQ `玩家 [玩家名]` 输出该玩家各种信息，包含历史、当月历史、构筑、换备、录像；用户选择“发到一个历史记录里，依次发”，群聊也可用。
- 实现：`commands.py` 解析 `玩家`；`service._player_profile_job` 依次调用现有 `历史`/`当月历史`/`构筑`/`换备`/`录像`，把每段加上 `【标题】` 后拼成合并转发节点；历史/当月/构筑图放进节点 `image` 段；`qq.py._send_forward` 支持 `{'text','images'}` 节点，图片节点失败时自动重试纯文字合并转发，整体失败再逐段发送。
- 默认：`玩家` 不写名字走绑定默认自己；未绑定先提示 `绑定mc`；群内固定指令可免 @。
- 验证：本机 39 项相关单测通过（QQ 30 + 换备聚合/分页 9）；`test_player_profile` 覆盖解析、合并转发节点顺序、图片段、纯文字回退、群内入口、未绑定提示；服务器 staged `py_compile` 通过。
- 部署：**已上线**。11:31:44 与 11:10 批次一起 `cp` 9 个文件 → `chown` → `py_compile` → `systemctl restart ygo-web ygo-qq`；`ygo-web` MainPID 1215409、`ygo-qq` 1215412，8787/8788 health=200，QQ `online`，`bot.log` 最近 200 行 Traceback=0；`ygo-web` RSS 70→145MB，`memory.events` low/high/max/oom 全 0。
- 线上静态/接口：`/statistics/build?player=祈祈巧` 200 含 `sideWindow`/`sideRecent`；`/statistics/assets/statistics_build.js` 200（`sideWindow` 8 次）；`/statistics/api/side-recent?player=祈祈巧&top=6&recent=5` 200、30,452 字节、6 个对手、当前构筑 20 场。
- 版本（线上 sha256 前 16）：`commands b8f5b1a4`、`store db12af67`、`service 42321cd1`、`help 7f50450e`、`qq 6951ceaa`、`statistics_side_recent 5e0cc48b`、`statistics_portal 90948229`、`statistics_build.js 8a956d7b`、`statistics_build.html cc288a32`；基线 `qq 98411c5a`，其余同 11:10 条。
- GitHub：代码+测试 `bdb5687`，文档 `0678c89`/`0ae8572`，帮助修正 `b2f288c`，最终收尾 `fd08c2c`，已推送 `master`。
- 回滚：`data/config-backups/qq-batch-20261109/baseline/` 8 个文件覆盖 + 删除 `statistics_side_recent.py` → `chown` → `systemctl restart ygo-web ygo-qq`。
- 边界：依次读取 5 项，历史/当月历史受官方接口耗时影响，整条约 30 秒；合并转发失败会逐段发送，消息会变多。
- 文档：`docs/core/FEATURES.md` 已加 `玩家` 行与“玩家资料”节；收尾见 `docs/wrapup/WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md`；测试在 `.tmp-ops/bind-mc-20261109/run/tests/test_player_profile.py`。

### 2026-11-10 21:55 卡图串卡（第二次）：映射到先行图号的缩略图互相覆盖（已上线）

- 现象：QQ `构筑` 图 Side 第 9 张 `99522650 沉默斗者-沉默魔术师` 又显示「永恒混沌」。
- 真因：99522650 的图在先行图号 `100268010`（映射 `99522650→100268010`）。旧 `_schedule_thumb` 对普通卡也会 `try_thumb(映射号)`，从 momobako 取 `100268010.jpg!thumb2`（200，永恒混沌），按候选号落盘覆盖 `card-thumbs/100268010.webp`（11-09 19:47 变成 2,618B/82×120）。第一次修复只挡了 ≥1e8 的卡号，没挡“普通卡映射到 ≥1e8”的缩略图分支。
- 代码：`statistics_local_cards._schedule_thumb` 对 ≥1e8 候选/映射号不走 momobako（交给 `ensure_full` super-pre 优先）；`card_image_cache.ensure_thumb` 的 `take(image)` 同限 <1e8；`page_urls()` 遇 ≥1e8 映射直接给 super-pre 原图。
- 数据：用 `card-images/100268010.jpg`（340,523B）重缩 `100268010.webp`、`99522650.webp`（各 9,206B/113×165）。
- 验证：`/statistics/card-thumb/99522650` 与 `/100268010` 200 webp 9,206B；`/statistics/card-image/…` 200 jpeg 340,523B；服务器重渲染构筑图 Side 第 9 格已是正确卡图；卡图单测 18 项通过。
- 版本（sha256 前 16）：`statistics_local_cards 786f3d04`、`card_image_cache a52fafa7`；`ygo-web` 已重启（21:55，health 200）；`ygo-qq`/`ygo-collector` 未重启（观察期/录制），两个缩略图已存在、旧逻辑也会命中正确图，下次自然重启彻底消掉复发风险。
- 备份：`data/config-backups/card-superpre-20261110-215510/`（注意：该目录是在 scp 之后 cp 的，内容已是新版；回滚用 GitHub `db19d12` 的 `8a9ab34b`/`f4abfe1e`，或 `card-image-mapping-20261109-105830/`）。
- 文档：`docs/topics/CARD_IMAGE_SUPERPRE_20261109.md` §八。

### 2026-11-09 11:25 构筑页卡图串卡：超先行只认 super-pre（已上线）

- 现象：构筑页点 `#100268010 沉默斗者-沉默魔术师`，弹窗大图与格子缩略图都是「永恒混沌」（25750986，罠卡），卡名/描述/统计正常。
- 真因：卡号 ≥1 亿是先行/超先行号段，**换包后会改指另一张卡**。momobako 的 `100268010.jpg` 仍 200 返回旧卡「永恒混沌」（70,446B），正确图只在 super-pre（340,523B，官方 SAMPLE）；详情弹窗写死 momobako 大图、200 不触发 `onerror`，所以永远回退不到正确源。11-03 批量缩略图同样从 momobako 落盘，`100268001/003/010` 三张错（前两张显示成「卡通」卡）。
- 代码（3 个文件）：`statistics_build.js` 大图先 `/statistics/card-image/<code>`、新增 `cardImageRemote()`（≥1 亿 super-pre，其余 momobako `!half`）；`statistics_local_cards.py` `_schedule` 对 ≥1 亿先 super-pre、`_thumb_file` 映射降兜底且 ≥1 亿不查、`picture()` 命中 `data/card-images`；`card_image_cache.py` 映射只认可信值、超先行不读不写、写前校验百鸽页未跳转。
- 数据：`100268001/003/010` 用 super-pre 原图覆盖 `ygopro/pics/` + `data/card-images/`，删旧 thumb 重缩（9,088 / 8,172 / 9,206B，113×165）。
- 验证：带 owner cookie 请求 8788 —— `/statistics/card-image/100268010` 200 image/jpeg 340,523B；`/statistics/card-thumb/100268010` 200 image/webp 9,206B；001/003 同样；`/statistics/assets/statistics_build.js` 200 且含 `cardImageRemote`；本机 16 项卡图单测通过。
- 版本（sha256 前 16）：`statistics_local_cards 8a9ab34b`、`card_image_cache f4abfe1e`、`statistics_build.js 67a7071d`（29,654B，基于 11:04 的 29,509B 基线加卡图三行；7 号会话 staged `8a956d7b` 已合并保留）；`statistics_portal 3347a499` 未动。
- 部署：只重启 `ygo-web`（11:03–11:06）；`ygo-qq`（观察期）与 `ygo-collector`（录制）未动，下次自然重启生效。重启后 RSS 76MB，可用内存 320→576MB。
- 回滚：`data/config-backups/card-image-mapping-20261109-105830/` 的两份 py；JS 用 `.tmp-ops/card-image-fix-20261109/rollback/statistics_build.orig.js`；`systemctl restart ygo-web`。
- 文档：`docs/topics/CARD_IMAGE_SUPERPRE_20261109.md`（含 80 个 ≥1 亿缩略图核对结论：除这三张外均来自 super-pre，正确）。

### 2026-11-09 11:10 QQ 换备 + 网页最近5场 Side（已上线）

- 需求/已确认口径：当前构筑（和 `构筑` 同一份最新构筑）遇到的对手卡组按场次取前 6；每个对手取最近 5 场，使用这些场里所有有完整卡表的第 2/3 局；按该玩家首局实际先后攻分列换入/换出；完整换边局 <3 标“样本少”；QQ 用文字表格（长则分 2 页），网页默认最近5场并保留“全部历史”切换。
- 后端：新增 `bot/statistics_side_recent.py`（纯只读汇总，复用 `statistics_build_detail.query` / `swap_changes`，不改 `infer_side`、排序、命名、取源）；`statistics_portal.py` 新增 `GET /statistics/api/side-recent?player=&digest=&top=6&recent=5`（30s 缓存，只读）。
- QQ：`commands.py` 解析 `换备`；`service.py` 新增 `_side_plan_text`（`TextPages` 分页发送）；`help.py` 同步；`换备` 不写名字默认走绑定；`SLOW_COMMAND_HINTS` 先回“换备统计中”。
- 网页：`statistics_build.html/js` 新增“统计范围：最近5场/全部历史”，最近5场用新接口、对手下拉只列前6、四张表（先/后攻 × 换入/换出）+ 逐场证据；全部历史仍走原 `side-analysis`。矩阵 Side 不变。
- 并发合并：11:04 另一会话改了 `statistics_build.js`（卡图取源/回退，基线 `67a7071d`）；本批以该新版为基线做三方合并，staged `8a956d7b`，保留其卡图改动。上线前如该文件再变，必须重新合并，不能用 29509 字节/`fbfffba3` 的旧版覆盖。
- 验证：本机 33 项相关单测通过（QQ 24 + 换备聚合/分页 9）；服务器 staged `py_compile`、`server-smoke-bind.py`、`probe_service.py`（祈祈巧 → 2 页真实数据）、`probe_api.py`（200、6 对手、30KB）通过；本机 JS 括号/引号平衡与 `$('id')` 存在性检查通过。
- 部署：**已随 11:31:44 批次上线**；部署细节、最终版本、验证与回滚见 11:30 条。
- 版本：本段是 11:10 的快照；最终线上版本以 11:30 条为准（`commands b8f5b1a4`、`service 42321cd1`、`help 7f50450e`、`qq 6951ceaa`）。
- 文档：`docs/core/FEATURES.md`、`docs/core/DECK_BUILD_SIDE.md` §2.6、`docs/core/LOGIC_FREEZE.md`、`docs/topics/SIDE_ANALYSIS_20261106.md` 已同步；测试与证据在 `.tmp-ops/bind-mc-20261109/`、`.tmp-ops/side-recent-20261109/`、`workflow-results/bind-mc-20261109/`、`workflow-results/side-recent-20261109/`。

### 2026-11-09 10:52 QQ 绑定 MC + 查询默认自己 + 订阅空格名（已上线）

- 需求：QQ 账号绑定 MC 玩家名；之后 `历史`/`当月历史`/`构筑`/`录像` 不带名字默认查绑定的自己。另：订阅命令要支持名字里带空格的玩家。
- 绑定命令：`绑定mc`（两步：先发命令，再发名字；也可 `绑定mc 玩家名` 一次完成）、`我的绑定`、`解绑mc`；未绑定时提示先绑定。
- 订阅空格：`订阅 久 远`、`订阅 久 远 全部 推送` 可直接写；解析从右往左只识别末尾的 `全部`/`前N` 和 `推送`/`静默`，其余都算玩家名；至少给名字留一个词，兼容名字本身叫“推送/全部/前100”的情况；英文双引号仍兼容。
- 名字对齐：新增 `Store.player_names()`，把输入的空格写法对齐到最近 `stat_views`/`replays`/已有订阅里的真实名字（如 `chatLDS` → `chatLDS `、`小乔流水人家` → 带首尾空格的完整名、`lxyz 梅林` → `lxyz  梅林`），只有唯一匹配才替换；该逻辑用于绑定和 `订阅/推送/静默/取消订阅`，以及 `历史/当月历史/构筑/录像` 的显式名字。
- 存储：`bot.sqlite3` 新表 `qq_bindings(user_id PRIMARY KEY, player, updated_at)`；QQ 进程启动时 `CREATE TABLE IF NOT EXISTS`，无需手工迁移。
- 绑定行为：等待 120 秒，只认同一个 QQ 号的下一条文字；群内等待期允许免@直接发名字（`accept_group_extra`）；发已知指令会作废等待。绑定成功用 `stat_views` 做一次“最近14天是否收录”的软提示，不阻塞绑定。
- 范围：六条查询（历史/当月历史/构筑/录像/换备/玩家）支持省略玩家名；`订阅/推送/静默/取消订阅` 仍必须写玩家名（但名字可含空格）。
- 验证：本机 39 项相关单测通过；服务器 staged `py_compile` 与 Python 3.12 冒烟通过。
- 部署：**已随 11:31:44 批次上线**；本段是 10:52 的快照，最终版本、验证与回滚见 11:30 条。
- 版本：本段是快照；最终线上版本见 11:30 条。
- 文档：`docs/core/FEATURES.md` 命令表/订阅节已同步；测试在 `.tmp-ops/bind-mc-20261109/`。

### 2026-11-09 10:42 side 缓存改 SQLite（已生效）

- 背景：删掉 web 内 `_side_loop` 后暴露——`side-inference.service` 的 767 MB 门槛自 11-08 起 **196/196 次 skipped**；旧 `side-inference.json` 已 **171 MB / 6,582 条**，整份 load 峰值 **668 MB**、13.9 s，无法在 1.7 GB 机器上跑。
- 改动：`bot/side_cache.py` 改 SQLite（`data/cache/side-inference.sqlite3`，主键 build；`load()` 按需视图、`get()` 单条、`commit()` INSERT OR IGNORE，接口不变）；新增 `tools/migrate_side_cache.py` 流式迁移（不整体载入）；`side-inference.service` 门槛 767→**350 MB**（`MemoryMax=600M` 保留）。
- 迁移：6,582 条 → DB 6,582，11.9 s（MemoryMax=512M 未 OOM）；旧 JSON 改名 `side-inference.json.migrated-20261109-103218` 保留。
- 首次批处理（10:33–10:38）：700 considered / 591 cached / 91 no-side / **18 写入** / entries 6,600 / **peak 145.6 MB**（原 668 MB）/ 300 s 到上限 `partial`；web RSS 153 MB、health 200，未受影响。
- 版本：`side_cache.py 105874e5`、`migrate_side_cache.py 3d44f27e`；备份 `data/config-backups/side-cache-sqlite-20261109/`；回滚见 `stability/side-cache-sqlite-20261109/README.md`。
- 遗留：`data/cache/side-inference.tmp`（93 MB，旧写入中断残留）可删；批处理每轮最多 300 s，追平需要多轮。

### 2026-11-09 10:20 web 内存暴涨根因修复（已生效）+ 预计算 TTL/频率调整

- **根因（只读采样）**：`statistics_server.py` 的 `_side_loop` 每 300 s 在 web 进程内跑 `side_inference.run()`，整份加载 `data/cache/side-inference.json`（已 171 MB）。10 秒粒度采样抓到 RSS 在一个间隔内 **162→480 MB**（`Anonymous` 150→472 MB、无子进程），随后触发 `MemoryHigh`/`memory-relief` 重启。
- **改动**：① 删除 web 内 `_side_loop`，side 批次继续由 `side-inference.timer`（独立 oneshot，`--min-available-mb 767`、CPUQuota 50%）执行；② `PRECOMPUTED_CARD_REPORT_SECONDS` 1800→3600；③ 预计算工具 200/200 改为每 45 分钟（`--heavy-interval 2700`），100/100 仍每轮。
- **部署**：`statistics_server.py ff02e553→72fb1abf`、`statistics_portal.py f99b6ba9→3347a499`、`precompute_card_report.py bab0d9e2→df723e79`；备份 `data/config-backups/web-side-out-20261109/`；`ygo-web` 10:04:56 重启（`active_observations=0`），health=200。
- **验收**：重启后 10 分钟 RSS **73–77 MB 平稳**（此前 5 分钟即 480 MB）；`memory.events high=0`；进程内 `cached` 日志 0 条；side-inference 10:05 独立进程照常（可用 728<767 按门槛跳过）；预计算 10:13 跑 100/100（22.1 s）并 `skip_heavy` 200/200；`card-report` 31.2 ms / 5.1 ms `precomputed`；构筑有效预计算 65 份。
- 回滚：`config-backups/web-side-out-20261109/` 三个文件覆盖 → `py_compile` → 重启 `ygo-web`。
- 遗留：`side-inference.json` 171 MB 仍是隐患（整份 load 很大），后续应分片/SQLite 或限制条目；24h 观察窗口跨了本次修复（第 11.5 h），最终报告需分段解读。
- **观察改为连续 24h 窗口**：`watch_card_precompute.py` 升级为 `--windows 0`（`3d8c7110…`），当前窗口（11-08 22:32 起）继续到 22:32，之后自动开始下一个干净窗口；每窗口写 `data/observation/card-precompute-watch-report-w<N>-<时间>.md` 并覆盖最新 `…-report.md`；状态/样本带 `window` 字段。
- 文档：`docs/wrapup/WRAPUP_WEB_MEMORY_SIDE_INFERENCE_20261109.md`。

### 2026-11-09 09:58 构筑页 Side 分析改为“当前构筑”范围（已上线）

- 现象：玩家详情页的 Side 换入/换出统计把该玩家最近 14 天所有卡组混在一起；以「久 远」为例，页面当前构筑只有 2 局/1 场，Side 面板却显示 83 场。用户要求只看当前构筑。
- 修复：`statistics_side_analysis.query` 新增 `digest`/`scope`；玩家模式 `scope='build'` 且给 digest 时，复用 `build_detail.query(scope='build')` 的 `matches` digest 集合过滤 `views`（主卡相同的整场，含换边局）；`scope='player'` 保持全部。页面 `loadSide` 传 `data.selected.digest` 和当前“对局范围”，`sideMeta` 显示“Side 范围：当前构筑（主卡相同）/该玩家全部有效小局”，HTML 注明切换规则。
- 验证：`久 远` 当前构筑 build+digest = 匹配 1 场/有效 1 场；全部（无 digest 或 scope=player）= 83/80；非法 digest 400；构筑页与 JS 200；8787/8788 health=200，无 Traceback。
- 部署：`statistics_side_analysis.py 3dc1b41f`、`statistics_portal.py f99b6ba9`、`statistics_build.js fbfffba3`、`statistics_build.html b0fc383d`（备份 `data/config-backups/side-current-build-20261109/`）；`ygo-web` 09:57:44 重启（MainPID 1184002）。
- 回滚：`cp -a /opt/ygobot/data/config-backups/side-current-build-20261109/* /opt/ygobot/bot/` → 重启 `ygo-web`。
- 边界：矩阵格 Side 不传 digest/scope，口径不变；分享页 `/s/` 的 Side 接口仍是原有限制，本次未扩。

---

### 2026-11-09 09:35 首尾空格玩家名修复 + 502 友好提示（已上线）

- 背景：Side 面板曾显示 nginx 502 HTML；nginx 日志时间 09:25:29 正是 `ygo-collector` 重启窗口，上游 8789 未起，不是 Side 算法错误。现在 `side-analysis?mode=player&player=久+远` 返回 200（约 287 KB）。
- 第二类空格问题：7 个玩家名带首尾空格（rank 71 `chatLDS `、多空格的 `      小乔流水人家    ` 等）。`statistics_dashboard.population` 先用原始名做 SQL，`latest` 却按 strip 后的键，`build_detail` 又用原始名取 `latest`/`person`，所以 `chatLDS ` 和 `chatLDS` 都返回 `null`。
- 修复：`population` 入口统一 `player.strip()`；`top100.eligible_views` 的玩家条件改为 `(v.player=? OR TRIM(v.player)=?)`；`statistics_build_detail.query` 先 strip，再按 `r['player'].strip()` 过滤、用 strip 后的名字取 latest/person。
- 502 文案：`statistics_samples.js` 的 `api` 对 5xx/非 JSON 返回“统计服务正在重启或暂不可用（HTTP 502）…”；`statistics_build.js` 新增 `cleanError`，构筑读取和 Side 读取的 catch 不再把整页 HTML 塞进状态行；Side 仍可点“重算”。
- 验证：`久 远`、`chatLDS `、`chatLDS`、`      小乔流水人家    `、`米宝躺平ing `、` sandalphon`、`夜に駆ける ` 在 plus/`%20` 两种编码下均 200，matches 2–8；不存在的名字仍 `null`；`side-analysis` 对这 3 个名字均 200。
- 部署：`statistics_build_detail.py fdd769d4`、`statistics_dashboard.py c000fa48`、`top100.py fbb9b8b7`（备份 `data/config-backups/space-names-20261109/`）；`ygo-web` 09:34:20 重启（MainPID 1179287），8787/8788 health=200、无 Traceback。`statistics_samples.js bfeb95b8`、`statistics_build.js e2a97203` 静态更新，无需重启。
- 回滚：`cp -a /opt/ygobot/data/config-backups/space-names-20261109/*.py /opt/ygobot/bot/` → 重启 `ygo-web`；JS 用 `data/config-backups/build-hint-20261109/` 回滚。
- 备注：`watch_api.py` 上传文件名多一次 `unquote`（只影响含 `%XX` 的文件名），本次未动，留作独立小修。

---

### 2026-11-09 09:26 同一 `+` 二次编码在分享页网关也存在（已一并修复）

- 审计：`grep "safe='/?&=%:"` 只有 `statistics_proxy.py`（已修）和 `statistics_gateway.py`；后者是 `YGO_STATISTICS_REMOTE_ONLY=1` 时 `/s/` 分享页到 ygo-web 的桥，同样把 `+` 转成 `%2B`，所以分享页的带空格玩家名也会查不到。
- 修复：`statistics_gateway._request` 的 `quote` safe 增加 `+`；备份到 `data/config-backups/proxy-plus-20261109/`；`ygo-collector` 09:25:29 二次重启（MainPID 1175713），active、无 Traceback。
- 验证：`/s/<token>/api/build-detail?player=久+远` 20228、`%20` 20227；`/s/<token>/build-ydk` 850 字节；`/stats/...` plus 20245、pct 20244；`sample` 两边都是 5241；8787/8788 health=200。
- 审计结论：剩余 `quote`/`urlencode`/`parse_qs`/`unquote` 均为一次性编码或直连（外部 API、Content-Disposition、原始路径），没有第二处“对已编码查询串再 quote”的路径。另发现 `watch_api.py` 对上传文件名多一次 `unquote`（只影响含 `%XX` 的文件名，不影响玩家名），本次未改，留作独立小修。

---

### 2026-11-09 09:22 修复 `/stats/` 代理把空格 `+` 二次编码（带空格玩家名网页查不到）

- 现象：网页 `/stats/<token>/statistics/build?player=久 远` 的 `build-detail` 返回 `null`；同一玩家 QQ「构筑」正常出图。用户指出问题在空格处理，不在玩家名。
- 根因：浏览器 `URLSearchParams` 把空格编码成 `+`；`statistics_proxy._fetch` 用 `quote(upstream, safe='/?&=%:')` 把 `+` 再编码成 `%2B`，上游 `parse_qs` 解码成字面加号，玩家名变成“久+远”，查不到。QQ 机器人直连 sqlite，不经过该代理；`%20` 编码的请求也正常，所以此前用 `%20` 抽查会误判为正常。
- 修复：`bot/statistics_proxy.py` 的 `quote` safe 增加 `+`（一行 + 注释）；不改任何统计口径。
- 验证：修复前 plus 编码返回 `200/4` 字节 `null`、`%20` 返回 20246；重启后 plus 返回 20242、`%20` 返回 20244；QQ 分享链接 `/s/<token>/api/build-detail` 20226、`build-ydk` 850 字节；`statistics/build` 页面 200、`pt-history` 200；8787/8788/8789 health=200；`active_observations=0`，无 Traceback。
- 部署：`statistics_proxy.py` sha256 前 16 `0f9514a334a0dd78`，备份 `data/config-backups/proxy-plus-20261109/`；`ygo-collector` 09:21:37 重启（MainPID 1173815），active；`statistics_build.js` 同步更新提示文案为 `2ced559e`（删掉“玩家名可能带空格”的误导）。
- 回滚：`cp -a /opt/ygobot/data/config-backups/proxy-plus-20261109/statistics_proxy.py /opt/ygobot/bot/` → 重启 `ygo-collector`；JS 用 `data/config-backups/build-hint-20261109/` 回滚。
- 备注：这是 `+` 的一次性修复；以后新增经过 `/stats/` 代理的 query 参数，`quote` 的 safe 仍需保留 `+`，并优先用带空格的玩家名做回归。

---

### 2026-11-09 09:10 构筑页“查不到”提示改为醒目说明（已上线，静态文件）

- 现象：用户打开「久 远」构筑页，接口返回 `null`，页面只有一行 13px、`#d5e3d6` 的浅色提示“构筑来源已到期、被排除或玩家已不在当前榜单。”，在白底 header 上几乎看不清，也没说明 14 天保留期。
- 排查：`build-detail` 在 `selected is None` 时返回 `null`；`stat_games.expires_at` 按最早保存时间 + `RETENTION_DAYS`（14 天）计算，到期行由清理任务删除。当时未定位根因，先改了提示；真正原因见 09:22 条（`/stats/` 代理把空格的 `+` 二次编码成 `%2B`），不是到期，也不是数据被删除。
- 改动：`bot/statistics_build.html` 把状态节点改为 `div#status`，新增 `.build-problem` 卡片（标题 19px、正文 14.5px、深棕字/浅暖底/左侧红边，实测对比度 7.7–8.3）；`bot/statistics_build.js` 在 `null` 或异常时输出“这份构筑现在打不开”，列出 14 天保留期、结果/局次未确认被质量过滤、来源编号不属于该玩家/分享授权范围等原因，并提供“重新读取”按钮；删除原“玩家已不在当前榜单”这一不符合 `build-detail` 实际判定的说法（指定玩家走 LEFT JOIN，不要求当前榜单）。
- 验证：`node --check` 通过；Node DOM 桩模拟 `api→null`，`#status.className=build-problem`，含标题/14 天/质量过滤/重试按钮（5 个子节点）；线上 `/stats/<token>/statistics/build?player=久 远&digest=<全0>` 可触发错误分支，正常 API 仍 200（约 20 KB），8787/8788 health=200。
- 部署：sha256 前 16 `statistics_build.html 8decbcce7e532cc0`、`statistics_build.js 0bb5dec1a3c47d7f`；备份 `data/config-backups/build-hint-20261109/`；只换静态文件，**未重启**服务（页面/JS 逐请求读盘，分享代理 `Cache-Control: no-store`）。
- 回滚：`cp -a /opt/ygobot/data/config-backups/build-hint-20261109/* /opt/ygobot/bot/` → `chown ygo:ygo`；无需重启。
- 未做：未改质量过滤/构筑选取口径（属冻结范围）；若要区分“到期/质量过滤/授权范围”的具体原因，需另加只读诊断日志或接口，需要用户确认并重启 `ygo-web`。

---

### 2026-11-08 22:29 新增“当月历史”QQ 指令（已上线）

- 背景：`历史` 已是“最近 100 局”口径（与 APK 一致），帮助仍写“当月战绩”；当月场次/胜率/走势需要单独口径，故新增指令而不改旧指令。
- 改动：`bot/player_history.py` 新增 `handle_monthly` + `monthly_chart_png`（北京时间当月；history 按 50/页翻到月初，最多 8 页/400 局，取不全时明确不返回不完整统计）；`bot/commands.py` 解析 `当月历史`；`bot/service.py` 路由与“当月历史查询中”提示；`bot/help.py` 同步 `历史`/`当月历史` 两行说明。
- 口径：只算竞技场（type=athletic）；胜率=胜场/总场（平局进分母）；当前分数取当月最后一局结算分（2 位小数），当月无局回退 `user.pt`；排名取 `arena_rank`；图第 0 点为当月首场赛前积分、末点标注结算分。
- 验证：`py_compile` 4 个文件；`tests/test_player_history.py` 10 条通过（本机无 matplotlib 一条跳过，渲染在用服务器补验）；线上进程内实测 KCI：`15 场 / 86.67% / 1333.26 / 52`，4.5 s，PNG 约 34 KB、中文正常。
- 部署：原始字节 sha256 前 16：`player_history 2b2d44fd`、`commands 2e70023b`、`service 259921d5`、`help 04d457e1`；备份 `data/config-backups/monthly-history-20261108/`；`ygo-qq` 22:29:36 重启（MainPID 1080568），active、`bot.log` 无 Traceback、8787/8788 health=200。
- 回滚：`cp -a /opt/ygobot/data/config-backups/monthly-history-20261108/*.py /opt/ygobot/bot/` → 重启 `ygo-qq`。
- 备注：群内免@自动支持新指令（走同一 `parse_command`）；`历史` 行为未改。

### 2026-11-08 22:18 卡片统计/构筑详情预计算上线（已生效）

- 改前实测：卡片统计 100/100 = 18.3 s（8.1 s CPU、+126 MB、31 KB）、200/200 = 38.2 s（16.1 s CPU、+99 MB、28 KB）；预计算结果写盘→读回→JSON **1.7–4.2 ms**；近 24 h `card-report` 14 次请求 11 次 503、`build` 16 次 8 次 503。
- 改动：`bot/statistics_portal.py` 新增 `card_report_precomputed_scope` / `_precomputed_card_report` / `_precomputed_build`（只在默认参数命中时读预计算，其余走原逻辑）；新增 `tools/precompute_card_report.py`（独立进程、Nice 10、MemoryMax 400M、守卫 300 MB / load 3.5 / PSI 50、原子写 `data/cache/card-report-*.json`）；新增 `ygobot-card-report-precompute.timer`（每 15 分钟）。构筑复用已有 `query-precompute` 的 `read_precomputed`（按玩家+最新录像判新鲜）。
- 部署：`statistics_portal.py 3073f8d6 → a1c18377797ed6a7`、`tools/precompute_card_report.py bab0d9e2c72e6679`；备份 `data/config-backups/card-precompute-20261108/`；`ygo-web` 22:14 重启（`active_observations=0`），8788/8787 health=200，`memory.events high=0`。
- 首轮预计算：100/100 24.6 s、200/200 59.3 s（低内存窗口 `--force` 补算一次）；**定时器 22:25 自动首跑成功**（22.0 s + 36.8 s，文件刷新）。
- 验收：`card-report` 100/100 **8.7–9.8 ms** `precomputed`（sha 与文件一致）、200/200 **5.7–6.6 ms**、`metric=drawn` 自定义 200 `stale/refreshing` 走实时（符合预期）、`build?player=灵sama` **20.2 / 34.8 ms** `precomputed`。部署后 web RSS 141 MB、cgroup current 241 MB。
- 构筑补算：22:27 `precompute_query_cache.py --limit 60` 写完 60 人（1 busy，缓存 112 个文件）；抽查 5 人 2 人命中（21–25 ms），其余因**之后又有新录像**按「最新录像时间」判过期，回落实时（17–25 ms，其中 1 人 4 s 后 503）。这是正确性优先的预期行为；若要提高命中率需更频繁的构筑预计算或 stale-while-revalidate。
- 回滚：`cp -a` 备份 portal → 停/禁用 timer → 删两个 unit → `daemon-reload` → 重启 `ygo-web`。
- 文档：`docs/wrapup/WRAPUP_CARD_REPORT_PRECOMPUTE_20261108.md`；观察项：`card-report-precompute.log` 的 skip_guard 比例、`memory.events high` 增量、`card-report` 503 是否归零。
- 未做：A 方案（响应缓存键去 WAL / 延长 TTL）、`build` 实时慢路径与队列 503。
- **24h 观察已启动**：`ygobot-card-precompute-watch.service`（enabled，开机自启）每 300 s 采样，统计 `skip_guard` 比例、`memory.events high` 增量（含 web 重启重置）、`card-report` 503 率、实时计算次数与内存峰值；数据在 `data/observation/`，24h 后自动写 `card-precompute-watch-report.md`，中途 `--status` 可看汇总。脚本 `tools/watch_card_precompute.py efdf521cc4e3634a`。

### 2026-11-08 22:04 分享页/下载文件名卡组名优先取统计库（已生效）

- 现象：`17-51 “给点机会”（32）【类型待识别】vs“小梦白”（99）【混沌巳剑】.yrp`；统计库里该局 `给点机会` 已是 `混沌时黑`。
- 根因：`deck_links.matchup_labels` 只用 `watch_core.deck_title_for`（本地 `reference_decks.json` + 卡名兜底），不读 `stat_builds.deck_type`；`混沌时黑` 不在本地参考，回退 `类型待识别`。
- 改法：`matchup_labels(..., db=None)` 增加 `_stat_titles(db, replay)`，按 `stat_views`+`stat_builds` 取当前卡组名，取不到才回退本地；`page_ui`/`share` 传入 `app.store._db`/`self.store._db`。
- 验证：新增单测 `StatTitleTests` 通过；用生产库 + 真实 replay 调 `ShareApp.download_name()` 返回 `17-51 “给点机会”（32）【混沌时黑】vs“小梦白”（99）【刻魔混沌巳剑】.yrp`。
- 部署：`deck_links.py 5411b54b…`、`page_ui.py 2beb0436…`、`share.py e76a439d…`；备份 `data/backup/deck-labels-20261108-220100/`；`ygo-web` 22:01:57 重启（MainPID 1072685，8788/8787 health=200，`web-errors.log` 空）。
- 生效：public `/s/` 由 `ygo-collector` 的 8789 提供；collector 22:04:07 重启（MainPID 1073372），8789/8787 health=200，`watch-status` running，`capture-status` 22:04 `active_observations=0`、`waiting_rooms=9`（重启后重连中）。
- 备注：`ygo-qq` 未重启（QQ 进程不受本次分享页代码影响）；旧下载文件不会改名。
- 备注：旧下载文件不会改名，重新下载才用新名；统计库名可能比本地参考更全（`混沌巳剑`→`刻魔混沌巳剑`）。

### 2026-11-08 21:55 告警降噪 v2：从约 329 封/天到 1 封日报（服务器 healthcheck + 本机探活）

- 现象：11-08 服务器 `health.log` 有 **160 条 alert + 160 条 recovered**（内存 142 对、8787 health 18 对），本机另有 **9 条** traceback；合计约 329 封邮件/天，几乎每封都跟着“已恢复”，正文只有一句现象。
- 根因：① 内存阈值 300MB + hold 60s，而这台机常驻 180–300MB，阈值本身就是常态；恢复无滞回，30–60 秒后又报。② 8787 `/health` 单次失败即报。③ 本机把 `BrokenPipeError`（客户端提前断开）当异常。④ 两套系统各自发日报，正文没有影响/动作。
- 改法：服务器 `tools/healthcheck.py` 换 v2 状态机（hold + 恢复滞回 300s + 6h 去重 + 夜间只发 P1 + P2 不发恢复 + 09:00 单日报 + 事件流水），内存降为 **<80MB 持续 5 分钟**；本机脚本过滤良性断连，只对非良性 Traceback ≥3 处/16 分钟发【留意】，OOM/WAL/磁盘仍弹窗，取消本机日报。
- 文案：主题 `[需处理]` / `[留意]` / `[已恢复]` / `[YGO 日报]`；正文四段“发生了什么 / 影响 / 需要你做什么 / 不处理会怎样”，动作写到可照做。
- 部署：`tools/healthcheck.py`（sha256 `be741533…`，备份 `data/config-backups/alerting-20261108/`）；`notify.env` 改 `80/300/21600/85`；两个 timer 不需重启，手动 `systemctl start` 验证 `Result=success`。本机 ps1 已更新并保留 UTF-8 BOM。
- 验证：状态机 13 条测试通过（`.tmp-ops/alerting-20261108/tests/test_alert_policy.py`）；`--resources --dry-run` 输出 `hold_seconds=300`；两个 state 文件变为 `_version:2`；21:47 后无新 alert；本机 22:00 实测 `trace=13 bad=0`，不再告警。
- 预期：正常 1 封/天；真异常每件事 1 封 + P1 恢复 1 封；11-09 起用 `data/logs/alert-events.jsonl` 复核。
- 回滚：覆盖 `/opt/ygobot/tools/healthcheck.py` 备份 + `notify.env` 恢复 `300/60/1800/80`；本机脚本用备份或 `git checkout`。
- 文档：`docs/topics/ALERTING_AND_WAL_20261106.md` §D、`docs/core/OPERATIONS.md` §5.1/5.2、`docs/core/KNOWN_ISSUES.md` P1。

### 2026-11-07 22:45 前200 查询 500 修复（`filter_rows` 变量遮蔽）+ 回归测试

- 现象：22:13 起网页「查询失败：统计计算暂未完成」，随后队列堆积，所有统计接口变 503「正在准备统计结果」。
- 根因：我为修「缓存过期」加了 `current=_CACHE.get(name)`，把模块函数 `current()` 遮蔽成局部变量，`filter_rows` 开头 `scope=current()` 直接 `UnboundLocalError`；`py_compile` 查不出、旧缓存响应又照常返回，所以第一轮验证没发现。
- 修复：局部变量改名 `cached`（`statistics_rank_scope.py 6c88ad07`），22:33 重启 `ygo-web`；新增 [`tests/test_rank_scope_population.py`](.tmp-ops/query-perf-20261106/tests/test_rank_scope_population.py)（3 条：前200 收现查名次、前100 排除、无 scope 直通）。
- 验证：计算日志 22:35 起全 200；API 100/100=665、200/200=1525–1556，`unknown` ≤4（低于告警阈值）。
- 教训：部署后必须用**未缓存的查询**验证（新参数组合），只看 `state=stale` 的旧响应会把故障当成正常。
- `master`：`a863b13`。

### 2026-11-07 22:35 协作规则调整：默认直接推 master

- 维护者要求：不再为每个改动开 `delivery/*` 工作树，小改动直接提交并推送 `master`；只有跨多天大改、需要别人评审、或要保留多套候选时才开分支。
- 已改：仓库 `AGENTS.md` §4（`3d8df23`）与工作区 `AGENTS.md` §4；已删除合并完的 `delivery/rank-scope-20261107`（本地 + 远端）。
- 仍保留：推 `master` 前 `py_compile` / `node --check` + 线上只读复核；涉及线上重启或统计口径变更先确认并记 handoff；提交前核对与线上 `sha256`（LF 归一化）。
- 结果：`master` 现为 `3d8df23`；线上代码不变。

### 2026-11-07 22:05 前200 口径修复：名次快照 + 定时刷新（已上线）

- 现象：网页「我方 前200 / 对手 前200」的对局数与前100 完全一致（同一时刻 667 vs 667），标题却写前200。
- 根因：`statistics_rank_scope.filter_rows` 判前200 只认官方前100（`stat_current_top100`）和进程内 120 秒的现查结果；`ranks_for` 4 线程、每请求最多排队 32 个、只等 1 秒、120 秒不重试，对 2125 个候选永远补不齐；`accept()` 把「查不到名次」一律当「不在前200」→ 前200 静默退化成前100。
- 修复：`filter_rows` 先读 `data/rank-scope-index.json` 快照喂 `_CACHE`，只对真缺的查官方并写回；`statistics_rank_cache.load` 容忍 +1 小时时间戳（排队后迟到的 `now` 不再把整份缓存判成过期、改写成几十条）；页面在 `complete=false` 时明示「X 名玩家名次未知，前200 偏小」。
- 自动化：`ygo-rank-refresh.timer` 每 6 小时以 `ygo` 身份跑 `tools/backfill_rank_cache.py`，快照超 20 小时整轮重查（约 4–5 分钟、4 线程）、否则只补新玩家；原子替换；快照超 7 天自动失效。
- 结果：前100/前100 `selected=667`；前200/前200 `selected=1545`、胜率 34.17%、`complete=true`、`unknown=0`（修前 667）。
- 部署：`statistics_rank_scope.py 82e5830e`、`statistics_rank_cache.py c0678014`、`statistics_cards_report.js 6d51e0cc`、`.html cbec88dc`、`.css 66ba1dfd`；`ygo-web` 21:52 重启；备份 `/opt/ygobot/bot/*.bak-20261107-rank200`；快照 2125 人。
- 回滚：`systemctl disable --now ygo-rank-refresh.timer` + `git revert 71c77bb 4b7fa04`（或用备份覆盖后重启 `ygo-web`）。
- 文档：[`docs/RANK_SCOPE_200_20261107.md`](docs/RANK_SCOPE_200_20261107.md)；分支 `delivery/rank-scope-20261107` 已合并 master `cfc739d`（2026-11-07 22:15，PR 分支保留）。
- 遗留：`collector` / `ygo-qq` 仍是旧进程，会继续改写共享缓存（不影响前200）；快照「7 天失效」那行要等下次 `ygo-web` 重启才生效。

### 2026-11-07 21:26 线上回写 22 文件 + 交付分支合并 master（PR #1 已合并 `cd2c214`）

- 决定：用户确认「以线上为准」收敛成一份代码；合并走 PR 留痕（`delivery/query-perf-20261106` → `master`）。
- 回写：`e7c8f64 chore(sync)`，从 `/opt/ygobot/bot` 原样回写 22 个文件（7 个线上独有：`_devices.html`、`replay_alive.py`、`statistics_side_analysis.py`、`small_world*` 三件；15 个线上更新：认证下载、查询性能、Side/手坑入口）。依据 `workflow-results/prod-sync-20261107/REPORT.md`。
- 合并：`a039f1b`（master `605d70f` → 分支），4 处冲突按「以线上为准」：`service.py` 取 master；`replay_api.py`、`statistics_pie_image.py`、`top100_pie.py` 取分支（均与线上逐字节一致）。
- 验证：`py_compile` 18 个 py 全过；与线上全量比对（忽略 CRLF）**174/174 一致**，无差异、无缺失。
- PR：<https://github.com/ink9dye/qq-replay-bot/pull/1>，36 提交 / 50 文件 / +5475 −190，`mergeable=clean`。
- **已合并**：master `cd2c2147fa`（parents `605d70f` + `a039f1b`），树 `13aeaa6b` 与分支合并结果相同 → 主干自此与线上 174/174 一致。
- 收尾（21:30）：远端分支 `delivery/query-perf-20261106` 已删除（提交已在 master）；本地 `master` 工作树已 `--ff-only` 到 `cd2c214`。本地交付分支工作树仍在，可随时 `worktree remove`。
- 线上本次未改动、未重启；回滚 = revert 该合并提交。
- 备注：`_devices.html` 与 `statistics_devices.html` 同源重复（sha256 相同），本次保留以保证路由，后续可合并路由再下线。

### 2026-11-07 21:06 图例 v21：独立卡组至少列自身；不相邻交集也进图例（已推送）

- 现象（20:54 的图）：三幻魔块只有标题「三幻魔 9人 · 9%」没有行——该快照里 三幻魔 只有纯卡组（headcount 9），旧规则“只有它自己时不重复列”导致整块空白；不是回滚（线上代码未变，图是 20:54 生成）。
- v21：①独立卡组块**至少列出自身**（`◆ 三幻魔 9`）；②同一组切片之间**不相邻的交集**也补一行图例（单环画面画不出边界阶梯，只能在图例体现）。
- 数据备注（21:00 快照）：`deck_pie.qualified` 不含 三幻魔（阈值 3 人）、`middle` 无 三幻魔 行、`混沌三幻魔` 的 `extras` 为空 → **当前没有可展示的 混沌∩三幻魔 交集**；20:56 快照曾有 2 人（混沌三幻魔、地机混沌三幻魔水晶机巧），随 roster 刷新掉出，属数据/系列口径变化，不是渲染回滚。
- 部署：`top100_pie b1a47c2e8e9e42db`、`statistics_pie_image 32be456b481df796`（RENDER_VERSION 21）、`statistics_portal.html e707b06c982d4b8f`；ygo-web 已重启；**ygo-qq 未再重启**（图片由网站生成并落盘，QQ 只读 `latest-pie/latest-legend`）。
- GitHub：`c081e76`（`delivery/query-perf-20261106`）。备份：`/root/pie-align-backup-v21/`（v20 三文件）。
- 文档：[`docs/wrapup/WRAPUP_PIE_LEGEND_20261107.md`](docs/wrapup/WRAPUP_PIE_LEGEND_20261107.md)（口径、架构、版本、验证、回滚、未做项）。
- mem2g 钩子：未动 `statistics_portal.py`，仍是 `3073f8d6…`（3 处钩子在）。
- **21:10 用户决定：不做交集/分类改造**（不把 三幻魔 强塞进 qualified、不改 0.5 均摊）。当前规则保持：`混沌三幻魔` 主字段=混沌，图例里不出现 混沌∩三幻魔；候选模块已从线上删除，`deck_pie.py` 未动（线上 `bf484097…`）。

### 2026-11-07 21:01 回放库卡组名实时刷新 + ZIP 目录带卡组（已重启）

- `replay_api`：新增 `_classification_revision()` / `_refresh_decks()`。结构索引照旧缓存；`stat_classification_state.revision` 变化时，同步用当前 `stat_builds`/`stat_build_series` 覆盖缓存里的 `deck`/`series`，不重建整索引、不返回旧名字。
- `_build_index` 的 view 增加 `build`，供按 build 回查当前卡组名；`folder_name()` 改为 `日期_玩家_卡组_vs_玩家_卡组`（卡组未知则省略），ZIP 内原始 `.yrp` 文件名和证据路径不变。
- 验证：Linux 临时副本 20 项测试通过（含“只改 deck_type + revision、没有新录像也能刷新”和目录名断言）；生产库只读实测 7853 场索引 6.4s，deck 覆盖 0.31s；13:44 场目录为 `20261107-1344_沐 风_轮回虫龙_vs_Sanae__烙印星辰`。
- 部署：`/opt/ygobot/bot/replay_api.py` sha256 `17ad811b053f9129…`；备份 `replay_api.py.20261107-210126`（`0d5604…`，1+2 初版）、`replay_api.py.20261107-205946`（`daeb…`，仅第 1 局改动）与 `replay_api.py.20261107-140728`（原始 `110c…`）。
- 重启：`ygo-replay-api` 21:01:35 重启，MainPID 853010，active，索引 7853 场/6.4s，`/replay-api/ping=401`（鉴权正常）。
- 备注：PC 端 `.yrp` 原始文件名仍是保存时的旧名字；下载 ZIP 的目录名与 `game.json`/`match.json` 用当前卡组名。PC 本地 `reference_decks.json` 未改（第 3 项未做）。
- 文档：[`WRAPUP_REPLAY_DECK_NAMES_20261107.md`](docs/wrapup/WRAPUP_REPLAY_DECK_NAMES_20261107.md)。

### 2026-11-07 14:36 饼图 `TypeError: bytes-like object required, not 'dict'` 已修复（我方覆盖导致）
- 现象：14:28:23 `前百饼图` → 14:28:26 回“处理失败：a bytes-like object is required, not 'dict'”。
- 根因：14:20 另一会话把 `top100_pie.render()` 改为返回 `(parts, payload)`（`parts={'pie','legend'}`），并把 `service._top100_pie_reply` 改成 `CardReply(text, image_urls=urls)`；本会话 14:27 部署 `service.py 95d75c88` 时**未 diff 线上最新**，把该改动覆盖回旧版 `base64.b64encode(blob)`，于是把 dict 当 bytes。
- 修复：恢复 `image_urls=urls` 双图分支；`service.py 0a295348…`，14:30:31 重启（MainPID 793810，active/online/health=200）。服务端直调 `top100_pie.render` 验证：`parts={pie:1765483, legend:445971}`、`covered 100/100`、`items 52`。
- 同步 GitHub `605d70f`：`service.py`、`top100_pie.py 4e28d762`、`statistics_pie_image.py 80184ce2`、`card_search.py e503e0a7`（四份均与线上 sha 一致）。
- 教训：**scp 前必须 diff 线上文件与本地暂存**；当时线上是 `f2bb6abc…`（含他人 14:20 改动），备份已存 `.bak-20261107-hint`，可用于复核。

### 2026-11-07 14:32 回退“延迟提示”：结果后再说生成中（已修复并重启）
- 现象：14:25:52 `前百饼图` → 14:26:00 已出两张图 → **14:26:02 才发**“前百饼图生成中，约几秒…”。
- 原因：结果消息发送占用 `OutboundGate` 锁约 9 秒（`api_error` elapsed 9137ms 后重发），延迟提示排在它后面；`_schedule_hint` 只保证“3 秒后发”，不保证“在结果前发”。
- 修复：删除 `_schedule_hint`/`_hint_tasks`，四处恢复“先提示、再处理”（与改动前一致）。`service.py` `95d75c88…`，14:27:47 重启，MainPID 792847，active/online/health=200，无 Traceback。
- GitHub：`404c966`（fix: revert delayed hint to keep order）。备份 `service.py.bak-20261107-hint`（`170d2be6…`）。
- 结论：`OutboundGate` 串行发送下，任何“后发”的补充消息都可能晚于结果；要合并消息必须先改发送排序，不能只加延时。

### 2026-11-07 14:25 饼图 v20 已推 GitHub 并重启 ygo-qq（机器人改取网站图）

- GitHub：交付分支 `delivery/query-perf-20261106` 提交 `196146f`（`fix(pie): legend 与网页逐项对齐（排序/交集/人头之和/独立卡组行）`），`ls-remote` 与本地一致；提交前三个文件与线上 `sha256` 一致（`top100_pie 4e28d762`、`statistics_pie_image 80184ce2`、`statistics_portal.html 3010ba01`）。
- `ygo-qq` 14:24:32 重启：MainPID 791429、`active`、NRestarts=0；journal 显示“NapCat 接口已连接，正在接收 QQ 事件”，随后 `send_group_msg` retcode 0、收到群命令；`bot.log` 无 Traceback。
- 机器人行为：`statistics_pie_image.render_parts` 先读 `data/cache/deck-pie/latest-pie.png` / `latest-legend.png`（0.08s），过期才本机请求 `8788/statistics/api/deck-pie.png` 由网站重算（2.27s），网站不可用才兜底自算。
- 观察期备注：本次重启是用户明确要求；后续仍按 `QQ_OBSERVATION_PERIOD_RULES.md`，不频繁重启、不换号。
- 回滚：代码回 `/root/pie-align-20261107-backup-v19/`（v18）或 `-v18/`（v17）；QQ 侧无需单独回滚（重启即加载对应文件）。

### 2026-11-07 14:22 图例「表头人数 = 各行之和」（v20，网页 + 图片同步）

- 现象：时黑表头 11 人，下面只列 8 人（纯时黑 5 + 绚岚 3）；差的 3 个是主字段为混沌的混合构筑（时黑混沌道化一座、时黑道化一座混沌、黑魔术时黑混沌）。无垢同样 24 vs 22。
- 规则：每个切片的图例列出**所有带该字段的卡组**（`deck_pie.outer` 中 `primary==字段` 或 `extras` 含字段），跨字段的行尾标 `∩主字段`；行之和 = 表头“参与人数”。“其他”表头改用切片人数（= 下面 parts 之和）。
- 结果（网页 DOM 与图片逐行一致）：无垢 24=24（9 行）、混沌 20=20（20 行+2 交集）、时黑 11=11（7 行）、三幻魔 10=10（3 行）、盈彩 6（无额外行）、其他 36=36（19 行）。
- 部署：`top100_pie 4e28d762f8527530`、`statistics_pie_image 80184ce27bf5f8a9`（RENDER_VERSION 20）、`statistics_portal.html 3010ba018ccdef7c`；ygo-web 14:21 重启、health=200；**ygo-qq 未重启**。
- 回滚：v18 → `/root/pie-align-20261107-backup-v19/`；v17 → `/root/pie-align-20261107-backup-v18/`（均含 html；html 免重启，两个 py 需重启 ygo-web）。
- 注意：html 静态缓存 `max-age=3600`，浏览器端 Ctrl+F5。

### 2026-11-07 14:16 图例补「独立卡组」的关联卡组（网页 + 图片同步，v18）

- 问题：三幻魔是 `kind=deck` 的独立切片，网页图例原先只显示标题；「混沌三幻魔」「混沌三幻魔水晶机巧」主字段是混沌，只出现在混沌块，三幻魔块看起来是空的。
- 改法（网页与图片同一规则）：独立卡组块列出所有“带该字段”的卡组（`deck_pie.outer` 中 `name==切片名` 或 `extras` 含切片名）；只有它自己时不重复列（盈彩月夜保持只有标题）。
- 结果：三幻魔 10人·8% 下列 `◆ 三幻魔 8`、`· 混沌三幻魔 1`、`· 混沌三幻魔水晶机巧 1`（合计=10）；网页 DOM 与图片逐行一致。
- 部署：`top100_pie 575c55860db6199a`、`statistics_pie_image 7a32eb6b13eea809`（RENDER_VERSION 18）、`statistics_portal.html 1452d88c575143c0`；ygo-web 14:16 重启、health=200；**ygo-qq 未重启**。
- 备份：`/root/pie-align-20261107-backup-v18/`（top100_pie + statistics_pie_image + statistics_portal.html）。
- 注意：html 是静态文件（`max-age=3600`），浏览器端要 Ctrl+F5 才能看到新图例。
- 回滚：拷回 `backup-v18` 三个文件（html 逐请求读盘免重启；两个 py 需重启 ygo-web）。

### 2026-11-07 14:12 前百饼图与网页逐项对齐（v17；网站生成并保存饼图+图例，机器人只取图）

- 差异与修复（只改 `top100_pie.py`、`statistics_pie_image.py`，网页端代码未动）：
  1. 切片顺序：网页按人数降序（时黑 9.5% 在 三幻魔 8% 前），图里原先沿用后端顺序 → 改为同款排序（人数降序、同人数按名称、「其他」最后）。
  2. 交集阶梯：网页只认“primary + 恰好一个 extras”的相邻对（混沌∩时黑），图里原先多认 extras 且补到右侧 → 对齐后 混沌 同时有 ∩无垢、∩时黑，三幻魔/时黑不再多出交集行。
  3. 图例人头：网页对「其他」也用“参与字段的玩家数”（当前 50人），图里原先用切片人数 → 改为全量参与人数；图例六段与网页逐行一致。
  4. 视觉：交集改为真正的阶梯边界（不再是白线叠在直边上）、标签 14px/600/#173529 贴环、卡图压暗 0.22、三栏按网页 CSS columns 平衡切栏（无垢｜混沌+时黑｜三幻魔+盈彩+其他）、中心“100”与副标题不再重叠、脚注紧跟图例。
  5. 架构：`render_from_roster` 生成后同时保存 `latest.png`（整图）、`latest-pie.png`（饼图 1600²）、`latest-legend.png`（图例 1600 宽）与 `latest.json`；机器人 `render_parts` 直接读这两张，超 10 分钟才本机请求 `127.0.0.1:8788/statistics/api/deck-pie.png` 让网站重算，网站不可用才兜底自算。实测：命中 0.08s、过期刷新 2.27s。
- 部署：`top100_pie a9daa3e0408ef9c0`、`statistics_pie_image bf65ab41feb7fb84`（RENDER_VERSION 17），备份 `/root/pie-align-20261107-backup/`；ygo-web 14:09 重启、health=200；**ygo-qq 未重启**（仍跑旧代码，下次重启后按新逻辑取图）。
- 顺带修：`data/cache/deck-pie/latest.json` 原为 root 所有，ygo 写不进导致元数据停在 13:38；已 `chown -R ygo:ygo` 该目录。
- 核对（14:12 同一份 roster）：接口图与网页 DOM 图例逐项一致——无垢 24人·23%（7 行）、混沌 20人·17.5%（20 行+2 交集）、时黑 11人·9.5%（◆时黑5 + 3）、三幻魔 10人·8%、盈彩月夜 6人·6%、其他 50人·36%（19 行）；分栏与网页相同。
- 回滚：`cp -a /root/pie-align-20261107-backup/* /opt/ygobot/bot/ && chown ygo:ygo /opt/ygobot/bot/{top100_pie,statistics_pie_image}.py` 后重启 ygo-web。

### 2026-11-07 14:10 回放库对局卡组名改取第 1 局（已随 21:00 重启生效）

- `replay_api.ReplayStore._player_deck` 从“最后录到的一局”改为“第 1 局优先，第 1 局没名字再顺延到下一局”，与玩家页 `match_deck_names` 一致；解决同一场第 1/2 局换 Side 后回放库显示不同卡组名。
- 验证：Linux 临时副本 19 项测试通过；用生产库只读重算，09:40 场显示第 1 局“阿不思轮回虫龙”，11-06 场显示第 1 局“烙印轮回虫龙”。
- 部署：`/opt/ygobot/bot/replay_api.py` sha256 `daeb2f416798a1b9…`，备份 `/opt/ygobot/data/backup/replay_api.py.20261107-140728`；21:00 已随 1+2 重启加载，当前文件为 `17ad811b053f9129…`。

### 2026-11-07 13:45 饼图交集改为网页同款“阶梯边界线”，图例人头按参与玩家数

- 圆环卡图连续；相邻交集（如 混沌∩时黑）在边界画白色阶梯线（内段/外段角度错开、b0 处横拐），与网页观感一致。
- 图例人头：按“参与该字段的玩家数”（primary 或 extras 命中），时黑 11人 · 9.5%；「其他」按切片人数 32。
- 百分比保留两位小数；交集仅按相邻对画线/列图例。
- 部署：	op100_pie.py、statistics_pie_image.py v15、deck_pie.py；ygo-web 已重启；ygo-qq 未再重启（需重启才加载新图）。
### 2026-11-07 13:35 图例人头按“参与字段的玩家数”统计

- 时黑：11 人（前百中含时黑字段的玩家数）· 9.5%（交集均摊后的百分比）；其他切片同理。
- 其他切片人头仍按切片人数（32 人），不参与字段联动统计。
- 部署：	op100_pie.py、statistics_pie_image.py v13；ygo-web 已重启。
- ygo-qq 仍是上一版进程；要看到这张图需再重启一次（风控中，等确认）。
### 2026-11-07 13:30 饼图：连续圆环 + 5 字交集线 + 交集人数均摊小数

- 圆环不再按交集挖缺口（消除“时黑缺一块”）；交集改为白色「5」字折线叠加。
- 交集人数按命中切片均摊（2 个 0.5、3 个 1/3），百分比保留两位小数（时黑 9.5%、烙印 7.5%）。
- 三幻魔的「混沌∩三幻魔」图例行：取决于两片是否相邻；当前后端顺序不保证相邻，需再定排序规则。
- 部署：	op100_pie.py、statistics_pie_image.py（v9）、deck_pie.py；ygo-web 已重启，ygo-qq 未再重启。
### 2026-11-07 13:15 饼图收尾：网站生成两张图，QQ 一条消息发两张

- 网站 `/statistics/api/deck-pie.png` 用网页缓存 roster 出整图，缓存 `latest.png` + `latest.json`（元数据）；相邻交集（含 混沌∩时黑）由图数据补齐。
- QQ `statistics_pie_image.render_parts` 拆成饼图（1600×1600）与图例（1600 宽），`qq._send_message` 支持多图，一条消息发两张。
- 部署：`statistics_pie_image a4c89a2e`、`top100_pie ab64027d`、`service f2bb6abc`、`qq 98411c5a`、`card_search e503e0a7`；ygo-web、ygo-qq 均已重启（qq PID 764582，online，journal 无异常）。
- 文档：WRAPUP §4.10；GitHub 随本次提交。

### 2026-11-07 13:10 QQ 前百饼图拆成两张图（饼图 + 图例），均由网站生成

- `statistics_pie_image.render_parts`：把网站整图拆成 `pie`（放大到 1600×1600）与 `legend`（宽 1600）两张 PNG；QQ 一条消息发送两张图。
- `qq._send_message` 支持 `image_urls` 多图；`CardReply` 增加 `image_urls`；`service._top100_pie_reply` 组装两张图。
- 部署：`statistics_pie_image`、`top100_pie`、`service`、`qq`、`card_search`（备份 `/root/last-qq-two-pies-backup`）；ygo-qq 已重启（PID 760556，online，journal 无异常）。
- 预览：`workflow-results/qq-single-pie-20261107/qq-pie-only.png`、`qq-legend-only.png`。

### 2026-11-07 13:00 饼图图片由网站生成并缓存，QQ 只取图

- 新增 `statistics_pie_image.py`（整图：上半饼图/下半图例，各 50%，按 payload hash 缓存 `data/cache/deck-pie/latest.png`）；门户 `/statistics/api/deck-pie.png` 返回该图。
- `top100_pie.render` 改为调用 `statistics_pie_image.render`，不再自己画图；首次约 5.5s，命中缓存毫秒级。
- 部署：`statistics_pie_image c3a3ae24`、`statistics_portal c38402f9`、`top100_pie 0c9ecffb`（备份 `/root/last-deck-pie-image-backup`）；ygo-web 与 ygo-qq 已重启（web 200，qq online，PID 758464）。
- 文档：WRAPUP §4.9；GitHub 随本次提交。

### 2026-11-07 12:35 QQ 前百饼图：图下明细图例 + 同卡图小类合并

- `top100_pie._render_single_payload`：画布 1600×1500，饼图下方新增三列明细（每个切片的成员卡组/交集/其他 parts）；相邻且卡图相同的小类合并为一块，只贴一次图、不画中间白线；顶部保留一行统计图例。
- 部署：`top100_pie.py cdb76866`；清 `data/cache/top100-pie/*` 后重启 `ygo-qq`（PID 747298，online，NRestarts=0，journal 无异常）。
- 预览：`workflow-results/qq-single-pie-20261107/qq-single-pie.png`；文档 WRAPUP §4.8 已更新。

### 2026-11-07 12:30 QQ「前百饼图」改单环 + card_series 成员结构修复

- `top100_pie.py` 新增单环渲染（用 `deck_single`：人数降序、其他最后、交集均摊百分比、大类内小类嵌套）；旧双环作为回退。
- 修复 `card_series._compute` 的 `series_membership` 由 list 改为 dict（导致 dashboard 偶发 AttributeError/500 的根因）。
- 部署：`top100_pie.py 1eb16f00`、`card_series.py d04dc012`；清 `data/cache/top100-pie/*` 后重启 `ygo-qq`（PID 745274，state=online，NRestarts=0，journal 无异常）。
- 文档：WRAPUP §4.8；GitHub 随本次提交。

### 2026-11-07 12:25 饼图排序简化 + 交集人数均摊

- 排序：人数降序、「其他」最后；交集不再影响排序（`statistics_portal.html`，静态已部署）。
- 均摊：`deck_pie.single_ring` 按“卡组字段命中的大类切片数”均分人数（2 个 0.5/0.5，3 个各 1/3）；落在其他/未成片的不均摊，总和仍 100。
- 当前线上：无垢大艺术 20、混沌 16、时黑 10、三幻魔 9、烙印 8、盈彩月夜 6、其他 31。
- 部署：`deck_pie.py 311bf237`（备份 `/root/last-pie-split-backup`）；清 last-success + 重启 web 后生效。
- 文档：`docs/wrapup/WRAPUP_WEB_LATENCY_20261107.md` §4.6。

### 2026-11-07 11:50 安卓端容量上限与带宽结论（只读，未发压）

- 对象：线上实际是 **v2.0**（`戏王版权局-v2.0.apk`，versionCode 20、debug；dex 里 UA 固定 `MoeCardQuery/1.3`、`MoeCardWatch/1.2`，1.9.1 会写 1.9.1 但日志里没有）。GitHub `usertools_android` 最新仍是 1.9.1（`6c17e4e`），落后一个版本。v2.0 新增 App 内 `/replay-api` 录像库和 `RosterCache` 客户端缓存；签名 `49c5c9ec…` 与 1.9.1 测试包 `c271c797…` 不同，不能覆盖安装。
- **上限数量**：查询同时 **1 人**（2 人开始明显失败；1 IP/分钟 503 占 16.7%、2 IP/分钟 44.3%）；观战 **30–50 台**；录制 **8–10 路**；录像下载 **1 路**（200 KiB/s 桶占出口 53%）。
- **带宽不是瓶颈**：24h 查询 3.87 MB、8787 41.5 MB（其中 watch-api 22.7 MB）；峰值一分钟出口 2.45 MB ≈ **327 kbps = 3 Mbps 的 10.9%**，全天平均 4.2 kbps；gzip 后 top100 15.2 KB（传输 0.04 s）。
- **真正瓶颈**：① swap 已用 1004/2047 MB、PSI full avg300 15.6%、web `memory.high` 事件 31,983；② roster 今天 118 次、p50 30.5 s / p90 91.3 s，全程占 `_query_compute_lock`，其他重查询等 8 s 后 503（43 B）。
- 结论：先加内存（2C4G）并把 roster 移出全局锁；带宽 3 Mbps 不动，触发条件见文档。动作排序、分级压测方案（1/2/4 并发、中止线）、证据见 `docs/topics/STRESS_ANDROID_20261107.md`。
- 12:30 用户确认**不能升配、内存固定 2 GB**：已补 §5.2 替代方案（先 `MemoryHigh=480M/Max=560M` + zram 1G lz4 止 swap 抖动；本周再做 roster 预计算到文件 + `malloc_trim`）。实测 web 439 MB 常驻 + 369 MB 换出、`high` 事件 60,957、iowait 73–81%（另一会话 250 MB 测试在跑时）。
- 12:45 2 GB 补丁包 `stability/mem2g-20261107/` 已写好、**未应用**（另有会话在改代码，包内带 hash 门）：`01-memory.sh`（MemoryHigh 480/560、collector OOM 保护、1 GB zram）、`02-roster-precompute/`（脚本 + 4 分钟 timer，只新增文件）、`03-apply.py`（portal 读预计算文件 + `malloc_trim`，基线 `e8d77d63…` → `1cfb75c6…`）。生产 dry-run：roster 18.3 s / 76.6 KB / 峰值 RSS 227 MB；`03-apply.py --dry-run` 通过。生产文件是 CRLF，**不要用 patch/git apply**。
- 14:26 **A 已应用**（用户批准）：`/etc/systemd/system/ygo-web.service.d/zz-mem2g.conf`（MemoryHigh 480M、MemoryMax 560M、OOMScoreAdjust 200）、`ygo-collector.service.d/zz-mem2g.conf`（-500）、zram 1G lz4 prio 100（保留 2G swapfile）。15 分钟：zram 104–178 MB、swapfile 683→643 MB、available 157→约 400–600 MB、PSI some 0–4%、si/so 3–4 MB/s→0–0.5 MB/s、0 OOM/0 重启、四服务 active、8787/8788=200。踩坑：`set-property` 后 `daemon-reload` 会被 `memory.conf` 改回 420/500，改 `zz-` drop-in 生效；`OOMScoreAdjust` 只能写 `/proc/<pid>/oom_score_adj`。web 在 roster 期间仍摸到 480M 上限（473+160 MB swap），待 B。回滚 `bash /root/mem2g-20261107/01-memory.sh --rollback`。
- 15:00 **B 已应用**：`/opt/ygobot/tools/roster_precompute.py` + `ygobot-roster-precompute.timer`（4 分钟、nice 10、MemoryMax 800M），每次 3.5–38.7 s 写 `data/cache/roster.json`；portal 补丁按另一会话 15:00 的新基线 rebase（新增 `/statistics/api/deck-pie.png`，内部也调 `_roster_reply()`），`a4e2552b…` → `3073f8d6…`，15:01 重启 ygo-web（PID 800405，NRestarts=0）。验证：roster 200 且 `X-Statistics-State: precomputed`；15:00 后 web 的 roster 计时 **0 条**；deck-pie.png 200（814 KB，复用预计算）；15:00–20:50 查询 503 共 **7 次**，全部 deck-detail，无 roster 相关（对照 11 点 34 次/107）。web 379–479 MB + swap 111–208 MB，max/OOM 事件 0，仍常贴 480 high（card-report 12 s 级）。回滚：`systemctl disable --now ygobot-roster-precompute.timer` → `python3 /root/mem2g-20261107/03-apply.py --rollback` → 重启 web。
- 22:26–22:33 **受控压测（1/2/4 用户）**：测试账号 `90000000001`（测完已 disable），回环 8443、按安卓 1.9.1 序列（top100→pie→decks→replays→card）。4 用户阶段：156 请求、153×200、3×503（replays 单飞，7.7%）、出口 **10.53 MB/90 s = 0.94 Mbps**（卡牌 9.74 MB，占 92%）；available 387–648 MB、web ≤429 MB、load ≤3、PSI full ≤8，未触发中止线。top100 15 KB/19–166 ms、pie 3 KB/24 ms、decks 60 ms、replays 47 ms；**card 原始 2,112,492 B / gzip 607,961 B，其中 `metrics.samples` 1,774,266 B（6,645 条逐局记录）**；card 冷算 8 s、缓存后 0.3 s；58 次卡牌里仅 10 次带完整 metrics，其余 details-only（311–507 B）。结论：内存/CPU 在 4 用户无压力；按卡牌 0.87 Mbps/4 人外推，约 12 个翻卡用户打满 3 Mbps。详见 `docs/topics/STRESS_RESULT_20261107.md`，证据 `workflow-results/stress-20261107-2230/stress.json`；压测脚本 `stability/mem2g-20261107/query_stress.py`。建议先裁 `metrics.samples`（需确认口径）+ 卡牌缓存头 + deck-detail 等待。
- 2026-11-08 22:29 **卡牌 samples 已截断（生产，只重启 web）**：`statistics_portal.py` 的 `card-metrics` 默认只留最近 200 条 + `samples_truncated:true`，`statistics_card_metrics.js` 加 `full=1`；安卓端不读 `samples`，**未改包**。实测 `/query-api/card/45141013` gzip **607,961 → 33,452 B**（18×），raw 2.11 MB → 251 KB，`by_deck`/`investment` 不变；网页 full=1 仍全量（7,843 条 / 2.45 MB）。版本 portal `df6f8d50…`、js `46957a3a…`；备份 `data/config-backups/card-samples-20261108/`；回滚 `python3 /tmp/04-card-samples.py --rollback` + 重启 web；浏览器需 Ctrl+F5。`docs/topics/STRESS_RESULT_20261107.md` §6、`docs/topics/QUERY_API.md` 变更记录已更新。
- 2026-11-08 22:47 **卡牌 investment 省略（生产，只重启 web）**：portal 的 `card-metrics` 在 `full=1` 或浏览器 UA 时才计算/返回 `investment`；query_core 用 `Python-urllib`，App 路径省掉 76 KB 和 `player_investment`。实测 slim 180 KB / 带 investment 250 KB，`by_deck`/`samples` 不变。版本 portal `ffa0ce7d…`；备份 `data/config-backups/card-investment-20261108/`；回滚 `python3 /tmp/05-card-investment.py --rollback` + 重启 web。**同时暴露既有问题**：`card-metrics` 单次 28–48 s，超过 query_core `PortalClient(timeout=8.0)`，App 侧 `metrics` 变 null（311 B）；压测 10/58 带回 metrics 同源。建议先加 portal 结果缓存（只改 web），或把超时提到 20–30 s（需重启 collector）。测试账号 90000000001/2/3 均已 disable。
- 2026-11-08 23:05 **card-metrics 进程内缓存（生产，只重启 web）**：portal 新增 `_card_metrics_cache`（按 `parsed.query`，TTL 600 s，32 条/12 MB，单条 3 MB），命中直接返回；冷计算后 `_trim_heap()`。实测 portal 冷 **10.4 s → 0.01 s**；App 卡牌 **0.60 s / 30,212 B gzip，metrics 有值**（此前 null/311 B），第二次 0.02 s；网页 full=1 6.2 s / 2.48 MB。版本 portal `17a655cd…`；备份 `data/config-backups/card-metrics-cache-20261108/`；回滚 `python3 /tmp/06-card-cache.py --rollback` + 重启 web。边界：TTL 到期后的第一个请求仍约 10 s（>query_core 8 s），那一个用户会看到 null；可把 TTL 提到 1800 s 或降 `card_query` 耗时。测试账号 90000000004 已 disable。
- 2026-11-08 23:20 **card_query 提速（根治 8 s 超时）**：`top100.eligible_views` 把“录像文件是否存在”结果与 `stat_files→rel_path` 映射缓存 60 s（原每次 ~8.4k 次 stat）；`card_statistics.query` 在无 `opponent_types/opponent_series` 时跳过对手行查询（省 ~1.6 万行）。实测 `card_query` 6.4 → **1.8–2.6 s**，portal 冷 10.4 → **6.85 s**（低于 query_core 8 s），App 卡牌 0.05 s / 30,696 B gzip / metrics 有值、samples 200、by_deck 93、无 investment。输出不变：candidate 9,305 / samples 9,302；对手筛选 exact-full 404、contains 1,267、无筛选 9,305。版本 `top100.py 438062dc…`、`card_statistics.py 7554146d…`；备份 `data/config-backups/card-speed-20261108/`；回滚 `python3 /tmp/07-card-speed.py --rollback` + 重启 web。边界：刚重启、alive 缓存为空时首次仍可能 7–12 s（web 启动 roster 预热会填上），portal 600 s 缓存兜后续。测试账号 90000000005 已 disable。
- 2026-11-08 23:35 **收尾 + 上传**：新增 `docs/wrapup/WRAPUP_MEM2G_20261108.md`（A/B/C/D 四步、实测、线上版本、回滚、遗留），`docs/INDEX.md` 与 `docs/topics/QUERY_API.md` 变更记录已补。GitHub master 已推 `431b7af`（`perf(stats): 2GB 内存治理与安卓查询性能收尾`）：只含本会话改动（`eligible_views` 文件存在性缓存、跳过对手查询、`card-metrics` 缓存、`samples` 200、app 路径省 `investment`、压测脚本、`stability/mem2g-20261107/`、三份文档）。**未包含**另一会话的 `card_report_precomputed_scope/_precomputed_card_report/_precomputed_build`（production 已部署、master 暂无），避免抢他们的在途改动；其 `statistics_portal.py` 版本需按 `MERGE_FOR_PIE.md` 合并本会话的 6 处钩子。
- 2026-11-08 23:10 **「当月历史」一并上传 + 收尾文档**：把另一会话未推的 `809a3b4`（`feat(qq): 当月历史`）cherry-pick 成 `0632056` 推上 master（作者保留，6 文件 +366/−87）；新增 `docs/wrapup/WRAPUP_PLAYER_HISTORY_20261108.md`（口径、改动、10 项单测 9 过 1 跳过、线上四文件 blob 一致、22:29:22 部署 + 22:29:36 重启、0 Traceback、回滚与观察期注意），INDEX 已加行，文档提交 `c2e6029` 已推。master 现为 `c2e6029`。
- 未做：未发压、未重启、未改配置、未签发测试账号；11:18–11:41 另一会话在剖析，本轮只读采样。



### 2026-11-07 21:10 冷构筑调度候选（未部署）+ 改前对照（含一次作废记录）

- **作废记录**：15:00–15:08 的 roster 对照期间，另一会话于 **15:01:43 部署并重启** `ygo-web`（PID 790697→800405，`statistics_portal.py a4e2552b`→`3073f8d6`，`statistics_refresh.py` 未变），按约定该次对照作废。该版本把 roster 改为独立进程预计算（`data/cache/roster.json`、`ygobot-roster-precompute.timer` ~4 分钟、`PRECOMPUTED_ROSTER_SECONDS=900`），web 内 roster 计算次数已为 0，原「roster 堵构筑」场景不复存在。
- **有效对照（当前基线 21:02，无部署/重启）**：触发 `card-report` 503@1 036 ms；1 s 后冷构筑 `久 远` **503@4 021 ms**；`card-report` 37 740 ms 完成；MemAvailable 363→334 MB、`memory.high` +329。15:01 前后 `/api/build`：42 次/18 个 503 → 28 次/8 个 503（roster 已移出，card-report 等仍占单 worker）。
- **候选** `stability/sched-deck-detail-20261107/`：只改 `bot/statistics_refresh.py`（基线 5935234f、候选 5648020e）。冷 `deck-detail`（无任何 ≤30 分钟结果）不进单 worker 队列，在请求线程内单飞计算；全局最多 +1 并发、`MemAvailable<200MB` 回落队列、失败 30 s 冷却；缓存键/TTL/口径/响应不变。
- **本地验证**：`py_compile` OK；`test_deck_detail_inline` **11 项全过**（含 worker 忙 1.2 s 时冷构筑 200 且 <0.9 s、同 key 单飞、slot 占用回落、其他 kind 仍排队、内存守卫、异常不落缓存）。
- **未部署、未重启**；部署与回滚步骤、改后验收（同一 card-report 场景：冷构筑应由 503@4 s 变为 200、<4 s，并记录 swap/memory.events）见包内 README。线上 hash 期望 `5648020e…`。
- 边界：不处理 card-report 自身首次 503；`rank_scope complete=false` 仍为统计完整性遗留，不得跳过核验。

### 2026-11-07 12:45 roster 阶段分解补测（只读，未改代码/未重启）

- 窗口 12:26–12:27：load 1.3–1.7、MemAvailable 736–858 MB、无录制、WAL 128 MB；独立只读进程（不在 ygo-web cgroup）单次 `D.query`，分阶段 wall/CPU/SQL + 语句级计时。
- **计算 ≈4.8 s**（两次 4.91/4.82 s）：`eligible_views` 3.4–4.3 s（其中 inherit 1.2–1.6、series annotate 0.2–0.5、主 SQL+4 个诊断 COUNT 1.2–2.9）；`deck_pie` 0.5–1.3；JSON 0.00。**网络核验 0.00（本次 100 人都有名次）、文件检查 0（roster 走 check_files=False）、锁等待 0**。`deck_images` 过期单标签 0.07 s，不是主因。
- **30 s p50 的归因修正**：`sar -S` swap 25.7%（00:10）→ **50.0%（12:20）**、`sar -W` 250–1000 页/秒；systemd 对旧进程记录 **420.9 M 内存峰值 + 510.5 M swap 峰值**（正好压 `MemoryHigh=420 MB`）、旧进程 `memory.events high=29 126`；12:22–12:27 三次重启（**非本会话操作**）后 swap 21%，同一份 roster 降到 6.4–10.2 s。我的进程 RSS 145–165 MB、不受 cgroup 约束，故稳定 4.8 s。
- 结论：roster 的 30 s 是**换页/内存回收等待**，不是 SQL、网络核验或锁；算法级优化会被换页噪声淹没。第一轮「构筑不点两次」需**同时**降低后台重算触发/占用并加入 swap 与内存峰值验收；WAL 与 swap 分开看（重启后 WAL 315→128 MB，checkpoint 追上）。
- `rank_scope complete=false` 继续单列为统计完整性问题，不得跳过核验提速（冻结口径）。
- 证据：`workflow-results/web-perf-audit-20261107/README.md` §0.5；脚本 `srv_roster_profile.py`、`srv_deck_images.py`、`srv_roster_corr.py`、`srv_roster_io.py`、`srv_cgroup.py`。

### 2026-11-07 11:45 网页耗时只读实测（未改代码、未部署、未重启）

- 范围：页面/静态资源 15 项、轻中接口 12 项、重接口函数级复算 5 项（card-report 100/200、matrix、recordings、deck-naming），并汇总当天 244 条 `statistics-query-timings` 与近 3 h 访问日志。
- 关键结果：页面与资源 7–206 ms、gzip 64–75%（无需再动）；**roster p50 30.5 s（117 次/11.5 h，max 126 s）**、matrix p50 15.8 s、card-report p50 7.8 s；`player-search` **41 s**、`/api/groups` **36 s**、`/api/deck-naming/groups` **25.5 s** 均无缓存/无计时记录。
- 失败：近 3 h 410 次请求中 29×503；近 40 min 13×503 **全部是 `/api/build`**（排在 30 s roster 计算后 4 s 超时），另有 3 次 deck-detail 8.0 s 失败。
- 流程：card-report 200/200 8.4 s 中 `eligible_views` 占 **5.9 s**（inherit 1.9、filter 1.2、其余含 2 次 `stat_views` 全表扫），32 桶一次取数仅 1.9 s（合并已实现）；matrix 冷进程 26.6 s 中 series 缓存加载 12.9 s。
- 环境：WAL 205→**256→315 MB**（约 5 MB/分钟）、`wal_autocheckpoint=1000`、外部 PASSIVE checkpoint 仅推进 34 161/52 113 帧；`memory.events high=29 126`、oom=0；IO `full avg300≈35%`。每次 `_query_reply` 的读事务覆盖整个计算（30 s 级），与 WAL 膨胀吻合。
- 判定（详见证据）：#3 用户优先/轻请求不进重队列 **最先做**；#5 长事务高价值；#2 方向应是降重算频率而非扩缓存；#1 只做「资格阶段去重」，动 32 桶收益≈0；#4 前端 stale/重试已实现。
- 干扰说明：测试本身使 load 1.65→5.21、MemAvailable 510→329 MB；13 次 build 503 中 1 次为探针造成，其余为真实页面请求。
- 回滚：无（未改任何代码/配置/服务）。证据与复现脚本 `workflow-results/web-perf-audit-20261107/`。

### 2026-11-07 11:27 已重启上线：保密命令/延迟提示/周报/一次性重发许可全部生效
- 11:25:42 按用户要求直接重启（未等静默窗口），先停掉 `tools/qq_restart_waiter.py`；`ygo-qq` active，MainPID 723934，`state=online`，`/health=200`，探测环境变量仍在，重启后群消息发送成功（retcode 0），journal 无 Traceback。
- 生效内容：①群内裸发 `开通查询`/`令牌分发` 不触发、名单外私聊/@ 后静默；②名单外 `帮助` 隐藏 `统计`/`统计对局`/`观战设备`/`开通查询`/`令牌分发`；③慢命令 3 秒内完成只发一条结果；④群内私聊失败给本人一次 10 分钟有效的私聊重发许可；⑤周报 timer 每周一 09:00。
- 线上摘要：`qq.py 04481eaf`、`service.py 170d2be6`；备份 `qq.py.bak-20261107-conf`、`service.py.bak-20261107-conf`（回滚到 `qq 06169c23` / `service 97a6af02` 前状态）。
- GitHub：`4f64c22`、`7bd6549`、`0484b84`、`2e49a3e`（收尾文档），`ls-remote` 与本地 HEAD 一致。
- 文档：`docs/archive/QQ_CONFIDENTIAL_AND_HINTS_20261107.md`（已标“已上线”，含验证与回滚）。
- 待观察：名单外静默、帮助过滤、一次性重发许可需真实群/私聊操作确认；慢命令 3 秒阈值为固定值。

### 2026-11-07 11:20 保密命令/延迟提示/周报已部署，等待静默窗口重启（未重启）
- 已上线文件（未重启，旧进程 MainPID 707404 仍跑 10:37 代码）：`qq.py` `04481eaf…`、`service.py` `6ba03f48…`；`py_compile` 通过；备份 `qq.py.bak-20261107-conf`、`service.py.bak-20261107-conf`。
- 内容：群内裸发 `开通查询`/`令牌分发` 不再触发；名单外私聊/@ 后均静默；名单外 `帮助` 隐藏 `统计`/`统计对局`/`观战设备`/`开通查询`/`令牌分发`；慢命令 3 秒内完成只发一条结果，超时才补“处理中”（`_schedule_hint` 已确认在线上文件里）。
- 周报：`ygobot-qq-weekly.timer` 已 enable，每周一 09:00 跑 `/opt/ygobot/tools/qq_weekly_report.py`；已试跑一次：`近7天 账号离线 2 段/55.2 分钟；接口断连 10 段/119 分钟；发送 1177；命令 762`。
- 重启方式：`tools/qq_restart_waiter.py` 常驻等待「连续 300 秒无 command_start/reply_queued/reply_complete」后 `systemctl restart ygo-qq`；marker `data/logs/qq-restart-waiter.json`。11:10 启动后多次被零散命令重置，至 11:19 仍未触发。
- GitHub：`4f64c22`（qq.py/周报/等待器/文档）、`7bd6549`（每日一卡/概率 + service 合并提交）。`ls-remote` 与本地一致。
- 文档：`docs/archive/QQ_CONFIDENTIAL_AND_HINTS_20261107.md`。重启后按该文档 §5 五项验证。

### 2026-11-07 11:15 保密命令收紧候选（未部署，需与 ygo-qq 待重启项协调）
- 需求（用户）：`开通查询`、`令牌分发` 群里**必须 @**；保密名单外**不做任何反应**；名单外 `帮助` 不出现这两项。
- 候选 `stability/qq-confidential-20261107/`：`qq.py`（免@路由加 op 例外）+ `service.py`（`help_text` 同时过滤两行；`query_enroll` 私聊改 `return None`；`watch_token` 入 handler 前判名单静默）。基线 `qq.py 06169c23…`、`service.py 97a6af02…`，`py_compile` 通过，diff 见包内两个 patch。
- **未部署、未重启**。注意：`service.py 97a6af02` 正是上方 11:05 条“每日一卡/概率”待重启的版本，本次候选已包含其改动；谁先重启 `ygo-qq` 会同时激活两者，部署前需确认重启归属，避免两次重启。
- 验证计划（部署后人工 5 项）：名单外私聊/群内裸发/@后发均无回复；名单外 `帮助` 无这两行；名单内行为不变。回滚见 README。

### 2026-11-07 11:05 每日一卡 + 概率运算（已装线上，ygo-qq 未重启）

- 需求：① 每日一卡＝随机一卡换皮，按 QQ 号固定一天；② `概率运算 40 5 5 1`＝40 张里 5 张 A、抽 5 张至少中 1 张的概率；③ 两个命令的帮助都要写清楚用法。
- 新增 `bot/daily_card.py`（`data/daily-cards.sqlite3`，主键 `user_id+北京日期`，只留今天/昨天，抽卡失败不落库）、`bot/probability.py`（超几何分布＋参数校验＋期望值）。
- 接线：`card_extras.py` 加 `daily_card`（`每日一卡｜YYYY-MM-DD（北京时间）`＋原查卡详情/卡图，sqlite 异常单独文案）；`commands.py` 加两条指令解析；`service.py` 用 **QQ 号**（非群会话键）分派每日一卡、`probability` 的 `ValueError` 转用户提示；`help.py` 每日一卡写清「按QQ号固定一天／群聊私聊换群同一张／北京时间0点换」，新增【🎲概率】段含参数顺序与示例。
- 测试：新增 `tests/test_daily_card.py` 14 项＋`tests/test_probability.py` 7 项；线上同版本 Python 3.12 全部通过；`test_card_extras` 13、`test_bot` 20 通过；`test_groups` 2 项为既有失败（改前同样失败，原因是“录像”慢命令提示未同步）；Windows 全量套件改前/改后失败集合逐条一致（86 项，环境/过时测试）。
- 部署（**未重启**，按要求由维护者在另一个对话重启）：备份 `/opt/ygobot/data/config-backups/daily-card-20261107-105738/`；6 个文件 `install -o ygo -g ygo -m 644` ＋ 服务器 `py_compile`；线上 hash 前 16：daily_card 4819eccf、probability b9e10434、card_extras e756f1cc、commands 1b4130cd、help 26ee67d3、service 97a6af02。
- 线上只读校验：`parse_command` 两条映射、帮助 3 行新文案、假卡库跑部署后 `BotService`（同 QQ 跨群/私聊同卡、换日换卡、重启不重抽）全过；`ygo-qq` MainPID 707404（启动 10:37:34）、NRestarts=0、qq-status=online、8787/8788 health 200 —— 新代码尚未被加载。
- 回滚：恢复备份 4 个文件 ＋ `rm bot/daily_card.py bot/probability.py` ＋ 重启 `ygo-qq`；完整步骤见 `docs/wrapup/WRAPUP_DAILY_CARD_PROBABILITY_20261107.md`。
- 交付分支：`delivery/daily-card-20261107`（基于 `1bd0852`），本地提交 `d15b97c`；**未推送**——本机无 GitHub 凭据（`could not read Username`），有凭据后 `git push -u origin delivery/daily-card-20261107` 即可。
- 证据：`workflow-results/daily-card-20261107/`（全量套件前后日志、两个新测试日志、`prod-check.py`、`verify-installed.py`、`deploy-final.sh`）。

### 2026-11-07 10:50 保密群内「开通查询」「令牌分发」改为私聊回复

- `service.py`：`on_qq_event` 在“保密名单群”收到 `query_enroll` / `watch_token` 时，先在后台算出结果，再用 `send_private` 只发给指令发送者；群里不回显。私聊发送失败才在群里提示“私聊发送失败，请私聊我重发一次”（不含任何码/令牌）。
- `handle_text`：保密群内 `开通查询` 不再返回“请私聊我发送”，而是直接执行开通/重发逻辑并把结果交给上面的私聊通道；名单外群维持静默。
- `help.py`：两条帮助改为“保密群内发送，结果私聊”。
- 部署：`bot/service.py af121452`、`bot/help.py ef3dbef6`（备份 `/root/last-qq-private-reply-backup`）；已按用户确认于 10:37 重启 `ygo-qq`（PID 707404，`qq-status=online`，NRestarts=0，journal 无异常，NapCat 已连接并接收事件）；新逻辑生效。

### 2026-11-07 10:40 AGENTS.md 重写：面向新对话与 GitHub 协作者

- 工作区 `AGENTS.md` 重写为「项目入口 / 接手顺序 / 硬性规则（观察期、冻结、部署安全、验证）/ GitHub 协作约定 / 目录与命令 / 维护」。
- 交付仓库新增 `AGENTS.md`（协作者版，去掉内部管理细节，保留部署、分支、提交、安全、文档要求）。
- `docs/INDEX.md` 增加 AGENTS.md 入口；文档导航链保持 validate 通过。
- GitHub：交付分支下一提交包含 `AGENTS.md` + `docs/INDEX.md` 更新。

### 2026-11-07 10:35 文档整理：readme 重写 + docs/INDEX 导航

- `readme.md` 重写为“当前状态（2026-11-07）+ 常用命令 + 文档导航 + 接手顺序 + 目录约定”；旧版存档 `docs/archive/HISTORY_README_20261102.md`。
- 新增 `docs/INDEX.md`：快速入口、新对话必读顺序、核心 6 篇、当前专题、规则/流程、历史报告（标注“只作证据”）、目录约定、文档维护约定。
- `PROJECT_HANDOFF.md` 顶部加“当前状态摘要 + 阅读约定”，并修正上一轮条目里的编码残缺（`top100`/`fe79e32`）。
- `docs/wrapup/WRAPUP_WEB_LATENCY_20261107.md` 从 `.tmp-ops` 复制到 `docs/`（长期保留）；INDEX 链接已校验（0 个坏链）。
- GitHub：交付分支 `124a331` 已推送（`docs/INDEX.md`、仓库 README 文档导航）。

### 2026-11-07 10:25 收尾完成：文档、部署、上传

- **文档**：docs/wrapup/WRAPUP_WEB_LATENCY_20261107.md 已补第 9 节“最终状态”（线上 hash 表、饼图最终口径、实测、回滚、GitHub 提交链）。
- **线上**：deck_pie 420a547f、statistics_dashboard 51e600ae、statistics_portal.html 906d8f6d、statistics_portal.py e8d77d63、card_series 7a09fe28、top100 1288a888（资格快照缓存因内存回滚）、top100_pie ad6e752d（QQ 待重启）；web/qq/collector active，health 200，RSS 188MB，memory.events 全 0。
- **饼图最终**：大类=字段；小类=大类内 >4% 具体卡组；小类代表卡 = 构筑内卡数最多且 ≠ 大类字段的字段代表卡（两个小类同图合并）；交集 = 边界缺口+图例；有交集切片优先相邻（单片 >3 时保留最大 2 个）。
- **GitHub**：delivery/query-perf-20261106 最终提交 
fe79e32（含生产快照与收尾文档），已推送；分支 6 个文件 sha 与线上逐项一致。
- **遗留**：卡片统计 200/200 宽口径 5.7–14s；QQ 饼图缓存待 ygo-qq 重启；roster 计算约 10.7s。

### 2026-11-07 09:05 自动探测恢复已上线（ygo-qq 重启，用户授权）
- 部署：`bot/qq.py` 候选 `06169c23…`（基线 `f193f99b…`）→ `scp` 覆盖 → `chown ygo:ygo` → 服务器 `py_compile` OK → `systemctl restart ygo-qq`（09:04:16）。
- 开启探测：新增 drop-in `/etc/systemd/system/ygo-qq.service.d/probe.conf`，`QQ_AUTO_RESUME_PROBE_SECONDS=300`、`QQ_AUTO_RESUME_PROBE_MAX_HOURS=24`；`daemon-reload` 后重启，进程 `/proc/<pid>/environ` 已确认两个变量。
- 验证：`is-active=active`、`NRestarts=0`、`qq-status=online`（pid 673438、expected 3528698561、reconnect_failures=0）、`/health=200`、diagnostics 出现新 `runtime_start`+`connect_attempt`+`connection_state=online`+心跳成功、journal 无 Traceback。
- 行为：仅在连续失败 150 次转人工后生效；每 300 秒探测一次，最多 24 小时；`get_login_info`+`get_status` 双确认；限制类提示或账号不一致立即停探测；不登录、不扫码、未重启 NapCat。
- 回滚：`cp -a /opt/ygobot/bot/qq.py.bak-20261107-0904 /opt/ygobot/bot/qq.py && chown ygo:ygo … && systemctl restart ygo-qq`；drop-in 可保留（旧代码不读）。
- GitHub：已推送 `bf000ba`（rebase 到远端 `a90d377` 后推；仅 `bot/qq.py` + `docs/archive/QQ_PROBE_DEPLOY_20261107.md`），`ls-remote` 与本地 HEAD 一致；本地仓库其余未提交改动（memory 工具、`statistics_deck_labels.py` 等）未纳入本次提交。
- 待办：观察一次真实转人工后的自愈（诊断事件 `auto_resume_probe_start` / `auto_resume_probe` / `auto_resume_probe_expired`）；`stability/qq-backoff-20261106` 退避候选仍未部署。

### 2026-11-07 00:07 混沌代表卡已改但饼图旧图：roster 5 分钟缓存（已查明，未改代码）
- **结论**：`data/series-naming.json` 的 `混沌.representative=49202162` 已生效；新进程直接算 `deck_pie.first_cards` 返回 49202162。线上 `/statistics/api/roster` 先返回 00:00:20 的缓存（`deck_pie.inner.混沌.image=24088928`），约 00:04:14 重算后变为 49202162。
- **根因**：`statistics_portal._roster_reply()` 的 `ttl=300.0`；roster 版本戳 `snapshot_version(database)` 不含 `series-naming.json` mtime，`QueryRefresh` 后台保活也要等结果年龄 ≥300s 才重建；改代表卡后最多约 5 分钟饼图不变。
- **核对**：当前 `deck_pie.inner.混沌.image=49202162`；`deck_single` 当前缺失（`statistics_dashboard.py` 00:02 有并发改动，页面回退旧三层饼图，不影响取图）。用线上 payload 在 Edge 无头渲染：`pie_inner_image=49202162`、`browser.json passed=true`。
- **未改**生产代码/配置，未重启；证据 `workflow-results/chaos-rep-pie-20261107/`（README、pie.json、browser.json、chaos-pie.png）。

### 2026-11-07 00:05 转人工后自动探测恢复（候选包，未部署）
- 新增 `stability/qq-probe-20261106/`：只改 `bot/qq.py`——`probe_seconds` 默认 `None`（读环境变量 `QQ_AUTO_RESUME_PROBE_SECONDS`，缺省 0）；放弃阈值转人工后若开启，则每 N 秒连本机接口、`get_login_info` + `get_status` 双确认后自动恢复；`restriction_hint` 命中（账号冻结/发送受限/安全验证/风控）或 `expected_self_id` 不一致时**立即停止探测并保持停泊**；**探测上限默认 24 小时**（`QQ_AUTO_RESUME_PROBE_MAX_HOURS`，0=不限），超时写停泊原因并停止；不登录、不扫码、不重启 NapCat。
- 解决的真实缺口：11-04 02:25 离线→03:03 转人工→07:35 才因新进程恢复，账号恢复后不会自愈。
- **不改 `service.py`**：生产 `bot/service.py` 摘要 `c7e141df…` 与本地 `a53eee…` 不一致（本地副本已过期），避免覆盖其他会话改动；配置改走 systemd `Environment=`。
- 验证：`py_compile` 通过；`py -3 -m unittest discover -s tests -t .` **12 项通过**（默认关闭/环境变量/非法值/在线恢复/离线重试/限制停止/账号不一致停止/停止信号/5 秒切片/24 小时默认/`MAX_HOURS=0` 不限/超时停止）。
- 摘要：基线 `qq.py f193f99b…`（生产同）；候选 `06169c23…`。包内含 `qq_probe.patch`、部署与回滚命令。
- **未部署、未重启、未登录**；上线需用户授权（观察期禁止改链路后重启）。

### 2026-11-07 00:05 饼图卡框裁切 + 三幻魔点击（已上线）
- **问题**：① 三幻魔的嵌套带与母片同卡图（1259915），却仍生成独立点击单元，点到带上只把带伸长、看起来没反应；② 混沌（代表卡 骸骨恶魔 24088928）露出卡片边框——交集 Z 形台阶让碎片路径越出「按 a0..a1 取样」的包围盒，卡图只把插画区对齐包围盒，超出那条就露框。
- **改动**（只改 `bot/statistics_portal.html`）：`art()` 再叠一层「卡框内插画区」矩形裁剪，框/卡名/效果文本一律裁掉；母片包围盒取样角度扩到含台阶（`lo=min(a0,th1)`、`hi=max(a1,th2)`）；`g.code===s.image` 的嵌套带不再生成点击路径，整块归母片。
- **验证**：`imgs=7 wrapped=7 artclips=7 | groups=1 | sanhuanmo_groups=0 | deck_after=三幻魔 | slice308=true | wugou_group=2 | wugou_band308=true`；混沌放大对比 `zoom_hundun.png`（修复前有框）/`zoom_hundun2.png`（修复后无框）。
- **部署**：线上 SHA256 `5f3f642d3b1803c40f921df919b88cf6f1b13f73a8879dc65c91aa7bfe1a75a5` 与本机一致，`ygo-web` active，未重启服务。浏览器 Ctrl+F5。
- **证据**：`workflow-results/pie-fix-20261106/art-clip/`。
- **用户确认**：Ctrl+F5 后回复「没了」，卡框问题关闭；本轮饼图（白线、合并、卡框、点击）全部收口。

### 2026-11-06 23:59 组合编辑：可选卡（大轴）可作为代表卡（已上线）
- **需求**：网页「卡组命名 → 组合编辑」里，大轴的可选卡也要能设代表卡。
- **改动**：只改 `bot/statistics_deck_naming.html`：可选卡每行加「设为代表」并显示「代表」徽标；`fillGroupForm` 同时查找必要卡/可选卡，代表卡为可选卡时标注「（可选卡）」；提示文案同步。**未改** `series_naming_admin.py`/`series_naming.py`/数据：`build_registry` 已把 optional 并入 members，`deck_pie.first_cards` 已认。
- **验证**：node --check；真实 Edge 无头（API stub）初始可选卡 200 为代表，点 201「设为代表」→ POST card=201 → 刷新后 201 代表、200 恢复按钮；`browser.json passed=true`。服务器只读临时目录跑生产代码：可选 200 设代表成功、非成员 999 仍拒绝，`backend.txt PASS`。
- **部署**：备份 `/opt/ygobot/data/config-backups/deck-naming-optional-rep-20261106/`；线上 SHA `0269d664…` 与本机一致，页面 200/36,720B，新文案命中；`ygo-web/collector/qq` active，8788/8787 health 200；**未重启服务**，浏览器 Ctrl+F5。
- **GitHub**：`a90d377` 已推送 master（只改该 html）。
- **回滚**：备份覆盖 `bot/statistics_deck_naming.html`，无需重启。
- **证据**：`workflow-results/deck-naming-optional-rep-20261106/`（README、截图、browser.json、前后端测试脚本）。

### 2026-11-06 23:55 饼图合并块改为「一个点击单元」（整组筛选，已上线）
- **用户口径**：同卡图合并成的嵌套块，卡图是一整块、点击也连在一起；想区分单个卡组去点下方明细/样例行。
- **实现**（只改 `bot/statistics_portal.html`）：基础 `render()` 在输入框为空且 `window.__pieGroup` 有值时按组内卡组名精确匹配（并集）；输入框有值时仍按子串筛选，打字即清组。注入渲染器每个合并组只生成 1 条 `data-group` 点击路径；点它整块 282→308 伸长、母片保持 282，再点取消；组内卡组一起筛选并显示「已筛：<代表卡组>（合并块 N 个卡组）」；明细行仍单卡组筛选并清组。
- **验证**：`groups=2 | wugou_group=2 | wugou_paths=2 | band308=true | parent282=true | cancel=true | row_input=耀圣神艺无垢大艺术狱神 | row_group_cleared=true`；筛选表达式单测（从线上 html 抽取）：group→甲乙、substr→丙、none→全部、nomatch→空。
- **部署**：线上 SHA256 `40b3b5e39bde0846c743b3d4bc06daae3e54a5ae7fb4254220a03f03aaebc9ad` 与本机一致，`ygo-web` active；未重启服务。浏览器需 Ctrl+F5。
- **证据**：`workflow-results/pie-fix-20261106/group-click/`（README、test_group.html、real_group.png、real_default.png、补丁与修复后 html）。

### 2026-11-06 23:46 网页饼图回归修复（外圈白线 / 相邻卡图不合并 / 其他小卡组点击，已上线）
- **根因**：注入渲染器里有一段重复渲染块——成员带在 `<g>` 已 join 输出后才 push，所以嵌套带一直由旧块代画；旧块固定按 r1=282 画白描边（母片伸到 308 后 282 处留白线），且合并宽度被 `players*unit` 覆盖造成同卡图相邻块接缝。另「其他」明细的卡组行拼好后未插入 DOM，点击无反应。
- **改动**：只改 `bot/statistics_portal.html`（静态文件，无需重启服务）。删重复块 1317 字节；母片/成员带/点击区统一在成员循环后输出一次；同卡图相邻成员合并只贴一次；成员带可点区改由 parts 循环生成；「其他」卡组行改为 `data-deck` 可点行。
- **验证（无头 Edge，生产同源 JS + 本地 payload）**：`slices=6 | imgs_no_gou=2 | parent_308=true | white282_in_sel=false | sub_band_hit=true | sub_band308=true | sub_parent282=true | other_click=true | other_deck=盈彩月夜dd炸药 | other_308=true`（无垢 9+7 合成一张卡图；母片伸长时片内无 r=282 白描边）。
- **部署**：scp → `chown ygo:ygo`/`chmod 644`；线上 SHA256 `d40009730349e573ad39231ff0631a2967d7c473238f8a6418317526170d43a7` 与本机一致，`ygo-web` active；未重启任何服务。浏览器需 Ctrl+F5。
- **遗留**：QQ「前百饼图」`top100_pie.py` 仍是旧双环；交集 Z 形带逻辑未动。证据 `workflow-results/pie-fix-20261106/`（README、test_fix.html、shot_sel.png、zoom_wugou.png、补丁脚本、修复后 html）。

### 2026-11-06 23:50 收尾文档落盘：`docs/wrapup/WRAPUP_20261106.md`（已推送 f493803）
- 本轮所有交付集中到一份收尾文档：交付物与提交（`cc0bcc9`/`78ff25b`/`af953e0`/`f62b7ab`/`14d88fa`）、
  接口变更摘要（`/replay-api`、`/query-api/.../decks` 的推测 Side、网页录像筛选）、当前生产状态、
  验证记录、限制与遗留（R7、另一对话候选、安卓、TLS、Side 为推测）。
- 已同步到仓库 `docs/wrapup/WRAPUP_20261106.md` 并 push（`f493803`），`readme.md` 文档索引已加；
  工作区 `docs/wrapup/WRAPUP_20261106.md` 为同字节镜像。详细契约仍以 `docs/topics/QUERY_API.md` 为准。

### 2026-11-06 23:45 `/query-api/.../decks` 带推测 Side（已部署、已推送 14d88fa）
- 需求：给查询客户端的构筑接口加 Side，形状向主卡/额外看齐。
- 实现：`bot/query_core.py` 的 `player_decks` 先取原 `/statistics/api/build` 负载，再用**本进程只读连接**调 `statistics_build_detail.query`（不经过门户，避免门户 3 秒锁超时 503）拿 `inferred_side`；把 Side 卡并入 `cards`（`partition=side`、`inferred=true`、带 `copies/sources/name`），排序按 `side_order`，顶层加 `side_inferred={complete,conflict,reason,order}`。`completeness.side` 仍为 false（没有直接记录）。
- 为什么不用门户：`/statistics/api/build-detail` 在门户 `_query_reply` 里读事务 3 秒超时，晚高峰实测连续 503 `portal_busy`；本进程只读连接 timeout=15 稳定。
- 验收（生产，`s9hy_sky`）：`cards` 53（原 41 + Side 12），Side 卡片带卡名（如“原始生命态 尼比鲁”），`side_inferred.reason=observed_game1_delta_support_with_latent_not_full_side`；耗时约 2.7 秒（首次，之后 300 秒缓存）。`Shiloong` 当时门户 `build` 本身 503，属门户繁忙，与本改动无关。
- 仓库测试：`test_query_core`/`test_query_integration`/`test_query_precompute`/`test_query_busy`/`test_query_gates` 共 52 项通过。
- 部署：`query_core.py` 已 scp 到 `/opt/ygobot/bot/` 并重启 `ygo-collector`（MainPID 574722、NRestarts=0、8787 health 200）。提交 `14d88fa` 已 push；`docs/topics/QUERY_API.md` §2 已补 Side 说明（工作区镜像同步）。

### 2026-11-06 23:35 断线退避候选补丁打包（本地暂存，未部署）
- 新增 `stability/qq-backoff-20261106/`：只改 `bot/qq_recovery.py`——退避 1/2/4/8、5–40 次 10 秒、41–70 次 20 秒、71 次起 30 秒；放弃阈值 150→90 次；总窗口约 25→26 分钟，语义仍是“只重连接口、不登录”。
- 理由：两段账号离线共触发 255 次本地重连且每次写一次 `qq-recovery.json`；新计划把长故障尝试降到 90 次（-40%），短故障（<40 次）间隔与旧版完全一致。
- 验证：`py -3 -m unittest discover -s tests -t .` **8 项通过**（含复刻原 `test_qq_recovery.PolicyTests` 的 3 项）；`py_compile` 通过。`RuntimeTests` 需完整 bot 包，未跑，已在 README 标注。
- 摘要：基线 `qq_recovery.py` `1aed6397…`（生产同）；候选 `d54d3ae4…`。包内含 `qq_recovery.patch`、部署与回滚命令。
- **未部署、未重启、未登录**；观察期规则禁止改链路后重启，需用户授权。另一个候选 `auto_resume_probe_seconds`（转人工后自愈，默认关闭）尚未实现，待用户选择。
- 证据：`stability/qq-backoff-20261106/README.md`、`qq_recovery.patch`、`workflow-results/qq-offline-20261106/report.md`。

### 2026-11-06 23:06 统计口径查询层永久过滤：未知胜负整场 + 局次未知小局（已上线）
- **口径**：同一可靠 `session_id` 内任一局胜负未知 → 整场所有小局排除；无可靠正整数局次的小局单独排除；有局次但无可靠场次且胜负未知的也单独排除。可靠来源仅 capture/上传账本/确认身份/唯一 `replay_sessions`，不猜。
- **实现**：新增 `bot/statistics_quality.py`（指纹缓存 + fail-open），`bot/top100.py::eligible_views` 过滤，`bot/statistics_server.py::create_server` 读 `statistics.quality_filter.enabled`；录像/卡片/额外卡/矩阵/玩家页/构筑/Side 共用。计算约 1.0s，缓存命中约 0.02s。
- **⚠ 后续合并**：`bot/top100.py` 的 `statistics_quality` 过滤块、`bot/statistics_server.py` 的 `enable_quality_filter` 三行必须保留；覆盖前先 rebase 到 `5602f2e`。
- **部署**：`statistics_quality.py 8bffeb04…`、`top100.py 1288a888…`、`statistics_server.py ff02e553…`；配置备份 `/opt/ygobot/data/config-backups/quality-filter-20261106/`；只重启 `ygo-web`（23:06，fail-open 修正后 23:08 再重启；23:20 内存缓解重启后 MainPID 569653）；collector/QQ/replay-api/nginx 未因本轮重启。
- **数据**：20:39 首轮 2,259 行、22:58 补跑 2,418 行；查询层验证通过后删除全部 2,418 行 auto 排除，`stat_exclusions` 现 **0** 行。当前 29,668 视角/14,834 摘要，查询层排除 **2,418**（1,029 整场 + 1,388 局次未知 + 1 单局未知）。
- **验证**：录像页 total **5,266**、分母 5,266、胜负未知 **0**；`outcome=unknown` 0；过滤后 5,266 个有效视角中未知 0、无可靠局次 0；固定三局样本整场不出现；冷查询约 7s（含排队/重试）、热 0.10s；journal 无新增 Traceback，8788 health 200。
- **测试**：`test_statistics_quality` 5 项通过；`test_top100` 11、`test_statistics_recording_filters` 6、`test_card_statistics` 9、`test_statistics_server` 1 通过；`test_player_statistics`/`test_statistics_detail` 各 1 项既有环境失败（关闭过滤时同样失败）。
- **边界**：只作用于 web 统计；设备页/QQ 状态列表/`/replay-api` 仍原始；QQ 统计命令未启用；手动 `stat_exclusions` 仍独立生效；晚到未知局在指纹变化后自动排除，unknown 变已知后自动恢复。
- **回滚**：配置 `quality_filter.enabled=false` + 重启 web 即恢复旧口径；完整回退恢复备份两个文件、删除 `statistics_quality.py`、重启；如要恢复旧排除快照，用 `quality_exclusions.py` 重放 `manifest-2258.tsv`。
- **GitHub**：实现提交 `8110736`、文档数字修订 `5602f2e` 均已推送，`master` 与 `origin/master` 同步（含 `ff9a13f` 首版文档）。
- 证据：`workflow-results/quality-exclusions-20261106/`（README、apply.json、manifest.tsv、manifest-2258.tsv、exclusions-before-filter-2308.tsv、quality_exclusions.py、rollback.sql）、`docs/QUALITY_EXCLUSIONS_20261106.md`。

### 2026-11-06 22:10 接口文档合并：`docs/topics/QUERY_API.md` 成为服务端总接口文档（已推送 f62b7ab）
- 按用户要求把「查询接口」和「录像库接口」合成一份：`docs/topics/QUERY_API.md`（仓库与工作区同字节，约 15.8 KB）。
  结构：§1–6 查询 `/query-api`（沿用仓库最新版，含开通/重发/名单口径）、§7 录像库 `/replay-api`（v1 兼容 + 7.12 v2 现行契约）、§8 统计网页录像筛选 `/statistics/api/recordings`、§9 变更记录。
- 文档内已如实记录：网页「我方玩家名」输入框于 18:40 撤掉，`player` 参数保留（PC 端用的是 `/replay-api` 的同名参数）；卡组条件为子串、以对战为单位。
- 旧的查询专用稿保留在 git 历史（合并前 9 KB 版本），仓库不再有单独的 `docs/API.md`；`docs/topics/REPLAY_LIBRARY_20261106.md` 与 `readme.md` 文档索引已改为指向合并后的 `docs/topics/QUERY_API.md`。
- 提交 `f62b7ab`（`a5349ff..f62b7ab`，只改 `docs/topics/QUERY_API.md`），已 push，`ls-remote` 核对一致。

### 2026-11-06 21:54 录像 503 服务端修复：认证下载端点 + 新安卓绝对/签名 URL（已部署、已验证）
- **方案**：不再建公开 `/s/` 分享链接；`player_replays` 返回 `items[].url` 指向 `GET /query-api/replay/<id>`、`link=None`。`query_api` 按请求 Host 返回绝对地址，并附 **5 小时 HMAC 签名**：`https://101.201.108.188:8443/query-api/replay/6217?exp=…&sig=…`。新安卓“复制单条链接/浏览器打开”不带 Bearer，靠签名直接下载；查询令牌下载仍可用。旧安卓 `downloadBytes()` 对绝对/相对、带不带签名都兼容；两者都不需要改 APK。
- **候选/测试**：工作树 `.tmp-ops/query-replay-endpoint-20261106`（基线 `a5349ff`）；最终 payload `exports/query-replay-auth-download-20261106.patch`（SHA256 `FBF5BB45…DAC47`）。`test_query_*.py` **78 项通过**（含签名 URL、无 Bearer 下载、篡改 sig=401）。
- **部署**：21:48 首版；21:51 绝对 URL；**21:54 补 5h 签名后最终重启**（三次前 `active_observations=0`，用户授权）；当前 PID **552771**、NRestarts 0、ActiveEnterTimestamp 21:54:30；生产 `query_api.py` `1ABA31A5…88FD`、`query_core.py` `726C100F…D1BAF`；备份 `data/config-backups/query-replay-auth-20261106-1793973270/`。未改 nginx/安卓/配置。
- **实测**：公网 8443 临时令牌（已删除，query_users 2/2）：`/replays` **200 / 44,195B / 164 条 / link=None**；首条签名 URL **无 Bearer 200 / 685B**，带 Bearer 200 / 685B，篡改 sig **401**；`share_links` 保持 **444** 不增长；无 error/traceback。`link=None` 使新/旧安卓都不显示“复制目录链接”，单条下载/复制单条签名链接/浏览器打开正常（签名 5h 内有效）。
- **回滚**：复制备份两文件回 `/opt/ygobot/bot/`，py_compile，重启 collector。文档/验收：`docs/archive/QUERY_REPLAY_AUTH_DOWNLOAD_20261106.md`。
- **本对话收尾**：`docs/wrapup/WRAPUP_REPLAY_CLIENT_20261106.md`（安卓补丁/构建、查询慢、录像修复、订阅权限、23:29 覆盖事故与当前状态）。

### 2026-11-06 21:38 订阅名匹配口径：保持精确匹配，不改代码（用户决定）
- **现象**：墨水浸染（QQ 1278389701）21:33:06 发「取消订阅 久远」，回「你没有这个订阅」；其 21:09:45 订阅的官方玩家名是「久 远」，中间一个半角空格（UTF-8 字节 `e4b985 20 e8bf9c`，当前榜单 #41）。只读复核：`player='久远'` 查 0 行，`player='久 远'` 查 1 行（全部/静默）。
- **根因**：`bot/commands.py` 只把「取消订阅」后的词以空格拼回、不做规范化；`bot/store.py::delete_subscription` 用 `WHERE user_id=? AND player=?` 精确比较；`bot/service.py` 未命中即回该句。线上 `commands.py`（12127B `9f1ce4042d1c`）、`store.py`（31489B `f7bed1dab2f9`）与 `.tmp-ops/qq-baseline-20261106/bot/` 逐字节一致；`service.py` 线上 `c7e141df…`（113346B），取消订阅分支在 725–728，文本与快照 706–709 相同，仅行号偏移。
- **用户决定（21:36 明确）**：**保持精确匹配，不加忽略空格/模糊兜底，不改代码、不部署、不重启、不写库。** 以后不要把这条当 bug 修；若要改口径必须由用户新指示。
- **现状与用法**：32 条订阅里只有「久 远」这 1 条名字带空格（去空格后无重复），其余 `取消订阅 亚翁` 之类一直正常。含空格的名字必须照抄：`取消订阅 久 远`（保留空格）或 `取消订阅 "久 远"`（英文半角引号；中文引号“”不认）。榜单里还有「白 羽」、尾部带空格的「chatLDS 」同类陷阱；`推送/静默/录像/构筑/历史` 同样按字面名匹配。
- 本轮为只读诊断 + 本条记录，未改任何代码/配置/数据，未重启服务。

### 2026-11-06 21:35 订阅写权限：所有查询账号已开，未来新账号自动开
- 用户明确允许所有查询令牌用户订阅/取消订阅。线上 `query.writes_enabled=true`；原本 2 个查询账号中 1 个 `writes=false`，已通过管理接口 `POST /query-api/admin/writes` 改为 true，现 **2/2 可写**（每请求查库，立即生效，无需换令牌/重启）。
- 为“未来所有令牌用户”补 `query_users_default_writes` 触发器：`AFTER INSERT ON query_users` 自动把 `writes` 置 1；用事务插入 999999999 验证 `inserted_writes=1` 后回滚，未留测试账号。触发器只影响新账号，管理员仍可显式把单个账号改回只读。
- 备份：`/opt/ygobot/data/config-backups/query-auth-writes-20261106-213453/`、`query-auth.sqlite3.bak-20261106-213509`。未改安卓、未重启 collector/web/qq/NapCat；未发送 QQ。
- 边界：401=令牌无效，403 `writes_disabled`=全局开关关闭，403 `forbidden`=账号只读（本次已消除）；watch `wt_` 令牌仍不能用于查询订阅（两套鉴权）。

### 2026-11-06 22:45 网页饼图单环版已上线（v29 逻辑；QQ 前百仍为旧版）
- **用户授权**：按 v29 预览改、部署、上传；睡前确认。旧版已存档 `archive/pie-old-20261106/`（线上 7 个文件的逐字节副本、SHA256、回滚说明）。
- **后端**：`bot/deck_pie.py` 新增 `single_ring()` / `single_from_data_dir()`（>5% 成片、>4% 嵌套、相邻交集、其他、同卡图合并）；`bot/statistics_dashboard.py` 在 roster 返回里新增 `deck_single`，原 `deck_pie` 保留。
- **前端**：`bot/statistics_portal.html` 末尾注入新的单环 SVG 渲染器（切片卡图、外环嵌套、交集阶梯边界、环下名字、右侧明细；保留旧 `renderPie` 作回退：`deck_single` 缺失或渲染异常时自动退回旧饼图）。
- **部署**：备份 `/opt/ygobot/data/config-backups/pie-single-20261106/`；scp 3 个文件 → chown ygo:ygo → 服务器 `py_compile` 通过；22:41 重启 `ygo-web`，`/health` 200。
- **实测**：服务器只读调用 `statistics_dashboard.query()` 成功，`deck_single.total=100`，切片为 无垢20/混沌18/三幻魔10/烙印8/盈彩8/时黑6，其他30（15 项）；注入 JS 通过 `node --check`，并用 DOM 桩跑通渲染主路径（输出含 svg/clipPath）。
- **未验证/风险**：浏览器实际观感无人验收（用户睡后）；QQ「前百饼图」`top100_pie.py` 仍是旧双环；新渲染器出错会自动回退旧饼图，代价是那台浏览器看到旧样式。
- **回滚**：用备份目录 3 个文件覆盖 `/opt/ygobot/bot/` 后 `systemctl restart ygo-web`；`archive/pie-old-20261106/` 为同版本存档。

### 2026-11-06 23:20 饼图草案 v7（交集 Z 形：内环半块在人数多的大类、外环半块在另一个）
- **用户口径**：交集是「两个大类共同占有这个百分比」；内环那半块属于卡组数量多的一方。
- **v7**：交集只算一次，拆两半——内环半块（r0–0.56R）画在人数多的大类（如 混沌 19 > 三幻魔 8），外环半块（0.56–0.94R）画在另一个大类，两块都左右拼接两个大类的卡图，合起来仍是交集那 3%（10.8°）；右侧文字改为「Z 形交集 …（内环+外环各半）」。
- **未改线上**。证据 `workflow-results/pie-new-logic-draft-20261106/preview7.png`、`mock_pil7.py`。下一步按此版式上网页 SVG + QQ matplotlib。

### 2026-11-06 22:45 饼图新逻辑草案 v6（版式：无折线、名字在环下、右侧列明细）
- **用户要求**：不要折线，大类/卡组名字直接写在圆环下方；右侧写出每个大类包含哪些卡组、其他里又是哪些卡组。
- **v6 版式**：顶部标题；单环（0.30–0.94R，外环 0.56–0.94R 嵌套 >4% 组内卡组与相邻大类交界带）；环下两列图例（色块 + 名称 人数·占比）；右侧明细逐条列出 5 个大类各自的全部卡组（◆ 标 >4% 嵌套）、2 条交界带，末尾「其他 36 人」16 项全列。
- **卡图**：只裁卡框内插画（15.8%–86.2% × 17.8%–64.8%）。**未改线上**。证据 `workflow-results/pie-new-logic-draft-20261106/`（preview6.png、mock_pil6.py）。
- 下一步：网页 SVG + QQ matplotlib 按此版式实现，先本地预览再谈部署。

### 2026-11-06 22:35 饼图新逻辑草案 v4（折线/文字对齐老饼图；仍为草案）
- **用户要求**：折线和文字要跟老饼图一样；卡图只取卡框内插画（此前裁太宽，把卡框、卡名带进来了）。
- **v4 版式**：顶部标题 + 一排图例（色块 名称 人数·占比）；左右两列「名称 占比%」+ 单折线（线头贴各自扇区，几何校验 0 段进入圆盘）；圆心总数；底部一行注释。「每个切片包含的卡组」讲解移到饼下三栏，全列具体卡组名与人数，◆=外环嵌套 >4%，交界带单列。
- **卡图**：只裁卡框内插画（15.8%–86.2% × 17.8%–64.8%），6 张不同卡（通常/效果/融合/同调/连接）验证无卡框、卡名、效果文本。
- **仍未改线上**。证据 `workflow-results/pie-new-logic-draft-20261106/`（preview4.png、mock_pil4.py）；分组函数 `stage/deck_pie.py` 已本地通过断言。下一步：网页 SVG + QQ matplotlib 同口径，先本地预览再谈部署。

### 2026-11-06 22:25 饼图新逻辑草案 v2（单环 + 嵌套带；本地分组已实现，未改线上）
- **用户新口径**：不再内外环；主大类、或未归入任何大类的具体卡组，占比严格 >5% 才单独成片，其余并入「其他」（卡图固定 莫忘天魔女 54550967）；环 0.30–0.94R；过渡带取代旧外环厚度（0.56–0.94R），不从圆心起；大类内 >4% 的具体卡组也要嵌套；相邻两个大类有交集时夹在交界处，卡图左右各半拼接。
- **草案**：真实 21:28 前100（100 人 / 51 个卡组名）→ 6 片：其他36、无垢大艺术21、混沌19、三幻魔8、烙印8、盈彩月夜8（未归类卡组 8% 单独成片）；嵌套：无垢 11/7、三幻魔 7；交集带 无垢∩混沌 2、混沌∩三幻魔 3（正好相邻）。证据 `workflow-results/pie-new-logic-draft-20261106/`（preview2.png、preview2-plan.txt、mock_pil2.py）。
- **实现（仅本地 stage）**：`deck_pie.single_ring()` / `single_from_data_dir()` 返回 slices/bands/other；`stage/test_single_ring.py` 本地断言通过（真实缓存、空数据、正好 5% 不单独、正好 4% 不嵌套、相邻交集带）。未部署、未改线上、未重启。
- **待定/取舍**：交集带从「这批人算在谁头上」的一侧挖出（混沌 19 含这 3 人、三幻魔 8 不含；两侧各让一半会挤掉三幻魔的 7 人嵌套带）；未识别默认并入「其他」；QQ 前百是否同图同口径。
- 下一步：网页 SVG 单环渲染 + QQ matplotlib 同口径，先本地预览再谈部署；回滚点仍是 21:26 的 `pie-logic-snapshot-20261106`。

### 2026-11-06 21:26 饼图逻辑快照（只保存，未改线上；新逻辑待定口径）
- **用户要求**：先把当前饼图逻辑保存下来，准备试新逻辑，因为现在饼图太碎。本轮只做快照：未改代码/配置/数据，未重启任何服务。
- **快照**：线上 `/opt/ygobot/bot` 逐字节 7 个文件 → `workflow-results/pie-logic-snapshot-20261106/`（`bot/`、`MANIFEST.tsv`、`SHA256SUMS`、`README.md`、`restore.ps1`）；21:23 实查 7 个 SHA256 与线上一致。当时 `ygo-web` PID 535546、`ygo-qq` PID 413366。
- **覆盖**：`statistics_portal.html`（renderPie 两环卡图/外圈引线/图例/点扇区筛选）、`statistics_portal.py`（roster 300s 缓存 + deck_pie 组装）、`statistics_dashboard.py`（population→deck_distribution/deck_pie）、`deck_pie.py`（THRESHOLD=3、主大类、其他）、`top100_pie.py`（QQ 前百饼图）、`card_usage_pie.py`（使用量三饼图）、`ocg_pie.py`（OCG 外链图）。
- **现行口径（碎在哪）**：内环=主大类，命名组覆盖 ≥3 个不同卡组名才够格，主大类人数 <3 并「其他」；外环=每个具体卡组名一个扇区，且**每个名字都画一条引线标签**（行高 14–22px），名字一多必然拥挤；图例展开也是一长串 1–2 人。内环认定只看“不同卡组名数”，不看人数占比。
- **回滚**：`restore.ps1`（默认只预览，`-Confirm` 才写服务器，`-Only` 可只回单个文件）先校验 SHA256 再 scp+chown，**不自动重启**；html 静态无需重启，门户/口径 3 个 py 需 `ygo-web`，QQ 三个 pie 需 `ygo-qq`；`ygo-collector` 本轮 grep 未见其链路引用这些模块。**本机 git 克隆 `af953e0` 有 5/7 个文件与线上不一致，不能当回滚源。**
- **边界**：新逻辑尚未开始，需先定口径（小扇区并入「其他」的阈值 / Top-N / 单环 / 换图形等）；改后网页+QQ 双端验收，部署前再征得同意。饼图取源与缓存策略仍按冻结清单，不随展示实验改动。

### 2026-11-06 21:20 查询“录像/构筑慢”只读诊断（未改生产）
- **构筑冷算**：门户 build 首次 灵sama 7.87s、亚翁 3.47s、久远 2.08s；同玩家第二次 2.5–3.5ms。缓存 300s；web 在 20:30–21:11 多次显式重启，缓存反复清空；Side 批次每 10 分钟约 162s/峰值 256MB，与查询争 2C2G。
- **录像 503 的机制**：`query_core._replay_links` 每次 `create_link` 后因 `public=false` 抛 `share_unavailable`，query_api 转 503；`range_start=time.time()-14d` 每次不同，`find_reusable_link` 永远复用不到，安卓每 3s 重试一次就新建一条。只读统计 `share_links` 404 条，久远 64、dn有素质 22（21:13 仍在增长）。**直接原因已核实**：collector 的 `watch.py` 读 `data/watch-config.json`，该文件没有 `share` 段/`public_base_url`；根 `config.json` 的 HTTP public base 不在这条链路，所以 20:56 重启后仍 public=false。
- **不是带宽**：当时 available 768MB、load 0.68、top100 已 gzip 14KB；217 行 replay SQL 16.9ms、文件检查 33.8ms，不是慢因。
- 详细数据/修复顺序：`docs/archive/QUERY_LATENCY_DIAGNOSIS_20261106.md`。未改代码/配置/重启；玩家录像页 503 仍按等待明日日志登记。

### 2026-11-06 21:06 R7 场次表停更修复（A 入库回填，已上线）
- **决策**：用户选 A（D8）。`bot/statistics_facts.py` 新增 `record_upload_session()`，`import_replay()` 末尾把上传旁证里明确的 `session_id/game_no` 写回 `replay_sessions`；只认 digest 一致、`game_no` 1..20 的整数。同指纹已有不同局次不写；已有场次沿用最早编号（`session_id` 由各客户端自行生成，同一局多客户端上传不能各成一场）。无证据或证据与录像不一致保持未知，不猜第 1 局。
- **部署**：备份 `/opt/ygobot/data/config-backups/r7-session-backfill-20261106/statistics_facts.py.orig`；新文件 sha256 `74a1b647…`（原 `abbc135a…`），`py_compile` 通过；**20:56:36 经用户同意重启 `ygo-collector`**（当时 7–10 间在录，用户接受打断）。MainPID **528683**、NRestarts 0；8787/8788 `/health` 200，未重启 web/QQ/NapCat，未改配置/nginx。
- **效果（21:08 只读实查）**：`replay_sessions` 9,844→**14,049** 行；11-04 后 5,891 份录像中 **4,178** 有场次（71%）。缺的 1,713 = 944 无证据文件 + 763 证据无可用 `session_id/game_no` + 6 证据与录像身份不一致（`load_report` 拒绝采用）。**没有任何 digest 被拆成两个 session**；`prefix:` 41、`legacy:` 33 未变；跨客户端冲突样本 `fa66dd309c07`（两副本不同 session、同为第 3 局）已归一。回填由启动时的全量重导入（内存签名表为空）顺带完成，**B 不再需要**。21:06 新入库三局（21:05:39–40 上传）实测同一 session 的 1/2/3 局全部写入。
- **测试**：`tests/test_watch_replay_evidence.py` 19/19（新增 8 项：证据先/录像先、未知局次、缺 session、既有场次不改写、同指纹多副本并场、跨客户端编号归一、同指纹不同局次不写）；相关 6 模块 72 项与改前基线同为 5F/1E（既有环境问题，无新增失败）。真实样本离线复算：同一场 1/2 局同 session，冲突样本两副本同 session。
- **仓库**：提交 `a5349ff`（`bot/statistics_facts.py`、`tests/test_watch_replay_evidence.py`），已推送 GitHub master（`af953e0..a5349ff`）。
- **回滚**：恢复上述 `.orig` 后重启 `ygo-collector`；已写行数据正确可保留，需撤销按 `replay_id` 删除。
- **边界**：证据里没有明确场次（旧客户端/无证据上传）的 1,708 份仍未知；启动全量重导入会为所有可判定的存量录像补写场次，属预期副作用。证据 `workflow-results/r7-session-backfill-20261106/`（README、脚本、实查数字）。

### 2026-11-06 20:58 上传端命名统一（只改写入端，旧目录不改名）

- **目标**：新上传不再把 `@`、`の`、假名压成 `_`；上传目录与本地保存目录统一为 `watch.safe_filename_part` 口径，读取端继续兼容旧目录（20:47 已上线）。
- **改动（仅 `bot/watch_api.py`）**：`_SAFE_NAME` 改为只替换 `\\/:*?"<>|` 与控制字符；`_safe_part(text, limit=60)` 保留 Unicode，`_folder_part()` 固定 40 字且与 `watch.safe_filename_part()` 完全一致；上传目录用 `_folder_part(focus)`，文件名一律经 `_safe_part`（顺带修掉旧代码对“看起来安全”的超长名不截断的问题）。未改读取端、构筑/Side/命名、采集、分享与 QQ 链路。
- **效果**：以后 `交闪检索露世@沐通天下` 的新录像会写到 `交闪检索露世@沐通天下/`（原名），`めぐみん` 写到 `めぐみん/`；旧的 `交闪检索露世_沐通天下/`、`_/`、`YAO_FH/` 原地保留，查询端两种都认。**没有迁移或改名任何磁盘文件。**
- **部署**：备份 `/opt/ygobot/data/config-backups/upload-naming-20261106-2057/bot/watch_api.py`（旧 sha `84a04506…`）；新 sha `19a860a2…`，文件 mtime 20:56:24。本轮只重启 `ygo-collector`（520512→528608，20:56:29，`in_flight=0/active=0`）；20:56:36 又有一次非本轮的 collector 重启（528608→528683，同样加载新文件），当前 PID **528683**。`ygo-qq`（413366）未重启；`ygo-web` 20:52 由其它操作重启为 526828。8787/8788 health 200。
- **验证**：服务器上用 8 个样例（`@`、假名、引号、`/`、`?`、120 字）核对 `_folder_part(name) == watch.safe_filename_part(name)` 为 True；文件名保留 `@`/假名、`?`→`_`、60 字上限；`test_standalone_replay_index` 10/10；`test_watch_jobs` 新增真实上传用例通过（实际写出 `交闪检索露世@沐通天下/` 且保留原文件名；该套件既有 1 条环境失败不变）；`test_replay_delivery`/`test_statistics_sync`/`test_watch_unification`/`test_bot`/`test_match_history`/`test_share_build`/`test_watch_remote`/`test_uploaded_match_queue` 与基线失败集合一致（无新增）。
- **回滚**：恢复上述备份 `watch_api.py` 并重启 `ygo-collector`；不影响已有目录与数据。
- **残留**：旧目录未改名（按约定）；名字只差被替换字符或 40 字截断的玩家仍可能共用目录（读取端歧义不猜，按名查询可按内容索引）；客户端可能仍上传净化后的文件名（目录由服务器按 focus 决定，不受影响）。
- **待确认**：`bot/__pycache__/watch_api.cpython-312.pyc` 于 20:56:30 重新生成（说明重启时确实导入了新文件）；但 20:56:39 的上传样本是 `轉生`（普通名，目录名不变），尚无 `@`/假名样本落盘；下一条这类 `[远程] 收到录像` 应看到新目录名，需据此确认写入端实际生效。
- 证据：`workflow-results/qq-build-index-20261106/`（README、naming.json、verification.json）。

### 2026-11-06 20:47 QQ 构筑「没有找到最近14天有效录像」修复：上传目录命名口径 + 数据补齐（已上线）

- **现象**：`构筑 交闪检索露世@沐通天下` 回复“没有找到 … 最近14天的有效录像”，但统计站有该玩家构筑、录像也在盘上。玩家名本身含 `@`，不是群提到解析问题。
- **根因**：`bot/service.py::_deck_build_text()` 先按 `replays.focus_player` 取 14 天录像，为空即返回“没有录像”，不查构筑。上传端 `bot/watch_api.py::_safe_part()` 把 `@`、`の`、假名等压成 `_` 写目录（该玩家为 `交闪检索露世_沐通天下`），查询端 `watch.safe_filename_part()` 保留 `@`，`index_player_replays()`/`_focus_player()` 找不到目录 → 0 索引。连带这些 evidence 一直 `facts_pending`，对应小局未入库。
- **改动（仅 `bot/service.py`，sha `a53eee5b…`→`c7e141df…`，113,346B）**：新增 `upload_folder_part()`（与 `_safe_part` 同口径）与 `player_folders()`；`_focus_player()` 订阅与录像玩家都认两种目录名，目录有歧义（多个玩家都压成 `_`）时不猜；`index_player_replays()` 查两种目录，`_index_replay_file(..., require_player=True)` 只收录像内确实有该玩家的文件。未改构筑推断、Side、命名、分享授权范围、采集与 QQ 链路。
- **数据补齐**：目标玩家 `交闪检索露世_沐通天下/` 16 个 .yrp（2026-11-06 01:54–20:08）建索引并导入 facts：`replays` 0→16（id 15896–15911）、`stat_files` 0→16、`stat_views` 5→21、`stat_games` 5→21；构筑查询 **41 卡**、`耀圣神艺无垢大艺术狱神`、`confirmed_first_game`，selected `ec918975…`（19:58 第 1 局，replay 15909）在链接的 `deck_replay_ids` 内，YDK/分享页可取。
- **部署**：备份 `/opt/ygobot/data/config-backups/build-index-20261106-2043/bot/service.py`；只重启 `ygo-collector`（493102→520512，20:44:49，`in_flight=0/active=0`）。`ygo-web`（513633）与 `ygo-qq`（413366，仍加载旧 service.py）未重启；8787/8788/8789 health 均 200。重启后后台索引 **1,183** 个本地录像（上次 19:41:59 为 784），上传端目录已按原名入库并逐文件核对无串号：`_`（めぐみん 38/38 文件）、`YAO_FH`（YAO@FH 16/16 有效；另有 17 条旧记录指向已空的 `YAO@FH/`，读取时按文件存在性过滤）、`Soyorin_神人都市`（Soyorin@神人都市 5/5）；新索引的 facts catch-up 在后台继续（重启后数分钟 CPU 高，属一次性旧录像回填）。
- **验证**：单测 `test_standalone_replay_index` **8/8**（新增 5 项）；`test_bot`/`test_match_history`/`test_share_build`/`test_replay_delivery`/`test_watch_unification`/`test_statistics_sync`/`test_watch_replay_evidence`/`test_uploaded_match_queue`/`test_watch_jobs` 与未改基线**失败集合一致**（本机 Windows 既有 5 条环境性失败，无新增）。
- **回滚**：恢复上述备份并重启 `ygo-collector`；数据按 `workflow-results/qq-build-index-20261106/backfill.json` 的 16 个 digest 删 `stat_games`（级联 `stat_views`/`stat_files`/`stat_evidence`/`stat_card_facts`），再删 `replays` id 15896–15911；`stat_builds` 可能残留（无害）。
- **残留**：纯假名玩家仍可能共用 `_` 目录（自动索引遇歧义跳过，按玩家名查询仍能按录像内容索引），彻底修需改上传端命名并迁移已有 `_` 目录；22 个乱码目录（`чОЦхНБ` 等，内容真实玩家是 帕梅拉/E珹/花头巾XY23 等）是编码问题，未修；めぐみん 38 局已入库，但其最新观测是换边局，构筑页按现有规则显示 `post_side`、卡组未识别（数据/选择口径问题，不是串号）；`ygo-qq` 旧代码待自然重启（数据已修，旧代码也能正常返回，未来上传由 collector 新代码索引）。
- 证据：`workflow-results/qq-build-index-20261106/`（README、deployment.json、backfill.json、verification.json）。

### 2026-11-06 20:45 统计口径排除：胜负未知整场 + 局次未知小局（2,259 份，已生效，未删数据；历史，已由 23:06 查询层过滤取代）
- **口径**：同一场（可靠 `session_id`）内任一局胜负未知 → 该场全部已入库小局一起排除；没有可靠正整数局次的小局单独排除；有局次但无可靠场次且胜负未知的小局也单独排除。不用文件名、上传顺序或时间邻近猜局次。
- **执行**：只向 `stat_exclusions` 写 `player=''`、`scope='default'`、`reason='auto:match_unknown_outcome'` / `'auto:game_number_unknown'` 共 **2,259** 行（1,030 份整场/单局未知 + 1,229 份局次未知）；`BEGIN IMMEDIATE` 单次提交，执行前该表 0 行。**未删任何录像或统计行，未改代码/配置/nginx，本轮未执行重启**；期间 20:44:49 collector 被其它操作干净重启（NRestarts=0，非本轮命令），DB/WAL/SHM 仍 `ygo:ygo`，WAL 128MB。
- **数量**：执行时 28,268 视角/14,134 摘要；胜负未知摘要 2,033；至少一局未知的场次 **400**、涉及 1,029 份摘要（其中 84 份本身胜负已知）；另有 1 份无场次但局次=1、胜负未知（`a6adedf5…`，首轮漏掉后补入）；局次未知 1,229 份（其中 142 份胜负已知）；共影响 666 名玩家。
- **验证**：录像筛选接口 total **6,316→4,922**、已知胜负分母 5,080→4,922、胜负未知 **1,236→0**；`eligible_views` 9,396→7,873（`excluded_current_views=1,523`，源文件存活后 4,922）；20:49 复查 4,876 是 14 天保留期清掉 64 个视角（32 局，含 18 个已排除视角），不是规则变化；固定三局样本（第 1/2 局已知、第 3 局 unknown）整场不再出现，正常对照仍在；`outcome=unknown` 返回 0；四服务 active、8787/8788 health 200、journal 无新 Traceback。
- **边界**：一次性回填，之后新入库的未知局不会自动排除；分享构筑深链对已排除摘要会 404“来源已失效或被排除”，录像页打包下载直接指定已排除摘要会被拒；`player=''` 行不出现在 owner 复核页，需 SQL 回滚。设备页/QQ“最近入库”仍显示原始记录。
- **回滚**：`DELETE FROM stat_exclusions WHERE player='' AND scope='default' AND reason LIKE 'auto:%';`（只删本轮 auto 行，≤30 秒缓存后恢复）。
- 证据：`workflow-results/quality-exclusions-20261106/`（README、manifest.tsv、before.tsv、apply.json、quality_exclusions.py、rollback.sql）。
- **GitHub**：说明文档 `docs/QUALITY_EXCLUSIONS_20261106.md` 已提交 `ff9a13f`（只提交该文件，不含玩家清单）；本机 `SEC_E_NO_CREDENTIALS`，**未推送**，`master` ahead 2（`145d06d` + `ff9a13f`）。用户决定先保留本地提交，由后续其他对话统一推送；后续推送/整理时不要 reset 或 force-push 丢掉 `ff9a13f`。

### 2026-11-06 20:12 统计导航入口页修复：QQ 链接首屏恢复“设备与观战/小世界”（已上线）
- **现象/根因**：QQ 统计链接是 `/stats/<token>`（`share.py` 生成，路径无 `/statistics`）；11-05 `7239d06` 给 `statistics_nav.js` 加 `if(marker<0)return;`，入口页不再重建导航，只剩服务端 6 项；子页正常。11-05 前旧脚本无该守卫，故属回归。
- **改动**：`bot/statistics_nav.js` 3 行，`marker<0` 时 `prefix=''` 继续重建（代理已把脚本内链接重写成带 token 的绝对路径）。提交 `145d06d`；文件 sha256 `a29359c4…`（原 `67781a9f…`）。
- **部署**：`scp`+`install` 到 `/opt/ygobot/bot/statistics_nav.js`，属主 `ygo:ygo`；**未重启** `ygo-web`（497451，19:56:31）与 `ygo-collector`（493102，19:41:34），未改 nginx/配置/DB。静态文件下一次请求即生效。备份 `/opt/ygobot/data/config-backups/nav-landing-fix-20261106-200546/`。
- **验证**：Edge 156 headless 入口页 8 项含 devices/small-world、子页 8 项且高亮正确；设备页 200/25,941B、小世界页 200/5,091B、设备 API 200/29,603B、卡库 API 200/825,309B；7 路径模拟全过、无双前缀。
- **回滚**：恢复上述备份文件即可（静态文件，无需重启）。
- **边界**：旧 token 立即生效，无需重发 QQ；`/s/<token>` 构筑页仍无导航；极旧 WebView 不支持 `replaceChildren` 的情况未改。
- 证据：`workflow-results/nav-landing-fix-20261106/`（README、deployment.json、browser-nav.json）。

### 2026-11-06 20:05 手坑套餐加入 5 张卡（天救龙 + 四张统王），已上线

- **需求**：卡片统计「手坑套餐」加入 调和之天救龙、灵王的波动、圣王的粉碎、霆王的闪光、命王的螺旋。
- **卡号**（取本地卡库 `cn_name`，与 `card_search.card_name()` 的 `cn_name` 优先一致；别名「灵主王之波动」等不用）：70088809 / 40366667 / 97045737 / 6325660 / 42091632。
- **改动**：`bot/statistics_cards_report.js` 的 `HAND_TRAP_PRESET` 追加 5 条，单卡 20→25，四组组合不变；`bot/statistics_cards_report.html` 更新两个按钮 title（20→25 张、列出新卡），JS 引用加 `?v=20261106ht` 破缓存。目标套餐与「起手不含」套餐共用同一数组，两处同步生效。
- **部署**：备份 `statistics_cards_report.js.bak-20261106-2003`、`…html.bak-20261106-2003`（`/root/last-handtrap-backup` 指向）；`scp` → `chown ygo:ygo` → `chmod 644`；**未重启任何服务**（portal 逐请求读盘返回静态资源/页面），三服务保持 active，8788/8787 `/health` 200。
- **校验**：线上 js `8941a62145170d81…`、html `9fd54ee541e69631…` 与本地一致；owner cookie 取 8788 资源命中 `命王的螺旋`/`42091632`，页面 `手坑套餐25张单卡` 与 `?v=20261106ht` 命中、200。真实 Edge 无头（同文件、API stub）：25 chips、4 组合、5 个新卡名齐全、起手不含去重、清空独立。证据 `workflow-results/handtrap-preset-20261106/`（README、browser.json、handtrap-25.png）。
- **回滚**：两份 `.bak-20261106-2003` 覆盖回原文件即可，无需重启，浏览器强刷一次。未加新组合、未改 `data/`/QQ/采集/nginx。

### 2026-11-06 20:00 玩家页 Side 分析追加「全部/先攻/后攻」

- **状态**：已部署并验收；`ygo-web` active，`MainPID 506878`，`/health` 200。只重启 `ygo-web`；Side timer 仍 active、service inactive，未改 Side 批次/prewarm/采集/QQ/NapCat/nginx/config。
- **改动**：玩家页 `statistics_build.html/js` 增加「先后攻」选择（全部/先攻/后攻），按该玩家首局实际座位筛逐场 Side；切换对手/重算保留选择。`statistics_portal.py` 的 player 分支把 `first` 传给既有查询。矩阵页原有实际先后攻逻辑不变。
- **线上摘要**：`statistics_portal.py fc91865c…`、`statistics_build.html 208f2645…`、`statistics_build.js 60d980be…`；其余文件保持 19:50 部署版本。
- **验证**：19/19 单测；生产页面 2/2（玩家页 `firstSelect` 存在）；生产 API 全部 132 场/先攻 64/后攻 68，`seat_filtered` 分别 0/70/65。
- **备份**：`/opt/ygobot/data/config-backups/side-analysis-first-20261106-195624/bot`（先后攻前三个文件）；`/opt/ygobot/data/config-backups/side-analysis-ownseat-20261106-201515/bot`（文案明确前两个 build 文件）；整功能回滚仍用 19:50 条目的第一份 backup + 原始 `statistics_matrix_cell.py`，或仅回退这三个文件后重启 `ygo-web`。
- **提交/文档**：提交 `239980b`；`docs/topics/SIDE_ANALYSIS_20261106.md`、`exports/side-analysis-20261106/README.md` 已更新 19 项测试与先后攻说明。

### 2026-11-06 19:50 Side 分析两入口已部署生产并通过页面验收（封版）

- **状态**：已部署并验收；`ygo-web` active，`MainPID 493406`，`/health` 200。**只重启了 `ygo-web`**；`side-inference.timer active`、`side-inference.service inactive`、无 `side_runner` 进程；`side_cache 17c3cc0e…`、`side_inference 1a462fc6…`、`side_runner 2881fb4e…`、`statistics_server 9d2d8304…`、`statistics_prewarm d16c2c66…` 均未改，prewarm 状态文件继续写入。QQ/NapCat/采集/nginx 未操作。
- **部署文件（6 个 web 文件）**：`statistics_side_analysis.py` 新（`ecf82e20…`）、`statistics_portal.py`（`f3d15f8f…`）、`statistics_build.html`（`ddd3b3df…`）、`statistics_build.js`（`f7b81906…`）、`statistics_matrix.html`（`0c9677a5…`）、`statistics_matrix_cell.py`（`ace1780a…`，仅矩阵格候选 token 复用）。补丁基线 `78ff25b`，候选提交 `1fd861e`；补丁 `exports/side-analysis-20261106/side-analysis-20261106.patch`。
- **实现口径**：有效换边小局=首局可靠+比较完整+该小局胜负明确；投入率分母=至少一个有效换边小局的场次，分子只认这些有效小局中明确换入；不能用同场另一局替未知局取得资格。张数分布/支持玩家/最近出现同集合；未知胜负证据单列 `unknown_outcome`。使用后胜率只算同一有效换边小局 `换入+used=1`，平局进分母；无有效样本显示“无有效样本”。首局已有卡、换边只加张数时，`used=1` 只证明卡号被使用，页面已注明不追踪实体卡。
- **矩阵性能**：矩阵格返回内存 token（120 秒、最多 16 个、不落盘），Side 复用同格样本；过期/缺失才回退完整查询。矩阵格首算沿用既有性能，不额外提速；100/100 页面验收通过，200/200 首算后 Side token **0.32s**（双方 6 场匹配/5 有效）。
- **验证**：18/18 单测；生产页面（Edge 无头 + SSH 隧道，只读线上库）**2/2 通过**：玩家页有效 132/匹配 133、27 种换入；矩阵 100/100 格子 Side 面板正常。证据 `workflow-results/side-analysis-20261106/production-browser-checks.json`、`prod-*.png`。
- **备份/回滚**：部署前 `/opt/ygobot/data/config-backups/side-analysis-20261106-191639/bot`；token 优化前 `/opt/ygobot/data/config-backups/side-analysis-final-20261106-194139/bot`（含原始 `statistics_matrix_cell.py`）；`/root/last-side-analysis-backup` 指向第一份。整功能回滚=恢复第一份四个 web 文件 + 第二份 `statistics_matrix_cell.py`，删除新 `statistics_side_analysis.py`，仅重启 `ygo-web`。
- **文档**：`docs/topics/SIDE_ANALYSIS_20261106.md`（口径、token、部署/回滚）、`exports/side-analysis-20261106/README.md`、本条目。功能封版，不再追加功能；如线上异常按上述回滚，不改 Side 批次四文件。

### 2026-11-06 19:52 命名候选口径修复（A）+ 空名构筑补名（B）：已上线并验收
- **现象**：太极巧克力（#289 榜外）18:43 首局构筑显示「未识别」，按规则应为「K9七音服」。
- **根因**：命名候选与显示口径不一致。`population()` 只覆盖当前前 100；榜外玩家只能走 `latest_builds()` 的“每人最新一个视角”，同一场第 2/3 局陆续入库后首局（主卡组）构筑永远不再是最新视角，于是从未进入命名候选。实证：首局 `5f09c372…` 的 `classification_version` 为 **NULL**（从未评估），同场换边局 `328b7e78…` 早已命名 `K9七音服`；他今天 4 个首局构筑全部无名，3 个换边局全部有名。
- **A 改动**：`bot/series_naming.py` 新增 `outside_roster_main_builds()`，`latest_main_builds()` 追加“榜外玩家每人最新一场首局”候选（`capture_metadata` + `statistics_population.latest_views`，与玩家页同一口径）。**未改**阈值、命名组、参考表、版本串（仍 `series-fields-v3:8395fc18…`）。
- **部署**：备份 `bot/series_naming.py.bak-20261106-1942`（sha `e5cbd9cc…`），新文件 sha `e1936aca…`；19:41:32 在 `in_flight=0/active=0` 时**只重启 `ygo-collector`**（MainPID 493102、NRestarts=0），8787/8788 health 200；未重启 web/qq/NapCat。
- **离线与只读验收**：候选集 2,021→3,421（+1,400、-0），目标构筑进入候选且 dry-run 得 `K9七音服`；代价 2.58s→2.86s（多 0.9s 的榜外查询）。
- **B 补名**：先备份 `data/backup/stat_builds-names-20261106-1945.tsv.gz`（826KB）与 `stat_build_series-20261106-1945.tsv.gz`（266KB）；用 `plan`/`apply_plan` 同一路径分块（400/块、逐块提交、间隔 0.3s）处理 12,531 个“有未到期视角+主卡完整+无名”构筑：create **12,519**、skipped 12（全为 `below_primary_threshold`）、clear 0；79.5s；`revision` 494759→507278。
- **结果**：有名构筑 18,375/18,397；分享接口 `person.deck_type=K9七音服`、YDK 文件名 `太极巧克力 289 K9七音服.ydk`；有未到期视角的无名构筑剩 19；`pending_latest_main` 1363→64（下轮定时命名会处理）。
- **回滚**：恢复 `bot/series_naming.py.bak-20261106-1942` 即可退回旧口径；如需还原名称，用上述两份 tsv.gz 覆盖 `stat_builds`/`stat_build_series` 对应列。本次只写名称字段，未动录像/胜负/卡片事实与保留期。
- **证据**：`.tmp-side/probe_naming_readonly.py`（版本/构筑/玩家视角）、`.tmp-side/probe_scope_cost.py`（新口径代价）、`.tmp-side/verify_candidate.py`（新旧候选与 dry-run）、`.tmp-side/backfill_names.py`（B 脚本）、`.tmp-side/impact.sql`（影响面）。

### 2026-11-06 20:30 带宽补丁 v3：gzip 验证通过，APK 已构建/单测 43 通过（未真机/未部署）
- **gzip 验证**：`/watch-api/status` 不带编码 6,674 B → `Accept-Encoding: gzip` 1,960 B，`Content-Encoding: gzip`，解压后 `ok=true`、workers=8；`/query-api/top100` 真实客户端 71–74 KB → 14.4–14.5 KB。查询 access 令牌未持有，未做 `/query-api` 响应头级 curl；真机解析未验收。
- **安卓补丁 v3**（`exports/bandwidth-android-20261106.patch`，基于 `6c17e4e`/1.9.1，7 文件 221+/51-，SHA256 `07050D2E…C81186A`）：status 独立协程 60s、heartbeat 独立 10s+抖动；upload/report 底层 no-retry 且只发 1 次；`QueryHttp` callTimeout 50s；`QueryApi` 30s 总预算（含排队/请求/退避）、单次超时取剩余预算、429/503 退避 5 次并尊重 Retry-After、写请求不自动重放；页面切换 `cancelPending` 停止旧查询重试。**缩略图 `!thumb2` 已按冻结要求从主补丁撤回。**
- **构建/测试**：临时工具链 Gradle 8.7 + AGP 8.5.2 + Kotlin 1.9.24 + SDK 34/build-tools 34.0.0（SDK `D:\dsh-sdk`，构建副本 `D:\dsh-build\project`，ASCII 路径；未装 Android Studio、未升级工程版本）。`BUILD SUCCESSFUL in 2m18s`；单测 **43 项 / 0 失败 / 0 错误 / 0 跳过**（Protocol 22、QueryParse 19、ReplayDecode 2）；APK `exports/MoeCardWatch-v1.9.1-bandwidth-debug.apk`，17,279,197 B，SHA256 `B2B9BD94…94DA85`，包名 `com.moecard.watch.debug`、versionCode 15/1.9.1、debug 证书 `c271c797…`。构建副本 7 文件 SHA256 与工作树逐一相同。**未真机安装/验收**；debug 签名不能覆盖 v1.0.2/v1.0.0（`49c5c9ec…`），可覆盖 v1.0.5 候选。本轮无生产写入/重启。
- **未做**：`/query-api/player/*/replays` 503 按用户要求等待明日日志，未改分享配置。
- 证据：`workflow-results/bandwidth-20261106/verification-20261106.md`；文档 `docs/topics/BANDWIDTH_ANDROID_PATCH_20261106.md`、`docs/topics/BANDWIDTH_P0_NGINX_GZIP_20261106.md`。

### 2026-11-06 19:18 带宽 P0：nginx JSON gzip 已应用；安卓客户端补丁已生成（未构建）
- **生产已应用**：新增 `/etc/nginx/conf.d/ygobot-gzip.conf`，补 `gzip_types application/json ...`（不重复 `gzip on`）；备份 `/root/nginx-backups/ygobot-gzip-1793963701/`；`nginx -t` 通过后只 `systemctl reload nginx`，未重启 collector/web/qq/NapCat。19:17 实测 `/query-api/top100` 的 `body_bytes_sent` 从 **71–74 KB 降到 14.4–14.5 KB**；8787/8788 `/health` 均 200。
- **安卓补丁**：`exports/bandwidth-android-20261106.patch`（基于 GitHub `usertools_android@6c17e4e` / 1.9.1）：status 10s→60s、心跳/claim 抖动、按调用设置超时（status 6s/heartbeat 10s/claim wait+12s/upload 60s/report 15s）、429/503 指数退避 1/2/4/8s、卡组缩略图 `!thumb2`、UA 用 BuildConfig 版本。**未构建 APK**（本机无 Gradle/Android SDK），未装真机。
- **未修**：日志里 `/query-api/player/*/replays` 仍有 503（share/portal 侧），gzip 不会修；待单独定位。
- 文档：`docs/topics/BANDWIDTH_ACCESS_ANALYSIS_20261106.md`、`docs/topics/BANDWIDTH_P0_NGINX_GZIP_20261106.md`、`docs/topics/BANDWIDTH_ANDROID_PATCH_20261106.md`。

### 2026-11-06 18:20 Side 分析两入口离线候选（历史，已由 19:50 条目部署）
- **需求**：玩家面对指定卡组、卡组 A 对 B 时展示有证据的换入/换出；复用现有玩家排行→构筑、矩阵格子入口，不另建平台；不改首局、场次关联、Side 推断、命名与排序。
- **实现**：新增 `bot/statistics_side_analysis.py` 与 `GET /statistics/api/side-analysis`；玩家页 `/statistics/build` 增加「Side 对阵分析」，矩阵格子增加按需「Side 换边证据」。逐场差量直接复用 `statistics_build_detail.swap_changes`；玩家页推断直接复用 `infer_side`，**矩阵不展示玩家历史推断候选**。同场多局取每卡最大新增、不累加；跨场频次、单场张数、支持玩家数分开；缺首局/局次冲突/未关联/身份不可靠/卡表不完整单列且不进分母，未知不当作未换牌；直接 Side 单列、不赋方向。每张换入卡增加**投入率（按场）**与**使用后胜率（按换入且实际使用的小局）**：投入率分母为有明确胜负的换边有效场次（含未换入该卡的场次），使用后胜率只算该卡换入小局且 `used=1`、胜负明确的样本，平局进分母；`used=0` 仅在 `usage_complete=1` 时算明确未使用，否则记使用未知。
- **矩阵集合定义（本轮校正）**：与现有矩阵/矩阵格一致——`eligible_views` + 双方 `self_range`/`opponent_range` 前200资格（未核验/待核验不计入）+ 实时录像来源存活检查；先按行视角卡组 + 对手当场卡组匹配矩阵格，再按同一 `session_id` + 同一双方玩家归场，不放大范围补样本。此前矩阵 Side 未做来源存活检查会混入来源缺失场次，已修正；矩阵不再设“前12名玩家”上限，也不把玩家全历史候选当矩阵结论。实际先后攻筛选已对齐（对手侧看行玩家 A）。
- **边界**：独立工作树 `.tmp-ops/side-analysis-20261106`，提交 `138592d`，补丁 `exports/side-analysis-20261106/side-analysis-20261106.patch`（基线 `78ff25b`，apply check 通过）。**未改** `side_cache.py`/`side_inference.py`/`side_runner.py`/`statistics_server.py`/采集/QQ/NapCat/nginx/systemd/config；无新表、无后台批次、无生产写入。已在其 **18:10 加载收尾的同一 Side payload**（`side_cache 17c3cc0e…`、`side_inference 1a462fc6…`、`side_runner 2881fb4e…`）上叠加本补丁预检：无冲突、`py_compile` 通过、本候选 **17/17** 通过（其批次测试在本 Windows 未完整跑完，以 Linux/其验收为准）。
- **验证**：新增 17 项通过（含“第2局明确未换入A、第3局A换入但胜负未知→A不入正式指标”和首局不可靠整场排除）；回归子集与基线失败/错误集合完全相同；玩家固定样本 13/13 与 `build_detail` 逐局差量 0 差异、算法候选同锚点一致；投入/使用固定样本见 `workflow-results/side-analysis-20261106/metrics-fixed-sample.json`（如 78114463 投入 10/13、使用 1 局 1 胜；43262273 投入 10/13、使用 2 局 1 胜 1 负）；矩阵固定样本（烙印星辰 vs 混沌烙印，200/200）矩阵格 3 视角、Side 3 场 3 有效且场集合一致；真实 Edge **8/8**；端点玩家 0.34s 冷、矩阵 100/100 0.78s 冷（200/200 2.66s，按需 + 30s 缓存）。
- **未做/下一步**：未部署、未重启。其 Side 批次版本已加载收尾；本补丁仍不独立部署，合并时在最新 `statistics_portal.py` 上重放 route/缓存一行（其 Side 优化未改 portal），`statistics_server.py` 等其他模块不动；统一窗口只重启 `ygo-web` 并做真实页面验收，不覆盖对方成果。其 10 分钟 timer 继续运行，本候选不启动任何 Side 批次、不写缓存、不操作生产。
- 证据：`exports/side-analysis-20261106/README.md`、`workflow-results/side-analysis-20261106/`（浏览器检查、截图、固定样本、耗时）、`docs/topics/SIDE_ANALYSIS_20261106.md`。
- 证据：`exports/side-analysis-20261106/README.md`、`workflow-results/side-analysis-20261106/`（浏览器检查、截图、固定样本、耗时）、`docs/topics/SIDE_ANALYSIS_20261106.md`。


### 2026-11-07 10:15 单环饼图小类代表卡：按构筑内卡数最多的字段

- **口径**：大类=命名组字段；小类=大类内 >4% 的具体卡组（沿用旧饼图内环/外环语义）；交集=边界小缺口+图例（用户确认够用）。
- **问题**：小类代表卡原取“全局覆盖人数最多的字段”，`米底乌斯无垢大艺术狱神耀圣` 落到狱神 70488851。
- **改动**：`statistics_dashboard.query` 汇总每个卡组名各字段卡数（`series_membership` 主卡+额外）→ `deck_pie.layers` 取该卡组内卡数最多字段的代表卡；并列看字段名长度。
- **实测**：耀圣 133 > 狱神 82 > 无垢 64；线上 `deck_pie.outer.image` 与 `deck_single` 嵌套 band image 均为 **5559570（耀圣）**。
- **部署**：`deck_pie.py e71a629a`、`statistics_dashboard.py 51e600ae`（已重启 web）；备份 `/root/last-pie-fieldrep-backup`；清理 roster last-success 缓存备份在 `/root/last-success-before-fieldrep-*`。
- **运维注意**：roster 300s 缓存版本戳不含 Python 代码，改这类展示逻辑后要清 `data/query-cache/last-success/*.json` + 重启，否则继续返回旧图。
- **GitHub**：交付分支 `3c08f07` 已推送。

### 2026-11-07 09:50 系列缓存内存有界版上线；全量网页提速文档已提交

- **线上**：`card_series.py 7a09fe28`（紧凑字符串缓存 + 分块 annotate + 8000 条上限，落盘 `data/cache/build-series.json` 约 3.9–12.7MB）。
- **实测**：roster 计算 10.7s、矩阵 200/200 6.6s、录像 2.7s、卡片统计 5.7s；web RSS 196–256MB、无 OOM（`memory.high` 累计 2572 次，仍有短暂回收）；people/cells/samples 与旧实现逐项一致。
- **未采用**：`top100.py` 存活批量快路径（实测卡片统计 14.7→13.9s，无显著收益，未部署）。
- **文档**：`docs/wrapup/WRAPUP_WEB_LATENCY_20261107.md` 汇总全部网页提速措施、实测、失败与回滚；GitHub 交付分支 `afbb34d` 已推送。
- **待确认**：① 饼图“混沌∩三幻魔”后端数据存在（middle 行 players=3），未显示疑为 UI 阈值/渲染，需 UI 分支确认；② 卡片统计下一步需在“资格快照单槽缓存（约 40MB）/ 名次短时效磁盘缓存（动 120s 语义）/ 预热（抢 worker）”中取舍。

### 2026-11-07 09:30 系列缓存因内存压力回滚为“仅进程内”；GitHub 已推送最终状态

- **经过**：09:09 上线“持久化 + 全命中快路径”（`779ffc5e`），矩阵 200/200 生产计算 34.5s→**7.4s**；但 web cgroup 的 `memory.high`（420MB）在 10 分钟内被触发 **3000+ 次**，RSS 峰值约 440MB（上限 500MB），一次 roster 计算在压力下耗到 **112s**。
- **处置**：回滚为“仅进程内缓存”的 `card_series.py 6e5fe2b6`，并把 `data/cache/build-series.json` 移到 `/root/build-series.json.disabled-*`（不再落盘、不再启动加载）。
- **现状**：roster 计算 **16.9s**、web RSS **105MB**、`memory.events` 全 0、available 725MB、health 200；矩阵/构筑其它改动不受影响。
- **GitHub**：交付分支 `3831e8b`（快路径）→ `e55ed63`（回滚 + 文档修正，已推送）；`docs/WRAPUP_PAGE_PERF_20261107.md` 第 4.5 节记录了内存问题与最终处置。
- **结论**：该缓存对 CPU 有效但内存不安全；后续如需再上，先做“紧凑条目 + 分块 annotate”的内存有界版本（峰值 +100MB 以内），单独窗口验证。

### 2026-11-07 09:15 系列标注快路径已上线；GitHub 已推送

- **部署**：`bot/card_series.py 779ffc5e`（持久化 + 全命中快路径）覆盖上线并重启一次 `ygo-web`；备份 `/root/last-series-fastpath2-backup`（回滚即恢复 `ee7ee03c`，仍保有持久化）。
- **实测**：矩阵 200/200 计算 **34.5s → 7.4s**（生产 timings）；roster 命中 10ms（后台计算预计 ~4s，离线同库实测 26.6→3.95s）；构筑 0.28–2.3s；people/cells/samples 与旧实现逐项一致。
- **性质**：纯缓存/耗时优化，不改数据源、分类规则、字段、资格与 TTL；`data/cache/build-series.json` 可随时删除，只会让下次计算变慢。
- **Git**：p1b `428e0d5`；交付分支 `3831e8b`（`377045a..3831e8b` 已推送）；文档 `docs/WRAPUP_PAGE_PERF_20261107.md` 增“系列标注缓存”章节。
- **其他对话**：09:04 的 `bot/qq.py` 未被我触碰；我只改了 `card_series.py`。

### 2026-11-07 00:50 等待确认：系列标注持久化 + 全命中快路径（已验证、未推送）

- **背景**：按“先不急着部署和上传，先修改验证”执行；从 00:30 起没有再部署、没有再推送。
- **改动（在 p1b 工作树）**：`bot/card_series.py` —— ① 按构筑的系列标注缓存**落盘** `data/cache/build-series.json`（按 catalog revision 剪枝，约 6.3MB/5348 条）；② `annotate()` 全命中快路径：已缓存的构筑不再执行 `stat_build_series`/`stat_build_cards` 查询与逐卡循环。
- **实测（同一库、同一时刻，输出逐项一致）**：
  - roster：线上版 26.6s → 新版 **3.95s**（进程内第二次 1.37s）；`people`/`deck_distribution` 完全一致。
  - 矩阵 200/200：线上版 58.6s → 新版 **6.66s**；cells 538、perspectives 1506 完全一致。
  - 录像 100/100：4.26s → **2.86s**；total/samples 完全一致。
- **已上线（在“暂停部署”之前，如实说明）**：`card_series.py ee7ee03c`（只有持久化、没有快路径）于 00:28 部署；`data/cache/build-series.json` 已 chown ygo。之后未再部署。
- **待办**：等你确认后再部署 `card_series.py`（快路径）并观察 web RSS（+约 40MB）与 roster/矩阵 timings；未做的还有 card-report/cards-extra 的 12s/8s 归因。
- 回滚：`/root/last-series-persist-backup`。

### 2026-11-07 00:35 收尾：部署、推送、文档（含饼图与 QQ）

- **线上**：`ygo-web` active/health 200；`statistics_portal.py e8d77d63`（UI 分支版本 + 3 个提速点）、`statistics_portal.html 5f3f642d`（UI 分支）、`statistics_dashboard.py d85c46df`（UI 分支，未改）、`statistics_matrix.py 26de2d49`、`statistics_matrix.html 8b1d5146`、`statistics_prewarm.py 4c7a2245`、`statistics_server.py ff02e553`（他人版本）、`top100_pie.py ad6e752d`（QQ 饼图缓存，**待 ygo-qq 下次重启生效**）。
- **验证**：`/statistics` 5ms；roster 9ms/stale；矩阵 0.03s/94KB；构筑冷 0.45–2.3s；`card-thumb`/`card-image` 200；饼图 3 环 6/21/46、外环 46 图齐全；QQ 饼图首次 11s、重复 9ms（离线实测）。
- **文档**：`docs/WRAPUP_PAGE_PERF_20261107.md`（仓库，含饼图与 QQ 章节）；工作区 `docs/core/FEATURES.md`、`docs/core/OPERATIONS.md`（第 12 节 + QQ 补记）；本文件。
- **Git**：交付分支 `delivery/query-perf-20261106` 已推送 `29e4bf0`（快照同步）、`1146c23`（门户还原+绕锁）、`ea25b2b`（夜间提速）；p1b `88f420a`。工作区文档不入库。
- **回滚**：门户 `/root/last-portal-merge-backup`、dashboard `/root/last-dashboard-single-backup`、饼图 `/root/top100_pie.before-cache.py`、CPU `/root/ygo-web-cpu-budget.conf.bak-*`；恢复后重启对应服务并核对 sha256/health。
- **边界**：UI 分支的 `statistics_portal.html`/`statistics_dashboard.py` 不再由我改动；QQ 观察期不重启 ygo-qq，饼图缓存下次重启生效。

### 2026-11-07 00:55 事故与修复：我覆盖了 UI 分支的 statistics_portal.py（已还原并合并）

- **原因**：21:40 我把 p1b 的 `statistics_portal.py`（基线+我的改动）部署到线上，覆盖了 UI 分支 19:56 的版本（57500 字节），丢掉 `statistics_local_cards` 的 `/statistics/card-thumb/<code>`、`/statistics/card-image/<code>` 路由 —— 饼图和玩家排行的卡图因此 404，看起来“回到最初”。`statistics_portal.html`（59566，UI 分支）我从未改过。
- **修复**：从 `data/config-backups/deck-detail-refresh-20261106-214021/statistics_portal.py`（UI 分支 57500）还原为基线，只重新叠加 3 个与 UI 无关的提速点：① `deck-detail` 进 QueryRefresh 且不按查询串归一化；② 构筑页 4 秒等待并**绕过全局 `_query_compute_lock`**（否则被 roster/matrix 长计算堵到 8 秒）；③ `/statistics/assets/*` 允许 1 小时浏览器缓存。线上 `statistics_portal.py e8d77d63`。
- **验证**：`/statistics/card-thumb/36270527` 200（7.2KB webp）、再取 8ms；`/statistics/card-image/...` 200；roster 9ms / stale；饼图 3 环 6/21/46、46 张外环图全有 image；构筑页冷请求 0.45–2.3s 直接 200（不再 4s 后 503）；journal 无异常。
- **dashboard**：线上 `statistics_dashboard.py d85c46df`（UI 分支 00:05 恢复的版本，已包含 deck 图持久化 + 单玩家构筑路径）；我**未再改动**，后续也不擅自动 UI 分支的文件。
- **提交**：p1b `88f420a`、交付分支 `1146c23`（已推送 GitHub）。
- **教训**：共享文件（portal/dashboard/portal.html）部署前必须先比对线上最新版本与备份，不能再拿旧 worktree 的基线直接覆盖。

### 2026-11-07 00:40 夜间续作：构筑页单玩家化、deck 图持久化、矩阵瘦身、静态资源缓存

- **构筑页**：`dashboard.query(player)` 不再每次算完整 100 人名册（旧 3–18s），改单玩家视角 + 榜单门槛（非榜单仍返回空）；离线 5 样本 `person/cards/completeness` 与旧实现完全一致。构筑详情走 QueryRefresh（已持久化），并给 `deck-detail` 4 秒等待（原来 1 秒就 503）。预热节奏 15s→5s/个。实测构筑计算 0.27–0.35s。
- **deck 代表图持久化**：`data/cache/deck-images.json`（ygo 可写），进程启动加载、缺项补算；roster 冷算 17.8s→**6.6s**。顺带清掉 `statistics_dashboard.py` 里重复的 `deck_images`/`search_players` 定义（此前按标签桶缓存被重复定义覆盖，等于没生效）。
- **矩阵瘦身**：页面请求带 `samples=0`，只回 `metrics/perspectives`；明细仍由 `matrix-cell` 按需返回，`statistics_side_analysis` 直接调用 `matrix()` 默认仍带 samples（不受影响）。矩阵页面载荷 **460KB → 94KB**，服务端 0.03s 命中。
- **静态资源**：`/statistics/assets/*` 改 `Cache-Control: private, max-age=3600`（原来 no-store，每次刷新都重下）。
- **实测（00:30）**：roster 计算 **7.0s**（命中 6ms stale）；matrix 7–16s（命中 0.03s）；构筑 0.3s；load ~1.2。
- **版本**：`statistics_dashboard cda9c526`、`statistics_matrix 26de2d49`、`statistics_portal 43dea1e9`、`statistics_matrix.html 8b1d5146`、`statistics_prewarm 4c7a2245`、`statistics_server 1b46b199`。
- **GitHub**：`delivery/query-perf-20261106` 已推送至 `ea25b2b`（本晚两提交：`0bf912e`、`ea25b2b`）。
- **回滚**：`/root/last-dashboard-single-backup`、`/root/last-deck-images-backup`、`/root/statistics_portal.before-wait.py`、`/root/statistics_matrix.py`（部署前副本在 /root 下同名 `.py`）。

### 2026-11-06 21:55 页面整体提速收尾：文档、版本与回滚

- **线上状态**：`ygo-web` active（health 200）、`ygo-collector`/`ygo-qq` active、`side-inference.timer` enabled；web cgroup `cpu.weight=200`、`cpu.max=100000 100000`；collector `cpu.max=120000 100000`；load 1.1–1.7（改前 2.3–3.5）；available 750–780MB；WAL 128MB；last-success 12+ 文件（预算 64MB/256 key）。
- **本晚改动（7 文件，线上 ≡ 交付分支）**：`top100.py 0fd37ea2`、`card_series.py 6e5fe2b6`、`statistics_dashboard.py 84d126fb`、`statistics_refresh.py 5935234f`、`statistics_portal.py baab1698`、`statistics_prewarm.py 4c7a2245`、`statistics_server.py 1b46b199`；外加 systemd `cpu-budget.conf` CPUWeight=200 与 collector `CPUQuota=120%`。
- **实测**：热态页面 HTML 3ms、API 4–50ms、8 路并发 0.28s 全 200；冷条件约 6s（一次 503 + Retry-After 5s）后 fresh；roster 刷新 22–50s → 7s；矩阵 78–88s → 15s（命中 20ms）；构筑命 4–6ms。
- **语义**：未核验排名仍排除、200 资格与 `filter_rows` 裁决不变（固定名次态 cells/people 完全一致）；命中仍是带 `saved_at` 的 stale，后台刷新，不标 fresh；构筑 TTL 5 分钟、last-success 30 分钟、跨重启。
- **限制**：构筑预热仅覆盖最近 5 分钟被轮到的玩家（100 名轮一圈 25 分钟），全量 5 分钟新鲜需约 1 个/3 秒（不可行）；名次持久化未做（瓶颈是已缓存的 `deck_images`，且会改动 120s 资格时效）。
- **文档**：工作区 `docs/core/FEATURES.md`、`docs/core/OPERATIONS.md`（第 12 节）；仓库 `docs/STATISTICS_PAGE_PERF_20261106.md`（版本表、实测、边界、回滚）。
- **回滚**：见 `docs/core/OPERATIONS.md` 第 12 节与仓库文档第 5 节（`/root/last-*` 备份，恢复后重启 web 并核对 sha256/health）。

### 2026-11-06 21:45 构筑详情改为 QueryRefresh 持久缓存（last-success，跨重启）

- **改动**：`statistics_portal.py baab1698`——`_cached_query_reply` 的刷新 key 集合加入 `deck-detail`，并对该 key 跳过“按查询串归一化”（否则玩家名会被 parse_qs 变成空串、所有人撞同一 key）。构筑详情现在走单刷新 worker：结果写 `query-cache/last-success`（30 分钟可读、跨重启），命中 stale 立即返回，用户访问触发后台刷新。
- **验证**：离线（`build_refresh_check.py`）：key 保持 `('deck-detail','A & B')` 不被改写；首次 503 入队 1.01s、item 落盘、last-success 新增文件、二次请求 200。生产：`deck-detail` 开始出现在 timings（5.1s / 2.6s），last-success 新增小文件；已预热玩家（rank 95）**4ms / 200 / stale**，未预热玩家仍是 1s 后 503、重试后 200。
- **仍存在**：构筑响应 TTL 5 分钟，预热 25 分钟一圈 → 冷玩家仍可能 503 一次；预存覆盖是“最近 5 分钟内被轮到”的玩家，不是全量常驻。
- **回滚**：`cat /root/last-deck-detail-backup` 恢复 `statistics_portal.py` 后重启 web。

### 2026-11-06 21:35 前100构筑预热已上线（部分覆盖）；名次持久化未做（已被实际瓶颈替代）

- **已上线**：`statistics_prewarm.py 2eae2a2f` 增加构筑预热——同一预热线程按 15s 节奏轮转前 100 名，调用真实 `route('/statistics/api/build?player=…')`（缓存键与用户请求一致），已缓存且 <20 分钟跳过，worker 忙 / Side 持锁 / available<550MB 时让路；`statistics_server.py 1b46b199` 改为 5s tick：每 300s 一个范围 key、其余 tick 每 15s 一个构筑。config `prewarm.builds={enabled:true, interval_seconds:15, stale_seconds:1200}`。备份 `/root/last-build-prewarm-backup`。
- **验证**：`build_cursor_state` 实测走真实 route（`久 远` 3.3s 入队/计算），HTTP build 命中后 0.0s；但构筑走的是 portal 响应缓存（TTL 300s，不是 QueryRefresh 的 last-success），因此预热只覆盖“15s×100 名 = 25 分钟一圈内最近 5 分钟”的玩家，**不是全量常驻**。做到 100 名全部 5 分钟内新鲜需要约 1 个/3 秒（≈100% worker），不可行。
- **名次持久化未做**：SQL 归因显示 roster 的 22–50s 里 `deck_images` 一条全表聚合占 15.05s（已改为按卡组缓存 30 分钟），名次网络核验仅占很小部分；持久化名次收益低且会改动 120s 资格时效语义，故不做。
- **当前实测**：load 0.8–1.4（改前 2.3–3.5）；roster 刷新 7.0s（命中）/13.9s（冷）；matrix 15s（已预热，命中秒开）；缓存预算 64MB/256 key。
- **回滚**：`cat /root/last-build-prewarm-backup` 恢复 `statistics_prewarm.py`、`statistics_server.py`、`config.json` 后重启 web。

### 2026-11-06 21:25 整机 CPU 隔离 + roster 15s 聚合缓存：页面卡顿的主因已处理

- **根因（实测）**：collector 无 CPU 配额（峰值 80%）、replay_analysis 单局 76%，web 只有 1/3 权重 → 负载 2.3–3.5（2 vCPU 饱和）；web 自身 roster 每次刷新 22–50s，其中 `deck_images` 一条全表聚合 **15.05s** 是最大单项（不是名次网络核验）。
- **已上线**：
  1. CPU 隔离：`/etc/systemd/system/ygo-web.service.d/cpu-budget.conf` `CPUWeight 50→200`；`systemctl set-property ygo-collector CPUQuota=120%`（未重启 collector）。负载降到 **0.8–1.0**。
  2. 缓存预算：`statistics_refresh.py` `MAX_KEYS 16→256`、`MAX_BYTES 8MB→64MB`（磁盘 22GB 可用）。
  3. `statistics_dashboard.deck_images` 按卡组名逐项缓存 30 分钟：roster 刷新 22–50s → **13.9s（冷）/ 7.0s（命中）**；people/summary 与旧实现完全一致。
- **版本**：`statistics_dashboard.py 84d126fb`、`statistics_refresh.py 5935234f`、`top100.py 0fd37ea2`、`card_series.py 6e5fe2b6`、`statistics_prewarm.py 17a473af`。
- **备份/回滚**：`/root/ygo-web-cpu-budget.conf.bak-*`（unit drop-in）、`/root/last-roster-cache-backup`（两文件）、`/root/statistics_dashboard.before-bucket.py`；改回后 `daemon-reload` + 重启 web。
- **未做**：前 100 构筑预热（下一轮，需先观察 worker 余量）、roster 其它计数查询（约 1.9s）、前端并行/骨架屏。
- 证据：`workflow-results/statistics-query-profile-20261106/roster_sql_profile.py`、`roster-cache-compare-result.jsonl`（37.4/20.5s → 6.95/4.54s，people 一致）。

### 2026-11-06 20:40 卡组胜率/玩家排名提速已上线；矩阵纳入预存

- **改动**（已加载、已重启 web 两次）：`bot/top100.py 0fd37ea2`（200 范围先按“前100+已核验名次≤200”限制 SQL，允许集≥60% 自动退回原路径）、`bot/card_series.py 6e5fe2b6`（按参考版本+构筑缓存系列标注）、`bot/statistics_prewarm.py 17a473af`（新增 matrix 100/100 与 200/200 两个预热 key，轮转 6 个 key）。config `prewarm.include_matrix=true`。备份 `/root/last-matrix-roster-backup`、`/root/last-prewarm-matrix-backup`。
- **等价性**：固定名次态（全部150/全部未知）矩阵 cells/total/rows/columns 完全一致；100/100 与 roster 的 people/summary 完全一致。真实态下新实现可能多纳入 12 个本请求内刚完成核验的玩家（1166→1178），未核验仍排除、规则不变。
- **实测**：矩阵 200/200 冷计算 78–88s → **约 15s**；重启后首个请求 **48ms** 拿到 stale（后台刷新 15.1s）；matrix 100/100 冷路径 18s（3 次 503 重试）；roster 命中 18ms。**roster 冷计算仍 25–37s**，瓶颈是 `resolve_ranks` 对 100 名玩家逐个网络核验，不是 CPU；需要名次持久化才能再降，本轮未做。
- **预存**：`prewarm` 现为 6 个 key 轮转（recordings/card/matrix × 100/200），每 300s 一个；matrix/100-100 预计 20:52、matrix/200-200 预计 21:02 各完成首次预存，之后每圈刷新。命中仍是带 `saved_at` 的 stale，后台刷新，不标 fresh。
- **未做**：名次持久化、矩阵单元格（matrix-cell）预存、页面默认值改动。
- 证据：`exports/matrix-roster-20261106/README.md`、`workflow-results/statistics-query-profile-20261106/matrix-fixed-equivalence3.json`、`matrix-roster-accept-result.jsonl`。

### 2026-11-06 19:20 耗时优化正式封版：文档更新、GitHub 交付（push 待凭据）

- **线上状态（未再改动）**：`ygo-web` active（MainPID 477477）、`/health` 200；`side-inference.timer` enabled、服务 inactive；config 含 `side_inference.external=true` 与 `prewarm`（enabled、scopes 100/100+200/200、interval 300）；`data/prewarm-state.json`、`data/side-inference-state.json` 正常写入；WAL 128MB、Side 缓存 2728 条。
- **版本核对**：线上 5 个文件与交付分支逐字节一致：`statistics_server.py 9d2d83047ececcb5`、`statistics_prewarm.py d16c2c66d311a7a3`、`side_cache.py 17c3cc0ee38e7f52`、`side_inference.py 1a462fc6af479dfb`、`side_runner.py 2881fb4e7a5af005`（未重复上传、未重启）。
- **GitHub**：新分支 `delivery/query-perf-20261106`，提交 `957de6b`（7 个代码/测试文件 + `docs/STATISTICS_QUERY_OPTIMIZATION_20261106.md`），基于 master `49b785b`，工作区干净。**push 失败：本机无可用 GitHub 凭据**（HTTPS `SEC_E_NO_CREDENTIALS`；SSH `Permission denied (publickey)`），需在本机凭据环境执行 `git push -u origin delivery/query-perf-20261106`。未触碰 master 工作树（另一对话在用）。
- **文档**：工作区 `docs/core/FEATURES.md`、`docs/core/OPERATIONS.md` 追加本轮功能与运维章节（服务/状态文件/跳过原因/观察指标/回滚/版本摘要）；仓库内新增 `docs/STATISTICS_QUERY_OPTIMIZATION_20261106.md`（效果、新鲜度边界、并发限制、证据、回滚）；`PROJECT_HANDOFF.md` 本条目。
- **回滚入口**：Side `cat /root/last-side-lowmem-backup`；预热 `cat /root/last-prewarm-backup`；步骤见 `docs/core/OPERATIONS.md` 第 11 节与仓库交付文档第 6 节（config 只删对应段，不整份恢复）。
- **边界**：Side 分析新功能由另一对话单独集成验收，不并入本次封版。

### 2026-11-06 19:03 预热（录像/卡片 × 100/100、200/200）已加载并通过一轮验收；封版
- **加载**：`statistics_prewarm.py d16c2c66…`、`statistics_server.py 9d2d8304…`；config 合并 `prewarm`（`enabled=true, scopes=[[100,100],[200,200]], interval=300, include_recordings/card=true`，其他键未变）；备份 `/opt/ygobot/data/config-backups/prewarm-both-20261106-183039/`。**两次重启**：18:30:40 首次；发现 `saved_at` 因 key 未归一化而为空，修正后 18:37:17 再重启（MainPID 477477）。入口检查两次均 `entry ok (403)`。
- **轮转验收**（每 300s 一个 key）：18:42 录像100 `6.77s`、18:47 卡片100 `10.54s`、18:52 录像200 `9.22s`、18:57 卡片200 `11.31s`，均 `status=200` 且 timings 有真实计算；`prewarm-state.json` 记录每个 key 的 `saved_at/age` 与 `last_step`（本轮 `last_skip=null`）。首圈实际间隔 387–1321s，无跳过时约 20 分钟/圈。
- **用户命中**：22–215ms（4 个 key 全 200、`state=refreshing`、年龄 291–1266s）；同条件 4 并发 0.14–0.41s 全 200（一次刷新去重）；不同条件 4 并发 3×200/约 0.55s + 1×503 `query_busy`（未预热条件仍需排队）。
- **资源实测**：RSS 峰值 205MB、available 最低 692MB、web CPU 21.5 分钟约 90s（含 roster 与探针）、预热自身 37.8s/圈≈3.1% 单核、入库 +38 局/+2916 facts、WAL 128MB（上限）无异常、OOM 0。
- **Side 重叠**：18:35:59 Side 真实运行 273s 在首轮之前结束；18:49/18:59 两次 Side 被其自身内存门槛跳过（756<767），**本轮未出现预热撞 Side 锁**，`side_batch_running` 跳过未被自然触发（单测覆盖），如实记录。
- **口径与新鲜度**：卡片每次 32 次分桶查找，“32/32”= 32 命中 0 未命中；`fresh` 只表示 ≤30s 缓存窗口且 `stamp==snapshot_version`，该版本不含排名证据，30s 后必转 stale、DB 一写即 stale，不会无限延续；200 范围始终排除 `unknown/pending`。
- **限制**：仅覆盖这 4 个组合；卡片冷启约 16s；跳过会拉长每 key 实际间隔；不同条件并发仍可能 `query_busy`。回滚步骤见 `prewarm-acceptance-20261106.md` 第 9 节（恢复 `statistics_server.py`、删模块、只删 config 的 `prewarm` 段、重启并核对）。

### 2026-11-06 18:10 Side 批次低内存候选已加载并通过受控批次 + 首次定时触发（本项结束）
- **加载（最小范围，未重启 web）**：side_cache.py 17c3cc0e…、side_inference.py 1a462fc6…、side_runner.py 2881fb4e…，unit 门槛 **767MB**；入口检查两次 entry ok (status=403)（备用端口 18788）；备份 /opt/ygobot/data/config-backups/side-lowmem-20261106-180251/；web 未重启（MainPID 461103、NRestarts=3 沿用）。
- **冲突分支有界**：文件在批次期间被改时不再持旧快照重解析，直接 conflict(stamp_changed)；
un 释放旧快照后重试一次，仍冲突则本轮不提交。注入并发写入实测：重试成功、**峰值 268.7MB**、对方键保留、本批 20 条写入、既有 0 改动。门槛依据=max(333.7 正常, 268.7 冲突)+400 预留+10% ≈ **767MB**。
- **手动受控批次（18:03:28–18:05:16）**：
esult=ok、written=20、commit_status=ok、partial=false、peak_mb=238.9；缓存 2648→2668（+20，0 改动）；web RSS 峰值 129MB、Side RSS 236MB、available 最低 **638MB**、swap 无下降、OOM 0、WAL **128MB 不变**、入库 +2 局/+131 facts；批次中登录 0.035s、未缓存 6.09s（1 次重试）、已缓存默认页 12.16s（2 次重试，恰逢该 key 后台刷新 18:03:41；批次后重测 0.090/0.075s）。
- **定时器已启用并观察到真实触发**：18:05:59 首次触发即真实运行 
esult=ok、written=20（缓存 2668→2688）、peak_mb=240.8、152.5s；与手动批次间隔 43s、单实例锁生效、无重叠；下一次 **18:16:44**。
- **判据核对**：Side 真实完成有效推断并正确写入（两次共 +40 条，固定样本 payload 与旧实现一致）；资源与网页判据通过；skipped/partial/conflict/error 均未出现。
- 本项 Side 性能任务结束，不再追加功能；**预热仍关闭**，另行决定。
- 证据：workflow-results/statistics-query-profile-20261106/side-lowmem-acceptance-20261106.md、side-lowmem-candidate-20261106.md、side-mem-compare-result.jsonl（608→334MB、key/payload 一致）、side-batch-acceptance.json。

### 2026-11-06 18:02 Side 低内存候选：峰值 608→334MB，同条件结果一致，未加载
- 峰值来源已定位：旧候选在 
un() 与 commit() 各解析一次整份 45MB 缓存，且序列化先建整串。改为 json.load(文件句柄)、把已加载快照+指纹传给 commit（文件未变不再解析第二次）、json.dump 流式写。同条件实测 **608.0MB → 333.7MB**，耗时 155.8s → 71.5s，新增 20 条 key 与 payload **完全一致**、既有条目 0 改动；固定前缀（limit=0）3.5s / 238.9MB。
- 门槛按实测重算：333.7 + 400 预留 + 10% 余量 ≈ **767MB**（不再用 900，也不是拍 700）。当前 available 采样 744–902MB，仍按窗口执行。
- 契约核对：原实现 if side_cache.get(...): continue 就是“已有键永不重算”；生产只有这一条写入路径；键为 stat_builds.fingerprint，构筑变化自然产生新键，指纹不变时原实现同样不更新 → 本轮没有移除“更正同键”的能力，也未新增该功能。
- --max-seconds 边界：只能在**条目之间**停，单条 statistics_build_detail.query 不可中断（实测均 3.4s/条，热页缓存）；硬兜底 TimeoutStartSec=900，被杀不写缓存、旧文件完整、锁可被接管；partial/conflict/error/被杀 均不算成功。
- 新增 deploy/entry_check.sh：备用端口 18788 真起一次服务入口再杀掉，实跑 entry ok (status=403)；今后加载前必跑（17:24 NameError 事故留档）。
- **未加载、未重启、timer 仍 disabled**；候选包 exports/side-out-of-process-20261106/（unit 门槛已改 767），说明见 workflow-results/statistics-query-profile-20261106/side-lowmem-candidate-20261106.md。
- 下一步待确认：跑最小加载步骤（3 个 py + unit，**不需要重启 web**）→ 手动跑一次受控批次 → 按判据验收（Side 真实完成 + 网页响应 + WAL 异常增长/写速率 + 入库）→ 通过再启用 10 分钟 timer。若暂不执行，暂停与回滚旧批次各自影响见该文档第 9 节。

### 2026-11-06 17:55 状态登记：网页已恢复，Side 自动更新暂停，独立批次未验收
- **当前线上状态**：ygo-web active（MainPID 461103，NRestarts 累计 3，来自 17:24 那次 NameError 重启事故），statistics_server.py 打开 side_inference.external，**进程内 Side 批次已停**；side-inference.timer **disabled**；data/cache/side-inference.json 保留 2648 条，**读者照常可用**（只是不再自动更新）。
- **未验收**：独立批次在生产**一次都没真正执行过**（首次因 --min-available-mb 900 而 skipped/memory_low，缺口 140MB）。按判据这不算通过。
- **用户决定（17:51）**：不降门槛、不为腾内存重启 web、不循环等窗口、timer 继续关闭；下一步只降低批次内存峰值，不动线上配置。
- 待办：① 降低峰值（避免整份 JSON 解析/复制/序列化同时留多份）；② 核实“不覆盖已有键”是否与原契约一致；③ 说清 --max-seconds 的真实边界（只能在条目之间停，单条不可中断）；④ 加载前补真实服务入口启动检查（NameError 事故留档）。

### 2026-11-06 17:30 Side 批次已搬出 web 进程并加载；首次受控批次因内存门槛被跳过（未验收）
- **已加载**：`side_cache.py`（排他锁 + 只新增不覆盖 + 指纹复核 + 原子写）、`side_inference.py`（加载一次/结束一次提交、`deadline` 软超时、进度 state）、`side_runner.py`（单实例锁/死锁与 PID 复用接管/空闲门/`--max-seconds`/`--min-available-mb`/state）、`statistics_server.py`（`side_inference.external=true` 时不启动进程内 `_side_loop`）。config 已加 `side_inference: {external: true}`（ygo:ygo 600）。备份 `/opt/ygobot/data/config-backups/side-out-of-process-20261106-172352/`（`/root/last-side-out-of-process-backup`）。
- **重启事故（已恢复）**：首次重启因我把 `cfg` 用在 `main()` 之外（NameError）导致 web 约 30 秒 restart 循环；已改为在 `main()` 内读取 config 并重启，现 active、MainPID **461103**、NRestarts=3、health 200、journal 无新 Traceback。**timer 未启用。**
- **首次受控批次未启动**：`--min-available-mb 900`（实测峰值 485MB + 预留 400MB + 余量）当时 available 仅 744–837MB → 自动 `skipped/memory_low`，state 记录 `available_mb=760, gap_mb=140`，缓存 2648 条未变。按规则未放宽门槛、未启动。
- **网页侧改善（同窗口只读验收）**：Side 批次关闭后 web 空闲 RSS **96MB**（此前 350–420MB），峰值 297MB（未缓存查询后台计算时）；available 748→最低 584；swap 无下降；WAL **128MB 不变**；登录 11ms、已缓存录像 97ms、未缓存条件 12.2s/24.1s/7.0s 端到端**全部 200**（首次 503 后按 Retry-After 重试 1–4 次）。
- **不能算验收通过**：Side 批次没有在生产真正执行过（被门槛跳过）；按用户判据“任务被跳过不能单独算通过”。
- **待用户决定（未自行放宽）**：① 保持 900MB 等窗口手动跑首次受控批次；② 批准更低门槛的具体值（如 700MB）；③ 批准把批次人口缩到前 100 名单（属批次语义变化，可把峰值降到约 200–250MB）。决定后跑首次批次，通过再启用 10 分钟 timer。
- 证据：`workflow-results/statistics-query-profile-20261106/side-out-of-process-result-20261106.md`、`side-fixed-sample-result.jsonl`（旧 617.9s vs 新 72.5s、新增 key 与 payload 完全一致、既有条目 0 改动）、`side-acceptance.json`、`tests/test_side_batch.py`（17 项，Linux/Windows 通过）。

### 2026-11-06 16:45 Side 批次争资源：根因已定位，离线候选就绪，未加载
- **用户判定（16:25）**：上一轮多人使用只算“测试完成并发现问题”，**不算性能验收通过**；预热继续关闭、200/200 不预热、不新增排名持久化层。
- **根因（两层叠加，不单独归因）**：① `side_cache.get` 每判断一个候选都 `json.loads` 整份 **45MB** 缓存，`side_inference.run` 对每个玩家调用一次 → 旧实现 **limit=1 一次 run 就要 654s、峰值 475.7MB**（离线实测；limit=5 超 900s 未完）；② 该批次跑在 **web 进程内**（`statistics_server.py:155-173`，每 300s），与查询/刷新共用 GIL+CPU，于是“Side 资源竞争”与“单 worker + 查询锁排队”**叠加**：生产 web CPU 72–100%、RSS 峰值 416MB、积压录像刷新 185s/224s、登录请求 10s 超时、不同条件 4/4 503 且重试仍 503。
- **改动（保持冻结算法/参数/证据规则）**：`bot/side_cache.py` 增 `save()`（临时文件+`os.replace` 原子整份写回）；`bot/side_inference.py` 改为**加载一次、结束一次写回**（判断顺序/跳过条件/limit/inferred_side 全不变，增可选进度文件）；新增 `bot/side_runner.py`（单实例锁 O_EXCL+存活检查+过期接管、`--idle-require` 空闲门、`--max-seconds`、`--state` 进度快照）；`bot/statistics_server.py` 仅加开关 `config.side_inference.external=true` 时不启动进程内 `_side_loop`。
- **离线验证**：`tests/test_side_batch.py` **12 项通过**；同一副本上新实现 **limit=5 135s / limit=20 118s、峰值 483–485MB、既有缓存条目 0 改动**（旧实现 limit=1 654s/475MB）。
- **预算**：独立 oneshot（`User=ygo`）、`CPUQuota=50%`、`Nice=10`、`IOSchedulingClass=idle`、`MemoryMax=600M`、`--limit 20 --max-seconds 300`、timer 10 分钟（原 300s 改为 600s，属显式改变）；每次一次 ~44MB 原子写回（旧实现最多 20 次）。独立进程**仍共享整机 CPU/内存**，未绕过 web 配额。
- **待确认**：部署范围（4 个 py + 2 个 systemd 单元 + config 一个开关 + 重启 `ygo-web`）+ 回滚 + 受控窗口复测计划，见 `exports/side-out-of-process-20261106/README.md`。**暂不加载、不重启；不涉及 collector/qq/NapCat/nginx。**
- 复测通过后才决定是否启用 100/100 预热；预热 stale 仅表示“有旧结果可展示”，新鲜度/刷新完成/持续有效性需另测。
- 证据：`workflow-results/statistics-query-profile-20261106/side-cost-result.jsonl`（旧 654s/475MB）、`side-cost-new-result.jsonl`（新 135s/118s）、`concurrency{,2,3}-result.jsonl`；工作树提交见下条。

### 2026-11-06 16:25 两范围中间数据 + 多人使用验收结论（预热已离线实现、默认关闭未加载）
- **范围/语义核对**：录像页与卡片报表页默认 `self_range=100`、`opponent_range=all`；前100=`stat_current_top100`（官方名单，带 stale），前200=官方名单+每人排名核验（`ranks_for`：实时抓取、**进程内 120s**、未核验计入 unknown/pending）。
- **复用效果（离线）**：100/100 合格视角 1166，卡片宽表首次 14.0s → 分桶缓存命中后 **8.5s**；200/200 的选择集不稳定（两次连跑卡片 total 144→146、录像 848→882，unknown 1746/pending 28），**预热出的桶会因 key 变化废弃，故不对 200/200 预热**。录像路径不使用分桶缓存，预热只对“同一查询串”的 last-success 有效。
- **谨慎结论**：现有分桶缓存已承担“合格视角+构筑关联+卡片事实”，**不新建中间层**。新增 `bot/statistics_prewarm.py`（默认关闭）：只触发既有 `_cached_query_reply(background=True)`，同条件合并、有 pending 整轮跳过、每轮 2 key、失败不重试、不建表不写库；离线端到端验证——100/100 冷启动后台 19.5s 完成后，同 key 用户请求 **17ms 命中**（state=stale），重复预热 0.02s 不重算；5 项边界单测通过。启用需改 `bot/statistics_server.py` 加守护线程 + 重启 web（**未做，待确认**）。
- **多人并发（生产只读，16:03–16:14）**：同条件 4 人 **4/4 200**（1.25–2.04s，同一 saved_at，一次计算）；不同条件 4 人 **4/4 503**（~1s，Retry-After 5），+5s 重试仍 503，最慢 27.9s 才返回；重报表 503（入队后台）时**已缓存**的默认录像仍 200/0.37–0.46s，未预热的 100/100、200/200 则 503。积压刷新最终完成但耗时 **185s / 224s**（timings 证据），非永久失败。
- **资源异常已定位（非本轮代码）**：`statistics_server.py` 的 `_side_loop` 每 300s 在 web 进程内跑 `side_inference.run(limit=20)`，写 45MB `data/cache/side-inference.json`（16:15 仍在写）；期间 web CPU 72–100%、RSS 峰值 **416MB**、available 最低 **531MB**、swap free 1779→1399MB，**连 `/statistics/access` 登录都 10s 超时**。WAL 128MB 未变、无 Traceback/OOM/重启。这是“饥饿”的真正来源，不是查询锁或缓存。
- **建议**：先处理后台批次占用，再考虑启用预热；启用范围仅 100/100、周期 ≥15min、每轮 2 key（约 20–25s，冷分桶约 35s）、开关 `prewarm.enabled` 默认 false、回滚=关开关+重启 web。200/200 需先决定排名证据持久化/新鲜度语义。
- 证据：`workflow-results/statistics-query-profile-20261106/range-prewarm-and-concurrency-20261106.md`、`range-warm-result.jsonl`、`concurrency{,2,3}-result.jsonl`、`prewarm-offline-result.txt`；模块提交 `13a5962`（本地工作树，未推送）。
- 封版版本未改动：生产仍是 15:53 加载的那 7 个文件，本次只读验收。

### 2026-11-06 16:10 统计查询优化已部署并通过有界生产验收（本项封版）
- **部署**：7 个文件已上传/`py_compile`/核对摘要，`ygo-web` 重启一次（MainPID **444036**，NRestarts=0）；备份 `/opt/ygobot/data/config-backups/statistics-query-20261106-155336/`（路径亦写入 `/root/last-statistics-query-backup`）。
- **未重启**：`ygo-collector`（440798）**确实不需要**——`Store.current_top100_views` 在仓库内没有任何调用方，collector 不经过本包；`ygo-qq`（413366）未重启，向后兼容，下个自然重启才加载。
- **摘要**：`replay_alive.py` `1ae7e5da…`、`top100.py` `479e8003…`、`statistics_match_identity.py` `40bb5c47…`、`statistics_recording_names.py` `e9f35820…`、`statistics_recording_filters.py` `7c584028…`、`statistics_report_intermediate.py` `58b0d4ec…`、`statistics_card_report.py` `b4cfd908…`。
- **⚠️ 给后续改 `statistics_recording_filters.py` 的对话**：该文件现为“你方 15:45 版（`065f6b16…`，含 `early_player` + 卡组子串匹配）+ 本项一行 `decorate(...,identity=…,alive=…)`”。它是**已部署版本**，再覆盖时请保留这一行（否则录像存活/身份复用失效，不影响正确性只影响性能）。本轮没有回退任何他人改动。
- **关于卡组匹配**：确认 `63e3dbf`（11-04）引入的子串匹配在 15:20 的部署中被换回精确匹配，属意外回退；15:45 已由对应对话恢复，本轮**未代改**，只核对了“生产=子串匹配”与我方候选一致。“每一局的卡组都做子串匹配”由另一对话负责，本轮不涉及。
- **验收（15:53–15:59，真实请求、只读，详见 `workflow-results/statistics-query-profile-20261106/production-acceptance-20261106.md`）**：录像默认页缓存 **54–65ms**（total 5085）、首次计算 **2963/3382ms**；「未抽到」缓存 59ms、首次 18072ms；卡片宽表缓存 **6ms**（total 142）、首次 **35106ms（冷）→7973/7447/3651ms**；卡片单卡缓存 4ms。并发受控场景：重报表在算时无卡录像仍 **52ms 返回 200**，重报表自身 1.0s 后 `query_busy`（既有 QueryRefresh 行为）。
- **资源**：web RSS 195MB→峰值 ~306MB（两个刷新并发）→稳定 198MB；available 最低 721MB、验收后 783MB；swap free 无增长；PSI some avg10 4.69；WAL 128MB 未变（本包零写入）；入库 +6 局/+489 facts；journal 无 Traceback。
- **正确性**：固定快照完整 JSON 对照——录像 13 组、卡片 18 组 **0 差异**；部署态（生产基线+本包）再对生产对照 13 组 **0 差异**；受影响测试集基线 295 项失败 50、候选 320 项失败 48，**新增失败 0**（既有失败为缺 `data/cache`、无外网抓排名、`git show` 缺仓库等环境类）。新增 `test_replay_alive`（26 项，含符号链接/自指/并发删除/无法列举回退）与 `test_statistics_query_optimizations`（6 项）在 Linux 全通过。
- **封版范围（本项到此为止，不再追加结构优化）**：已优化并验收＝存活等价快路径、共享身份上下文、首局卡组批量查询、卡片未命中桶单次读取、单行事实合并快路径；已放弃＝`replay_alive` 派生表+writer、phase 投影表、录像页只取当前页对手上下文、light worker/门户调度分离；仍存在＝录像首次 2.3–3.4s 与卡片宽表冷 35.1s/热 3.7–8.0s 未达 2s/5s、未缓存重报表会 503 `query_busy`、符号链接自指仍使 `safe_replay_file` 抛错（既有边界，快路径行为一致）、collector/qq 未加载本包。
- **回滚**：`BK=/opt/ygobot/data/config-backups/statistics-query-20261106-155336`；恢复 6 个同名文件、删除 `bot/replay_alive.py`、`chown ygo:ygo`、`systemctl restart ygo-web`，再核对摘要与 8787/8788 健康。
- 证据：`workflow-results/statistics-query-profile-20261106/`（`p1b-p2-p3-result.md`、`production-acceptance-20261106.md`、`acceptance*result.jsonl`、`p4_ab_result.jsonl`）；候选包与补丁 `exports/statistics-query-20261106/`。

### 2026-11-06 16:05 本轮收尾（录像库 + 网页筛选）：文档已归档，代码已推送，生产已重启验证
- **交付**：录像库只读服务 `ygo-replay-api`（8792，经 8787 `/replay-api/`）+ 客户端 MoeCardWatch v1.5（按对局、双侧玩家/卡组、排名、整场下载、进度/预计时间）；网页录像筛选新增「我方玩家名」并恢复卡组子串匹配。
- **文档**：新增 `docs/topics/REPLAY_LIBRARY_20261106.md`（组件、API 契约、场次来源与根因、限速、客户端沿革、部署回滚、已知限制、验证记录）；`readme.md` 文档索引已加；`QUERY_API.md` §7（录像库）、§8（网页录像筛选）与变更记录同步；`workflow-results/replay-api-20261106/README.md` 补收尾段。
- **代码**：`cc0bcc9`（合并到 origin/master）与 `78ff25b`（卡组回到以对战为单位）均已 push；生产 `statistics_recording_filters.py` sha `065f6b16…`、`replay_api.py` 与仓库一致。
- **当前状态**：`ygo-collector`（MainPID 440798）/`ygo-web`/`ygo-qq`/`ygo-replay-api`/`nginx` 全 active；8787、8788 `/health` 200；8 路 worker 在线、claimed 恢复；对局索引 6,338 场。
- **遗留（不属于本轮）**：① R7 场次表回填待决策（见 `未来修改计划` §6 R7 / D8）；② 另一对话的“统计查询候选”未部署（其 filters 基于旧基线，直接部署会回退卡组子串匹配，需其 rebase 到 `78ff25b` 后再上）；③ 安卓端未接 `/replay-api`；④ 仍为 HTTP 无 TLS。
- **边界**：本轮只改录像库服务、网页录像筛选与客户端；未改统计口径、QQ 命令、采集拓扑或手机端。

### 2026-11-06 15:52 录像库卡组筛选回到“以对战为单位”（撤销逐局比较），已部署并推送 78ff25b
- 按用户意见：同一场 BO3 内换 Side 后，同一套卡组可能被判成不同卡组名，逐局匹配会把这类场次也算进来、容易误命中；改为**只用该场该方展示的卡组**做子串匹配（`self_deck`/`opponent_deck` 语义不变，`deck` 仍为任意一方）。
- 服务端 17 项单测通过（删掉了逐局的 `DeckMatchTests`）。生产实测：`self_deck=幕帘味美喵` 104、`幕帘` 308、`味美` 127、`耀圣` 483、不存在 0。
- `ygo-replay-api` 已重启（对局索引 6,338 场，8.3 秒预热）；客户端无需更新（v1.5）。
- 提交/推送：`78ff25b`（`cc0bcc9..78ff25b`，只改 `bot/replay_api.py`），`ls-remote` 已核对一致；文档 7.12 同步。

### 2026-11-06 15:50 用户授权直接部署+上传：collector 已重启，改动已合并到 origin/master 并推送（cc0bcc9）
- **先修基线**：本地 `D:\pythons\qq-replay-bot` 原来停在 29ee5cd（落后 origin 60 个提交），15:20 那次部署等于用旧基线覆盖了网页过滤文件，导致 `deck_matches` 子串匹配等新逻辑丢失。本轮改为在 `origin/master`（49b785b）的干净 worktree 上重做：只加 `early_player`（我方玩家名）和页面 `#playerName` 输入，保留远端已有的 `deck_matches(contains)` 等逻辑。
- **提交/推送**：`cc0bcc9`（`49b785b..cc0bcc9`），文件：`bot/statistics_recording_filters.py`、`bot/statistics_recordings.html`、`tests/test_recording_filter_params.py`、`bot/replay_api.py`、`deploy/ygo-replay-api.service`；`ls-remote` 已核对一致。本地 master 已 reset 到 cc0bcc9 并保留其他对话对 `tools/open_cloud_devices.ps1` 的未提交改动（其余陈旧文件已恢复为 HEAD）。
- **部署**：合并后的 filters/html 已 scp 到 `/opt/ygobot/bot/`（哈希核对 `065f6b16…`），`ygo-web` 与 `ygo-collector` 均已重启（collector MainPID `440798`、NRestarts=0）；**8787 公开统计链接现在也有玩家名输入和卡组子串匹配**。
- **验收**：7 个 worker 重启后全部自动重连（另有 android，online=8），claimed 恢复；`deck=幕帘味美喵` 134、`幕帘` 287、`不存在卡组xyz` 0；`player=风` 140；8787/8788 `/health` 均 200。网页录像筛选 16 组固定条件对比由另一对话在 `/tmp/deploy-stage` 做过 0 差异（基线为生产 15:20 版），本轮只多一个 `early_player`。
- 备注：仓库自带 `test_recording_filter_params` 仍有 3 个 `series` 相关失败（远端同样存在，属 fixture/参考漂移），与本轮无关；新增的 `test_player_name_filter` 通过。

### 2026-11-06 15:44 卡组名改回子串匹配（网页端修复 + 录像库按每局卡组）
- **网页端**：`bot/statistics_recording_filters.py` 的 `deck` / `opponent` 卡组条件原本是精确匹配（`值 in 列表`），部分名字搜不到。已加 `_deck_hit(value, needles)` 做**子串、忽略大小写**匹配（保留 `__unknown__` 语义），两处调用改用它；`ygo-web` 已重启。只读验收：`deck=幕帘味美喵` 134、`幕帘` 287、`味美` 134、`不存在卡组xyz` 0。**这是对 15:20 那次部署把该文件换成旧版（丢失子串）的修复**；生产该文件现在是「原 15:20 版 + early_player + _deck_hit」，其它聊天提到的 `reference` 提前加载差异仍未处理，留给他们合并。
- **录像库**：`/matches` 的 `self_deck`/`opponent_deck` 确认是子串匹配，并改为检查该玩家**每一局**的卡组（中途换卡组也能搜到）。只读验收：`self_deck=幕帘味美喵` 106、`幕帘` 334、`味美` 127、`耀圣` 483、`不存在` 0。服务端 19 项单测通过。
- 客户端无需更新（v1.5 仍适用）；8787 公开统计链接仍待 collector 重启（当前有在录）。

### 2026-11-06 15:40 统计查询候选：生产基线漂移已处理，等用户确认部署
- **生产现状（15:36 核对）**：web MainPID **432134**（15:20 被“统计网页录像筛选新增我方玩家名”那条改动重启，已加载 `early_player` 版 `statistics_recording_filters.py` sha `16787b0b…`），collector 366743、qq 413366 未变；三项服务 active。
- **漂移**：生产 `bot/statistics_recording_filters.py` 与 git `3c43417` 有 3 处不同（新增 `early_player` 过滤；`deck_matches`/`contains` 子串匹配被换回精确匹配；`reference` 改为提前加载）。其余 6 个候选文件与 `3c43417` 一致。
- **处理**：候选包的 `statistics_recording_filters.py` 改为**以生产 15:20 版本为底、只加 decorate 复用一行**（sha `60631277…`），不回退对方更新、不改卡组匹配语义；本地工作树仍是 `3c43417` 底（已提交 `2afa1ea`）。用 `/tmp/deploy-stage`（生产基线 + 本包覆盖）对 `/opt/ygobot` 复跑录像 16 组固定条件 → **0 差异**。
- **提醒其他对话**：15:20 那次部署把 `statistics_recording_filters.py` 里 `<3c43417>` 已有的 `deck_matches` 子串匹配改回了精确匹配（HEAD 有、生产现在没有），若那不是有意的，需要单独确认是否恢复；本轮没有代改。
- 其余结论、测量与部署/回滚材料见下面 15:25 条与 `exports/statistics-query-20261106/README.md`。**生产加载与重启仍需用户确认**，且当前 collector 未重启（`claimed` 非 0 时不要重启）。

### 2026-11-06 15:36 录像库卡组也改成双侧（我方/对手），并重排筛选区；客户端 v1.5
- 服务端 `/matches` 新增 `self_deck` / `opponent_deck`：按“我方/对手”角色过滤卡组，角色与排名筛选一致（我方=player 或左方，对手=opponent 或另一名玩家）；旧 `deck` 保留“任意一方”行为。服务端 17 项单测通过。
- 生产实测（临时令牌，测完删行）：全部 6,328；样例 `灬安小沫丶(幕帘味美喵) vs 梦里的御遇域(混沌太阳神)` 四条件同时筛 → 1 且命中；`self_deck=幕帘味美喵` 104；`opponent_deck=混沌太阳神` 29。
- 客户端 **v1.5**（`exports/MoeCardWatch-v1.5-win64.zip`，13.2MB）：筛选区重排为“标签在上、输入在下”，第一行四个输入（我方玩家 / 我方卡组 / 对手玩家 / 对手卡组），第二行日期+按钮，第三行排名；不再挤成一行。客户端 23 项单测通过。
- 文档：`QUERY_API.md` 7.12 补 `self_deck`/`opponent_deck` 与实测；使用说明/README 同步。旧 v1.4 包已删。
- 仍未做：collector 未重启（8787 公开统计链接的网页玩家名参数待窗口）。

### 2026-11-06 15:28 录像库玩家名改成双边可填（我方/对手），服务端 + 客户端 v1.4
- 服务端 `/matches` 新增 `opponent`：与 `player` 同时填时要求这一场里有两个**不同**玩家分别匹配（谁在哪边都行）；只填一边按任意一边匹配。排名筛选的“我方”=player、“对方”=opponent，未填时仍按席位（左/右）。
- 生产实测（临时令牌，测完删行）：全部 6,321；`player=Ssaumel` 2；`opponent=罗夏hb` 35；两者同时 1；同名 0。服务端 16 项单测通过。
- 客户端 MoeCardWatch **v1.4**（`exports/MoeCardWatch-v1.4-win64.zip`，13.2MB）：录像库顶部改为「我方玩家 / 对手玩家 / 卡组」三个输入框；客户端 23 项单测通过。旧 v1.3 包已删。
- 文档：`QUERY_API.md` 7.12 补 `opponent` 语义与实测；`使用说明`/README 同步。
- 仍未做：collector 未重启（8787 公开统计链接的新 `player` 参数仍待窗口）。

### 2026-11-06 15:26 统计网页录像筛选新增「我方玩家名」；8788 已生效，8787 待 collector 重启
- 需求：网页和 PC 端的录像筛选都支持玩家名作为条件。PC 端 v1.1 起就有「玩家」输入（v1.3 仍保留），本次只补网页。
- 改动：`bot/statistics_recordings.html` 在「我方情况」加 `我方玩家名` 输入（`#playerName`），`currentParams()` 带 `player`；`bot/statistics_recording_filters.py` 的 `_query` 增加 `early_player`，按 `row.player` 包含匹配（≤64 字、大小写不敏感），空值不过滤。已上传 `/opt/ygobot/bot/`（ygo:ygo），`py_compile` 通过，**重启 ygo-web** 并在 8788 生效。
- 只读验收（生产库直接调 `query()`）：基线 5,864 个有效视角；`player=风` → 137 且样本全属该玩家；不存在的玩家 → 0。D 仓库新增 `test_player_name_filter` 通过；同文件另有 3 个 `series` 相关失败为既有 fixture/参考漂移，与本改动无关。
- **未做**：collector 未重启（当前 `claimed=11`，在录），所以 **8787 公开统计链接的录像筛选还没有 `player` 参数**，需等一个空闲窗口重启 `ygo-collector`；重启会打断在录对局当前局的起始。
- 文档：`QUERY_API.md` 新增第 8 节（统计网页录像筛选接口 + `player` 参数 + 部署状态），变更记录同步。

### 2026-11-06 15:25 统计查询优化候选完成（P1b/P2/P3）：等价验证通过，生产未部署
- **状态：候选，未部署、未重启。** 生产仍是原实现：web MainPID 404571、collector 366743、qq 413366，均 active（15:21 核对）。授权范围内的本地/离线实现已完成，上线等用户集中确认。
- **replay_alive 派生表+writer 不采用**：先按父目录指纹做跨请求复用，被 Linux 测试证明存在同一时间粒度漏检（目录 mtime 可被 `utime` 还原、ctime 粒度内连续改动指纹相同），无法与 `safe_replay_file` 等价。改为**每次请求列一次父目录、按目录项类型判定**的无状态快路径（`bot/replay_alive.py`）：普通文件=存活、其他确定类型=不存活、符号链接/未知类型/无法列举/含 `..`=回退原函数；POSIX 才允许“目录项缺失即判死”。不落库、不需要写连接、无 TTL、无 WAL。
- **共享身份上下文**：`eligible_views` 一次算 captures/metadata/pairs 并随 basis 返回；`decorate` 复用同一份身份与存活结果，不再重复读 `stat_evidence`；首局卡组由逐行 2 条 SQL 改为一次临时表 JOIN。
- **卡片宽表 `raw_tables`**：32 个桶各自全表扫 `stat_card_facts` → 缺失桶并集**单次读取**+按 digest 哈希拆回各桶，逐桶 `_identity`/`_get`/`_put` 键与失效语义不变；`_merge_fact_rows` 增加单行快路径。
- **等价验证**：固定快照完整 JSON 对照（离线副本 `/tmp/query-profile-20261106/bot.sqlite3`、`now=1793946000`、真实 replays）——录像 16 组、卡片 18 组条件**全部 0 差异**；脚本 `p2_compare.py`/`p3_compare.py`+`p2_compare_diff.py`。受影响测试集（44 模块，Linux 干净 stage）：基线 295 项失败 50、候选 320 项失败 48，**新增失败 0**（既有失败为缺 `data/cache`、无外网抓排名等环境类）。新增 `test_replay_alive`(21) 与 `test_statistics_query_optimizations`(6) 在 Linux/Windows 均通过。
- **测量（交替 A/B，取最小/中位）**：录像默认页热态 3.36–4.09s→**2.29–2.78s**；录像 limit100 3.36–4.09→2.29–2.50s；卡片宽表热态中位 14.8→**12.6s**（最小 10.4→8.7s）、冷态 19.3→15.2s（另一次冷态 55.2→30.7s）；卡片单卡 3.37→2.18s。峰值内存：录像 71.4→74.0MB（+3.4%）、卡片宽表冷 255.8→260.6MB（+1.9%）、**热 269→292.5MB（+8.8%，在 +10% 内但余量小）**。零新增写入。
- **未达候选目标**：录像 2s、卡片宽表 5s 均未达到；剩余热点是 `stat_card_facts`(226k 行) 与 `stat_evidence.payload_json` 的读取（冷态为磁盘 I/O），不是重复计算。phase 投影表、录像页只取当前页对手上下文、light worker 均未做，理由与预计收益见结果文档第 5 节（**light worker 不采用**：默认页已降约 30%，且上次 canary 资源回退原因未定位）。
- **候选包与部署材料（未执行）**：`exports/statistics-query-20261106/`（`payload/bot/` 7 个文件 + `manifest.json` + `README.md` 含备份/上传/重启/验收/回滚步骤）。需重启 `ygo-web` 与 `ygo-collector`（后者会打断录制派发，须挑无录制窗口并经用户确认）。回滚=恢复备份 7 文件（含删除 `bot/replay_alive.py` 前先回滚引用方）并重启同批服务。
- 证据：`workflow-results/statistics-query-profile-20261106/p1b-p2-p3-result.md`、`p4_ab_result.jsonl`、`tests-base2.log`/`tests-cand2.log`；工作树 `.tmp-ops/p1b-20261106`（git 未提交）。
- 下一步：等用户确认后按 `exports/statistics-query-20261106/README.md` 部署并做真实页面验收；若验收不通过按第 6 节回滚。

### 2026-11-06 15:12 录像库新增排名筛选（我方/对手 = 全部|前100），客户端 v1.3
- 服务端 `/matches` 增 `self_rank` / `opponent_rank`（`all`|`100`）：填了 `player` 时我方=该玩家、对方=对手；未填按席位（我方=`players[0]`、对方=`players[1]`）；两者都 `100` 即“前100内战”。榜单取 `stat_current_top100`（当前名单，非录像当时排名），随对局索引每 120 秒重建。
- 生产实测（临时令牌，测完删行）：全部 6,307 场；我方前100 2,065；对手前100 2,060；双方前100 472；指定 top1 玩家 115 场（加 self=前100 仍 115）。
- 客户端 MoeCardWatch **v1.3**（`exports/MoeCardWatch-v1.3-win64.zip`，13.2MB）：录像库新增「我方排名」「对手排名」两个下拉（全部/前100），并提示语义。服务端 15 项、客户端 23 项单测通过；`ygo-replay-api` 重启后预热 8.6s，collector 未动（MainPID 366743）。
- 文档：`QUERY_API.md` 7.12 已补参数与实测；旧包 `MoeCardWatch-v1.2-win64.zip` 已由 v1.3 取代。

### 2026-11-06 15:10 待办登记：R7「服务器观战写法导致的场次表停更」（仅文档，未改代码/数据）
- 已写入 `QQ观战统计系统_未来修改计划.md` §6 R7（P1 待办），并在 §14 加决策项 D8（A 入库回填 / B 一次性回填 11-04 后 / C 只读侧兜底）。
- 结论：`replay_sessions` 自 2026-11-03 21:19 后无真实场次（11-04/05/06 覆盖率 0%，0/4,686；11-03 09:45 后 5,154 份录像仅 37 行且全为 `prefix:`）。根因是真实写入只挂在本地 Spectator（`service.py:2059 on_session` → `watch.py:2210` → `store.py:313 record_session`），11-03 切 server-only 后不再触发，`recover_sessions_from_prefix` 已是 `return 0` 兼容桩；远端证据/账本有 `session_id/game_no`（账本 3,312 条）但无回填路径。
- 影响与兜底：录像库 v2 已用「表→账本→证据」三级回退，不受影响；构筑/详情等 join `replay_sessions` 的读取点对 11-04 后数据退化。本轮只读查询与文档，未改库、未重启、未发 QQ。

### 2026-11-06 15:05 录像库 v2：按对局检索/整场下载（服务端 + 客户端 v1.2 已上线）
- 需求：下载单位从“单份录像”改成“一场对局”（文件夹 + JSON 带胜负/卡组）；允许一键下全部；下载不能占满 3 Mbps；前端要进度和预估时间。
- 服务端 `bot/replay_api.py` v2：以 `replay_sessions.session_id` 聚合对局，胜负/卡组取 `stat_views` + `stat_builds.deck_type` + `stat_build_series`（`prefix:` 或无 session 的老录像单局成场）。新接口 `GET /matches`（player/deck/from/to/page）、`GET /match`、`GET /match.zip`（整场 zip：`日期_A_vs_B/` 下每局 .yrp + 每局 `N_game.json` + `match.json`；目录名不含卡组，卡组在 JSON 里；`raw=1` 才附原始 evidence）。v1 `/search`、`/download` 保留兼容。
- 带宽：所有下载共享全局令牌桶 **200 KiB/s（≈1.6 Mbps）**，并发 4 路，超时 503；索引内存缓存，数据变化时后台重建（冷建约 5 秒）。
- 生产实测（临时令牌，测完删行）：`ping version 2`；`matches` total=8202、total_bytes=6.5MB（.yrp 本身很小，均 ~700B/场）；`match.zip` 2.5KB 含 `1_….yrp / 1_game.json / match.json`；无令牌 401。
- 客户端 MoeCardWatch **v1.2**（`exports/MoeCardWatch-v1.2-win64.zip`，13.2MB）：录像库按对局一行（双方/比分/卡组/局数/大小），勾选多场或“下载全部（当前筛选）”，先给总大小与预计时间，下载中显示进度/速度/剩余时间，可停止；每场解压成一个文件夹。客户端 23 项单测 + 服务端 13 项 + 本地 Tk 端到端通过。
- 边界：刚入库的对局可能短暂没有胜负/卡组（统计入库有延迟），刷新即可；`.yrp` 在服务器上很小，主要体积是未下载的原始 evidence JSON；仍是 HTTP 无 TLS。
- 文档：`.tmp-ops/query-merge-20261105/docs/topics/QUERY_API.md` 第 7.12 节已补 v2 契约与验收；证据 `workflow-results/replay-api-20261106/README.md`。
- 追加（15:35）：用户截图里是旧 v1.1 窗口（列：时间/双方玩家/小局/大小/场次，无勾选框、无“下载全部”），且旧窗口玩家为空——原因是 v2 服务端把兼容 `/search` 的字段简化了。已修：`/search` 恢复返回 `players`/`focus`/`session`/`game_no`（生产已验证返回玩家名），并给录像库窗口标题加版本号 `录像库 v1.2.0 · 萌卡观战助手`，避免新旧混淆。zip 重新打包，SHA256 `315629B2…2EAF2F`。

### 2026-11-06 14:25 查询「开通查询」：保密名单内可自助重发激活码（已上线）
- 用户反馈激活码只发一次、登不上。改为：已开通账号再次私聊“开通查询”即调 `/query-api/admin/reissue` 重发新码（旧待用码作废，不注销已有会话）；回复不再写“本条消息不会重发”，改为提示以后可再发命令取新码。停用账号仍拒绝自助恢复（提示联系管理员）。
- **同时补权限口**：线上 `qq.allow_all_users=true`，原来任何 QQ 用户私聊“开通查询”都能建号；现改为与「观战设备」「令牌分发」同一保密名单（`remote.token_*`，未配置回退 `statistics.*`；私聊名单外明确拒绝、群内名单外静默）。`watch_token_command._allowed` 改名公开为 `confidential_allowed()`，两功能共用。帮助清单新增“开通查询”行，仅名单内且有普通使用权限的人可见；群里 @ 触发空消息走同一 `help_text()` 判定。
- 代码：`bot/query_core.py`（`admin_reissue` + `_admin_call`）、`bot/service.py`（重发链路、名单门、`help_text`）、`bot/watch_token_command.py`、`bot/help.py`、两个测试文件、`docs/topics/QUERY_API.md`、`docs/WATCH_DEVICE_TOKENS.md`。commit `49b785b` 已推送 master（远端 49b785b 核对一致；push 需 `-c http.sslBackend=openssl`，本机普通权限下 GCM 登录被沙箱挡住，完全权限下完成）。
- 验证：Linux 副本（/opt/ygobot 生产基线 + 本次文件）查询 57 项 + 令牌 25 项全过（82）；映射回归 188 项与改前基线逐条对比，失败/错误集合完全相同（11F/8E，均为既有环境/缺 fixture 问题），无新增失败。生产 `admin/reissue`：无令牌 401、不存在账号 404；`py_compile` 通过；部署后源码摘要与本地一致（service `a53eee5b…`、help `ff5cb2a9…`、query_core `07d1171d…`、watch_token `00abe4e5…`）。
- 部署：仅重启 `ygo-qq`（14:20:28，PID 353542→413366），**未重启 NapCat/collector/web**；8787 `/health` 200，启动日志显示 NapCat 已连接。备份 `/opt/ygobot/data/config-backups/query-reissue-20261106/`（4 个原文件，来自仓库 HEAD 字节）。
- 待用户实测：私聊发“开通查询”应收到新码并可在安卓端登录；帮助/单纯@ 应只在保密名单内显示该行。
- 边界：仅在命令入口校验名单；已在名单外但持有旧 refresh 令牌的账号不会被即时踢下线，也未在登录/刷新时重查名单（当前 2 个查询账号均在名单内）。

### 2026-11-06 14:40 P1b 核实：父目录 mtime 不足以等价 safe_replay_file（未实现）
- `safe_replay_file` 实际条件：拒绝绝对/越界路径；普通路径要求 `is_file()` 且 `not is_symlink()`；含 `..` 或目录缓存路径时 resolve 父目录并做 root 包含校验，文件符号链接再 resolve；最终要求 `is_file()`。
- 因此父目录 mtime 只能做失效提示，不能单独保证：祖先符号链接目标变化、权限/属性变化、文件被替换为符号链接等情况可能不改父目录 mtime；无法确认时必须回退 `safe_replay_file`，不能默认 alive=true。
- P1b 保守方案：缓存只作 hint；命中仍需检查关键条件（至少最终 `lstat` 常规文件、非符号链接；祖先含符号链接或指纹不一致直接回退原函数）。writer 未刷新期间旧记录不得被信任：读取以目录/路径指纹为准，writer 只负责回填/撤销，不参与读判定。
- 需进一步实测：精确校验下缓存还能省多少；若必须每路径 lstat，收益会明显小于 P1a 的 0.75s。未改代码、未部署；下一步先实现保守读路径和 writer 钩子。
- P1a 仍是独立离线原型，不是生产组件；`p1_replay_alive.py` 的 300s TTL 不作为语义依据。
- **新鲜度方案（待实现）**：每 digest 记录其 rel_path 父目录的 mtime 指纹；读取时只 stat 唯一父目录，目录 mtime 变化即重查该 digest 的文件存在性；导入/删除/清理钩子显式 invalidate/refresh；权限/无法确认新鲜度时回退 `safe_replay_file`。不再用固定 300s 隐式接受删除误差。
- **写入方案（待实现）**：查询只读连接只 SELECT；独立 writer（collector/store 或维护 worker）用独立写连接批量 upsert，设 busy_timeout，记录锁冲突/写放大；派生表缺失或 writer 维护失败时，查询回退旧文件检查，不报错、不误排除。
- **phase 投影（待实现）**：`stat_view_phase(digest,player,observed_game_no,updated_at,source_generation)` 由 capture metadata 派生；导入、后补证据、局次更正、关联变化时刷新受影响视角；缺失/版本不明回退现 `decorate`/phase 判定。
- **共享快照（待实现）**：`query_snapshot()` 统一返回合格视角 + alive + phase + build/deck 基础字段；录像只对当前页 hydrate/decorate；卡片 `raw_tables` 按缓存未命中桶单次有序取数、有界聚合，保留 32 桶 key/版本失效/等价卡/未知/分母。
- 下一步：实现 P1b 模块与钩子、接入 `eligible_views`/录像/卡片，固定快照逐字段验证；light worker 最后按真实资源数据决定。生产加载仍等完整候选集中确认。
- `p1_replay_alive.py`：`replay_alive(digest,alive,checked_at)`，当前 TTL 300s；缺失/过期/已死回退文件检查并回写；重复路径按 any；提供显式 `invalidate`。
- 测量范围（均为离线副本、组件级，不含 `eligible_views`/注解/HTTP）：原文件检查 **3.02s**（13,070 digest）；首次建表+回填 2.18s；热读 **0.75s**。**0.75s 不能当端到端提速。**
- **未决 1：新鲜度。** TTL 300s 不能自动视为符合原资格语义：TTL 内文件删除、路径变化或失效仍可能 `alive=true`。受控导入/删除/清理钩子应即时撤销/刷新；外部文件变化无法由 DB 钩子覆盖，必须在“短 TTL+读前校验 / 文件监听 / 放弃存在缓存回退旧检查”之间明确取舍，由用户决定，不能隐含接受 300s 误差。
- **未决 2：写入归属。** 查询使用只读连接，读穿回写不能写该连接或破坏读事务边界；应由独立 writer（collector/store 或维护 worker）批量 upsert，明确 busy/锁冲突和写放大控制；派生表缺失或维护失败时，查询必须回退旧文件检查，不能报错或误排除。
- **尚未**接入 `eligible_views`/导入/删除/清理；`stat_view_phase`/共享快照、P2–P5 未开始。未部署、未改生产。
- 下一步从 P1 接入与正确性闭环继续：先定新鲜度取舍和 writer/fallback，再补 phase；本轮不追加实验。

### 2026-11-06 13:58 统计查询最终实施与验收方案（仅文档，未启动实现）
- 用户要求不再零散原型，改为一份合并方案并最终生产验收封版。已写 `docs/archive/STATISTICS_QUERY_FINAL_PLAN_20261106.md`，沿用既有测量，不重复 profiling。
- 主线：共享 `query_snapshot()`；两个窄中间表 `replay_alive`/`stat_view_phase`（导入/清理维护、可回退、一次性回填，写 WAL 需实测）；录像只 hydrate 当前页；卡片 `raw_tables` 单次流式 + 保 32 桶缓存 key + build 去重；最后再有界 light worker。
- 阶段 P0–P5 粗估 9–14h；候选目标 2s/3s/5s（非承诺）；验收覆盖真实默认、代表带卡、卡片宽表、重报表并发，测首次/缓存、正确性、内存、入库、WAL、503。
- 待用户集中决定：是否批准两个窄表+回填/WAL；2/3/5s 是否作验收目标及未达时接受可实现水平还是停止；并发验收是否允许受控窗口；light worker 预算/保留。下次先查五小时用量，再连续推进；本轮未启动实现/生产操作。

### 2026-11-06 13:10 新服务：录像库只读接口（`/replay-api`，客户端可检索+下载全部录像）
- 上线 `ygo-replay-api`（`/opt/ygobot/bot/replay_api.py`，`127.0.0.1:8792`，SQLite `mode=ro` + `data/replays/` 只读）；8787 nginx 增 `location ^~ /replay-api/` 后优雅 reload。**未重启 collector/web/qq/NapCat**，collector MainPID 部署前后同为 `366743`。
- 鉴权沿用 `wt_` 设备令牌（`watch_tokens`，sha256）；接口 `GET /replay-api/ping|search|download`；检索按 digest 去重合并多视角副本，越界路径/非 `.yrp` 一律拒绝。
- 受控自检（临时令牌，测完删除该行）：直连与 8787 反代 `ping` 200、`search` total=**13200**（0.22–0.48s）、`download` 688B 魔数 `yrp2b`；无令牌/错令牌 401；`/health` 200 不变。
- 客户端 MoeCardWatch **v1.1**（`exports/MoeCardWatch-v1.1-win64.zip`，13.2MB）右上角新增「录像库」：按玩家/日期检索、多选下载到 `data\downloads\<玩家>\`。25 项客户端单测 + 12 项服务端测试 + 本地 Tk 端到端通过。
- 边界：全库只读——任何有效令牌可读 14 天保留期内全部录像（按用户明确选择）；仍为 HTTP 无 TLS；无独立审计日志；`/replay-api/` 走 8787 的 3M 出站，批量下载会占带宽。
- 证据/回滚：`workflow-results/replay-api-20261106/README.md`；nginx 备份 `/root/nginx-backups/ygobot.bak-replay-api-20261106-125841`。
- 接口文档已同轮更新：`.tmp-ops/query-merge-20261105/docs/topics/QUERY_API.md` 改为「查询 + 录像库」两套接口，新增第 7 节（入口/鉴权/三个 GET/错误码/限额/部署/验收/回滚/客户端对接）与第 8 节变更记录；同轮复核 8443 `/query-api/status` 401、`/query-api/admin/list` 404，8787 `/replay-api/ping` 401。

### 2026-11-06 13:50 无卡 recordings 轻路径 canary：资源回退，已回滚；C0 只读开始
- **阶段 B 状态：原型评估结束，查询改写未形成可上线收益，阶段目标未完成。** 带卡预筛、无卡快路径均停止；跳过 phase 的用例语义不一致，不计提速；“全量 decorate/2s 不可达”仅指当前实现和测量，不推断所有实现。
- 候选已按批准加载：重 8 key/4MB/4 queue + light 8 key/4MB/4 queue = 原总 16 key/8MB/8 queue；目录分离 `last-success`/`last-success-light`，`*.tmp` 不被清理 glob 删除；备份 `data/config-backups/portal-light-20261106-131503/`。
- canary 13:16–13:46：窗口内**没有自然 recordings/card-report**，只有 2 次 roster，资源竞争场景**未验**；web RSS 191→最高 433MB，一个 D 状态线程累计 CPU 10:26，available 最低约 476MB、swap 792MB；无 web-errors，health 200；正确性 smoke 通过。**资源回退原因未定位，不归因新增 worker**；日志只能证明 2 次 roster 完成，不能证明/排除后台保活、预热或其他任务；不再追加线上实验。
- 按停止条件**回滚**：恢复 `statistics_portal.py`/`statistics_refresh.py` 原 hash（`7d37aa94…`/`6bdef7fc…`），只重启 web；web PID 404571，collector 366743 未变，health 200；回滚后 RSS 71MB、5 线程、available 819MB。
- C0 只读分析：默认宽表 77.4s；`raw_tables` 55.86s（32 bucket），单次全量 facts 16.94s/225,386 行/峰值 83.6MB；两者**不可直接比较**，16.9s 仅下界参考。报告 `c0-card-report-analysis.md`。
- C1 仅范围提案：`c1-scope.md`；只做默认宽表一条路径，保留 32 桶/缓存失效/等价卡/未知/分母语义，不取消分桶、不建聚合表、不加并发。**峰值 160.8MB/177MB 需下次在相同环境重测旧实现后校准，177MB 仅暂定参考、不是整机安全保证**；旧/新交替少量轮次、记录冷热/缓存命中，差异在波动内记“未证明收益”；请求内复用须校验资格/revision/projection，不能只看 cache key。固定快照对照，未证明收益即停。**下次先检查五小时用量；本轮余量不足，未启动 C1**。
- 证据：`b-light-refresh-result.md`、`portal_light_recordings.patch`、`b_light_refresh_test.py`、`c0-card-report-analysis.md`、`c1-scope.md`。B 轻路径未保留线上；C 未开始实现。

### 2026-11-06 12:45 阶段 B 无卡快路径原型：phase 语义阻断，无明显净收益，按约停止
- 离线原型保留 `eligible_views` 全量资格/文件存活，只对当前页做对手 hydrate/decorate。默认页四个 phase 全选时旧 total 4,136 vs 新 5,536（旧会排除 `first_player`/`observed_game_no` 未知行），**结果不一致**；无 phase 时一致，但热态仅 4.17→3.33s（约 0.8s）。
- 要精确 phase 必须全量 decorate 取 `observed_game_no`；当前页优化只能省对手上下文（热态 0.1s 量级），资格检查+decorate 主导，2s 不可达。
- 门户：`/statistics/api/recordings` 与 `card-report` 共用 `_query_compute_lock`；最小轻锁/轻队列分离未实现，需单独评估。
- 按约停止：不部署、不重启、不加索引/投影/缓存、不进入 C/D。原型 `workflow-results/statistics-query-profile-20261106/b_nocard_prototype.py`，报告 `b-nocard-result.md`。
- B 仍未完成（保留）：精确 phase 语义+当前页详情、门户锁分离、3s/并发验收。

### 2026-11-06 22:55 离线事件分类工具与实测（只读，未部署）
- 新增 `tools/qq_offline_events.py`（标准库，支持 jsonl/gz）与 `tools/test_qq_offline_events.py`（6 项分类测试全过）；把 `qq_offline`（账号离线）与 `connection_state=reconnecting`（接口断连）分开计数。
- 只读拉取 10.4MB 诊断（11-02 16:58 → 11-06 22:43）分类：共 12 段；**账号离线 2 段**（11-04 02:25 持续 38 分、前 60 秒发送 **0**；11-06 11:37 互踢、前 60 秒发送 5）；接口断连 10 段（119 分钟，不触达腾讯）；两段均在 150 次失败后转人工。
- 结论：无证据支持“发送导致账号离线”；11-04 02:25 原因仍未确认（是否有其他端登录未知）；唯一可复现缺口是**转人工后账号恢复不自愈**，需 resume 或重启。
- 证据：`workflow-results/qq-offline-20261106/report.md`、`episodes.json`。观察期文档 §9 已挂工具入口。
- 未改生产代码、未重启、未登录、未发消息；`bot/qq.py`、`bot/qq_recovery.py` 摘要仍为 f193f99b…、1aed6397…（与本地一致）。`ygo-qq` 于 14:20:28 有重启（NRestarts=0），非本会话操作。
- 待用户决定：候选 `auto_resume_probe_seconds`（默认 0=关闭，命中 online 才恢复、始终不登录）需改 `qq.py`/`qq_recovery.py` 并重启一次，与观察期“禁止改链路后重启”冲突，须明确授权。

### 2026-11-06 12:40 账号观察期纪律生效：确认暂不换号（仅文档，取代 12:30 条方案与待确认项）
- 用户确认：11:36:02 本机 QQ 登录的正是 3528698561（同号）→ 本次掉线定性为**双端互踢**；发送突发不成立（3.8 天 846 次发送、p95 6 条/分、峰值 10 条/分；连接错误前 120 秒内有发送仅 13/586）。
- 决策：**默认不换号**。仅三种判据可切换：修掉双端登录后 30 天内仍 ≥2 次 `KickedOffLine` 且无其他端登录；出现功能限制；账号被封。新注册号不得直接接管。
- 新增 `docs/core/QQ_OBSERVATION_PERIOD_RULES.md`（禁止项/掉线 SOP/换号流程/备用号养号时间线/结束标准）；`AGENTS.md` 顶部加同内容摘要，有效期至 2026-12-06 或用户解除。
- 原 P0/P1/P2 作废：生产已有 `bot/qq_diagnostics.py`（api_response 含 retcode/elapsed_ms）、`OutboundGate`(1s/2s)、healthcheck 三态（接口断/未登录/假在线）；实测发送量远低于闸门，无参数调整依据。
- 未改代码、未重启、未登录、未发 QQ 消息；仅只读查询服务器诊断。观察期内无需开发，每周看一次 `qq_offline` 与 `connection_error` 聚类即可。

### 2026-11-06 12:30 阶段 B 带卡原型停止；B 其余待办保留
- 最终结论：**当前带卡预筛＋reason 补算实现未获得稳定净收益，且 used、等价卡验证尚未完成，因此不具备上线条件。** 单卡 44→22s、多卡 18→22s（部分更慢）；reason 补算 13–28s（1.07M facts，索引不覆盖 drawn/used）；`used` reason 差 1 行；等价卡未真正验证。
- 按约停止：保存原型 `workflow-results/statistics-query-profile-20261106/b_reason_prototype.py` 与报告 `b-reason-result.md`、`b-baseline.json`；不部署、不追加索引/投影、不删除 `filter_reasons`、不转 C/D、不再追加实验。
- 阶段 B 仍未完成（保留待办）：无卡路径 SQL 筛选与分页、当前页详情加载、门户排队/在线 503 的并发验收。
- 生产代码未改；3s 目标未达；空闲窗口成功不算并发验收。

### 2026-11-06 12:30 QQ 登录失效取证与发送保护方案（仅文档，未改代码）
- 用户要求先准备清单与补丁、之后再一起实施；本轮只读 `account-guard/bot/qq.py`、`launcher.py`、`ssh_tunnel.py` 与交接，未改代码、未登录、未操作线上、未发 QQ 消息。
- 复核纠正：`qq.py:178` 是 WS 重连指数退避（1→30s），登录由人工扫码（`launcher.py:96`）；“每 10 秒报连接断开”属 `ygo-qq ↔ 3001`，不等于重新登录 QQ。据此撤回“重连风暴加重风控”的表述。
- 方案分三轮独立回滚：P0 发送观测（`data/qq-send.jsonl` + `data/qq-state.json`，零行为变更）；P1 三态守卫（ws_down/napcat_offline/login_invalid）+ 重试分类（retcode≠0 不重试）；P2 有界队列（capacity/TTL/断线清空不补发，默认关闭先 shadow）。
- 判据先行：本机 11:36 QQ 进程是否同号、掉线前发送量、近 7 天版本/配置变更；三项都不成立时结论为“原因未定”，只上 P0/P1 观察两周。
- 明确不做：不改 NapCat 版本、不自动重登、不做内容级去重、不设“风控阈值”参数。未承诺阻止登录失效。
- 证据：`docs/archive/QQ_SEND_GUARD_AND_LOGIN_EVIDENCE_PLAN_20261106.md`。待用户确认 4 项（同号与否、是否先只上 P0、告警通道、P2 参数来源）。

### 2026-11-06 11:42 QQ 机器人无响应：NapCat 账号被踢下线（待扫码，未处理）
- 现象与直接原因：11:37:41 NapCat 日志 `[KickedOffLine] [下线通知] 你的账号当前登录已失效，请重新登录`（3528698561），11:37:42 账号离线；11:37:54 重开 Worker 转二维码登录，等待扫码。ygo-qq 自 11:37:45 起每 10 秒报 `连接断开或无法建立`，`ss` 无 3001 已建立连接；`healthcheck.py check` 唯一 issue 为 `QQ 接口无响应（OneBot 未连接）`。
- 排除项：collector/web/qq/nginx 均 active，ygo-qq NRestarts=0、napcat 容器 Up 2 days；8787=200、SSH 正常、无 OOM/内核 kill；11:38 available 580MB、PSI some avg10=39.3 但未造成卡死，与 11-03 fork 堵死不同。
- 恢复：需账号本人扫码（NapCat WebUI 仍只监听 127.0.0.1:6099；二维码属登录凭证，本次未外发、未留存）。扫码后 ygo-qq 会自动重连，无需重启服务。历史同类：11-04 01:32/02:24/08:35 离线，10:11/10:28 快速登录报“身份/登录态已失效”。
- 待确认：本机 11:36:02 新起一个 QQ 进程；若登录同号会与 NapCat 互踢。本轮未扫码、未重启、未发 QQ 消息、未改配置。

### 2026-11-06 11:25 统计查询阶段A只读 profiling（未改代码）
- 状态：collector/web/qq active、NRestarts=0；测量时 DB 819MB/WAL 8.2MB、available 647MB、PSI some 39.73、load 1.97；探测期间 WAL 28.6MB。
- 在线：card-report 与 recordings（无卡/带卡）均 503 `query_busy` ~1s，web CPU 49.2%；自然重查询占锁，未主动触发。
- 离线副本：card-report 冷 87.7s / 热 21.5s / 13.4s，16,886–16,890 条 SQL；热点是逐视角 `_report_builds` 插入，facts 选择已走 `stat_card_facts_digest`，无全表扫。recordings 默认 14.3s（snapshot 12.0s）、带单卡 41.9s（snapshot 33.1s）。
- 结论：卡片慢在“上万小 SQL + Python 逐视角 + 冷缓存”，不是缺索引；录像慢在 snapshot 全量物化。阶段 B 建议：录像 SQL 筛选/分页先做；卡片先消除逐视角临时插入再 SQL 归并；不建表/索引。
- 证据 `workflow-results/statistics-query-profile-20261106/README.md`；离线副本 `/tmp/query-profile-20261106/`（858MB，待阶段 B）。未改代码/未重启/未清缓存。

### 2026-11-06 卡片统计与录像筛选优化方案（仅文档）
- 用户要求整理方案；已输出 `docs/archive/STATISTICS_QUERY_OPTIMIZATION_PLAN_20261106.md`。路线：有限 profiling → 录像 SQL 筛选/分页及轻查询路径 → 卡片 SQL 归并 → 仍慢的常用统计按需预聚合。
- 文档包含三态/分母/等价卡口径、历史更正与到期的增量维护、离线回填追平、写放大约束、验收与回滚；性能数字是建议目标，未经本轮生产测量。未改运行代码、未操作生产、未重启，保留其他聊天状态。

### 2026-11-06 11:06 本机探针弹窗修复（800A0409，仅 PC 端）
- 现象：`%TEMP%\ygo-alert-<pid>.vbs` 弹「行1 字符46 未结束的字符串常量」，弹窗从未成功过；邮件通道一直正常（10:28 traceback 告警即如此）。
- 原因：`Show-AlertPopup` 把含 CRLF 的多行正文塞进单个 VBS 字符串。改为逐行字面量 + `& vbCrLf &`，正文截 900 字，并清 2 天前残留；判据/阈值/服务器未动。
- 验证：4 组用例（多行/超长/空/尾换行）经 `cscript` 实编译 `exit=0`，中文与引号正常；真实调用已弹窗；11:04 计划任务照常 `ok health=200`。
- 坑：编辑该 ps1 会丢 UTF-8 BOM，而 5.1 `-File` 对无 BOM 文件按 GBK 解析→脚本直接报错不跑。已恢复 `EF BB BF`，以后改完必须复查首字节。
- GitHub：`0129b52` 修复 + `3c43417` 文档已推送 master（`ls-remote` 核对一致）。push 必须加 `-c http.sslBackend=openssl`，本机 schannel 报 `SEC_E_NO_CREDENTIALS`；克隆用 `.tmp-ops/query-perf-20261106`。
- 文档：`docs/topics/ALERTING_AND_WAL_20261106.md` 新增 C 节（现象/根因/修法/验证法/BOM 与 GBK 约束/排错表），本地与仓库已同步。
- 服务器：`/opt/ygobot` 无此文件（纯 PC 端工具），本次服务器无需改动。

### 2026-11-06 11:05 查询层补丁上线（edc621d）：轻/重闸门、单飞、构筑预计算
- 用户要求的查询补丁已完成“改→验→部署→推送”。commit `edc621d8e8650d6fa7aae4aaeb9eca2731e3980e`（master 同摘要）；改 `bot/query_core.py`、`query_api.py`、`query_setup.py`、`watch_api.py`、`config.example.json`，新增 `bot/query_precompute.py`、`tools/precompute_query_cache.py`、`deploy/query-precompute.*` 与 4 个测试。
- 关键：原 `_cached` 的全局 `_compute_lock` 会串行所有门户请求，改为按 key 单飞（同 key 只算一次，负缓存 2.5s）；轻(6)/重(2) 双闸门（排队 0.5/1.5s）；门户 `query_busy` 透传 `Retry-After`；`player_decks` 先读磁盘预计算（`data/query-cache/build/`，有新录像则跳过）。
- 验证：Linux 副本 66 项查询测试 65 通过（1 项缺 `test_card_statistics` 辅助文件，环境缺文件）；10:49 重启 collector，8787=200、8443 未登录=401、NRestarts=0、无 Traceback。
- 预计算：`query-precompute.timer` 已启用，05:30 跑，前100→订阅，单轮 60 人/90 分钟；dry-run 119 个目标正常；首次 11-07 05:31。
- 备份 `data/config-backups/query-perf-20261106-102150/`；回滚恢复 4 个 py+config 后重启 collector。
- 未做：app 真机端到端未复测；预计算缓存等首次 timer。

### 2026-11-06 11:05 WAL 写放大修复（085d540）：未变行不再重写
- 定位：重启后 `service.sync_replay_facts` 的内存 `_fact_signatures` 清零，把 14 天窗口内 **14,636** 份录像全部重导；每份约 40 卡 × 2 个宽索引 ≈ 80 页，串行约 9–10 次提交/秒；`stat_card_facts_extra` 占 WAL 88%、`digest` 5%。不是证据上传（10 分钟 17 条）或 web 写。
- 修复：`bot/statistics_facts.py` 逐行比较 `stat_card_facts`，字段+copies 全同则跳过 UPSERT；`stat_views`/`stat_games` 仅在有变化时更新；evidence 先写；revision 仍按既有契约每次真实导入 +1（`test_statistics_intermediate` 要求）。未改查询语义/索引/冻结逻辑。
- 实测：改前 collector 4.81MB/s、WAL 959–1982MB；改后 0.42–0.91MB/s，checkpoint 后 WAL 0→8.2MB；目标 ≤1–2MB/s 达成。`wal_checkpoint(TRUNCATE)` 在 web 重启后仍 busy，按用户预案停 collector+web 数秒完成 `(0,0,0)`，11:00 重启，8787/8788=200、top100=100、NRestarts=0。
- 正确性：3 个固定 digest 改前/改后明细完全一致；全表总数因窗口内新录像增加（+511 行），非改写；facts 相关 65 项测试通过（含 13 项 facts）。`/statistics/cards-report`、`/statistics/cards-extra`、`/statistics/matrix` 均 200。
- 备份 `data/config-backups/facts-wal-20261106-105533/bot/statistics_facts.py`；回滚恢复后重启 collector。
- 未做：长读事务钉住快照的根因未改；c) 索引瘦身未做；a) 批处理因 b 已达标未做。

### 2026-11-06 09:55 告警重构 + WAL 截断 + collector 写锁崩溃修复（已上线、已推 GitHub）
- A（告警）已上线：`tools/server_health_watch.ps1` 重写。PSI 只在 `avg300≥40%` 且健康 >2s/非 200 时弹；新增 OOM、NRestarts 增加、journal 新 Traceback、WAL >2GB、盘可用 <8GB 的即时报；每天 09:00 一封资源摘要；夜间 PSI 只发邮件。09:46 实跑 `available=983MB psi10=0.02 psi300=4.39 oom=0 restarts=(0,0,0) wal=6MB disk=23.1GB trace=2`，未越线，仅发摘要；状态文件新增字段与旧 state 兼容。
- B（WAL/DB）已上线：09:38 WAL 10.57GB、盘只剩 14GB；先 `sqlite3 .backup` 到 `data/backup/pre-wal-20261106.sqlite3`（811MB），`PASSIVE` 全量后 `TRUNCATE` 成功，WAL→0。09:52 又涨到 1.98GB 且 `PASSIVE` 卡在第 1381 帧（有长读事务钉住快照），停 collector+web 数秒再 `TRUNCATE`（`0|0|0`），重启后 WAL 停在 `journal_size_limit` 的 **128MB**。
- 代码（commit `a8b1eb5`，已推 master）：`bot/store.py` 写连接 `busy_timeout 5s→30s`、`journal_size_limit=128MB`；`bot/service.py` 的 `top100_loop` 增加兜底异常，不再因 `sqlite3.OperationalError: database is locked` 打死 collector（当日 05:36、05:58、09:41–09:43 共 4 次，崩溃点固定在上游 `top100.py:88 DELETE stat_current_top100`）。
- 生产：collector 于 09:53 重启（含其他聊天已落盘的卡图/设备页代码），`NRestarts=0`、8787=200、前100正常刷新；web 09:53 一并重启，8788=200。文件摘要 store `f7bed1dab2f926c8…`、service `d5e346bd13ff104a…`；原文件备份 `data/config-backups/wal-fix-20261106-1793929468/`。
- 遗留：写放大未定位——collector 约 10MB/s 写入、DB 大小/行数不变，已排除 `stat_card_facts` 整表重写（按 digest/player UPSERT）；叠加长读事务即可把 WAL 推到 GB 级，现由 2GB 告警兜底。未做 VACUUM、未删录像/快照、未动安卓。
- 证据与回滚：`docs/topics/ALERTING_AND_WAL_20261106.md`（GitHub 同文）、`data/health-watch/watch.log` 09:44–09:54、`/opt/ygobot/data/backup/pre-wal-20261106.sqlite3`。

### 2026-11-06 09:29 设备与观战页支持逐条下载录像
- 新增 `GET /statistics/replay/<replay_id>`（管理员会话内）：按 `replays.rel_path` 读原始 `.yrp`，`Content-Disposition: attachment`；非法/不存在 404。
- `statistics_devices.html` 的「最近入库对战」表新增「下载」列，每行 `.yrp` 链接；同一 digest 的多收录对象仍合并一行。
- 验证：最新 id 14650 → 200/613B/`yrp2`；错误 id 404；devices 页 200 且含下载列。
- 部署：备份 `data/config-backups/device-download-20261106/`；重启 ygo-web（active，8787=200）；GitHub master `2ecafd3`（父 `1f88e32`），安卓未动。
- 收尾文档：`docs/topics/CARD_IMAGE_AND_DEVICE_DOWNLOAD_20261106.md`（卡图本地优先/超先行、设备页下载、平局协议、部署与回滚）。collector 已于 09:23 重启，分享页新代码生效。
- 09:51 查卡慢命令提示：`service.py` 的 `SLOW_COMMAND_HINTS` 增 `card_search`，先回“查卡中，完成后把结果发到这里。”，结果再单独发；重启 ygo-qq；GitHub `0072e2a`（已 rebase 到 `a8b1eb5`）。

### 2026-11-06 09:10 卡图本地优先+百鸽image id映射（机器人/网站已生效，分享页待collector重启）
- 问题：卡密≠卡图文件名（58406693 的图实际在 super-pre `101307051.jpg`），机器人查卡与网站缩略图按卡号取图 404；super-pre 对普通卡也 404（80/80 抽样），仅 share 页有 onerror 回退。
- 改动（commit `1751f5f`，父 `dd13f88`，安卓未动）：新增 `bot/card_image_cache.py`：百鸽卡页解析 `/pics/(\d+)` 映射到 `data/card-image-ids.json`；原图按卡密存 `data/card-images/<卡密>.jpg`，缩略图 `data/card-thumbs/<卡密>.webp`；先本地、缺图才联网；普通卡先按卡号取 momobako，命中不查百鸽页。`card_search.py` 查卡与兜底 URL、`statistics_local_cards.py` 缩略图调度、`page_ui.py` 分享页 URL 全部接入。
- 验证：58406693→101307051（0.35s），原图 109622B（首次约10.5s，之后本地），缩略图 6652B；普通卡 2511 原图 0.24s、缩略图 0.03s；`web_thumb` 1s 内可出图；`card_image_payload` 返回 base64。网站已有 `101307051.webp`，映射后直接命中。
- 部署：备份 `data/config-backups/card-image-local-20261106/`；已重启 ygo-qq、ygo-web（均 active，8787=200，8443=401，无异常日志）。**未重启 collector**（当时 claimed=8），`page_ui.py` 分享页新代码已落盘但旧进程仍用旧代码，待空闲重启生效。
- 容量：全量约 1.2–1.5GB，实际构筑用卡 3,198 种约 260MB；磁盘 41.9GB/可用 15.1GB，可容纳。未批量预取，按访问懒加载。
- 回滚：恢复备份三文件并删 `card_image_cache.py`（先停用引用再重启 qq/web）；映射/图片缓存可保留。
- 09:20 追加超先行（commit `1f88e32`）：卡号 ≥ 100,000,000（如 `101307061`）优先 super-pre——`ensure_full`/`ensure_thumb` 跳过百鸽页，`page_urls`/`full_url` 直接给 PRE，网站 `/statistics/card-thumb` 对超先行 302 到 PRE 原图；普通卡仍 momobako 优先。super-pre 源实测约 11KB/s，136KB 首图约 12s（浏览器/手机直连通常更快），之后本地；未做并行 Range。
- 09:23 用户确认后重启 collector（pid 346161，2 秒起来）：8787=200、8443=401，qq/web/collector 均 active；claimed 7→0、3 worker 在线/4 active，任务板按既有行为重派；分享页 `page_ui` 新代码已加载。至此本次改动全部在生产与 GitHub（master `1f88e32`），安卓未动。

### 2026-11-06 08:24 查询订阅写权限已开放（全局+1278389701）
- 用户授权开放订阅/取消订阅写权限。备份 `/opt/ygobot/data/config-backups/query-writes-20261106-082144/config.json`，`query.writes_enabled` false→true，重启 `ygo-collector` 加载。
- 事故与修复：首次重启后服务循环失败，日志“config.json 无法读取或格式错误”；原因是重写后的 config 属主为 root:root 600，而服务 `User=ygo` 读不到。改回 `ygo:ygo 600` 后重启，08:23:22 恢复；8787/8443 正常。期间 nginx 502 约 90 秒。
- 重启影响：任务板 claimed 7→0；2 个 worker 仍自报 active（pp-c4-tingfengmian、android-1278389701），7 个房间重新发现/等待，采集限流 concurrent_limit 4；进行中的录像可能缺当前局开头，客户端会补传已完成对局。
- 写权限：`POST /query-api/admin/writes {"identity":"1278389701","enabled":true}` 返回 ok；DB `query_users` 该号为 `writes=1,status=active`。全局 true 已随重启生效。可写入口仅 `POST /query-api/subscriptions`（订阅/取消订阅），查询与管理接口不变。
- 回滚：账号写权限可热关（同接口 enabled=false）；全局需把 `writes_enabled` 改回 false 并重启 collector。

### 2026-11-06 08:15 安卓查询端8443连通性已恢复（安全组放行）
- 现象：安卓 v1.3「戏王版权局」报 `SSLHandshakeException: connection closed` 或 `SocketTimeoutException ... port 8443 after 15000ms`；同一手机 8787 `/health` 正常、8443 超时。核服务器：nginx 8443 正常监听，自签证书 CN/SAN=101.201.108.188（RSA3072/SHA256，至2036），主机无防火墙，tcpdump 抓不到任何外部 SYN。判定不是 nginx/服务，是阿里云安全组未放行 8443；带 VPN 时的 SSL 报错是 VPN 本地代理先接后断的假象。
- 处理：用户在控制台给安全组 `sg-2zeeo98na5xbmuxgdk3n` 增加入方向 允许/自定义TCP/8443/8443/0.0.0.0/0（优先级1）。08:13:27 起 nginx 日志出现 `MoeCardQuery/1.3` 从 39.170.111.5 的 `POST /query-api/login 200`、`GET /query-api/top100 200`、`GET /query-api/subscriptions 200`，安卓端已能登录查询。
- 说明：app 高级选项需接受自签证书；8443 现对全网开放，登录仍需 QQ+一次性激活码，后续可考虑 nginx 限速或来源白名单。本次未改服务器代码、未重启、未改 nginx。证据：`/var/log/nginx/access.log` 08:13 三条及 07:58—08:12 仅 127.0.0.1 的测试记录。

### 2026-11-06 08:20 内存告警核对：PSI 偏高属实，服务未挂（只读）
- 08:18 本机探活弹窗「可用 620MB / PSI 49.29%，连续 2 次」：触发条件是 PSI some avg10≥10%（620MB 高于 300MB 门槛），08:08 21.08% 与 08:18 49.29% 两次；告警邮件经 smtp.qq.com:587 已发出，toast 缺 WinRT 类型失败后退到 VBS 弹窗。同类告警 1 小时内不再弹，PSI 回落即清零。
- 只读实查：8787 健康 200、SSH 正常、dmesg 无 OOM；整机 1740MB、available 611—652MB、swap 已用 581MB；PSI some avg10 45—51、avg300≈25，full avg300≈24，CPU 87—97% 空闲，压力来自内存回收/换页。ygo-web cgroup MemoryHigh 420MiB、high 事件 350,956、oom_kill 0；bot.sqlite3 798MB、-wal 6.7GB（昨夜约 5.0GB 仍在涨）、-shm 14MB，页缓存仅 645MB。
- 另发现：ygo-collector 今晨 05:36:08、05:58:22 各异常退出一次（status=1，sqlite3.OperationalError: database is locked），systemd 已自动重启，NRestarts=6，05:58:27 起 active 并正常派发观战；非 OOM。ygo-web 仍 01:42:00 起 NRestarts0，ygo-qq 06:31:30 起 active。
- 未做改动/重启/QQ，未改探活阈值。可选后续：本地 PSI 阈值 10%→25—30% 或改连续 3 次以降噪；或按 11-05 诊断做低峰 WAL checkpoint + DB 写重试，均需用户明确授权。证据：data/health-watch/watch.log 行 893—902 与 state.json，及本次只读 SSH 采样。
- 待办已登记 `QQ观战统计系统_未来修改计划.md` §7 **O6（待批准，A 重构判据/B 先治 WAL/C 只关弹窗）**；同处标注 WAL 6.7GB 已越过 §3 的 >6GB 提请线（S0.5 具备提请条件）。本轮未改脚本、未动服务器。

### 2026-11-05 23:30 卡片统计卡住只读诊断（未修复）
- 用户报卡片统计卡住。只读核对：23:20:47 card-report 成功但耗时266.7秒，23:27:19 roster保活391.4秒；23:14—23:25请求均503“正在准备统计结果”（query_busy）。接口只等1秒，页面约12×3秒后放弃，远短于重算时间。
- 根因是冷读而非死锁：stat_card_facts（100.8万行）count 24.7秒，CPU仅0.96秒、读盘122.6MiB；有效随机读约5MB/s（顺序盘236MB/s）。库812.9MB、WAL5.03GB、page cache约606MB，web cgroup MemoryHigh420M且high事件69,747次，工作集超出缓存；唯一刷新线程又被240秒榜单保活占满，旧结果只留180秒，503时无旧结果可显示。
- 6013751修的是后台批次占查询锁，不能解决本次冷读变慢；本轮未改代码、未重启、未写生产。建议见 workflow-results/card-report-slow-20261105/诊断.md（放宽旧结果保留、保活自适应、降低单次扫描、低峰checkpoint截断WAL）。

### 2026-11-05 安卓贡献分支已合入GitHub（生产不变）
- 用户明确授权后，隔离树完成merge commit acb8996（父8dd6112/fe91ea5），普通push及ls-remote核GitHub master完整摘要acb899695f43212acdfaea7cc638e2a9523e7142。安卓42文件迁入clients/android，Git对象与上游逐一一致；原作者3提交保留；现有文件仅README追加入口，服务器代码/根忽略规则不变，未构建或部署/重启。GitHub已关联作者账号dRcLoD，当次contributors接口尚未刷新，无需重绑邮箱。证据workflow-results/android-merge-review-20261105.md。生产加载状态仍以下方既有记录为准，保留他聊改动。

### 2026-11-05 安卓分支merge影响评估（未合并）
- 实查远端master=8dd6112、usertools_android=fe91ea5（Drcold三提交）；历史不相交，允许独立历史的merge-tree模拟仅README/.gitignore冲突，现有服务器运行目录及依赖无差异。正确保留主分支忽略规则/说明并隔离安卓目录，可不改现有服务器程序。未merge/commit/push、未构建或部署/重启。贡献者显示还需作者提交邮箱关联账号，未核绑定。证据：workflow-results/android-merge-review-20261105.md；本地主master落后且有他聊改动，实施需基于最新远端隔离树。此条不改变下方生产状态。


## 当前状态：2026-11-06 11:42（**QQ 机器人自 11:37:41 起无响应**：NapCat 报账号登录失效并转二维码登录，ygo-qq 每 10 秒重连失败，需账号本人扫码恢复，详见顶部 11:42 条。collector/web/nginx active、8787=200、ygo-qq NRestarts=0、napcat 容器 Up 2 days、无 OOM；11:38 探针 WAL 55MB、盘可用 22.1GB。部署与性能状态仍见 09:57 快照及 docs/topics/ALERTING_AND_WAL_20261106.md。）

### 2026-11-06 夜间性能修复、部署与GitHub收尾
- 用户授权刷新后自动实施/部署/正常push/网页耗时验证及08:00前收尾，上限共享50%，约40%转收尾。01:05读数0%，01:51最后实查39%；只使用本次窗口，未用重置券/额外预算。所有改动保存可运行，临时Edge/SSH隧道/本机代理已关闭。
- 运行01bbb6c含卡片事实投影与紧凑表示、最多32个稳定磁盘桶、保活让位及按耗时退避、旧结果30分钟时间标识、10分钟有界前端退避、矩阵/额外卡后台缓存；同步矩阵排除恢复回归已修正，最终相关151项139通过/10失败2报错，与基线同名问题无新增ID；投影4、Node5、矩阵5专项通过。未改变命名/首局/Side/胜率算法，未加统计线程/内存，未做VACUUM/checkpoint或改事实有效期。
- 仅web分阶段加载，最后01:42:00 PID287954；final-verification.json核9源码及真实新PID，active/NRestarts0、健康200。collector284272/01:16:57、QQ245073/11月5日20:22:10在本轮每次部署前后均不变；collector既有NRestarts2不冒称本轮解决。最后web约221MiB/整机available767MiB，OOM/Max均0，high仍有事件。
- 实际统计准备：整表约22.6—33.3秒、单卡7.9秒、手坑组合15.6秒、否定条件5.3秒；首次排队+轮询整表曾82秒，不能以503一秒或旧缓存毫秒冒称新计算。常查重复约0.008—0.104秒，矩阵重复0.021/0.040秒，均保留旧/新标志。最终真实生产HTML/JS/API经本机隧道由Edge验证卡片、额外卡、矩阵、录像、设备；设备60→120刷新保留、390px截图已看；单CDN缩略图0.278秒。其他功能及未验边界见唯一发布文档；不是公网8443/手机端到端或全天高峰验收。
- GitHub普通push并ls-remote核master=dd13f88872850548ebada94341ec11abab05ac63，运行代码01bbb6c9eb5b2f920ff3991558bb4f305e1af769；acb8996安卓合并为祖先，clients/android共42文件树对象与基线完全一致，README/.gitignore未改，无force。隔离树.tmp-ops/web-night-20261106，工作树干净。
- 唯一完整发布/性能矩阵/约束/回滚：docs/wrapup/WEB_PERFORMANCE_NIGHT_20261106.md。证据workflow-results/web-night-20261106/：github.json、final-verification.json、browser-live/results.json、timings*.jsonl、final-test-comparison.json和各deployment*.json。原始缓存64MiB载荷/96MiB文件/96条/5分钟；成功响应16项/8MiB，均有界清理。WAL仍约5GB，首次宽查询和持续回收/04:15备份周期等未完全解决，不称永久不卡。
- 整体回滚：/opt/ygobot/data/config-backups/web-night-c0f221c-1793899500恢复最初7文件，再从web-night-6f6b8b5-1793900440恢复两个HTML，核摘要/属主/语法后只重启web；最后一步portal回退可用web-night-01bbb6c-1793900516。绝不回滚/删除主库WAL或录像。保留其他聊天更新；一次性qq-2本轮结案后删除，旧qq每小时任务保持暂停。


### 2026-11-05 文档收尾完成
- 用户要求收尾：更新慢的原因、6013751修正、7项验证及50ms单次接口证据、回滚和未验边界已写入性能文档；GitHub master=8dd6112eafe7c293893120ebae05ad177f078284已核。当前最终策略优先于初版“后台任务共用查询锁”描述。本次仅文档、交接与索引更新，无服务器访问/重启或重复测试。

### 2026-11-05 21:55 更新慢修正已上线
- 线上排名持续8秒取锁失败；解除整批Side及后台分析持有网页查询锁，保留CPU单核预算。7专项通过；正确/statistics/api/roster已200/0.050秒，collector未变。首次验收URL错误404另记，不冒称成功。备份query-starvation-1793886878；证据workflow-results/statistics-performance-20261105/query-starvation-deploy.json与query-starvation-http.json，细节见性能文档末节。收尾共享读数88%，仍在70→90授权内；未做新长期压力/真实生产浏览器验收。

### 2026-11-05 统计性能与CPU保护已部署并上传
- 用户授权最多20个百分点，70%起、收尾86%。代码ff41e8e、文档49c734a，GitHub master完整摘要49c734ac8cd2087b895279ac14bd6837f8628f8c已核。排名/卡片/录像同条件单次后台刷新，180秒有时间标记的旧结果、有限自动重试及完成自动更新；队列/快照有界，重任务共用锁。不改冻结算法。
- web254754于21:38:20加载；collector250603/21:05:59不变、QQ未重启。CPUQuota100%=web及子进程约一个核（非整机限额），CPUWeight50；实际cgroup已核，11源码匹配、双健康200。首次准备7.302/19.940/3.331秒；重复响应15/5/81ms，前两者标旧，不能称首次计算毫秒级。
- 49项本次通过；真实浏览器最终页面+生产数据本地夹具验证排名100行、录像26组、卡片142行，未冒称生产登录整页。备份/opt/ygobot/data/config-backups/statistics-ff41e8e-1793885893；详情docs/archive/STATISTICS_PERFORMANCE_20261105.md，唯一发布证据workflow-results/statistics-performance-20261105/发布记录.md及deployment.json、runtime.json、browser.json、github.json。没有长期压力或全组合对照，其他进程资源仍共享；保留其他聊天状态。







### 2026-11-05 21:06 安卓旁证、设备页与业务分离已加载
- 用户允许可能中断在录的短重启，随后要求业务分离、等待认领等于等待观战；额度53%起上限+15再+5（73%）。4c6e25f于20:54:56加载；a8c517a于21:05:59/21:06:03加载。collector250603/web250644/QQ245073，三服务active/NRestarts0；13源码+drop-in摘要匹配，8787/8788=200。未push、未重启QQ或观战客户端。
- collector只通过轻量gateway转发统计及公开录像页面到web；web不可用503，无进程内统计回退。已实际停启web验收：collector PID/启动时间未变，status/health200，空上传413拒绝，web恢复200，现有公开录像链接200。未用真实claim/上传写测试数据，不称手机全链路验收。后续按docs/topics/SERVICE_BOUNDARIES_20261105.md选择重启范围，优先于旧“统计更新也重启collector”规则；共享的入库/任务/上传/schema/gateway改动仍可能需collector加载。
- 页面胜负/可信局次/来源与60条历史翻页已上线；等待数改为capture-status.waiting_rooms且同QQ90秒有效期，线上15=15而任务板0；后续生产快照13。真实浏览器读取生产页面/API本地快照显示13，60→120并刷新保留通过；不冒称实时生产浏览器登录验收。采样缺失/过期显示未知，保留5秒缓存及刷新时间差。
- 定点56项通过；分离79项77过/2既有失败，在8d59f48复现两条相同失败，未扩大冻结逻辑修复。安卓1.0.5仍37单测/lint/构建通过的本地候选，未连真机/未安装；签名不同，不自动卸载。源码与候选APK仍在原exports/android-evidence-20261105。
- 生产备份/opt/ygobot/data/config-backups/evidence-4c6e25f-1793883288及web-boundary-a8c517a-1793883949；最新证据workflow-results/service-boundary-20261105/发布记录.md、deployment.json、final-verification.json；交付exports/service-boundary-20261105.zip。首次验收全部停启断言后报告SQL误用id，修正为created_at仅只读补采，未重复停启。保留其他聊天状态。

### 2026-11-05 安卓旁证与设备页面候选（待在录例外）
- 用户授权实施部署并追加页面功能；隔离树.tmp-ops/android-evidence-fix-20261105提交4c6e25f，基于线上8d59f48，7运行文件before摘要均核过。延迟/乱序旁证幂等更新及事实刷新、无胜负身份登记；设备页胜负/可信局次/上传来源、滚动及每页60条加载更早，刷新保留历史。定点56项通过，真实本地浏览器60→120条刷新保留通过。生产仍为顶部8d59f48，未替换文件或重启，未push。
- 唯一一次activation-check返回unknown，空闲PID/采样新鲜度条件不满足；按AGENTS不再循环检查/等待，需用户允许本次可能中断在录的短重启再加载。待部署前复核manifest before及资源并备份，部署后verify-deployment/curl和实际页面验收。
- 安卓1.0.5已构建，37单测与lint通过；未连接真机、未安装，签名与用户1.0.2不一致，不能覆盖原安装；需原签名重签或明确迁移，禁止自动卸载。候选/源码/摘要/回滚及说明exports/android-evidence-20261105/；证据workflow-results/evidence-fix-20261105/发布记录.md、acceptance.json、final-preflight.json。保留其他聊天状态。

### 2026-11-05 安卓/PC最近小局“未知”只读核对
- 用户20:10 android-cold两场截图及20:25:38 Shiloong两局未知反馈：定点核6录像，旁证JSON均有效且带winner/局次/场次；当前stat_views双方胜负均live_server，有效首局身份已确认。无情飞对快子时空转生两局均无情飞胜，红尘君归对天笑君两局均天笑君胜，Shiloong对小汪汪两局均Shiloong胜。
- Shiloong20:25:23保存、用户20:25:38查询，analysis文件mtime20:26:49/55，符合收到后分析尚未完成窗口；安卓4份保存20:10:39—52、analysis mtime20:16:17—20:19:52。不能把保存即完成分析；未进一步核具体排队/资源原因，mtime不冒称SQL提交精确时间。当前回复未知文案没有区分处理中与证据不足，未擅改。
- 全程仅只读，无重启/生产写入/事实更新/QQ发送。证据workflow-results/android-cold-unrecognized-20261105/核对结论.md、six-games.json及schema-and-recent.json；不影响上方8d59f48加载状态，保留其他聊天更新。

### 2026-11-05 20:22 合并候选加载完成
- 用户随后明确“允许”本次可能中断在录任务的短重启；未重复activation-check/空闲等待。重新核8项线上摘要、资源及真实字节备份后加载三服务：collector245069/web245071/QQ245073，启动20:22:10(+0800)，active/NRestarts0；8787/8788 health200、verify-deployment8项全匹配。生产已包含8d59f48，不再待加载。
- 加载后卡片页/套餐JS/导航JS均HTTP200且新标志存在，QQ连接标志确认；无真实QQ发送。生产公开整页浏览器、排名命名百人同版本对照和持续录制仍待验，不声称全部慢查询已解决或给新提速幅度。
- 备份/opt/ygobot/data/config-backups/roster-handtrap-8d59f48-1793881326；证据workflow-results/handtrap-finish-20261105/发布记录.md、deployment.json、live.json。部署包里的待加载说明是部署前快照。GitHub仍7239d06，新8d59f48未push；保留其他聊天更新，未改安卓、配置或事实数据、未重启watch客户端。额度本轮22%起，仅完成加载收尾。

### 2026-11-05 接续原聊天：手坑反向套餐完成，合并部署待在录例外
- 用户要求继续原聊天并完成后直接部署；已在隔离树提交8d59f48（承接7239d06），补“起手不存在”手坑套餐20单卡、重复去重及独立清空；正向20单卡/四组合含泡影+陨石原已存在，不另加模式，不改冻结算法。
- 真实Edge本机实际卡片页点击验证通过（API为空响应，非生产验收）。本次规划68项57通过/9失败2报错，失败ID与既有基线相比无新增；JS语法/diff检查通过，未重复跑此前6文件回归。
- 本轮一次activation-check返回unknown（空闲PID/采样年龄条件未满足），available524MiB/磁盘23.37GiB；未循环等待/检查，未生产写入、替换、重启或QQ消息。生产仍ff6db3a基础及小世界nav，8项摘要核对：nav匹配此前生产留存，其余匹配基线/新模块不存在。最新预检workflow-results/handtrap-finish-20261105/preflight.json。
- 可审查部署包exports/roster-handtrap-20261105.zip、目录manifest/部署说明已核8项payload摘要；需要三服务加载。当前直接部署授权未明确允许打断在录，按AGENTS状态不明留待加载；若明确允许本次短重启可能中断任务，可按说明备份核摘要后加载，不再循环等待。真实生产网页/QQ验收仍待完成。本次未push新提交。五小时19%起、阶段21%，保留其他聊天状态。

### 2026-11-05 android-cold 收不到观战任务（只读核对）
- 19:57–19:59线上快照：active/client_reported_active/server_active均0、rooms空、online=false；最后心跳19:39:48。19:39:55两个任务上报retry，小归属库均completed（表示结束，不表示录像成功），19:40:15调度记录结束；本次不支持旧任务残留卡容量，需手机日志确认停止请求原因。生产已有生命周期/代次逻辑，旧候选未部署文档不代表当前线上版本；未核完整部署清单。
- 本轮额度查询不可用，仅有限只读检查；无部署、重启、清任务、令牌改动或QQ。证据workflow-results/android-cold-task-check-20261105.md；保留其他聊天状态。

### 2026-11-05 排名饼图/命名不一致（本地已修复，生产待加载）
- GitHub push及ls-remote确认master=7239d06b9087ba98740fabf8d1bb6a6e9f59a5fc，正常快进无force；最新三项候选已备份至GitHub，生产仍ff6db3a。
- 用户要求暂不部署、追加QQ观战设备局次胜负及设备/小世界导航；本地候选0ba2ca4+7239d06完成。最多9个digest只读取各玩家胜负及已确认局次，不猜未知；导航统一8入口，保留分享前缀/小世界，修额外卡高亮。设备31项通过；导航68项57通过/11既有问题，无新增失败ID。真实Edge隔离导航验收两页8链接及高亮通过；非生产整页，窄屏首次裁切不称通过。生产未动；合并清单现6运行文件，QQ需重启加载，旧4文件部署脚本不能代表全部完成。报告workflow-results/device-results-and-navigation-20261105.md含提交/验证/边界/回滚；GitHub推送结果后续补记。
- 再次要求上线并更新GitHub：已正常push master至e20279b；本轮一次activation-check=unknown，原因空闲证据PID/年龄不满足（最多5秒），available529MiB/磁盘23.37GiB；非确认在录。未重复检查、未替换文件或重启，生产仍ff6db3a，GitHub已领先，不能称上线完成。最新证据roster-consistency-activation-20261105.json，报告roster-consistency-fix-20261105.md已补状态。需明确允许本次可能中断任务的短重启，或新一轮确认空闲后加载；保留其他聊天更新。
- 用户随后允许本次重启；一次activation-check为idle_candidate/本机录制0、available655MiB/磁盘23.38GiB，源码规范化摘要符合ff6db3a。备份完成后最终空闲保护报idle_changed（录制非0或采样>5秒，未细分），在停服务/替换文件前退出；生产未变、未重启，e20279b仍待加载，不重复等待/检查。备份/opt/ygobot/data/config-backups/card-summary-e20279b-1793880204；证据workflow-results/roster-consistency-activation-20261105.json、roster-consistency-deployment-20261105.json，修复报告已补结果。用量接口不可用，未另启开发或验收请求。
- 后续用户授权最多8个百分点修复：本地候选e20279b已提交（.tmp-ops/roster-consistency-20261105，基线ff6db3a），尚未部署。统一两页文件版本失效，排名玩家显示/查找键与命名strip一致，命名响应补generated_at；不改命名/首局/Side算法。5专项通过；规划回归184项159通过/25问题，基线179项154通过/同名25问题，无新增失败。用量0%起/阶段6%，提交后读数接口不可用遂提前收尾。生产未动；部署4个bot文件、web/collector重启待本次授权。证据workflow-results/roster-consistency-fix-20261105.md及其中测试路径；工具映射已维护，保留其他聊天状态。
- 追加最多5个百分点授权，92%起，96%阶段收尾。补充只读线上响应：available641MiB，排名200/3.414秒、命名100范围200/14.162秒，各100人。排名未知0、命名未知1（我发动魔法卡融合，首局confirmed）；成员kalsa/我发动魔法卡融合不同，chatLDS末尾空格处理不同；混沌梓龙采集时间及名次不同。确认真实页面快照不一致，不能只归为首局缺失；顺序请求非同事务，截图旧样本仍未逐人归因。scope100源码共用选局/命名继承；建议统一事实/榜单/命名版本失效与玩家键，尚未修改或部署。补证workflow-results/roster-naming-comparison-followup-20261105.json，详细边界见原核对报告新增段。保留其他聊天更新。
- 用户新增最多3个百分点，89%起/阶段末91%。确认排名/饼图_roster_reply缓存300秒、主库mtime按天分桶；命名列表缓存键另核WAL及命名revision。已用当前发布函数在本地临时DB复现：事实由null更新为recognized后排名仍返旧null，计算仅1次。这确认缓存不一致机制，不代替线上具体玩家归因。
- 线上开始available737MiB，仅一次排名HTTP20.177秒超时即停止，未再调用命名或刷新；未取得两页同批玩家/digest/build，差异清单空不代表没有问题。没有修改规则/业务/生产或重启；后续需统一版本失效与快照时间，再逐人确认，不盲目加并发或改命名阈值。
- 证据workflow-results/roster-naming-consistency-review-20261105.md、roster-naming-comparison-20261105.json、roster-naming-cache-reproduction-20261105.json；其他聊天和部署状态保留。

### 2026-11-05 玩家排名query_busy截图（仅源码确认，生产原因待核）
- 用户报告排名卡住，截图明确code=query_busy。现发布源码QUERY_WAIT_SECONDS=8，排名_roster_reply与其他统计共用_query_compute_lock，8秒取锁失败即返回繁忙；因此截图能确认等待计算锁失败，不能证明整机卡死，也未确认当前具体持锁请求/线程。既有卡片汇总补丁没有解决排名被其他查询阻塞的问题，不能称排名已修好。
- 开始检查共享五小时读数已87%，超过上一授权79%起最多6个百分点的85%线，故仅作本地源码核对，没有SSH、生产负载采样、请求重试、代码修改或重启。后续须新预算后定点核持锁计算和排名刷新；优先评估保留带时间标识的最近成功排名、后台单次刷新及繁忙重试展示，不盲目加并发或延长等待，不据截图直接决定改策略。

### 2026-11-05 ff6db3a生产加载与GitHub上传完成（完整结果命中仍待核）
- 用户随后要求文档收尾：已核对并更新导出包交付说明和checks发布状态，重新封装仅同步文档/元数据，代码payload未变、未重跑测试；完整发布记录仍唯一维护于workflow-results/card-summary-release-20261105.md。此次无服务器访问、代码修改、重启、额外Git提交或push；GitHub已同步的是此前ff6db3a代码提交，本地收尾文档不冒称另已上传。
- 用户已明确允许本次在录短重启，并新增最多6个百分点完成部署及GitHub上传。最终17:02:48网页PID223694/collector PID223693加载，active，8787/8788=200；2运行文件after与候选一致，暂存project_workflow verify-deployment两项通过。GitHub push及ls-remote确认master为ff6db3acf7fab9deb17b564e734db7a98dca822e。最终备份/opt/ygobot/data/config-backups/card-summary-ff6db3a-1793869368。
- 首次before仅因线上CRLF/基线LF不同而拦截，规范化确认内容一致后更新真实before；首次实际加载因校验工具路径错误自动回滚，再修正部署脚本的工具暂存路径后加载成功。GitHub首次DNS失败，后续一次重试成功。没有忽略冲突/force push，补丁代码未变。
- 两次真实卡片HTTP200约2.044/1.935秒，52样本/胜率基数43；原始缓存刷新并可读。仍无response结果条目，两响应摘要不同，不能声称完整结果命中或给加速百分比；持续版本变化会跳过结果保存，具体变化项未采证，仍待解决。最后available931MiB是快照，不称长期稳定或全部在录补传验收。
- 证据workflow-results/card-summary-release-20261105.md、card-summary-deployment-20261105.json、card-summary-live-20261105.json；目录/zip manifest已按生产原字节修正。新增额度79→83，在上限内收尾，无安卓/令牌/命名等额外改动。

### 2026-11-05 常查卡片统计/手坑套餐汇总缓存修复候选（ff6db3a，历史候选；已加载见上）
- 用户要求进一步完成常查条件结果保存及新录像/胜负补证/命名变化失效。独立树.tmp-ops/card-summary-cache-20261105，基线036d2b7，提交ff6db3a，仅2运行文件+1测试。移除阻碍慢查询落盘的10秒时间桶，TTL仍从写入起最长10秒；报告绕过旧粗粒度内存缓存、锁内复查磁盘；补config及身份账本WAL版本失效。共用既有有界磁盘文件，不新增平台或改筛选/命名算法。持续数据写入仍可能跳过保存，不承诺消除所有慢查询。
- 本次语法/diff检查及缓存12、卡片统计9、低资源8、HTTP服务1项新通过（未reuse）。project_workflow按实际stage规划成功，未执行完整广回归。无UI更改，生产性能/加载仍待验收；未生产写入或重启，不沿用历史在录例外。
- 交付exports/card-summary-cache-20261105.zip及目录manifest.json、checks.json、交付与部署说明.md；before/after与包payload已核对。生产仅需2运行文件，须新核before、备份、用户许可及任务窗口后加载web/collector；回滚恢复两文件，无DB迁移，不删除录像/事实库。预算仍承接70%起最多10个百分点，最后工作阶段77%，提前收尾。

### 2026-11-05 用户指定两层卡片统计缓存上线核对（无重复部署/重启）
- 用户授权最多新增10个百分点，起点70%。确认生产四缓存相关文件与036d2b7一致，web PID219875已于16:35:10加载；没有缺失源码，不重复部署或重启。5分钟中间缓存实际生成data/query-cache/card-report.sqlite3（897024B、原始payload880961B），独立只读连接读取成功；300秒/24条/64MiB载荷/96MiB主文件等既有上限保持。
- 真实单卡+光道请求首次15.118秒超时，原始缓存出现后第二次14.685秒HTTPError（未记录状态码，不猜具体错误）；10秒结果缓存本轮未发现条目，尚未证实写盘/命中，不能称两层性能验收全通过。结果键包含10秒时间桶及DB/WAL等版本、计算前后须一致，长查询/并发写入可能阻止结果落盘，具体触发未采内部键，不先定为实证根因。本轮未改策略或开启新性能修复。
- 最后8787/8788健康200、available590MiB为快照。证据workflow-results/card-disk-cache-verification-20261105.md、card-disk-cache-live-20261105.json、card-disk-cache-followup-20261105.json。未改业务/配置/事实、签发凭证、发QQ或重启；保留其他聊天更新。

### 2026-11-05 查询部署文档收尾（不再新增线上操作）
- 用户解释服务器存在出入限制后要求收尾写文档。新增docs/archive/QUERY_API_DEPLOYMENT_20261105.md，集中记录最终部署、接口与验证边界、首次回滚/第二次成功、配置与备份位置、回滚依据及待验收。外网URLError只表示本机该来源校验未通过；尚未证明安全组、主机防火墙、代理或TLS中的具体原因，不要求向全公网开放8443。保留用户现有网络限制。
- 本次仅本地文档和交接更新，不再SSH、改配置、重启、放行端口或复跑测试；不把历史健康快照说成本次新巡检。运行代码及GitHub已同步036d2b7，新增收尾文档在本地工作区，不冒称已另提交/上传。后续真实允许来源验收、QQ/管理UI/设备链路及在录切换补传核对仍待开展；不自动续跑，其他聊天安卓旁证与假名查询未修状态保留。

### 2026-11-05 安卓旁证诊断收尾（文档完成，修复未实施）
- 主清单docs/archive/ANDROID_SERVER_EVIDENCE_FIX_20261105.md已完成，分别列双端改动、字段约定、验收、未知边界及续跑步骤。证据workflow-results/android-v102-evidence-review-20261105/对安卓端的联合诊断.md、server-audit.json、server-followup.json、upload-order-reproduction.json；正常参考包exports/android-ingest-reference-20261105/android-ingest-reference.zip。第2局生产核对时已正确记心辰胜，第1局缺胜负过程仍需安卓日志；association=none非拒收开关，不能仅延长等待解决。
- 本聊天未修业务、构建APK、部署、重启或补写事实。收尾保留其他聊天036d2b7查询部署状态；诊断为部署前快照，续跑先核最新相关源码与输入版本。用户要求在此收尾，不自动继续开发或线上操作。

### 2026-11-05 安卓与服务器旁证改动清单（仅文档）
- 用户要求将双端改动写入新MD，新增docs/archive/ANDROID_SERVER_EVIDENCE_FIX_20261105.md：安卓可靠局次/场次采集、座位匹配、迟到旁证独立补传；服务器按摘要幂等更新、乱序接收、身份独立保存及局部事实更新；含字段、验收与历史补救边界。澄清现有样本JSON语法有效，“仅允许延迟”不足以修复，仍需正确更新旁证与事实。仅文档，未改业务/生产或重启；保留其他聊天状态。

### 2026-11-05 安卓v1.0.2与生产联合诊断（只读，未修复）
- 实查任务53712115f401两局：a6adedf5无winner且重放responses_exhausted，双方unknown；ec619889已是心辰win/缠流子正邪loss、live_server，无“第二局有胜负未入库”现象。两局均无replay_sessions，生产身份分别(job,0,false)/(null,2,false)。先旁证再录像时服务器未留capture，首局无winner又未进入stat_evidence.capture，身份退回未知；安卓也缺session_id/完整开局标记。
- 已确认安卓uploaded跳过迟到胜负补传；生产同名旁证另存(2)且不触发ingest，本地用当前服务器函数隔离复现成功。两者是代码缺陷，不能反推本次首局丢失过程；仍缺安卓该任务日志。association=none不是拒绝开关，第2局实证已采用。无业务/生产修改或重启；证据workflow-results/android-v102-evidence-review-20261105/对安卓端的联合诊断.md、server-audit.json、server-followup.json、upload-order-reproduction.json。

### 2026-11-05 用户提供安卓v1.0.2旁证核对（只读，未修复）
- 以Downloads新提供src-v1.0.2.zip/APK为输入：源码已解析MSG_WIN；writeEvidence缺session_id/captured_from_start/events。确认代码存在已上传后迟到胜负仅改本地、uploadGame因uploaded提前返回不再上传的缺口；尚未证明用户两局经历该时序，第二局服务器未知仍待核接收/分析/事实更新。association=none仅表示分配录像当时无待配胜负，迟到补写不更新此字段，不能据此拒绝胜负。未改业务/生产或重启，APK只核DEX字符串未证源码完全对应。证据workflow-results/android-v102-evidence-review-20261105/；本地正常已入库参考包exports/android-ingest-reference-20261105/android-ingest-reference.zip。

### 2026-11-05 めぐみん假名录像查询只读诊断（未修复）
- 生产replays按focus_player=めぐみん精确查为空；replays/_下19个yrp全部解析包含该玩家，原始名字保留。上传watch_api白名单把假名替换为_，watch.py查询目录规则保留假名，原名目录不存在；支持目录/补索引规则不一致导致漏查，19不代表经过前100/有效期筛选后的可见数量。未改代码、数据、重启或QQ；证据workflow-results/kana-player-query-20261105.md。截图E盘路径本机不可访问。

### 2026-11-05 客户端上传带宽负载实测（已结束，无常驻接收端）
- 用户澄清不是测IP放行数，而是客户端增多后的带宽负载，授权最多15个百分点。采用既有专用丢弃接收端，源码通过SSH stdin仅在内存运行、回环8896经本地隧道测试；未开公网口/改配置/数据库/重启服务。0.5/1/2/4 Mbps各12秒短测通过，成功载荷约0.524/1.005/2.010/4.020 Mbps，P95约93/62/62/63ms，无请求错误；只证明实际路径短测4 Mbps，未测最大值、长稳态或真实watch API/入库吞吐。
- 首次SSH在2 Mbps过程中reset，未掩盖也不判带宽不足；仅补测2/4，第二次SSH正常退出，未触发接收端资源保护。结束health8787/8788=200，8896已关闭；最终接收进程RSS约23.8MiB、available546MiB为快照。近期40个不同录像的文件大小小样本用于平均与集中补传流量模型，缺旁证不当0；新增旁证后大小仍需复核。没有换算成已批准客户端上限或IP上限。
- 证据workflow-results/network-load-20261105/实测结论.md、summary.json、measurement.json、measurement-followup.json、closeout.json。临时诊断编排在.tmp-ops/network_load_*_20261105.py；无新产品模式/打包/自动任务，其他候选和冻结逻辑未动。

### 2026-11-05 查询036d2b7实际部署（用户明确允许在录直接切换）
- 用户在上一轮“因在录待加载”后再次明确“可以直接部署，没有问题”“现在部署罢”，本次据此覆盖空闲等待限制，未再运行activation-check或索取同一许可。部署前源码before再次一致、available约627MiB/磁盘约20.8GiB。备份沿用/opt/ygobot/data/config-backups/query-server-20261105-036d2b7，并保存config-before-activation.json及pre-restart-task-context.json（600）；不猜旧任务token代次，不声称旧在录任务未受影响或补传已全部验证。
- 从服务器暂存包安装21项实际运行文件到/opt/ygobot并chown ygo:ygo；新增query配置enabled=true、writes_enabled=false，独立高熵admin_token仅留服务器config.json（600），未输出/入Git。生成自签IP证书并安装/etc/nginx/ssl/ygobot-query.crt/.key，私钥600；新增/etc/nginx/conf.d/ygobot-query.conf，nginx -t通过。未改安卓/安全组、未发QQ或签发正式用户会话。
- 已重启collector、QQ、web并reload nginx。首次切换后的TLS连接检查ConnectionRefused触发自动回滚；补上nginx平滑加载后有界端口就绪等待，再次部署成功，未掩盖第一次失败。代码候选未改，GitHub master仍036d2b7。所有相关服务与nginx均active；8787/8788=200；服务器内使用证书验证的TLS /query-api/status=401、/query-api/admin/list=404；直接回环管理list=200。运行文件21项after一致，远程运行project_workflow verify-deployment再次21项通过；这些HTTP证据支持本次角色已重新启动并加载查询，不据摘要单独推断加载。
- 外网从本机使用导出公钥证书校验https://101.201.108.188:8443的status/admin请求均URLError；尚未细分安全组/主机防火墙/本机代理或TLS原因，不能说已证实8443安全组未开放，也不能宣称外部设备能连接。本轮接近额度停止线，未扩大网络排查。公钥证书已导出exports/query-server-candidate-20261105/ygobot-query.crt，私钥未离开服务器。真实浏览器点击、QQ开通和设备端到端仍未验收。
- 证据workflow-results/query-migration-comparison-20261105/activation-first-rolled-back.json、activation-result.json、production-source-verification.json、public-tls-check.json；部署编排.tmp-ops/deploy_query_server_20261105.py（不输出凭证）。本次60%起、最后64%，整段25%起约增39共享百分点，按用户40个百分点上限收尾，不自动扩展。后续优先排查外网8443校验失败并核在录切换后的客户端补传；没有新增轮询或自动任务。

### 2026-11-05 查询候选部署准备及GitHub上传（历史准备；后续已按明确例外加载，见上）
- 用户明确许可部署候选、启用查询入口、重启collector/QQ/web、加载nginx并上传GitHub；许可持续有效，后续不重复索取同一许可，但用户未明确允许打断在录任务。按工作区约定仅执行一次Linux远程activation-check：claimed=6、pending=0、worker_active=7，capture.active_observations=0不能否定远程客户端在录。判blocked_recording，不循环检查/等待，不运行旧激活脚本。
- 30项生产before摘要无冲突；备份并逐项核对旧源码15项、config.json（600）、现有nginx配置至/opt/ygobot/data/config-backups/query-server-20261105-036d2b7。未复制事实库，未输出凭证。候选zip上传/解包于/tmp/query-server-20261105-036d2b7，远端30项after摘要全部一致，Python3.12编译23项通过；只是暂存，不代表/opt/ygobot运行源码已替换。
- 未启用query、未生成正式认证令牌/证书、未修改nginx、安全组或重启服务、未发QQ。结束检查8787=200、8788一次4秒TimeoutError，未定位原因；不能报两端都健康。预检available约432MiB、磁盘约20.8GiB只是快照。
- GitHub远端master已从62ad3ed快进至036d2b71e63792b8c7b92c76820bbfb589732b46，push成功后ls-remote复核。未force push，未改主仓库未提交文件。上传的是候选及其此前提交历史，共103个文件相对旧远端有变更；正式config、私钥、SQLite等未入本次上传文件清单。GitHub更新不等于生产加载。
- 本次55%起、最后58%，与前段25%起合计共享读数约增33个百分点，仍在本轮用户40个百分点内。证据workflow-results/query-migration-comparison-20261105/deploy-preflight.json、deploy-backup.json、deploy-staging-result.json；后续待用户推进/状态改变后的安全加载窗口，不创建自动任务、不持续轮询。加载前重核before及资源，保留此备份与许可；首次任务代次账本必须排空，不因本段许可强行打断在录。

### 2026-11-05 查询服务端合入候选完成（036d2b7，未加载；后续暂存见上）
- 用户随后授权逐步完成，并明确只改服务器、不改安卓，安卓半成品仅参考；本轮最多新增40个百分点，开始共享五小时25%、最后52%（约增27，不能精确拆分共享消耗）。在7930ab0上新建独立树.tmp-ops/query-merge-20261105，提交036d2b71e63792b8c7b92c76820bbfb589732b46，工作树干净；未改主仓库或其他聊天候选。
- 新增query_auth/query_core/query_api/query_setup：独立账号和一次性码、access/refresh轮换、QQ私聊开通、前百/积分/历史/构筑/单卡/搜索/饼图/录像、本人订阅双写闸门和管理接口/UI。保留设备令牌分发、worker绑定、生命周期、小世界、身份修复和冻结参数；未引入附件room_lost。选卡入口和构筑卡名死代码小修；nginx独立8443模板/证书生成脚本不自动安装。query与writes默认关闭，证书、真实凭证不入包。
- 合入修正：码/刷新事务防并发重复消费、IP独立限流/账号+IP锁、录像缓存按用户隔离/14天文件过滤、管理接口拒绝转发、JSON/并发/缓存有界、真实Store订阅改用upsert_subscription（附件add_subscription不存在）。饼图和卡组名搜索复用门户roster；只读接口的录像分享仍按现有机制写share_links，不冒称数据库完全只读。
- 验证：语法、管理JS/证书shell语法通过；最终查询50项本次新通过（未reuse），含真实门户HTTP及真实Store。相关46模块416项广回归先出49异常，18项因隔离树缺公共cards缓存，对齐后18项全部通过；其余31项在7930ab0原候选复现，未扩大修历史。最后订阅/关闭兼容修复仅复跑受影响查询套件，不重复广回归。CUA初始化Statsig超时，管理UI真实点击待验收，未绕过历史浏览器拒绝。
- 生产只读预检：10核心文件摘要与此前/d2一致，三服务active，Python3.12.3、available约595MiB快照；查询未启用、所查nginx配置无8443；未核为全面网络验收。未访问事实DB/真实签发吊销/QQ发送/生产写入/重启，未运行activation-check（尚未获本次加载许可）。
- 交付exports/query-server-candidate-20261105.zip：30项，manifest区分本次查询改动和继承7930ab0令牌/缓存依赖，before为本轮生产原始字节SHA；payload与zip逐项after核对，verify-deployment对本地payload 30项通过，仅证明包源码，不证明线上加载。接口/部署/回滚说明payload/docs/topics/QUERY_API.md。首次继承任务代次账本加载仍须排空；部署须重核摘要/备份、用户许可及一次activation-check，阻塞即待加载；需collector/QQ/web及nginx加载，不自动覆盖配置或改安卓信任。
- 证据workflow-results/query-migration-comparison-20261105/query-final-tests.json、merge-test-result.json、baseline-comparison.json、environment-corrected-result.json及日志、server-preflight.json、production-before-raw.json、package-source-verification.json。工具tools/project_workflow.py新增query映射保留，非git工作区未混入运行时清单。剩余：浏览器真实验收、TLS/配置安装及生产加载、真实QQ/设备端到端；不称线上生效。

### 2026-11-05 查询迁移附件只读对比（未部署；后续合入候选见上）
- 后续按用户要求仅整理合入表格/文档：docs/archive/QUERY_MIGRATION_MERGE_RECOMMENDATIONS_20261105.md。建议先做独立查询认证+QQ私聊开通+只读查询最小版本；订阅写入后置，room_lost派发另评估；必须保留现有令牌分发、worker绑定、生命周期候选、小世界及身份修复。本条无代码实现、测试或新增线上操作。
- 按用户本轮最多约10个百分点约束，对照Downloads报告/zip、本地主仓库29ee5cd、候选7930ab0、GitHub实查HEAD/master 62ad3ed及SSH生产关键源码。包新增独立查询账号/双令牌及query-api，但缺少生产每设备观战令牌校验、令牌分发命令入口，且门户小世界路由/身份确认代码存在回退；另含room_lost派发行为。不可整包覆盖。未改业务/生产、未访问事实DB/签发吊销/QQ/重启，未复跑附件所称测试。证据：workflow-results/query-migration-comparison-20261105/对比结论.md、github-comparison.json、server-comparison.json及逐文件diff。其他聊天状态保留。

### 2026-11-05 安卓旁证专项修复方向已成文（仅文档，未实施）
- 用户要求尽可能详细的修复方向，新增docs/archive/ANDROID_REPLAY_EVIDENCE_REPAIR_PLAN_20261105.md：协议局次/MSG_WIN、录像座位映射、场次身份与采集完整性分离、逐局持久化/补传、摘要幂等及乱序处理、迟到旁证事实更新、历史补救、验证矩阵、低资源约束与部署回滚。未授权修改安卓，未改业务/生产、重启或发QQ；本轮无代码测试。
- 新核本地候选旁证接收分支只登记身份，未在该分支看到enqueue_ingest；迟到胜负更新仍需沿实际生产调用链排除其他触发路径，不冒称已确认第二个生产根因。当前APK/1.0.4他聊候选须先核基线，不能覆盖背景保活与日志更新。专项文档是方案，不代表上线或历史恢复完成。

### 2026-11-05 望月泉水最新三局只读核对（用户授权最多新增5个百分点）
- 开始五小时已用70%，本轮仅玩家索引最近12局上下文与最新3局文件/上传账本、有限日志核对。最新三局27e4bbbd/0584afad/9d088fca于10:43:43上传，对手as 1 was，同job；源文件在且SHA一致，已解析但均responses_exhausted/胜负未知，旁证winner/session_id/game_no均空，首局未确认。不能称三局正常或按上传顺序补局次/胜负。
- 两局录像座位与固定旁证players数组相反；上传players中的空格保留为+也已实证。后续补协议应按录像座位映射，不能只填winner；旧一组已确认1/2/3负胜负不借给新三局。未改代码/生产数据或重启。文件核对0.073秒、约88KiB、available548→545MiB；证据workflow-results/wangyue-three-games-20261105.json、.md。

### 2026-11-05 用户新增5个百分点：安卓旁证链路定位（已到线停止，未修改）
- 开始61%、最后66%。核对本地1.0.3候选：Spectator忽略STOC_CHAT/STOC_GAME_MSG，未解析局次和MSG_WIN；onReplay仅传字节；saveReplay的evidence文件仅digest/players/recorded_at，缺game_no/session_id/winner。上传层原样发送，服务端保存及分析只能保留未知；与上一轮android-cold19局旁证空字段一致。手机安装版本未核，未把本地候选当作已装APK，也未继续核旧工程或抓包。
- 旁证仅任务finally收尾上传；迟到证据是否重触发事实导入仍待验证。X-Players的URLEncoder空格`+`与服务端unquote存在源码兼容风险，需验证，非全部空字段的主因。需要安卓生成真实局次/终局旁证，不能只改令牌或在服务端猜。修改安卓尚未授权；本轮无业务/生产修改或重启。
- 诊断及最小修复方向：workflow-results/android-evidence-chain-20261105.md。额度已到本次新增上限，不自行延续修复。

### 2026-11-05 10:45左右：用户另授权6个百分点，只读检查近期首局及胜负（已结束）
- 用户随后要求追查安卓→服务器局次/终局证据回传链路。开始核对时额度实查已用61%（剩39%），此前55%起点的6个百分点已到上限，按用户节制要求停止继续检查，待新额度指示或窗口恢复。仅定位到安卓源码WatchClient.kt及WatchApi.kt上传入口，尚未逐行核完，不将其当作根因结论。
- 开始共享五小时已用55%，中途最后查询59%；本次限6个百分点，并尽量保留原40%余量。仅低优先级只读核对，没有改代码/数据、重启、签发吊销、QQ发送或自动任务。
- 最近60个不同小局（2026-11-05 10:04:51—2026-11-05 10:43:48入库），180局身份上下文：PC41局=15首局+26后续，均有可靠首局关联且胜负已知；android-cold19局只有job、缺局次，同时胜负未知；上下文同场同局次冲突0。此为新入库样本，不能称全库/所有未来录像已正常，也不等于旧截图43未知视角的逐项核对。
- 安卓19局现存旁证winner/session_id/game_no各19条为空，分析均responses_exhausted，源文件在且摘要匹配，未找到可直接补胜负的有效旁证。当前无法仅凭这些文件安全恢复；后续先核安卓实际回传的局次/终局证据或独立日志，不按job/顺序猜，不把未知当负。本次不修改安卓（其保活候选仍归另一对话）。
- 约0.83秒、读约578KiB、available641→651MiB、磁盘约20.9GiB，CPU短采样53.8%，health8787/8788=200；仅快照，不称长期稳定。证据workflow-results/recent-replay-audit-20261105.json、.md、.csv。既有7930ab0应用候选仍未部署，其他聊天更新保留。

### 2026-11-05 用户要求：额度与范围教训写入默认工作区指令
- 已更新根目录AGENTS.md顶部，供从本工作区启动的新对话自动加载：最小完整实现、扩展范围先取得同意；默认保留五小时40%，已用55%左右提前收尾；分阶段查询用量；避免重复长文、无依据扩大回归及重复打包；保留必要验证和可运行交接。旧预算JSON不控制新停止线，旧剩5%线已覆盖。
- 教训如实登记：本轮账户共享读数3%→50%，不能精确拆分会话消耗；本对话实现和过程控制过重，不能将责任全部归于其他对话。该条仅修改工作区说明，未改业务代码、候选或生产；未另建规则副本或新自动任务。

### 2026-11-05 本聊天：带宽容量工具交付及候选复核（纯本地，未部署）
- 用户要求continue并编写测试观战请求带宽/可放行客户端IP数的程序；随后明确希望保留40%五小时额度。本轮以此覆盖旧5%停止线，已用55%附近提前收尾。此前11-04最后实查为已用99%，确实越过旧停止线，不能沿用“接近5%线”的历史概述当作遵守证据。周额度不限制，不使用额度重置或新自动任务。
- 新工具tools/watch_capacity.py在隔离树提交7930ab02e230；标准库、estimate/serve/run/demo/merge。只向专用/bench/v1发合成认领/心跳/上传/完成，不读取生产配置、不调用真实watch-api/MyCard、不落录像/事实；专用bench_测试密钥不输出，拒绝设备令牌形状。默认回环，跨网显式allow-network，拒绝认证URL/分享路径/重定向绕过。未实际访问或压测生产，未启动云端测试接收端，也未开安全组/重启/真实签发吊销/QQ发送。
- 带宽估算区分入/出站和集中回传，保留40%网络余量；默认10入/3出只是示例参数，来源口径见docs/topics/WATCH_CAPACITY_20261105.md。224平均入站/3206平均出站/12同步突发模型不是已确认允许IP数。单机模拟组数不算不同公网IP；merge要求同接收端/相同模型/时间重叠并按接收端可见来源去重，回环/隧道不冒充公网来源。真实业务接口/DB/CPU内存及平台IP风险上限未测，最终最大IP数仍未知。
- 工具保护：接收端默认300秒/128MiB body/25QPS/32连接/单body4MiB，64KiB流式丢弃；客户端64MiB估算HTTP总量/1.5Mbps。Linux每秒轻读available/CPU/disk，<400MiB、磁盘<2GiB或CPU连续三次>85%停止。时限/速率截止/操作覆盖检查可防限速挂死或没上传却判通过；中途停止保存已完成阶段。HTTP字节非精确TCP/TLS抓包，客户端限速及接收端配置限制独立标记。
- 工具本次project_workflow tests --changed两文件 --run新通过16项，未reuse；回环1/2/4组通过、实际公网来源0，主动限速参与，不能称云端带宽实测或证明最多4IP。按16KiB录像+64KiB旁证等假设离线模型已运行。证据workflow-results/watch-capacity-20261105/、watch-capacity-final-20261105.json；导出exports/watch-capacity-20261105.zip（含双击run_local_demo.cmd）及docs/topics/WATCH_CAPACITY_20261105.md。
- 既有候选复核：到期代次隔离增加一例，生命周期19、中间数据9，以及令牌23/任务16/设备17/设备页数据12/事实12/卡片统计9本次新通过；Python/网页JS语法及20单卡四组合微检查通过。归属账本增加(state,job)索引保证批次查询；96MiB缓存文件写入限制按实际SQLite页大小换算，8KiB页回归通过。修复工作区project_workflow新映射缺profile定义（原计划遇未知改动提前全量返回隐藏了此问题）。工具位于非git工作区，未混入生产清单。
- 构筑页既有404预期/200实际的基线测试本次仍失败，历史HEAD已同失败；没有把这项说成通过或擅改冻结构筑逻辑。浏览器对127.0.0.1:8876再次返回saved permission拒绝；已立即结束CUA并停止合成预览服务，没有换浏览器/端口/协议绕过。真实UI点击验收继续待完成。
- 更新后的应用候选独立保存exports/token-task-cache-candidate-20261105.zip（17项，与带宽程序分开），manifest逐项摘要已核对；未部署。首次设备任务无代次账本仍须排空后首次加载；之后持久归属支持重启补传。部署需新核生产摘要/实际余量、备份、任务窗口和明确许可，保留其他聊天安卓1.0.3及文档更新。胜负未知43仍未逐条补写、网安仅待办、磁盘维护仍暂停。

### 2026-11-05 本聊天：月初东方白耀圣字段只读核对
- 生产只读查询及默认构筑详情确认选中3a77d7659a36（录像d03f0ee0e3c7，2026-11-04 03:10:32 +0800，首局身份未知），名称“耀圣无垢大艺术狱神神艺”。耀圣贡献为主卡3种4张：狱神影精-朱诺白化精×1、无垢大艺术-「黄昏之变幻」×2、耀圣之波诗 狄娜×1；额外本副无耀圣贡献。前两种虽卡名不含耀圣，生产card-series-reference明确含耀圣标签；计数4达到副字段阈值4，并非额外折算或人工强制组。其他历史构筑存在含额外无垢协奏 耀圣诗团的情况，不与当前构筑混计。
- 未改业务代码/策略/生产数据，未重启/认证/发送QQ。证据 `workflow-results/dongfang-yaosheng-20261105.json`；只读诊断 `.tmp-ops/inspect_dongfang_20261105.py`。本条不改变其他聊天候选与加载状态。

### 2026-11-04 本聊天：令牌生命周期及常查数据缓存候选收尾（未部署）
- 用户授权仅本地实现、验证及可部署候选，禁止本任务生产写入/重启/真实令牌签发吊销/QQ消息；后续新增常查数据磁盘保存、手坑合并四组合及幽鬼兔。已完成17文件隔离候选，提交8e078bd6c231，基线d2e7288；未覆盖其他聊天安卓更新，没有再修改生产或重启。五小时额度接近剩5%线，按用户要求收尾，不使用重置额度。
- 任务统一释放/幂等计数、离线不占同IP、令牌ID代次隔离；独立跨进程文件锁覆盖签发吊销与分配/续租/完成/上传提交，长轮询逐次重新验证，不持事实库写锁等待网络。collector内部5秒对账，每批200且轮转；独立watch-task-owners.sqlite3保存归属/终态，24小时后有界清理。失效释放经原调度重派，不单开补位循环。新版本认领的任务可跨重启凭持久归属心跳/补传，上传不复活已结束租约。
- 首次部署之前的每设备任务没有代次账本，须排空后再首次加载，不能将未知任务猜给新令牌；这不要求修改安卓协议。旧总令牌仅有首次120秒迁移兼容窗口。服务器释放任务不能强制关闭手机到萌卡连接。回复说明换新/停止/保存/启动及不同槽位独立，修复并发命令同时穿过冷却的窗口。
- 页面保留5秒状态缓存并区分客户端自报/服务器任务/心跳时间/采样时间/离线及旧采样。手坑候选20单卡含幽鬼兔59438930，四组合为γ+驱动者、驱动者+δ、泡影+陨石、遮蒙者+陨石；移除单独泡陨按钮，保留四组合上限与幂等。
- 常查中间数据与card-report成功响应共用data/query-cache/card-report.sqlite3：原始事实按逐局修订版本（同报告版本的事实改善也递增）及选择集失效，至多5分钟；不缓存资格判定。完整结果沿用10秒新鲜度并核对DB/WAL/规则/身份文件。总载荷64MiB/最多24条、单条4MiB、文件硬限96MiB，原始超过16000行不编码缓存；磁盘<2GiB/Linux available<400MiB不写，失败或删除回原SQL。新增小修订表，不全量回算，不压缩/VACUUM/整库校验。未实测生产提速幅度。
- 验证：生命周期18、中间/结果缓存8、令牌23、任务16、设备17、设备页数据12、事实12、卡片统计9项通过；构筑页权限套件9项中1项404/200断言失败，HEAD基线同一测试也失败，未修改此构筑权限逻辑。Python及两网页JS语法、20单卡/四组合/逆序去重/上限微检查通过。按实际17文件规划测试；没有执行整套规划的所有模块，真实浏览器未点击验收（仅浏览器清单），不得称全绿或已可直接部署。
- 候选包exports/token-task-cache-candidate-20261104.zip及目录manifest.json/checks.json/逐项日志/交付与部署说明.md；专项文档docs/archive/TOKEN_TASK_CACHE_CANDIDATE_20261104.md；收尾证据workflow-results/token-task-cache-closeout-20261104.json。部署须重新核生产摘要、备份和任务排空，再取得本次许可加载相关三服务。回滚恢复源码；新增修订表可保留，归属账本隔离留证，删除缓存仅损失速度，绝不删录像或事实库。
- 待验收：真实浏览器、生产基线新预检/空闲窗口/加载、真实QQ与设备端到端、生产性能CPU/磁盘观察；胜负未知43仍非逐条补回，300局抽样证据保持原路径。网安只登记待办、磁盘维护暂停，本轮无新的生产重放/大扫描/大备份。

### 2026-11-05 本聊天：用户1.0.3无录像日志调查、1.0.4修复候选（未真机收录验收）
- 用户交回00:52:18(+0800)真实ZIP，澄清问题是“一直没有录像”，2个萌卡账号仅在此手机使用。HUAWEI CET-AL00/Android12/API31，电池优化豁免与通知均true；Saved0/Uploaded0/Failed2/Jobs4。00:15:50–00:42:21所有心跳/观战日志共同缺26分31秒，之后恢复；另有约6分钟空档。不能将整个墙钟时段算持续正常观战，亦不能仅凭缺口认定厂商冻结。00:50:46有正常停止路径，未获明确确认是否用户点击，不把它当系统杀死证据。
- 更早reason2为系统信号退出，旧日志未记status，不能断言OOM或发起者。输入ZIP摘要/四份限量文本和调查在 `workflow-results/android-no-replay-20261105/`，分析说明含Android/Huawei官方来源。收到真实ZIP说明该机已能产出并交回导出包，不等于所有手机浏览器UI验收通过。
- 已确认客户端缺陷：TCP即显示观战、忽略版本/入房拒绝、TYPE_CHANGE未取低四位、无终局/录像的EOF仍noreplay且任意帧可触发30分钟去重。1.0.4修复这些路径；服务器要求版本有界重试、明确身份拒绝刷新一次，确认observer才显示观战，只有实际保存录像才去重。补连接/协议计数摘要，不记口令或原始聊天。该日志本身没旧包计数，不能反推当时必然遇到版本/口令错误。
- 心跳静默改用Android elapsedRealtime；全局调度大空档恢复先给一个监测周期避免立即打断。导出补省电/idle/亮屏快照及退出reason/status/importance/PSS/RSS；未新增常驻任务或权限。没有连接安卓设备、真实萌卡认证、生产访问/写入/重启/QQ操作；服务器令牌候选仍由另对话处理，冻结逻辑不动。
- 最新候选 `exports/android-replay-20261105/MoeCardWatch-1.0.4-replay-candidate.apk`（com.moecard.watch.debug/versionCode5/target34），SHA256 `adfda313829255526cda198e6df1f197f443a259db32ccca78dd5c79c56d0157`，签名与前候选相同。原Downloads及旧候选未改。最终assembleDebug/testDebugUnitTest/lintDebug通过，新增11项本机TCP模拟+原15项=26项0失败/错误，Lint0错误13警告；构建输入对应、manifest/APK/原件及zip均复核。原生Gradle自动发现新用例；沿用已确认Python工作流工具不支持安卓的边界，未拿服务器全量测试替代。
- 待用户亮屏完成一场真实对局，按入房→角色→数据→录像→上传定位，再测锁屏。建议按华为官网独立核对启动管理手动三开关；电池优化豁免不证明这些开关已开启。本候选不能称真实收录已恢复或后台问题完全解决。
- 交付/证据：同目录 `无录像修复说明.md`、源码zip、manifest、三份TEST XML、Lint报告；`workflow-results/android-replay-final-build-20261105.log`、`android-replay-signature-20261105.txt`；原始调查见上方目录。

### 2026-11-04 本聊天：安卓1.0.3候选新增浏览器下载日志（手机UI待验收）
- 用户明确要求增加“导出日志，在浏览器下载”。在1.0.2保活候选上实现，最新交付改用 `exports/android-logs-20261104/MoeCardWatch-1.0.3-background-logs-candidate.apk`，包名仍com.moecard.watch.debug、versionCode4；SHA256 `d7f12c40036b0d19ccd70b1d98f279271a653d57249e519e288e60b32f795abb`。1.0.2保留作历史候选，Downloads原始工程未改。
- 日志页新增导出按钮，整理ZIP后启动同手机浏览器下载；仅监听127.0.0.1随机端口/随机路径，5分钟到期关闭端口/连接并释放ZIP内存；再次导出关闭前一入口。不是服务器上传，也不新增常驻服务/周期任务/权限/依赖。仅含近期500条内存日志、有界服务日志、应用/安卓/机型及权限/任务计数，不含配置/录像/数据库。已知当前账号名、密码、worker、token及常见凭证/HTTP地址脱敏后裁剪；其他玩家/房间名可能保留，不能称完全匿名。
- 最终Gradle assembleDebug/testDebugUnitTest/lintDebug通过：新增8项日志导出测试+既有7项协议测试=15项，0失败/错误；Lint0错误13警告；APK签名通过且证书与前候选相同。测试包含真实本机HTTP ZIP字节/附件头、脱敏、错误Host/路径、HEAD、关闭、过期及卡住请求到期关闭。已核源码与实际构建输入一致、manifest/APK/原件未改及源码zip完整性。
- 浏览器UI仍待验收：内置浏览器初始化超时；Computer Use随后因无法可靠识别Windows当前浏览器URL而停止，未绕过。已结束CUA部分，不称浏览器点击下载通过。无安卓设备，按钮/手机保存路径/长期后台仍未真机验收。没有生产访问/认证/QQ/服务器部署或重启；令牌生命周期修复仍归另一对话。
- 说明与证据：`exports/android-logs-20261104/日志导出说明.md`、`MoeCardWatch-1.0.3-background-logs-source.zip`、`manifest.json`、两份TEST-*.xml、`lint-results-debug.txt`；`workflow-results/android-logs-final-build-20261104.log`、`android-logs-signature-20261104.txt`。本轮沿用安卓原生检查，project_workflow仅支持Python的边界见1.0.2记录。

### 2026-11-04 本聊天：安卓保活1.0.2候选已打包（未安装/未整夜验收）
- 用户恢复安卓保活任务，要求通用方案，离开前要求继续完成。本轮仅在 `exports/android-background-20261104/source` 实现，Downloads原始工程未改。服务器令牌生命周期仍交另一个对话；本轮未访问/写入生产、未重启服务、未进行真实认证或QQ操作，未建新系统自动任务。
- 修复重复启动创建锁/网络监听、CPU锁固定6小时到期（同一锁30分钟续期/60分钟超时保护）、先跳电池设置再启动的时序、过期恢复撤销停止意愿、服务销毁后客户端仍存活。既有闹钟改经非导出接收器捕获恢复拒绝；停止同步落盘；增加有界服务事件日志及Android11+可用的进程退出原因。未改观战/上传协议、令牌、服务类型或统计冻结逻辑。
- 候选 `exports/android-background-20261104/MoeCardWatch-1.0.2-background-candidate.apk`，包名 `com.moecard.watch.debug`/versionCode3/targetSdk34；SHA256 `63a031bc4045b1c8a578605b790e374c60d69166fdba9fb1831bac0864d437bc`。签名与本机找到的前版APK证书一致，但未核手机已安装包，不保证任意安装来源能覆盖；不引导直接卸载丢配置。
- 最终Gradle assembleDebug/testDebugUnitTest/lintDebug成功，7项既有协议测试0失败/错误；Lint0错误/16警告。签名、APK摘要、11项源码与实际构建目录对应关系、原件未改及源码zip完整性已核对。协议测试不证明后台生命周期通过；adb无设备，未安装、未做安卓UI/锁屏超6小时/整夜验收，不称所有机型已解决。Android15面向API35+的dataSync累计6小时限制与WakeLock到期不同，本轮不绕过系统限制。
- 工作流工具已按实际文件尝试规划，但仅支持Python unittest，安卓stage报No tests found；未执行无关服务器全量测试、未复用测试结果。实际使用安卓原生Gradle检查。初次中文工程路径/Maven AAPT2路径出错，最终在英文临时路径使用SDK自带aapt2构建，环境覆盖未混入源码包。
- 交付与证据：同目录 `MoeCardWatch-1.0.2-background-source.zip`、`manifest.json`、`使用与验收说明.md`、`protocol-test-results.xml`、`lint-results-debug.txt`；`workflow-results/android-background-final-build-20261104.log`、`android-background-signature-20261104.txt`、`android-background-workflow-20261104.log`。未自动安装/启动手机观战，明早需用户真机按说明验证。

### 2026-11-04 本聊天：安卓后台及令牌重发残留调查（当时未实施）
- 用户先要求安卓后台稳定的通用方案，随后询问同槽位重发令牌时旧任务残留的服务器改法；本轮只读源码及内存复现，未改业务代码、未访问生产、未进行认证/QQ操作或重启。安卓修复仍待继续，未交付新APK。
- 本地任务板复现租约过期后 `claimed=0/rooms=[]` 而 `worker.active=1`；空心跳可归零，离线active仍可能影响同IP容量。API只传worker未隔离令牌代次。未核生产源码摘要/事发日志，不声称已证实群友当时根因。
- 建议统一租约释放、令牌代次隔离及跨进程失效对账，并核对真实在录兼容、长轮询竞态、页面状态来源。证据与验收建议：`workflow-results/token-task-review-20261104.md`。用户本次是方案咨询，不视作部署或重启授权；冻结规则不变。

### 2026-11-04 23:06–23:08 手坑套餐与首局确认完成；后续令牌生命周期任务仅本地
- 提交d2e7288，10项清单exports/first-identity-preset-20261104/manifest.json；手坑原14张增加PSY装备γ/δ、驱动者、守墓的监视者、栗球兽卫，自动加入γ+驱动者、驱动者+δ两组合。保留原选择及4组合上限，重复/逆序组合不重复，满额明确提示未加入数量。静态文件无需重启即生效。
- 10452条逐项核对中6099条源文件仍在：4337条原已确认，820条找到独立服务器日志证据（308首局、512后续局），942条不足。日期/双方/单路日志通知→保存→卡组记录及源文件SHA逐项校验，无局次冲突。4353条源文件已不在的历史元数据不纳入现存录像恢复率。逐项清单及说明：workflow-results/first-game-confirmation-20261104/逐条核对.csv、核对说明.md、evidence.json、recovery-plan.json。
- 用户明确同意本次8路在录三服务短重启。写入独立小库data/first-game-confirmations.sqlite3共820条，仅存身份及证据，不改capture完整性、抽牌/胜负/构筑事实；主库仅revision失效。identity_metadata与capture_metadata分离，网页/QQ/构筑/编号/最新首局选择共用可靠身份，原生可信capture优先，冲突不替换，不借此调整命名/Side模型。未知来源仍不按时间或任务号猜首局，安卓不改。
- 生产10项源码及备份摘要核对，project_workflow verify-deployment全匹配；activation-check本轮仅一次unknown，实际按本次明确在录许可加载。23:06:47/48/49 web PID107518、collector107529、QQ107543，active/NRestarts0，8787/8788=200、NapCat已连接。备份/opt/ygobot/data/config-backups/first-identity-preset-20261104-1793804679095835153及first-identity-1793804806735128490；安装证据workflow-results/first-identity-preset-install-20261104.json。
- 新进程核对820条全部读出可靠身份，1640玩家视角身份成立且原capture完整性保持false；已有分享链接页面/JS均200且新套餐在响应中，显式恢复首局build-detail 200/0.365秒。证据workflow-results/first-identity-preset-live-20261104.json。语法检查及两项小范围本地检查通过（独立身份不抬升capture、双方隔离/原生冲突；套餐幂等/逆序去重/上限）；未做真实浏览器/QQ功能验收，未发QQ。available931MiB仅快照，不称长期稳定。
- 后续用户新增令牌换发→旧任务占用/状态不一致修复，明确只允许本地实现、验证及候选，禁止生产写入、重启、真实签发/吊销、QQ消息；基线隔离树d2e7288，先读workflow-results/token-task-review-20261104.md。要覆盖跨进程失效对账、代次隔离、长轮询/提交竞态、无新客户端限时释放、重启补传兼容与页面采样语义。该范围尚未实现，不沿用本次首局重启许可。
- 用户又问卡片报告43胜负未知（截图主卡后攻+Side后攻/起手/双方前200）。只读最近300个未知小局抽样：275 responses_exhausted缺终局消息、25重放失败，其中一例sidecar带winner待核对；并非截图43条逐项归因，未改胜负或重放。首局身份与胜负独立；组合行未知10属于起手组合可信度。证据workflow-results/unknown-results-audit-20261104.json。

### 本轮文档与待办核对（2026-11-04，未实施网安变更）
- 阅读边界：已读唯一交接、五份基础文档及当前任务相关专项；不能声称docs全部11份均逐字读完或全部待办完成。历史计划勾选不得替代本入口的最新证据。
- 网安仍须保留：docs/core/KNOWN_ISSUES.md“公网防护待办”的五项均未完成本轮核验：已暴露凭证的轮换状态；公网入口和后端端口隔离；HTTPS；nginx分查询/下载/上传/长轮询的防滥用规则；阿里云安全组/云安全中心/基础DDoS及实际WAF接入范围。不是已确认存在五项漏洞，也不是全部从未做过；2026-11-02 nginx/基础限流及config权限有历史部署记录，当前配置仍待核验。本轮未改认证/防火墙/生产配置、未做新扫描或购买服务。
- 计划§9：P1文件600/本机ACL权限仍需核验；P2凭证轮换未有完成证据；P3历史SSH密钥/禁密码/fail2ban不能代替本轮核验，安全组遵守管理IP/32约定，不照旧计划扩大到/24。P5安卓令牌连接问题用户已明确“令牌成了”，不得继续当作未解决或作为全局凭证轮换完成证据；安卓不可改。
- 计划Q0–Q2：独立QQ/NapCat掉线检测、邮件告警、扫码恢复页仍未实施；已有整机探活不等于覆盖QQ假在线。新增自动任务/认证操作/服务重启不由本次文档核对授权。SMTP冗余、长期内存稳定性、数据库锁及异常退出根因也不因服务暂时active而结案。磁盘维护仍暂停。
- 本轮在途工作保留：用户要求首局尽可能逐条核对，以及将截图五张单卡和两组PSY组合加入手坑套餐。首局只读核对文件位于workflow-results/first-game-confirmation-20261104/：10452条元数据中6099条源录像仍在，4337条已确认首局身份/关联，820条找到可恢复的日志证据（其中308条首局），942条仍不足；820条尚未写回，不能虚构captured_from_start或称已恢复。手坑套餐本次尚未修改/部署，不得称完成。

### 2026-11-04 22:23–22:30 本聊天：查询提速补齐、光道计数及公共导航修复上线
- 用户先要求核对卡片筛选、首局证据及“光道19对44”，随后明确要求上线两处遗漏查询提速，并报告“设备与观战/小世界”在卡片统计等页面消失。两次具体在录重启均通过异步问答明确同意：先web+collector（两处提速），再三服务（共享身份模块修复）。未沿用DeepSeek的旧重启例外。
- 两处提速09dc0dd：card_statistics只取候选digest的对手（400条分批），仅有对手系列条件时注解系列；录像在完整首局解析之后，按时间/胜负/先后攻早筛，再取卡牌事实/对手。22:23:14–15 web/collector加载；备份`/opt/ygobot/data/config-backups/query-speed-20261104`，证据`workflow-results/query-speed-install-20261104.json`。保留名称包含及既有修复，无新增缓存策略。
- 光道差异实证：在线数据增长后，原卡片筛选28视角（21胜负已知），录像47；多出的19全部是post_side_core_changed。原代码错误地要求同场主卡+额外卡表不变，把正常Side换入换出判为核心异常并清名称，录像装饰路径又补回首局名字。0abd17a移除此错误卡表相等门槛，同场首局身份仍要求显式session、相同双方、captured_from_start及唯一首局；不虚构缺失首局、不改实际携带/抽到事实、不改Side推断或命名张数参数。修订属于用户此次筛选问题的新明确范围，不能回套旧冻结说明里的该错误门槛。
- 导航：生产公共nav.js已有设备/小世界；cards_report.html、cards_extra.html漏载该脚本。已补加载、保留token前缀改写。卡片报告摘要额外区分“匹配N视角”和“胜率样本M、未知K不计胜率”，防止未知局被误当漏算。静态文件直接读取，无额外重启。
- 22:27:54–56 web PID102370、collector102381、QQ102392重新加载身份模块；active/NRestarts0，8787/8788 health200，QQ日志NapCat已连接。备份`/opt/ygobot/data/config-backups/navigation-counts-20261104`；证据`workflow-results/navigation-counts-install-20261104.json`、`card-summary-install-20261104.json`。两轮activation-check各仅一次；local观测0不当作远程空闲，实际按本次用户明确在录许可加载。
- 生产只读HTTP核对：使用已有有效分享链接、未新建凭证；卡片report筛光道+code14558127/metric=carried/threshold0（限制单卡返回，非全卡压测）200/2.969秒，selected_samples47/base40/unknown7/wins28/rate70%；录像筛光道200/4.477秒，total47/unique47，40已知/7未知/28胜12负/rate70%。两页面及nav资产200，脚本包含设备/小世界且token前缀正确。这是本次轻量接口核对，不能冒充浏览器/QQ验收或可比前后提速百分比。最后available972MiB为快照，未证明长期稳定。证据`workflow-results/navigation-counts-live-20261104.json`。
- 首局证据现状：修复后最近60局抽样有38条明确局次、13条确认首局；另有只具job来源、无可靠capture的局次保持未知。这不是“所有缺首局都恢复”；安卓不改。中间数据建议优先持久保存逐局的小身份元数据与统一筛选基底，避免缓存所有筛选组合；本轮未擅加这类新策略。
- 最终隔离树0abd17a（前序09dc0dd），6项打包`exports/query-navigation-final-20261104/manifest.json`，与真实生产原始字节SHA全部匹配，证据`workflow-results/query-navigation-final-hashes-20261104.json`。语法检查通过；用户此前跳过功能/浏览器/QQ测试仍有效，未跑测试套件、未发QQ。未改令牌/安卓/任务配置/统计事实，未做磁盘/WAL操作。


### 2026-11-04 18:16–18:20 DeepSeek：4b57ebb 部署与 24 条历史修复完成
- 复核：生产 13 项原始 SHA 与 `exports/session-identity-20261104/manifest.json` 的 before **逐项一致**；两个新文件确实不存在；暂存 `/tmp/session-identity-deploy-20261104-181441` 的 after 摘要、`py_compile`、旧源备份 `/opt/ygobot/data/config-backups/session-identity-20261104-180436` 的 before 摘要全部匹配。安装用临时文件 + `os.replace` 原子替换，`chown ygo:ygo`，安装后 13 项 after 全部匹配。
- 加载：用户明确选择“现在全部做、接受当前局中断”，作为本次唯一的在录重启授权。`ygo-web` 18:16:58 PID72044、`ygo-qq` 18:17:04 PID72064、`ygo-collector` 18:17:14 PID72089；三服务 active、NRestarts=0、8787/8789/8788=200、NapCat 已重连、无 import/语法错误。18:18:11 有一条 `watch_api.py` 长轮询 `BrokenPipeError`，是停 PC worker 导致客户端断开，属预期噪音。
- 历史修复：先只读预览 `applied=false rows=24 jobs=8 first_games_invented=0`；再以 `ygo` 用户 `--apply`，结果 `rows=24 jobs=8`，备份 `/opt/ygobot/data/config-backups/session-repair-1793787457869191646.json`（本地副本 `workflow-results/session-repair-backup-20261104.json`，sha256 `7c1872a7…`）。修复后：24 个 replay 的 `replay_sessions` 24→**0**，`stat_games` 24→24、`stat_views` 48→48、`stat_evidence` 39→39 不变；分类 revision 491867→491868；来源账本 `data/watch-upload-sessions.sqlite3` 24 行/8 任务、owner ygo(999)；重启后新上传未再产生 prefix 关联（18:17 后新增 0）。
- 展示只读核对（不是浏览器验收）：`build-detail` 对混沌梓龙返回 `deck_type=刻魔恶魔无垢大艺术光道`、`inferred_side.reason=first_game_unavailable`；麻烦了你返回 `deck_type=磁石战士`；两人 main/extra 完整、side=false，名称保留、首局未确认、未计算换边/Side。
- PC：真实入口核实为 `tools/watch_worker_instance.py` → `tools/watch_worker.py`，计划任务 `YgoPcWatchWorkers4` + 每 5 分钟 keepalive。`tools/watch_worker.py` before `838a6a94…`→after `143b172c…`，备份 `tools/watch_worker.py.bak-session-identity-20261104`；6 个 `pp-c4-*` 18:18:11 重启并加载新文件，服务端 6/6 online、各 active=1；18:18 后新上传 2 个、账本 24→26 行/9 任务。
- 未验证/遗留：用户要求跳过功能、浏览器、QQ 测试，未发 QQ；界面标签仅经只读 API 核对；24 条之外的 41 条旧 prefix 关联未批量改写（新代码隔离，不当作首局）；PC 文件在主仓库工作树未提交，保留其他聊天改动；`29ee5cd` 的 `card_statistics.py`/`statistics_recording_filters.py` 两处仍缺；安卓、令牌、磁盘/WAL/快照均未动。
- 证据：`workflow-results/session-identity-deploy-20261104.json`、`workflow-results/session-repair-backup-20261104.json`；专项说明 `docs/archive/DEEPSEEK_SESSION_IDENTITY_HANDOFF_20261104.md`。
- 线上：Ubuntu 24.04，`101.201.108.188`，代码 `/opt/ygobot`，DB `/opt/ygobot/data/bot.sqlite3`（609MB，WAL 3.82GB；14 天录像）。
- 服务：`ygo-collector`（观战 + **8787 由 nginx 前置** / 8789 分享本体）、`ygo-web`（8788 统计后台）、`ygo-qq`（QQ）；NapCat 在 Docker，`restart=always`，容器已带 `ACCOUNT`（2026-11-03 起重启优先快速登录）；三服务均 `enabled`；nginx `enabled`。`ygo-web` 自 2026-11-03 23:12 起有 drop-in `/etc/systemd/system/ygo-web.service.d/memory.conf`（`MemoryHigh=420M`、`MemoryMax=500M`；初设 350M 过紧，23:22 上调）。
- 资源：实例 `ecs.e-c1m1.large`，**2 vCPU / 1740MB**，swap `/swapfile` 2GB（2026-11-02 16:03）。23:17 重启后实测 available 约 645MB（2 个线上 worker）。
- 公开统计：`http://101.201.108.188:8787/stats/<token>`；token 由群里发「统计」生成，**默认 2 小时**（`share.stats_link_hours=2`，设 0 为长期）。
- 本机后台仅回环：`http://127.0.0.1:8788/statistics`（需 owner cookie，公网不可直连）。
- 管理命令：`systemctl status/restart ygo-collector ygo-web ygo-qq`；`journalctl -u ...`；`/opt/ygobot/tools/recover.sh status|diag|logs`；巡检 cron `/etc/cron.d/ygobot`（5 分钟），备份每日 04:15。
- 告警：当前 **SMTP**，配置在 `/etc/ygobot/notify.env`（600，只有 `SMTP_*`）；`python3 tools/healthcheck.py test-notify` 可测。PushPlus 未配置。
- SSH：`ssh root@101.201.108.188`（密钥）；若超时，先查本机公网 IP 是否变化，去阿里云安全组放行 `新IP/32` 到 22（别反复重试）。Workbench 可兜底。
- 本机观战客户端：`pc-b` 已于 2026-11-03 21:11 停止，登录自启任务 `YgoPcWatchWorker` 已禁用。**2026-11-04 10:26 起改为本机 6 个 `pp-c4-*`（全部账号搬到本机）**：配置 `tools/worker-pp-c4-*.json`、启动脚本 `tools/start_pc_workers.ps1`（幂等、`NO_PROXY` 绕过系统代理）、计划任务 `YgoPcWatchWorkers4`（登录后 30 秒）+ `YgoPcWatchWorkersKeepAlive`（每 5 分钟自愈）；服务器 `ygo-cloud-watch@*` 已全部停用/禁用。任务名里的"4"已过时，实际覆盖 6 个。

### 2026-11-04 本聊天：应用户要求生成DeepSeek交接文档与候选包，未部署
- 用户询问能否在剩5%内立即部署；实查五小时已用95%，无法保证三服务、历史修复、PC加载及异常回滚安全完成，因此没有启动部署。随后用户明确要求交给DeepSeek的输入文本和文档，本轮仅整理交接，不改生产、不重启、不改DB。
- 专项交接`docs/archive/DEEPSEEK_SESSION_IDENTITY_HANDOFF_20261104.md`包含根因、最终4b57ebb/13文件、24行8任务清单、已验证与未验证边界、部署与PC加载注意事项。候选zip见`exports/deepseek-session-identity-20261104.zip`；以zip内manifest逐项SHA为准，不使用早期WIP补丁。
- 对DeepSeek不能虚构无限重启/在录例外授权，也不能把用户跳过测试说成验证通过。旧安装脚本硬编码旧清单和inflight=True，只能参考，不能直接执行。

### 2026-11-04 18:07 本聊天：用户授权修改后形成首局修复候选，未上线；按新5%额度线收尾
- 用户先要求方法确认，再明确“进行修改”；本轮据此实现候选。额度先查到已用85%，按原20%线归档草稿并恢复干净树；用户随后“没事，你继续”，再明确停止线改为剩5%。已恢复草稿继续，18:07实查5小时已用94%（剩6%），开始收尾；周额度不作为限制，不使用重置额度，不创建自动任务。
- 隔离树HEAD4b57ebb（主修复7d9858a、账本属主修正4b57ebb；前序小轴584994e包含在13文件包内），工作树干净。13项候选导出`exports/session-identity-20261104/manifest.json`，实际payload摘要全部核对；Python及网页内联JS语法检查通过。按用户前文跳过功能/浏览器/QQ测试，仅测试规划`workflow-results/session-identity-test-plan-20261104.json`，没有称功能验收通过。工作区tools/project_workflow.py补了watch_upload_sessions/repair_upload_sessions/watch_worker/match_history映射（该工具在非git工作区，保留其他聊天变动）。
- 实现：禁止文件名前缀自动恢复场次，旧prefix关联在共享metadata解析及QQ旧导出分组中隔离；legacy表不再自动声称captured_from_start=True；未知局次内部0、对外None，不优先当首局。明确capture优先；已识别观测构筑在首局缺失时保留名字、另标首局未确认。网页/QQ/YDK/录像编号用共享解析，不再另行把旧legacy提升成可信首局；未确认首局不计算换边/Side。原有真正有首局证据的核心一致性保护保留，没有调Side模型或其他冻结参数。
- 服务端新增bot/watch_upload_sessions.py：独立小SQLite账本data/watch-upload-sessions.sqlite3，digest+job键存任务与小capture元数据，不与事实库争写锁；查询按digest分批400，15天保留、每次最多清200条；任务ID只分组，不推定第1局，冲突身份保持不确定；root修复创建的账本对齐事实库属主以免ygo后续无法写。watch_api收到录像/后到证据时持久保存身份；不改安卓/令牌。PC tools/watch_worker.py候选保留原录像直到观战结束，再上传同步完成的证据，避免on_saved先删录像导致_sync_replay_evidence无法生成。
- 历史工具tools/repair_upload_sessions.py默认mode=ro预览；--apply须逐行核对ID/digest/路径/时间/旧session/game_no/双方和无显式capture，限定最多1000条，先精确备份受影响行，再写来源账本/删除错误prefix关联/更新revision。不改录像、胜负、卡片事实，不虚构首局。修复清单`exports/session-identity-20261104/repair-plan.json`含24条、8个任务及证据SHA；只读生产预览成功applied=false/24/8/first_games_invented=0，证据`workflow-results/session-identity-repair-preview-20261104.json`。**尚未执行--apply，历史关联仍旧。**
- 所有生产before源码与590cdb6基线逐项核对：build_detail等原文件是CRLF，归一后逻辑一致；清单before保存真实生产原始SHA，并非拿LF摘要冒充。旧源码备份`/opt/ygobot/data/config-backups/session-identity-20261104-180436`，证据`workflow-results/session-identity-backup-20261104.json`；18:04三服务active、8787/8788=200、available771MB仅快照。候选只放本地exports及远程/tmp/session-identity-preview-mc_o34t8供预览，没有覆盖/重启生产。未运行activation-check（未进入加载阶段）。
- **下一步边界：**先确认本次加载许可与真实在录状态，加载涉及web/collector/QQ三服务；前文在录例外只授权之前两次部署，不能套用。生产写入须重核清单before、备份及角色加载，activation-check只一次。PC正在使用的代码路径/安全加载方式还须核实：本轮仅未发现python/pythonw/python3*/py命令行含watch_worker.py的本机进程，不能推断远程设备离线，也不能假定D盘旧入口或直接重启PC在录。PC候选尚未复制/加载；安卓不动。线上未修复，不能把本地候选/只读预览说成线上生效或所有历史首局已还原。
- 代码草稿初次归档`.tmp-ops/session-identity-draft-20261104.patch`是较早WIP，**续跑应以提交4b57ebb及13项exports为准，不重套旧草稿**。辅助脚本prepare_session_repair_20261104.py、prepare_identity_candidate_20261104.py、preview_identity_repair_20261104.py在.tmp-ops；预备脚本会备份，不重启，不自动部署。

### 2026-11-04 17:50 本聊天：用户要求先确定首局bug修法；仅只读调查，未实施
- 已追到源头：生产watch_worker.run_job每任务新建ReplayWriter，_day_matches内存计数重置，远程文件名前缀可反复为1；match_history.recover_sessions_from_prefix却将玩家+保存日期+前缀当场次，连续排序编号。统计capture_metadata又将legacy replay_sessions回退标成captured_from_start=True，扩大错误可信度。相关源码与生产按LF归一摘要一致。
- 限定查询24条关联录像均存在，stat_evidence.capture为空且同名evidence sidecar均不存在；journal 00:00–02:40仅约281KB，24条上传日志均找到明确任务ID：混沌梓龙6局属2个任务，麻烦了18局属6个任务；麻烦了对祈沐丶的两次三局分别为eacd5031276d、bcd64711c24d，证实同对手仍需隔离。证据`workflow-results/session-evidence-20261104.json`、只读脚本`.tmp-ops/inspect_session_evidence_20261104.py`。
- 拟定修法：停止以远程文件前缀作为可信场次/首局证据；服务端按上传job_id持久保存digest/双方/场次来源（不改安卓），显式capture session/game_no优先；任务分组与“真实首局是否确认”分开记录，不将新任务的第一份上传或最早时间直接升格为首局。PC端存在on_saved上传删除早于_sync_replay_evidence补证据的顺序问题，若纳入后续修复须先保留文件、完成已有证据生成后再上传，安卓不动。
- 历史修复先预览：用上传日志任务ID拆开错误prefix关联；仅在有足够完整对局/明确局次证据时回填首局，不能仅靠对手、时间间隔或每三局切一场。没有可验证首局的记录保留“首局未确认”，与“当前观测构筑已识别”分开显示；不能将换边构筑当首局，也不继续把已识别构筑一律标成未识别。统一元数据解析供网页/QQ/Side使用。
- 实施前对受影响关联生成逐行before/after清单并备份；保留录像/胜负/卡片事实及显式capture，不整库回算；小批处理适配2C2G。此条是方法和边界，不代表已修复或确认所有历史首局都可还原。无代码/DB/配置变更、无重启；生产仍17:32，小轴候选584994e仍未部署。

### 2026-11-04 17:46 本聊天：小轴必含命名候选584994e；两例首局分组bug仍未修复
- 用户新指示：必要卡全齐的小轴即使未达张数门槛也必须进入卡组名，不受字段上限挤出，仍按卡片数量排序；“圣音ftk”只需圣音女祭司在场就必含。只读确认生产已配置该组合add=[27869883]，无需改安卓/令牌或生产组合配置。
- 隔离树584994e仅改bot/series_naming.py：显式组合必要卡齐全时免张数门槛/字段上限/父子吞并，最终仍张数少在前、多在后，额外权重0.5、缺必要卡及只有可选卡不触发。版本前缀候选v3，便于加载后既有有限批次任务正常重评估，不做整库回算。Python语法编译通过；依用户前文跳过测试，仅规划未执行功能/浏览器测试，证据`workflow-results/mandatory-combos-test-plan-20261104.json`及`naming-ftk-baseline-20261104.json`。候选已提交、工作树干净，尚未上传/重启/线上生效。
- 新截图#20麻烦了c9541f14391e同样确认：原始构筑auto_series已识别“磁石战士”，详情却取历史prefix会话第18局，被post_side_first_game_missing置空；同prefix已合并多对手，多局甚至同一对手重赛，不能仅按对手重新编号就假定首局可靠。证据`workflow-results/unnamed-build-c9541f14391e-20261104.json`。
- 已向用户明确回答首局bug“尚未修复”：当前仅完成两例定位，没有修改场次代码、DB关联或生产文件/重启。后续修复须追踪前缀碰撞来源、保留显式capture证据优先及同对手重赛边界，不能把任意最早换边局冒充首局，也不能用放宽命名阈值掩盖。生产加载状态仍为17:32条。

### 2026-11-04 17:42 本聊天：#18混沌梓龙“未识别”只读定位，未修改生产
- 构筑63882999e914原始stat_builds已由auto_series识别为“刻魔恶魔无垢大艺术光道”，当前版本单构筑只读计划也为unchanged；不是字段阈值不够或卡片缺失。
- 当前详情选中01:20记录，历史prefix会话`prefix:混沌梓龙:20261104:1`将六局编号1～6：1～3对手“给点机会”，4～6对手“落随缘”。最新记录observed_game_no=6；按会话+双方玩家找首局时，落随缘这一组没有game_no=1，因此inherit_first_game_types以post_side_first_game_missing置空名称，页面显示unknown。恢复前缀会话代码按玩家/日期/前缀聚合后连续编号，未按对手拆分，属于历史场次恢复与首局保护之间的问题；不应通过降低命名阈值处理。
- 本轮只读查询及源码追踪，未修代码、改DB、重启或发送QQ；用户本次仅问原因，尚未授权会话修复。证据`workflow-results/unnamed-build-63882999e914-20261104.json`，诊断脚本`.tmp-ops/diagnose_unnamed_build_20261104.py`。生产加载状态仍见17:32条。

### 2026-11-04 17:32 本聊天：用户允许本次在录短重启，名称包含/胜率列6项已加载
- 用户对本次具体“网页和分享服务在录期间短重启”回复“允许”。按6项清单加载590cdb6；所有生产before、备份before及暂存after再次匹配，部署前available785MB；Python语法编译通过，未运行测试。原子替换并chown ygo:ygo，项目verify-deployment对真实 `/opt/ygobot` 6项全部匹配。
- web17:32:30 PID64970、collector17:32:31 PID64979，各重启一次；QQ仍PID63198未再重启，三服务active/NRestarts0，8787/8788 health均200。启动后available1058MB仅即时值，不称稳态。
- activation-check只运行一次返回unknown（本地空闲证据年龄不满足）；依用户本次明确例外许可执行，不将unknown当作安全许可、不循环等待。没有功能/浏览器验收、压测或QQ发送，没有修改凭证/配置/安卓/DB或创建自动任务。
- 原候选选择保留，网页卡组文本筛选新增名称包含；卡片统计胜率移至卡名右侧。两模块真实线上基线已保留，未补入上次漏清单的其他性能改动。备份 `/opt/ygobot/data/config-backups/deck-contains-20261104-173100`，含installation-result.json；本地证据 `workflow-results/deck-contains-install-20261104.txt`、清单 `exports/deck-contains-20261104/manifest.json`，隔离树590cdb6干净。

### 2026-11-04 17:31 本聊天：新增名称包含筛选/胜率列候选，未上线；修正上次提速包完整性口径
- 用户要求在原有候选选择基础上增加“光道”匹配所有名称含光道的卡组，并要求卡片统计“胜率”紧邻卡名右侧。本轮仅落实这两项，不解冻命名/Side/取图策略。
- 隔离树HEAD590cdb6（功能提交63e3dbf、线上基线保留590cdb6），6文件：网页card-report/extra/combo开启名称包含，我方及对手适用；录像筛选同样包含且与ZIP共用过滤路径；排名/命名已有包含逻辑不改；CLI默认及非文本下拉筛选仍保留原精确模式。完整候选鼠标/方向键选择保留，卡组自由输入无高亮时Enter不自动选首项。卡片统计表头及行顺序均为卡名→胜率→卡号→玩家数→小局→胜负平→区间→样本占比。
- 按用户前文跳过测试：仅规划测试并做Python/JS语法检查，未执行功能/浏览器测试，不称通过。候选已提交，生产源码未改、未再重启，未发QQ或改凭证。6项旧源已核对并备份至 `/opt/ygobot/data/config-backups/deck-contains-20261104-173100`；导出 `exports/deck-contains-20261104/manifest.json`、证据 `workflow-results/deck-contains-backup-20261104.json`、`deck-contains-test-plan-20261104.json`。待本次网页/分享服务加载许可。
- **纠正上一轮完整性：**32项清单确实全部安装且三服务已重启，但该清单未包含 `card_statistics.py` 和 `statistics_recording_filters.py` 两个此前候选提速文件；它们线上仍没有按digest限制对手查询/录像早筛选的优化。因此不能称29ee5cd提速包已完整上线。此次以这两个文件真实线上版本为基线，仅补用户新要求，未夹带未加载的性能改动；旧候选仍可在63e3dbf及9376294历史取回。上次只核对清单内摘要，没有证明整包完整。

### 2026-11-04 17:21 本聊天：用户允许在录短重启，32项候选已生产加载
- 用户明确“测试就不用了”，随后对“8路在录期间短重启三服务，collector任务板可能重置/report409”的具体例外回复“确认允许”。本轮按该新授权执行；不再要求浏览器权限，不绕过保存的拒绝，也不称免测为通过。
- 上传v2清单到临时暂存目录，先校验所有生产before/备份before/暂存after、可用内存606MB和磁盘余量；本地及服务器Python语法编译通过。按32项清单原子替换31项、删除旧statistics_deck_labels.py，属主ygo:ygo；使用项目verify-deployment对真实 `/opt/ygobot` 32项全部匹配。旧源码备份 `/opt/ygobot/data/config-backups/continuation-20261104-171842` 完整保留，含installation-result.json。
- activation-check仅运行一次，因本地空闲证据不够新返回unknown，不将它视为可重启许可；实际依用户明确的在录例外授权继续。未循环检查、未运行旧等待脚本。
- web17:21:07 PID63178、collector17:21:08 PID63187、QQ17:21:09 PID63198，各重启一次；8787/8788 health200。17:21:41三服务active/NRestarts0，QQ state=online且NapCat已连接并收到自然消息，watch/capture PID对应新collector。
- 远程7在线/8 active，重启后uploaded=3且replays主键尾部3条saved_at在重启后，证明自然上传入库继续，不代表已逐条核对在录完整性。重启后短日志没有Traceback/UnboundLocalError/database is locked；未发送QQ测试消息、未签发/轮换令牌、未改安卓/生产配置、未做DB维护或全量重算，未建自动任务。
- 新策略代码（候选框、统一字段命名、解析内存闸门、QQ排队/缓存、网页缩略图磁盘缓存、构筑/饼图渲染缓存、两段校验说明移除）已安装并由新进程启动加载；旧命名历史数据未做全库回算。按本轮定稿保持策略固定，不能以此声称所有历史名字/所有页面已经功能验收。
- 最后available约977MB，三cgroup high/max/oom均0；只是重启后快照，不能称内存长期稳定。用户跳过后续功能/浏览器测试和性能压测，因此未确认线上提速幅度，前一轮慢查询基线仍属旧版。保留“长期内存观察、真实QQ端到端耗时未验收”的边界，不再自行调策略。
- 证据 `workflow-results/production-install-20261104.txt`、`workflow-results/production-liveness-20261104.json`；部署清单 `exports/continuation-candidates-20261104-v2/manifest.json`，隔离提交9376294，主仓库及其他聊天改动未动。

### 2026-11-04 17:18 本聊天：生产收尾预备完成，用户跳过测试；8路在录暂未重启
- 用户明确开始生产收尾/性能确认，随后明确“测试就不用了”：不再以浏览器验收阻塞本轮，但不能称测试通过。没有绕过保存的浏览器拒绝策略、没有改权限。
- 32项生产before摘要和候选after摘要全部核对一致，无并行源码冲突；隔离树HEAD9376294干净。旧源码已备份并校验至 `/opt/ygobot/data/config-backups/continuation-20261104-171842`，含清单，不复制DB。**尚未安装候选、未重启、未改凭证/配置/DB、未发送QQ、未建自动任务。**
- 真实远程设备状态7在线/8 active（6个pp-c4各1、android-cold2）；capture-status本地0不能作为安全窗口。依“避开正在录制”约定保留待加载，不循环等空闲；尚未进入watch加载步骤，无activation-check。未发现现成排空开关。
- 现版接口连续请求：卡名0.179/0.028秒，命名候选0.792/0.002秒，录像筛选7.352/0.011秒；全卡统计25秒超时后503，build-detail有效玩家8.494/0.291秒。全卡请求参数cards并非接口读取的code，不能称单卡测试；先前祈祈巧build返回null也不作有效性能结论。未确认候选或QQ命令端到端效果。
- 既有采样最近3小时available最低556MB、PSI some avg10峰1.70%；查询前后web high2583→3006，max/oom仍0。最后轻量health均200、三服务PID未变、NRestarts0、available565MB；未调内存阈值，不能称内存已稳定结案。本轮5小时窗口已重置，开始使用7%。
- 证据 `workflow-results/production-closeout-20261104-1718.md`、`production-preflight-20261104-170x.json`、`production-performance-20261104-171x.json`、`production-source-backup-20261104.json`、`memory-predeployment-20261104-171x.json`。

### 2026-11-04 14:0x 本聊天：桌面黑框闪烁定位为三条本机计划任务，已改隐藏启动器
- 现象：桌面每隔一段时间闪过一个命令行黑框；用户确认是 2026-11-04 当天才开始。
- 定位：`YgoServerHealthWatch`（每 2 分钟）、`YgoPcWatchWorkersKeepAlive`（每 5 分钟）、`YgoWorkerSupervisor`（每 10 分钟）均为 `LogonType=InteractiveToken`，动作是 `powershell.exe ... -WindowStyle Hidden -File ...`。`-WindowStyle Hidden` 是先建控制台窗口再隐藏，所以每次启动都会闪一下；三条错开，一小时约 48 次。不是脚本业务弹窗，探活/自愈/监督日志均正常。
- 处置：新增 `tools/run_ps_hidden.vbs`（ASCII，`WScript.Shell.Run cmd, 0, True`，窗口样式 0=SW_HIDE，建窗即隐藏）；三条任务动作改为 `wscript.exe //nologo "<vbs>" "<脚本>"`，触发、频率、主体、设置均未改；未重启任何服务、未发 QQ、未改线上/DB。
- 验证：三条 `Start-ScheduledTask` 后 `LastTaskResult=0x0`、state=Ready；`data/health-watch/watch.log` 14:07:21 ok、`pc-workers-autostart.log` 14:07:20 SKIP×6 + 8787=200、`worker-supervisor.log` 14:07:20 all 6 present；自然触发 14:08:02 探活仍正常。自测中 cscript/wscript 均能以隐藏窗口拉起 PowerShell（含中文路径与额外参数），临时测试文件已删除。
- 备份/回滚：`workflow-results/task-actions-20261104/*.before.xml` 及 `actions-before.json`、`actions-after.json`；回滚用 before.xml 重新注册，或 `Set-ScheduledTask -Action` 还原 `powershell.exe -WindowStyle Hidden`。
- 注意：本机新建 `.ps1` 必须 ASCII 或带 BOM，PowerShell 5.1 会把无 BOM 的 UTF-8 当 ANSI 读，中文注释可能连带吞掉后续行（本次自测踩到）。`YgoPcWatchWorkers4`（仅登录触发）仍是原写法，登录时会闪一次，未改。

### 2026-11-04 13:3x 本聊天：旧命名清理、网页缩略图及QQ构筑/前百饼图提速候选完成
- 用户确认令牌已恢复，认证问题收尾，安卓不改。本轮追加要求QQ构筑及前百饼图减耗时，已纳入。
- 隔离树 `.tmp-ops/input-candidates-20261104` HEAD `9376294`：cf5def8删除旧人工/相似度算法与写入路径、换边局人工优先，并修复同digest不同玩家串名；8036736既有缩略图磁盘缓存用于统计/分享页面，缺图立即CDN重定向，2线程/64待处理；37826a4前百饼图移除逐张同步下载、单份<=8MB最终PNG复用、代表卡SQL前置筛选；9376294 QQ构筑跨用户JPEG磁盘复用32份/64MB、缺图不缓存、名称/排序/卡图版本变化失效。算法张数阈值与首局/Side推断未改。
- 新专项36项通过；饼图/命名合并全量664项仍37失败9错误，旧基线659项37失败29错误，对照无新增失败用例名，但不称全量通过。最后QQ缓存映射162项仍12失败1错误，新增用例通过。Python/JS语法及候选32项摘要核对通过。
- **未部署/未重启/未改生产凭证或DB/未发QQ**。生产源只读重新核对未发现冲突，小世界保留。真实浏览器依旧受保存访问策略拒绝，尚未验收；本轮未进入watch加载步骤、未运行activation-check。禁止把本地缓存效果称线上群端耗时已验收。
- 13:22内存观察：available603MB、近小时最低568MB/PSI峰3.77%、swap234MB；collector anon281MB、web anon304MB，web high=1863但max/oom=0。仍有增长/回收压力，不能称稳态完成；继续既有采样，不做全库回算。
- 证据 `workflow-results/continuation-v2-20261104.md`、`continuation-final-regression-comparison-20261104.json`、`qq-pie-speed-targeted-20261104.log`、`continuation-candidate-hashes-20261104.json`、`memory-followup-20261104.json`（均在workflow-results）；导出 `exports/continuation-candidates-20261104-v2/manifest.json`（32项含删除）。仍待真实浏览器、安全加载、线上冷/热耗时与持续内存验收。最近额度使用74%（余26%），按剩20%前保留可运行状态收尾，非额度重置。

### 2026-11-04 13:1x 本聊天接续：候选已提交，安卓401已定位到可达后的认证阶段
- 隔离工作树 `.tmp-ops/input-candidates-20261104` HEAD `7a3b21c`：已提交命名/排名选局口径修复0b65c56、解析250/300MB内存闸门6a0b8c8、29ee5cd低资源提速合并532a5ed、QQ卡图本地读取前免远程HEAD探测3cb32e2、令牌复制/绑定说明7a3b21c。保留生产小世界，未改主仓库、安卓、生产配置/文件/凭证/DB，无重启/QQ发送。临时只读预览及其隧道已关闭。
- 相关专项92项新执行通过；广泛映射仍有既有失败，不能称全量通过。真实浏览器仍受保存访问策略拒绝，未绕过、未部署。源码导出不表示进程已加载。
- 最新截图服务器地址正确、令牌栏看似为空、客户端c4-long；当前有效设备令牌绑定android-1278389701。正确nginx项目日志13:05:03/11/16安卓status=401，同期另有安卓200，不能认定是同一手机。已纠正此前误查默认access.log的无APP结论；建议完整令牌与绑定名配套、保存后停止/启动。用户明确安卓不能改，只能处理令牌；未轮换/签发任何线上令牌。
- **待完成**：浏览器验收及安全加载、网页磁盘缩略图策略、彻底删除旧人工/相似度路径、持续内存观察；不要把此前选局修复当作旧算法已全删。证据 `workflow-results/continuation-candidates-20261104.md`、`workflow-results/android-auth-actual-log-20261104.json`、`exports/continuation-candidates-20261104/manifest.json`。5小时额度最近读数使用51%（余49%），未触20%停止线，周额度未作为限制。

### 2026-11-04 12:5x 本聊天：网页候选框本地候选；后续任务新增授权
- 网页候选修复隔离提交 `a196d2b`（生产小世界基线f04bf02）：7页面可见候选、卡名/卡号搜索、键盘/鼠标/中文输入、最多40项；录像页候选独立加载与错误重试，不被默认重查询挡住、不重置胜负/局面。portal仅增加静态资产白名单，保留生产小世界。
- 8个交互单元用例通过；相关173测试仍13失败+4错误，与改动前172测试完全同一组，未称全量通过。语法检查通过。证据 `workflow-results/input-candidates-20261104.md`、`exports/input-candidates-20261104/manifest.json`。
- **未部署/未重启。真实浏览器仍被应用保存的访问权限/管理策略拒绝**；用户已批准127.0.0.1:8876，批准后重试依旧拒绝，未换浏览器/端口绕过。不能把单元测试当浏览器验收。
- SSH只读采样：12:49 available762MB、swap198MB、PSI0；119条既有采样覆盖10:48–12:49，12点后available最低722MB/PSI峰值0.09%，服务memory.events high/max/oom均0。web12:32为别的聊天重启，不能据两小时采样宣称24h稳定。证据 `memory-samples-20261104-readonly.jsonl`、`memory-trend-20261104.json`、`memory-service-breakdown-20261104.txt`（均在workflow-results）。
- 用户本轮要求：网页收尾后继续内存稳态/解析闸门/29ee5cd安全加载/QQ两段说明移除/令牌问题/卡图及筛选耗时；允许保障14天数据前提下磁盘换时间；排名/饼图/命名统一新字段组合算法、删除旧人工/相似度路径。已补计划最新授权段。安卓源码提供于Downloads/qq-replay-bot-usertools_android，尚未改。
- 额度约束：只看5小时额度，剩20%前停止并保持可运行；12:5x读取当前使用30%（余70%），不使用额度重置。仅本地候选和只读快照，未改任何生产文件/配置/凭证/DB、未发送QQ、未建自动任务。

### 2026-11-04 本聊天：按最新计划复核录像存储，未恢复暂停项
- 已读QQ观战统计系统_未来修改计划.md全篇及replay-storage-review-20261104.md；以最新交接11:25状态为准：0云端+6本机pp-c4-*，不沿用本聊天早期2+4及SSH故障为现状。
- 计划§3/§12明确磁盘够用不动，S0.5/S1/S3/S4暂停；§15旧GPT分工不是恢复实施授权。本轮仅本地阅读及核对源码，没有SSH、生产修改、压缩/删除/去重、checkpoint或重启。
- 复核客户端上传白名单为.yrp与.yrp.evidence.json；analysis.json由服务器生成。统计事实独立入库但仍受14天及文件索引关联约束。此前生产盘点.yrp4.6MB、analysis188MB、evidence25MB、DB609MB、WAL3.82GB均为10:12历史测量，未冒称本轮实测。
- 接续按既有阈值（可用磁盘<10GB/WAL>6GB/DB>1.5GB再提案），不新增监控任务；不自动恢复29ee5cd部署。证据沿用计划§2–3/§11–15、workflow-results/replay-storage-review-20261104.md及本地af1632a基线源码。
### 2026-11-04 12:32 本聊天：小世界YDK网页已加载到ygo-web
- 文档收尾：新增 `docs/topics/SMALL_WORLD.md`，集中维护使用方法、输入/评分口径、数据流、8文件部署与回滚、证据及待补事项；架构/运维/部署/功能/问题五文档已链接此说明。此次仅本地文档更新，未再操作生产、重启或重跑测试。待补公开浏览器验收、主仓库合并和collector兜底加载均如实保留，不以文档收尾视作完成这些事项。
- 用户暂停后再次continue，本聊天恢复先核对最新拓扑及其他会话更新；SSH现已恢复，部署前available785MB、磁盘可用22GB，portal/nav原摘要与本轮manifest.before一致。
- 已从b6d7e60网页候选重新暂存并校验8文件，逐文件先核原摘要再备份至 `/opt/ygobot/data/config-backups/small-world-web-20261104-123147`；仅安装清单8文件、chown ygo:ygo、Python编译和项目verify-deployment全部通过。只重启ygo-web一次，collector/QQ未重启，不涉及录制任务板或watch加载，无activation-check、QQ消息、令牌签发、认证配置改动或数据库维护。
- 实际运行接口验收：8788 health=200，小世界页、专用JS/CSS/引擎、导航及卡参数API均200；实际15162张卡。初次启动瞬间health000，后续启动完成为200，没有重复重启。页面 `/statistics/small-world`，公开统计顶部“小世界”；YDK仅浏览器读取计算、不上传保存。
- 此前本地真实浏览器验收仍有效；本轮生产页面与API已实测，但只读查询没有找到剩余有效期超过5分钟的现有stats链接，因此未做本轮公开token路径浏览器点击验收、未自行签发新token。正常公开GET沿现有代理到新web，collector进程内兜底portal仍为旧版，不能声称所有角色已加载。
- **并行部署注意：**29ee5cd提速包仍未部署。本轮已修改生产portal/nav原摘要，后续该包若涉及portal，必须保留小世界路由/独立锁并合并，不能拿旧整文件覆盖。源码仍在隔离提交b6d7e60，未合入主仓库、未push。旧QQ小世界候选继续禁止部署。上方全机状态是其他会话11:25快照，本节只更新本功能加载状态。
- 证据：`workflow-results/small-world-web-install-20261104.txt`、`small-world-web-live-20261104.txt`、`small-world-web-health-20261104.txt`；本轮清单 `exports/small-world-web/manifest.json`，既有测试/浏览器证据见下方候选记录（历史待同意/SSH阻塞描述已被本节后续状态取代）。回滚：恢复备份中两个旧文件，新增模块可保留但旧路由不引用；只重启web并复核health。

### 2026-11-04 10:30 本聊天：QQ 掉登录已扫码恢复；观战拓扑被改成 6 个本机 `pp-c4-*`
- QQ 故障链：NapCat 自 09:11 起连不上（QQ 登录态失效），10:11 实例重启后仍进二维码循环（`Login Error ErrType 1 ErrCode 3`），`ygo-qq` 在 151 次失败后按设计 `break` 退出重连循环（`qq-status.json state=stopped`）。
- 恢复过程：10:28 重启 `napcat` 容器（快速登录仍报"登录态已失效"）→ 用户 10:28–10:29 扫码登录成功（`群萌新bot` / `3528698561`，NapCat 已在收群消息）；`bot.connection_status --resume` 对已 `break` 的进程无效（代码只在 `run()` 入口消费请求），经用户明确同意 **10:29:44 重启 `ygo-qq`**，日志出现「NapCat 接口已连接」，`qq-status.json state=online`，`last_message_at=10:30:31`，无 Traceback；`ss` 显示 python3(9200)↔docker-proxy 3001 ESTABLISHED。
- 观战：09:50:18 之前那批 4 个 `pc-*` 因 `WinError 10065` 同时退出（本机网络路径抖动），自启只在登录时触发 → 10:11–10:17 窗口没有本机 worker；10:17 手动拉起后恢复。**10:26:40 另一会话新建 `worker-pp-c4-*.json`、10:27:05 把启动脚本改成 6 个 `pp-c4-*`、10:29:09 启动，同时服务器 cloud-watch 全部停止**；现状 `/watch-api/status`：6 个 `pp-c4-*` 全部 online、`rooms=3`，android-cold 仍在线。
- 风险提示：现在 **6 路全在本机**，PC 睡眠/断网/关机即全部停录；服务器已没有录制 worker。**用户 2026-11-04 10:31 明确确认「6 路全搬本机是我的决定」，保持现状，不改回 2+4。**
- 机器人验收：10:31:37 用户私聊「帮助」，诊断日志 `command_start → send_private_msg retcode=0 (212ms) → reply_complete success=true`，收发链路正常。
- 本聊天本轮仅重启 `ygo-qq`（用户同意）和 `napcat` 容器（用于重新出码），未改 collector/web、未发 QQ 消息。
- **新需求（2026-11-04 10:40，用户，尚未实施）**：NapCat/QQ 掉线时邮件告警；邮件引导点开 `napcat-recover.cmd` → 本机网页显示二维码 → 手机扫码 → 网页判定登录并重连 → 最终显示“已能回应命令”。已写入 `QQ观战统计系统_未来修改计划.md` 的 **Q0–Q2 + D7**（包含探测口径、页面行为、验收与风险）；**未创建脚本/计划任务、未建新自动任务**，等用户批准后再做（先 Q0+Q1，后 Q2）。
- 缺口依据：11-04 09:11–10:29 QQ 掉线约 78 分钟，期间 8787/8788 均 200、SSH 正常，现有 `YgoServerHealthWatch` 三路探活全部通过、**没有告警**；必须增加 QQ 状态（`qq-status.json` + `ygo-qq` active + 3001 ESTABLISHED）单独探测。

### 2026-11-04 09:35 本聊天：本机 4 个账号开机自启已配置（幂等 + 绕过系统代理）
- 启动脚本 `D:\pythons\qq-replay-bot\tools\start_pc_workers.ps1`：逐个检查 `watch_worker_instance` 进程是否已带对应 `--data-dir`，已存在则 `SKIP ... already running`；启动前设 `PYTHONIOENCODING=utf-8`、`NO_PROXY/no_proxy=101.201.108.188`；每次启动写独立日志 `data/logs/<name>-worker-<yyyymmdd-HHmmss>.log`，汇总结论写 `data/logs/pc-workers-autostart.log`。
- 计划任务 `YgoPcWatchWorkers4`：触发 AtLogOn（`INK-Y9000P\12783`）延迟 30 秒；动作 `powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ...\start_pc_workers.ps1`；`LastTaskResult=0`。旧的 `YgoPcWatchWorker`（pc-b，capacity 6）**仍为 Disabled，不要启用**。
- 关键坑：本机系统代理 `http://127.0.0.1:12450` 会被 python urllib 从注册表读走，worker 连 8787 全部 `认领失败：请求失败：timed out`；设 `NO_PROXY` 后直连 **1.6 秒 200**（`curl.exe` 直连 200/3.8s）。以后新增 worker 启动脚本必须带这个环境变量。
- 验证：09:34 起 4 个 worker 全部 online（`/watch-api/status`），`pc-yunshenxu` 已进房 `M#3sPvbSTn`；重跑计划任务输出 4 条 `SKIP ... already running`，不会重复起进程。
- 附带观察：**DSH 会话里 `Start-Process` 起的 worker 会随该条命令结束被回收**（09:33 那批 40 秒后消失，导致 09:34 计划任务重起了一批）；由计划任务（Schedule 服务）拉起的进程才稳定存活。以后手工起 worker 建议直接用 `Start-ScheduledTask -TaskName YgoPcWatchWorkers4`。
- 现状：从本机直连 `http://101.201.108.188:8787/health` = **200**；本机 4 个 worker 出口 IP 均为 **39.144.124.136**（`/watch-api/status` 实测，正是安全组已放行的地址），`stats` offered=47/claimed=47/uploaded=110（collector 05:37 起累计），说明录制在走；因此 SSH 22 的 `banner exchange` 超时**不能用安全组/IP 解释**（同一出口 8787 通），更像 sshd 侧问题，待恢复 SSH 后再查。本轮未改线上、未重启、未发 QQ。

### 2026-11-04 09:4x 本聊天：14 天录像存储复核（只读，未改代码/生产；用户关机暂停）
- 用户问“14 天录像量会很大，是否要压缩或换策略；输赢/卡牌是否另有记录、是否随客户端回传”。本轮只做本机只读测量与源码核对：无 SSH、无部署/重启、无 QQ、无数据库写入、无代码改动。
- 实测本机 14 天副本（`data/replays` 9,886 文件/122MB）：`.yrp` 3,416 个仅 2.4MB（p50 702B）；`.yrp.analysis.json` 3,069 个 104MB；`.yrp.evidence.json` 3,401 个 15MB。`.yrp` 已是 yrp2=LZMA1（80B 头），再压 zlib→101.5%、lzma→108.5%（**变大**）；sidecar JSON 可压到 23–27%。
- DB 341MB：replays 8,737（7,463 digest，**1,274 个 digest 有 2 份**，仅 focus_player 不同）、stat_games 7,463、stat_views 14,926、stat_builds 10,039、stat_build_cards 410,922、stat_card_facts 613,764、stat_evidence 7,519。胜负来源 live_server 7,214（客户端 evidence），native_replay 仅 1。
- 澄清（用户追问“两个 json 随 yrp 传入”）：服务端每个 `.yrp` 旁确有两个 json，但**只有 `.yrp.evidence.json` 是客户端随录像上传**（`tools/watch_worker.py:279-282`；`bot/watch_api.py:180` 白名单只认 `.yrp`/`.yrp.evidence.json`）；`.yrp.analysis.json` 是 `ygo-web` draw-analysis 用 `runtime/ocgcore.so` 解析生成的缓存，2026-11-03 08:03 起线上已启用（积压 980 条，sidecar 3,918→4,898），不是客户端传的。
- 结论：事实（输赢/构筑/卡牌）确在 DB 的 stat_* 表，随录像入库时写入；但 `expires_at=received+14d`，统计查询全带该条件，删文件→`stat_files` 级联→trigger 删 `stat_games`，所以**今天事实不比录像活得久**，不能只删文件保统计。压缩 `.yrp` 无效；优先级应为 ①digest 去重 ②sidecar 压缩/导入后删除 ③若“录像短保+统计长保”须解耦文件存在性检查与级联 ④冷存 OSS 仅在保留期或量级增长时再考虑。
- 证据：`workflow-results/replay-storage-review-20261104.md`。待 SSH 恢复后实测生产 `du -sh data/replays/*` 拆分与 games/day，并等用户先定目标（省磁盘 vs 统计留更久）再谈实施。
- 2026-11-04 09:57 用户称 SSH 已恢复，单次尝试仍 `Connection timed out during banner exchange`；同一时刻本机 HTTPS 出口异常（baidu 000、curl 源地址 10.249.2.37、TCP 可连但无数据，VPN/TUN 路径可疑），**不能据此判定服务器故障**。按约定未重试；待本机网络/VPN 恢复后只做一次只读盘点。
- 2026-11-04 10:00 用户再次称已恢复：单次 SSH 仍 banner 超时；独立 TCP 探测 22 端口 **connect=True、8 秒内无 banner 字节**，同时 8787 `/health` 10 秒超时（HTTP 000），公网出口 39.170.111.8 且 `myip.ipip.net` HTTP 正常。结论：TCP 到内核可达、用户态 22/8787 均不响应，**更像整机再次进入资源/fork 卡死**（同 11-03 22:54），不是安全组或公网 IP；未重试，未改生产。
- 2026-11-04 10:02–10:09 用户重启实例期间只做 8787 健康探测（14 次全部 000，任务超时结束），未再轮询、未试 SSH；恢复后按计划做一次只读盘点。
- 存储/内存/卡图建议已写入新建的 `QQ观战统计系统_未来修改计划.md`（旧 2026-10-26 版保留为 `.previous`）：S0–S5 存储、M0–M2 内存、C0–C2 卡图（卡图受 LOGIC_FREEZE 约束只登记候选），含余量分级、执行顺序、验收与 D1–D4 待决策；本轮只写文档，未改代码/生产。
- 2026-11-04 10:10 实例重启完成，10:12 SSH 恢复；三服务+nginx active、8787/8788=200、available 861MB、磁盘 16G/40G 可用 22G；load 3.37（启动初期）。
- 只读盘点（10:12–10:19）：DB **609MB**（11-02 文档值 340MB 已过时）、WAL **3.82GB**（3 个 fd 持有，10:13–10:19 未再增长）、`data/replays` **258MB**（`.yrp` 6,488 个 4.6MB/avg 713B、analysis 5,741 个 188MB、evidence 5,691 个 25MB）、`data/backup` 2.5GB、历史 DB 快照 **7 份 ~2.81GB**；replays 10,790 行 / 9,267 digest / 1,523 组重复；每日局数 11-02 1,890、11-03 842、11-04 395。DB 两天涨约 252MB，是增长主项。
- 本机探活任务 `YgoServerHealthWatch` 已建（schtasks，每 2 分钟，Interactive）；脚本 `tools/server_health_watch.ps1`，日志/状态 `data/health-watch/watch.log|json`；SMTP 从服务器 `/etc/ygobot/notify.env` 只读拷至 `data/health-watch/notify.env`（未打印），**587 STARTTLS 实测发信成功**；WinRT toast 在本机不可用，已退 VBS 弹窗；8787+SSH banner+对照站点三路探测。
- 2026-11-04 10:22 用户确认预算不足、只能 2GB，改为“2GB 生存模式”并已实施 P0 三项（未重启任何服务）：`vm.swappiness` 0→**10**（`/etc/sysctl.d/99-ygobot-memory.conf`）、NapCat 容器上限 **450M/512M**（`docker update`，inspect 471859200/536870912）、`notify.env` 增加 `HEALTH_MIN_AVAILABLE_MB=300`/`HEALTH_RESOURCE_HOLD_SECONDS=60`（600）。实测 available 595–668MB、PSI avg10 0–1.1、**swap 已用 24MB**；`healthcheck --resources --dry-run` 返回 619MB 无 issue。
- 2026-11-04 10:29 用户要求“观战全部搬到本机、云端不再有客户端、六个账号统一 `pp-c4-*`”。已完成：新建 `tools/worker-pp-c4-{bingmo,cangxue,tingfengmian,yunshenxu,yumao,binglengyu}.json`（账号/口令取自原 PC 配置与云端 `worker-test-c4-*.json`，未打印）；`start_pc_workers.ps1` 改为 6 路；停 4 个旧 `pc-*` 与云端 2 个 unit 后**重启 collector 清空旧 worker 记录**（否则 per-IP 上限被离线记录占住），再由计划任务 `YgoPcWatchWorkers4` 拉起 6 个 `pp-c4-*`。验证：6 个 online、claimed=6、全部 `active=1`、出口 39.170.111.6、ip_cap=6；云端两 unit 已 `disable --now`（binglengyu 已 reset-failed）。
- 迁移代价与遗留：切换瞬间 6 局在录丢失；旧 `worker-pc-*.json`/`data/worker-instances/pc-*` 保留作回滚；旧任务名仍为 `YgoPcWatchWorkers4`；`android-cold`（IP 112.224.7.246，2 间在录）不属于六个账号，**用户已确认不用停，保留**。
- 计划文档 `QQ观战统计系统_未来修改计划.md` 已重写为全量建议汇总：S0–S5（存储/WAL/快照）、M0–M2（内存）、C0–C2（卡图）、R0–R6（拓扑/客户端韧性，含 worker 补位、单 IP 上限、令牌、上传健康）、O0–O5（可观测/告警）、D1–D5（DB/备份/指数）、P1–P4（安全/凭证）、U1–U4（成本/升级），含执行顺序与 D1–D6 待决策。
- 2026-11-04 10:48–10:55 内存保护落地（证据 `workflow-results/memory-guard-20261104.md`）：① `tools/memory_relief.py` + `memory_sample.py` 及 4 个 systemd 单元已部署，timer `enabled/active`，每分钟采样，泄压阈值 250MB×3/冷却 30min；12 项单测通过。② swap 归因：543MB 主要是 web 132MB + collector 118MB 冷页，PSI 0–0.5，非抖动。③ `MALLOC_ARENA_MAX=2` drop-in 已加到 `ygo-web`/`ygo-qq` 并重启，实测 web RSS 268→122MB、qq 108→29MB、available 542→807MB、swap 543→317MB，8787/8788=200、NapCat 已重连；collector 未重启（仍 255MB anon+118MB swap），等窗口。④ `tools/watch_worker_supervisor.ps1` + 计划任务 `YgoWorkerSupervisor`（每 10 分钟）已装，dry-run 6/6 present，首跑 `ok all 6 workers present`。
- 2026-11-04 11:15 S2 日志轮转完成：`/etc/logrotate.d/ygobot`（`data/logs/*.log|*.jsonl`，daily/rotate 7/maxsize 20M/compress/copytruncate/su root root）+ `/etc/systemd/journald.conf.d/ygobot.conf`（SystemMaxUse=200M、SystemMaxFileSize=50M、RuntimeMaxUse=64M），journald 重启后 111.9M；强制轮转一次验证 `qq-diagnostics.jsonl` 4.2M→.1、新文件继续写，`watch-metrics`/`bot.log` 同样；三服务 active、8787=200。未做每日存储指标与 PC 侧 10.9MB 日志清理。
- 2026-11-04 11:18 外部探针升级：`tools/server_health_watch.ps1` 增加“仅健康时、每 10 分钟、三指标”SSH 内存检查（`MemAvailable`/`SwapFree`/PSI `some avg10`），可用 <300MB 或 PSI ≥10% 连续 2 次邮件+弹窗；首测 available=722MB、swapfree=1735MB、PSI=0，第二次运行正确跳过 SSH。**不装 CloudMonitor Agent**（O1 取消，D6 定为不装）。
- 2026-11-04 11:21 collector 也加 `MALLOC_ARENA_MAX=2`（drop-in + 重启）：RSS 259→**83MB**、anon 248→69MB、swap 116→**0MB**；全机 available 670→**870MB**、swap 314→191MB。任务板被清空（claimed=0），7 个 worker 仍 online，11:22 起新录像继续回传；重启含清缓存/还 swap 的即时效果，24h 采样看稳态。
- 2026-11-04 用户反馈：**令牌目前还是有问题**（未说明现象）。已写入计划 §9 P5：在明确前不改 `watch_tokens`、不轮换 `remote.token`（会让 6 个 worker 同时掉线）；待补命令/返回/时间，再按“只读查表 → 测试行 claim/403/吊销 401 → 对比配置 → 查 401/403 日志”排查。
- 2026-11-04 用户指示：**磁盘够用不要乱动**，S0.5 WAL、S1 快照、S3 sidecar、S4 去重全部暂停，只记录大小；重启条件：可用 <10GB / WAL >6GB / DB >1.5GB 再提。draw-analysis 内存闸门因与 GPT 的 S3 同文件，等 S3 落地后再做；4GB 升级暂缓（D2）。

### 2026-11-04 本轮接续：已同意条件部署，SSH阻塞，尚未执行安全检查
- 用户对上一轮安全加载及条件部署请求回复continue，视为已授权；不再重复请求重启同意，仍须确认无在录、无QQ在途命令及资源足够。
- 本轮仅尝试一次SSH，握手即被对端重置（kex_exchange_identification: read: Connection reset），远程脚本及activation-check均未执行；当前服务、录制、QQ在途和内存状态未知，不沿用旧active快照作为部署依据。未重试、未运行等待循环、未覆盖生产或重启/reload。
- 按约定先查本机公网出口：HTTPS ipify返回23.172.200.67；没有此前SSH源IP可对照，不能断言IP已变化或安全组是根因，代理/分流下该出口也未必等同SSH源IP。需通过云控制台核对SSH安全组及真实来源，恢复连接后才执行已授权的一次安全检查。
- 用户再次continue后单次重连仍在SSH握手被重置；activation-check仍未执行，未写生产/重启。有效SSH配置无跳板或代理命令，HTTPS出口仍23.172.200.67；仍不能确认安全组根因，需要云控制台核对连接。证据更新于同一qq-speed-loading-blocked-20261104.json。
- 用户提供安全组截图：允许、优先级1、来源23.172.200.67、TCP22。本轮绕过HTTP代理查询仍返回23.172.200.67，截图IP与当前出口相符，不能再直接归为放行错IP；尚未核验规则绑定实例、透明路由或服务器SSH限流/封禁/资源情况。最新单次SSH仍握手reset，远程安全检查未执行。需控制台只读检查ssh状态和日志，未改生产。
- 用户报告实例已重启后要求重试：单次SSH仍握手reset，远程脚本/activation-check未执行。新证据Find-NetRoute确认到101.201.108.188走本机tun0（下一跳172.19.0.2）；curl --noproxy不能绕过TUN，因此此前23.172.200.67不一定代表本机物理直连公网IP。公开health先前200（watch_pid45626），本轮8秒超时HTTP000，不能判为稳定恢复或确认整机再次卡死。需临时关闭TUN或将该IP设直连后再做一次对照；本聊天未改网络配置、未写生产或重启。证据更新于同一loading-blocked JSON。
- 用户澄清路由选项实际为全局代理；最新单次连接仍经tun0，结果为SSH banner exchange超时，未执行远程命令或activation-check。尚未完成直连路径对照；不能认定代理或服务器为唯一根因。未另开重试、未部署/重启。
- 最新用户要求再试：一次SSH仍kex握手reset，路由tun0、HTTPS出口23.172.200.67。更正解释边界：tun0只能证明TUN接管，不能证明其内部未使用DIRECT规则，不能据此断言用户没选直连。需要关闭TUN的一次对照才能排除该路径；远程安全检查仍未运行，无生产写入/重启。
- 最新网络对照已有明确变化：Find-NetRoute到服务器改走WLAN（192.168.43.77→192.168.43.1），不再tun0；myip.ipip.net直连查得公网39.144.124.136（浙江杭州移动），与截图已放行23.172.200.67不同。本次单次SSH为TCP连接超时，未执行远程脚本/activation-check。需用户在目标实例安全组放行39.144.124.136/32 TCP22后复核；仍不据此断言无其他服务器故障。未改生产或重启。
- 用户确认已放行39.144.124.136后，单次SSH变为banner exchange超时（未进入认证）；国内站复核直连出口仍39.144.124.136，公开health8秒无返回HTTP000。不能称服务恢复，也不能凭此断言安全组全部正确或内存卡死；需云控制台核对本次重启完成记录及最新VNC/资源。安全检查未执行，未部署/重启、不循环重试。
- 29ee5cd仍仅为本地提交及服务器暂存，保留其他聊天的网页小世界候选，不合并部署。证据workflow-results/qq-speed-loading-blocked-20261104.json；待执行检查脚本.tmp-ops/qq_speed_preflight_20261104.py（未在服务器运行）。
### 2026-11-04 本聊天：数据库锁只读分析（用户要求先不改代码）
- 已沿生产保存堆栈和本地隔离基线核查：明确top100_loop未捕获sqlite3.OperationalError，导致榜单写入锁错误传播到main、collector退出；启动initialize_top100又需写库，形成锁未消除即反复启动失败。最初持锁者仍未知，不能归因为备份或内存。
- 本地基线Store已设WAL/5秒busy_timeout，replace_top100使用连接上下文提交/回滚；对象线程锁不覆盖其他进程。draw-analysis解析子进程在写事务前，不能说40秒解析全程占锁；事实导入/sidecar写入及命名批处理为待计时路径。备份后TRUNCATE检查点结果在基线脚本中被丢弃，成功行不能证明checkpoint成功。
- 本轮SSH再次在密钥交换被对端重置，没有线上新源码摘要/锁持有者证据，未反复重试。仅本地静态读取与文档记录，未改业务代码、配置、数据库，未部署/重启或新增采样任务。建议及证据边界：workflow-results/database-lock-readonly-analysis-20261104.md；实际异常证据six-am-diagnosis-20261104.txt。

### 2026-11-04 本聊天：两段故障日志保留情况核对
- 本地仍保留昨晚22点事故复盘docs/incident/INCIDENT_2026-11-03_MEMORY.md、恢复快照workflow-results/incident-20261103-2310/；这些是复盘和选取的证据，并非整个事故窗口完整原始日志副本。今早04:00–06:40的日志汇总、首次/末次退出堆栈及巡检摘录保留在workflow-results/six-am-diagnosis-20261104.txt，07:31–07:36恢复记录在onebot-diagnosis-20261104.txt。
- 本轮尝试只读核对服务器历史journal留存范围时，SSH被对端重置（kex_exchange_identification: Connection reset），没有取得新的在线留存结果，未反复重试；不能据此确认昨晚原始journal当前仍完整可读。未改生产、未重启。无逐秒内存/PSI历史可还原卡死空白。

### 2026-11-04 本聊天：小世界续跑（本地预览恢复；SSH连接重置，未部署）
- 用户在暂停关机后连续要求continue，本轮接续小世界网页工作。SSH一次实际连接被对端重置，未反复重试；公开8787 health=200，两处出口查询均为23.172.200.67，尚不能确认安全组是否为根因，需核对SSH来源放行或服务器SSH状态。未覆盖生产、未重启任何线上服务。
- 已恢复本地隔离预览 http://127.0.0.1:8875/stats/browser-fixture/statistics/small-world ，可直接导入YDK；页面、三份专用资产和公开卡参数接口均本轮HTTP200。预览进程只随当前电脑会话运行，无自启任务；未访问事实库或上传YDK。此前真实浏览器验收保留，本轮仅HTTP复核，不冒称新增浏览器验收。
- 证据：workflow-results/small-world-web-resume-20261104.json。后续恢复SSH后先核对原摘要及资源，保留其他聊天更新，再按原清单部署；线上加载仍未完成。

### 2026-11-04 本聊天：小世界改为网页导入YDK（候选已完成，待上线同意）
- 用户最终选择：在现有统计网页新增“小世界”工具，直接导入YDK；此前QQ两卡查询候选已被明确替代，**不得部署旧QQ命令包**（exports/small-world/manifest.json已标superseded）。没有真实QQ消息、认证操作、新自动任务或生产覆盖/重启。
- 网页路径 `/statistics/small-world`，现有导航新增入口；YDK仅在浏览器读取和计算，不上传/保存。仅分析主卡怪兽，额外/Side排除；卡名异画合并、张数展示，未知卡号标不完整；可切换起点/目标查既有中转，指定重点检索目标并推荐新中转卡，分页展开与连接详情。沿用token/owner权限，无新增POST接口。
- 算法参考KennethJAllen/ygo-small-world并保留MIT许可；五项恰好一项相同，CDB灵摆等级取低8位、未知攻守不视作相等；浏览器位集合评分与原扩展邻接矩阵平方公式逐例对照。覆盖率按不同怪兽（含同名另一张），不是起手概率；未筛禁限或校验构筑合法性。服务端只按需返回公开卡片参数，无新增常驻全库缓存、无统计事实查询；卡库读取单请求锁，不占事实计算锁。
- 源码独立副本 `.tmp-ops/small-world-web`，提交b6d7e60，基线af1632a；只改portal新路由、nav新链接和新模块/资产/测试/许可，未改已冻结网页卡图、排序、构筑/Side、命名策略。实际主仓库已被其他聊天更新至29ee5cd，本聊天保留其改动，未cherry-pick/未push；上线包按当时线上portal/nav原始快照精确叠加，与af1632a文本一致，不能直接拿后续主仓库整文件覆盖生产。
- 新增Python5项、JS7项通过；最终候选全量621项38F+19E，对照未改基线616项37F+39E，候选所有失败/错误ID都存在于基线，无新增ID；计数受既有环境依赖测试波动，不称全量通过或既有问题被修复。本次新跑，未复用缓存。py_compile、JS语法、git diff --check通过。
- 已真实浏览器验收token路径重写、直接选YDK、重复投入、额外/Side排除、目标切换、推荐详情/更多、错误YDK/未知卡号提示；390px窄屏无横溢出，console无error/warn。预览截图仅本地隔离数据，不是生产验收。临时预览8875已收尾停止。
- 服务器仅暂存 `/tmp/ygobot-small-world-web-b6d7e60`，8文件verify-deployment摘要全部一致、Python3.12语法通过；独立临时进程只读实测15162张卡/825309字节JSON，0.2681秒，进程peak RSS34736KiB（含解释器/已有模块，非服务新增常驻量）。未打开事实库，YDK不传服务器；摘要相等不代表运行加载。
- 下一步：需用户同意上线/重启ygo-web；先重新核对manifest.before、备份并保留其他聊天差异，安装8文件/chown/py_compile/verify-deployment，安全空闲时只重启ygo-web，curl及真实公开页验收。正常公开GET已有代理，无须为新工具重启collector/QQ；collector内兜底portal仍旧，待未来安全加载，不做watch activation-check或等待循环。
- 证据：`exports/small-world-web/manifest.json`、`validation.json`；`workflow-results/small-world-web-final-run.json`、`small-world-web-test-comparison.json`、`small-world-web-engine-tests.txt`、`small-world-web-staging-verification.json`、`small-world-web-staging-smoke.json`、`small-world-web-preview.jpg`、`small-world-web-mobile.jpg`。最终全量日志tests-2a87b3166962877cf7070b7fae65ed452960cb615b883dea0e616aea4a9c6774.log；基线tests-5321051a8679826ddb6be0bbee1d7f5074ca0e32ba68913ee6b5b7622b382cda.log。

### 2026-11-04 07:48–07:51 北京时间六点故障只读复核
- 主机启动时间仍为2026-11-03 23:09:37；04:00–06:40内核日志未匹配OOM/被杀/内存压力/blocked关键词，不能认定六点整机再次崩溃，也不能排除未留档的资源停顿。
- collector首条锁错误04:44:19（远程录像入库）；04:45:08 top100_loop→replace_top100→top100.replace执行DELETE FROM stat_current_top100遇到database is locked，异常传播至asyncio.gather/main，04:45:09以status=1退出。后续启动在Store→initialize_top100的INSERT OR IGNORE处遇锁退出，形成重启循环；至05:37:16最后启动。04:00–06:40窗口有297条主进程退出、285条systemd自动重启调度、12条Stopped，不能将NRestarts=285等同全部退出次数。
- 六点附近另有故障延续：06:05:19、06:36:16为OneBot未连接重复告警；8788巡检05:51:39报未监听，06:12:39恢复，06:18:49再报，06:20:55恢复；web进程该窗口无退出/重启记录，端口告警不能直接称web崩溃。QQ恢复记录仍以上述07:33–07:35操作为准。
- 锁持有者、长事务来源及QQ接口故障诱因仍未知；backup.log仅能确认11月4日备份成功，无起止时间，不能认定备份为根因。07:49附近三服务active、8787 health=200，不代表全部业务验收或数据库问题结案。本轮仅只读SSH和本地证据/交接更新，未重启、未写生产、未发QQ或操作认证。
- 证据：workflow-results/six-am-diagnosis-20261104.txt（有限窗口日志汇总、首次退出堆栈、末次启动锁堆栈、巡检及备份日志）；此前恢复证据workflow-results/onebot-diagnosis-20261104.txt。

### 2026-11-04 本轮文档待办登记：凌晨数据库锁及 collector 重启
- 用户要求详细写入待办，已在 docs/core/KNOWN_ISSUES.md 新增“P1 待办：2026-11-04 凌晨数据库锁冲突与 collector 反复重启”：明确文本次数/累计NRestarts口径、影响核查、日志与事务/备份/资源排查顺序、待验证假设、执行约束、测试及结案标准。该节为此项待办的维护位置。
- 本轮仅修改本地待办及本交接当前状态，未继续SSH、数据库操作、代码修改、部署、重启或新增自动任务；数据库根因仍未确认，QQ连接恢复不等于数据库故障解决。证据仍为 workflow-results/onebot-diagnosis-20261104.txt。

### 2026-11-04 07:35 QQ 机器人连接恢复
- 用户明确授权后 07:35:23 仅重启 ygo-qq；07:35:40 复核本次启动日志出现“NapCat 接口已连接”、机器人到3001的ESTABLISHED连接=1、QQ login=true、只读巡检 issues=[]、三服务 active、8787 health 200。
- 未发实际 QQ 指令验收回复；collector/web 未重启；凌晨数据库锁及 collector 反复重启原因仍待查。证据：workflow-results/onebot-diagnosis-20261104.txt。

### 2026-11-04 07:33–07:35 NapCat 重启后接口恢复，QQ 机器人待恢复（后续已恢复见上）
- 用户同意后仅执行 docker restart napcat；07:33:48 只读体检 issues=[]、三服务 active、8787 health 200；07:34:08 qq_probe 确认 QQ login=true。未发 QQ 测试消息或操作扫码/认证。
- ygo-qq 虽 active，但没有 TCP 连接；日志明确“连续重试约25分钟…已停止自动重连”。尚不能称机器人业务恢复，待用户同意单独重启 ygo-qq；collector/web 未重启。证据追加于 workflow-results/onebot-diagnosis-20261104.txt。

### 2026-11-04 07:31 OneBot 告警只读排查
- 三服务 active、NapCat Up 8 hours、3001/6099 回环监听、8787 health 200；但只读体检仍报 OneBot 未连接，独立 WS 探测在 connect 阶段 IncompleteReadError，尚不能判断 QQ 登录状态。available 325MB（07:31 单次快照）。
- collector NRestarts=285、最近启动 05:37:16；04:00 起日志错误词计数 database is locked=300、Traceback=297，原因未进一步确认。不能把 QQ 恢复视为整体故障解决。
- 未重启、未改生产、未发 QQ 消息或操作登录；建议用户同意后仅重启 NapCat 并复核，数据库锁/采集重启另查。证据：workflow-results/onebot-diagnosis-20261104.txt。

### 2026-11-04 本轮：QQ回复精简 + 明确授权补齐旧提速候选（29ee5cd，待安全加载）
- 用户明确要求QQ前百构筑不展示“实体张数检查通过…”及“禁限表未校验…”，禁限表不纳入本轮处理；内部实体校验和冲突Side导出保护保留。继而通过范围确认明确选择“同时补齐此前确认的提速候选”。冻结规则只按本轮新指示落实，未修改构筑/Side/排序/命名算法。
- 轻量生产核对：ygo-web/collector/qq均active；MemAvailable约285MiB/swap0，为本轮快照。web MemoryCurrent=371601408，MemoryHigh=440401920(420MiB)，MemoryMax=524288000(500MiB)，PSI some avg10=0.91。未发QQ、未操作令牌/登录、未建自动任务、未做生产整库扫描或大压测。
- 核对确实未上线：QQ统计队列/前百小缓存、同卡图片请求合并、图片/网页响应总字节预算、便宜条件先筛和候选对手下推；nginx仅gzip on，JSON/JS等类型未配置。生产service仍匹配9d62844部署摘要a748803a…，不能把旧冻结文档的性能条款当成已加载。
- 本次完成：QQ共用构筑回复移除校验摘要（所以前百、按排名、直接构筑均不再显示两段）；重型统计按队列、群聊和私聊数字选人同队列；前百30秒小缓存+单次计算；跳过一次重复全体视角计算；图片同卡去重/缓存命中不持网络长锁、原图池2；图片和网页响应各8MiB总预算；先筛时间/胜负/先后攻再取事实；单卡对手只取候选digest、仅必要时算对手系列；nginx级别1的JSON/JS/CSS压缩片段。
- 本地主仓库D:/pythons/qq-replay-bot已从af1632a合入29ee5cd，仅本次11文件，未push；其他GUI等未提交文件保留。隔离副本.tmp-ops/qq-deck-reply-20261104。构筑/Side/排序/命名、令牌和命令核心15文件与当前基线逐字节一致；保留所有9d62844返修。证据workflow-results/qq-speed-preservation-20261104.json。
- 测试：652项全量本地新跑，38F+9E；未改af1632a基线637项、37F+29E。按测试身份比较(不把ERROR转FAIL算新条目)，无新增失败/错误ID，15个新增用例通过；较少旧错误不作为本轮修复功劳，不能称全量通过。QQ虚构预览正常/冲突两情形均无校验/禁限文字，冲突推测仍不并入导出。未发送真实QQ消息。
- 暂存：/tmp/ygobot-speed-20261104-w7c2n625，7个业务Python文件py_compile通过；实际nginx站点配置副本+压缩include的nginx -t通过；项目verify-deployment对8份暂存文件全部摘要匹配，仅证明暂存文件，不证明运行加载。生产代码/配置均未覆盖、服务未重启、nginx未reload。
- 可审阅包：exports/qq-speed-29ee5cd/manifest.json、README.md、files/。已记录各线上原摘要与nginx站点原摘要；加载前须重核并先备份。测试对照workflow-results/qq-speed-tests-20261104.json；最终日志tests-6e5e5576a5951fd77b4d9451255453e73926d1ea39104918017dfa7c16ec016a.log，基线tests-97e87d0d4bf468acb211cb6d98407f3d8ab933e1239ab9a5dd10f55110552f41.log；预览qq-deck-reply-preview-20261104.json；源码/内存核对frozen-source-audit-20261104.json；暂存与校验qq-speed-stage-20261104.json、qq-speed-stage-verification-20261104.json。
- 下一步：用户后续continue已同意条件部署；SSH恢复后仅做一次安全加载检查，在录/未知则登记待加载，不轮询、不停录制。需要加载qq/web/collector并平滑加载nginx，按照AGENTS/DEPLOY先备份核摘要、chown、verify-deployment、健康/轻量与浏览器验收；内存余量不足时不强行操作。QQ群端图、8787实际分享页点击验收仍未完成。

### 2026-11-04 本聊天接续核对（仅本地文档，未操作生产）
- 已读当前交接、架构/运维/部署/功能/问题五文档，以及LOGIC_FREEZE、DECK_BUILD_SIDE、INCIDENT_2026-11-03_MEMORY和构筑部署清单/验收证据。以后续已部署的9d62844（文档af1632a）为构筑规则基线；本聊天早期9209da7/6001980/c634f9b等隔离候选不可直接覆盖后续令牌、OCG命令与构筑返修。
- 生产运行/内存/PSI数字仍是2026-11-03 23:25附近的历史快照，本轮没有SSH、实时健康探测、测试、认证、令牌操作、QQ消息、计划任务或重启。按记录接续2线上+4本机、web MemoryHigh=420M/MemoryMax=500M；不恢复旧6云端拓扑或350M设置。
- 构筑/Side/排序API已上线验收；真实QQ构筑图与8787分享入口点击级验收仍留待完成，不冒称已通过。冻结要求继续执行，不再擅自调整网页/卡图策略、构筑/Side或命名规则。
- 状态区分：9文件构筑部署清单证明对应修复已部署，不能单凭该清单推断本聊天旧的全部低资源提速候选（卡图下载去重、额外缓存字节上限、筛选下推、nginx文本压缩片段等）也已部署；这些独立变更未在本轮核验，不自行恢复部署或为补齐而解冻。
- 外部探活、告警阈值/PSI留档/通道冗余、PC worker自启均仍是建议，用户转述的询问不等于授权。安卓401诊断不新增临时令牌、不重新签发/吊销、不写诊断日志。本地仅补此接续说明。
- 接续证据：docs/incident/INCIDENT_2026-11-03_MEMORY.md、docs/core/DECK_BUILD_SIDE.md、docs/core/LOGIC_FREEZE.md、exports/deck-fix-20261103/manifest.json、workflow-results/deck-fix-production-20261103.txt、workflow-results/deck-fix-deployment-20261103.txt。

### 2026-11-03 23:26 本聊天：22:54 内存耗尽整机 fork 堵死 → 重启后改 2+4 拓扑 + ygo-web 内存上限（复盘见 `docs/incident/INCIDENT_2026-11-03_MEMORY.md`）
- 现象：22:54:14–22:58:42 journald 共 16 次 “Under memory pressure”，随后整机 **fork 堵死**：8787 `/health` 仍 200（collector 已有进程在 accept，不需要 fork）、`ygo-qq` 不再回命令，但 SSH 22 端口 TCP 能连、banner 超时，VNC tty1 `login` 输入 root 后不出 `Password:`。与 22:10 同一病灶；23:08 用户在控制台重启，23:10:02 三服务起来，23:10:28 日志出现「NapCat 接口已连接」。
- 诊断：上一轮 `journalctl -b -1 -k` **无 OOM-killer 记录**，属内存回收卡死而非被杀；2C2G 常驻约 1.3–1.55GB（web 350–450MB、NapCat/QQ 实测合计约 450–500MB、6 个 worker ~350MB、collector 80–220MB、dockerd/系统 150–250MB）。
- 变更（用户逐项确认）：
  1. `ygo-web` 加 drop-in `memory.conf`：`MemoryAccounting=yes`、`MemoryHigh=420M`、`MemoryMax=500M`（初设 350M；现场发现 web anon 已 317MB、`memory.events high=78168`、cgroup PSI avg60=51%，350M 低于工作集反而制造抖动，23:22 live 调至 420M，high 停止增长、系统 PSI avg60 由 54.9% 回落至 10.4% 并继续下降，`max/oom` 均为 0）。
  2. 观战拓扑改 **2+4**：线上只留 `ygo-cloud-watch@c4-yumao`（冰冷羽毛）、`@c4-binglengyu`（冰冷羽）；`c4-bingmo/c4-cangxue/c4-tingfengmian/c4-yunshenxu` 已 `disable --now`。本机用 `tools/watch_worker_instance.py` 每账号一份独立 data 目录跑 `pc-bingmo`（冰墨）、`pc-cangxue`（藏雪）、`pc-tingfengmian`（听风眠）、`pc-yunshenxu`（云深许），配置 `D:\pythons\qq-replay-bot\tools\worker-pc-*.json`（`.gitignore` 覆盖 `tools/worker-*.json`），进程带 `PYTHONIOENCODING=utf-8` 规避已知 GBK 队名崩溃。
  3. 23:17 核对 `/watch-api/status`：**6 个 online**（2 线上 + 4 本机），`rooms=5 claimed=5 pending=0`；本机 4 个 data 目录各自有 `session.json`+`cache`，会话未共用。本机两个 worker 已实际进房（`M#EzTi0uMP`、`M#xB7XtOvj`）。
- 残留/注意：`_workers` 仍保留 `c4-bingmo/c4-cangxue/c4-tingfengmian/c4-yunshenxu`、`pc-yumao`、`pc-binglengyu` 的离线记录（active 残留），`_active_for_ip()` 统计含离线记录；本机若再加新设备名领不到任务，重启 collector 清表（会清空任务板，须避开在录）。本机 4 个 worker **无自启**，PC 重启后要手工再起；要开机自启需用户同意后建计划任务。
- 告警复盘（重点，已写入 `docs/incident/INCIDENT_2026-11-03_MEMORY.md` §4）：**服务器卡死了，但没能在卡死前发出提醒**。① 阈值 `HEALTH_MIN_AVAILABLE_MB=150`、`hold=120s`，22:54:14 起压到 22:55 卡死只有约 45 秒，来不及；② 巡检是同机 systemd oneshot（30s 一次），22:54:44 后 systemd 无法 fork，**巡检先死**，`max_gap=90` 还会把告警状态重置；③ 唯一触发的 `QQ 可能假在线` 在 22:54:48 发信失败 `SSLEOFError`（22:00/22:10 还有 DNS `gaierror`）；④ 无外部探活/死信开关，`Under memory pressure` 与 PSI 只留在本地。**触发、执行、投递全在同一台正在窒息的机器上。**
- 余量：事故前 available 低至 150–270MB；23:23 现状 480–570MB，web 峰值 395MB、硬顶 500MB，PSI avg10 <1%。余量分级建议 400/300/200/150MB，150MB 已证明太晚。
- 收尾文档：`docs/incident/INCIDENT_2026-11-03_MEMORY.md`（时间线、fork 机理、告警为何没发、余量预算与分级、已做变更、待办建议、回滚、证据）。
- 证据：`workflow-results/incident-20261103-2310/snapshot-01.txt`、`snapshot-02-2plus4.txt`、`snapshot-03-final.txt`、`watch-status-2plus4.txt`、`memory-events.txt`、`pc-workers.txt`；本机日志 `D:\pythons\qq-replay-bot\data\logs\pc-*-worker.out.log`。

### 2026-11-03 22:44 本聊天：构筑/Side/排序文档收尾
- 新增 `docs/core/DECK_BUILD_SIDE.md`：选局、Side 推断、换边局视角、排序、实体张数校验、API 字段、边界与验证。
- 更新 `docs/core/FEATURES.md`（构筑/Side/校验/排序）、`docs/core/ARCHITECTURE.md`（代码路径、nginx/实例数校正）、`docs/core/OPERATIONS.md`（22:10 内存压力事故、VNC/重启、三服务部署记录）、`docs/core/KNOWN_ISSUES.md`（内存/已修复/测试缺口）、`docs/core/DEPLOY.md`（文件→服务映射、部署记录）、`docs/core/LOGIC_FREEZE.md`（生产已加载、禁限表未校验）。
- 主仓库文档提交 `af1632a`（`docs/core/DECK_BUILD_SIDE.md`、`docs/core/LOGIC_FREEZE.md`）；主仓库当前 HEAD 为 `af1632a`，线上代码提交仍为 `9d62844`。
- 线上未再改动；三服务 active，8787/8788 health 200，可用内存约 704MB。证据：`exports/deck-fix-20261103/`、`workflow-results/deck-fix-production-20261103.txt`、`deck-fix-deployment-20261103.txt`。

### 2026-11-03 22:41 本聊天：祈祈巧主卡/Side 重复修复 + 排序/构筑校验已上线
- 用户报告：祈祈巧（当时 #91/92）主卡 2 张「宇宙性飓风」、Side 又 2 张；手动看第 2 局应主卡 2/Side 0，第 1 局应主卡 0/Side 2。
- 生产库只读核对：17:02 第 1 局主卡 0 张宇宙性飓风、17:11 第 2 局主卡 2 张；两局同 session，但 `stat_evidence` 无 capture。旧 `statistics_population.latest_views` 缺 session/game_no 时选最新视角=第 2 局；`infer_side` 又以第 1 局为减数，把换入的 2 张同时放进 Side → 主卡 2+Side 2。旧逻辑离线复现见证据。
- 修复（`9d62844`，候选分支 `9037527`）：唯一 replay_sessions 关联作为 capture 缺失时的首局/局次回退（显式 capture 优先、冲突/显式无效不借旧关联）；latest_views 按 (session, 双方) 分组并取该场第 1 局；infer_side 以所选局主卡+额外为减数（第 2/3 局显示换边后 Side），同场只取每卡最大新增、不累加；历史仅合并首局主卡+额外完全一致的场次；Side>15 时当前场换入优先，再按 30 天衰减/对手卡组 tag，未选保留 latent、不补满；实体张数合并已验证异画身份，主卡+额外+Side 同卡>3 或分区超量时阻止推测 Side 并入导出，原始记录保留；禁限表缺版本明确标未校验；主卡/Side 怪兽→魔法→陷阱、等级/攻击/防御降序、卡号升序，额外融合→同调→超量→连接，本地卡表未知参数置后。
- 验证：`test_deck_sort` 19 项通过；生产两局离线 fixture 结果为默认第 1 局主卡 40（无 2729965）/Side 2、第 2 局主卡 2/Side 0；YDK Side 顺序与注释、构筑页浏览器截图通过。映射 321 项测试 23F+10E，33 个失败/错误 ID 全部存在于基线 618 项全量运行，**无新增失败**；`test_side_inference...` 由基线失败转为通过。
- 部署与恢复：21:58–22:10 journald 报 115 次 “Under memory pressure”，22:10:51 后无日志，SSH/HTTP 应用层无响应；实例类型 `ecs.e-c1m1.large`，未保留 OOM-killer 条目。用户 22:38 通过控制台重启后恢复。22:39 备份 `/opt/ygobot/data/config-backups/deck-fix-20261103-2239/`，安装 9 文件（含新增 `bot/deck_sort.py`）、`py_compile`、SHA256 逐文件对照，重启 `ygo-collector`/`ygo-web`/`ygo-qq`；三服务 active、8787/8788 health 200、NapCat 已重连、可用内存约 708MB。
- 生产验收：owner-cookie 调 `/statistics/api/build-detail` 实测默认第 1 局主卡 40、宇宙性飓风 0、Side 推测 2（另 2 张候选）；第 2 局主卡 2、Side 中宇宙性飓风 0；`build_validation` 与 `side_order` 已返回。未发真实 QQ 测试消息；8787 token 分享页未做浏览器点击级验收（collector 已重启加载新代码）。内存仍偏紧，继续避免整库校验/大备份校验。
- 证据补充：`workflow-results/deck-fix-production-20261103.txt`、`workflow-results/deck-fix-deployment-20261103.txt`。
- 证据：`exports/deck-fix-20261103/manifest.json`、`workflow-results/qiqiao-production-bug-20261103.txt`、`qiqiao-candidate-fix-20261103.txt`、`qiqiao-ydk-20261103.txt`、`qiqiao-production-fixture-20261103.json`、`qiqiao-build-page-20261103.png`、`workflow-results/tests-6472f9f311757dafdcd7cec91cb6857d7f155a1ec25d9f0a6b26529f3f4edf91.log`。

### 2026-11-03 21:40 本聊天：每设备观战令牌“令牌分发”已上线（用户明确同意重启）
- 需求：QQ 小群自动发每设备接口令牌，令牌绑定 worker、DB 只存 SHA-256、可过期/吊销；命令名 `令牌分发`，只对保密名单开放。
- 实现：新增 `bot/watch_tokens.py`（SQLite `watch_tokens`，`wt_`+`token_urlsafe(32)`，绑定 worker，默认 720 小时，可吊销）、`bot/watch_token_command.py`（群内/私聊自动签发；回复含服务器地址、接口令牌、客户端名称、有效期；`令牌分发 2` 第二设备；管理员私聊 `列表`/`吊销`/`吊销 QQ`）；`bot/watch_api.py` 保留旧 `remote.token` 总令牌并校验每设备 token 的 worker；`watch.py` collector 启动时接线；`bot/store.py` 建表；`bot/commands.py`/`bot/service.py`/`bot/help.py` 接入。
- 保密名单：优先 `remote.token_groups` / `remote.token_users`，未配置沿用 `statistics.allowed_groups` / `statistics.private_users`（线上当前群 `182479910`、`371158063`；私聊 3 人）；群聊不会因为管理员身份绕过群名单。
- 部署：用户同意后 21:37 停 `ygo-qq` + `ygo-collector`，安装 8 个文件、`chown ygo:ygo`、`py_compile`，21:37:52 启 collector、21:37:55 启 qq；三服务 active，8787/8788 health 200，NapCat 已重连。代码备份 `.bak-20261103-2128`；DB 备份 `data/backup/bot-before-watch-tokens-20261103-2128.sqlite3`（约 545MB）。
- 验证：生产 `legacy_status 200`（旧客户端 8 个记录、7 在线）、设备 token `status 200`、错 worker `claim 403`、对 worker `claim 204`、吊销后 `401`；测试行已删，`watch_tokens` 行数 0；命令+保密名单模拟：允许群/私聊、拒绝非名单；`journalctl -p warning` 无条目；`active_observations=0`。本地 23 项新测试 + 88 项目标测试通过；生产 Python 3.12 暂存冒烟通过。
- 事故记录：部署前我对 545MB 的 DB 备份跑了 `PRAGMA integrity_check`，在 2C2G/可用内存约 146–160MB 时造成磁盘 I/O 压力、SSH 短暂 banner 超时；检查进程已结束，服务未受影响，之后只做轻量验证。**不要再对这份 545MB 备份跑整库校验**；低内存生产机避免此类操作。
- 未做：没有发送真实 QQ 测试消息，不能称真实群端已验收；请用户在保密名单群发 `令牌分发` 确认回复。未改线上 `config.json`：`remote.public_url` 缺省走 `http://101.201.108.188:8787`，`device_token_hours` 缺省 720；如需调整再加键并重启 qq。
- 证据：`exports/watch-device-tokens-20261103/manifest.json`、`workflow-results/watch-device-tokens-tests-20261103.log`、`workflow-results/watch-device-tokens-production-20261103.txt`；生产文件 hash 见 manifest 的 `after`。提交 `1896dd3`（仅 12 个相关文件，未 push；主仓库其他 GUI 未提交改动保留）。
- 文档：新增主仓库 `D:/pythons/qq-replay-bot/docs/WATCH_DEVICE_TOKENS.md`（用户领取/保密名单/数据表/API/部署/回滚/排障），`docs/REMOTE_WATCH.md`、`docs/ANDROID_CLIENT.md`、`README.md` 已加入链接；`docs/core/ARCHITECTURE.md` 已补 `watch_tokens` 表，`docs/core/DEPLOY.md`/`docs/core/OPERATIONS.md`/`docs/core/FEATURES.md`/`docs/core/KNOWN_ISSUES.md` 已补文件映射、运维、命令与 2C2G/磁盘红线；文档提交 `86423b7` + `780bb9d`（仅文档/README/配置模板，未部署）。

### 2026-11-03 21:15 本聊天：pc-b 已停止，开机自启已禁用
- 用户看到 pc-b 3/6，要求停掉且不再开机自启。核查发现 20:59 登录后计划任务 `YgoPcWatchWorker` 按 30 秒延迟启动了 `py -3 -u tools\watch_worker.py --config tools\worker.json`（cwd `D:\pythons\qq-replay-bot`），Python PID **28088**，客户端 pc-b、capacity=6；`data/logs/worker-autostart-20261103-205918.log` 显示 20:59–21:09 认领/进入至少 6 间房（M#6UMGItj1、M#KdXPmgBg、M#u2RfWqek、M#P6O4BKhY、M#Qk3bwIIY、M#FAmApQEZ）。其中两间因控制台 GBK 编码无法输出含 ZWJ 的玩家名抛 `UnicodeEncodeError`，任务直接 failed、上传 0；其余也未见回传（noreplay）。属既有缺陷，本轮**未修**。
- 处理（用户明确授权停止）：先禁用任务（任务 XML `<Settings><Enabled>false</Enabled>`，`Get-ScheduledTask` State=Disabled、Settings.Enabled=False），再 `taskkill /F /PID 28088`；启动包装 powershell 已退出、日志句柄释放，全机重新枚举无 watch_worker 进程。未改 `worker.json`/源码，未重启线上，未发 QQ，未动认证。
- 复核：`/watch-api/status` 21:12 起 pc-b `online=false`；4 个旧认领房间按 120 秒租约保留，21:15:36 复核已清空（claimed=7、rooms 无 pc-b）。其余 6 个 `c4-*` 账号与 android-cold 保持在线；本轮未操作服务器。无源码改动，未跑业务测试（本机运维配置）。
- 已知残留（未处理）：服务端 `_workers` 仍保留 pc-b 离线记录（active=4/cap=6，不参与派发）；`_active_for_ip()` 统计包含离线 worker，若以后从同一出口 IP（39.170.111.11，另有 pc-cap2 旧记录 active=2）以**新设备名**接入，per-IP 计数可能被旧记录占满而领不到任务，需重启 collector 或复用同名 worker 触发心跳重置（本轮未重启）。
- 自启面：Startup 文件夹、HKCU Run 均无观战项；唯一入口即该计划任务，现已禁用。恢复方法：`Enable-ScheduledTask -TaskName YgoPcWatchWorker`（或任务计划程序启用），再手动跑 `tools/start_pc_worker.ps1`。
- 安全：本轮为读取 status 在服务器上 `grep` 配置，`remote.token` 被回显到会话（未落盘）；加上此前萌卡密码回显，仍需按 09:10 待办轮换 token/密码（会让全部 worker 掉线，需用户决定）。
- 证据：`workflow-results/pc-b-stop-20261103/status-after-stop.json`、上述日志、`C:\Windows\System32\Tasks\YgoPcWatchWorker`；服务器 status 只读查询。

### 2026-11-03 本聊天：小世界计算器 GitHub 来源核查（只读）
- 已通过 GitHub 公开仓库及 README 核实 gabrielnetz/SmallWorldSimulator（Python、MIT，小世界卡片模拟器）和 KennethJAllen/ygo-small-world（YDK 主卡组分析、中转卡推荐、连接图、Streamlit 页面）。仅来源核查，未安装/运行或实施功能，未操作生产、QQ、认证或自动任务。
- 证据来源：https://github.com/gabrielnetz/SmallWorldSimulator 、https://github.com/KennethJAllen/ygo-small-world/blob/main/README.md ；后者 README 提供在线入口 https://smallworld.streamlit.app/ ，本轮未验证网页可用性与计算正确性。

### 2026-11-03 20:23 本聊天：OCG饼图已上线QQ（用户明确同意重启）
- 唯一命令 `OCG饼图`，OCG大小写通用，群固定格式可免@、私聊可用；帮助已补充。读取Road of the King首页最新OCG Metagame Report，仅取Pie饼图，不抓示例构筑/封面，不接Link/AI对战或禁卡表功能。
- 按需获取，6小时内读缓存、到期查询时检查首页；同一文章不重复下载图片。失败保留旧图并标明旧缓存，5分钟失败退避，进程内单次取源锁；无新增自动任务。缓存为公开外部内容 `data/cache/ocg-pie.json`，不写统计事实。
- 已在服务器暂存区真实取图：10月30日报告（覆盖10月10–26日33场赛事185份上位构筑），JPEG93145字节/640×480，首次完整抓取28.96秒。上线后生产模块+缓存模拟命令验收0.074秒，4种大小写通过；没有发送真实QQ测试消息，不能称真实群端出图已验收。
- 用户明确批准后，确认QQ最后命令已超过488秒、heartbeat pending/dispatching/queued均0；核对原摘要并先备份 `/opt/ygobot/data/config-backups/ocg-pie-20261103-202253`，4文件安装、chown ygo、py_compile、verify-deployment全部一致。20:22:53仅重启ygo-qq，PID65607→72522，NapCat重连；collector始终60791，web/collector未重启、未触发watch加载，8787/8788 health均200。collector内旧service未加载本命令，但QQ事件仅由QQ进程处理，无需为此重启录制。
- 新增7项测试通过；相关60项8失败7错误与未改HEAD同组53项的失败ID完全一致，无新增失败，不称全量通过。映射已维护tools/project_workflow.py。候选独立提交420d126，已合入实际主仓库D:/pythons/qq-replay-bot为d685847，仅5个相关文件；其他聊天GUI改动保留，未push。生产service以线上快照精确叠加5行，保留其与本地HEAD既有差异。
- 证据：`exports/ocg-pie/manifest.json`、`deployment.json`、`validation.json`、`production-validation.json`、`test-comparison.json`；测试日志 `workflow-results/tests-26f79b5baa9bb6cbe6dee81d1738ae75f7511cf426a1320f668710ad1c61d64e.log` 与基线 `tests-962c2b3296dd8394efc612a8f525ec9608916e2527beb431925611c90438f95b.log`。后续仅需用户实际发命令确认群内收到图片。

### 2026-11-03 本聊天：外部OCG饼图来源核查（只读）
- 已定位用户提供Galatea插件rotk_manager.py：取Road of the King首页环境报告及正文原图，非自行统计绘制。现有服务器首页/报告/饼图均HTTP200，原图93145字节约6.62秒；可直接获取，无需安装整个插件。未实施功能、未写生产/重启/发QQ/认证。证据：workflow-results/rotk-source-check-20261103.md。

### 2026-11-03 20:00 本聊天：503已上线、2C2G速度核查完成
- 用户明确说“重启罢”后，已备份并核对摘要应用两个503文件，仅19:56:01重启ygo-web（PID68128）；collector仍60791/19:23:15，未重启观战客户端/QQ。备份`/opt/ygobot/data/config-backups/query503-20261103-195601`；verify-deployment一致、公开JS加载新版fetchReport、启动预热时返回新版query_busy JSON，随后公开单卡查询200（13.139秒/2125字节），curl 8788/8787 health均200。collector内存兜底portal仍旧，待后续安全加载；正常公开请求代理新web。未push本地513877a。
- 速度核查只读，未实施新增优化：19:54可用238MiB/swap0，web cgroup约264MiB；当前数据库约538MiB、WAL约477MiB。JS未gzip且no-store，实测28.7KB可用gzip1压到10.6KB。前百未过期范围facts全部278575行，灰流丽原号仅3596行（最终文件/排除/异画过滤前上界）。优先目标卡SQL下推与请求内去重复，能同时省时间和内存；现有缩略图/lazy不重复预热，不加Redis/并发/大索引。未对满载服务器压测或做checkpoint/清理。
- 详细优先级、空间代价和正确性边界：`workflow-results/performance-audit-20261103.md`；线上实测：`performance-audit-20261103-live.txt`、`query503-production-validation.txt`、`query503-production-query.txt`。只补充本入口当前状态，保留其他聊天候选和记录。

### 2026-11-03 19:59 2核2GB低资源提速审计（本聊天，只读）
- 用户要求先检查网络/筛选/卡图提速，强调2核2GB不能靠大缓存。实测available218MiB；未改生产/未重启/未写DB/未发QQ/未建自动任务。
- 结论：公网HTML已gzip，但JSON/JS未压缩；排名JSON71KB→gzip1 13KB（测试CPU1.45ms），构筑JSON205KB→21KB。优先补nginx文本压缩、卡图下载短锁+同卡去重、便宜筛选先行。前百95条小结果对象约70KB可保留；不扩全历史缓存或线程。
- 已查实代码：card_image_payload持全局锁下载，picture缺图先排后台后同步再下可重复；录像筛选先读事实再筛时间，6614条候选中最近1小时仅35、24小时744；card_statistics对手上下文仍全表17148视角。筛选优化必须保留同场首局/相邻局、负条件与分母/诊断语义。
- 报告与证据：workflow-results/low-resource-speed-review-20261103.md、low-resource-network-audit.json、low-resource-build-profile.json、low-resource-cdn-audit.json、low-resource-cache-filter-audit.json。普通卡缩略2.4KB/原图60KB，本次服务器延迟缩略没有更快，不夸称用户端提速。
- 这些是待实施建议；原9209da7、其他聊天503修复均未因此获上线授权。用户追加构筑图按YGO内部比较器排序，正在核对参考代码。

### 2026-11-03 19:50 卡片查询503修复已备妥，待批准上线（本聊天）
- 修复：有效缓存先读、不抢计算锁；冷查询与其他计算的等待1秒→8秒；超时返回JSON query_busy/retry_after=3。同条件并发继续复用结果，不回用过期缓存；缓存TTL从计算完成算起。轻量卡名/卡信息不再被大统计锁阻塞。
- 卡片统计前端：对429/502/503/504最多自动重试3次，间隔1–10秒并读取Retry-After/JSON提示；显示等待次数，重置/新查询取消旧请求及等待；保留JSON/纯文本具体错误，清理旧错误面板；空结果不启用CSV导出。
- 已将修复叠加到当时主分支62ad3ed，保留其他聊天对portal的组合配置缓存、删除预取、停用旧人工命名修改。独立副本提交4e45e4e，实际D:/pythons/qq-replay-bot已cherry-pick为513877a（只含2业务文件+2测试文件）；其他未提交GUI文件保留。本轮未push。
- 验证：缓存并发6项、JS重试4项通过；真实浏览器使用本地虚构fixture，确认繁忙提示→自动成功、等待时重置取消。全量修复版585项：39失败/18错误；当前原版582项同样39失败/18错误，失败条目完全一致，无新增失败；不得称全量通过。未复用缓存。最终语法检查通过；测试映射有两个已不存在模块，故显式--full执行。
- 部署包exports/query503-4e45e4e/manifest.json；服务器仅暂存/tmp/ygobot-query503-4e45e4e，py_compile和verify-deployment摘要匹配，不代表运行加载。线上portal仍ea29c786dd3aaaabf1a477b189045c4693e1651d11be66fb82f742dc97e30254、前端仍13e30a27ec9d7ba2a8a652211f6b010a967dea0b291d7fc7fe9693a5aba7ec3f；尚未覆盖生产代码或重启。上线前重核原摘要、备份/chown，需用户同意重启ygo-web；正常公开请求代理至web。collector的进程内兜底portal也引用该模块，若需同步加载按DEPLOY映射另在安全空闲时重启，勿中断录制或擅自重启。
- 证据：workflow-results/query503-final-run.json、query503-current-baseline-run.json；tests-68e5bd5a9caef92439a019600b121ab3e0603b0d4f29efbb9599f247bd90c09e.log（修复版）、tests-69c944aa917244150bd414c0e0a1e530c14ac1cd7cd6b86aa50d70369f153ee0.log（原版）、query503-js-tests.log、query503-staging-verification.txt。临时本地8876服务已不再监听；未操作QQ/认证。保留其他聊天状态。

### 2026-11-03 19:53 最新首局构筑、QQ排队及查询提速（本聊天，候选待上线确认）
- 用户重新提出构筑错误/命令抢运行/网页与卡图速度要求，并提供 DeepSeek 恢复说明；本轮只读检查线上，**未覆盖生产文件、未重启、未发QQ消息、未写数据库、未做认证操作**。
- 已核实 #21 我想吃火锅最新三局 `stat_evidence` 无 capture，但 `replay_sessions` 已记录同场 1/2/3；原 `statistics_population` 不读这处关联，误选第3局。候选将唯一既有场次关联补入共享 metadata，显式 capture 优先，冲突/显式无效不借旧关联；按双方玩家隔离复用 session。
- 生产库只读、独立进程内存加载候选：默认选中 `5f65da29…` / build `83a0bbae…` 的第1局，**48主卡+15额外逐卡一致**。不修改历史卡表与到期时间。
- 候选 QQ：重型构筑/前百统计共享异步队列（数字选人也入队），不再用40秒取消等待后遗留仍在跑的线程；30秒前百内存缓存+单次计算，榜单/命名版本/有效对局/排除变化失效；构筑图缓存增加场次与排除等失效因素；移除 run 内局部 import threading。
- 提速：JSON1 一次取小 capture 对象，避免反复取字段/解析大 payload；前百查询删除一次重复全体 metadata 计算。两次同库只读对比约15.51→2.15秒、18.64→3.15秒，覆盖均95人。单玩家候选构筑查询1.14秒；已有缩略图拼图0.76秒、缺图0、PNG241755字节。**外部CDN首次下载未改，不宣称全面卡图提速。**
- 源码位于当前工作区 `.tmp-ops/build-command-fix`（从实际 D:/pythons/qq-replay-bot HEAD 62ad3ed 克隆的独立 git 副本，原仓库其他聊天改动保留）。相关4个bot文件+tests/test_uploaded_match_queue.py；尚未推送/部署。
- 本次新跑220项：新增7项通过；20失败+10错误与未修改HEAD同批测试的失败ID完全一致，不能称全量通过。py_compile、git diff --check通过；无网页前端改动，未做上线浏览器验收。
- 证据：`workflow-results/build-queue-fix-review.json`、`build-queue-candidate-live.json`、`build-queue-card-render.json`；最终测试 `tests-d383c6b0b85724d8047b3a3aa2429558e44d5a7d9ad772e1ffdaeacc30215a85.log`；基线 `tests-5fd7f41a77605e512fbfec2fa497e0d34d50c45da9e89c67789734089b4147c2.log`。
- 下一步：按AGENTS/DEPLOY要求取得本轮线上重启同意后，再备份/核对生产摘要、scp/chown/py_compile、verify-deployment；只安排web/qq加载，避开在录与在途群查询。共享模块collector仍需后续安全加载，不因文件摘要一致就宣称所有进程已加载。

### 2026-11-03 19:45 前百构筑变慢 + 一次 ygo-qq 崩溃复盘（本聊天，已按用户要求暂停）
- 触发：19:20:43 群内「前百构筑 转生炎兽」只回了“正在匹配…”，没有结果；19:20:55「雷盟」17 秒后只出列表。
- 无结果原因：19:20:46 我为部署查卡源顺序重启了 `ygo-qq`，打断了正在执行的任务。转生炎兽当前库单命中 `#61 半缘修道半缘君`，本该直接出图；雷盟命中 2 人，按设计先出列表，需回数字选人。
- 慢的原因：`前百构筑` 每条命令都重算 100 人最新有效视角 `deck_naming.latest_views`，实测 **17–45 秒**，随录制负载波动，不是死锁。
- 已上线（提交 `62ad3ed`，已 push）：`statistics_match_identity._read_capture_metadata` 改用 SQLite JSON1 只取 `capture` 的 game_no/session_id/captured_from_start（原来 Python 解析 5499 条大 payload，同函数 39s→19s，三个玩家输出逐字段一致）；`statistics_deck_naming._latest_views` 调 `eligible_views(..., annotate_series=False)`（series 该路径不用）。19:41 重启过 `ygo-web`。
- 事故：19:41 同时部署了 `service.py` 的“前百视角预热缓存”版；`run()` 内原有 `import threading` 使 `threading` 变成局部变量，新加的 `threading.Thread(...)` 触发 `UnboundLocalError`，`ygo-qq` 重启循环约 1 分钟。
- 恢复：19:42 用 `git show e34dd50:bot/service.py` 覆盖线上并重启，`active`、NapCat 已重连；**线上 `service.py` 现等于 `e34dd50`**，本地也已 `git checkout` 回该版本；误建的 `.bak-20261103-1947`（坏版本副本）已删。
- 未完成：预热缓存未上线。继续做的话：先删掉 `run()` 里的 `import threading`（模块顶部已有）再重启；设计是启动后台线程算一次 + 300 秒缓存 + 榜单/分类版本失效（被回退的方法名：`_top100_stamp` / `_compute_top100_views` / `_top100_latest_views` / `_warm_top100_views`）。
- 当前（19:45）：三服务 active，8788 `/health` 200；前百构筑仍是每条 20–40 秒。
- 证据：`journalctl -u ygo-qq`（19:41–19:42）、`/opt/ygobot/data/logs/bot.log`、提交 `e34dd50` / `9ff8711` / `62ad3ed`。

### 2026-11-03 19:20 云端观战扩到 6 个账号（systemd 实例化，本聊天）
- 目标：观战全部搬到服务器，一个账号一间房；本地 PC 客户端可以停。
- 现状盘点：`ygo-cloud-watch.service`（name=cloud、账号冰冷羽毛、capacity=6）早已 failed（15:49 被 SIGKILL）却仍 enabled，开机就会和 c4-yumao 抢同一账号；实际在跑的是 root 用 `runuser -u ygo -- nohup python3 -u tools/test_worker_launcher.py c4-bingmo|c4-yumao --config ...` 起的两个进程（非 systemd，重启即丢）。
- 变更：新增 `tools/worker-test-c4-tingfengmian.json`、`-cangxue.json`、`-yunshenxu.json`、`-binglengyu.json`（600 ygo:ygo，账号分别为听风眠/藏雪/云深许/冰冷羽，capacity=1，work_dir 在 `data/test-watch/c4/<name>`）；新增实例化 unit `/etc/systemd/system/ygo-cloud-watch@.service`（`ExecStart=... test_worker_launcher.py %i --config .../worker-test-%i.json`，Restart=always），已 `enable --now` 4 个实例；`systemctl disable ygo-cloud-watch.service` 避免与 c4-yumao 同账号重复启动。
- 账号核对：`watch.sign_in` 逐个验证四组凭据均 OK（听风眠→听风眠、藏雪→藏雪、云深许→云深许、冰冷羽→冰冷羽）；**冰冷羽毛**（4 字）本来就是 c4-yumao，**冰冷羽**（3 字，原本地 pc-b 用的）是另一个账号，已作为第 6 个加入。未在任何输出/日志里写密码。
- 迁移完成（19:20）：`c4-bingmo`/`c4-yumao` 的 root nohup 进程已 kill，改由 `ygo-cloud-watch@` 启动；**6 个实例全部 active + enabled**（`multi-user.target.wants` 里 6 个符号链接，`Restart=always`、`User=ygo`），重启机器会自动回来。
- 并发上限（19:22–19:23）：先按用户要求把 `remote.multi_ip_max` 6→**8**，collector 重启后 `ip_cap=8`；用户随即改口“就 6，怕被封”，又改回 **6** 并再次重启（19:23:15），日志确认 `单 IP 上限 7、多 IP 上限 6`、`ip_cap=6`。备份：`data/config-backups/config-before-ipcap8-20261103-192200.json`、`config-before-ipcap6-20261103-192314.json`（均 600）。两次重启前后 `replays` 10059→10059，未见丢录像；重启瞬间两个 worker 各有一次 `认领失败：Remote end closed connection`，随后自动恢复。
- 当前（19:24）：6 个 c4-* 全部 online、各 active=1；`claimed=0/pending=0` 是重启后任务板清空的正常过渡；available ≈481MiB（6 worker + 现有服务），swap 未用。
- pc-cap2 本机核查（19:24）：本机可见 57 个进程，**无 python/pythonw**；15 秒内 5 次采样没有到 `101.201.108.188:8787/8789` 的连接；启动文件夹、HKCU Run、计划任务均无观战项；`D:\pythons`、`Downloads` 下没有含 `pc-cap2` 的配置。本机出口 IP 为 39.170.111.3/.12，pc-cap2 报的是 39.170.111.11。结论：**不是这台 Windows 会话在跑**；`WSLService` 在运行但沙箱禁止 `wsl.exe`，WSL 内是否跑过未核实。服务器侧 pc-cap2 仍 online（active=2、cap=1）。
- 未做：没有在服务器侧踢掉 pc-cap2（没有踢人 API；轮换 token 会影响全部客户端，不可取）；pc-cap2 的账号仍未知。
- 证据：`systemctl list-units 'ygo-cloud-watch@*'`、`journalctl -u ygo-cloud-watch@c4-*`、`/watch-api/status`（19:17）、`free -m`；本地 `.tmp-ops/probe*.sh`、`setup_new_accounts.py`、`add_pc_account.py`（脚本不含明文密码，两端暂存 JSON 均已删除）。

### 2026-11-03 19:20 构筑页查询提速 + QQ 构筑图改用缩略图（本聊天）
- 现象：网页构筑页 3–10s；QQ 构筑图慢，且偶发卡图占位。
- 定位（生产实测，只读）：`stat_build_cards` 全表 467,489 行扫描 **3.46s**；`card_series.annotate` 又全表扫一遍（profile 8.1s/9.9s）；QQ 拼图下载 ~90KB 原图，47 张 `wait_for(12s)` 只完成 44 张；先行卡源 super-pre 实测 **~11KB/s**（152KB 要 14.2s、261KB 要 24.2s）；缺图成品被 `_deck_cache` 缓存 1 小时，所以缺图会粘住。
- 改动（提交 `e34dd50`）：① `statistics_build_detail.py` 4 处全表扫描改为按 build/digest `IN (…)`；② `card_series.annotate` 同样下推，按 500 一批避开 SQLite 参数上限；③ 去掉网页端 `prefetch`（每次看构筑白下 48 张原图≈4MB）；④ 新增 `thumb_picture`/`wait_for_thumbs`，QQ 拼图用 `!thumb2`（82×120 WebP，3.5KB）存 `data/card-thumbs/`，本地已有原图则离线缩，不联网；⑤ 缺图不写 1 小时缓存；⑥ `_IMAGE_BYTES` 上限 32 张。
- 验证：`build-detail` 灵sama/亚翁/帕梅拉 4.89/4.46/2.74s → **1.53/1.22/0.85s**，输出逐字段一致；线上重启后 **0.28s / 0.38s**（页面 0.0025s）；47 张缩略图 `wait_for_thumbs` **0.97s、47/47、388KB**（属主 ygo）；209 项测试失败集与 HEAD 基线完全一致，新增 `tests/test_card_thumbs.py` 4 项通过。
- 部署：7 文件 scp + `py_compile`，**19:15 重启 `ygo-web`、`ygo-qq`**（用户已授权，重启前 `active_observations=0`）；`/health` 200、NapCat 已重连。备份 `.bak-20261103-1919`（因先 scp 后补备份，按 git `30475e2` 重建，内容为改动前版本）。
- 19:20 一次性预热（用户同意）：44 个 `101307xxx` 先行卡原图下完（2m6s，44/44）并生成缩略图；按“有缩略图就删原图”先删这 44 张（7.6MB），再把 626 张已有缩略图的原图全部删除（54.5MB）：`ygopro/pics` 56MB→20KB、`data/card-thumbs` **5.4MB**；清理后 `wait_for_thumbs` 0.01s、渲染 0.65s、**missing=0**。
- 查卡源顺序改为 momobako→super-pre（提交 `9ff8711`，已部署重启 `ygo-qq`）：普通卡 `card_image_payload` **0.33s**；先行卡首次仍要约 17s（super-pre ~11KB/s），成功后缓存在 `data/card-images`。`picture()` 会在查卡时按需回填 `ygopro/pics`（每张 ~90KB），该目录会再长出少量文件，属正常。
- 提交：`e34dd50`、`9ff8711` 均已 push。
- 证据：`workflow-results/tests-f45fe8d6ebd2cb489c96fa6028b54808143919658d7a3f98f1696991bcc52927.log`。

### 2026-11-03 19:25 新增：watch_worker 管理台（本机多账号 GUI，本聊天）
- 需求：本机跑、服务器不动；不再纠结并发，要**便捷 + 一台机多个萌卡账号**。结论：不复制 `watch.py`，在 `tools/watch_worker.py` 外面加管理台；**一账号 = 一进程 = 一份独立 watch data**，`watch_worker.py` / `watch.py` 零改动。
- 新增（**未提交**）：`tools/watch_worker_gui.py`（Tkinter/标准库；账号表格、逐账号日志、服务器 `active/capacity`、单账号/全部启停、测试连接、DPAPI 存令牌密码）、`tools/watch_worker_instance.py`（先 `watch.configure_paths()` 再进 `watch_worker.main()`）、`tests/test_watch_worker_gui.py`、`docs/WATCH_WORKER_GUI.md`；仓库根 `打开观战管理台.cmd`。
- 为什么必须“一进程一 data 目录”：`watch.refresh_secret()` 会读共享的 `data/session.json`，`username` 与当前账号不符就删会话重登；多账号共用一个 data 会互相顶掉、反复登录，甚至拿错 `u16Secret`（表现为进房“主机密码不正确”）。
- 验证：仓库布局下 **12 项单测全过**（`PYTHONPYCACHEPREFIX` 指向工作区，避免往 D 盘写 pyc）；`tools/watch_worker_gui.py --smoke-test` → `SMOKE_OK`；`watch_worker_instance.py --repo ... --data-dir ...` 在假服务器下确认只生成独立 `cache/`、server ping 失败即退出（**未触发萌卡登录**）。
- 未做：未用真实账号登录/领任务/上传；未改服务端与 `watch_worker.py`；未提交 git；未建开机启动（可把 `打开观战管理台.cmd` 放进 `shell:startup`，要建计划任务需用户同意）。
- 相对 MoeCardWatch：协议始终跟仓库走、多账号不受“capacity=账号数”硬绑；但缺托盘、本地录像留存和单实例互斥。MoeCardWatch 副本仍在 `clients/MoeCardWatch`（未删）。
- 证据：`D:\pythons\qq-replay-bot\tools\watch_worker_gui.py`、`tools\watch_worker_instance.py`、`tests\test_watch_worker_gui.py`、`docs\WATCH_WORKER_GUI.md`、工作区 `.tmp-test\gui-repo-tests.log`。

### 2026-11-03 18:45 旧人工命名下线 + “组合命名卡住”修复（本聊天）
- **现象**：饼图/玩家页/卡组命名页又出现旧人工名（幕帘猫、列车ftk…），饼图 74/100 未识别，卡组命名页只有部分名字。
- **根因 1（为什么自动命名停住）**：15:33 改配置（恢复 88570004）后配置哈希变化，1476 个构筑全部变成“待重算”；collector 原有 `pending>400` 的“待初始化”保护会**直接跳过**自动重算，`data/logs/bot.log` 每 ~75 秒一条“组合命名待初始化 1476 个构筑”，16:42 重启后持续到 18:04。玩家页/饼图选的是每场 game1 主卡组构筑，恰好都没名字，于是回退到旧人工名库的相似度标签。
- **根因 2**：玩家页（`statistics_dashboard.population`）、卡组命名列表（`_apply_similar_names`）、构筑详情、玩家统计仍用 `stat_manual_decks` 的相似度标签覆盖组合名（只跳过 `manual`，没跳过 `auto_series`）。
- **处理**：① 执行 `bot.series_naming --scope latest --apply`（309 个；随后 collector 自动补 255 个，有名构筑 2560）；② 按用户要求**旧人工命名整体下线**：`--reset-manual --apply` 清空 `stat_manual_decks`、清除 manual 构筑；删除 4 处相似度覆盖；`POST /statistics/api/deck-naming` 返回 410；卡组命名页移除“保存命名”输入/按钮（按钮改“查看构筑”，弹窗只读）；③ collector 保护阈值 400→**5000**，常规改配置不再卡死（超大初始化仍需手动）。
- **验证**：`/statistics/api/roster` 的 `deck_distribution` 57 项、未识别 **74→1**；名字为组合名（米底乌斯无垢大艺术狱神耀圣 9、幕帘味美喵 5…）；命名页无“保存命名”、101 个“查看构筑”；人工命名 POST 返回 410；61 项测试 59 过，2 项为改动前既有失败（`test_statistics_portal` 的 build scope、`test_player_statistics` 的 post_side）。
- **部署**：7 文件 scp + `py_compile` 后 18:40 重启 `ygo-web`、`ygo-collector`（用户已授权）。**注意：本批 `.bak-20261103-1845` 备份因命令转义失败未生成**，回滚请用 git `4d8eace` 版本。
- 提交：`02e549b` 已 push。
- **官方标签归一（后续，已上线）**：`build_registry` 现在先 `normalize_tag` 再建组，`水晶机巧|非「机巧」` → `水晶机巧`；重算 latest 31 个 + 定向 6 个旧构筑，`stat_builds` 里带 `|` 的名字 28→0；组列表只剩“水晶机巧”，饼图直查 100 人 **0 未识别**、4 人水晶机巧。部署 `series_naming.py`（备份 `.bak-20261103-1900`）+ 重启 collector/web；测试 `test_series_naming` 25 项通过；提交 `30475e2` 已 push。注意 roster 有 300 秒缓存，重启后最多 5 分钟 API 仍是旧名，属正常。

### 2026-11-03 18:55 评估：独立桌面观战客户端 MoeCardWatch（本聊天，仅本地）
- 来源：`C:\Users\12783\Downloads\qq-replay-bot-usertools`（用户下载的独立 Windows 客户端，不属于本仓库）。`watch.py`、`reference_decks.json` 与 `D:\pythons\qq-replay-bot` 对应文件规范化（去 CRLF）后 SHA256 **一致**；`retention_policy.py`、`bot/join_throttle.py` 原始哈希一致。NOTICE 声明 `watch.py` 原样复制、`tools/watch_worker.py` 被改写为 `app/client.py`、`app/` 其余新增。
- 定位：`tools/watch_worker.py` 的 Tkinter GUI 重写，把并发口径改成**一个萌卡账号只进一间房**（capacity=账号数，最多 6），与 15:40 单间对照的结论方向一致。相对现有 `pc-b`（1 账号 capacity=6）：多账号调度/账号绑定可见、日志分级脱敏、DPAPI、本地留存录像、上传重试、单实例、30 分钟重复房间保护更完善；但没有 Windows 自启/托盘，关窗即停，且并发受账号数硬约束（仅 1 个账号时只剩 1 间）。
- 本地副本（源码运行，未打包）：`C:\Users\12783\Documents\ChatGPT\qq机器人\clients\MoeCardWatch`；入口 `py -3 main.py` 或 `启动观战助手.cmd`（已确认 `py -3`=3.14.5、tk 8.6）。
- 验证：16 项单测通过（DSH 沙箱下 `tempfile.mkdtemp` 的 0o700 DACL 会被拒，用 `.tmp-test/run_mcw_tests.py` 规避，非代码问题）；`py -3 main.py --smoke-test` → `SMOKE_OK`；只读 `GET /watch-api/status` → 200（pending=0、claimed=3、ip_cap=6，`39.170.111.11` 占 2/6；**pc-b 当前不在 worker 列表**，云端 c4-bingmo/c4-yumao 各 1、pc-cap2 2、android-1 离线）。
- 已知缺陷（未改源码）：`assets/preview.png` 缺失 → `build.ps1` 会停在 `Copy-Item`（exe 已生成但脚本中断）、README 预览图 404；`APP_VERSION=1.0.0` 与 `version_info.txt` 1.1.0 不一致；本机未装 PyInstaller；目录不是 git 仓库，`watch.py` 靠手工同步，上游协议改动后会漂移。
- 未做：未点“开始观战”、未领任务/上传、未改线上与 `pc-b` 配置、未打包 exe、未建计划任务/自启。
- 安全：本轮用 PowerShell 读 `D:\pythons\qq-replay-bot\tools\worker.json` 时因编码解析失败把内容回显到会话（含 remote token 与该萌卡密码），建议按 09:10 待办一起轮换。
- 证据：`clients/MoeCardWatch`（副本与两个启动 cmd）、`.tmp-test/mcw-tests-clean.log`、`.tmp-test/run_mcw_tests.py`、`.tmp-test/check_watch_status.py`。

### 2026-11-03 16:47 设备页：按房间显示观战分配与“是否传回录像”（本聊天）
- 页面：`http://127.0.0.1:18788/statistics/devices`（本机 SSH 隧道到云端 `127.0.0.1:8788`）。
- 新增 **观战中的房间**：每台设备的每个并发任务单独一行，显示设备、房间/玩家、已回传数量、最近回传、已观战时长、状态（观战中/已有回传）。设备卡片里也按并发任务分别列出各房间。
- 新增 **最近结束的房间**：房间从并发列表消失且服务端没有收到该房间录像时，判定并显示 **“未能传回录像”**；有回传则显示“已回传 N 个”。这是按用户口径做的**服务端推断**，不要求客户端上报局数，也不显示第几局。
- 数据来源：collector 任务板里已认领 job 的 `room/title/players/claimed_at`；上传接口对 job 的 `uploaded/last_upload_at` 计数；`data/watch-receipts.json` 用于房间刚消失时的补判。**未改 `watch.py` / `tools/watch_worker.py`，客户端仍只负责接收和发送。**
- 部署：备份 `/opt/ygobot/bot/*.bak-20261103-1647`；scp 4 文件；服务器 `py_compile` 通过；16:43 重启 `ygo-collector`、`ygo-web`；8787/8788 `/health` 200。提交 `4d8eace`（已 push）。
- 测试：`tests.test_watch_jobs` + `tests.test_device_dashboard` 共 28 项通过；mock 页面浏览器截图 `page-live-rooms-20261103/rooms-desktop2.png`（1440px，含 5 间观战中 + 2 间最近结束，其中 1 间“未能传回录像”）。
- 线上实测（16:45）：`/statistics/api/devices` 返回 `rooms=3`（c4-bingmo/c4-yumao/pc-cap2 各一间）、`ended=1`（c4-yumao `M#iKcCmEMB`，`已回传 2 个`）。
- 注意：重启 collector 会清空任务板，重启前已在录的旧 job 不会出现在新页面；当前 c4 云端双账号和 `pc-cap2` 已在 16:43–16:44 重新起新任务。旧 `pc-b`（PID 52480）已于 16:42 停止。

### 2026-11-03 16:00 设备页完善 + 卡组命名两个缓存/同名卡问题（本聊天）
- **设备与观战页**（`/statistics/devices`）：新增“最近入库”KPI（距今多久、近 1/6/24 小时场次）、近 24 小时入库柱状图、>30 分钟无新入库且仍在进房时的黄色告警、表格相对时间、上传计数和刷新间隔。API 仍只读有界：`replays` 主键尾部最多 4000 行。部署 `bot/device_dashboard.py`、`bot/statistics_devices.html`（备份 `.bak-20261103-1440`），14:40 重启 `ygo-web`；无头 Edge 线上验收截图 `.tmp-ops/devices-preview/devices-live.png`，API 约 14.7KB/0.2s。
- **观战是否成功**：进房成功、多房间账号的录像未回传。14:41 `/watch-api/status` cloud 6/6、pc-b 5/6；14:26–14:31 持续派发并“已进入观战”。10:13–15:39 期间 `replays` 一直停在 `saved_at=2026-11-03 10:12:49`，日志 `noreplay` 531、`failed` 46、`saved` 4，`data/replays` 无新文件，`stats.uploaded=0`；页面此时显示的最新录像就是 10:04 录制/10:12 入库（用户记作“12 点”）。
- **15:40 单间对照（自然发生）**：新接入的第三台客户端 `pc-desktop-jdgqqcg-8014`（IP 112.224.7.246，capacity=1）15:40:14 上传 2 个小局，15:40:40 上报 `saved`，`replays` 9948→**9950**（9998/9999，宇佐见梅莉，15:36 录制/15:40 入库）；同一时段 cloud/pc-b（各 6 间）仍是 `noreplay`。这基本证实“同账号多房间观战会被平台限制回放”：服务端 `CLIENT_send_replays` 里 `MycardSpectatorReplay.blocked(..., restrict_multi_room_spectator_replay, restrict_unverified_spectator_replay)` 正对应此行为。**未做**主动的容量对照，未改回放/上传链路；若要稳定收录像，建议每账号 1 间或拆分多账号。
- **QQ `统计设备` 命令**：原来只读 `data/watch-receipts.json`（15:40 才第一次写出 2 条），且 receipt 为空时不回退数据库，所以一直显示“0/9、尚未收到小局”。已改：新增“最近入库”行（时间/距今/近 1 小时/近 24 小时场次）、>30 分钟无新入库且仍在进房时的告警、离线设备数；receipt 缺失或不足 9 条时回退到数据库尾部 40 行（按 digest 去重、最多 9 场），来源标“数据库入库（来源未记录）”；每条补“录制”时间便于区分同一对玩家的不同小局。部署 `bot/device_dashboard.py`、`bot/watch_devices.py`（备份 `.bak-20261103-1545/1548`），15:44/15:45 两次重启 `ygo-qq`（用户已授权），NapCat 重连成功；线上一模一样调用 `device_message` 复现 9/9、最近入库 15:40（4 分钟前）、另 1 台离线。测试 26 项通过（`tests-0d7b84a768b481db1cf25f29fb78e65bd95fa16fb50373d680bbbded4dc46ca2.log`），提交 `3249854` 已 push。
- **“深渊删不掉”**：删除其实已写入（14:41 备份里 `ignore_fields` 已含“深渊”），但命名组列表有 60 秒缓存、玩家列表还有 5 分钟缓存（`_LIST_CACHE` 计算了 DB 时间戳却没用进键），所以删完立刻回读仍是旧列表。修复：① 组列表缓存键加入 `series-naming.json` 指纹与完整查询串；② 玩家列表缓存键加入 DB/`-wal` mtime 与 `stat_classification_state.revision`；③ 页面写后刷新加时间戳参数。15:50 重启 `ygo-web` 生效；重开 `/statistics/deck-naming` 浏览器验收 598 组、50 行。
- **“味美喵 3 位为何不叫幕帘味美喵”**：`黑魔术`组显示名为“幕帘”，次字段阈值 4。三位（#36 阿尔吉侬@ALD、#48 洛琪希・米格路迪亚、#78 YAO@FH）的第 4 张是 **88570004**（王之仆人-黑魔术师另一印刷号），而组配置 `remove` 里有 88570004、没有 88570003，所以只算 3 张。已把 88570004 从 remove 恢复（备份 `data/config-backups/series-naming.20261103-153351-645.json`），并跑 `bot.series_naming --scope top100 --apply` + 对这 3 个 build 定向重算；页面 API 复核三人均已显示“幕帘味美喵”。另修 `series_naming_admin.py`：加/删卡按同名卡号一起处理，避免再次只加/删一个印刷号（新增 1 项测试）。
- 测试：`tools/project_workflow.py tests --stage D:\pythons\qq-replay-bot` 映射 `devices`/`naming` 两组，24 项（devices）与 39 项（naming）均通过，证据 `workflow-results/tests-eca57be06c9f687a0fde24283af17514f5d9db0d70ac4033860b9cf1768be056.log`、`tests-4acc99189bc7e56de56654a99ff0b3cc7ef8c61e51dbd9c7e455f6b748390528.log`。
- 源码已提交并 push：`1c9927d`（设备页）、`3c5e6ae`（命名缓存/同名卡）。部署备份：`.bak-20261103-1440`（设备页）、`.bak-20261103-1450/1458/1550`（portal、deck-naming、series-naming-admin）。
- **本机双击入口（本聊天）**：新增 `D:\pythons\qq-replay-bot\打开设备与观战.cmd`，双击即经 SSH 隧道打开 `/statistics/devices`；底层 `tools/open_cloud_devices.ps1` 改为**复用已有 18788 隧道**（原先端口占用直接报错），端口探测改用 .NET TcpClient（受限环境下 `Get-NetTCPConnection` 返回空、`Get-CimInstance` 也为空，netstat 才看得到）。实测两次：首次 exit 0 并新建 1 条 ssh 隧道；第二次 exit 0 且复用（隧道数仍 1）；隧道内 `/statistics/devices` 200（16169B，含「设备与观战」「最近入库」）、`/statistics/api/devices` 200。cmd 内 `timeout /t 3` 在输出重定向时报错，已换 `ping -n 4`；两文件均 CRLF、无 BOM。证据 `workflow-results/devices-launcher-20261103.txt`。两文件**未提交 Git**（ps1 为 M、cmd 为 untracked），未改线上代码、未重启服务。
- **未做**：未重启 `ygo-collector`（没有中断观战）；未做单间/多间回放对照；未改 QQ 消息与认证。

### 2026-11-03 公网防护咨询（本聊天，仅文档核对）
- 用户要求将建议列入待办：已在 `docs/core/KNOWN_ISSUES.md` 新增“公网防护待办”，含凭证轮换核验、端口隔离、HTTPS、限流及阿里云防护范围五项，全部未勾选；只更新文档，未实施生产变更。
- 已读五份项目文档及当前状态；文档拓扑为公网 nginx:8787 → 回环8789，后台8788及NapCat不应公网开放。未实时核验安全组、监听、nginx或阿里云已购防护。
- 建议优先核验HTTPS（分享链接及远程Bearer token）、后端端口隔离、查询/上传限流、已暴露remote token是否已轮换；云安全中心/基础DDoS防护不能默认视为WAF已接入。仅安全建议，未修改生产、未重启、未操作认证或QQ、未执行测试。
- 证据：docs/core/ARCHITECTURE.md、docs/core/OPERATIONS.md及本入口09:10/10:05交接；阿里云官方 https://www.alibabacloud.com/help/en/ecs/user-guide/application-security 。

### 2026-11-03 14:22 卡片查询间歇503核查（本聊天，只读）
- 线上card-report 14:17:24=503、14:17:44=200、14:18:26/29=503；14:17:27 groups完成。线上portal所有缓存查询先抢全局计算锁，仅等1秒，缓存命中也先等锁；前端丢失纯文本错误原因且无自动重试。主要怀疑查询锁竞争，日志不含响应正文，不能逐条排除SQLite/OSError分支。
- systemd证实web 14:18:17停止/启动，collector 14:18:16启动；web启动5秒后预热，与后两次失败吻合。重启非本聊天执行，触发者未核实。核查时三服务active、可用内存759MiB、swap0，未见本时段nginx限流。
- 未改业务源码、未部署、未重启、未操作QQ/认证、未运行测试。证据：`workflow-results/query-503-diagnosis-20261103.txt`。保留其他聊天更新。

### 2026-11-03 14:14 饼图与卡组命名分享包（本聊天）
- 用户要求给朋友打包饼图及卡组命名代码并附说明；交付 `exports/deck-pie-naming-20261103.zip`（1,362,118 字节，39 项，SHA256 `016791ed896f6358e4e6683f62f5c410dbaa0535cb25cfaf7315c68b45ac5840`）。包内 README、独立 PNG/命名示例、原网页及编辑模块参考、静态规则、示例卡图缓存、清单和验证说明齐全；参考目录不是完整 Web 服务。
- 源码只读取自 `D:/pythons/qq-replay-bot`，两份静态规则只读 scp 取自线上 `data/series-naming.json`、`data/card-series-reference.json`；未包含凭据、玩家库、录像或日志，未改业务源码、未部署、未重启、未发 QQ 消息。分享副本仅给 PNG 模块抽出无数据库 `render_payload` 入口。
- 验证：相关原测试 29 项中 28 过、1 项已有错误（旧测试仍期待仅 2 人的烙印内环，当前合并到其他；原仓库同测复现）；命名、离线图、卡图示例成功并查看 PNG；ZIP 完整性、逐文件摘要和解压后试运行通过。工作流测试规划按未映射路径建议全量，本轮未跑全量，未复用测试缓存。
- 证据：`exports/deck-pie-package-validation.json`、`exports/deck-pie-package-acceptance.json`、包内 `VALIDATION.md`、`MANIFEST.json`、`output/demo.png`。仅更新本入口当前状态，保留其他聊天交接。

### 2026-11-03 朋友 GUI 客户端录像问题（本聊天，仅离线检查）
- 附件 ygo-watch-worker-gui.zip 仅含 exe 与 worker.json，无源码/日志；配置 capacity=1，GUI 实际运行并发未知。未执行 exe、未登录、未连接或修改生产。
- 本地保存的 srvpro-ygopro-server.js:1615–1622 有观战录像 blocked 判定，传入同账号多房及未验证身份限制开关；朋友“单间有、多间无”的描述更符合账号多房限制，但尚不能确认线上开关、排除 IP/客户端问题。公开 raw 源码当前返回内容与本地副本不同，不能将本地副本等同线上版本。
- 后续收到 Downloads/worker_gui.py 并完成静态阅读：该文件是 PySide6 界面层，保存 capacity（1–16），后台调用 watch_worker.main()，实际观战依赖 watch 模块；未包含接收/保存录像逻辑。因此已有部分源码，但仍缺该 exe 对应的 watch_worker.py、watch.py，不能据此确定 IP 风控或底层并发缺陷。未运行客户端、未修改源码。
- 后续收到 ygo-watch-worker-src.zip，已确认包含 watch.py、tools/watch_worker.py、GUI 和构建入口，补齐关键源码。初步静态检查：每任务独立 Spectator/ReplayWriter/目录，线程池按 capacity 并发，使用同一配置账号；STOC_REPLAY 分支负责保存。发现 upload 返回非200时回调仍删除本地录像，收尾也清理文件，存在上传失败丢失录像风险，但尚不能解释仅多间失败。未运行源码或联网测试，未修补。
- 建议按相同网络下单账号单间/双间及不同账号各单间做少量对照，并分开记录收到 STOC_REPLAY、落盘、上传三阶段；本轮未执行联网对照，也未更改并发。证据：workflow-results/friend-worker-review-20261103.json。

### 2026-11-03 13:58 设备等待计数核查（本聊天，只读）
- 用户13:54:14看到cloud 6/6、pc-b 5/6、等待13、待认领0。线上日志确认pc-b 13:55:49认领M#Eh9s3xV2（原定13:55:43入场），随后只读status两端均6/6、pending=0；未卡死。线上配置开局后120–240秒随机入场，派发另受间隔限制，空位不保证立即补满。
- 发现展示口径问题：watch.py:2493/2520只排除本地active后计算waiting；server-only本地active为空，远程已派发房间到3191才被remote_rooms跳过，因此会重新进入“等待入场”计数。该数字不等于可立即认领任务数；pending仅任务板已发布未认领的瞬时数量。尚未修复代码。
- 证据：workflow-results/device-queue-diagnosis-20261103.json、线上journalctl -u ygo-collector 13:52–13:57、/watch-api/status、本地worker-local-20261103-131148.log。本轮未改业务代码、未重启、未发QQ消息或操作认证。
### 2026-11-03 13:12 PC 客户端已恢复（本聊天）
- 上传时机源码核对：`tools/watch_worker.py` 的 `writer.on_saved=on_saved` 在每份录像保存时立即调用 upload，不等待 `spectator.run()` 整场返回；`watch.py` 收到 `STOC_REPLAY` 才保存。因此上传粒度为小局，实际到达时刻取决于平台下发，不能仅凭胜负消息断言已收到录像或必须等 BO3。证据为上述两处本地源码（本轮只读，未改客户端）。
- 13:13 用户要求开机自启，已创建 Windows 计划任务 `YgoPcWatchWorker`：当前用户登录后延迟 30 秒、隐藏运行、无需保存 Windows 密码；允许电池运行、无 72 小时停止限制；失败每分钟重试、最多 3 次。入口为本工作区 `tools/start_pc_worker.ps1`，固定已有 Python 3.14 和 D 盘 worker/config；互斥锁及进程检查避免重复启动。任务试运行 LastTaskResult=0，仍仅原 PID 52480（未中断录制）；完整注销/重启未实测。证据：`workflow-results/pc-worker-autostart-20261103.xml`、上述脚本、计划任务属性和本聊天核验结果。测试规划工具已运行，未映射脚本保守建议全量；本次为本机运维配置，实际完成 PowerShell 语法检查及任务防重复运行验收，未运行旧业务全量测试。禁用方式：任务计划程序中禁用 `YgoPcWatchWorker`。需保留本工作区脚本与 D 盘客户端路径。**（2026-11-03 21:15 已按用户要求禁用该任务并停止 worker，见顶部当前状态。）**
- 用户明确授权使用已保存账号登录、连接云端领取观战任务并上传录像后，已从 `D:\pythons\qq-replay-bot` 启动 `py -3 -u tools\watch_worker.py --config tools\worker.json`（隐藏后台，无自启）。Python PID **52480**（启动器 57956）；客户端 `pc-b`、capacity=6，未修改账号/配置/源码，未重启线上服务。
- 验证：13:11:55 日志确认已进入 `M#LraUpjXe`，收到小局开局及胜负消息，等待整场结束下发录像。13:12 `/watch-api/status` 显示 pc-b online=true、active=1/capacity=6，cloud 6/6，ip_cap=6；当前任务板 uploaded=0，尚未验证本次新录像上传成功。
- 证据：`D:\pythons\qq-replay-bot\data\logs\worker-local-20261103-131148.log`、同名 `.err.log`（检查时为空），云端 `/watch-api/status`。本机退出/关机将停止该客户端，下次登录后由上述任务恢复；此前启动审批阻塞已由用户明确授权解除。**（2026-11-03 21:15 起不再恢复：任务已禁用。）**

### 2026-11-03 11:09 工作区扫描（仅本地文件核对）
- 后续用户要求在本地运行 PC 客户端：已核对 `D:\pythons\qq-replay-bot-private` 只有配置备份目录，实际入口为 `D:\pythons\qq-replay-bot\tools\watch_worker.py`；现有 `tools/worker.json` 配置为 pc-b、capacity=6，账号/密码/token 均存在（未输出值）。本机进程查询未发现 watch_worker，旧 `data/logs/worker-pc6.log` 最后写入 2026-11-03 10:58:10。后台启动被自动审批拒绝，理由是需要用户明确授权使用既有账号联网登录、领取任务及上传录像；本轮未成功启动、未改源码、未重启线上服务。证据路径：上述入口、配置（保密）、旧日志及本聊天启动审批结果。
- 后续用户询问邮件告警条件：已通过 SSH 只读核对线上 `/etc/cron.d/ygobot` 与 `/opt/ygobot/tools/healthcheck.py`（SHA256 `98099df90551c69aac35e44ed71fa3ded763c1aecd135142e8b9e7fb25aaf7d2`）。每 5 分钟巡检；故障尝试自愈后仍异常、端口/health、QQ 链路、指标超过 15 分钟、磁盘超过 80%、可用内存低于 150MiB 会通知，固定问题文本冷却 30 分钟，消失时发恢复。注意动态数字参与告警键，可能绕过冷却/产生假恢复；未监控 cloud-watch/8791/实际回放产量，不会自动转发全部错误日志。仅检查代码及通知配置是否齐备，不输出凭据、不触发测试通知、不运行会重启的巡检；服务器时区 Asia/Shanghai。证据路径即上述线上脚本及 cron、本地 `D:\pythons\qq-replay-bot\tools\healthcheck.py`。
- 用户随后澄清源码位于 `D:\pythons`，已只读确认：`D:\pythons\qq-replay-bot` 有 `.git`、`watch.py`、`tests/`、`docs/ANDROID_CLIENT.md`、`docs/REMOTE_WATCH.md`、`tools/watch_worker.py`、`bot/watch_jobs.py`、`bot/watch_api.py`；两份指南正文可读。因此下文“未在对应路径找到”仅指当前 C 盘交接工作区，不代表项目材料缺失。`D:\pythons\qq-replay-bot-private` 当前仅见 `config-backups-20261101/`，不是第二份源码。Git 状态/提交查询受权限限制未取得，未核实仓库是否干净，未读取私有配置备份。
- 当前工作区根目录有 67 个目录、345 个文件；`bot/` 仅 3 个源码文件、`tools/` 158 个文件、`deploy/` 27 个文件、`workflow-results/` 336 个证据文件。包含大量历史阶段目录，本轮未展开旧 stage/历史报告。
- 本目录不是 Git 仓库，根目录缺少 `watch.py`、`linux_boot.py`、`tests/`、`config.example.json`；远程观战的 `bot/watch_jobs.py`、`bot/watch_api.py`、`tools/watch_worker.py` 及 `docs/REMOTE_WATCH.md`、`docs/ANDROID_CLIENT.md` 也未在对应路径找到。当前更接近交接/补丁/验收工作区，不能当作最新完整源码副本。
- 已读架构、运维、部署、功能、问题五份文档。存在过时口径：问题文档断言同账号只能单间，而下方最新交接明确多间回放尚无严格对照、生产按 6+6 观察；架构仍有“无 nginx”及单间描述，README/部署文档仍有旧路径与旧服务数。线上状态继续以最新运行交接为准。
- 本轮未连接生产、未重启、未发 QQ 消息、未操作认证、未运行测试，线上健康和数据量均未实时复核；仅补充本节扫描结论，未改业务代码。
- 证据路径：本工作区目录清单、`docs/core/ARCHITECTURE.md`、`docs/core/OPERATIONS.md`、`docs/core/DEPLOY.md`、`docs/core/FEATURES.md`、`docs/core/KNOWN_ISSUES.md`、`readme.md`、本文件下方 10:05/09:10/08:03 交接。

### 2026-11-03 10:05 收尾：server-only 调度 + 云端/PC 客户端（本对话）
- 改了什么（已提交并 push `master`）：
  - `fab2161`：`watch.py` 增加 `local_watch=false` server-only；`bot/service.py` 透传；`bot/watch_jobs.py`/`bot/watch_api.py` 按 claim IP 限并发（单 IP 7、多 IP 时**每个 IP 各自 6**）、`free_slots()`；`deploy/ygo-cloud-watch.service`、`tools/worker-cloud.example.json`、`.gitignore`、`docs/REMOTE_WATCH.md`。
  - `9eadada`：心跳信任客户端 `active`，修 collector 重启后任务板为空导致的空派发。
  - `d22e519`、`e22d619`：文档与“多 IP 各自 6”的单测（`test_two_ips_each_get_six_slots`）。
  - `704ea33`：新增 `docs/ANDROID_CLIENT.md`（安卓开发指南：接口、Chaquopy/Kotlin 路线、心跳/上传、排障、验收），`README.md`/`docs/REMOTE_WATCH.md` 同步 server-only。
  - `d4bce7f`：安卓指南补齐“开工清单 / 权限 / 交付回传”，朋友按文档可独立交付。
  - `d5dfba1`：文档澄清 `capacity=1` 是**进程并发**，不是账号/系统总量；一个账号可以并发多间，回放是否下发取决于平台限制/实测。
  - `fa1d87c`：修正文档“一账号一间”表述：账号可并发多间；`capacity` 可 >1；同账号多间回放是否下发需按平台实测。
  - `bafd2f3`：文档记录生产云端/PC 均 `capacity=6`（6+6），多间回放观察中。
  - 更早的账号本地化 `3a06136`/`b21afc2`/`29a5357`/`4939163` 见下方 09:10 节。
- 部署到服务器：**已部署**。`watch.py`、`bot/service.py`、`bot/watch_jobs.py`、`bot/watch_api.py`、`tools/watch_worker.py` scp 到 `/opt/ygobot` 并 `py_compile`；`config.json` 已设 `remote.enabled=true`、`watch.local_watch=false`、`single_ip_max=7`、`multi_ip_max=6`（备份 `data/config-backups/config-before-serveronly-20261103-094453.json`）；`ygo-cloud-watch.service` 已 enable/start；本次收尾**未重启服务器、未写生产库**。
- 验证了什么：
  - collector 日志 `server-only：本进程只发现/派发，不进房；单 IP 上限 7、多 IP 上限 6`；8787 `/health` 200、8791 监听。
  - 云端客户端 09:45 进 `M#sg_8AJvE`，收到 2 个小局回放，`replays` 9941→9943、`stat_games` +2、`stat_views` +4、`stat_card_facts` +165。
  - 第二 IP：PC 客户端 `pc-b` 用**冰冷羽**（3 字符账号，与云端 4 字符账号不同）09:58 进 `M#inCABHx2`；`/watch-api/status` 显示 `ips=["127.0.0.1","39.170.111.6"]`、`ip_cap=6`、cloud/pc-b 各 active 1。
  - 云端客户端在 collector 重启后仍能恢复上传：09:59 旧任务上传 3 个文件、10:12 又上传 2 个（黑暗之星），`replays` 至 **9948**（任务板重置导致 focus 回退到 `Boximiay`，属已知重启过渡）。
- 并发/当前（10:18）：
  - 云端和 PC 都改成 `capacity=6`：`/watch-api/status` 显示 cloud **6/6**、pc-b **6/6**、claimed 12、`ip_cap=6`（两个 IP 各自 6）；6+6 已跑满。
  - pc-b 头两间（10:17、10:18）都是 `noreplay`；按用户要求**不再做严格对照/压测**，保留 6/6 运行观察，不能据此断言多间一定无回放。
  - `report` 409 心跳竞态已由 `9eadada` 修；collector 重启过渡的旧任务仍可能 409，但已录文件会走 upload 入库。
- 运行交接（2026-11-03 10:25）：
  - 云端 `ygo-cloud-watch` active、`capacity=6`（服务器账号）；PC `pc-b` PID 33188、`capacity=6`（冰冷羽）；collector server-only。
  - `/watch-api/status`：`ips=["127.0.0.1","39.170.111.6"]`、`ip_cap=6`、cloud **6/6**、pc-b **5/6**（房间结束会补）、`uploaded=5`（6+6 批次暂无新上传）。
  - 重启：云端 `systemctl restart ygo-cloud-watch`；PC `cd D:\pythons\qq-replay-bot && py -3 tools\watch_worker.py --config tools\worker.json`；日志 `journalctl -u ygo-cloud-watch`、`data/logs/worker-pc6.log`。
  - PC 目前是普通后台进程（不是 Windows 服务）：重启/注销后要手动再跑；需要开机自启再加计划任务。云端 `ygo-cloud-watch` 是 systemd，`Restart=always`。
  - 只读开发账号：`ygodev` 已建（无 sudo、密码锁定、仅公钥登录），token 文件 `/home/ygodev/remote-token`（640 ygo:ygodev）；**待开发者公钥**，且文件里是当前已暴露 token，交付前需轮换。
  - 安卓：朋友从 `docs/ANDROID_CLIENT.md` 开始；先轮换 remote token，再用安全渠道交付。
- 证据路径：`data/logs/worker-pc6.log`、`monitor-6x6.log`、`worker-pc.log`、`worker-single.log`、`worker-6d.log`；`/opt/ygobot/data/logs/remote-single-test.log`；`journalctl -u ygo-cloud-watch`、`journalctl -u ygo-collector --since 09:45`；`/watch-api/status`；DB `replays` 9948（云端 2 + 旧任务 3 + 10:12 黑暗之星 2）；`docs/REMOTE_WATCH.md`、`docs/ANDROID_CLIENT.md`、`PROJECT_HANDOFF.md` 下方 09:10 节有完整细节。

### 2026-11-03 09:10 远程观战：账号本地化 + 线上启用（本对话）
- 起因：昨晚 20 派发/17 上报/0 上传；PC 端进房即 `主机密码不正确 (Invalid Payload Length)`、`msg=1 code=9`。根因是任务里带服务器账号算好的入房口令，换机器/身份后解不开。
- 代码（提交 `3a06136` + `b21afc2` + `29a5357` + `4939163` + `fab2161` + `9eadada` + `d22e519` + `e22d619`，已 push `master`）：
  - `watch.py`：`remote_payload()` 只发 `room`/`server{host,port,version}`/`focus`（附 `started_at/reason`），删 `password` 与服务器账号 `nickname`；`refresh_secret_shared()` 改成跨线程/事件循环安全（每个 loop 一把 asyncio.Lock + 全局 threading.Lock）；已派发房间 15 分钟内不再重复派发（修同一间每 5 秒空转）。
  - `tools/watch_worker.py`：`--config tools/worker.json`；启动先 `watch.sign_in` 取 u16Secret，失败即退出；每局/重连本地 `build_join_password` 算口令；账号密码只在 worker.json/内存；`claim` 对 401/404/502 明确报错、`wait=15s`；按 `room.key` 去重（同时只录一份、30 分钟内不重复录）；新连接 20 秒 + 0–5 秒抖动节流（服务器派发绕过 JoinGate，客户端兜底）。
  - `bot/watch_jobs.py`：已认领任务只按 lease 续命，不再被 `job_ttl=180s` 清掉（否则长局上传后 `report` 409 / focus 错位）。
  - `docs/REMOTE_WATCH.md`、`tools/worker.example.json`、`tests/test_watch_remote.py` 同步。
- 测试：`test_watch_remote` 11 项、`test_watch_jobs` 15 项通过；`test_watch*.py` 共 42 项仅 1 项**既有**失败（`test_watch_auth_identity` 的 `received_any`，HEAD 同样失败）。
- 部署：`watch.py`、`bot/service.py`、`bot/watch_jobs.py`、`bot/watch_api.py`、`tools/watch_worker.py` 已 scp 到 `/opt/ygobot`（各自 `.bak-*` 备份），服务器 `py_compile` 通过；config 备份 `data/config-backups/config-before-remote-20261103-084006.json`、`config-before-serveronly-20261103-094453.json`；`remote.enabled=true`、`watch.local_watch=false`（600，ygo:ygo）；08:40:12、08:54:17、09:14:50、09:45:09、09:49:23、09:50:37 多次重启 collector，8791 监听、8787 `/health` 200；`ygo-cloud-watch.service` 已 enable/start。
- 已验证：服务器 `已派发远程观战 ... → pc-a`；PC 端 `已进入观战，收到小局开局信息`（本机账号口令可跨机使用）；`report` 正常；6 间**不同**房间各派一次、按 20 秒间隔进房（同一间不再每 5 秒重派）；重复派发被客户端 `跳过重复任务` 兜底。
- 受控上传测试：用已在库的历史 `.yrp` 走 `/watch-api/upload`，200 写入 `data/replays/轩ade/transport-test.yrp`，12 秒内被 collector 消费并按 digest 去重删除，`replays` 行数 9938→9938，未污染统计；证明上传→ingest→`on_replay_saved` 链路通。
- **单间实测（09:29–09:33）**：临时停 collector，用独立 harness 在 8791 只派一间房（`M#X8S7Y7SG`），PC 端单路进房；服务器连续下发 **3 个小局录像**，worker 全部上传到 `data/replays/yongde/`；collector 09:33:59 重启后索引 `replays` 9938→**9941**、`stat_games` +3、`stat_views` +6、`stat_card_facts` +240（`expires_at` 11-17）。这证明**单间能稳定拿回放**；但**没有做同账号多间的对照**，不能据此断言多间一定被拒——08:10 后的断档也可能是平台短时问题，后续以实测为准。
- **2026-11-03 09:45 生产切 server-only（提交 `fab2161`）**：`watch.local_watch=false`，collector 只发现/派发，不再本地进房；新增云端客户端 `ygo-cloud-watch`（systemd，`User=ygo`、`Restart=always`、`server=http://127.0.0.1:8791`、用服务器 `mycard` 账号、`capacity=1`），单元文件 `deploy/ygo-cloud-watch.service`、示例 `tools/worker-cloud.example.json`。
- 并发：任务板按 claim 请求 IP 限制**单个公网 IP** 的并发——在线只有 1 个 IP 时上限 7；出现多个 IP 时**每个 IP 各自 6**（两个 IP 合计最多 12，不是总共 6）；`free_slots()` 按在线空闲槽位避免空派发；心跳回传 IP 且信任客户端上报的 `active`（collector 重启后任务板为空时，仍按客户端正在录的任务占 capacity）。
- 实测（09:45–09:48）：日志 `server-only：本进程只发现/派发，不进房`；cloud 认领 `M#sg_8AJvE`，收到 **2 个小局回放**，上传 2 个，`replays` 9941→**9943**、`stat_games` +2、`stat_views` +4、`stat_card_facts` +165；`/watch-api/status` 显示 `ips=["127.0.0.1"]`、`ip_cap=7`。
- 实测第二 IP（09:58）：PC 客户端改用 **冰冷羽**（3 字符账号，和云端 4 字符账号不同），`worker.json` `name=pc-b`、`capacity=1`；claim `M#inCABHx2` 并进房；`/watch-api/status` 显示 `ips=["127.0.0.1","39.170.111.6"]`、`ip_cap=6`、cloud/pc-b 各 active 1——**多 IP 时每个 IP 各自 6**。
- 关键影响（已由 server-only 解决）：collector 不再本地多路；云端客户端一间、PC/安卓各一间（默认）。`capacity` 可以 >1，一个账号也可以并发多间；但同账号多间是否还有回放要以平台配置/实测为准，`capacity=1` 只是保守默认，不是硬限制。
- 小问题：早前 worker `report` 返回 409（`RemoteJobs.heartbeat` 心跳竞态把刚认领的任务清掉）；客户端已改为空 `active` 不发 + 心跳回传 IP（`4939163`/`fab2161`/`9eadada`），云端客户端本次 `report` 正常 `saved`。
- 当前：collector **server-only**（最新 09:55 重启）、`remote.enabled=true`、8791 监听、8787 `/health` 200；`ygo-cloud-watch` active（4 字符账号，1 间），PC 客户端 `pc-b` active（冰冷羽，1 间，PID 6648，日志 `data/logs/worker-pc.log`）；`/watch-api/status` 显示 `ips=["127.0.0.1","39.170.111.6"]`、`ip_cap=6`、cloud/pc-b 各 active 1。
- 证据：`data/logs/worker-1.log`、`data/logs/worker-6b.log`、`data/logs/worker-6d.log`、`data/logs/worker-single.log`、`data/logs/worker-pc.log`；`/opt/ygobot/data/logs/remote-single-test.log`；`journalctl -u ygo-collector --since 08:40`、`journalctl -u ygo-cloud-watch`；`/opt/ygobot/data/capture-status.json`、`/watch-api/status`；`deploy/ygo-cloud-watch.service`、`/opt/ygobot/tools/worker-cloud.json`（600，不提交）；`.tmp-ops/remote-watch-20261103/srvpro-ygopro-server.js`（MyCard 服务端源码副本，含 `CLIENT_send_replays`）。
- 待办：① **并发/扩容**：`capacity` 可 >1；同账号多间回放未做对照，扩容可多账号，也可以先拿一个账号 `capacity=2` 实测；② PC 客户端已单间跑，观察回放上传；③ **凭证风险**：本轮诊断曾把 config 的 `mycard`/`qq`/`remote` 密钥字段回显到会话，建议轮换 NapCat token、remote token、萌卡密码。

### 2026-11-03 08:03 先后手分析上线（Linux 引擎 + 脚本库，本对话）
- 部署内容：① `runtime/ocgcore.so`（1,588,296B，sha256 `27577ebc…`，由 `.tmp-ops/ocgcore-linux/build_ocgcore_linux.sh` 在 WSL Ubuntu 24.04 构建，WSL 与线上同 glibc 2.39）；② `ygopro/script/` 基础脚本库 **13,577 个文件 / 54MB**（来自 `D:\MyCardLibrary\ygopro\script`，压缩后 5.1MB 上传）；③ 代码 3 处，提交 `dfcd4a9`（已 push）：`replay_native` 按平台选 `WinDLL/CDLL`、`replay_analysis` 默认路径按平台取 `.dll/.so`、`draw_analysis_worker.engine_ready()` 接受 `.so`。
- 上线前回归：**20/20 与 Windows 生成的 sidecar 完全一致**（`drawn_cards` 逐卡、`first_player`、`responses_consumed/total`、`playback` 全同），脚本 `/tmp/compare_draw2.py`。
- 部署：备份 `.bak-20261103-0802` → scp 3 个文件 → `chown ygo:ygo` → `py_compile` 通过 → `systemctl restart ygo-web`（08:03:20）。`engine_ready()` 线上实测 True；worker 启动并写出 `data/draw-analysis.lock`。
- 运行结果（09:16 完成）：08:03–09:16 共处理 **980 条**（978 积压 + 运行中新增 2），sidecar 3918 → **4,898**，`candidates()` 复查 **pending=0**；其中 **978 条成功**、**2 条失败（0.2%）**，均为“第 N 次操作被内核拒绝、可能版本不兼容”（`可爱的小杏酱 1 22-22` 第 2 次、`kouta007 1 16-54` 第 53 次），与 Windows 历史 20 条同类失败同因，已记入 `docs/core/KNOWN_ISSUES.md`（P3）。抽查 `可爱的小杏酱…` 之外的新记录：`stat_card_facts` 100 行/条、`stat_games` 1 行，入库正常；`stat_card_facts` 现 692,263 行。
- 期间：08:12:06 `ygo-web` 被另一次手动重启（NRestarts=0，非本对话），worker 自动恢复继续；08:17:50–56 用户重启 `ygo-collector`/`ygo-qq`，重启前 `active_observations=0` 无对局丢失，NapCat 快速登录成功（无二维码），collector 08:18:53 已重新进局观战。全程 `journalctl -u ygo-web` 0 条 Traceback。
- WAL：跑批期间涨到 119.6MB（高水位，不是泄漏），09:17 做 `wal_checkpoint(PASSIVE)` → `TRUNCATE`，**WAL 119.6MB → 0**，磁盘 12G/40G。
- 收尾状态：四服务 active、8787/8788 `/health` 200、worker 仍持锁（lock 由 ygo-web PID 持有）继续处理新录像、roster 保活 69ms。
- 证据：`.tmp-ops/ocgcore-linux/`（`FINDINGS.md`、`build_ocgcore_linux.sh`、`libocgcore.so`、`replay_native.patched.py`）；服务器 `/tmp/compare_draw2.py`。
- 回滚：删 `ygopro/script`、`runtime/ocgcore.so` → worker 自动回到“跳过”状态；代码回 `.bak-20261103-0802`。

### 交接：远程观战（2026-11-03 01:30，给安卓端开发者）
- **后续**：2026-11-03 09:10 已完成账号本地化并线上启用（`remote.enabled=true`），以本节上方「2026-11-03 09:10 远程观战」为准；下面保留当时的接口设计和安卓端建议。
- **现状**：服务端接口 + PC 观战端已写完、8 项单测通过；**线上默认关闭**（`config.json` 没有 `remote` 段），collector **未重启**，行为与旧版一致。
- **代码**（仓库 `D:\pythons\qq-replay-bot`，GitHub `ink9dye/qq-replay-bot` master）：
  - `bot/watch_jobs.py` 任务板（offer/claim/heartbeat/report/租约/上传入库队列）
  - `bot/watch_api.py` HTTP 接口 `/watch-api/claim|heartbeat|report|upload|status`（Bearer token、4MB 上限、防路径穿越）
  - `watch.py`：`remote_payload()`/`dispatch_remote()`，`serve()` 内 `remote.enabled` 开关 + 远程录像入库（默认关闭）
  - `tools/watch_worker.py` PC 端：长轮询认领（wait=20）、录制、上传 `.yrp`+`.yrp.evidence.json`、心跳、上报
  - `tests/test_watch_jobs.py` 8 项；`docs/REMOTE_WATCH.md` **接口契约（安卓端必读）**
- **提交**：`cedb3b8`（长轮询）及其前一提交「远程观战接口：任务板 + 上传 API + 观战端骨架」。只提交本次文件。
- **任务 JSON**：`room{key,title,join_id,players,seats,started}`、`server{host,port,version}`、`password`、`focus[]`、`started_at`、`id`、`lease`；上传 `POST /watch-api/upload?job=&name=`，body 原始字节，`X-Players` 要 URL 编码、`X-Recorded-At` 时间戳；文件落在 `data/replays/<focus>/`，由主循环入库。
- **安卓建议**：Chaquopy 复用 `watch.py`（别重写协议）；前台服务 + 开机自启 + 断线重连 + 上传重试队列；长轮询 `wait=20`；账号只存本地。
- **未完成**：① 多账号（现口令由服务器单一 `mycard` 账号算）；② 启用：`config.json` 加 `remote`（token）+ nginx `location /watch-api/` 反代 8791 + 重启 collector；③ EIP 未买，服务器侧暂无第二公网 IPv4。
- **禁止**：提交/粘贴 token、密码、口令；改 `config.json` 账号段；未确认无在录对局就重启 collector。

### 2026-11-03 00:36 命名版本不一致（深沉叹息未命名）→ 已统一重算
- 现象：玩家 #100 深沉叹息 字段明细里 `dd炸药×9` 却显示“未命名”。
- 原因：23:01 命名配置改动后 `classification_version` 失效；23:02 那次重算撞上全量备份的写锁没跑完，该构筑停在 `series-fields-v2:3b83d284…`；现行规则版本是 `series-fields-v2:d81d6118…`。
- 规则验证：直接调 `series_naming.propose()` 对该构筑输出 **「盈彩月夜dd炸药」**（`dd炸药×9` 主字段 ≥5、`盈彩月夜×4` 达次字段阈值 4）。
- 处置：先 `--scope latest --apply`（范围 1433 个，写 237，7.9s），再 `--scope all --apply`（范围 **1324**，写 1，20.7s）。当前版本构筑 1451 个；剩余 `034faab…` 398 个属已过期历史。
- **口径提醒**：`--scope all` 不是全部 10886 个历史构筑，而是“当前 14 天窗口内有效”的构筑；`pending_builds` 里的 9k+ 是过期历史，不在重算范围，也不会显示在页面上。
- 回滚：改名前把 10886 行名字快照写到 `data/backup/deck-names-before-all-20261103-0036.json`（2.6MB），可按 fingerprint 回填；本次只改 `stat_builds.deck_type/classification_*`，不碰对局事实。
- 页面验证：命名列表 `scope=100` 已采集 98 人全部有名字；`?player=深沉叹息` 返回 `盈彩月夜dd炸药`（该玩家本轮已掉出当前前100，列表里看不到，详情仍在）。
- 说明：弹窗里那个构筑是第 3 局（Side），core 与首局不一致，按设计本身不单独命名（`post_side_core_mismatch`）；页面名字来自同场首局构筑。

### 已部署：2026-11-03 01:31 榜首缓存后台保活（修“网页卡死”）
- 现象：主统计页首屏只等 `api/roster`，而 roster 缓存 ttl=300s，过期后冷查询在 2C2G + 8 路录制下要 **4–9 秒**；页面此时只有“正在读取当前榜单…”，看起来就是卡死。nginx 日志实测 00:29:07（约 4s）、00:35:19（约 9s），两次间隔正好跨过 300 秒。
- 关键点：`_cached_query_reply` **命中不续期**，所以定时“命中一次”没用，必须强制重算。
- 变更（2 文件，均已线上生效）：
  - `bot/statistics_portal.py`：新增 `_roster_reply(force=False)` 作为 roster 唯一入口（route 与保活共用同一缓存键）；新增 `keep_roster_warm()`；`_cached_query_reply(..., force=False)`，`force=True` 跳过命中并覆盖缓存。摘要 `46c90c0f…`。
  - `bot/statistics_server.py`：`_roster_keepwarm` daemon 线程每 240 秒强制重算一次（ttl 300s 留 60s 余量）。摘要 `770000fa…`。
- 部署：备份 `.bak-20261103-0131` → scp → `chown ygo:ygo` → 服务器 `py_compile` 通过 → `systemctl restart ygo-web`（01:31:43，NRestarts=0）。**未重启 collector/qq**，录制未中断。
- 验证（8787 入口，同 token）：T0 01:31:57 0.0074s；**T1 01:37:40 0.0091s**（已越过启动缓存有效期 01:36:48，改前此处必为 4–9s 冷查询）；T2 01:41:20 0.0283s。8788/8787 `/health` 均 200，load 1.29、available 808MB。
- 07:17 复查（5.5 小时后，旧 token 已 410，改走 8788 owner 入口）：`generated_at` 07:12:10 → 07:16:13（+243s，两次都是缓存命中、不是我的请求触发），`cache_age` 82s→89s，响应 43ms/3ms；`ygo-web` 于 01:38:39 被另一次重启（未改文件），两文件摘要仍为 `770000fa…`/`46c90c0f…`，保活线程已连续跑 5h34m、进程 CPU 551s（约 6.7s/次，与冷查询成本吻合）。
- 证据：`.tmp-ops/keepwarm-20261103/`（两份改后源码 + `verify.txt`）。
- 回滚：`cp /opt/ygobot/bot/statistics_server.py.bak-20261103-0131 /opt/ygobot/bot/statistics_server.py`，portal 同理 → `systemctl restart ygo-web`。
- 提交：源码仓库在 **`D:\pythons\qq-replay-bot`**（GitHub `ink9dye/qq-replay-bot`，不是本工作区的 `bot/`），提交 `17f0013`，已 push `master`。只提交了这 2 个文件（提交后工作树干净）。
- 未做：deck-naming、recordings 等其它接口冷查询仍是 0.8–3.4s，本次只保 roster。
- 顺带发现（未修）：`bot/draw_analysis_worker.py:86` 用 `import msvcrt`（Windows 专用）且只 catch `OSError`，Linux 上 `ModuleNotFoundError` 让 `draw-analysis` 线程每次启动即死 → 先后手分析自动刷新一直没跑；`bot/statistics_portal.html` 里 `annulusPath`/`pieLum`/`ringLabelColor` 各重复定义 15 次（饼图两版合并残留）。
- 下一步（都还没动，等用户点头）：① `draw_analysis_worker.py` 按 `os.name=="nt"` 分支、POSIX 改 `fcntl.flock`，改完需重启 `ygo-web`（不影响录制）；② 页面重复函数留到下次动饼图时一起清；③ `deck-naming`（约 0.8s）、`recordings`（约 3.4s）等其它接口冷查询本次不处理。

### 2026-11-03 07:22 先后手分析：跨平台锁 + 引擎守卫（本对话）
- 起因：`ygo-web` 每次重启都打一条 `draw-analysis` 的 `ModuleNotFoundError: No module named 'msvcrt'`（`bot/draw_analysis_worker.py`），线程启动即死，先后手分析自动刷新从没在线上跑过。
- 深挖出的坑（所以没直接放开）：`bot/replay_native.py:628` 用 `ctypes.WinDLL` 加载 `runtime/ocgcore.dll`（Windows PE），服务器 `/opt/ygobot` **没有 runtime/ 目录**、也没有 Linux 引擎 → 解析子进程必然失败（实测 0.47s 内 `AttributeError: module 'ctypes' has no attribute 'WinDLL'`）。而 `process_one` 会把失败写成 evidence sidecar，`candidates()` 见到 sidecar 就永久跳过 → 一放开就有 **978 条**待解析录像被永久标成“已尝试、失败”。
- 变更：`bot/draw_analysis_worker.py` —— `_lock/_unlock` 改跨平台（Windows `msvcrt.locking`、POSIX `fcntl.lockf`，同为 1 字节非阻塞锁）；新增 `engine_ready()`（`os.name=='nt'` 且 `runtime/ocgcore.dll` 存在）；`start_worker` 引擎不可用时只打一行说明并返回，不建线程、不碰库。提交 `238dacc`，已 push `master`（只此 1 文件）。
- 部署：**已部署**。备份 `bot/draw_analysis_worker.py.bak-20261103-0722` → scp → `chown ygo:ygo` → 服务器 `py_compile` 通过 → `systemctl restart ygo-web`（07:22:36，NRestarts=0）。进程摘要 `abc9f97a…`（该文件现为 LF，其余 bot/*.py 仍是 CRLF，功能无影响）。
- 验证：重启日志只有 `draw-analysis 未启动：本机没有可用的解析引擎（runtime/ocgcore.dll，仅 Windows）`，**无 Traceback**（`journalctl -u ygo-web --since 07:22:36 | grep -c Traceback` → 0）；`data/replays/**/*.evidence.json` 前后都是 **5537**、没生成 `data/draw-analysis.lock` → 没写入任何失败标记；8787/8788 `/health` 200；roster 保活重启后仍热（`generated_at` 07:22:41、52ms）；本地 `py -m unittest discover -s tests -p "test_draw_analysis_worker.py"` 6 项全过。
- 未完成/阻塞：线上先后手分析**仍不可用**，现在是“显式跳过”而不是崩溃。要真跑需把 ygopro-core 编成 Linux `.so`，再改 `replay_native` 的 `WinDLL→CDLL` 并重核 64 位 `CardData`（80 字节）布局——独立工程，未开工；谁接手谁先评估编译环境。限制说明已写进 `docs/core/KNOWN_ISSUES.md`（P3）。
- 证据：服务器 journal（07:22:36 起）+ `/opt/ygobot/data/replays` sidecar 计数；本地改后源码在 `.tmp-ops/keepwarm-20261103/draw_analysis_worker.py`。
- 回滚：`cp bot/draw_analysis_worker.py.bak-20261103-0722 bot/draw_analysis_worker.py` → `systemctl restart ygo-web`（会退回到每次重启一条 Traceback 的状态）。

### 2026-11-03 08:00 评估：Linux 版 ocgcore 可行（已构建 + 实测，未部署）
- 结论：可行。WSL Ubuntu 24.04 + g++ 13 编出 `libocgcore.so`（1,588,296B，sha256 `27577ebc…`，16 个导出符号齐全），并在线上 `/tmp` dlopen 验证通过（同为 glibc 2.39）——**不需要在 2C2G 上编译**。
- ABI：与 `Fluorohydride/ygopro-core@master` + `lua-5.4.8`（与 `runtime/provenance.json` 同源，sha 校验通过）逐项对齐；`card_data` 80 字节与 Python `CardData` 断言一致；`create_duel(uint_fast32_t)` 在 glibc 是 8 字节，靠 x86-64 零扩展不影响。
- 实测：3 条线上真实录像跑 `python3 -m bot.replay_analysis`，全部 `responses_exhausted`（正常终态），events 194/165/139、起手抽卡 15/18/21、记录操作全消费完。
- 还缺（都未部署）：① `ygopro/script/` 基础脚本库 **13,577 个文件 / 54MB**（线上只有 552 个 expansions 脚本，缺 `utility.lua`，第一次实测就报 `Auxiliary` 为 nil，补上即正常）；② `runtime/ocgcore.so`；③ 代码按平台选 `WinDLL/CDLL` 与 `.dll/.so` 路径，`engine_ready()` 接受 `.so`。
- 放开影响：积压 **978 条**（11-02 587 / 11-03 391），约 1 小时跑完并持续写 `stat_card_facts`；建议先跑 20 条，与已有的 5537 个 Windows sidecar 对同一 digest 比对 `drawn_cards/first_player`，一致再全量。
- 证据：`.tmp-ops/ocgcore-linux/`（`FINDINGS.md`、`build_ocgcore_linux.sh`、`libocgcore.so`、`replay_native.patched.py`）。
- 状态：**未部署、未改线上代码、未重启任何服务**，等确认再动。

### 已部署：2026-11-03 00:07 NapCat 容器加 `ACCOUNT`，重启走快速登录（本对话）
- 根因：容器 env 只有 `PATH`/`DEBIAN_FRONTEND`/`TZ`，没有 `ACCOUNT`；镜像 `entrypoint.sh` 末尾因此走 `gosu napcat /opt/QQ/qq --no-sandbox`（不带 `-q`），每次重启/开机都退回二维码。23:59:44 日志原文“没有 -q 指令指定快速登录，将使用二维码登录方式”，00:01:01 扫码后才恢复。
- 变更：`docker stop/rm napcat` 后用**同一镜像** `mlikiowa/napcat-docker:latest`（ID `696e9574…`）重建；两个 bind mount（`/opt/napcat/config`→`/app/napcat/config`、`/opt/napcat/qq`→`/app/.config/QQ`）、`127.0.0.1:3001`/`6099`、`--restart=always`、`TZ=Asia/Shanghai` 全部不变，只多 `-e ACCOUNT=<onebot11_*.json 里的账号>`（未在文档写明文）。
- 验证：00:07:20 日志 `正在快速登录`（**没有二维码**）；00:07:22 OneBot WS `3001` 启动；00:07:35 `ygo-qq` 打印“NapCat 接口已连接”，随后群消息正常接收；`docker inspect` 的 mounts/ports/restart/env 均符合预期；`webui.json`、`onebot11_*.json`、`napcat.json` 的 sha256 与改前一致（WebUI token / OneBot 配置未变）；`healthcheck.py check` → `issues: []`；8787/8789/8788 全 200。QQ 中断约 **30 秒**（00:07:04 断→00:07:35 连上）。
- 回滚：`/root/napcat-backup/rollback-20261103-000629.sh`（不带 `ACCOUNT` 原样重建）；改前 `docker inspect` 与完整旧日志在 `/root/napcat-backup/inspect-20261103-000629.json`、`logs-20261103-000629.log`。
- 限制不变：快速登录能否成功取决于 QQ 侧是否认这份会话；改密、设备锁/安全验证、异地登录、长期离线、腾讯风控仍会退回扫码。巡检每 5 分钟的 QQ 探针会发 `QQ 未登录（需要扫码）` 告警。
- 后续（2026-11-03 00:16 已做）：QQ 重连退避上限已从 60 秒降到 10 秒，见下一节。

### 已部署：2026-11-03 00:16 QQ 重连退避上限 60s→10s（本对话）
- 代码位置不是 `bot/service.py`，而是 `bot/qq_recovery.py` 的 `RecoveryPolicy.failed()`：原来前 5 次 1/2/4/8/16 秒，第 6 次起固定 60 秒。
- 变更：`RETRY_DELAY_CAP=10`（1/2/4/8/10/10…）、`RESTART_COOLDOWN_CAP=10`（重启后旧冷却最多保留 10 秒）、`GIVE_UP_AFTER_FAILURES=150`；`bot/qq.py` 改用该常量并更新停止重连的提示文案。**150 是为了保持原来的放弃窗口**：原 30 次×60 秒≈25 分钟；若只把 60 改成 10，会在 5 分钟就停止自动重连，NapCat 扫码慢时反而更差。
- 测试：`tests/test_qq_recovery.py` 同步新退避序列，并新增“上限不超过 10 秒”用例。本地 `test_qq_recovery` 8 项 7 过；`test_port_online_account_offline_never_dispatches_or_logs_in` 为**既有失败**（启动 90 秒宽限分支把 `ConnectionError` 当 `OSError` 继续等待，未走到 `failed()`；该分支本次未改），不算本次通过。
- 部署：本地 `py_compile` → 服务器备份 `.bak-20261103-001547` → scp 两个文件 → `chown ygo:ygo` → 服务器 `py_compile` → `systemctl restart ygo-qq`；本地/线上 sha256 一致（`qq.py f193f99b…`、`qq_recovery.py 1aed6397…`）。
- 验证：00:16:01 重启后立即“NapCat 接口已连接”；`healthcheck.py check` → `issues: []`；线上实测 `delays=[1,2,4,8,10,10,10,10]`、`giveup=150`。
- 提交：`dfd32a4`，已 push `master`。`ygo-collector` 未重启（该改动只在 qq 进程生效）。
- 文档：`README.md` 里“最长 30 秒、每 15 分钟”的旧描述同步为“1/2/4/8/10 秒、约 25 分钟”，提交 `1dd92d2`，已 push（README 不上服务器，无需 scp）。
- 回滚：`/opt/ygobot/bot/qq.py.bak-20261103-001547`、`/opt/ygobot/bot/qq_recovery.py.bak-20261103-001547`。

### 2026-11-03 00:10 命名规则/组合编辑/饼图/公开统计代理（本对话）
- 改动文件（均已提交并 push）：
  - 命名与组合：`bot/series_naming.py`、`bot/series_naming_admin.py`、`bot/side_cache.py`、`bot/side_inference.py`、`tests/test_series_naming*.py`；提交 `d647573`、`5ed80fd`、`4f9dcf8`、`99ec619`、`abe4296`、`b3dc0e3`、`cf00670`。
  - 页面与接口：`bot/statistics_portal.py`、`bot/statistics_deck_naming.py`、`bot/statistics_deck_naming.html`、`bot/statistics_dashboard.py`、`bot/statistics_proxy.py`、`bot/statistics_server.py`；提交 `7c7da2b`、`e31195f`、`72c0392`、`01aa44c`、`888b475`、`8608c05`、`5589b50`、`d4e0877`。
  - **饼图冲突**：并行对话 2026-11-02 23:45 部署的 card-art 双环版（`statistics_portal.html` sha `99e98f60…`、`top100_pie.py` sha `ab651274…`，HEAD `2303664`）覆盖了本对话的颜色版；线上/本地当前都是 card-art 版。本对话的 `92ca043`/`be7aafd`/`32fc64d`/`707fb78`/`7d2ae64` 等饼图提交只作历史，未回滚。
- 部署：**已部署**。代码 scp 到 `/opt/ygobot`、`chown ygo:ygo`、服务器 `py_compile` 通过；`ygo-web` / `ygo-collector` / `ygo-qq` 已重启；公开 8787 已改为代理到 ygo-web 8788，不再在 collector 内查库；命名已重算（`manual=0`、`auto_series≈4455`，最后 revision `55929`；reference 仅剩 6 条无名记录）；配置改动前备份在 `data/config-backups/`。
- 当前规则：字段张数=主卡 copies + 额外卡 copies×0.5；主阈值 5、次阈值 4；必要卡全齐可绕过阈值；`overwrite_reference=True`，参考卡组名不再保留；小轴/大轴用 `small_name` + 必要卡/可选卡 + 拖拽维护；同名组合并。
- 验证：
  - 单测：命名 24 项、组合编辑 11 项、饼图 5 项、portal/server/proxy 14 项通过；全量测试仍有其他对话未提交改动导致的旧失败，未算本次通过。
  - 公开页：`/statistics/deck-naming` 页面正常，`#combo` 可见；卡组命名 API 0.14s、组合列表首查约 1s、详情冷 1.75s/热 0.68s；浏览器控制台无 JS 错误。
  - 页面实测：`s9hy_sky` 构筑 #11 自动名 `白鸦艮神鬼`，#19 `ZreaKenny` 自动名 `烙印混沌`；参考名 `幕帘猫` 已消失，`manual=0`。
  - 证据：`series-naming-stage-20261102/evidence/public-page2.png`、`public-combo2.png`、`mobile-final.png`（当前线上 card-art 版移动端）、`public-html.html`、`capture-*.json`；颜色版截图 `pie-color-final.png`/`qq-pie-color.png` 只作历史。
- 未做完/阻塞：
  - Side 离线推断已做缓存和空闲后台循环（`active_observations=0` 才跑，每 5 分钟一批 20 个），但上线后一直有录制，缓存还没实际跑起来；下一步等空闲自动补，或手动 `python3 -m bot.side_inference --root /opt/ygobot --limit 20`。
  - 公开 8787 首次 cold roster 仍约 4s（已从 16s 降下来）；已加 5 分钟缓存和启动预热，热请求 0.2s。
  - reference 名已清空（剩 6 条无名记录）；card-art 双环饼图移动端截图见 `mobile-final.png`，但未做完整真机交互验收。
- 本对话文档：`docs/core/FEATURES.md` 已同步命名/额外卡/Side/饼图；`docs/core/ARCHITECTURE.md` 已改为代理到 8788；`docs/core/WEB_CHECKLIST.md` 增加代理编码、JS 验收、数据库锁三节。

### 2026-11-03 00:15 饼图收尾（并行对话）
- 改动（已提交并 push）：`bot/statistics_portal.html`、`bot/top100_pie.py`、`bot/deck_pie.py`、`bot/statistics_dashboard.py`；提交 `85e4625`、`8ded776`、`298fade`、`96078c3`、`2303664`、`e19216c`。
- 部署：已部署到 `/opt/ygobot`（scp + chown + 服务器 `py_compile` + 重启三服务）；线上 8787/8788 health 200。
- 验证：线上 API 检查 `inner=8`、observed 未识别 0；饼图图例点击 混沌 后玩家表 `before=100 → after=24`、`#deck=混沌`；页面/QQ 版式证据见 `reference/deck-pie/evidence/`。
- 收尾修正：大类有效人数 <3 的（如耀圣 1 人）并入 `其他`，不再单独成为内环；图例 summary 点击按“包含该大类”筛选玩家表。
- 未完成/阻塞：`series_naming` 的 `pending active` 仍有约 9333 个历史构筑，collector 会周期性报“待初始化 1428”并停止自动增量；命名后 roster 30 秒缓存不失效（玩家页旧数据），本次靠重启清掉，代码未修。下一步需决定是否 `--scope active` 初始化，或修 `refresh_series_names`/缓存失效键。
- 证据：`reference/deck-pie/evidence/web-final.png`（版式早于最后一次外环取图规则 `2303664`）、`local-qq-band3.png`、`local-check.txt`；服务器 DB 备份 `data/backup/manual-20261102-2310-before-series-init.sqlite3`、`data/backup/stat_builds-20261102-2325.json`。

### 进行中：2026-11-02 23:55 观战第二出口 IPv4（辅助 ENI + EIP，等停机绑定）
- 目的：单 IP 观测 8 路时曾整段被封（11-01 00:21–01:43 共 **82 分钟全静默**；14:41–15:11 全 0 包，同账号换手机热点即恢复 → 封的是**出口 IP**）。计划准备第二个出口 IPv4，先做 **8+2** 实验：只把这 2 路挪到 IP2，若正常存活＝平台按 IP 计数（加 IP 有效）；若同样 0 包静默＝按账号/身份计数（不要再买更多 IP）。通过后再考虑 4+4 分摊与单 IP 熔断。
- 平台侧事实（只读核对）：`tiramisu.moenext.com` / `tiramisu.moecube.com` / `api.moecube.com` / `sapi.moecube.com` **均无 AAAA**（只有 `::ffff:` 映射），游戏服 `8.133.202.71` 为 IPv4；服务器无全局 IPv6（仅 `fe80::`）。→ **萌卡只能看到 IPv4，加 IP 只能是 EIP（IPv4）**，IPv6 这条路不存在。
- 实例事实（以控制台为准）：`ecs.e-c1m1.large` 2C2G，**包年包月**（到期 2027-11-02），公网 IP 是**固定公网IP** `101.201.108.188`、3 Mbps 按固定带宽；元数据 `eipv4` 会把固定公网IP 也报成 EIP，**别再用元数据判断 IP 类型**。固定公网IP 不可解绑/迁移，但与辅助 ENI 上的 EIP 可以并存（EIP 绑 ENI 不走"实例不能有固定公网IP"那条限制）。
- 已创建、**尚未绑定**：辅助 ENI `eni-2ze5kffxb893arlor8an`（名称 `eni-20261102`）；VPC `vpc-2ze6ys6x6hz5tqavn6lz0`、vSwitch `vsw-2zehvlaxncsrjmd9bzx77`（172.26.240.0/20）、可用区 `cn-beijing-h`；安全组 `sg-2ze94z9lkxhpii6karie`（`ygobot-egress-only`：入方向 0 条，普通安全组出方向默认放行、未写显式规则）；源/目的检查开、随实例释放开、无辅助私网 IPv4、无 IPv6。
- **阻塞**：控制台明确报"当前实例 i-2ze4ox9vlo8yajgg2dm2（规格: ecs.e-c1m1.large）**不支持热插拔**，请先停止实例后再进行绑定弹性网卡操作"。→ 绑定必须停机。
- 待执行顺序：① 控制台**标准停止**（勿用节省停机；包年包月停机后固定公网IP 保留、IP 不变）→ ② 弹性网卡 → 绑定 `i-2ze4ox9vlo8yajgg2dm2` → ③ 启动 → ④ 买 **按量付费 EIP**（华北2 北京、按使用流量、10 Mbps；按量 EIP 绑辅助网卡收"公网 IP 保有费"，包年包月 EIP 不收）→ ⑤ 绑到该 ENI 的**主私网 IP** → ⑥ 系统侧：`/etc/netplan/60-eth1.yaml`（按 MAC 匹配、静态 IP、**不向主路由表装默认路由**）+ `ip route add default via 172.26.255.253 dev eth1 table 100` + `ip rule add from <私网IP> table 100` + rp_filter/arp 调整 → ⑦ 验证 `curl --interface <私网IP> ifconfig.me` 返回新 EIP。
- 回滚：删 `/etc/netplan/60-eth1.yaml` → `netplan apply`；EIP 解绑/释放；ENI 解绑/删除。最坏情况只影响 eth1，不影响 eth0/SSH/线上服务。
- 停机前已核对自动恢复：`ygo-collector` / `ygo-web` / `ygo-qq` / `nginx` / `docker` 均 `enabled`，`napcat` `restart=always`；唯一需人工盯的是 NapCat 可能需要重新扫码。
- 停止窗口记录：23:50 时 `active=2 / waiting=20`，collector 于 23:47:57 被并行对话重启，10 分钟观察期到约 23:58（期间 4 路/30 秒）；观察期结束后会按 20 秒间隔把 waiting 拉起来，**越晚停 active 越多**。
- 代码侧只做、未部署：`watch.py` 连接处（`asyncio.open_connection`，约 1870 行）加 `local_addr` 选出口；节流改"每 IP 一套 gate"；单 IP 连续 0 包熔断 15–30 分钟；metrics 按 IP 分记。**不要**起第二个 collector（同账号 u16Secret 会互顶、且重复录同一局）。

### 已部署：2026-11-02 23:27 8787 前置 nginx（限流 / 超时 / 路径白名单）
- 动机：8787 原来直接暴露 `ThreadingHTTPServer`，无速率/连接上限、无读写超时，扫描器和慢速连接能占满 2C2G 并拖累录制。
- 变更：apt 装 **nginx 1.24.0**；`/etc/nginx/sites-available/ygobot` + `/etc/nginx/snippets/ygobot-proxy.conf`；`config.json` 的 `share.bind_host` `0.0.0.0`→`127.0.0.1`、`bind_port` `8787`→`8789`，**`public_base_url` 与链接格式完全不变**；删除 `sites-enabled/default`（80 端口不监听，安全组也没开）。
- 只放行 `/stats/*`、`/s/*`、`/health`、`/`，其余 nginx 直接 404（与 share.py 自己的 404 集合一致）。
- 限流：页面 10r/s burst 30、`/statistics/api/` 5r/s burst 20、每 IP 连接 20；`client_header_timeout 10s`（挡慢速头）、`proxy_read_timeout/send_timeout 120s`（不切断 8–18s 慢查询）、`proxy_buffering off`（大 ZIP 不落盘）、`server_tokens off` + `proxy_hide_header Server`。
- **关键点**：`proxy_set_header Host $http_host`，且**不加** `X-Forwarded-For`——`statistics_portal.py:531` 用 Host+转发头判定“本机 owner 入口”，改写 Host 会让匿名请求被当成 owner。
- `tools/healthcheck.py` 同步改（`98099df9…`，备份 `.bak-20261102-2327`）：端口检查 `(8787, 8789, 8788)`，并加 `http_ok('http://127.0.0.1:8787/health')` 抓“nginx 在、上游挂”的 502。`check` 干跑 `issues: []`。
- 顺手 `config.json` 644→600（原文件与备份都是 644，属既有问题）。
- 验收：nginx/上游 health 均 200；`/wp-admin.php`、`/.env` 404；真实 token 首页/`api/roster`/`deck-naming` 均 200；坏 POST 返回 400（非 403）；分享页 200；非空 ZIP 200 / 10216B / `PK` 头；80 并发探测 65×429；外网 `8787/health` 200；真实用户（180.163.28.109）的 `cards-report` 200。
- 资源：nginx 三进程合计约 13MB RSS；available 819MB。
- 影响：切换窗口 23:25:28–23:25:30（约 2 秒）；重启 collector 丢掉当时在录的 4 局（用户已同意）。
- 回滚：`systemctl stop nginx` → config 改回 `0.0.0.0`/`8787`（备份 `config.json.bak-20261102-2325`）→ `systemctl restart ygo-collector`。
- 未做：iptables 限流（已被 nginx 覆盖）、80 端口（用户选择不开）、HTTPS/域名（仍缺，`docs/core/KNOWN_ISSUES.md` 保留）。
- **提交**：`a0d83d7`（4 files changed, 62+/1-），已 push `master`。内容：`tools/healthcheck.py`、`deploy/nginx-ygobot-site.conf`、`deploy/nginx-ygobot-proxy.conf`、`.gitattributes`（新增 `*.conf text eol=lf`，防止 Windows 检出把 nginx 配置变成 CRLF）。
- **提交时机**：等并行对话静默满 10 分钟（末次活动 00:39:39，判定 00:49:42）后再提交；提交前工作区已只剩本对话 3 个文件，未触碰他人改动。
- **README 同步（2026-11-03 01:30）**：仓库 `README.md` 顶部新增「云端部署（2026-11 起）」段（nginx 8787→8789、限流/超时/白名单参数、配置在 `deploy/`、巡检按三端口 + `/health` 判），提交 `c4c9635` 已 push。工作区 `readme.md` 状态表同步：加「公网入口」行，健康改为 8787/8789/8788（该文件不在 git，无需提交）。

### 已部署：2026-11-02 23:45 双环卡图饼图（大类单图/混沌按卡组、内环文字移除、双列折线）
- 3 个文件：`statistics_portal.html`（`99e98f60…`）、`top100_pie.py`（`ab651274…`）、`deck_pie.py`（`530b8292…`）；`statistics_dashboard.py` 仍是 `3540686f…`。重启 web/collector/qq，8787/8788 health 200。
- 备份：`.bak-deploy-20261102-2300`、`.bak-band-20261102-2305`、`.bak-lines-20261102-2320`、`.bak-final2-20261102-2340`。
- 卡图规则：`inner[].band_image` 只在“外环卡组数 ≤3”时给出——这类大类用**同一张卡图从 0.30R 铺到 0.94R**（三幻魔/烙印/耀圣/魔女术/巳剑等）；混沌这类外环卡组很多的大类 `band_image=None`，内环用大类图、**外环每个卡组各用自己的图**；`其他`/`未识别` 仍每卡组占满内外环。
- 内环文字：按用户要求**全部移除**（此前“无垢大艺术”等被截断），大类名称只保留在图例/QQ 顶部图例。
- 外圈标签：左右两列、按扇区边缘 y 排序，折线“径向→横向”接入；当前 53 个外环全部有名称+百分比，行间不交叉。
- 外环卡图：`outer[].image` 取**除内饼外数量最大的组合**（不限是否达到大类阈值）——`烙印混沌`→烙印、`烙印星辰`→星辰、`混沌闪刀`→闪刀、`时黑闪刀`→闪刀；`band_image` 只在整组外环图完全相同时启用（耀圣/刻魔/巳剑/魔导等），混沌/烙印/三幻魔等混用图保持逐卡组。提交 `96078c3`、`2303664`。
- 命名数据：用户把「欢聚友伴」加入 `ignore_fields` 后重跑 `series_naming --scope latest --apply`；最新 API `inner=12`、`outer=53`，未识别 1（命名页未识别 3），已无「欢聚友伴」。命名前 `stat_builds` 备份 `data/backup/stat_builds-20261102-2325.json`（3.9MB）。
- **缓存坑（玩家页全是未识别的根因）**：命名只改 `stat_builds`，不改变 30 秒查询缓存的数据版本；玩家页一直拿到命名前的旧 roster（65 个 null），命名页是 fresh（2 个 null）。命名后必须重启 `ygo-web`/`ygo-collector`；本次重启后 roster null 1、命名页 null 3，已对齐。
- 提交：`85e4625`、`8ded776`、`298fade`、`96078c3`、`2303664`，均已 push `master`。

### 2026-11-02 23:15 构筑超时/分享链接失败：备份+命名重算把库压满
- 现象：23:02:55 机器人回“构筑图生成中…”→ 23:03:12“构筑生成超时”→ 23:03:14“分享链接暂时生成失败”。
- 根因（不是机器人代码）：同一时间另一对话在跑 **手工全量备份**（`sqlite3 .backup` → `manual-20261102-2310-before-series-init.sqlite3`，499MB，约 12 分钟）和 **`series_naming --scope latest --apply`**（1426 个构筑重算，持写事务）。
  - 备份的长读事务让 **WAL 从 12MB 涨到 323MB**；写事务（`create_link`）拿不到锁 → 分享链接失败（实测 `BEGIN IMMEDIATE` 要等 12.65s），建图链路整条被拖过 40s → 构筑超时。
  - 2 核机器 load 一度 **7.5**（备份 23% + collector 19% + web 14% + naming）。
- 处置：等备份/重算结束后写锁立即空闲；随后做了一次 `wal_checkpoint(TRUNCATE)`，**WAL 308MB → 0MB（44s）**，写锁恢复 0.000s；load 回落到 3.5；三服务 active、8787/8788 200、`healthcheck check` 无 issue。
- 期间 23:12:32 并行部署把 collector/qq 停过一次，23:13:20 前后已重新拉起（agent 状态 `message_received` 正常）。
- 防复发：`tools/backup.sh` 改为 `nice -n 10` 跑，并在备份后补一次 `wal_checkpoint(TRUNCATE)`（失败不影响备份）；`docs/core/OPERATIONS.md` 增加“手工全量备份注意事项”。
- 可选项（未做，等用户定）：构筑任务 40s 超时是否放宽；`create_link` 遇到 `database is locked` 时给“统计库正忙，约几分钟后重试”的明确提示。

### 已部署：2026-11-02 21:55 QQ 假在线故障恢复 + 巡检增强
- 现象：21:39–21:52 群里/私聊发「统计」无回应；`get_status` 仍返回 `online:true`，但 NapCat 日志和群里/私聊服务端历史都停在 **21:38:58**，机器人 `message_count` 始终 0。
- 根因：**QQ 会话在 21:38:58 失效（被踢/会话过期），NapCat 未感知，形成“假在线”**——能查历史、报在线，但消息进不来；重启 `ygo-qq` 无效。
- 恢复：`docker restart napcat` 后快速登录失效、转二维码；21:50 左右用户扫码授权，21:51:47 群里消息恢复接收，21:51:49 私聊「统计」→ 21:51:49「正在生成统计链接，约几秒…」→ 21:51:51 链接（**新的“先提示后结果”链路线上实测通过，2 秒**）。
- 巡检增强（`tools/healthcheck.py`，已 scp + `py_compile` + 线上干跑）：新增 QQ 探针（OneBot WS 只读查询，不发送任何 QQ 消息），三类告警：
  `QQ 未登录（需要扫码）`、`QQ 接口无响应（OneBot 未连接）`、`QQ 可能假在线（长时间没有新消息）`（10:00–24:00 且连续 4 小时无任何群消息，正文带“最近 X 小时/监控 N 个群”）。新增 `healthcheck.py check` 干跑：只打印 issues，不重启、不发通知（实测 0.57s、当前无 issue）；模拟未登录/接口不通/静默三种情况均正确产出告警。回滚备份 `/opt/ygobot/tools/healthcheck.py.bak-`（8025 字节）。
- 排查方法留档：`docker logs --tail N napcat` 看最后一条“接收”；`get_group_msg_history`/`get_friend_msg_history` 看最新消息时间；`qq-diagnostics.jsonl` 的 `message_count`。三者同时停住 = QQ 侧断，不是机器人代码。

### 已部署：2026-11-02 21:10 统计提速 + 网页/机器人“正在运行”提示
- 代码已 scp 到 `/opt/ygobot`、`chown ygo:ygo`、服务器 `py_compile` 通过；本地与线上 11 个文件 sha256 一致（`statistics_recording_filters/recording_names/match_identity/card_report/extra_report/card_names.py`、`service.py`、`statistics_busy.js`、`statistics_theme.css`、`statistics_portal.py`、`statistics_portal.html`）。
- 提速（口径不变，只改读取路径）：录像筛选默认页不再预读全部 `stat_card_facts`（只有带卡片条件才读）；卡表查询去掉回表的 `copies>0`（表级 CHECK 已保证）；对局证据只按本次 digest 读、不再全表 LIKE；卡片统计把逐构筑/逐卡查询改成临时表 + IN 子查询（facts 用行值 IN）；额外卡统计不再逐行探测临时表；卡名合并索引按来源指纹缓存。
- 索引（2026-11-02 21:07 建，写前备份 `data/backup/manual-20261102-2107.sqlite3`，360MB，quick_check ok）：`stat_card_facts_digest` 59.0MB、`stat_card_facts_extra` 62.4MB；`ANALYZE` 已跑（20.9s）。回滚只需 `DROP INDEX`。
- 实测（同时 8 局在录，cache-buster 冷查询）：`ygo-web` 8788：recordings 19.2→**1.85s**、card-report 20.3→**3.8s**、cards-extra 17.2→**4.2s**、matrix 3.4s、roster 2.1–3.4s。公开 8787（统计查询与录制同进程，抖动大）：recordings 约 **4–7s**、card-report 8–18s、cards-extra 4.5–8s；30 秒缓存命中约 0.16s。
- 公开页仍比 8788 慢，根因是查询跑在 collector 进程里与 8 路录制抢 GIL/2C。下一步若要继续压，应把 `statistics_proxy` 从“进程内 portal”改成转发到 `127.0.0.1:8788`（未做，属架构改动）。
- 网页提示：新增 `bot/statistics_busy.js`（包一层 `fetch`，卡图/静态资源不计入），**只用页内状态文字**：给页面上可见的 `[role=status]`「正在…/查询中…」补转圈（`.busy`），请求结束移除；**没有浮层**（顶部进度条/底部“已 N 秒”胶囊已按用户要求删除，`d987738`），同一页面最多一处提示，没有状态文字的页面不显示任何东西。12 个统计页在 `<head>` 接入，并加 `?v=20261102b` 绕开旧缓存（`a632bcd`，`?v=` 只在服务端页面标签上做，未覆盖并行对话的页面内容）；玩家排名/卡组分组/核对页补“正在读取…”文案。静态文件按请求读盘，公开页已生效（脚本 sha256 `8386615d…`，2865 字节，无 `.sb-pill`）。
- 机器人提示：慢命令先回一句再异步发结果——统计链接、录像、前百饼图、使用量、单卡流向、前百构筑（`SLOW_COMMAND_HINTS` + `_slow_text_job`，120s 超时）；构筑图/历史/查价的既有提示不变。单测 `test_group_without_at` 已按“先提示后结果”更新。
- 验证：本机 HEAD vs 改动 A/B，recordings（默认/卡条件/未抽到/对手卡）、card-report（默认/单卡/组合）、cards-extra、matrix 输出 hash 全部一致（仅 `dashboard/roster` 多出未提交的 `deck_pie` 字段，属并行对话功能）；统计相关单测与 HEAD 基线同结果（3 项旧失败仍为旧失败）。
- 浏览器验收：本机临时 8799 + headless Edge，最终版截图 `.tmp-perf/shots/no-overlay-portal.png`、`no-overlay-cards.png`（只有页内「正在读取当前榜单…/查询中…」转圈，`overlays:0`、`busyCount:1`）；早前带浮层的 `portal-loading.png`、`cards-report-busy.png`、`one-indicator-*.png` 只作过程记录。
- 并行对话冲突：21:08:46 他们用“HEAD 干净版”覆盖过 `bot/service.py`，把机器人提示冲掉；21:10 已恢复为 HEAD+提示版本并核对 sha256。**后续若再次整体覆盖 service.py，会丢这 6 条提示，部署前先 `grep SLOW_COMMAND_HINTS`**。
- 附带发现（非本次改动）：`ygo-web` 启动时 `draw_analysis_worker` 线程 `import msvcrt` 失败（Windows 专用模块），每次重启打一条 traceback，主服务不受影响。
- 提交：`5a2c7f3`（21 个文件，含 `statistics_busy.js`、`tools/statistics_indexes.py`）+ `d987738`（去掉网页浮层，只留页内状态）+ `a632bcd`（页面引用加 `?v=` 绕旧缓存），均已 push `master`；并行对话的 `bot/deck_pie.py`、`bot/statistics_portal.html` 未纳入。
- 稳定性（2026-11-02 21:39–21:44）：sshd 新增 `/etc/ssh/sshd_config.d/99-keepalive.conf`（`ClientAliveInterval 30`、`ClientAliveCountMax 6`、`TCPKeepAlive yes`，`sshd -t` 后 reload，旧会话不受影响）；本机 `C:\Users\12783\.ssh\config` 给 `Host ygo` 与 `Host 101.201.108.188` 加 `ServerAliveInterval 30/CountMax 3`（备份 `config.bak-20261102-2141`）。服务器装 `fontconfig` + `/etc/fonts/local.conf`：`sans:lang=zh` → `Noto Sans CJK SC`（`fc-match` 已验证），`fc-list :lang=zh` 可用；清过一次 `~/.cache/matplotlib`。**注意** matplotlib 3.6 不把 `.ttc` 计入家族名（`findfont('Noto Sans CJK SC')` 仍回落 DejaVu），项目全部用 `FontProperties(fname=...)` 显式路径，实测渲染正常（FT2Font glyph「构」=20887）。

### 已部署：2026-11-02 21:10 卡组命名重写 + 组合编辑 + 三层饼图
- 代码已 scp 到 `/opt/ygobot`、`chown ygo:ygo`、服务器 `py_compile` 通过；`bot/service.py` 用“原服务器版本 + 仅本次 series 钩子”的干净版本，未把本地其他对话的 service 改动带上线。
- 三个服务已重启并验证：`ygo-collector` / `ygo-web` / `ygo-qq` 均 active；8787/8788 health 200；公开 `/stats/<token>/statistics/deck-naming` 已确认包含「组合编辑」（29606 字节页面）；公开 `/api/roster` 已返回三层 `deck_pie`。
- 生产 DB 已备份：`/opt/ygobot/data/backup/manual-20261102-2058-before-series-naming.sqlite3`（376MB）。
- 人工名作废完成：`manual_builds=0`、`stat_manual_decks=0`；auto_series 1064 + 补跑 active 44；页面最新一场 game1 覆盖 74/84 人（88%），10 人低于 8/4 阈值保持未命名；无 manual/reference 被误改。
- 命名范围已改为“每人最新一场的 game1 构筑”（与玩家页同口径），服务增量走同一条 `latest_views` 路径；`store.refresh_series_names` 默认 latest + replay_root。
- 已推送提交：`d647573`、`5ed80fd`、`92ca043`、`be7aafd`、`944d2c9`（均已 `master -> master`）。只提交本次相关文件；其他对话未提交改动仍在工作区。
- 饼图最终形态（2026-11-02 22:00）：两环纯色（回归颜色）；内环=主大类（按“混该字段的卡组名多少”排序），外环=具体卡组名；外圈引线标名称+百分比；外环扇形与文字都带 `pointer-events`/data-deck，点击会写入下方卡组筛选并重绘玩家表（之前卡图版 `fill=none` 导致点不中，已修）。网页和 QQ 同口径。
- 组合编辑：成员卡支持勾选/全选后批量删除；关键词字段已移除；卡片输入改成输入即出下方候选（与卡片统计一致），候选深色字/省略/限宽。
- 最新提交：`32fc64d`（饼图卡图/外环点击、成员多选删除），已 push。
- 仍未同步：QQ `top100_pie.py` 还是上一版独立三环，未改成“内外环父子对齐 + 代表卡图”；网页已生效。
- 重启记录：为部署强制重启 `ygo-collector`；部署时 `active_observations=8`，用户明确同意截断不录像；后续又为命名范围/饼图/组合编辑多次重启 collector 和 web。
- 下一起点：观察 1–2 天自动增量是否把新 game1 都命名；真实手机验收三层饼图；历史构筑是否 `--scope everything` 统一另定；QQ 饼图是否跟进。

### 2026-11-02 20:30 功能测试收口
- 报告：`D:\pythons\qq-replay-bot\TEST_REPORT.md`；截图证据 `D:\pythons\qq-replay-bot\test-evidence\README.md`；提交 `1a5cead`。
- 网站 7 个主页面全部通过：玩家排名、卡片统计、额外卡、卡组胜率、录像筛选、卡组命名、构筑与对局。
- 下载链路：YDK 648B/71 行；单场 ZIP 3 个录像；筛选 ZIP 131 个条目；单局样本 200、magic `yrp2`。
- 链接权限：有效 200；过期/撤销 410；不存在 404；`/statistics/access` 403。
- QQ 首批 8 条均有回复：帮助、统计、历史、构筑、录像、查卡、禁限 OCG 卡名、禁限表 OCG；构筑图/历史走势图/查卡图用户确认收到（一条漏写卡名是格式提示，补测已过）。
- 订阅完整写法通过：订阅、我的订阅、推送、静默、取消订阅；已清理测试数据。
- 运维：三服务 active；8787/8788 health 200；手动备份 94MB gzip 校验通过；通知测试 SMTP 发送一次成功。
- 修复：健康巡检启动窗口误报 `c61a92e`；订阅缺省全部+静默 `fb27d88`；历史图 Linux 中文字体 `1db7ce4`；前百饼图/使用量/单卡流向中文字体 `600793d`。
- 加载情况：`ygo-qq` 20:29 已重启加载字体修复；`ygo-collector` **未重启**（避免中断在录对局）。
- 阻塞：8787 生产重启回归（测试时 8 局在录，用户选择手动）；PushPlus 未配置（只有 SMTP_*）；剩余 QQ 命令用户选择跳过。
- 性能观察：8 局在录时 collector CPU 约 109%、可用内存约 266MB；`recordings`/`card-report` 首查 13–25 秒，功能正常但偏慢，未做性能重构。
- 未复测：只写 `订阅 "玩家名"` 的默认行为（代码/单测/部署已过，QQ 里没有再发一次）。
- 旧单测存在既有失败/过时断言，报告已注明，未当作本轮通过证据；本地工作区仍有其他聊天的命名改动，未触碰，不要整体 `git add -A`。

### 本会话（云端迁移后）完成并验证
- 公开统计页开放「卡组命名」：`/stats/<token>/statistics/deck-naming`，GET/POST 走 `statistics_proxy`，写库仍由 `StatisticsPortal.post` 校验（owner cookie + `X-Deck-Naming` + 同源 + 4KB）；审计 `data/logs/deck-naming.log`。
- 旧录像索引改为后台线程，不再挡 8787 启动；批量索引跳过竞技排名联网查询（`YGOPRO_SKIP_ARENA_RANK=1`）。
- 统计接口缓存：`_cached_query_reply` 改为 30 秒数据版本桶；recordings/card-table/cards-extra 命中后毫秒级；`safe_replay_file` 快路径去掉逐文件 resolve。
- 8787 重启 `EADDRINUSE`：Linux 下 `allow_reuse_address = os.name != "nt"`（`bot/share.py`）。
- 卡图：网页构筑页改走 `cdn.233.momobako.com/...jpg!thumb2`（约 3.2KB/张，41 张约 128KB），失败回退 super-pre；机器人构筑图按同顺序下载到 `/opt/ygobot/ygopro/pics`；不再依赖本地 `pics`。
- 先行卡卡号 `<101307061>` 取图 404：`page_ui`、`card_search`、`statistics_local_cards` 统一去尖括号。
- 构筑图中文方块：`deck_image._font` 增加 Noto CJK 路径；服务器已有 `NotoSansCJK-Regular.ttc`。
- 统计页下载 ZIP 无反应：`share.py` 曾把统计 token 当分享 token 取玩家名（`None["player"]` 断连）；已按 `parts[0]=='s'` 限定，并透传 `Content-Disposition`；前端等待 8s→120s。
- 卡名数字：`data/card-library.json` 必须存在（`{"ygopro_root":"/opt/ygobot/ygopro"}`），否则只读百鸽表，异画号（如 14558128 灰流丽）显示数字。
- 导航高亮：`statistics_nav.js` 支持 `deck-naming` 且按 `endsWith` 匹配带 token 的路径。
- 本地卡图方案已放弃：服务器出站 3M 不适合发图，外链 CDN 更快；`pics` 为空是正常状态。

### 关键提交（GitHub ink9dye/qq-replay-bot，master）
- `ced1714` 云服务器迁移（Linux 部署脚本、启动器兼容、HTTP 分享地址）
- `b0975e1` 公开卡组命名；旧录像后台索引；索引跳过排名查询
- `2a7e6ae` 统计提速：路径快查、接口缓存、链接有效期可配置
- `76b2710` 先行卡尖括号、导航高亮、Linux 端口复用
- `258a740` 统计页卡图双源；构筑图 Linux 字体与在线补图
- `05a8f57` 构筑页缩略图 + CDN 预连接
- `5f83928` 修复统计页 ZIP 下载（文件名透传）
- `c61a92e` 健康巡检重启窗口误报
- `fb27d88` 订阅只写玩家名时默认全部+静默
- `1db7ce4` 历史积分图 Linux 中文字体
- `600793d` 前百饼图/使用量/单卡流向中文字体
- `1a5cead` 功能测试报告与截图证据

### 已知问题 / 待办
- 自动卡组识别约 51–52/100；按「字段计数 + 组合包含」重写已在本地完成（见顶部"待部署"节），等部署后替代旧规则并作废旧人工名。
- 异地备份未配置（本地每日 gzip 有；阿里云云备份额度已开、策略未建）。
- 少数卡两个 CDN 都没有（如 2566174），只能占位。
- `cards.cdb` 未更新；本地 cdb 覆盖大部分卡名，新卡靠百鸽兜底。
- 告警当前是 **SMTP**（`/etc/ygobot/notify.env` 只有 `SMTP_*`），PushPlus 未配置；`test-notify` 走 SMTP 成功过一次。
- 8787 生产重启回归未做：测试时 8 局在录，用户选择手动重启；空闲时按 `docs/core/OPERATIONS.md` 回归。
- 性能：8 局在录时 collector CPU 约 109%、可用内存约 266MB；`recordings`/`card-report` 首查 13–25 秒，未做性能重构。
- 未复测：只写 `订阅 "玩家名"` 的默认「全部+静默」行为，QQ 里没有再发一次。
- Side 推断仍不完整：本样本只推测 7 张，直接 Side 记录也不完整。
- 剩余 QQ 命令未真实发送：前百饼图、使用量、单卡流向、前百构筑、随机一卡、猜卡/揭晓（前三者服务层图片已生成并通过无缺字检查）。
- 本地仓库有未提交的命名重写改动（本对话，清单见顶部"待部署"节），不要整体 `git add -A`。

### 部署与运维
- 改代码、文件→服务映射、scp/chown/重启、回滚：见 `docs/core/DEPLOY.md`
- 日常体检、日志、备份恢复、故障处置：见 `docs/core/OPERATIONS.md`
- 架构、端口、数据库表、数据口径：见 `docs/core/ARCHITECTURE.md`
- 功能与权限：见 `docs/core/FEATURES.md`
- 当前问题与清理候选：见 `docs/core/KNOWN_ISSUES.md`

### 文档地图
| 文件 | 用途 |
|---|---|
| `PROJECT_HANDOFF.md`（本文） | 唯一最新交接入口；顶部当前状态与最近变更，下面为历史 |
| `docs/core/ARCHITECTURE.md` | 组件、端口、数据流、DB 表、数据口径 |
| `docs/core/OPERATIONS.md` | 日常体检、日志、备份恢复、故障处置、清理候选 |
| `docs/core/DEPLOY.md` | 改代码流程、文件→服务映射、配置/密钥、回滚 |
| `docs/core/FEATURES.md` | QQ 命令、网页路由、链接权限、卡图卡名 |
| `docs/core/KNOWN_ISSUES.md` | 当前问题、限制、已修复清单 |
| `AGENTS.md` | 工作区约定 |
| `TESTING_PROMPT.md` | 全功能测试提示词（查价除外） |
| `readme.md` | 项目总览与快速入口 |
| `TEST_REPORT.md`（仓库根） | 2026-11-02 功能测试报告 |
| `archive/pre-cloud-2026-11-02/` | 迁移前阶段文档，只作历史证据 |
| `qq-statistics-quota-state.json` | 迁移前预算记录，当前不再限制预算 |

### 常用验收
```bash
systemctl is-active ygo-collector ygo-web ygo-qq
ss -lntp | grep -E '8787|8788|3001'
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/health
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8788/health
free -h; df -h /
```


## 迁移记录：2026-11-02（历史）
- 本地 watch 于 16:21:10 停止后未再启动；本机相关监控、PyCharm、start-all 均不再使用。
- 程序已迁到服务器 `/opt/ygobot`；**当前状态以本文顶部为准**，迁移当时待核对项（进程、8788、分享、config）均已完成。
- 迁移期参考（只作历史）：
  - `deepseek-delivery/一周接管-20261030/W72-迁移交接-20261102/新对话交接.md`
  - `deepseek-delivery/一周接管-20261030/W70-side推断-20261102/说明.md`
  - 根目录旧阶段文档已移入 `archive/pre-cloud-2026-11-02/`


---

# 以下为历史记录（迁移前 / 迁移过程），仅作证据，不代表当前状态


## 最终收口：2026-11-02 14:20（网页 + 公网 + 链接）
- 当前运行：Web 8788 **47892**；share 8787 **18136/53492**；watch **34976/48076**；QQ **8848/41748**（online）；NapCat **6112/2004**。
- 公网分享：**https://ink-y9000p.tail97b750.ts.net**（Tailscale Funnel 固定域名；10 分钟 21/21 探测通过；auth key 已配置）。
- 本轮完成：分享链接 broker（同范围复用、失败重试、撤销/快照修复）；根路径说明页；Tailscale Funnel + 启动公网检查（失败弹 public-status.cmd）；Tailscale auth key 与到期提醒；QQ 启动预热 MuMu；额外卡页面（指标/双方卡组筛选/排序/胜-负）；卡组名包含搜索、可选、范围生效、筛选中状态；识别收紧到 Jaccard 0.85 + 换边核心校验 + 旧低分标签清理；手坑套餐 14 张 + 解牌套餐 13 张 + 遮蒙+陨/泡影+陨预设；行内组合（组合1/组合2）参与统计表；玩家排名卡组类型支持输入/选择；移除前100内战；榜单状态仅保留有效时间；卡图异画号回退；独立访问看板 8790（web-ip-report.cmd）。
- 已知：电脑关机/睡眠/断网不可用；Tailscale 偶发 NoState 需管理员重启；未做重启电脑/24h 端到端压测；auth key 曾在聊天出现，建议稳定后轮换；`test_player_history` 3 项旧文案、share 1 项 fixture、feature65 1 项 Side 推断为既有失败。
- 收口全文与证据索引：`deepseek-delivery/一周接管-20261030/W101-最终收口-20261102/收口文档.md`。


## 最新：2026-11-02 16:15 排队优先级改为"5 分钟窗口内按排名和"
- 规则：开始时间差 **≤5 分钟**视为同一批，批内按双方排名之和更小优先；**>5 分钟**仍按开始时间早优先。
- 实现：`CaptureMonitor.candidates` 先按 `start_of` 排序，再按 `JOIN_PRIORITY_WINDOW_SECONDS=300` 切组，
  组内按 `room_rank_sum` 排序；跨组按时间顺序。
- 测试：`test_watch_priority` 7 项全过（>5 分钟早优先、≤5 分钟排名和、5 分钟切组边界）；相关 67 项全过。
- 部署：`watch.py` `C1554FC0…`→`B77BC3C5…`（备份 `watch.py.bak-20261102-1615`）；待 Stop/Run 加载。

## 最新：2026-11-02 14:30 side 推断改为 support/latent 记忆模型（替换 recent window）
- 目标确认：side 共 15 张；面对特定 tag 只换入其中几张，目标仍是"当前 15 张 side deck"。
- `infer_side` 选择逻辑：
  - 每场记忆 = side_in + 时间 + 对手 tag(`_opponent_deck_type`) + 先后攻；
  - score = max(全局时间衰减和, 1.5 × 同一 tag 的最大加权和)，τ=30 天；tag 只提升置信度，不过滤；
  - 观测并集 copies ≤15 → `full_union` 全保留；>15 → 按 score 取前 15，其余进 `latent_cards`（不删）；
  - 卡片带 `score/confidence/observed_sessions`；返回 `latent_cards`、`selection_basis`、`observed_cards`。
- 回测（2897 目标）：总体 precision 74.8% vs 74.0%、recall 90.8% vs 91.3%；
  copies>15 的 330 场景 precision **73.8% vs 66.8%（+7.0pp）**、recall 94.8% vs 98.9%（-4.1pp）。
  结论：高估场景明显更准，代价是少量稀有卡覆盖；数据密度仍是完整 15 张的主要瓶颈。
- 部署：`bot/statistics_build_detail.py` `0B4A2649…`→`C7F207B7…`（备份 `*.bak-20261102-1425`）；
  测试 `test_side_inference` 5 项全过；**统计网页 8788 需重启后生效**。
- 详细文档：`deepseek-delivery/一周接管-20261030/W70-side推断-20261102/说明.md`

## 最新：2026-11-02 14:20 side 回测结果（recent_window vs 旧全并集）
- 回测脚本：tools/side_backtest.py（只读 data/bot.sqlite3，不写生产）；结果
  W01/join节流接线-20261031/side-backtest-fill2-20261102.json。
- 样本：2894 个可评估的 game1 会话（另有 2078 个因无历史被跳过）；目标场平均用到 6.78 张 side。
- 总体：新 precision **74.5%** vs 旧 74.0%，recall **91.1%** vs 91.3%，选中量 8.35 vs 8.44（几乎中性）。
- 并集按 copies 超过 15 的 329 个场景：新 precision **71.1%** vs 旧 66.8%（+4.3pp），
  recall **97.5%** vs 98.9%（-1.4pp）；说明"选当前窗口"确实减少高估，但会牺牲一点覆盖。
- 频率补足到 15 的变体：precision 更高（74.7%/73.2%）但 recall 更低（90.7%/93.9%），**不采用**。
- 结论：方向正确但收益受数据密度限制；要真正逼近 15 张，需要更多同主卡+额外、完整 session 的样本，
  或直接 side 记录；tag/衰减/遗忘暂不上，避免无证据的复杂化。
## 最新：2026-11-02 14:00 side 推断按"随时间变化"选最近窗口（>15 时收敛到 15）
- 背景：side 会随环境变化；多局并集常 >15，直接展示并集会高估。
- infer_side 现按场次时间从新到旧累加，**最近窗口并集 ≤15** 时作为当前 side；
  窗口内不足 15 张就保持不完整（不猜未观测卡）；若最近窗口自身 >15（噪声/错关联），
  退化为"按时间加权的最大覆盖"选 15。
- 返回新增：observed_cards（全量并集）、omitted_codes、selection_basis（recent_window/coverage）、
  selected_sessions/observed_sessions、observed_overflow；cards 现在是最可能当前 15 张。
- 测试：test_side_inference 4 项（game1 基准、selected 为 game2、不同构筑忽略、18 张并集收敛到 15）全过。
- 部署：bot/statistics_build_detail.py 6BE4F9CB…→0B4A2649…（备份 *.bak-20261102-1400）；
  **统计网页 8788 需重启后生效**（未重启）。
## 最新：2026-11-02 13:45 side 推断改为 game1 基准 delta（高优先级项）
- 依据：主卡+额外完全一致才算同一构筑；game1 是未换 side 的干净基准，game2/3 才含 side。
- 修改 statistics_build_detail.infer_side：候选由 pool - selected 改为 **pool - anchor(game1)**，
  避免 selected 是第 2/3 局时漏掉/误报 side；每张候选新增 observed_sessions；返回 basis='game1_delta'、
  anchor_digest、
eason='observed_game1_delta_not_full_side'。
- 测试：新增 test_side_inference 3 项（selected 为 game2 仍以 game1 为基准、game1 选中同结果、不同构筑 session 被忽略）全过。
- 部署：bot/statistics_build_detail.py 0D69BC1C…→6BE4F9CB…（备份 *.bak-20261102-1345）；
  **统计网页 8788 仍是旧进程，需重启后生效**（未重启）。
- 未做（需回测再定）：tag/先后攻条件、时间衰减、遗忘 latent、置信度 UI、leave-one-match-out 回测。
## 最新：2026-11-02 10:00 start-all 兜底确认 watch 是否真的在跑
- 现状澄清：launcher 本来就会通过 pycharm_link.launch() 请求 PyCharm 执行固定 Run 配置「watch · 全部观战」；
  之前 09:52 的误判是 PyCharm 刚打开、watch 尚未启动的空档。
- 新增兜底：pid_alive/watch_runtime_ok/wait_watch_runtime（读 watch-status.json 新鲜度 + pid 存活，最多等 20 秒）；
  start-all 结束前确认，未运行则打印醒目提示并让退出码为 1；运行则打印确认。
- 测试：test_launcher_watch_check 4 项（新鲜+活 pid、过期、缺失、死 pid）全过。
- 部署：bot/launcher.py（备份 launcher.py.bak-20261102-1000）；不改变"watch 只能 PyCharm Run"的规则。
## 最新：2026-11-01 16:55 修复 None 配置崩溃（切校园网首 Run 报错）
- 现象：TypeError: int() argument ... not 'NoneType' at 
ight_start = int(config.get("night_start_hour", NIGHT_START_HOUR))；
  service 把未配置的夜间键按 None 透传，int(None) 崩溃退出。
- 修复：新增 config_number/config_flag，所有新配置（夜间起止/并发/间隔/抖动、追旧局上限、probation 开关）
  遇到 None/非法值回落默认；watch.py 76A88C37…→（新）；备份 watch.py.bak-20261101-1655；75 项测试过。
## 最新：2026-11-01 16:50 追旧局上限 + 新 IP 观察期 + 静默 IP 统计
- 追旧局上限：startup_catchup_limit（默认 **20**），重启后只追前 20 个"启动前已在打"的局，其余记
  "追旧局已达上限，放弃积压房间"；新开局不受限。优先按既有排队规则（早开局/排名和）。
- 新 IP 观察期：启动或本地出口 IP 变化后 **10 分钟**强制 **4 路、30–35 秒**；期间有失败则再延长 10 分钟，
  0 失败才恢复常规；事件 probation_start / network_change / probation_end / probation_extend。
  probation_enabled 可关；间隔配 0（测试）时自动不启用。
- 静默 IP 统计：join-diagnostics 每条新增 silent_ip；metrics 新增 silent_ip_windows / silent_ip_seconds /
  silent_ip_active（按天重置）；hourly 事件带 silent_ip_seconds。用来把"IP 级静默"从普通 gone 里分出来。
- 测试：新增 ProbationTests、SilentWindowTrackerTests；相关 **75 项全过**。
- 部署：watch.py B61116B9…→76A88C37…、join_throttle 3629591A…→443358DE…、service E03FD6EB…→8F9AA9E9…
  （备份 *.bak-20261101-1650）；待 19:00 Stop/Run。
## 最新：2026-11-01 16:40 所有进场间隔都带抖动（含夜间 30–40 秒）
- 夜间档间隔改为 30 秒 + 0–10 秒抖动（
ight_jitter_seconds 默认 10），进入/退出日志与 
ight_mode 事件都记录 jitter；
- 连续失败暂停时长也加 ±10% 抖动（60→54–66 秒，逐级同理），避免固定节奏；
- 配置新增 
ight_jitter_seconds，service 透传，config.example 同步；
- 测试：NightJitterTests（30–40 区间）+ 相关 73 项全过；
- 部署：watch.py、service.py（备份 *.bak-20261101-1640）；待 19:00 Stop/Run 加载。
## 最新：2026-11-01 16:30 夜间降档 02:00–07:00（并发 4–6、间隔 30 秒）
- 目的：把整夜累计曲线压平（昨夜 00:21–01:43 曾出现 82 分钟全静默窗口，cap 当时只有 8）。
- 行为：进入窗口自动把 gate.max_concurrent 夹到 4–6、min_interval 调 30 秒；07:00 恢复白天并发和间隔；
  每次切换写 watch-events.jsonl 的 
ight_mode 事件并打日志。
- 可配置：
ight_mode_enabled / night_start_hour / night_end_hour / night_min_concurrent / night_max_concurrent / night_min_interval_seconds；
  service.py 已透传，config.example 已写默认值。
- 测试：新增 NightWindowTests（边界 02:00/06:59/07:00/01:59 + 跨午夜）+ 相关 72 项全过。
- 部署：watch.py、service.py（备份 *.bak-20261101-1630）；待 19:00 Stop/Run 加载。
## 最新：2026-11-01 16:20 房龄上限 6→15 分钟（一局通常 ≥15 分钟）
- 依据：用户实测"一局不少于 15 分钟"；原 360s 会把大量仍在中盘的对局跳过。
- JOIN_MAX_ROOM_AGE=900s（可配 join_max_room_age_seconds）；service 透传该键；config.example 已同步。
- 测试 71 项全过；部署 watch.py D32090E2…→（含 900s）、service.py 透传（备份 *.bak-20261101-1620）；待 Stop/Run。
## 最新：2026-11-01 16:10 观战排队优先级（同刻开局按排名和）
- CaptureMonitor.candidates 排序改为：**先按开局时间（更早优先）**；时间相同（同一次发现/同一时刻开局）**按双方排名之和更小优先**；
  排名未知按 100000 排到最后；新增 
oom_rank_sum()（只读内存缓存，不联网）。
- 测试：新增 test_watch_priority 3 项（同刻排名和、早开始压排名、未知排名靠后）+ 相关 71 项全过。
- 部署：watch.py 9B246B0C…→D32090E2…、join_throttle.py E1424228…→（含"间隔为 0 时不加抖动"修复）；待 Stop/Run 加载。
- 备注：抖动只在 min_interval>0 时生效，避免测试/临时 0 间隔被随机拖延。
## 最新：2026-11-01 16:00 watch 配套运行日志（metrics/events/离线报告）
- data/logs/watch-metrics.jsonl：每分钟一条（cap/active/waiting/started/failed/pauses/saved/silent/discovered/secret_age/滚动窗口）；
- data/logs/watch-events.jsonl：结构化事件 startup / pause / breaker_silent / breaker_rate / hourly / shutdown；
- 两个文件单文件超 5MB 自动轮转 .1；采集失败静默，不影响观战。
- 新增 tools/watch_report.py：离线读这两个文件，按小时打增量 + 当前健康提示（--hours 24 --events）。
- 部署：watch.py B695163A…→$((9B246B0C0E044A05E3B2E4FF7FABB09674210280F5FB1134385D7AC62D5AA015.Substring(0,16)))（备份 watch.py.bak-20261101-1600），新增 tools/watch_report.py；68 项测试全过；待 Stop/Run 加载。
## 最新：2026-11-01 15:50 成功率熔断提前到 50%（停 15 分钟）
- watch.py：最近 1 小时成功率 **<50%**（样本 ≥10）→ 暂停进场 **15 分钟**（原来 <30% 停 30 分钟）；每 5 分钟检查一次。
- 配合已有"连续 6 次 0 包 → 停 15 分钟"，在"逐步恶化"阶段就能刹车，不必等全灭。
- 部署：watch.py AD5F0CBE…→B695163A…（备份 watch.py.bak-20261101-1550）；68 项测试全过；待 Stop/Run 加载。
## 最新：2026-11-01 15:31 进场节奏防封：20–25s 抖动 + 45 次/小时配额 + 1 小时成功率熔断（已部署，待 Stop/Run）
- 间隔：20 秒 + 0–5 秒随机抖动（join_interval_jitter_seconds，默认 5），不再固定 20.0 秒。
- 配额：max_joins_per_hour 默认 **45**（0=关闭）；到量后闸门按 block_reason=quota 阻塞，直到最早一次滑出 1 小时窗口。
- 熔断：每 5 分钟看最近 1 小时，样本 ≥10 且成功率 <30% → 暂停进场 30 分钟；另有"连续 6 次 0 包静默关闭 → 暂停 15 分钟"。
- 闸门状态新增 jitter / max_per_hour / block_reason；config.example 已同步。
- 部署：watch.py 3F5E46EC…→7802DE15…、join_throttle.py 06226C61…→E1424228…、service.py D6DB90BA…→D5A0E4C7…（备份 *.bak-20261101-1540）；68 项测试全过。
- 四层：源码✓ / 部署✓ / **加载待 Stop/Run** / 验收=单测。
## 最新：2026-11-01 15:35 降并发到 8 + 30 分钟滚动统计 + 静默关闭熔断（已部署，待 Stop/Run）
- 并发：watch.py 默认 **8**、自动 **6–8**（不再自动升 10/12）；间隔 20s 不变。
- capture-status 新增最近 **30 分钟**统计：join_window / success_window / silent_window / peak_in_flight_window / window_seconds，
  用于"下次被封前 30 分钟的进场次数/失败数/峰值并发"对照。
- 熔断：连续 **6 次 0 包静默关闭** → 暂停进场 **15 分钟**，日志提示"疑似出口 IP 被平台限制或账号被顶，建议换网络/查同账号登录"，
  不再无限撞墙。
- 部署：watch.py E2C75D77…→3F5E46EC…（备份 watch.py.bak-20261101-1535）；相关 73 项测试全过。
- 四层：源码✓ / 部署✓ / **加载待 Stop/Run** / 验收=单测。
## 最新：2026-11-01 15:16 定位"0 包关闭"= 原网络 IP 被平台限制（热点同账号恢复）
- 证据：手机端同账号（冰冷羽毛）可正常观战；原宽带下 14:41–15:11 所有 join 均 0 包/WinError 64，但 secret_age 30s、source=token、账号一致；
  切手机热点后 15:14–15:16 连续 5 次进场全部成功（M#fEjMlXbr/M#LDAKzWcF/M#0DKx259I/M#KKn0htyK 均"已进入观战"），0 失败。
- 结论：**账号正常、凭据正常，是原出口 IP 被平台限制**（同账号热点可用）。之前"房间已结束"的判定是误判，实为服务器静默关闭。
- 当前（热点）：watch 46872，cap=10，active 5、waiting 11、failed 0；share 8787 正常；公网 base 随网络变为 https://020409b07a8644.lhr.life（QQ 动态读取，无需重启）。
- 待办：原宽带冷却 1–2 小时后再 1 路试探；动态 IP 可重启光猫换 IP；固定/CGNAT 只能等或继续热点；回宽带先低频率 5 分钟再恢复。
## 最新：2026-11-01 15:20 追启动前已在打的对局（join_preexisting=true + 中途局不计失败）
- 原因：join_preexisting=false 会在启动时跳过所有已在列表里的对局，导致幻影骑士团无语靴/N星尘/混沌梓龙等"启动前已开打"的场次漏掉。
  该开关原本是防"启动瞬间扑 14 个中途局→平台限制约 17 分钟"（join_throttle 注释）。
- 改法：config.json watch 段 join_preexisting=true、preexisting_join_min/max=20/40（错峰，不瞬间扑）；
  JoinGate.finished(..., startup=True)：中途局进不去只释放槽位，**不计失败、不触发暂停**；watch 对启动快照里的房间打
  启动前已在打的对局已结束/不可观战：…（追中途局，不计失败）。
- 覆盖范围：所有匹配目标（watch_names + top100 自动 + direct_rooms），不只是三个名字。
- 部署：watch.py 02717D49…→F97C9CFA…、join_throttle.py F39C381B…→06226C61…、config.json 备份 config.json.bak-20261101-1520。
- 测试：test_join_throttle 新增 startup 用例 + watch 相关 65 项全过。
- 四层：源码✓ / 部署✓ / **加载待 Stop/Run** / 验收=单测；重启后旧局按 ≤3 次/分钟追，避免启动爆发。
## 收口：2026-11-01 11:18 功能开发暂停，进入维护
- 用户决定：P11 本机加速收口，不再补公网 token 测试；P13 暂缓；P14 全项挂起；不再主动开发新功能。
- 当前运行：watch **45336**（watch-status 正常）、share 36932（8787 `share_only=true`、`share.lock` 已持有）、web **49316**、QQ 43860 online；`share-public-base` 正常；top100 v4250 not stale；active 6、saved 206、cap 12。
- **P11**：card-report 8.97/7.67s → **0.904/0.707/0.763s**，浏览器首屏 3.45—3.92s → **1.36—1.9s**；build-detail **0.65—0.71s**；groups/card-metrics/recordings 不变。公网首次/YDK 未测，用户接受收口。证据 W51。
- **D27**：独立 share + QQ 公网 base 完成；8787 由 share 进程提供，QQ 10:25 日志已读到 `https://...lhr.life`。
- **P14**：核心 owned 关窗两次通过，普通 QQ 未误杀已由用户确认；start-all 合并代码已部署但未真实跑；外部 NapCat 分支未运行时验证。全项未完成，挂起。
- **P13**：7 项接口已拍板；collector/m3_client/outbox/真原子/start-collector 为骨架；B1—B4 未迁，collector 未启动，`m3.enabled=false`。明确暂缓，不算完成。
- **P12/P15/P06**：P12 采集侧 8/8，QQ 气球/人工登录待自然发生；P15 独立 share 完成，免费隧道地址会变，接受“重新发统计”；P06 命名库替代；P07 删除、P08 取消。
- 维护边界：不再主动改代码；不启动 collector、不切 B1；保持 share 窗口；重启电脑后先 `start-share.cmd`（或 start-all）再开 watch；QQ 登录/扫码仍需人工。

## 最新：2026-11-01 10:22 share_service 持有 data/share.lock（已部署，等用户重启 share）
- bot/share_service.py：main() 用 StartupLock(ROOT,'share.lock') 包住整个运行期；锁被占用时打印"已有分享服务运行"并 **exit 4，不 bind 8787**；
  退出/异常时 finally 释放锁。start-share.cmd 与切换脚本都走 python -m bot.share_service，因此重复启动同样被锁挡住。
- 测试：test_share_service 新增 3 项锁测试（占用不构造服务、inline 仍拒绝、运行期持锁且退出释放）→ 该文件 7 项全过；
  test_share_startup 4 项失败是**另一条线的 launcher 改动**（10:19 起 qq.lifecycle_mode 默认 supervisor、main 走 supervisor 分支跳过 launch_services），与本次 share_service 无关。
- 部署：bot/share_service.py EB1CECB9…→8D29185A…（备份 share_service.py.bak-20261101-1030），生产 parse ok。
- 现状：share 15648 已由用户关闭、8787 暂时无监听；watch 45336 正常。待用户 start-share.cmd 一次后，新进程才会持有 data/share.lock。
## 最新：2026-11-01 10:10 QQ 读独立 share 的公网 base（service.py，已部署，等用户重启 QQ）
- service.py：share.mode=process 或 share.tunnel_owner=share 时 **QQ/watch 不再建自己的隧道**；
  self.share.public_url_provider 改为读 data/share-public-base.json（share_service.read_public_base + config public_base_url 回退）。
- 只接受**非本机/非内网的 https**；文件缺失/过期（>300s）/损坏 → 回退 config；回退也非法则视为未配置（不会生成 127.0.0.1 假链接）。
- 启动日志：读到后显示 公网地址：已读取分享服务的 https 地址（独立 share 进程）：https://…；"统计"/"录像" 链接随之为 https。
- 测试：新增 test_service_public_base 7 项 + 相关 86 项全过（文件存在/缺失/损坏/过期、local 拒绝、链接 https）。
- 部署：service.py 8B07DEFC…→C2576602…（备份 service.py.bak-20261101-1010）；生产 import/reader 验证：
  
ead_external_public_base 返回当前 https://ba9ca50aa1b7c1.lhr.life。
- 边界：**未重启 watch**（45336 正常）、未动 share（8787 = 15648、roles=["share"]）、未启动第二个 share；QQ 由用户重启。
- 回退：share.mode="inline" → Stop/Run watch；QQ 重启后回到 config 的 public_base_url 逻辑。
## 最新切换：2026-11-01 18:38 公网分享改用 cpolar
- 原来实际是 localhost.run SSH 隧道，不是 cpolar；现 `share.tunnel_mode="cpolar"`，cpolar 路径 `D:\cpolar\cpolar.exe`。
- 新公网：**https://48096f4b.r12.cpolar.top**；base 自动更新。本地 8787 health 200。
- 验证：/s/5Y... 200（284ms）、/s/iH7... 200（94ms）、ZIP 200（17,120B，937ms）。watch/QQ 未动。
- 备份 config.json.bak-20261101-183752；回退恢复配置并重启 share。cpolar 免费版仍随机子域，进程重启可能换。
- 47879 SSH 状态端口不再使用；看 data/cpolar-state.json、logs/cpolar.log。证据 W73-cpolar切换-20261101/说明.txt。

## 最新修复：2026-11-01 18:35 分享新 token 404 + 隧道再次掉线
- 根因1：share 只读 Store 启动时 BEGIN 固定快照，QQ 新写入 share_links 不可见；get_link 现在每次 COMMIT/BEGIN 刷新。
- 根因2：localhost.run 免费隧道约8分钟掉一次，a472... 已失效；重启后新 host **604543cd4bf124.lhr.life**，base 自动更新。
- 验证：本地/公网 5Y...、iH7... 均 200；旧 host 失效。
- 源码 store.py；watch/QQ 未动；证据 W72-share快照-20261101/说明.txt。
- 免费隧道仍会换 host；要根治需 Tailscale Funnel/Cloudflare Tunnel/付费域名 + 发送前 health 预检。

## 最新事故：2026-11-01 18:15 公网分享 no tunnel（18:18 已恢复）
- 本地 8787 /s/<token> 200；公网旧 lhr.life 502。原因：localhost.run 免费隧道 registration_timeout，base 指向失效旧主机。
- 已授权清理旧 share/tunnel 重复链并重启一条 share 服务（watch/QQ 未动）；18:18 恢复 ready=true，hostname **a472f002881eb5.lhr.life**，base 自动更新。
- 同一 token 新 host：/s/... 200、/zip 200；旧 host ccdaee... 已失效。机器人重新查询会用新 base。
- 证据 W71-share隧道-20261101/说明.txt。

## 最新部署：2026-11-02 卡图加载加速
- 根因：百鸽新 CDN 单图约25s，旧代码在单线程 Web 同步下载且15s超时；缺一张图卡住全站，构筑图灰块（307067 实为 101307067）。
- Web：本地命中加 max-age=86400；缺失立即404+后台8线程下载；build-detail prefetch；前端重试30次再回退新CDN；CSP 放行 CDN 图片。
- 机器人：service 生成前 wait_for 30s，后台超时60s。已缓存 101307067；混沌梓龙构筑页 broken img=0，生成图完整。
- 源码 local_cards/portal/service/build.js；8788 48184→**9672**。机器人 service 需 QQ 重新加载才用 wait_for；watch/share/QQ 未主动重启。证据 W70-卡图加速-20261102/说明.txt、chaos-build.jpg。

## 最新部署：2026-11-02 饼图颜色唯一且相邻拉远
- 之前 HSL 黄金角在 37 类时色相过近，看起来像重复；现按 total 均分色相槽位，用与 total 互质步长打散（37 类 step=15，相邻差约146°），饱和/明度分档。
- 实测 37 个扇区 37 个唯一 fill；扇区/图例同色。只改静态 statistics_portal.html，8788 未重启（48184）。
- 证据 W69-饼图颜色-20261102/说明.txt、pie-colors.png。

## 最新部署：2026-11-02 饼图恢复全量文字标签
- 之前外置标签只显示 ≥2%，1 人小类（1/56≈1.8%）无文字；现改为 fraction>0，37 个扇区全有“名字 人数”。
- 桌面隐藏完整图例，避免重复；手机仍保留两列图例；底部提示恢复“点击扇区筛选”。
- 只改静态 statistics_portal.html，8788 未重启（48184）；截图 W68-恢复饼图标签-20261102/pie-labels-restored.png。

## 最新部署：2026-11-01 15:35 卡组相似度阈值 0.80→0.75
- 阈值降到 0.75（领先差 0.05）；命中 27→41 人，新增 pppooo/戏言杀手/黯星mot/HNXHY/N星尘/playerQ/岩永琴子た/不叶城/久远/灯笼冰精/灼热的记忆/帕梅拉/麻烦了/Aissdeem。
- 圣徒黑魔导混沌：仅七修 0.831（已识别）+地表 manual；其他类似黑魔导构筑 0.25—0.43，降阈值仍不命中。鹰身亚马逊仅血魔者 manual。
- 结论：这两个卡组需核心卡/archetype 匹配，不是继续降阈值；证据 W67-阈值再降-20261102/说明.txt。
- 源码 statistics_deck_labels.py；8788 41536→**48184**；deck_labels 6、deck_naming 15 过。

## 最新部署：2026-11-01 15:50 构筑取主卡局，不被 Side 局覆盖
- 根因：latest_views 只按 recorded_at 取最新视角，麻烦了 #2 选中同场 Side 局 f2bb（未分类），漏掉主卡局 b28c（磁石地均）。
- 修复：按 session 选最新一场，优先 game_no=1；无主卡局才回退最新；match_identity 补 observed_session_id；deck_naming 复用同一选择。
- 验证：麻烦了构筑详情选中 a0aff51c / b28c5ffd / 磁石地均 / game 1；main 23 卡种 42 张、extra 15。
- 测试 deck_naming15、card_report15、portal9 过；8788 49832→**49300**。证据 W65-构筑问题-20261101/说明.txt。

## 最新部署：2026-11-01 15:30 玩家排名删除“来源”列
- 表头/行内删除来源（observation_kind、recorded_at），表格 5→4 列；排名、竞技分、最新构筑、查看保留。
- 只改静态 statistics_portal.html，8788 未重启（39872）；浏览器验证 4 列表头、无 JS 错误。证据 W64-删来源列-20261101/说明.txt。

## 最新部署：2026-11-01 15:20 卡片数据同名合并
- card-report 结果按卡名去重，保留最小 code（异画 identity 已合并，直接去重）；471→421 行，无同名重复。
- card-search 候选按卡名去重：灰流丽只回 14558127；输入 14558128 也归一到 14558127。
- 卡图/构筑原始卡表不改；只改统计展示与搜索候选。测试 card_report 15 过。
- 源码 statistics_card_report.py、statistics_card_names.py；8788 49832→**39872**（一次）。证据 W63-同名合并-20261101/说明.txt。

## 最新部署：2026-11-01 15:10 局面全不选=空结果
- 修正“全不选=不限”：前端零勾选发送 phase_none=1；card_report 置 selected=[]，recordings 置 rows=[]，返回 0 样本。
- 直接 API 无 phase 且无 phase_none 仍为“不限”，兼容旧链接；ZIP 下载同参数生效。
- 验证卡片统计 0 行；录像 0 视角/0 胜/0 已知；测试 card_report15、recording_filters8、portal9 过。
- 源码 cards_report.js、statistics_card_report.py、statistics_portal.py、recordings.html、statistics_recording_filters.py；8788 26364→**49832**（一次）。证据 W62-局面空结果-20261101/说明.txt。

## 最新部署：2026-11-01 14:50 局面多选加“全选/全不选”
- 卡片统计、录像筛选局面 fieldset 均加“全选/全不选”按钮；type=button，不误提交。
- 全不选=四项取消；现有口径仍为“不勾选=不限”，需要子集时先全不选再勾目标。
- 两页浏览器验证：全不选 [False×4]、全选 [True×4]，无 JS 错误。只改静态 HTML/CSS/JS，8788 未重启（26364）。
- 证据 W61-局面全选-20261101/说明.txt、recordings.png。

## 最新部署：2026-11-01 14:35 录像筛选加载 2.8s→0.9—1.35s
- 录像筛选慢点：每玩家调用 catalog（53次≈1.1s，重复全表 stat_views/evidence/metadata）；snapshot 无条件 series 注解≈0.6s。
- 改为 catalog_many 一次批量（legacy 按玩家隔离、首局文件按 digest 缓存）；无 series 参数时跳过 series 注解。
- profile 2.788→1.338s；生产 HTTP 2.8—4.4s→**0.918/0.958/1.354s**。输出不变，录像相关测试 8+9+10+7+6 全过。
- 源码 recording_names/filters.py；8788 30620→46056→**26364**（两次）。证据 W60-筛选提速-20261101/说明.txt。

## 最新部署：2026-11-01 14:10 局面多选统一，默认全勾选
- 录像筛选局面由原生多选下拉改为和卡片统计相同的四项复选 chips；两页默认四项全选，重置也全选。
- 卡片统计旧 #seat=first/second 先清空再勾对应两项；录像隐藏 select 与复选同步，供参数/下载复用。
- 只改静态 cards_report.html/js、recordings.html，8788 未重启（30620）；两页浏览器 4/4 勾选、无 JS 错误。证据 W59-局面统一-20261101/说明.txt、phase-chips.png。

## 最新部署：2026-11-01 13:55 矩阵范围可调，默认前200内战
- 矩阵页新增我方/对手范围（前100/前200/全部），默认 200/200；与录像筛选一致。
- /api/matrix 与 /api/matrix-cell 接入 parse_ranges + scoped_query；勾选“双方前100”时强制100，避免400。
- 当前默认口径 134 视角/67 唯一小局；页面无 JS 错误，切100/勾选前100内战正常。
- 源码 statistics_matrix.html、statistics_portal.py；备份 *.bak-20261101-13xxxx；8788 29892→**30620**（一次重启）。portal 9、rank_scope 4 全过。证据 W58-矩阵范围-20261101/说明.txt。

## 最新部署：2026-11-01 13:45 网页移除“系列”筛选/分组/标签
- 玩家排行删“含系列卡片”；单卡详情删“我方/对手含系列”；投入删“含系列卡片”；卡组分布改单卡组模式、删系列列/成员标签/系列证据；命名删系列行；复核删系列文案。
- 后端/API/DB 的 series 字段保留但前端不再展示/传系列筛选；默认口径不变。导航“卡组胜率”保持。
- 只改静态 HTML/JS，8788 未重启（29892）；9 个页面浏览器无“系列”字样、无 JS 错误。证据 W57-移除系列筛选-20261101/说明.txt。

## 最新部署：2026-11-01 13:05 “系列胜率”更名“卡组胜率”
- 用户澄清：矩阵页实际比较卡组，不应叫系列胜率；不删除系列筛选。
- 11 个 HTML 的导航/矩阵标题统一改为“卡组胜率”；页面统计与接口不变。
- 只改静态 HTML，8788 未重启（29892）。验证：/statistics/matrix title=卡组胜率、导航=卡组胜率、正文无旧词。
- 证据 W56-卡组胜率更名-20261101/说明.txt。

## 最新部署：2026-11-01 12:35 删除左侧分布；饼图 35 色去重
- 左侧“已观察构筑分布”整块删除（完整图例已覆盖），layout 改单列；删除对应 JS 渲染与说明。
- 饼图颜色由 20 色循环改为按索引 HSL 生成，实测 35 个图例色 35 个唯一 RGB，无重复；未识别仍灰。
- 只改静态 statistics_portal.html，8788 未重启（29892）。证据 W55-删除侧栏-20261101/说明.txt、pie-new-colors.png。

## 最新部署：2026-11-01 12:15 左侧分布条按最大类归一
- 原条宽用 covered_players(53) 作分母，8 人类只占 15%、1—3 人几乎看不见；改为相对人数最多的一类：100%/37.5%/25%/12.5%，最小 4%。
- 条高 5→7px，hover 显示“X 人 · 占已观察 53 人的 Y%”；说明补“仅显示前 10 类”。只改静态 statistics_portal.html，8788 未重启（29892）。
- 证据 W54-分布条-20261101/说明.txt、distribution.png。

## 最新部署：2026-11-01 11:55 饼图小占比卡组名补全
- 桌面饼图外置标签仍只标 ≥2% 的主要类别，避免重叠；新增完整图例（4 列/手机 2 列），包含全部 35 类，1 人/1.9% 的小卡组也有名字。
- 图例项做成卡片（浅绿底/边框/圆角），hover 明显、选中项绿框；带颜色点/名字/人数/占比，点击与扇区联动；底部提示「点击图例或扇区筛选玩家」。只改 static statistics_portal.html，8788 未重启（29892）。
- 证据 W53-饼图标签-20261101/说明.txt、pie-legend-final.png。

## 最新部署：2026-11-01 11:35 卡组相似度阈值 0.85→0.80
- 现逻辑：manual 优先，否则主卡+额外加权 Jaccard；原阈值 0.85/领先 0.05，现 **0.80/0.05**；Side 不参与、不绑定玩家。
- 审计：0.85 命中 14 人 → 0.80 命中 20 人；新增 舞会、鲇、KCI、七修、Saiyaren、greenhand1234；最低领先约 0.084，无并列。
- liberal 最新仍是 manual 60混沌pk；4fd 历史构筑（digest 3418cac4…）用构筑详情验证已自动显示 60混沌pk（相似度 0.875，0.80 阈值命中）；其他更早变体仍可能 <0.80。
- 源码 statistics_deck_labels.py；备份 *.bak-20261101-11xxxx；8788 49316→**29892**；deck_labels 6 + deck_naming 15 全过。证据 W52-命名逻辑-20261101/说明.txt。

## 最新部署：2026-11-01 11:05 P11 card-report <1s、build-detail <1s
- card-report：selected facts **一次查回**按 (code,partition) 聚合，不再逐卡 facts；构筑卡数一次 GROUP BY；默认无系列/对手筛选跳过 series/对手全表。口径不变。
- 服务端 card-report：W50 4.51/4.23s → **0.904/0.707/0.763s**；浏览器首屏 **1.36—1.9s**；原改前 8.97/7.67s。groups 0.67—0.92s 不变。
- build-detail：**0.652—0.712s**（profile 0.835s），已 <2s；未改 build_detail。之前浏览器 3.9s 是单线程被卡图/PT 排队。
- card-metrics 2.37/2.86s、recordings 2.34s（第二次 8.78s 噪声）不变；PT 365ms 200；卡图 53/1 个 404；公网 token 过期待新 token。
- 源码：top100.py（annotate_series 开关）、statistics_card_report.py；备份 *.bak-20261101-10xxxx；8788 31112→43916→**49316**（本轮两次重启，如实记录）。测试 card_report 15、top100 11、portal 9 全过。证据 W51-card-report-build-20261101/说明.txt。

## 最新部署：2026-11-01 10:40 P11 加速 card-report（确定收益）
- card-report 逐卡扫 stat_card_facts 是热点：760 次 facts 约 5.4s。改为本次选中视角临时表 + facts(selected_table)，只查这些视角；口径/分母/序列化不变。
- 服务端 HTTP：**8.97/7.67s → 4.51/4.23s**；进程内 10.8→4.6s。groups 0.69、card-metrics 2.3、matrix 0.8、recordings 2.3（波动，不算优化）。
- 首屏：cards-report 不再 await groups；card-metrics groups 延迟到首屏后；隔离浏览器卡片统计 3.45/3.92s、单卡详情 2.86s、录像 2.34s（第二次 7.05s 噪声）。
- PT：pt-history 365ms 200；卡图 53 请求/1 个 404（101307045），本机全走本地 /statistics/card-image。
- 公网：现有 /stats token 已过期，未生成新 token，**公网未测**。
- Python 清单：card_identity.py / statistics_card_report.py / statistics_portal.py；备份 *.bak-20261101-103438。8788 两次重启 42292→29264→**31112**（第一次加载后修缩进再重启，如实记录）。证据 W50-P11全链-20261101/说明.txt。

## 最新部署：2026-11-01 10:05 安卓端适配第一批（静态，未重启）
- 审计：Chromium Android 模拟 360×800 / 412×915（Pixel 7 UA），10 个页面；所有页面 `scrollWidth==viewport`，无整页横向滚动。
- 全站：viewport-fit=cover、安全区 padding、text-size-adjust:100%、≤640 输入 16px、按钮/详情 44px、弹窗 100dvh、多选列表 150px、宽表“左右滑动”提示。
- 玩家排行饼图窄屏改为自适应饼 + 手机图例（隐藏外置标签/百分比），360 宽完整可读；扇区点击保留。
- 构筑详情“下载源录像”20→40px；排行 <40px 点击区 44→0、输入<16px 3→0；构筑 <40px 16→0；录像输入<16px 8→0；命名 <40px 100→0。
- 未做/下一批：卡片详情 360 的 chart-line 内部仍越界（412 正常）、原生 select multiple 改 chips、录像说明折叠、真机刘海/手势区复核。
- 只改静态 HTML/CSS/JS，生产备份 `*.bak-20261101-10xxxx`；8788 未重启（**42292**）。证据 W49-安卓适配-20261101/说明.txt、evidence/audit.json 与截图。

## 最新部署：2026-11-01 09:45 机器人前百构筑统一卡组识别路径（源码已部署，待 watch/QQ 加载）
- 旧机器人 `deck_naming.latest_views` 直接读最新 stat_views/stat_builds，不看来源是否还在、被排除、首局继承与名字库相似度；把 11 人算成幕帘猫（其中多人最新录像源缺失），web 实际 2 人。
- 改为复用 `statistics_deck_naming._latest_views`（eligible_views + 首局继承 + stat_manual_decks manual/相似度），`service._top100_deck_text` 传 replay_root；CLI/机器人返回字段不变。
- 验证：机器人新 43 个有效玩家与网页排行 deck_type **0 差异**；“猫”从 11→2（洛琪希・米格路迪亚 #29、Kochiyaol #64）。
- 四层：源码 deck_naming.py/service.py 已部署 + 备份/hash；**加载✗（未重启 watch/QQ，运行中的机器人仍旧模块）**；8788 未动（42292）。
- 证据 W48-卡组单一路径-20261101/说明.txt。

## 最新部署：2026-11-01 09:31 玩家排行应用相似度卡组名
- 问题：命名页 `给点机会` 已显示 `60三幻魔太阳神（相似度 0.974）`，玩家排行仍“未识别”。
- 原因：排行走 `statistics_dashboard.population`，只读构筑自身 deck_type，未应用 `stat_manual_decks` 相似度；命名页走了。
- 修复：dashboard 在 latest_views 后调用 `labels_for_builds`，与命名页同规则（manual 优先，否则相似度命中写 deck_type/label_source/label_score）。
- 验证：生产 roster 给点机会 → `60三幻魔太阳神/manual_similarity/0.974`；浏览器排行行显示该名；前100 命名 vs 排行 **100/100 一致**。
- 四层：源码 1 文件；备份 `*.bak-20261101-09xxxx` + hash 一致；加载 web 40172→**42292**；watch/QQ 未动。证据 W47-排行相似度-20261101/说明.txt、evidence/ranking-fixed.png。

## 最新：2026-11-01 09:10 D27 切换完成，share.mode=process（8787 已交给独立 share 服务）
- 切换工具执行成功（证据 data/logs/switch-share-mode-20261101-090949.json，ok=true，11 步全 OK，无回退）。
- 配置：share.mode=process、share.tunnel_owner=share；备份 config.json.bak-20261101-090949（改前 sha C9998F78…，改后 F78E4116…）。
- 进程：share_service 50496→25160（venv shim→实际进程）→ ssh 隧道；watch 40232→45336（watch.py --unified，share 角色被 share_external 抑制）。
- 8787：
oles=["share"]、share_only=true、**无 watch_pid**；8788 正常；伪造 /stats/、/s/ 均 404；真实 stats token 200。
- 公网：data/share-public-base.json = https://ebdf99ef309f33.lhr.life（每 15 秒刷新，public /health 200）。
- watch-status：pid 45336，≤10 秒刷新；capture-status 正常写入（重启后 discovered 1/waiting 1，尚未产生新录像，等目标开局）。
- 回退：share.mode="inline" → Stop/Run watch；关掉 share 窗口即可。
- 注意：watch 以 --unified 运行，watch-status.roles 仍含 share（实际不监听 8787），launcher 的 watch_roles 会看到 share,watch；不影响当前运行。## 最新：2026-10-31 22:20 进场诊断（拆 gone/noreplay、记录房龄与收包）+ 无观战过滤（已部署，等 Stop/Run 加载）
- watch.py：每次进场记录 data/logs/join-diagnostics.jsonl（room/packets/room_age/in_board/outcome/drop）；
  控制台对非 saved 结果打 [进场诊断] 一行；capture-status 新增 noreplay_observations、gone_silent、gone_stale；
  过滤 options.no_watch=true 的房间。
- gone 拆分：结果时房间已不在列表 → gone_stale（排期太晚/被关）；仍在列表但 0 包被关 → gone_silent（口令/会话/局间）。
- 并发同前：起点 10、自动 8–12、间隔 20s、失败暂停 60→300。
- 测试：直接 64 项 + workflow 映射 18 模块全过；解析/生产 import 通过。
- 部署：watch.py 9664544C…→38F32C21…（备份 watch.py.bak-20261031-2220）。
- 四层：源码✓ / 部署✓ / **已加载**（用户 22:24 Stop/Run，watch_pid 20540→53176，cap=10，watch-status 新鲜，新计数已出现）/ 验收=单测。
- 夜间结果（11-01 08:05）：04:38 cap 升 10 后稳定 3.5 小时；05/06/07 三个整点小时 failed=0、成功率 100%、录像 56/46/45；近 2 小时新录像 97；top100 已恢复 v4154；无重启。前半夜 00:20–01:40 静默关闭窗口待查。
- 加载后观察：`join_preexisting=false` 会把启动时已在打的对局过滤掉，所以刚启动 `discovered=0` 是正常；等目标玩家开新局后开始计数。
## 最新：2026-10-31 22:10 并发起点 10、自动范围 8–12（源码已部署，未加载）
- 边界：watch 20540 未重启、QQ/8788 未动、`share.mode` 未切。
- `watch.py`：`JOIN_CONCURRENT_DEFAULT 12→10`、`JOIN_CONCURRENT_CEILING 25→12`；floor 8、间隔 20s、失败暂停 60→300 不变。
  自动调参范围变为 **8–12**（10 跑稳后才自动到 12；饱和且 0 失败才 +2，失败/暂停 −2），不再允许冲到 25。
- `config.example.json`：watch 节流示例改 10/20/3/60，注明并发自动 8–10。
- 依据：朋友反馈"10 但不一定是硬上限"；我方 4 小时 241 个采样 cap 恒为 8、in_flight 峰值 6 → 10 个槽大概率也用不满，限制在 20s 间隔与房间供给。
- 测试：test_join_throttle/test_watch_rank_window/test_share_startup **49 项全过**；workflow 映射 18 模块（watch_core）全过。
- 部署（备份 `*.bak-20261031-2200`）：watch.py `8B0FBC7B…`→`A4287D45…`、config.example.json 同步。
- 四层：源码✓ / 部署✓ / **加载✗**（watch 20540 仍跑 17:32 的 12/25 代码，实际 cap=8）/ 验收=单测；明早 Stop/Run 生效。

## 2026-11-02 13:5x 日志/看门狗增强
- watchdog 现在每次记录 roles（launcher/supervisor/qq_service/napcat/share/cloudflared）与端口/心跳；qq-watchdog-events.jsonl 记录进程出现/消失/变化；qq-windows-events.jsonl 抓 Application 1000/1001/1026。
- supervisor 在 qq_process.wait() 后记录 QQ 服务退出 exit=<code>。
- qq_service 增加 sys/threading excepthook，未捕获异常写 qq-service.log；faulthandler 保留。
- 单次测试健康：launcher 10728/55076、supervisor 45336/58028、qq_service 8848/41748、NapCat 61188、share 18136/53492、cloudflared 25668。
- 持续运行：start-watchdog.cmd（当前未自动启动）。
- 这些代码需重启 QQ/看门狗加载；旧进程仍无新日志。

## 2026-11-02 15:5x 统计可见性
- 统计仅白名单群 182479910/371158063，或私聊 1278389701（config statistics.private_users）。
- 其他群/私人：帮助里删除“统计：”行；发“统计”/@统计 **静默不回**（handle_text 返回 None，on_qq_event 跳过发送）。
- 修复了 op 赋值顺序 bug；测试五个场景通过。
- QQ 重启加载。

## 2026-11-02 15:4x 统计群白名单
- statistics.allowed_groups 配置为 182479910、371158063。
- 统计 仅在白名单群返回网页链接；其他群/私聊返回“统计功能只在指定的两个群开放。”
- 已测三群/私聊；QQ 重启加载。

## 2026-11-02 14:0x 构筑卡图 101 别名
- 根因：构筑里基础卡号 307075，实际本地图是 101307075.jpg；picture() 原来只查精确 307075，永远不命中。
- _image_codes 补 100/101 前缀双向候选；picture/wait_for/prefetch 全部使用别名。
- 实测 307075→101307075.jpg、307078→101307078.jpg；以后主卡不再显示 307075 占位。
- QQ 重启加载。

## 2026-11-02 11:4x 前百数字群快捷
- 根因：裸数字在 group_command_text 被过滤（非明确指令/非查卡候选），没进 handle_text。
- 已加 accept_group_top100_number：群内裸数字若匹配当前群+用户的前百构筑列表，直接放行；不要求@。
- 上下文 key 改为 group:<群号>:<用户>，避免不同群/用户串号。
- 列表后 87/88 可直接出构筑；需重启 QQ 加载。

## 2026-11-02 11:4x 构筑卡图等待/公网
- 卡图占位 307078 是 101307078 的尾号；本地文件已存在且有效。原因是构筑图生成时后台卡图尚未落盘，wait_for 只等4秒。
- 已把首次缺图等待改为12秒；已缓存时立即返回。仍无图时才占位。
- 公网 quick tunnel 11:38 正在轮换；11:41 当前 URL /health 200、0.65秒。构筑图已不依赖公网，只 YDK 链接可能短暂不可用。
- 长期稳定需固定域名（named Cloudflare tunnel 或 cpolar 固定域名）；quick tunnel 每次重启 URL 会变。

## 2026-11-02 11:5x QQ watchdog
- 新增 bot/qq_watchdog.py + start-watchdog.cmd。
- 每60秒检查 3001、qq-status state/last_heartbeat_at、bot.qq_service 进程。
- 异常恢复：3001关→拉起 NapCat 登录窗口；3001开但 qq_service 缺→隐藏补起 qq_service；10分钟冷却；不自动扫码/登录。
- 日志 data/logs/qq-watchdog.log，状态 data/qq-watchdog.json。
- 测试 --once --no-restart 正常；当前为手动启动，不自动挂到 start-all（避免首次误判重复起服务）。
- 建议在服务健康后启动；关闭 watchdog 窗口只停它自己。

## 2026-11-02 11:4x 构筑图不依赖公网
- 11:38 构筑失败原因：公网隧道重启，_wait_public_url 8秒超时；新 URL 11:38:50 才生成。
- 已改：无公网也继续生成构筑图；只在 YDK 行提示“公网暂未连接，链接暂不可用”。
- 不再因 share public_base 为空提前返回；构筑图 base64 正常发送。
- QQ 重启加载。

## 2026-11-02 10:5x 卡名双源校验
- 查价前：本地卡库精确匹配 → 百鸽 API 精确匹配（api_has_exact_name）；两边都没有才拒绝。
- 支持标点归一；沉默 本地/API 均无精确卡名，直接拒绝；DD炸药/D.D.炸药、业神 不知火 识别。
- API 校验结果进程内缓存 256 条；百鸽不可用时不阻塞太久（失败即按未知）。
- 拒绝发生在启动模拟器之前；QQ 重启加载。

## 2026-11-02 10:5x 查价卡名校验
- 查价 启动模拟器/搜索前先查本地卡库是否有明确卡名；没有直接拒绝，不再把“沉默”等词当卡名翻页面。
- 支持标点归一：DD炸药/D.D.炸药、业神 不知火/业神-不知火 均识别。
- 拒绝文案：没有识别到明确卡名「…」，请写完整卡名并注明语言。
- 限制：本地卡库没有的新卡会被拒绝；需要时可放宽为“未知卡名+明确语言才放行”。
- QQ 重启加载。

## 2026-11-02 10:53 查价现状快照
- 快照：data/logs/price-status-20261102-105330.json（另有文本 price-status-20261102-105301.txt，文本的端口/最新快照不完整，以 JSON 为准）。
- QQ online pid 12012；3001/8787/8788/16416 均监听；adb 看到 16416 与 emulator-5556。
- 3条预定仍 active：#1 决斗者之力 UTR 目标185、#2 SER 目标200、#3 灾祸 UTR 目标15；旧记录 group_id NULL。
- 下次：#2 10:57:41、#1 11:02:01、#3 11:10:32。
- 最新价格：灾祸 38.7/22（10:38:49）、决斗 UTR 222/208（10:31:39）、决斗 SER 230.5/210（10:20:29）。均未到目标。
- 当前加载：QQ 服务 09:44 启动；10:00 后的语言/同卡合并/临时会话/自动模拟器改动未加载。
- 最近成功检查无异常；旧失败 dump 仍在 calibration。

## 2026-11-02 11:2x 语言位置自适应
- 查价/预定 支持语言在开头或末尾：查价 日文 DD炸药、查价 DD炸药 日文 都解析为 name=DD炸药。
- 可与罕贵组合：查价 日文 DD炸药 UTR；预定同理。
- 实测通过；QQ 重启加载。

## 2026-11-02 11:1x 语言别名
- 查价/预定 语言解析统一：简体中文/简体/中文→简中；日语/日版→日文。
- 页面返回语言也做归一，避免“简体中文 vs 简中”误判。
- 实测：查价 时间黑魔术师 UR 简体中文 → name=时间黑魔术师, rarity=UR, language=简中。
- QQ 重启加载。

## 2026-11-02 11:0x 同卡预定合并查询
- 调度发现某预定到点，查询同名/同罕贵/同语言的全部 active 预定，只调用一次 jhs_watch。
- 新增 --reservation-ids 1,2,...；jhs_watch 对同 key 只查一次，结果按每个用户目标价分别判断/私聊。
- 检查完成后同组所有预定的下次时间一起更新，避免同卡重复访问集换社。
- 结果 key 补 language；私聊仍带 group_id。
- 测试：重复卡只产生 1 个 target、2 条 reservation；CLI help 正常。
- QQ 服务需重启加载 service；jhs_watch 下次检查自动新代码。

## 2026-11-02 10:5x 预定群临时会话
- 
eservations 新增 group_id（自动迁移）；群内发 预定 时记录来源群。
- 到价通知 send_private_msg 附带 group_id，NapCat 走群临时会话；私聊创建无 group_id。
- 同一卡再次从群预定时更新 group_id；从私聊重设保留已有 group_id。
- 已迁移生产表：现有3条 group_id 为 NULL（旧记录来源未知）。
- 测试：临时库 add/update/private 均正确；notify payload 捕获到 group_id。
- 价格通知由 jhs_watch 子进程发送，下一次检查加载；QQ 服务需重启加载 service/price_reservations。

## 2026-11-02 09:5x 直接查价自动拉模拟器
- 预定检查原本已有 _ensure_price_emulator；现把它接到 QQ 直接 查价 的 _price_quote_blocking 前。
- 设备不在线时：MuMuManager.exe control -v 1 launch → 每 3 秒 adb connect → 最多等 90 秒。
- 配置 price_watch.emulator：manager D:\MuMu
x_main\MuMuManager.exe、adb D:\MuMu
x_main\adb.exe、serial 127.0.0.1:16416、instance 1。
- 实测 adb 设备在线（127.0.0.1:16416、emulator-5556）；platform-tools adb 起 server 会报 Temp\adb.log 权限拒绝，已切 MuMu 自带 adb。
- 直接查价失败会明确回“模拟器未就绪”，不再只报设备离线。
- QQ 需重启加载。

## 2026-11-02 09:0x 前百饼图标签防重叠
- 仿网页 SVG 饼图：扇区外引导线标签，左右两侧分别按纵向排序+17/18px 间距错开，避免碎扇区名字叠在一起。
- 仅 >=8% 扇区在内部画百分比；外部标签“卡组名 N人”，超长截断。
- 使用 PIL 直接渲染 1120×780 PNG，约 0.99 秒、95KB；不再用 matplotlib 自动标签。
- 43 个卡组大类仍全部标注；QQ 需重启加载。

## 2026-11-02 08:5x 日志保留增强
- QQ 服务 stdout/stderr 落盘 data/logs/qq-service.log；supervisor 日志改为完整日期时间。
- bot/qq_service.py、qq_supervisor_service.py 启用 faulthandler：
  - data/logs/qq-faulthandler.log
  - data/logs/qq-supervisor-faulthandler.log
- qq-diagnostics 上限 1MB→8MB，旧文件保留 7→90 天；仍保留 .1/.2 两份。
- bot.log、qq-supervisor.log、qq-service.log 本身不自动截断，持续追加；磁盘占用会增长。
- 仍无法捕获 TerminateProcess/杀进程硬终止，但原生崩溃/未捕获 Python 栈会落 faulthandler。

## 2026-11-02 08:5x 使用量/单卡流向命令
- 使用量 卡名: 前100主卡/备牌/总投入三饼图；总投入已修为0/1/2/3（同名卡主+备最多3）。
- 单卡流向 卡名: 按统计页卡组大类聚合，横向堆叠图显示各大类带1/2/3+张比例，标签=使用人数/大类总人数。
- 新模块 bot/card_usage_pie.py、bot/card_flow.py；commands/service/help已接。
- 数据限制：stat_build_cards 没有 side 记录，备牌饼图占位、总投入暂等于主卡；单卡流向总投入同样主+备合计但当前side=0。
- 实测决斗者之力：74/100有构筑、34/100带卡，44个大类；PNG约190KB。
- QQ 需重启加载新命令。

## 2026-11-02 08:4x 使用量命令
- 新增 QQ 命令：使用量 卡名，输出前100该卡的主卡/备牌/总投入三张饼图。
- 数据口径：当前前100、每人最近14天最新主卡完整构筑；主卡/备牌副本数分布，0/1/2/3+（总投入到4+）。
- **重要限制**：现有 stat_build_cards 没有任何 side 记录，备牌图只能显示“暂无记录”，总投入暂等于主卡；不是伪造 0 备牌。
- 新文件 bot/card_usage_pie.py；commands.py 加 card_usage；service.py 加 _card_usage_reply；帮助加“使用量 卡名”。
- 实测灰流丽：99/100 有构筑，主卡 113 张；主卡 0张43人/1张1人/2张56人；PNG 约 78KB。
- 神碑之泉当前前100无构筑使用，返回 100 人 0 张；玩家 GaIaxiespoor 有记录但不在当前前100。
- QQ 需重启加载新命令。

## 2026-11-01 20:4x 百鸽故障 + 查卡本地兜底
- 20:40 百鸽 ygocdb.com 全站超时（DNS 正常，HTTPS 12 秒无响应），查卡报“接口暂时连不上”。
- 新增本地 YGOPro 卡库兜底：百鸽 OSError 时按卡名 token 搜索本地 cards.cdb/expansions，单结果直接出详情。
- 实测“业神 不知火”本地返回 26326541、完整效果/卡包；多结果会列候选并按用户会话选择。
- 卡图 base64 缓存、双 CDN 回退仍有效。
- 生产 card_search 最新；QQ 需重启加载。

## 2026-11-01 19:2x 查卡图片 base64 加速
- 查卡命中后服务端直接下载/缓存卡图，QQ 发送 base64://，不再让 QQ 端等外部 CDN 拉图。
- 优先本地 YGOPro 卡图；再新/旧 CDN，落盘 data/card-images/<code>.jpg。
- 实测热缓存 0.48–1.3 秒/次；首次冷下载旧卡约 6–12 秒，新卡曾 11.8 秒，之后内存命中。
- 生产 card_search 最新；QQ 需重启加载。

## 2026-11-01 19:15 收口
- P14 真实关窗通过（先 terminated_job,closed_job；NapCat/QQ 消失、3001 关闭、watch/share/8788 存活）；用户自己的 QQ 验收时未运行，待补验。
- 查价 30 组按放宽规则完成：首轮 29/30，第17组单独重跑 3/3，最终 **30/30**；证据 data/logs/quote-30-retry.jsonl、quote-30-final.json。不是一次连续零失败。
- 卡图双 CDN 回退（旧卡 momobako、新卡 cdntx super-pre）；前百饼图 QQ 命令已加，去图例、网页配色。
- OCR 路径已实现但不稳定，未作为生产默认；集换社 API 需 App 加密请求，抓包被 Flutter 忽略系统代理卡住。
- QQ 启动宽限期已改：刚启动 90 秒内 3001 未监听只等待，不计故障/冷却。
- 加载状态：QQ 38976 于 18:22 启动，之后修改的 qq.py/service.py/price_quote.py/help.py/top100_pie.py **均未加载**；watch/share 未重启，页面卡图需 watch 重启。
- 预定：#1 19:43、#2 19:14、#3 19:20，均未到目标价、无暂停。
- 收口说明：W46-收口-20261101/说明.txt。

## 2026-11-01 18:5x 查价 30 组验收完成（放宽规则）
- 固定 30 组：首轮批跑 29/30 最终通过；唯一失败第 17 组「抹杀之指名者」单独重跑 3/3 通过（57.1/54.9/54.6 秒，91.2/88）。
- 按“每组最多 3 次、单组上限 180 秒、最终结果统计”口径：30/30 全部正确。
- 证据：data/logs/quote-30-retry.jsonl（逐次尝试）、data/logs/quote-30-final.json（最终 30 组汇总）。
- 说明：不是一次连续 30 组无失败；第17组是单独重跑通过；第5/16/24组也使用过第2次重试。

## 2026-11-01 16:0x 卡图双 CDN 回退
- 旧卡只在 cdn.233.momobako.com，新卡只在 cdntx.moecube.com/ygopro-super-pre；统一换任一地址都会让另一类 404。
- card_search.card_image_url(code) 按卡号 HEAD 探测并缓存：45141013→旧 CDN，101307004→新 CDN。
- 分享页 <img> 增加 onerror 回退到旧 CDN。
- QQ 查卡需重启 QQ 进程加载；分享页需 watch/share 重启。

## 2026-11-01 14:5x 新卡卡图修复
- 百鸽新卡图已迁到 https://cdntx.moecube.com/ygopro-super-pre/data/pics/<id>.jpg；旧 cdn.233.momobako.com 对新卡返回 404。
- card_search.py 查卡图片、page_ui.py 分享页卡图全部切到新 CDN。
- statistics_local_cards.picture() 本地缺图时从新 CDN 下载一次并缓存到 YGOPro pics/，构筑图不再缺新卡。
- 实测 101307004 已下载到 D:/MyCardLibrary/ygopro/pics/101307004.jpg（121KB）。
- 生产 hash：card_search 7ECA459D466C8820、page_ui C252F19AE10B6B91、statistics_local_cards B582E32E0DD5AFDB；备份已留。
- QQ/watch 进程未重启，待下次窗口加载；网页卡图需 watch/share 重启后生效。

## 2026-11-01 13:12 QQ 命令“前百饼图”
- 新增 前百饼图 命令：bot/top100_pie.py 查当前前100卡组分布，matplotlib 生成带扇区标签、百分比和完整图例的 PNG，QQ 以 base64 图片发送。
- 无参数；带参数提示“直接发送前百饼图即可”。帮助已加一行。
- 真机图片生成验证：有档案 56/100、37 类，PNG 约 250KB，生成约 1.4 秒；QQ 回复对象 CardReply base64 342KB。
- 生产：commands E5357AEDFEFD02ED、service 6F8F48BA0ADB4A86、top100_pie 最新；help 已改。
- QQ 进程未重启，命令待下次窗口加载；网页改动已回滚，statistics_portal.html 恢复原版，未改网页。
- 四层：源码✓ / 部署✓ / 加载✗（QQ 未重启）/ 验收=图片生成+命令解析通过。

## 2026-11-01 13:05 前100卡组分布饼图选项 + 完整图例
- statistics_portal.html 保留原有饼图，增加“收起/展开饼图”开关；图例从仅手机显示改为桌面也始终显示，全部卡组一屏列出。
- 真实浏览器（Edge headless + owner cookie）截图验证：56/100 有档案、37 类、扇区标签与全部图例正常；按钮文字已修正可见。
- 生产 HTML 2BAE675DF762DB53，备份 statistics_portal.html.bak-before-pie-20261101-130019；HTML 每次请求读取，无需重启 8788。
- 未改后端统计口径、未改其它网页模块。

## 2026-11-01 10:2x P14 并入 start-all 默认路径
- 生产 launcher.py 基线 47DCC905，新增 qq.lifecycle_mode：默认 supervisor→bot.qq_supervisor_service；legacy→bot.qq_service。
- supervisor 模式 start-all 顺序：统计网页→share（process）→supervisor→请求 PyCharm watch；不启动旧 bot.qq_service。
- 已有 supervisor 锁复用；旧 bot.lock 仍占用时提示先关旧 QQ 窗口，不双开；不按镜像名杀进程。
- 外部 NapCat 由 supervisor 自己走 external 分支（已有测试），start-all 只负责拉起 supervisor。
- config.example 补 qq.lifecycle_mode 说明。
- 测试：新增 6 项（supervisor/legacy、share 保留、复用、旧 QQ 不双开）；launcher baseline 16 项通过。
- 四层：源码✓ / 部署✓（launcher 844E53B483BDC1A4，备份 *.bak-before-supervisor-*；config.example 已改）/ 加载✗（未运行 start-all）/ 验收=6+16 项 fake popen；真实启动未做。

## 2026-11-01 10:01 P14 真实关窗验收
- 用户手动关旧 QQ/NapCat → start-qq-supervisor.cmd → 登录 → 关 supervisor；本线只读核对。
- 两次运行均在关窗后先 terminated_job,closed_job，再写停止完成；supervisor/NapCat/QQ 子进程全部消失，3001 无监听。
- watch 45336、share 46452/8787、8788 42292 均仍在。
- 未发现项目路径外 QQ.exe，用户自己的 QQ 本轮未运行，该项待有独立 QQ 在线时补验。
- 四层：源码✓ / 部署✓ / 加载✓（真实运行）/ 验收✓（外部 NapCat 分支未触发；用户 QQ 子项待补验）。
- 证据：W45-P14真实关窗-20261101/说明.txt。

## 2026-11-01 09:0x 查价回滚到已知可用版
- 生产 bot/price_quote.py 从实验版 F0A8CDBBB3FBBB59 回滚到 EC9CD5BB8BABBE1D（备份 price_quote.py.bak-20261031-175350）。
- 回滚前当前文件已备份 price_quote.py.bak-before-rollback-*；未重启 QQ，加载待下次窗口。
- 回滚后基础版本较慢，但不再带未稳定的多版本/语言/逐编号实验路径；30 组与 60 秒指标未完成，实验版只留维护副本。
- 四层：源码✓（回滚版）/ 部署✓（生产 hash EC9C…）/ 加载✗（QQ 未重启）/ 验收=基础查价待窗口加载后复验。

## 最新部署：2026-11-01 09:55 分享页下载链接绝对化
- `statistics_samples.js`：`/stats/<token>` 页把所有 `/stats/` 链接写成 `new URL(href, location.origin)`，动态链接用 MutationObserver 覆盖。
- 公网入口打开时导航/YDK/录像 ZIP/单局录像 href 均为 `https://<public>/...`；本机入口打开时为当前本机绝对地址（不伪造公网域名）。
- 只改静态 JS，未重启 8788/share/watch/QQ。公网隧道当前对构筑页返回 502（no tunnel），公网点击验收待隧道恢复；本机 href 已绝对化。
- 若要求“本机打开也强制公网域名”，需 share 注入 public base 并重启 share，本轮未做。
- 证据：W46-公网下载链接-20261101/说明.txt、check_abs.py 输出。

## 最新部署：2026-11-01 09:35 统计分享页文案 + 复制本页链接
- `statistics_build.html`：说明改为“本页展示当前链接授权范围内的构筑与录像；收录期内小局不等于官方完整本月场次。”；按钮改“复制本页链接”。
- `statistics_build.js`：复制改为 `location.href`，`/stats/<token>` 上复制公网 `/stats/...` 链接；本机页复制本机页。
- 分享页录像 ZIP 兜底：fetch 失败/空响应时页面内明确提示，不再跳空白错误页（仅 `/stats/`，8 秒超时）。
- 真实 `/stats/<token>` 验收 8/8：无“本机私有”、文案/按钮正确、复制内容=当前 `/stats/...`；YDK 200；录像 ZIP 分享服务当前返回空响应（curl Empty reply），已显示明确错误，属 share 侧问题，未改 share/未重启。
- 只改静态 HTML/JS，未重启 8788（仍 **40172**）、share/watch（20540）、QQ 未动。证据 W45-统计分享文案-20261031/说明.txt、evidence/stats-share-build.png。

## 最新部署：2026-10-31 21:00 录像筛选 ZIP 增加“总/”扁平目录
- 保留 `<玩家名>/<日期> 第N场/`，同时增加 `总/<文件>`：所有录像在总目录平铺一份。
- 真实 ZIP（奥艺耀圣）29 个唯一录像 → 58 个 .yrp；一级目录 6 玩家 + 总；总内 29 文件。
- 注意包体约 2 倍（ZIP_STORED 双份）；筛选/去重/过期/排除/大小上限不变，X-Replay-Count 仍按唯一录像数。
- 四层：源码 1 文件；生产备份 `*.bak-20261031-21xxxx` + hash 一致；加载 web 4468→**40172**；archive 7 + zip 10 全过。
- 证据：W44-录像ZIP总目录-20261031/说明.txt、evidence/recordings-with-total.zip。

## 最新部署：2026-10-31 20:45 录像筛选 ZIP 先按玩家分文件夹
- 用户要求：多玩家打包后第一层文件夹是玩家名，之后才是日期/场次。
- ZIP 路径改为 `<玩家名>/<日期> 第N场/<录像文件>`；manifest 同步完整路径；筛选/去重/过期/排除/大小上限不变。
- 真实 ZIP 验收（奥艺耀圣 6 名玩家、29 文件）：一级目录为 帕梅拉/灵sama/大开辟/人杰地灵/乾紗凪一番可愛/古贺朋绘，示例 `帕梅拉/2026-10-31 第1场/10-31 1 1 当前#6 帕梅拉 · 奥艺耀圣 vs ...yrp`。
- 四层：源码 1 文件；生产备份 `*.bak-20261031-20xxxx` + hash 一致；加载 web 47936→**4468**；测试 archive 7 + zip 10 全过。回退：备份覆盖后重启。
- 证据：W43-录像ZIP玩家文件夹-20261031/说明.txt、evidence/recordings-player-folders.zip。

## 最新：2026-10-31 20:30 M3 地基（m3_client/outbox + collector 真原子 + start-collector.cmd；源码候选已部署，未加载）
- 边界：watch 20540 未重启、QQ 41520 未动、8788 未动、collector **未启动**、`share.mode` 未切；未切 B1、未写 B3。
- 新增 `bot/m3_client.py`：写前落盘 `data/m3-outbox/<request_id>.json`、200 才删、400 永久删、503/连接失败 1→60s 退避、
  上限 1000（满→`outbox_full`，不回退直写）、启动扫盘/`flush()`/可选 worker；epoch 取 `/m3/mode`（缓存 30s），变化即清旧文件、禁跨 epoch；
  同 request_id 成功过复用结果、队列中不重复入队；不 import sqlite3。
- collector 真原子：`Store.atomic()`（显式 `BEGIN IMMEDIATE…COMMIT`）+ 写方法统一 `_commit()`；`POST /m3/write` 把业务写与
  `m3_requests` 包同一事务，失败整体回滚，重试同 id 不重复写（3 项原子测试）。
- 新增 `start-collector.cmd`（只创建、不启动）。
- 测试：test_m3_client 10 + collector 原子 3 + readonly Store 3 = **21 项全过**；workflow 全量回归（store.py 共享改动→104 模块）**785 项：778 过、1 失败 + 6 错误**，全部为既有环境/依赖问题
  （缺 PIL/matplotlib、`bot.deck_image`/`bot.deck_statistics` 模块名、price FakeUI 字段、statistics_detail population 文案），与本轮 store/m3 无关。
- 全量回归还暴露一处我引入的兼容问题：`test_capture_monitor` 用 duck-type 假对象调 `on_capture_status` 没有 `write_watch_status`，已改为 getattr+callable；\n  `bot/service.py` 重部署 `C0B4B522…`（备份 `service.py.bak-20261031-2040`），相关 66 项复跑全过。\n- 部署（备份 `*.bak-20261031-2030`，verify-deployment 4 件 matches=true）：store.py `8A7C4518…`、collector_service.py `4F492D77…`、
  m3_client.py `4EFE882E…`、start-collector.cmd `B770F34C…`；生产 import 通过。
- 四层：源码候选✓ / 部署✓ / **加载✗**（collector 未启动、watch 仍旧代码）/ 无运行验收。
- 未做（按拍板后续）：stat_batch（B3）、B4 两类 op + 临时豁免标记/直写计数、start-all 接线与 outbox 排队、`/health` 直写计数。
- 证据：`W08.../说明.txt` 第 10 节、`接口评审-M3.txt`（差距已勾选）、`manifest-m3-groundwork.json`、`evidence/verify-m3-groundwork.json`。

## 最新部署：2026-10-31 20:35 玩家排名查实际名次 + 构筑链接配色
- 玩家排行搜索范围扩大到“前100 + 订阅 + 所有已出现玩家”；缺名次先查本地缓存（1 小时）再查官方档案，查到显示数字，查不到才写“排名暂缺”，不再直接写“榜外”。
- 修两个查询 bug：官方档案 `username` 常为 null 导致名次被丢弃；记录名带前后空格时命名页用规范化名查询失败（改用 `source_player` 原名）。
- 实测 `queen`：玩家排行/命名搜索均 **rank=278**；浏览器行显示 278。
- 构筑详情“下载第N局录像/查看当场构筑”原蓝字绿底：改为白字绿底（`.history-row a.download` + theme `a.download`），实测 4 个链接 color rgb(255,255,255) / bg rgb(39,95,69)。
- 四层：源码 9 文件；生产备份 `*.bak-20261031-20xxxx` + hash 一致；加载 web 28032→46920→**47936**；验收 portal 9 + deck_naming 15 + 真实浏览器。回退：备份覆盖后重启 8788。
- 证据：W42-玩家排名查询-20261031/说明.txt、evidence/ranking-search-rank.png、evidence/build-links.png。

## 最新：2026-10-31 20:30 P13 M3 接口定稿（用户拍板 7 项；仅更新文档，未改代码）
- 本轮只改文档：`W08.../接口评审-M3.txt`、`决策与阻塞`（D36）、本文件、`进度台账`；**未改代码、未重启 watch/QQ/8788、未启动 collector**。
- 拍板要点（以此为准）：
  1. **B3 stat_batch**：批量接口，单事务、≤200 条/512KB、3 秒预算、超时 503；worker 整体搬 collector 留后期，B3 首版不搬。
  2. **真原子**：collector 内同一连接显式 `BEGIN…COMMIT`，业务写 + `m3_requests` 同事务；同 request_id 返回首次结果。
  3. **outbox**：公共 `bot/m3_client.py`（watch/QQ/8788 共用），写前落盘 `data/m3-outbox/<request_id>.json`、200 才删、启动重放、上限 1000、1→60s 退避。
  4. **epoch**：`/m3/mode` 唯一开关、调用方 30 秒刷新；epoch 变化清空旧 outbox；禁止跨 epoch 重放。
  5. **不留永久豁免**：B4（deck-naming/stat_manual_decks、set_fact_exclusion）也迁 collector；迁移期临时直写必须在 `/health` 与日志标"临时豁免"；
     **最终验收直连写=0**；不得把"白名单直写"写成"单写者完成"。
  6. **顺序**：B1 链接/订阅/通知 → B2 add_replay → B3 stat_* → B4 deck-naming/exclusions；每批灰度观察 1 天再封直连写。
  7. **生命周期**：start-all 起 collector，顺序 collector→share→watch→QQ；PyCharm 只起 watch 时写请求进 outbox 排队、不自动回退直写；
     另加 `start-collector.cmd`。
- 与现有骨架的差距（实现前必须补，已写进接口评审第四节）：collector 显式事务、`bot/m3_client.py`/outbox、`stat_batch` 契约与 3 秒预算、
  B4 两类 op + "临时豁免"标记/直写计数、`start-collector.cmd`、`/health` 增加直写计数等可观测字段。
- 四层：源码=本轮无改动（骨架 FA8BFE2D 已部署未启动）/ 部署=沿用 / 加载=不适用（未启 collector）/ 验收=无新验收。
- 明早仍先按 W08 `明早-one-window清单.txt` 走 D27（预检→Stop→`切换分享模式.cmd --yes`→检查→失败回退）；M3 实施排在 D27 之后。

## 收口：2026-10-31 20:25 D27 全套冻结，等明早清单（不再改源码/不切 process/不重启 watch）
- watch 20540 未动、QQ 41520 未动、8788 未动、`share.mode` 仍 inline；夜间监控继续跑。
- 明早按 `W08-D27独立share候选-20261031/明早-one-window清单.txt`（5 步定稿）：① 跑 `切换分享模式.cmd` 预检（不带 --yes，确认 8787 仍是 watch 20540）；
  ② 你在 PyCharm 点 Stop；③ 双击 `切换分享模式.cmd --yes`；④ 检查 `data/watch-status.json` ≤10 秒刷新、8787 `roles=["share"]` 且无 watch_pid、
  伪造 `/stats/`、`/s/` 均 404、8788 health；⑤ 任一步失败脚本自动恢复 inline + 重启 watch + 写 `data/logs/switch-share-mode-*.json`。
- 不再需要"先观察一晚"：脚本自身会验证 watch-status，失败自动回退。
- 已就绪未加载的候选源码（明早第 3 步或任意 Stop/Run 生效）：`bot/store.py`、`bot/share.py`、`bot/share_build.py`、`bot/service.py`、
  `bot/launcher.py`、`bot/pycharm_link.py`、`bot/watch_status.py`、`bot/share_service.py`、`bot/collector_service.py`、
  `start-share.cmd`、`tools/switch_share_mode.py`、`切换分享模式.cmd`；全部带备份与 `verify-deployment` 证据。
- 本轮不再改任何文件；证据与四层状态见 W08 目录与 `进度台账` 末条。

## 最新：2026-10-31 20:20 半自动切换脚本（只写源码，未执行切换）
- 边界：watch 20540 未重启、QQ 41520 未动、8788 未动、**share.mode 未切**、未发消息；只在生产跑过一次只读预检。
- 新增 `tools/switch_share_mode.py` + 根目录 `切换分享模式.cmd`（`%*` 透传）：不加 `--yes` 只预检。
  流程＝提示 PyCharm Stop → 轮询 8787 空闲（**不按名字杀进程**）→ 备份 config（hash 校验）+ 写 `share.mode=process`、
  `share.tunnel_owner=share` → 起 `bot.share_service`（只管自己的子进程）→ 等 8787 `roles=["share"]`（quick_tunnel 时再等
  `data/share-public-base.json`）→ `pycharm_link.launch()` 起 watch → 等 `watch-status.json` ≤10s → 验收（8787 share 无 watch_pid、
  8788 /health、伪造 /stats/ 与 /s/ 均 404）。
- 失败回退：terminate 自己起的 share → 恢复 config 备份（hash 校验）→ 重新请求 watch → 写 `data/logs/switch-share-mode-*.json`，退出 1。
- 测试：新增 `tests/test_switch_share_mode.py` **8 项全过**（成功切换、dry-run 不改动、share 启动失败回退、watch 不启动时停自己的 share
  并回退、验收失败回退、默认 stop 只 terminate 自己的子进程、脚本不含按名字杀进程、快捷方式存在）。
- 部署（verify-deployment 2 件 matches=true）：`tools/switch_share_mode.py` `55BD8B91…`、`切换分享模式.cmd` `7D102490…`。
- 四层：源码✓ / 部署✓ / **未执行切换**（`share.mode` 仍是 inline）/ 验收=单测。明早按 `W08/明早-one-window清单.txt`：
  第 1 步 Stop/Run 加载，第 2 步可选跑 `切换分享模式.cmd --yes`。

## 最新：2026-10-31 20:15 share 启动路径（D27 最后一块；源码已部署，未加载）
- 边界：watch 20540 未重启、QQ 41520 未动、8788 未动、**share.mode 未切**、未发消息。
- `bot/launcher.py`：新增 `share_process_mode()` / `split_role_names()`；split 模式两处补缺调用（start_bot 与"观战已运行只补缺"）
  都走 `names=split_role_names(config)` → **process=(share,qq)、inline=(qq) 不变**；ROLE_PROCESSES 顺序 collector→share→qq，
  `request_watch()` 在 ensure 之后 → share 先于 QQ 和 watch。share 窗口标题改"分享"（避免"分享服务服务"）。
- 新增根目录 `start-share.cmd`（`python -m bot.share_service`），给"只开 PyCharm watch"的场景；inline 模式下模块自己拒绝启动。
- 明早步骤写进 `W08.../明早-one-window清单.txt`：第 1 步一次 Stop/Run 加载今晚全部源码（含 watch-status.json 刷新检查），
  第 2 步可选切 process（改 config → Stop/Run → start-all/start-share → 校验 roles=["share"]/无 watch_pid/analysis-refresh 409），含回退。
- 隔离验证（8791，不占 8787、不起真实 share）：verify-8791.py 起临时目录+端口 → `roles=["share"]、share_only=true、
  无 watch_pid、页面 200、analysis-refresh 409、关闭后端口释放`；证据 `evidence/verify-8791.json`，生产 8787 仍是 watch 20540。
- 测试：新增 `tests/test_share_startup.py` **8 项**（process 顺序、inline 只 QQ、缺配置回退、share 已运行不重复、启动失败可见、
  start-share.cmd 存在）+ test_launcher/test_service_roles/test_watch_status/test_pycharm_link 共 **75 项全过**。
- 部署（备份 `*.bak-20261031-2015`，verify-deployment 2 件 matches=true）：launcher.py `47DCC905…`、start-share.cmd `03CE812C…`。
- 四层：源码✓ / 部署✓ / **加载✗**（等明早 Stop/Run）/ 验收=单测 + 隔离 8791 实测。
- 证据：`deepseek-delivery/一周接管-20261030/W08-D27独立share候选-20261031/`（说明第 8 节、明早清单、manifest-share-startup.json、evidence/）。

## 最新：2026-10-31 19:47 watch-status.json 配套（独立 share 前置；源码已部署，未加载）
- 边界：watch 20540 未重启、QQ 41520 未动、8788 未动、未发消息；`share.mode=process` 仍未切。
- 新增 `bot/watch_status.py`：原子写 `data/watch-status.json`（pid/started_at/updated_at/roles/health/watch_entry）；
  `read(max_age=45s)` 对读不到/过期/损坏/已停止/pid≤0 一律 None；`as_health()` 转 8787 兼容形状。
- `service.py`：watch 启动写一次 + `on_capture_status`（每 10 秒）刷新 + 关停写 `stopped`；**不另起循环任务**（避免 run() 的 gather 永不结束）。
- `pycharm_link.watch_status`：先读文件（watch_pid>0 才认），文件无效再回退 8787 /health；无 config.json 直接 None。
  `launcher.watch_roles`：先读文件 roles，回退 8787。→ 明天切 process 后 8787 只报 share 也不会误判。
- 测试：新增 `tests/test_watch_status.py` 6 项（含"8787 只报 share 不算 watch"、"文件过期/损坏/已停止"、"launcher/pycharm_link 文件优先"）；
  连带 test_pycharm_link/test_service_roles/test_launcher **67 项全过**，另一组 8 模块 **63 项全过**。
- 部署（备份 `*.bak-20261031-2005`，verify-deployment 4 件 matches=true）：service.py `75AB6B3B`、launcher.py `D083849D`、
  pycharm_link.py `D16A85FE`、watch_status.py `B3DAFB58`；生产 import 通过。
- 四层：源码✓ / 部署✓ / **加载✗**（watch 仍 17:37 代码，文件明日才产生；加载前 read→None 自动回退 8787，今天行为不变）/ 验收=单测。
- 证据：`W08-D27独立share候选-20261031/`（说明.txt 第 7 节、manifest-watch-status.json、evidence/tests-watch-status-67.log、tests-broader-63.log）。

## 最新：2026-10-31 19:45 D27 独立 share 候选 + D26 collector 骨架 + share YDK（源码已部署，未加载）
- 边界：watch 20540 整夜未动、QQ 41520 未动、8788 未重启、未发消息；本轮只写源码并部署，**加载=✗，等明早用户一次 Stop/Run**。
- **D27 独立 share（候选）**：新增 `bot/share_service.py`（readonly Store + ShareApp/ShareServer + 隧道所有权 +
  `data/share-public-base.json`）；`/health` 报 `service_roles=["share"]/share_only=true`、**无 watch_pid**；
  `/s/analysis-refresh` 在独立进程返回 409（留在 watch）；`share.mode=process` 时 `service.share_external()` 让 watch 让出 8787/隧道，
  `launcher.py` 增加 share 角色并只在 process 模式下启动；回退 `share.mode=inline`（默认，行为不变）。
- **D26 collector 骨架**：`Store(readonly=True, migrate=False)` + `schema_version()`；新增 `bot/collector_service.py`
  （127.0.0.1:8790、Bearer `data/m3-token`、`/health`、`/m3/mode`、`POST /m3/write`、`m3_requests` 幂等、11 个 B1/B2 op、
  `m3.enabled=false` 默认关闭）；**B3 stat_batch 未做**，接口评审见 W08 `接口评审-M3.txt`。
- **share YDK**：`bot/share_build.py` 用 `ydk_filename` 生成 `玩家名 排名 卡组名.ydk`（UTF-8 + ASCII 回退），YDK 内容未改。
- 测试全过：新增 3 文件 12 项 + 受影响面 97 项 + YDK 映射 50 项；日志在 W08/evidence。
- 部署（备份 `*.bak-20261031-1945`，verify-deployment 7 件 matches=true）：share_build 20C93CB7、store 5F9AF154、
  service 2DA20BE4、launcher 9EB3274B、share_service EB1CECB9、collector_service FA8BFE2D；share.py 生产已等于维护副本（D04DB17A）故跳过。
- 已知风险：切 `share.mode=process` 前必须补 `data/watch-status.json`（pycharm_link 依赖 8787 watch_pid 判"已在运行"），否则可能误判。
- 四层：源码✓ / 部署✓ / 加载✗（watch 20540 仍是 17:37 的代码）/ 验收=单测与生产 import 通过，运行行为待明早加载后验。
- 证据：`deepseek-delivery/一周接管-20261030/W08-D27独立share候选-20261031/`（说明.txt、接口评审-M3.txt、manifest.json、evidence/）。

## 最新部署：2026-10-31 19:55 P11 matrix/recordings 拆查询
- 同条件实测：matrix **3.74s→0.61s**；recordings **4.58s→1.39s**；录像页首个结果 **4.39s→1.54s**。
- 口径不变：matrix 视角 170/已知 168/cells 73/deck_usage 24 人；recordings total 170/92 胜/168 已知。
- 做法：`safe_replay_file` 复用根目录+父目录解析；matrix 复用同一请求 eligible_views，去掉第二次全量；recordings 只查候选 digest/build，384k 行 facts 收窄到候选，同请求复用 all_carried/facts_present；无跨请求缓存、无权限变化。
- 四层：源码 4 文件 hash 已记；部署生产+备份 hash 一致；加载 web **56964→28032**；验收 51 项测试 + 真实浏览器。回退：`.bak-20261031-19xxxx` 覆盖后重启。
- 证据：deepseek-delivery/一周接管-20261030/W41-P11拆查询-20261031/说明.txt、evidence/timing-before/after.json。

## 最新：2026-10-31 19:33 QQ 分享 build-ydk 文件名改用 ydk_filename（源码改完，待 watch 加载）
- 只改 `bot/share_build.py`：导入 `statistics_build_detail.ydk_filename`，`/s/<token>/build-ydk` 改为
  `name, fallback = ydk_filename(result, args.get('inferred') == ['1'])`，`reply()` 增加 fallback 参数并用
  `attachment_header(name, fallback)`（保留 `filename*=UTF-8''…` + ASCII 回退 `build-<digest16>.ydk`），
  不再用 `safe_filename(link['player'], '.ydk')`；**YDK 内容一字未改**（仍是同一个 `ydk(result, inferred)`）。
- 测试：`test_share_build` 新增 3 项（中文卡组名/玩家名进文件名且回退名是 build-<digest>、未识别→「未识别」、
  非法字符 `A/B\C*D?`→`A_B_C_D_`、`inferred=1` 文件名一致且 `#main` 段不变）；按 workflow 映射
  （test_deck_links/test_share_build/test_statistics_feature65/test_statistics_recording_archive）**新跑 50 项全过**。
- 四层：源码✓（`2026-10-31 19:33`，维护副本 `20C93CB7…`）/ 部署✗（生产仍 `A0912829…`）/ 加载✗（watch 20540 未重启，待下次 Stop/Run）/
  验收=单测 50 项；真实 QQ 分享链接下载待加载后复验。
- 边界：未重启、未改 YDK 内容、未动 8788/QQ；生产文件未写。

## 当前状态：2026-11-01 09:35（分享页文案/复制已验；待 share 侧修录像 ZIP；等待 P13）
- 本机 8788 的 YDK 文件名/下载**已本地验证通过**：`玩家名 排名 卡组名.ydk`，例 `N星尘 70 爆裂废二.ydk`、`帕梅拉 6 奥艺耀圣.ydk`；浏览器实际下载也验证过。
- QQ 分享的 **share 路由由观战侧补，待 watch 加载**；本线不改 share。
- 8788 现 pid **40172**（总目录修复后）；watch 20540、QQ 41520 未动。P11 已完成；等待 P13（M3 契约已由观战侧定稿，本线未改 service.py/DB 写路径）。
- W39 旧“卡组名-digest”格式说明已被 W40 取代，W39 仅保留过程证据。

## 最新部署：2026-10-31 19:32 YDK 文件名=玩家名 排名 卡组名
- 用户改口径：`玩家名 排名 卡组名.ydk`（去掉 digest）。例：**N星尘 70 爆裂废二.ydk**、**帕梅拉 6 奥艺耀圣.ydk**。
- 排名空/0 → `排名未知`；卡组未知 → `未识别`；非法字符替换；ASCII 回退 `build-<digest16>.ydk` + UTF-8 文件名。
- 浏览器实际下载验证通过（N星尘 70 爆裂废二.ydk，678B）；test_statistics_ydk 3 项通过。
- web 55040→**56964**；watch 20540 未动。W39 的“卡组名-digest”格式已被本版取代。证据 W40-YDK玩家排名-20261031/说明.txt。

## 最新部署：2026-10-31 19:28 YDK 文件名带卡组名（不合并重名）
- 用户决定：卡组名**不合并**（混沌道化/黑魔导混沌化名保持现状）；YDK 下载文件名带卡组名。
- `ydk_filename`：`<卡组名>-<digest8>[-inferred].ydk`，未知回退 `build-<digest16>`；HTTP 头同时给 ASCII 回退 + RFC5987 UTF-8 文件名。
- 实测帕梅拉：浏览器下载名 **奥艺耀圣-3b056d1d-inferred.ydk**，YDK 内容 678B 正常。
- 修复过程中两次 500（ydk 签名被覆盖、route 内局部 quote 导致别名失效），现已修正；YDK 批次多次重启，最终 web **55040**，watch 20540 未动。
- 测试：test_statistics_ydk 3 + portal 9 全过。证据：W39-YDK文件名-20261031/说明.txt、evidence/downloaded.ydk。

## 最新部署：2026-10-31 19:15 命名机制验收/阈值 0.85 + P10/P11/P17/P12
- 命名数据：`stat_manual_decks` **118 行/118 签名/49 标签**（用户说 48，实际 49）；`stat_player_deck_names` 不存在，代码/测试/页面无玩家绑定引用；apply_name 不写玩家绑定。卡表只有 main/extra，Side 未混入 extra（extra≤15、main≤60）。
- 旧名：废二/爆裂废二最高 0.8966、烙印/40烙印 0.8987，是不同卡组；奥艺/奥艺耀圣仅 0.2759。唯一 >0.95：混沌道化/黑魔导混沌道化 0.9737，疑似重名，**未合并**，等用户拍板。
- margin 修正：第二名只算“不同标签”，同标签多条参考不再误杀；补边界/同标签/正好 0.05 测试。
- 阈值用户拍板 **0.85/0.05**：当前 7 个非 manual 命中（lengsisi→莫忘 .964、岩永琴子た→升月 .964、我爱打篮球→烙印 .948、tyli→升月 .930、戏言杀手@BEA→烙印龙拳 .923、花七→奥艺耀圣 .864、试康竞速→命运英雄 .864）；0.9 只剩前 5 个。前100页面仅 2 个。
- 显示：列表/弹窗显示“（相似度 0.923）”；弹窗文案改为卡组名字库+相似匹配+manual 优先。构筑详情正文显示卡组名；YDK 文件名已在 W39 改为带卡组名。
- 性能：6205 build 旧 17.2s → 新 1.95s；745 build 约 **0.23s**，前100 **0.031s**（参考 Counter 预计算 + dict 交集 + 同签名缓存 + scope=100 仅名单）。
- P10：投入分布补 `4+` 桶，`3张及以上`=3+4+，页面显示“单卡>3张X人”；不变量 sum(bins)+unknown=population 通过；test_statistics_investment 1 项。
- P11：录像首屏 **17.82s→5.86s**（先渲染结果再加载卡表/分组）；服务端单次波动大（matrix 4.93→6.56 等不能算收益），matrix/recordings 慢点保留待拆查询。
- P17：390 宽命名/录像/矩阵/构筑 0 溢出；矩阵展开/详情/下载、录像 chips 正常；“下载源录像”链接 20→36px（7 个均 36）。
- P12 对账 5/5：矩阵视角 170=170、已知 168=168、录像=卡片基准 168、同卡 43/26、14 天 0/4664 偏差。
- 测试：deck_labels 6、deck_naming 15、investment 1、portal 9、card_statistics 9、card_report 15 全过。
- 上线：web 42008→**42756**（用户授权一次重启）；watch 20540 未变。备份 `*.bak-20261031-19xxxx`。证据：W34/W35/W36/W37/W38 说明.txt。
- P13 未动（等观战接口契约）；未改 service.py/DB 写路径。

## 最新：2026-10-31 19:05 观战线任务单（P13 设计 + P15 评估 + P02 文案 + P12 采集侧证据）
- 全程未重启/未杀进程（watch 20540、web 42008、QQ 40096 均未动），未碰 8788 命名库与 QQ，未发消息；夜间整夜监控继续跑。
- **P13 写归属/M3**：只读盘点三进程共用 SQLite（WAL + busy_timeout=5000）的写入口（watch：add_replay/backfill/delete_replay、top100 名单、stats_links 清理；8788：deck-naming 的 stat_manual_decks、draw_analysis_worker 的 stat_* 批量写与触发器、build_classification/review/samples；QQ：订阅/通知/分享链接、price_*）。方案：collector 单写者 + 本机 `POST /m3/write`（127.0.0.1、Bearer token、request_id 幂等表、400/409/503 语义、config 一键回退、写失败只读降级），分三批迁移。**源码=仅设计未改代码 / 部署✗ / 加载✗ / 验收=待评审**。详见 决策与阻塞 D26。
- **P13/P15 公网入口解耦**：证据 `/s/` 与 `/stats/` 都由 watch 进程的 ShareServer（8787）处理，`/stats/` 走进程内 portal 不经 8788，写入口已 403、stats token 2h。两方案对比（独立 share 进程 vs 8788 直接提供），推荐前者（URL 不变、网页重启不牵连、可回退）。**源码=仅设计 / 部署✗ / 加载✗ / 验收=待用户授权 watch 停止窗口**。详见 D27。
- **P02 文案**：`bot/service.py:default_query_rule_line` 主行补“按录像收录时的排名判断，不是当前榜单快照”。**源码✓ / 部署✗ / 加载✗（待下次 watch 加载，不为这句重启）/ 验收=按 workflow 规划 6 项、全新跑 57 项通过**。
- **P12 采集侧证据**：只读脚本 8 项全过（14 天=received_at+1209600、bad=0、games=4658；孤立视角/事实/文件/构筑/证据全 0；每局 2 视角且都有文件；榜单 v3807 不 stale；榜外 652 人 4840 视角仍在保留期；exclusions=0/manual_decks=118），与 W06(12:40) 口径一致（games 4511→4658 属新增）。18:53/18:55 的 top100 timeout 记为**外部波动**（19:00 已自愈），未改代码。证据 `deepseek-delivery/一周接管-20261030/W07-P12采集侧-20261031/`。
- 下一起点：M3 接口评审定稿后通知机器人/网页两条线；share 独立进程待 watch 停止窗口；P15 仅"个人分享 + /stats/ 统计代理"已上线，完整网站接入（QQ 入口/五主入口）未完成（更正此前"未开始"的说法）。

## 最新：2026-10-31 19:15 观战补充设计（只设计/只读，未写代码、未重启）
- 边界：watch 20540、web 42008、QQ 40096 全程未动；未跑测试、未改生产；整夜监控继续。
- **D26 补**（写进 决策与阻塞）：① 写入口→批次完整映射：`Store.__init__` 的 CREATE/ALTER/PRAGMA=**B0 唯一执行者**；top100 名单、stats_links purge、insert_link/insert_stats_link、notifications、subscriptions=**B1**；add_replay/backfill/delete_replay+replay_sessions=**B2**；draw_worker 的 stat_* 批量=**B3**；stat_exclusions、stat_manual_decks=**B4 豁免（web 直连，标白名单）**；price_*=豁免。② stat_* 批量契约：`op=stat_batch` 单事务、≤200 条/512KB、3 秒预算超时回滚 503、request_id 幂等；长期可把 worker 整个搬进 collector。③ 崩溃恢复：写前落 outbox、发送成功才删；collector 不可用指数退避+outbox 上限 1000；m3_requests 7 天 TTL；启动按 state≠done 对账；同 request_id 返回首次结果。④ 灰度：**唯一开关在 collector**（`m3.enabled`+`m3.epoch`），调用方只从 `GET /m3/mode` 取，30 秒刷新，epoch 变化清空旧 outbox，避免分进程 split-brain；collector 独立锁/8790/health，start-all 顺序 collector→share→watch→QQ。⑤ 只读 Store：`Store(readonly=True, migrate=False)`（mode=ro + query_only，跳过 DDL）+ `PRAGMA user_version` 版本门。另附 20—30 项单测 + 4 项集成的测试计划。
- **D27 补**：① tunnel 所有权必须随 share 搬走（service.py:1431—1443 里 share.start 后设 tunnel.origin；隧道与 public_base_url 在 service 内），QQ 取 URL 改为读 `data/share-public-base.json`，免费隧道单实例锁；② "代码零改动只读"不成立（Store.__init__ 会建表/ALTER/WAL），走 readonly Store + 版本门；③ launcher 用 8787 的 service_roles 判 watch 状态，独立 share 要改成 roles=["share"] 且 watch_pid 来自 `data/watch-status.json`（或 launcher 改查 bot-runtime.lock）；④ `/s/analysis-refresh` 是 GET 触发写（重解析 + 写 sidecar），**决定留在 watch**，share 独立后该路由 302/409，读缓存版留 share；补 share 崩溃监控与回退。
- **P12 补充**：19:04 复核榜单已 **v3809**（此前快照 v3807、用户口径 v3808 都已被刷新越过）；`capture-status` 分桶显示 49 次进场里 **gone/unavailable=32、retry·config·unstable=0、completed=13、active=4**——32 全部是 gone，不是连接失败；明早按 gone/retry/unstable/config 分桶再判断，不基于 32 改节流。复核时 top100_stale=true（同源于 18:53/18:55 timeout），登记为外部波动。详见 W07 说明第 5 节。
- 文档更正：P15 不是"未开始"（个人分享 + /stats/ 代理已上线，完整网站接入未完成）；人工命名库名字是 **49 个**（118 条 manual），不是 48；P12 快照的 v3807 已过时（当前 v3809）。
- 四层：源码=仅设计（未改代码）/ 部署✗ / 加载✗ / 验收=本轮只做只读复核（P12 分桶与版本号）。下一起点：M3 接口评审；share 独立待 watch 停止窗口；明早按分桶给 P12 结论。


## 2026-10-31 19:01 机器人线任务单：构筑命名缓存 / P14 设计 / P12 核对
- 构筑标题与 YDK 已确认使用 `person.deck_type`（statistics_build_detail，新相似度名字）；未改 `stat_manual_decks`、未按玩家绑定。
- 修复 `_deck_cache_key`：加入 `stat_manual_decks.MAX(updated_at)` 命名库版本（覆盖新增/改名；删除/导入以后走版本号/COUNT），网页改名后 300 秒旧标题缓存失效；生产 service.py=`10622B1FA46CDB39`（备份 20261031-190123），**未重启 QQ，待下次窗口加载**。
- P14 独立入口 + launcher 合并候选（未接 main）：生产 launcher 基线 47DCC905A4EE8CB0 已含 qq_lifecycle_candidate()，本次未改生产；share 进程路径保留，external NapCat 回退已验证。四层：源码✓（候选，与生产同基线）/ 部署✗ / 加载✗ / 验收=launcher 3 + baseline 16 项；真实关窗待用户明早。
- P12：诊断 61 次 connection_state / 29 次 connection_error / 31 次 runtime_start；最近均为 ConnectionError 后 12 秒恢复；未出现 login_required/扫码；提醒由 qq-recovery 持久化 alert 去重。**日志/代码路径已验证；用户实际气球提醒待自然掉线/恢复观察；人工登录待自然发生**。
- P13：未收到 collector 写接口契约，继续不改订阅/设置写库。
- P15：QQ 侧 /stats token 2 小时、伪造 404/410、写入口 403 由 test_stats_entry 7 项验证通过。
- 本轮未重启 watch/QQ，未发 QQ 消息，未动 web。

## 最新部署：2026-10-31 19:05 卡组名改为“卡组→名字”登记 + 相似度匹配
- 撤销玩家级绑定（删除 stat_player_deck_names，代码不再读写）；命名改为登记到新表 `stat_manual_decks`（签名+主卡/额外卡表+名字）。
- 读取时按主卡+额外多重集加权 Jaccard 匹配：阈值 0.8、领先第二名 0.05；命中标 `manual_similarity`。优先级：构筑 manual > 相似度 > 首局继承 > 自动。
- 应用：命名列表/详情、玩家排行、构筑详情（构筑图/YDK 标题）。历史 118 条 manual 命名已导入名字库（48 个名字）。
- N星尘 最新构筑本身是 manual 爆裂废二，三处均正确；相似度命中示例 试康竞速→命运英雄、花七→奥艺耀圣、tyli→升月(0.93) 等 7 人。
- 测试：新增 test_statistics_deck_labels 3 项 + deck_naming 14 项全过。web 29448→**42008**；watch 未变。证据 W33-卡组名字库-20261031/说明.txt。
- 阈值可调：觉得偏松可把 0.8 提到 0.85。

## 最新部署：2026-10-31 18:52 卡组命名改为“玩家级”生效
- 现象：N星尘 改名爆裂废二后玩家排行仍显示废二。原因：命名只写入当时 build；18:19 新对局产生新 build，自动标签“废二”，旧 build 的 manual 不跟过去。
- 修复：新增 `stat_player_deck_names` 玩家级覆盖表（首次命名自动建表）；保存请求带 player；命名列表/详情、玩家排行（player_statistics）、构筑详情（build_detail）统一优先玩家级覆盖。优先级：玩家级 > 构筑 manual > 首局继承 > 自动。
- 已把 N星尘 之前那次改名补成玩家级覆盖并验证：roster/naming/build-detail 三处都显示爆裂废二（label_source=manual_player）。
- 测试：deck_naming 15（新增玩家级用例）、portal 9、card_statistics 9 全过。web 9520→3928→**29448**；watch 未变。备份 `*.bak-20261031-18xxxx`。证据 W32-玩家级命名-20261031/说明.txt。
- 语义：改名对该玩家生效，之后新对局沿用直到再次改名；换卡组需重新命名。

## 最新部署：2026-10-31 18:38 卡片统计“玩家数”说明 + 删除“先后攻未知”
- 人数=至少有一局满足条件的**不同玩家数**（去重），不是小局数；表头/排序改为“玩家数”，加提示“至少有一局满足当前条件的玩家数（去重）”。
- “先后攻未知”从卡片统计与录像筛选移除；后端 `phase=unknown_order` 现返回 400。生产仍有 668 条 first_player 为 NULL 的历史视角（约7%），不选局面时照常计入，选任一面局时排除（缺数据，不是“未知局”）。
- 验证：phase_filters 4 / card_report 15 / recording_filters 8 全过；上线检查 5/5（页面无未知选项、玩家数表头提示、接口 400、录像页无选项）。截图 W31/evidence/cards-people.png。
- web 56016→**9520**；watch 20540 未变。备份 `*.bak-20261031-18xxxx`。证据 W31-人数与未知先后攻-20261031/说明.txt。

## 最新部署：2026-10-31 18:32 命名弹窗数量按张 + 补推测 Side
- 弹窗标题从“主卡组（33）”这种种类数改为 `sum(copies)` 的张数（主卡组（40 张）/额外（14 张））。
- 录像没有直接 Side 卡表（stat_build_cards.side 为 0 条），命名弹窗改为展示与构筑页同源的**推测 Side**：
  “Side（推测，非直接记录）”；当前局推不出时回退最近可推测对局并改标题；详情接口新增 inferred_side。
- 验证：真实浏览器帕梅拉弹窗 40 张/14 张/推测 Side 11 张；deck_naming 14 项全过。截图 W30/evidence/naming-dialog.png。
- web 22180→**56016**；watch 20540 未变。备份 `*.bak-20261031-18xxxx`。证据 W30-命名数量与Side-20261031/说明.txt。

## 2026-10-31 18:16 命名保存“Failed to fetch”排查（未重启 watch/QQ）
- 现场：8788 进程已不存在（端口无监听、health 拒连），不是命名接口错误；服务器日志无 traceback、deck-naming.log 无该请求，疑似被外部终止。
- 处理：重启 8788（pid **22180**）；用同名 no-op POST 验证 `/statistics/api/deck-naming` 返回 200（数据未变）。
- 加固 `bot/statistics_server.py`：GET/POST 未知异常统一 500 并写 `data/logs/web-errors.log`，不再直接掐断连接；已部署（备份 statistics_server.py.bak-20261031-181602）。
- 用户操作：刷新命名页后重存；若再遇 Failed to fetch，先双击 `打开统计页面.cmd` 补起 8788。说明见 W29-命名保存排查-20261031/说明.txt。

## 最新部署：2026-10-31 18:12 卡组命名人工命名优先于首局继承
- 现象：青眼咕咕龙命名 3 次仍显示未识别。查库确认三次都写入了（build 9b62…，deck_type=原石白龙，source=manual），但 `inherit_first_game_types` 对换边后小局无条件用同场首局标签覆盖，该首局恰好无标签 → 覆盖成 None。
- 修复：`classification_source=='manual'` 的行不再被首局覆盖；deck_naming 的预取补 `classification_source` 字段。
- 验证：deck_naming 14 项（新增人工命名优先用例，覆盖普通与 eligible_views 两条路径）；上线后青眼咕咕龙=原石白龙/recognized，详情一致；排名 vs 命名 **0 处不一致**；前100 已采集 24/已命名 24/未识别 0。
- web 34748→**52704**；watch 20540 未变。备份 `*.bak-20261031-18xxxx`。证据 W28-命名覆盖修复-20261031/（交付说明.txt、evidence/deck-naming-manual.png）。

## 2026-10-31 17:55 查价多词卡名修复（两处，未重启 QQ）
- 现象：查价带空格的卡名失败；重启后先报“没能打开…详情页”，再报“集换社显示的是「未知」”。
- 根因一：`price-watch/jhs_ui.py` 的 `text()` 把空格替换成 `%s`（旧 adb 约定），Android 15/MuMu 原样输入；已改成分段 `input text` + `KEYCODE_SPACE(62)`（重启后日志确认搜索框已是正确空格名）。
- 根因二：`bot/price_quote._open_best()` 按文本找同名节点时，第一个命中的是**搜索框 EditText**（里面也是卡名），点它不进详情，后续 back/再点导致详情名字为空 → “未知”。已改为只点 `TextView`。
- 端到端验证（未发 QQ 消息）：设备实际走完搜索→点卡→详情，结果 name='金神之战艮鬼 赤沙'、集换价 3.6、最低 0.5、卖家 3。
- **QQ 进程仍是旧 price_quote，需要再重启一次 QQ 才生效**；本会话未重启 QQ、未发消息。备份：price-watch/jhs_ui.py.bak-20261031-174923、bot/price_quote.py.bak-20261031-175350（维护+生产）。说明见 W27-查价空格修复-20261031/说明.txt。

## 最新部署：2026-10-31 17:58 卡组命名“未识别”口径 + 榜外名次记录
- “未识别”只算 observed 且无卡组名的行，未采集不再混入；状态改为 已采集/已识别/未识别；文案与范围名统一为“未识别”。
- 新增 `bot/statistics_rank_cache.py`：榜外名次写入 `data/statistics-rank-cache.json`（7天TTL、5000上限、原子替换），每次查询合并 ranks_for 的新结果；未识别列表按名次升序，反复刷新逐步补全。
- 顺带修“无名字也显示（继承首局）”的显示 bug。
- 验证：rank_cache 2 + deck_naming 13 单测；上线检查 8/8；真实浏览器 4/4（未识别 2 行无未采集、未识别 37 行名次 82/90/103… 升序）。
- web 54656→**34748**；watch 20540 未变。新增数据文件可删（删后重新积累）。证据 W26-未识别口径-20261031/（交付说明.txt、evidence/deploy-report、live-check.json、deck-naming-unrecognized.png）。

## 最新部署：2026-10-31 17:52 卡组命名与玩家排名识别不一致修复
- 根因：命名页只取最新视角、不查来源有效性、不做同场首局继承；排名页用 eligible_views（来源有效+继承首局），实测 25 个已观测里 9 个名字不一致（292 人属于“排名有名、命名未识别”）。
- 修复：`_latest_views` 先做首局继承；传 replay_root 时前100改用 `eligible_views` 的实际有效视角（与排名完全同口径，排名未采集的命名也显示未采集）；新增 `label_source`，页面标“（继承首局）”；detail 加 replay_root。
- 结果：排名 vs 命名 **0 处不一致**（修复前 9 处）；前100 已采集 25、已命名 23（2 人排名也真未识别）；详情返回 label_source。
- 验证：deck_naming 12（新增继承用例）+ portal 9 全过；截图 evidence/deck-naming-inherited.png。
- web 3792→**54656**；watch 20540 未变。备份 `*.bak-20261031-17xxxx`。证据 W25-命名未识别排查-20261031/。
- 已知：scope=100 首次约 2.3 秒（eligible_views），原约 0.1 秒；后续可加短缓存。

## 最新部署：2026-10-31 17:24 录像卡组输入框样式对齐卡片统计（未重启）
- 修前：录像卡组框宽 174（未撑满 264 单元格）、高 39、padding 10、圆角 7，且空 chips 占 6px 高度；卡片统计为撑满、37、9px 10px、8px。
- 加 CSS：`.deckpick input{width:100%;padding:9px 10px;border-radius:8px}`、`.deckpick .chips:empty{display:none}`。
- 真实浏览器 4/4：宽度=单元格（264=264）、高 37/圆角 8/padding 9 10、空标签高度 0、390 不溢出。
- 只改 statistics_recordings.html，**未重启 8788**（pid 45220 不变）；watch 未碰。证据 W24-卡组输入框对齐-20261031/（交付说明.txt、evidence/live-check.json、deck-input-aligned.png）。

## 最新部署：2026-10-31 17:02 多选控件“全选/全不选”换成单个“清空”（未重启）
- `statistics_filter_controls.js` 的 enhance 与 cardPicker 都只留一个“清空”，点击=取消全部选择（等价全不选）；录像页共 6 个清空（4 卡片选择器 + 局面 + 胜负）。
- 合成浏览器 6/6、上线后真实 4/4（无全选/全不选、6 个清空、局面清空 1→0、无异常）。
- 只改共享静态 JS，**未重启 8788**（pid 45220 不变）；watch 未碰。备份 `*.bak-20261031-17xxxx`。证据 W23-清空按钮-20261031/（交付说明.txt、evidence/browser-check.json、live-check.json、recordings-clear-buttons.png）。

## 最新部署：2026-10-31 16:52 录像筛选筛选区拆成 我方/对方/对局 三块（未重启）
- 我方情况：卡组、卡片条件/关系/卡片、必须没抽到/关系、当前排名；对方情况同理；对局情况：开始/结束时间、局面多选、胜负。
- 只调分组与顺序，控件 id/收集/重置/ZIP 参数未变；新增 `.filter-group` 小标题与分隔线；390 宽仍单列。
- 合成浏览器 8/8（三块标题、控件归属、筛选生效、无溢出、无异常）；上线后真实 5/5（12 控件齐全、手机三块）。
- 只改 statistics_recordings.html，**未重启 8788**（pid 45220 不变）；watch 未碰。备份 `*.bak-20261031-16xxxx`。证据 W22-三块布局-20261031/（交付说明.txt、evidence/browser-check.json、live-check.json、recordings-three-groups.png）。

## 最新部署：2026-10-31 16:35 录像筛选双方卡组支持多选 chips（未重启）
- 录像页卡组改为“输入框 + datalist + chips”：回车/选候选加入，× 移除，可多个；请求按重复 `deck=`/`opponent=` 发出，后端 OR 语义；空=不限；重置清空。
- 合成浏览器 9/9（两 chip、请求两参数、移除一个、重置清空）；上线后真实 6/6（混沌道化+烙印星辰 → 8 视角，移除后剩一个）。
- 只改 statistics_recordings.html，**未重启 8788**（pid 45220 不变）；watch 未碰。备份 `*.bak-20261031-16xxxx`。证据 W21-卡组多选-20261031/（交付说明.txt、evidence/browser-check.json、live-check.json、recordings-multi-deck.png）。

## 最新部署：2026-10-31 16:32 录像筛选卡组改输入框、两页删除双方系列（未重启）
- 录像筛选：我方/对手卡组改成卡片统计同款 `<input list>` + datalist（单值、候选来自 groups）；删除双方系列搜索/多选；同时修掉“胜负默认预选胜”。
- 卡片统计：删除运行时插入的系列标签组，collect/restore/摘要不再有系列，空结果文案调整；卡组输入保留。
- 后端系列参数保留兼容，页面不再发送。合成浏览器 12/12、上线后真实浏览器 6/6；截图 W20/evidence/screens。
- 只改 statistics_cards_report.js、statistics_recordings.html，**未重启 8788**（pid 45220 不变）；watch 未碰。备份 `*.bak-20261031-16xxxx`。证据 W20-筛选UI整理-20261031/（交付说明.txt、browser-check.json、live-check.json）。

## 2026-10-31 15:5x 主卡局/Side局识别核查（只读，未部署）
- 识别靠 capture `session_id`+`game_no`：1=主卡局，2/3=Side局；冲突值不猜（生产 0 冲突）。
- 覆盖：9136 条未到期视角 → 主卡局 3138 / Side局 5378 / 未知 620（6.8%，无场次号的旧录像）；1557 个场次全部含第1局，1547 个含 Side 局的场次全部同场有首局。
- 前100 最新视角 93 条全为 Side局（最新一局通常是第2/3局）；分类/命名用同场首局继承，不依赖最新一局。
- 边界：识别的是“第几局”，不是“确认换了 Side 卡”；录像只有主卡+额外，Side 内容靠相邻局差异推测。证据 W19-局面识别核查-20261031/（核查说明.txt、measure*.py）。

## 最新部署：2026-10-31 14:32 构筑页 YDK 默认包含推测 Side（去掉勾选）
- 删除 /statistics/build 的“下载时包含推测Side”复选框与文字；按钮固定“下载YDK”，链接固定 `inferred=1`。
- build-ydk 在推测 Side 冲突时自动回落直接记录（文件名不带 -inferred），不再 409；其它异常仍 409/503。
- 验收：feature65 23 项（新增冲突回落用例）+ portal/deck_build_command/share_build 全过；浏览器 5/5（无勾选、链接 inferred=1、下载 build-…-inferred.ydk、文件头含 inferred Side）。
- web 43856→**45220**；watch 39060 未变。备份 `*.bak-20261031-14xxxx`。证据 W18-YDK默认推测-20261031/（交付说明.txt、evidence/live-check.json）。

## 最新部署：2026-10-31 14:22 删除“卡组统计”页
- 11 个统计页导航统一为 4 项（玩家排名/卡片统计/系列胜率/录像筛选）；`/statistics/decks` 改 302 → `/statistics`（旧书签、QQ“统计 卡组”链接不 404）；`/statistics/api/decks`、`/statistics/api/deck` 删除（404）。
- 删除 `bot/statistics_decks.html`、`bot/deck_statistics.py`、`tests/test_deck_statistics.py`；QQ 命令映射未动（链接会落到玩家排名，如需改 QQ 文案另议）。
- 验收：portal 9 / stats_entry 7 / deck_naming 11 / phase_filters 4 / card_report 15 全过；原始 HTTP 302 复核 4/4；浏览器 7/7（旧链接落地、5 页导航 4 项）。
- web 57212→**43856**；watch 39060（本轮开始前已被外部重启，部署前后一致，非本会话操作）。12 个文件备份 `*.bak-20261031-14xxxx`，删除文件同样先备份。证据 W17-删除卡组统计-20261031/（交付说明.txt、evidence/verify.json、browser-check.json、portal-after-delete.png）。

## 最新部署：2026-10-31 14:12 卡组命名“未命名（按排名）”= 所有对局玩家 + 有效构筑
- 口径：`scope=unnamed` 取每位玩家最新未到期视角，且满足**有效构筑**（未被排除、源录像文件仍存在、主卡≥1张）且 `deck_type` 为空；不限于前100，含榜外/历史订阅；按名次升序，榜外/未知最后（rank=0 视为未知）。
- 实现：新增 `_valid_build_views`（分块查 stat_files/replays、stat_exclusions、stat_build_cards + safe_replay_file），`list_rows` 增加 replay_root，portal 传入；无新表/字段。
- 数据对比：不加有效过滤 557 人，加过滤后 **58 人**（前100 里 9 + 榜外 49），名次 8…403623 升序。
- 验收：deck_naming 11 项（新增未命名含榜外、源文件删除即不算有效、rank=0 视为未知）+ 上线检查 6/6 + 真实浏览器 3/3；前100 仍 100 行。
- web pid 46312→12912→46212→43844→16204→**57212**；watch 44388 全程未变。证据 W16-未命名范围-20261031/（交付说明.txt、evidence/live-check.json、deck-naming-unnamed.png）。

## 最新部署：2026-10-31 13:40 卡组命名入口收敛到专用 CMD
- 统计站导航（玩家排名 + 命名页自身）去掉“卡组命名”，统一为 玩家排名/卡片统计/卡组统计/系列胜率/录像筛选；站内已无 `href="/statistics/deck-naming"`。
- 入口只剩 `D:\pythons\qq-replay-bot\打开卡组命名.cmd`（open_statistics.py deck-naming → access?next=…）；`打开统计页面.cmd` 未改，只是页面不再有入口；直接带 cookie 访问命名页仍 200。
- 只改 statistics_portal.html 与 statistics_deck_naming.html，HTML 每请求读盘，**未重启 8788**（pid 46312 不变）；watch 未碰。备份 `*.bak-20261031-1340xx`。
- 验证：真实浏览器 4/4（导航 5 项、专用入口直达、命名页不自链、数据 100 行）。证据 W15-隐藏命名入口-20261031/。

## 最新部署：2026-10-31 13:52 卡片统计默认条件改为“起手就有 + 双方前200 + 按胜率”
- 只改 statistics_cards_report.html/.js：默认 metric=opening、我方/对手范围=200/200、sort=rate；“重置”同样回到这套默认；后端默认与旧链接兼容未动。
- HTML/JS 每请求读盘，**未重启 8788**（pid 46312 不变）；watch 未碰。备份 `*.bak-20261031-1352xx`。
- 验收：card_report 15 项回归通过；真实浏览器 4/4（首屏值、重置、查询 URL/摘要、胜率降序）。证据 W14-卡片默认条件-20261031/（交付说明.txt、evidence/live-defaults.json、screens）。

## 最新部署：2026-10-31 13:44 录像筛选/卡片统计支持“主卡局·Side局 × 先攻/后攻”多选
- 口径：主卡局=capture game_no=1；Side局=game_no>1；选项 主卡局先攻/后攻、Side局先攻/后攻 + 先后攻未知；不选=不过滤；无 game_no 的旧录像不冒充首局。
- 数据：`top100.eligible_views` 复用的 `inherit_first_game_types` 现在把 `observed_game_no` 写到视角上，不新增落盘字段、不额外查询。
- 接口：card-report 新增 `phase`（可重复，非法 400，响应回显）；recordings 在 decorate 后按同一规则过滤，ZIP 同参数；卡报旧 `seat=first/second` 链接映射为“主卡+Side 的同一先后攻”。
- 页面：卡片统计 5 个复选框；录像筛选 5 项多选（FilterControls），查询/打包/重置都带 phase；摘要显示“局面 …”。
- 验证：新增 test_statistics_phase_filters 4 项；回归 card_report 15 / recording_filters 8 / portal 9 / matrix 5 / card_statistics 9 全过；合成浏览器 4/4；上线检查 10/10（基准 95→19、录像 total 44、非法 400）；上线后真实浏览器 5/5（两个局面同时生效、旧 seat 链接兼容、19 视角、390 宽不溢出）。
- web 31788→**46312**；watch 44388 未变。7 件备份 `*.bak-20261031-1344xx`。证据：deepseek-delivery/一周接管-20261030/W13-局面筛选-20261031/（交付说明.txt、deploy-report、browser-check.json、live-check.json、screens/）。
- 已知：录像页初始化要等 card-table+groups（约 8—10 秒）才可筛选，属 P11 性能遗留；无 game_no 的旧录像只能按“先后攻未知”筛。

## 最新巡检：2026-10-31 13:35 全站 33/33 + P06 复核（只读）
- 全站巡检：10 个统计页 + 10 个手机宽度 + 全部站内链接 + 10 个接口 + 旧入口重定向，**33/33**；无死链、无横向溢出、无脚本异常；唯一 favicon 404 属浏览器默认请求、页面无影响；/statistics/review 仍未接线（404，无导航入口，历史遗留）。证据 W11-全站巡检-20261031/。
- P06 复核（只读）：重新解码用户 100 条 OURYGO 构筑，经 881 组异画归一组归一后与 186 条参考比对——**61 条精确匹配且名称全部一致，39 条卡表未收录**（不是名字冲突）。未写 reference_decks.json：该文件被 watch 分类使用且进程内缓存，修改需观战侧重载，超出“只改 statistics、只重启 8788”边界。方案 A 补 39 条参考 / B 页面人工命名 / C 只补重复卡组，待拍板。证据 W12-P06复核-20261031/（复核说明.txt、p06_audit.py）。

## 最新部署：2026-10-31 13:21 卡组命名后台扩展（前200/全部/搜索/CMD）+ 饼图换鲜艳配色
- 命名页（/statistics/deck-naming）：范围 前100/前200/全部已采集；搜索跨全部已知玩家（含榜外）并可命名；榜外名次显示“榜外”；全部超过 500 行提示缩小；前200 用官方单人核验（未知不冒充）。
- **CMD 私人入口**：生产根目录新增 `打开卡组命名.cmd`（调 open_statistics.py deck-naming），直达 access?next=/statistics/deck-naming；next 仅白名单该路径，防开放重定向；仍是本机回环+owner cookie。
- 玩家排名页饼图配色从低饱和 hsl 换成 20 色鲜艳调色板；修复“单一卡组 100% 时 SVG 圆弧退化不可见”的边界（用 circle 兜底）。
- 测试：deck_naming 8 项（新增 4）+ portal 9；合成浏览器 7/7；上线检查 13/13；上线后真实浏览器 7/7（前100 100 行、全部 732 人显示 500、搜索 queen 命中榜外、前200 104 人、饼图 8 种鲜艳色）。
- 上线两次重启：56184→40068（6 件），再修 rank=0 显示问题 40068→**31788**；watch 44388 两次未变。备份 `*.bak-20261031-1321xx` + `statistics_deck_naming.py.bak-20261031-1325xx`。证据：deepseek-delivery/一周接管-20261030/W10-命名后台-20261031/（交付说明.txt、evidence/deploy-report、browser-check.json、live-check.json、screens/）。

## 最新部署：2026-10-31 13:12 前100卡组饼图移到玩家排名页 + 点扇区筛选玩家
- 按用户口径：饼图放在 /statistics（玩家排名）与下方玩家表配合；点扇区 → 玩家表只剩该卡组玩家；再点同一扇区 → 恢复全部。卡组统计页的饼图已撤掉（恢复 W07 版）。
- 实现（只改 statistics_portal.html / statistics_decks.html，无后端改动）：饼图用 roster 的 deck_distribution（当前前100有档案玩家，每人最新构筑一次），未采集不进饼图、页脚写明；未识别灰色；点扇区复用“卡组类型”下拉筛选并高亮扇区/其余变淡，页脚加“已筛选：X（再点一次取消）”；手改下拉时高亮同步；≤640px 图内横滚。
- 验收：合成 7/7（筛选/恢复/下拉同步/卡组页已无饼图/390 宽）；上线后真实 5/5（14 扇区、页脚 17/100 人 13 类、点“奥艺耀圣”得到 3/100 行且全是该卡组、再点恢复 100 行）。
- HTML 每请求读盘，**未重启 8788**（pid 56184 不变）；watch 未碰。备份 `*.bak-20261031-1312xx`。证据：deepseek-delivery/一周接管-20261030/W09-玩家排名饼图-20261031/（交付说明.txt、evidence/live-check.json、screens/portal-pie-*.png）。W08 文档已标注“饼图移到 W09”。

## 最新部署：2026-10-31 13:06 卡组统计页加“前100卡组分布”饼图
- 只改 bot/statistics_decks.html（前端 SVG，无后端/接口改动），HTML 每请求读盘，**未重启 8788**（pid 56184 不变）；watch 未碰。
- 图表：卡组统计页顶部“天梯前100卡组分布”；数据复用 /statistics/api/decks（当前前100已采集玩家、每人最新有效构筑一次）；未识别卡组作灰色扇区；外圈标签带引导线并做左右防重叠，≥10% 整数百分比、<10% 一位小数；悬停显示人数/占比；**点扇区直接打开该卡组明细**；≤640px 图内横滚、整页不溢出。
- 页脚口径示例：`有档案 17/18 人 · 已识别 13 类（另有 1 人卡组未识别，灰色）`。当前生产只有 17—18 名有效玩家（新环境），类别数会随录像积累增长。
- 验收：合成数据 4/4；上线后真实浏览器 4/4（14 扇区/14 标签、点“奥艺耀圣”进明细、390 宽不溢出）。备份 `statistics_decks.html.bak-20261031-130707`。证据：deepseek-delivery/一周接管-20261030/W08-卡组饼图-20261031/（交付说明.txt、evidence/live-check.json、screens/deck-pie-live*.png）。

## 最新部署：2026-10-31 12:58 卡片统计合并（/statistics/cards-report 成为唯一卡片统计页）
- 用户口径：以原“卡片对比”为主体，合并后叫“卡片统计”；主页是整表/多卡对比，**只有点卡名才进原来的单卡统计页** `/statistics/cards?code=…&partition=…&self_range=…&opponent_range=…`。
- 改名：页面 title/h1 改“卡片统计”；不选卡时按当前条件列整表（生产实测 200 行）；卡名链接带 code/partition/first/self_range/opponent_range，卡组只选一个时再带 deck，单卡页自动套用。
- 旧入口 GET /statistics/card-table → **303** /statistics/cards-report；旧接口 /statistics/api/card-table 保留（录像页卡片候选依赖）。
- 全站 12 个页面导航统一为 玩家排名/卡片统计/卡组统计/系列胜率/录像筛选（+卡组命名入口），“卡片对比”从所有页面移除。
- 验收：单测 card_report 15（含 303 用例）+ portal 9 + feature65 22；合成浏览器 11/11；上线检查 11/11；上线后真实浏览器 8/8（整表 200 行、点灰流丽进详情 83 视角/66 唯一小局、卡组筛选带入 deck、390 宽不溢出）。
- web 40288→**56184**；watch 44388 未变。15 件备份 `*.bak-20261031-1258xx`；另补一版 cards_report.js（deck 参数）为 `*.bak-20261031-130333`，JS 每请求读盘未重启。证据：deepseek-delivery/一周接管-20261030/W07-卡片统计合并-20261031/（交付说明.txt、evidence/browser-check.json、live-check.json、screens/merged-card-*.png）。

## 最新部署：2026-10-31 12:43 W06 网页收尾：P17 手机 + P16 证据原因 + P11 性能 + P12 核对
- 第一批 7 件（需重启）：web 43440→**40288**，watch 44388 未变；第二批仅 2 个 CSS，CSS 每请求读盘、**未重启**。QQ/service.py/config 未碰。
- P17 手机：theme.css 窄屏规则（导航/按钮/输入≥40px、表格内链接≥36px、复选框 20px、≤760px 表头 sticky）+ 卡片对比单列/系列标签横向滚动/排除输入 100% + 录像页与矩阵页窄屏收紧。真实浏览器 390 宽 **11 个页面全部无横向溢出**，6 个数据页表头已 sticky。证据 W06-收尾-20261031/evidence/mobile-audit.json、mobile/*.png。
- P16：录像 API 新增 `filter_reasons`（对手记录缺失/抽卡过程不完整/缺该卡记录/我方缺失/确认不满足）+ 页面状态栏提示；负向条件仍只认可完整抽卡过程。新增测试 6 项通过。
- P11：统计服务对 >1KB text/json 按 Accept-Encoding gzip（事实仍每次现算）：卡片统计 563KB→22KB、矩阵 31.6→5KB、录像 67.5→9.8KB、分组 59→3.8KB；卡组明细查询只扫涉及的 build/digest，5.5s→3.9—4.9s（波动大）。未用缓存过期事实换速度。
- P12：跨层核对 10 项全过（矩阵各格之和=总、录像已知=卡片对比基准=74、同卡两处 10/5 一致、4511 局全部 expires=received+14d、无孤立事实、抽到只在主卡）。
- 上线后真实浏览器 6/6：录像选"增殖的G"后状态栏显示"确认不满足 68 局"；四处门槛均可编辑且默认仅 1%/10% 参考值；矩阵格子仍正常。截图 evidence/screens/recordings-reasons.png。
- **P06 未做**：40 条缺可靠完全匹配证据，需要用户 2026-10-28 的 100 条参考原附件/证据或另设命名证据机制；不猜、不扩展事实副本。
- 备份 `*.bak-20261031-1241xx` + CSS 二次备份；7 个生产文件均与维护副本逐字节一致。证据：deepseek-delivery/一周接管-20261030/W06-收尾-20261031/（交付说明.txt、evidence/deploy-report、gzip-benchmark.json、consistency.json、live-w06.json）。

## 最新部署：2026-10-31 12:22 P09 矩阵格子展开上线（8788）
- 只重启统计网页：web 53292→43440；watch 50508 未变；QQ/service.py/config 未碰。
- 新增 bot/statistics_matrix_cell.py（ccdf58e62b693db9）；替换 bot/statistics_portal.py（e5decce5b1d41ac2，只多 /statistics/api/matrix-cell 一条路由）与 bot/statistics_matrix.html（9c0c3583348a1cd8）。
- 行为：点矩阵格子原地展开，只有两部分——我方抽到后胜率排行（默认样本占比≥10%，可改；主卡、抽到口径、未知不当 0%）+ 该组合录像（按 digest 去重、时间倒序，下载走 /statistics/sample/<digest>?player=…，详情跳构筑页）。不再重复组合总体/先攻/后攻胜率，不再列逐条牌手来源。
- 验证：test_statistics_matrix_cell 9 项 + matrix_ordering 5 项 + portal 9 项全过；合成数据真实浏览器 8/8；上线后真实浏览器 6/6（29 个可点格子，奥艺耀圣→混沌道化 6 卡+1 录像）；上线检查 16/16。
- 事故记录：deploy.py 在"空组合"检查处因中文 URL 未百分号编码抛 UnicodeEncodeError，文件已写入、8788 已重启、前 5 项通过；随后 verify.py 只读补跑 16 项并补写报告（production 未再重启）。报告 note 已写明。
- 备份：statistics_portal.py.bak-20261031-122215、statistics_matrix.html.bak-20261031-122215；新增文件回退时删除。证据：deepseek-delivery/一周接管-20261030/P09-矩阵展开-20261031/（交付说明.txt、deploy-plan.json、evidence/deploy-report-20261031-122215.json、browser-check.json、live-browser-check.json、screens/）。
- 未做：P06 剩 40 条名称证据、P11 性能、P12 整验、P16 剩余高级条件、P17 手机；单局格子的排行天然波动（只按 10% 门槛，未加最小局数）。

## 最新部署：2026-10-31 12:15 P07 卡组统计上线 + 导航统一 + P10 调色板（8788）
- 只重启统计网页：web 49112→53292；watch 50508 部署前后未变（11:00 观战会话重启后的 pid，不是本轮动的）；QQ/service.py/config 未碰。
- **/statistics/decks 不再是 404**：新增 bot/deck_statistics.py（00864a3625f56ab4）、bot/statistics_decks.html（a40d133b0979962c）；portal.py 只多 decks 三条路由（3fbde9c17b04da62）。导航"卡组统计"现在全站可点。
- 导航统一：所有统计页 = 玩家排名/卡片统计/卡片对比/卡组统计/系列胜率/录像筛选（+玩家排名页的"卡组命名"），当前页有下划线；上一轮的"卡片对比"终于能从导航进入。
- P10 调色板落地：theme.css + card_metrics.html/js + investment.html 统一为 #DDE3EA/#8FB8DE/#93C9BC/#F5B47B/未知 #AAB5C4；build.html 补上一直漏引的 statistics_theme.css。
- 浏览器验收发现并修掉一个真实缺陷：卡组列表按钮继承全局白色字，卡组名看不见（已加 color:var(--p10-ink) 并重拍截图）。
- 验证：单测 deck 15 + portal 9 + card-report 14 全过；合成数据真实浏览器 14/14；上线脚本 17/17（decks 页/接口、5 页导航、调色板、构筑页主题、card-report、403、原页面、watch pid）；上线后真实浏览器 6/6（13 卡组、奥艺耀圣 36 行、三战之号详情）。
- 备份 13 个 `*.bak-20261031-121514` + 2 新文件；回退=还原 .bak + 删 2 新文件 + 重启 8788。证据：deepseek-delivery/一周接管-20261030/W05-网页完善-20261031/（交付说明.txt、deploy-plan.json、evidence/deploy-report-20261031-121514.json、browser-check.json、live-browser-check.json、screens/）。
- 未做：P09 矩阵点击展开、P06 剩 40 条名称证据、P11 性能、P12 整验、P17 手机；"3张及以上"实际只含 3 张（4+ 仍按异常值，需要改后端桶才真正含 4+）。

## 最新部署：2026-10-31 11:00 W02 卡片对比页 + W03 起手排除已上线 8788
- 只重启统计网页：web 49640→49112；watch 11488 部署前后未变；QQ、service.py、config.json、main.py 未碰。
- 生产 5 件：新增 bot/statistics_card_report.py、bot/statistics_cards_report.{html,js,css}（sha 前16位 f86419909e910fab / 6a9ff6489c9f320b / 9218f9883e8369b1 / 374ba3d9317f1abe）；bot/statistics_portal.py 换为 bb0f6fd3969b8200。备份 bot/statistics_portal.py.bak-20261031-105428（旧 e60e8fe5d73690a9，等于卡组命名上线版）。
- portal 用"外科手术版"：生产 10:12 版为底只插 card-report 两路由 + 两个静态资源名（portal-surgical.diff 2 个 hunk），**未带维护副本的 P07 decks 路由**，避免 /statistics/decks 由 404 变 500。依赖模块（top100/card_statistics/card_identity/rank_scope/card_names）生产与维护副本整文件相同。
- 验证：test_statistics_card_report 14/14；暂存版 portal 在维护副本临时副本上再跑 14/14；合成数据真实浏览器 17/17（W02 15 项 + W03 起手排除点选/URL/摘要 2 项）；上线脚本 13/13（页面/JS/CSS 200、api 返回卡 23434538、exclude 生效 excluded_by_opening=14、未授权 403、原页面 200、watch pid 不变）；上线后真实浏览器 7/7（增殖的G + 起手不含灰流丽：起手中基准 37→16）。
- 入口：先用"打开统计页面"取 cookie，再开 http://127.0.0.1:8788/statistics/cards-report；其它页面 nav 仍无"卡片对比"链接（nav 改动待定）。
- 未做：P07 decks 页仍未上（导航"卡组统计"本来就 404，既有缺口）；CSV/多标签组合未在本轮重验（页面与 W02 逐字节相同）。证据：deepseek-delivery/一周接管-20261030/W02W03-部署-20261031/（交付说明.txt、deploy-plan.json、portal-surgical.diff、evidence/deploy-report-20261031-105428.json、live-browser-check.json、screens/）。回退=恢复 .bak + 删 4 个新文件 + 重启 8788。

## 最新进展：2026-10-31 11:08 进场节流已接线（8/10/60 + 积压错峰 20—40s）并装载到生产，等用户 Stop/Run
- 只动观战侧两个文件：`watch.py`（导入 `bot.join_throttle`、新增 `join_gate_from_config` 与 `preexisting_join_window`、serve 发起 join 前 `gate.allow/started`、done_keys 里 `monitor.finished` 旁 `gate.finished`、on_status 增 `join_throttle=gate.state()`）与 `bot/join_throttle.py`（模块默认 2/5/3/60 一字未改）。
- 口径（用户 11:00—11:05 拍板）：**并发 8、间隔 10 秒、连败 3 次暂停 60 秒、启动前已在打的局按 20—40 秒随机错峰进屋**。写进 watch 侧常量 `JOIN_CONCURRENT_DEFAULT=8` / `JOIN_MIN_INTERVAL_DEFAULT=10.0` / `PREEXISTING_JOIN_MIN_DEFAULT=20.0` / `PREEXISTING_JOIN_MAX_DEFAULT=40.0`；模块默认 2 同时只能观战 2 场，满足不了采集（实测常态 7—9）。
- **生效边界**：split 模式下 `preexisting_join_min/max_seconds` 由 bot/service.py 从 config.json 读、其缺省仍是 1/10（生产 config 没这两个键）→ 线上积压仍是 1/10；要 20—40 需 config.json 的 watch 段加两行，或 owner 改 service 默认。四个节流键生产 service.py 尚未透传，watch 用 8/10/3/60 默认，效果相同。
- 生产 D:\pythons\qq-replay-bot：watch.py 换为 **326FF0CF…D3D173**（8/10 中间版保留为 `watch.py.bak-20261031-1102`，本次前版为 `watch.py.bak-20261031-1108`，**接线前原版在 `watch.py.bak-20261031-1053` = 3174C08F…9AF18，回退用它**）；新增 bot/join_throttle.py F39C381B…A6E574；`verify-deployment` 两件 matches=true；生产 `join_gate_from_config({})` → 8 10.0 3 60.0、`preexisting_join_window({})` → (20.0, 40.0)、`--self-test` ok；写入时 watch 11488 仍在录，未重启、未碰 config/service.py。
- 验证：test_join_throttle 15 项（新增 7 项：四键/积压窗口/serve 级并发） + 7 个相关模块 71 项 = **86 项全过**（Python 3.14.5）。离线复现 16 个启动中途局、100 秒窗口：积压 1—10s → 首场 t=5s、首 30 秒 3 个；积压 20—40s → **首场 t=25s、首 30 秒 1 个**；两者都是每 10 秒进一个、峰值并发 8。
- 证据：deepseek-delivery/一周接管-20261030/W01/join节流接线-20261031/（交付说明.txt、部署记录-20261031-1108.json、manifest.json、verify-deployment.json、watch-join-throttle.patch、burst_sim.py、burst-sim-result.json、burst-sim-preexisting-2040.json）。回退=恢复 watch.py.bak-20261031-1053 + 删 bot/join_throttle.py + 用户 Stop/Run。
- 待办：**用户已于 12:10 用新代码 Stop/Run（watch 11488→50508）**，capture-status 出现 `join_throttle`（in_flight 1/max 8/min_interval 10）→ 已加载；现场 50 秒 `started` 只 0→1、无启动爆发、12:10:59 有新 .yrp，明细见 现场样本-20261031-1210.txt。`join_preexisting` 改回 true 仍由用户拍板，改后再 Stop/Run 一次验证首 30 秒开场与并发。
- **2026-10-31 12:28 修（重要）**：框架 owner 12:18:25 部署了新 `bot/service.py`（备份 `service.py.bak-20261031-121825`），它在 config 未配置时按旧缺省 **2/5/3/60、积压 1/10** 透传；用户 12:23 Stop/Run 后闸门变回 **2/5**（console：最多同时观战 2 个…间隔 5 秒；capture-status max_concurrent 2/min_interval 5.0）。已在 watch.py 把 `2 / 5 / 1 / 10` 视为"未配置"（`SERVICE_*_FALLBACK` 常量），回落 8/10/20—40，传其它非旧缺省值仍以配置为准；新增 4 项测试，test_join_throttle 18 项 + 71 项 = **89 项全过**。watch.py 已换为 **B0626F1B…AB5860**（备份 `watch.py.bak-20261031-1228`），verify-deployment matches=true，生产模拟"service 传 2/5/1/10"→ 8 / 10.0 / (20.0, 40.0)，self-test ok；**未重启，等用户再 Stop/Run**（重启后 console 首行应为 8 个 / 10 秒）。
- 副作用：以后想真用 2/5 不能靠 config 写 2/5（会被当未配置）；最干净的收尾是 owner 把 service.py 改成"config 没配就不传"，已记 决策与阻塞 D23。积压 20—40 现在不再依赖 config（service 传的 1/10 会被当未配置），用户只需把 `join_preexisting` 改 true。
- **2026-10-31 14:51 再改（等用户 Stop/Run）**：用户认为 14:08—14:09 那批"计划进入"行过密（实测是 `plan_join` 各自算的 120—240 秒随机，非实际进入；当时闸门 10 秒一个、14 次发起 8 次失败 2 次暂停），拍板把间隔定 **20 秒**。改动：`JOIN_MIN_INTERVAL_DEFAULT` 10→20.0；新增 `plan_gap_after()` 让**计划进入时刻也按同一间隔顺延**（只对新开局生效，积压仍 20—40 秒窗口）。test_join_throttle 20 项 + 71 项 = **91 项全过**；watch.py 换为 **98C0DD8D…2FC614**（备份 `watch.py.bak-20261031-1451`），verify-deployment matches=true，生产模拟 service 传 2/5 → 8 / 20.0 / 3 / 60，计划错峰 100→120→140 秒，self-test ok，未重启。重启后 console 首行应为"最多同时观战 8 个，两次进场至少间隔 20 秒"。
- **2026-10-31 15:22（等用户下次 Stop/Run）**：14:51 的 20 秒版已加载并工作正常（`15:07:15` 拒、`15:07:35` 正好 20 秒后放行；计划行 20 秒错开；3 连败暂停 5 次）。但**进房几乎全失败**：14:51—15:19 `started=18/failed=17/succeeded=0/pauses=5`，`joined=18/unavailable=17/saved=0`，14:50 后 0 个 .yrp，几乎都是"连接后 0 字节被关（WinError 64/连接被关掉）"；同期 Top200 排名查询 3 次 timeout。判断为 2026-10-30 23:12—00:19 同形态（平台/账号侧限制或服务端过载，当时 00:19:52 自行恢复），**不是节流逻辑问题**。为此把暂停从固定 60 秒改为**逐级 60→120→240→300 秒**（成功一次回 60，`pause_for_level()`），减少限制期白撞；test_join_throttle 22 项 + 71 项 = **93 项全过**；watch.py 换为 **B6632305…51AF9E**（备份 `watch.py.bak-20261031-1522`），verify-deployment matches=true，self-test ok，未重启。建议人工用官方观战器进同时段在打的局，区分账号/平台侧。
- **2026-10-31 15:50 根因确认（重要）**：查 `protocol-reference/ygopro-server.coffee`，"连上→0 字节→被关"只可能来自 `stoc_die`，其中两条是口令/身份：`2515-2531` 服务器取 `users/<登录名>.json` 的 u16Secret 超时、`2535-2555` 用 u16Secret/u16SecretPrevious 解不开我们口令块。**同一账号（冰墨）同时被官方观战器登录 → u16Secret 互相轮换 → 解密失败 → 服务器直接关连接**，这解释了"官方正常、我们全失败"。用户改用独立观战号 **冰冷羽毛**（config `mycard.account` 同步改成它）并 Stop/Run（watch 40144→900）：**15:35—15:50 监控 15 分钟进场 10 次、失败 0、成功率 100%、暂停 0、新增 4 个 .yrp，结束时 8 场在录（并发上限）+ 3 个排队**；样本相邻进场正好 20 秒、并发停在 8、无爆发。watch.py 当前 **11AE7ADA…20ACC**（含"0 字节被关→作废口令缓存"加固，15:35 那次重启已加载）。证据：delivery 目录 monitor-15min.py / 监控汇总-*.json / 监控输出-20261031-1535.log。下一步：并发 8 已成瓶颈（8 满 + 3 排队），可考虑提到 12；官方客户端勿再登冰冷羽毛。
- **2026-10-31 16:02 并发自动调（等用户 Stop/Run）**：用户要求"试试 12，可以的话再往上，自动调出合适的"。于是并发上限不再写死：`JOIN_CONCURRENT_DEFAULT=12`、下限 `JOIN_CONCURRENT_FLOOR=8`、上限 `JOIN_CONCURRENT_CEILING=25`（且不超过配置 `watch.max_concurrent`），新增 `JoinConcurrencyTuner`，每 180 秒评估一次：窗口内有排队且同期 0 失败 → +2，出现暂停或失败率≥30% → -2，退下来后冷却两个周期再尝试。日志会打印 `进场节流：并发上限 X → Y（原因）`，`capture-status.json` 新增 `auto_concurrency={floor,ceiling,changes}`。测试 test_join_throttle 29 项 + 71 项 = **100 项全过**；watch.py **3DDBD77C…6B09**（备份 `watch.py.bak-20261031-1602`），verify-deployment matches=true、`--self-test` ok，未重启。注意：部署前生产 watch.py 已被另一位 owner 于 15:36 改成"config 账号是唯一来源、账号不符就丢弃旧 session"，维护副本已含该改动，本次部署两者都在（1267/1314/2346 行核对）。
- **2026-10-31 17:35 最大房龄 6 分钟（等用户 Stop/Run）**：16:18—16:58 的 40 分钟监控（22 次进场、15 次失败=32% 成功率、4 次暂停、cap 10→8、**活跃峰值只有 4**）显示并发不是瓶颈，失败紧跟暂停（失败点 pausedLeft=45.6/96.9/210.5/44.5，且暂停刚结束时 2 个积压排期连续失败）——暂停把进场推迟到 6—9 分钟，对局已到局末，于是 0 字节被关并再次触发暂停，形成恶性循环。改法：新增 `JOIN_MAX_ROOM_AGE=360`，join 前按 `starts[key]` 算房龄，超龄直接**跳过**（日志"跳过已开 X 分钟"、600 秒冷却、不计失败、不建连）；暂停发生时把"暂停结束后必然超龄"的 `join_at` 清掉并冷却。test_join_throttle 31 项（新增房龄 2 项）+ 71 项 = **102 项全过**；watch.py **8B0FBC7B…02B4**（备份 `watch.py.bak-20261031-1735`），verify matches=true、self-test ok，未重启。下一步：Stop/Run 后盯 20 分钟看失败是否转成"跳过"、成功率是否回升。
- **2026-10-31 17:57 验证通过**：用户 17:37 Stop/Run（watch 20540）后监控 20 分钟：**进场 10、失败 1、成功率 90%（修前 32%）、暂停 0（修前 4）、新增 8 局录像（11 个 .yrp）、活跃峰值 8**，cap 12 未动。恶性循环确认断开；当前瓶颈是房间供给（活跃峰值 8 < cap 12），自动调等人多时再往上试。

## 最新进展：2026-10-31 10:43 集换社卡价观测已接通 MuMu 并跑通首张卡（独立目录 price-watch/）
- 用户需求：观测指定卡（卡名+罕贵）的集换社价格并推送 QQ 群；用户选择安卓自动化路线，卡名/罕贵由用户提供。
- APK 静态分析（只读）：`com.jihuanshe` v3.42.11（Flutter）。集换社没有公开的按卡查价接口；公开只有 `api.jihuanshe.com/api/market/ranking/searchPageRanking`（热门/涨幅 Top10）。单卡详情 H5 仅海报页，价格来自 URL 参数；App 价格接口要求加密请求+登录态；官方 tcgwiki API 需飞书登录且无价格字段。结论见 `price-watch/docs/apk-analysis-20261031.md`。
- 已跑通：MuMu 12 实例 1（Android 15，adb `127.0.0.1:16416`）+ 集换社已登录；改用**纯 adb**（`uiautomator dump` + `input tap/text`，中文输入实测可用），不再需要 uiautomator2。`doctor` 通过；`once --dry-run` 冷启动→搜索→详情→解析约 29 秒/卡。
- 首张卡结果（2026-10-31 10:46）：游戏王日文「决斗者之力」IMPH-JP067 **UTR**，集换价「暂无（交易数量不足）」，**最低在售 ¥218**（流通品相 6 条；有瑕疵/有损伤无货）。已按用户要求固定只取流通品相：每次进详情显式点「流通品相」tab，不混入瑕疵/损伤价。目标价 160 未触发，未推送。
- 已完成：doctor/dump/once/watch/export/mock/qq-info、SQLite 历史、目标价/涨跌提醒、QQ 推送（默认关闭、dry-run）、自带 platform-tools adb、26 项纯 Python 单测通过（含手写 OneBot 正向 WS 客户端与本地 mock 服务端联调）。未改动生产 watch/网页/机器人，未重启生产、未发 QQ。
- QQ 接入：脚本已作为**独立 OneBot 客户端**连上 NapCat 正向 WS `ws://127.0.0.1:3001`，`qq-info` 只读读到登录号「群萌新bot」3528698561 与 3 个群（1129046443 / 371158063 / 366463551），**未发送任何消息**。token 从 `D:\pythons\qq-replay-bot\config.json` 的 `qq.access_token` 读取，不落本仓库。
- 用户新口径（2026-10-31 12:03）：**目前只走私聊，群里一条都不发**。已把 `qq.allow_group=false` 作为硬开关（群推送分支直接跳过），`qq.enabled=true` 仅用于到价私聊；`group_id` 置空。已录入 1278389701（昵称「墨水浸染」，与机器人互为好友）预定：决斗者之力 UTR 目标 ¥160；12:11 复查流通最低 ¥218，未到价，**未发任何消息**（含测试）。
- 定时（2026-10-31 12:20，按用户"开启机器人后再看卡价"改为**跟随机器人**）：`schtasks` 被系统拒绝（Low Integrity），外部 Startup/桌面自启方案用户双击无反应；已删掉这些外部自启，改为在 QQ 服务内跑。生产 `bot/service.py` 新增 `price_watch_loop`（`asyncio.to_thread` 调 `jhs_watch.py once`，每 900s，启动后 120s 首查）+ `run()` 里 `qq` 角色挂任务；`config.json` 新增 `price_watch`（enabled/interval/cli）。备份 `service.py.bak-20261031-121825`、`config.json.bak-20261031-121825`；语法/导入通过，CLI 路径存在。
- 机器人已于 12:20:05 启动并记录 `price_watch: 已启用`；12:22:13 首查因 adb 守护进程未起、`adb connect` 非 0 而失败。已修 `jhs_ui.connect`（先 `start-server`、connect 不判失败、再用 devices 重试）；12:24:11 手动 `once` 通过（218，未到 160），下一轮机器人自动检查约 12:37。
- 待办：① 12:37 后核对机器人日志第二轮是否成功；② 机器人命令 `预定/我的预定/取消预定` 仍未做（生产已允许，可下一步）；③ `cards.csv` 仅 1 张，其余卡待用户给。

## 最新安排：2026-10-30 未来一周由DeepSeek接手，Codex节省周剩约2%
- 用户要求未来一周计划/进度完整交接；本次仅整理文档，没有开发、测试、生产改动、重启、付费调用或实际调度派发。
- 本周入口：deepseek-delivery/一周接管-20261030/一周总交接与执行计划.txt，配套进度台账.txt、执行状态.txt、决策与阻塞.txt、费用台账.txt。覆盖P00—P17和最新完整卡片UI/起手共同排除需求。项目最新入口仍为本文件；计划.txt为详细需求正文，预算JSON保持权威。
- 用户提供DeepSeek19:50修订报告：秒断主因为join后过早发送TOOBSERVER，已报告修复、生产保存录像；不再按根因未知重查。8路干净验证，不等于25路稳定；配置文件12与运行base25仍需核对。依据deepseek-delivery/观战稳定性续修-20261030/给DeepSeek的计划交接书-修订版-20261030.txt；该报告为外部证据，本次未重复验证。
- 顺序：W01轻量稳定性/加载及配置来源收尾→W02完整卡片UI＋W03起手排除→W04核对P07发布状态及P08/P09→W05剩余性能/整验/名称/高级缺口→W06依赖明确后推进P13/P14/P15、后置手机→周末结转。实际按费用/依赖推进，不承诺七天全做完；不重做已完成模块。
- DeepSeek独立候选及本周台账持续交付，避免每项再由Codex复审；Codex未来符合自动资格先看本周执行状态并避让占用模块。未改每小时调度/预算资格，未给新费用或重启授权；人民币上限先核对当前有效授权，历史5/8元不自动追加。


## 最新进度：2026-10-31 00:00 S01-M2（把 QQ 拆出 watch 进程）代码完成，仍未部署
- 只在维护副本做；开工先留了 service.py/main.py/launcher.py/watch.py 的改动前快照（双份 sha256 + 全字节比对一致），再改代码。生产一个字没写、没重启、没发 QQ 消息。
- 关键决定：生产 watch.py（19:31:55）比维护副本旧版多 10 个稳定性函数（重连退避、自适应并发、joinable_rooms、refresh_secret_shared、room_unavailable 等），是超集 ⇒ 本轮**不替换 watch.py**；维护副本 watch.py 已改成与生产逐字节一致，拆分改由 config.json 的 service_mode=split + bot/main.py 的 roles_from_config 驱动，PyCharm 固定 Run 参数不用改。回退=去掉 service_mode 一行。
- 拆法：PyCharm 窗口只跑观战+分享（仍占 bot-runtime.lock）；start-all 最后只开「QQ机器人」独立窗口（bot.qq_service，占 bot.lock）；QQ 启动不再扫录像/写事实表。launcher 增"按健康检查 service_roles 区分全开 watch 与拆分观战"，避免误判后不补 QQ 窗口。
- 验证：全量 585 项、584 过（唯一失败 test_statistics_detail 在改动前快照上同样失败，遗留未修）；两进程真实试跑 17/17（生产版 watch.py）：关 QQ 进程后 watch_pid 不变、health 正常、录像 3→5、库行 3→5；重启 QQ 观战不受影响；--unified 回退也验过。真机 start-all、真 NapCat/QQ、真在录对局关窗仍未做。
- 生产三处已收进维护副本（以生产为准）：service.py 的 join_preexisting 三项；config 的 watch.join_preexisting 生产已是 false（维护副本没 config.json，改为收进 config.example.json 并补同名开关）；player_history.py 以生产 23:12 版为基（本轮在它之上加了缓存回退）。
- 今晚新增候选（均未部署）：历史查询失败时回退 6 小时内上次成功结果 + 失败腿写 bot.log（生效需重启）；cpolar 隧道接线 bot/cpolar_runtime.py（service 按 share.tunnel_mode 选择，默认 ssh；免费版同账号 1 条）。cpolar authtoken 已由用户配在 C:\Users\12783\.cpolar\cpolar.yml，客户端在工作区 tools\cpolar\cpolar.exe，实测步骤见 S01-服务分离-20261030/cpolar-接线与实测步骤.txt，不用再要 token。
- 观战侧 23:12 起 13 次进入 13 次被重置、0 录像，23:44 起前100刷新也 timeout；TCP 8911/8923 可连、握手可建立 ⇒ 判断是萌卡服务端过载或账号被限，不是仓库代码问题；明早先确认观战恢复再部署（部署清单第一节门禁）。
- 部署边界（用户明确）：停 watch 只能由用户在 PyCharm 点 Stop；工具不 Stop-Process/taskkill（尤其禁止 taskkill /T，上一晚误杀过 PyCharm），只做备份/写文件/核 hash/改 config/双击 start-all。文档已更正：生产无 watch.py --roles 手工入口，不要照 M1 说明敲。\n- 2026-10-31 12:40 录像 ZIP 改为分文件夹（日期 第N场/文件名，无索引时用日期），并修正目录计数：只统计文件真实存在的录像（链接里 67 个 id、实际仅 3 个文件的问题）。已发生产 share.py/service.py（备份 20261031-124031）；需重启 watch（8787 在 watch 进程）与 QQ 窗口；全量 654 项 653 过。
- 2026-10-31 12:35 构筑功能补推测 Side：图上新增独立“Side（推测，非直接记录）”分区（琥珀描边），YDK 链接改 ?inferred=1 把推测 Side 并入；若有冲突则回落直接记录并在文字注明。已发生产 deck_image/service/help（备份 20261031-123531）；全量 648 项 647 过。
- 2026-10-31 12:31 免@限制**回退**（用户观察后决定不收紧）：历史/录像/构筑恢复免@，blocked_ops 能力与相关测试一并撤回。发现当时运行的 QQ 进程建于 12:28:04（限制版 12:28:59 才落盘），实际从未加载限制；回退后当前行为不变，无需重启。全量 647 项 646 过。
- 2026-10-31 12:29 群免@策略收紧（用户选方案1）：历史/录像/构筑 群里必须 @，查卡/猜卡/帮助/我的订阅/订阅 等仍可免@；裸数字/next 仍是候选后 2 分钟、按用户。已发生产 qq.py/service.py/help.py（备份 20261031-122859）；全量 649 项 648 过。
- 2026-10-31 12:25 机器人新增 构筑 玩家名（本地卡图拼构筑 PNG，base64 发图 + /s/<token>/build-ydk 公网下载）与 录像 玩家名 回复里的直接 ZIP 链接（/s/<token>/zip）；新增 bot/deck_image.py、tests/test_deck_image.py、tests/test_deck_build_command.py，share_build 补 ydk 下载测试。已发生产 4 文件（备份 20261031-122332）。全量 644 项 643 过（仍是历史遗留 1 项）。
- 2026-10-31 12:0x 查卡快捷回复：有候选时裸数字=选卡、next=下一页（猜卡答案优先；无候选不抢），帮助同步；群里仍需 @ 或在免@固定指令内。全量 624 项 623 过（仍是那 1 项历史遗留）。未部署。
- 2026-10-31 11:20 帮助改版（框架/机器人线）：改成一条分组清单（查玩家/订阅推送/查卡/其他），只列本机器人真实命令；私聊和群里都改发普通文字（不再合并转发），群里 @ 不说话仍触发。未部署，QQ 窗口下次加载新代码生效。全量 622 项 621 过（仍是那 1 项历史遗留）。
- 2026-10-31 11:10 框架/机器人线（owner=本会话，占用声明已写，截止 18:00）：join_throttle 四键已接进 service.watch_config（max_join_concurrent=2 / join_min_interval_seconds=5 / join_fail_threshold=3 / join_pause_seconds=60，仅透传不改策略），config.example 同步；D21 修复：qq.py mark_stopped + qq_service 退出写 stopped（4 项测试）；cpolar 候选复核 12+5 项通过，未切。全量 618 项 617 过（仍是那 1 项历史遗留）。未部署、未重启 watch。
- 2026-10-31 10:39 **M2 上线并验收通过**：split 模式（watch 11488 roles share/watch、QQ 独立进程 43380）；用户关闭 QQ 窗口后 watch_pid 不变、saved +5、新 .yrp +5、库 +10 视角/+5 局/+5 录像。实际部署 10 个文件（清单 8 件 + cpolar 2 件）+ config 只加 service_mode=split。记录：S01-服务分离-20261030/部署与验收-M2-20261031.txt、evidence-M2/验收结论-20261031-103905.json。
- 2026-10-31 10:21 M2 第 2 步部署完成（用户 Stop 后）：8 件 + config service_mode=split；10:23 首次 Run 报缺 bot.cpolar_tunnel，补部署 cpolar_tunnel/cpolar_runtime 两件并静态扫描无其它缺件；等待用户在 PyCharm 重新 Run 固定 watch。部署记录 S01-服务分离-20261030/部署记录-20261031-102117.json。
- 2026-10-31 卡组命名后台网页上线（8788，web pid 26888→49640，watch 14604 未动）：/statistics/deck-naming，按前100名次列玩家，点行看主/额外/Side 后在页面命名；仅本机 owner + 同源 Origin + 自定义头可 POST，其它 POST 仍 403；写 manual 分类、保留系列、记日志。新增 4 项测试，全量 605 项 604 过（仍是那 1 项历史遗留）。交付：deepseek-delivery/一周接管-20261030/卡组命名网页-20261031/交付说明.txt。
- 2026-10-31 前100卡组识别：按用户榜单批量写入 79 条 manual 卡组（另有 13 条本已正确），当前有有效对局 93 人、已全部识别（KCI=妖精传姬，补写时遇到名次 2 分钟刷新的漂移，已改回误写者并用 --player 精确写入）；备份 data/classification-backups/bot.sqlite3.20261031-095031.bak，修订 18007→18086。后台工具 卡组命名.cmd + bot/deck_naming.py 已放生产根目录（list/set/import，写前自动备份，保留系列）；新增 4 项测试，全量 601 项 600 过（仍是那 1 项历史遗留）。用户已手动清空 data/replays（新环境），网页观测需等新录像。交付：deepseek-delivery/一周接管-20261030/前100卡组识别-20261031/交付说明.txt。
- 2026-10-31 网页已上线（8788 pid 30972→55504，09:25）：录像筛选支持我方/对手各自前100/前200/不限，并按当前全部条件打包下载 ZIP；全量 597 项、596 过（仍是那 1 项历史遗留）；只重启统计网页，watch 46620 未动。生产 portal 是外科手术版（只加 recordings-zip 路由，未带 P07/W02），维护副本 portal 仍完整，合并网页批次时注意差异。回退：4 个 .bak-20261031-092530 + 删除新增 archive 模块后重启 8788。交付：deepseek-delivery/一周接管-20261030/录像筛选ZIP-20261031/交付说明.txt。
- 证据：deepseek-delivery/一周接管-20261030/S01-服务分离-20261030/ 下 交付说明-M2.txt、部署清单-M2.txt、cpolar-接线与实测步骤.txt、M2-round.patch、快照-M2-改动前-20261030-2310/、evidence-M2/two-process-20261030-234747/；P07 候选 W04-P07-候选-20261031/；待拍板 D11—D17 见 决策与阻塞.txt。

## 最新交接：2026-10-30 19:40 DeepSeek稳定性计划交接
- 用户要求交接并节省周额度；实测周已用98%、五小时2%。本次仅只读和文档，无新测试、生产写入、重启或DeepSeek付费调用。
- 生产watch.py 19:31:55已有有限重连、退避、连接计数、自适应并发及共享续期等后续修改；归属/验证/实际加载未核验，不按14:09旧代码重复实现。p07-online-ramp存在后续试验，先核对交付，不重跑线上压测。
- 此前14:05固定watch加载47956、上限25及前200；14:08隧道diagnostics_v2重载后公网健康到该watch，网页11536未动。证据workflow-results/tunnel-reliability-20261030/runtime-check.json、reload.json、test-result.json；13项是此前通过。本次未核验实时PID/健康。
- 下一入口deepseek-delivery/观战稳定性续修-20261030/给DeepSeek的计划交接书.txt；独立副本交付，不授权DeepSeek部署/重启。历史P04/P05的8元不自动追加到本任务，本次未派发。


## 最新诊断：2026-10-30 13:50 录像查询13:38失败为公网隧道中断，13:46已自动恢复
- 隧道13:37:25 SSH退出255，此后7轮仍失败，13:46:05恢复；13:38:16查询等待默认30秒后失败提示，与13:38:47回复一致。机器人已记录断开/恢复，文件未因该提示删除。
- 当前只读实测状态ready、归属匹配、本机分享及公网/health均通过；不冒称故障时健康或实际文件下载验收。独立统计网页13:43:39重启晚于本次断线且端口独立，不据此归因页面发布。
- 当前ssh_tunnel.py丢弃未解析的SSH输出，只有退出255，具体网络/远端/握手原因证据不足。后续需补脱敏错误类别、连续失败与恢复时间；自动补发目录属于新增发送行为，本次不授权。没有改代码、重启、认证、QQ发信或购买服务。
- 证据workflow-results/public-share-drop-20261030-1338/诊断结论.txt；原日志data/logs/tunnel.log与bot.log只读，没有复制消息/事实或令牌。最后共享57%、resetsAt1793355425，起点未观测不估算本轮独占消耗，无自动轮领取。

## 最新发布：2026-10-30 13:46 卡片统计双方独立范围已上线
- 我方/对手各自前100、前200、全部，可独立组合；前100内战快捷项等于双方100，默认我方100/对手全部。按小局列表/基准/分母和单卡详情继承条件；按人投入仍仅我方范围最新有效构筑每人一次，对手条件仅限小局，已在页面说明。
- 全部包含原14天有效记录中的掉榜、订阅选手，不复活过期/缺来源/被排除视角。前200额外排名按官方单人接口核验，未知排除且标“仅已核验样本，非完整前200”；线上首次此档仍有未知排名，不能称已完整覆盖200。
- 一次相关22项测试及一次集中6场景真实浏览器（合成站点）通过；生产HTTP3组合加载检查通过，不保存原始事实响应。新版受支持CUA此次可用，旧Windows URL识别阻塞不再作为本次浏览器未验收理由；没有全量或旧缓存冒充。
- 用户新授权仅重启8788一次，网页44672→11536，watch31104保持；7项源码已备份部署并摘要匹配，维护副本保留P07独立导航/路由。此次网页重启授权已用完。前200观战仍待安全固定watch加载，未重复activation-check。
- 证据workflow-results/card-side-scopes-20261030/交付说明.txt、targeted-result.json、browser-check.json、双方范围预览.png、live-check.json、manifest.json、deployment.json、verify-deployment.json、maintenance-merge.json、production-source-backup/；测试日志tests-d9b87f5356633cd26854e5652977e183cff09a3c16682f45d15562f291702792.log。8796合成预览已停。
- 最后共享49%、resetsAt1793355425，起19%增30点含其他聊天；无自动轮领取。下一仍先确认watch安全加载（不得循环旧在录阻塞），再按预算推进剩余完整UI/起手排除；双方范围不重复实现。用户长期要求最小必要验证、集中检查，避免无关全量和重复测试。

## 长期执行偏好：测试和验收尽可能节省额度
用户长期偏好（2026-10-30）：今后测试与验收尽可能节省账户额度。按实际变更选最小必要用例，集中一轮验证，避免无关全量/重复通过项/重复受阻浏览器尝试/冗长报告。测试映射先规划；仅显式reuse且指纹一致、24小时内成功才复用并标缓存。只在新改动、失败或未解决风险时补测；UI真实浏览器要求不取消，工具受阻则如实记录未验收，不虚报。该偏好不新增预算或扩大授权范围。

## 最新部署：2026-10-30 13:28 前200观战替代方案源码已部署，在录2局待安全加载
- 官方榜单接口固定100，改为可见房间玩家的官方单人排名核验，新增<=200的鲜活目标；未伪造完整200名单。4线程/16未完成查询有界，成功120秒/失败60秒再查，未知或过期不算上榜，共享前100榜单过期时暂停新增；不增加观战并发或改变统计名单。
- 3个相关源码备份部署、摘要一致；维护副本已合并并保留其独立BOM读取修复。最终新增与受影响模块17项通过（含10项新增），另22项同产品源码前次通过；前次39项整套有1项公共卡库测试夹具失败，已补夹具、未放宽断言，不称全量或同批39项通过。
- 一次activation-check：watch31104仍在录2局，未重启/截断/等待循环；当前实际运行尚未加载前200。待固定PyCharm watch Run安全加载后核对automatic_rank_limit=200及visible_players_official_rank模式和自然选房；不得直接声称已实际扩大。
- 用户要求先完成前200观战再做双方独立范围；本次未启动卡片范围或完整UI开发。双方范围为我方/对手各自前100、前200、全部；前100内战等于两侧100。起手排除条件等仍保留计划。
- 证据workflow-results/top200-observation-20261030/交付说明.txt、api-check.json、manifest.json、deployment.json、verify-deployment.json、activation-check.json、final-targeted-result.json、production-source-backup/；最终tests-07966d1ae163a2b3e0180060994942f188ae8e0ede09ee08f849727e1e99969b.log。
- 最后共享16%、resetsAt1793355425；新段首次0%，增16点含其他聊天；旧窗口97%仅最后观测、旧最终未知，不跨窗口相减。未领取自动轮，无QQ认证/发信或服务重启。

## 最新纠正：卡片统计双方各自选前100/前200/全部
2026-10-30用户纠正：卡片统计应有两套独立排名范围：我方前100/前200/全部，对手前100/前200/全部，可自由组合；替代此前“前N填写”及“全局四档”方案。前100内战是双方都选前100的组合，可设快捷项，不是与双方筛选并列的第四个单选值。
按玩家小局视角分别判断：主体满足我方范围且对手满足对手范围才纳入；双方均满足相应方向时可各计一份，不能把对手自动当主体。全部表示原保留期内实际收录的有效事实，含已掉出前200的原选手及订阅选手，不新增未收录数据，不绕过排除/来源存在性/原始收录+14天期限。排名未知不算前100/200，但无排名限制的全部不能仅因掉榜而排除。基准、胜率、门槛分母、条件摘要、详情链接、URL和CSV统一继承双方范围；按人投入与对手条件是否影响需延续既有独立分母说明，不把按人和按局混用。
当前执行：用户已另行要求先改前200观战，人工暂停对此子项已由该请求解除，完整UI仍待后续；独立候选workflow-results/top200-observation-20261030/candidate已有基于可见房间官方单人排名的异步检查草稿，统计名单仍前100，尚未验证/部署/加载。官方users接口源码LIMIT100且实测忽略常见分页参数，不伪造完整前200名单。当前候选异步测试等待需先收尾，不要重复启动测试。观战本体不得擅自重启或截断在录。

## 最新需求：起手不存在指定卡，统一作用于所有目标卡
2026-10-30新增卡片统计条件：起手不存在指定卡。用户澄清该条件统一作用于本次选入的所有目标卡，不是逐张设置不同排除条件。例如目标A/B/C、起手排除X：先按“能确证起手没有X”筛共同候选小局，再对A/B/C分别按所选投入/抽到等指标计算胜率与各自分母；并非强求每张卡有效样本数相同。未选目标卡时，条件同样作用于整张卡片结果表。
该条件独立于目标卡选择，可与前N名、双方卡组、可靠系列、先后攻和统计范围叠加；基准及样本门槛的N也须基于同一筛选后的范围，详情、结果摘要、URL恢复和CSV同步保留条件。必须有可靠起手不存在证据；起手未知/不完整不能算不存在，不能拿“整局没抽到”“没使用”替代。不得隐含要求排除牌本身必已投入，若需这种限制应另设明确条件。
后续顺序保持：先前200观战和前N统计，再完整卡片UI（含此项）。本轮仅记录需求，人工开发仍暂停；无源码/生产修改、测试、部署、重启或预算领取。

## 最新优先级：先观战前200和卡片前N，再完整UI
用户最新优先级（2026-10-30）：后续修改首先完成MC观战前200＋卡片统计可选前N名（1—200、默认100），然后继续完整卡片统计UI改造。此顺序覆盖下文此前“完整卡片UI首项”的旧顺序。先核实完整前200榜单来源，再统一观战资格、统计范围和分母；不以仅改控件冒充完成。人工推进仍暂停，每小时检查保留，仅满足原预算资格后开展，不领取额外预算，不授权立即部署或重启。

## 最新需求：2026-10-30 未来观战前200，卡片统计可选前N名
2026-10-30用户新需求：未来MC自动观战目标扩大为当前前200；卡片统计新增前N名范围，暂按可填写1—200、默认100实现。该范围约束的是玩家排名，不是卡片榜展示张数。卡片榜默认按投入人数前100张、卡组内连续列表等各自规则保持。
观战名单获取与统计资格应分离；先验证官方完整前200可获取，失败保留完整旧名单和成功时间并标过期，不能猜后100或用残缺名单覆盖。现有100人解析、数据库排名上限、观战选房、统计合格视角与提示应一起核对，禁止仅改前端或常量。
统计N必须统一影响基准、胜率、小局分母、已采集人数及每人最新有效构筑投入率；双方按各自当前排名决定视角资格，榜外对手仅作背景。掉出所选N仅失效该方视角，重回恢复原期限内数据；来源仍原始收录+14天，不重迁、不续期。明确统计页面所选N和榜单过期状态，不把未采集当0。不得扩大并发量或截断在录。
本条替换未来开发中“只允许前100”的固定范围要求；此前前100描述仍是当前已上线事实，不能冒称前200已部署。完整卡片UI仍为后续合格计划首项，前200名单与前N统计作为其关联范围纳入；人工开发仍暂停，预算/每窗资格不变，不授权立即测试、部署、重启或QQ操作。

## 最新指示：2026-10-30 暂停人工开发，后续合格计划首先做完整卡片统计UI
当前最高优先级（2026-10-30 08:46）：用户要求本次先停住，后续符合原自动资格的计划轮次首先做完整卡片统计页。每小时调度保持，不立即领取额度。取消上下页，连续列表；完整补齐搜索候选/多卡标签、双方卡组与可靠系列标签、先后攻、统计范围、门槛、表头排序、查询/重置、摘要、URL恢复和当前结果CSV。保留当前前100、抽卡定义、未知与比例门槛等口径。整项20—30点仅估算；自动仍每窗口20点预留2点，不跨窗。
独立候选workflow-results/card-ui-complete-20261030/candidate仅有未验证报告模块草稿及portal新路由；新页面未编写、未测试、未同步维护副本、未部署生产。旧卡组限定已上线，不能混为本次完整UI完成。续跑先审草稿统计分区/异画、每人最新构筑分母、系列AND及未知、初始和后来抽到证据、筛选后前100与性能，并复核生产基线；不可直接部署。真实浏览器URL识别阻塞未解决，不重复或绕过；之前网页重启授权已用完。
本次共享37%→41%，resetsAt1793335404，增4点含其他聊天。无自动轮领取、无新测试/生产写入/重启。

## 最新发布：2026-10-30 卡片统计已上线卡组限定与卡组内各卡胜率，浏览器点击验收待补
- 生产8788已显示新版控件/提供deck_filter_version=2接口；限定卡组可列该卡组各卡投入胜率（总体/先攻/后攻）或抽到后胜率，再选卡片缩小范围。保留当前前100及按小局口径、最低样本门槛、无样本不冒充0%；卡组内列表不截为全站前100张。
- 基于实时生产合并4个源码文件，另补静态详情脚本条件继承；生产导航/原配色及其他更新保持，未覆盖整目录。按用户本次新授权仅重启独立8788一次，网页28756→31236，watch49596未变；NapCat/QQ/录制不操作。本次重启授权已用完。
- 24项直接相关测试本次通过；线上HTTP5项核对通过，两个卡组列表单卡指标与详情一致；详情脚本3项合成契约及列表脚本语法通过。真实浏览器点击仍受URL识别拦截，未称验收通过。前期候选缺依赖、扩大回归卡在旧QQ历史测试并终止，详见交付，不算全量通过。
- 证据workflow-results/card-deck-release-20261030/交付说明.txt、manifest.json、detail-link-manifest.json、deployment.json、verify-deployment.json、targeted-result.json、live-check.json、detail-link-check.json、production-source-backup/；测试日志tests-63f399f82813c35d62189ea678740a91da95e55519e0184c0b1ae157f61bc0c2.log。自有8795预览已停止。
- 最后共享35%、resetsAt1793335404（本次续跑起20%，增15点含其他聊天）；无自动轮领取。下一仅补已上线版本真实浏览器/用户视觉核对，不重复开发或再次自动重启。

## 最新调度：2026-10-30 每小时资格检查已重新建立并启用
- 应用确认旧任务90不存在；预算文件中原ACTIVE仅为历史记录，不能证明实际调度。按用户重新明确的完整指令创建本聊天heartbeat任务qq，应用返回Created、ACTIVE，每1小时一次。
- 已保存全部资格门槛、每窗口一次20点/预留2点、交接与DeepSeek协调、安全加载及禁止认证/重启等限制；无资格或无变化保持安静。新任务尚未实测到点触发，不称已有自动开发成果。
- 预算JSON仅原子同步任务ID/调度状态及核对元数据，未领取窗口或更改额度/锁定历史。本轮未执行工程测试、生产写入或服务重启。

## 最新留档：2026-10-29 18:15 参考卡片统计站完整UI结构与交互已保存，含离线合成样机
- 用户要求尽可能详细留存即将关闭的参考站。reference-ui/card-statistics-20261029/阅读入口.txt为入口；详细UI逻辑与结构.txt覆盖布局尺寸/深浅主题、选卡防抖/键盘/去重/退格、双方卡组AND标签及“无”互斥、范围extra联动、查询状态/竞态、表头降序、URL恢复、CSV与区间展示。
- 原始公开HTML/common.js/style.css三项已保存且SHA256核验一致；未抓取比赛数据库/原站统计响应或原站CSV。原站11个状态观察+2个布局测量；保留原脚本的合成样机10个交互观察、合成CSV下载及BOM/两行核验，不能当后端或生产验收。证据交互复核记录.json、接口与状态契约.json、留档核验.json。
- offline/index.html完全合成数据，不依赖原站API；真实浏览器本机预览已验证，8794临时服务与标签页已关闭。直接file协议未专门验证。完整18文件ZIP：reference-ui/卡片统计参考站_UI完整留档_20261029.zip，ZIP完整性通过。
- 记录原站需避免的旧请求覆盖/重置残留候选/URL与提交快照不一致风险，及390宽结果撑至960像素的实际缺陷。仅借鉴结构，不改变本项目当前前100/抽到定义/比例门槛/红黄蓝灰配色。/match关联页模板请求超时，明确未归档，不伪造后台算法/区间方法。
- 本轮没有产品改造、生产写入、业务测试、QQ操作或DeepSeek调用；仅参考留档与合成样机验证。最后共享实测86%、resetsAt1793281329，未观测本任务起点，不从历史用量相减；未领取自动轮。后续仿照时先读本留档，无需等待原站仍在线。


## 最新参考：2026-10-29 记录用户指定卡片统计站的结构与筛选项，未改功能
- 用户指定http://38.76.217.217:8787/作为卡片统计参考。本次真实浏览器核对集中筛选面板、多卡候选/标签、我方卡组动态AND标签、先后攻、四种统计范围、三种排序、最低局数/显示行数、加载态及结果表/95%区间图例。
- 记录卡片统计_参考网站结构与选择项_20261029.txt。已验证与未验证分开；没有导出CSV、采集原站比赛事实或修改本项目/生产。原站数据范围和手牌口径不直接替换本项目当前前100/抽到/比例门槛，红黄蓝灰饼图偏好保持。
- 后续页面改造时先读此参考，不将本次“记录”自动扩大为范围新增或全页重做授权。无测试、部署、重启或预算领取。


## 最新口径确认：2026-10-29 单卡基准保留当前前100玩家视角，不强制50%
- 用户在核对“所选对局胜率（基准）”后明确“就不改了，只把前百当人”：保留当前前100玩家的小局视角为候选样本，榜外对手只作为该视角的对手背景，不因同场存在就额外纳入其自身样本；双方均在榜且各自合格时可各计一份。
- 因样本不是每局双方对称纳入，总体基准不必50%；继续按所选条件下已知胜负平计算，不人为归一到50%，相对基准百分点差不表述为因果提升。保留掉榜仅失效该方、重回恢复原期限等既有规则。
- 本轮仅记录用户确认，不修改统计实现/生产、不执行测试或领取预算。


## 最新执行：2026-10-29 17:13 网页与NapCat已按本次授权重启，机器人本体在录阻塞未重启
- 用户明确授权统计网页＋NapCat＋QQ机器人重启。本次一次activation-check仍watch4800在录2局，未截断/未重启watch，不重复等待；QQ本体与watch共用进程，剩余安全加载未完成。
- 独立网页27228→28928健康；本项目NapCat监听53152→33320，3001恢复，qq-status重新更新online；无真实消息测试，不称已验完整收发。只执行一次现有入口启动，没有扫码/认证API或个人QQ/IDE操作，没有部署P07。
- napcat-launcher.jsonl已产生新启动记录，脱敏转接已实际运行；observer44168记录旧进程退出、新进程与端口/状态变化。本次没有登录失败分类事件，不伪造故障验收。新版机器人控制/诊断字段仍未加载。
- 证据workflow-results/restart-web-napcat-20261029/重启结果.txt、operation.json；一次性脚本tools/restart_web_napcat_once_20261029.ps1禁止重跑。网页和NapCat本次重启例外已用完，不能自动追加；机器人剩余重启按既有安全空档/固定PyCharm入口处理。


## 最新交付：2026-10-29 17:08 NapCat旁路记录已运行，登录层脱敏转接待下次正常启动
- 用户明确要求故障发生时必须有日志，并澄清目标是尽量不断线/自动恢复登录。不是仅提醒需求；本次只补日志，未授权扩展到自动重启/认证或迁移。
- 新bot/napcat_observer.py与查看NapCat诊断.cmd部署；独立只读记录PID44168已连续4次心跳，每约5秒记录本项目进程/退出码/端口及QQ状态年龄。watch4800、网页27228、NapCat监听53152前后未变，无服务重启/认证/QQ发信。
- 当前控制台不可读，console_coverage=false已明确记录，不能声称已记录QQ登录失效原因。napcat_start.py已备份部署脱敏stdout转接，仅下次用户正常启动时生效，napcat-launcher.jsonl尚无日志。现有observer只覆盖本机会话，无系统自启动，不冒称跨重启常驻。原qq-diagnostics仍待watch安全加载。
- 最终相关66项本次新通过（含9项新增日志用例），日志workflow-results/tests-99874723812b6a230c8403d0a6786b36f16eab595b1661a606fb090c1d938660.log；首轮受限临时目录失败已记录，非缓存或全量。workflow新增旁路映射，napcat_start关联新用例。
- 证据workflow-results/napcat-observer-20261029/日志机制与覆盖说明.txt、deployment-update.json、verify-deployment-update.json、production-source-backup/、runtime-after.json。日志仅元数据/固定分类，单层约3MB、7天未更新清理，无原消息/二维码/凭证。控制台marker仅线索，不能冒充服务器判决。
- 共享实际11%→18%，resetsAt1793281329；不领取自动轮、不复用历史预算。下次先检查observer心跳及日志覆盖，不为测试主动断线；自然/用户正常启动后再确认登录层日志，尚不能保证本次14:40故障的历史根因可追溯。


## 最新需求澄清：2026-10-29 饼图红黄蓝/没有为灰，QQ重点为掉线后及时告知人工登录
- 用户指定饼图红黄蓝三配色，没有/零值为灰，覆盖此前蓝绿橙灰偏好；未知与已确认没有仍需标签/口径分开。已同步计划.txt，未改生产样式。
- 用户澄清“不会无限次重复”指反复掉线却不知道、最后才发现要手动登录，不是要求新增总重试时限。撤回上轮助手建议的1小时总重试上限，不将其作为需求。
- 下一优先核验现有本机offline/attention通知是否真正可见、是否明确提示需人工登录、持久状态与恢复提示；不能以通知进程exit0或代码部署代替视觉验收。不承诺免扫码，不自动登录或重启。
- 本轮仅需求登记，无源码/生产修改、测试、重启、QQ消息或新预算领取。


## 最新诊断：2026-10-29 16:42 QQ再次要求扫码，服务曾长期不可达，现已重新连通
- 用户要求看日志确定办法。本次只读确认14:40:47断线，14:41:28第6次失败冷却，之后每15分钟连接被拒绝，直至16:41:09连通；本项目NapCat进程16:40:44新建。watch4800、网页27228保持，没有工具重启/认证/发信。
- NapCat fileLog=false、logs为空；qq-diagnostics日志未产生，新控制/诊断版本仍未加载。14:35—14:50未见匹配Windows崩溃事件，但不排除无事件退出。不能从接口拒绝判定具体顶号/票据失效/风控；当前普通QQ进程存在不等于已证明同号冲突。
- 当前已恢复接口，不重复重启或扫码。冷却是失败后的保护，不是QQ需扫码的根因；缩短冷却无法修复登录。安全空档加载已部署诊断，另需NapCat生命周期/登录错误脱敏证据才能定根因，不直接开启无保留限制的原始消息日志。
- 详细证据时间线及处理分支：workflow-results/qq-login-drop-20261029-1642/诊断结论与处理办法.txt。本轮无功能改动、测试、生产写入或新预算。


## 当前复核：2026-10-29 13:45 只读重建现状与剩余待办，避免重复开发
- 本轮只读实时健康：网页27228、watch4800，在录2局；QQ旧状态online不足以证明新控制/日志已加载。没有activation-check、测试、部署、重启、认证或发信，无新预算/DeepSeek调用。
- 最新QQ诊断4项生产摘要匹配；旧手动重连清单qq.py/connection_status.py被后续诊断合法取代，不能当回退。活跃源码与维护副本23项差异（bot15、tests6、watch及reference），主要是P07/最新主题/共享模板及编码修复待发布。
- P03/P04/P05及先前P10/P11/P16已在独立网页上线；P06仅60条匹配、40条待核验。P07与最新P10维护副本已修复完成未部署，不重复外包返修；QQ新控制/诊断源码已部署待安全加载。
- 下一步先准备统一发布及配套验收，再推进P08/P09。P13/P14/P15/P17仍待实现；P11全链/P12整体验收/P16证据不足原因计数仍有缺口。“实际影响我方”保持取消。
- readme及计划正文部分状态仍停留10月28日；以本入口最新事实为准，不用旧总额度估算安排剩余任务。详细复核与清单：workflow-results/current-audit-20261029-1345/当前情况与待办.txt。


## 最新修复：2026-10-29 13:41 QQ详细诊断与查看入口源码已部署，运行待加载
- 用户再次报告NapCat能收消息但不回复，之后自行重启恢复，要求更详细日志。已停止重复发指令/读群历史。此次日志可确认13:17:53断开、13:18:34六次失败后900秒冷却、13:33:34连回；后续旁路50秒没有受控测试消息，不能用0事件判定丢失或过滤。
- 新增qq_diagnostics.py：逐阶段记录连接/冷却、每分钟心跳及计数、消息到达和过滤理由、处理耗时/异常类型及代码位置、发送排队/API返回码或超时。随机trace串起同一次事件；不保存正文、卡名、账号/群号、凭证或API原文。约1MB×3文件轮转，仅清理确切自有诊断文件中7天未更新的文件；记录失败不影响业务。
- 生产新增“查看QQ日志.cmd”，读取最近25条；日志为data/logs/qq-diagnostics.jsonl。4项文件按摘要保护/备份后部署，verify-deployment一致；只读查看入口已执行、准确提示尚无详细日志。当前PID4800未带diagnostics_version，运行尚未加载，不称已经采集；不为日志中断录制或工具重启。
- 新执行相关QQ/启动114项通过（含5项日志回归）；不是全项目全量。证据workflow-results/qq-diagnostics-20261029/日志说明.txt、deployment.json、verify-deployment.json、test-plan.json、production-source-backup/；tests-03bc2932692c25c995563c768ca71261402365bef3ff04ff15b0409aa8f154fc.log。
- 下一起点：原watch入口安全加载后核对diagnostics_version=1和runtime_start/当前PID，再用正常用户指令形成真实链路；不自动登录、不无限重试、不自动重启NapCat。P07仍维护副本完成未部署。人工工作未领自动额度、未测用量。

## 最新修复：2026-10-29 13:08 QQ诊断与手动重连改进源码部署，运行待安全加载
- 用户已确认真实群回复恢复，并要求诊断及简化重连。最初证据仅能确认手机收到、NapCat心跳在线但新消息未推送，不能证明风控或Rkey导致；群历史查询可能触发历史图片Rkey刷屏，已停止。重启后六次接口失败进入15分钟冷却有状态/日志证据；PID变化期间的旧进程恢复延迟不硬归因。
- 修复明确缺陷：在线读取时也检查人工resume请求，保留未完成读取任务避免半帧取消；人工重连不记网络失败。请求编号确认防止旧online假报成功，新增process_id/控制版本/最近心跳与消息时间；只保存元数据。resume-qq.bat调用新版工具8秒内报告本次确认或尚未确认，不自动登录/重启。
- 3个生产源码qq.py/connection_status.py/launcher.py按既有摘要保护、备份后部署，verify-deployment一致；生产CLI只读确认运行仍旧版。一次activation-check：PID4800在录2局，不重启，不重复检查同阻塞。新连接控制/事件时间待安全空档从PyCharm固定watch Run加载；不能称在线运行已经具备新能力。
- 本次新执行相关QQ/启动109项通过（含6项新回归），不是全项目全量。证据workflow-results/qq-manual-reconnect-20261029/诊断与重连说明.txt、deployment.json、verify-deployment.json、production-source-backup/、test-plan.json；tests-90aad91f1a26f7656c3d3c05fc43ac89c747a8895de51a763839ae0e12562309.log。未发送QQ消息、未登录、未启停服务。P07源码合入未部署状态保持。
- 下一起点：保留在录对局，安全加载后验证connection_control_version=2及用户一次人工重连；不要把源码部署当运行验收。人工任务未领取自动额度、未测共享用量。

## 当前恢复：2026-10-29 13:00 QQ接口已连通，当前机器人PID4800
- 用户要求直接连接。新实测NapCat身份/在线只读探针通过；qq-status已online、冷却归零、恢复请求已消费。当前8787健康watch_pid=4800，3001 Established客户端也为4800；旧32368不能继续当当前进程。独立网页27228保持。进程变化不是本工具执行重启，不据此推断具体人工启动过程。
- 此前预计13:11重试已被当前状态取代，无需继续等待该时间。仅确认接口恢复，尚未验证用户群指令的实际回复，不能称完整收发验收通过。没有发QQ测试消息、重新登录或工具启停。
- 证据workflow-results/qq-no-reply-20261029/direct-connection-restored.json。下一起点让用户再试群指令；P07仍维护副本已完成未部署，生产功能加载不可仅凭PID变化作推断。

## 当前恢复：2026-10-29 12:59 用户已手动重启NapCat，机器人仍处于冷却
- 用户确认重发指令在手机可见；旁路50秒仅2个在线心跳、0消息。此前群历史查询可能触发历史图片Rkey解析刷屏，已停止历史查询；Rkey错误不等于风控，也不能直接证明纯文本事件丢失原因。
- 用户手动重启后NapCat3001新监听41380、只读在线探针通过；watch32368与独立网页27228保持。机器人qq-status为cooldown、failures6，next_attempt_at1793250675.277685（北京时间13:11:15）。当前没有机器人至3001 Established连接。
- 已备份qq-status/qq-recovery到workflow-results/qq-no-reply-20261029/before-interface-resume，再写现有qq-resume.request（有效expected_self_id）；8秒及后续检查仍未消费，不能称已解除冷却或恢复。可能当前加载旧循环/等待；不通过改内存状态或重启watch绕过。
- 下一起点：13:11:15后只读复核实际自动连接状态及用户新指令，不重复NapCat重启、不发送测试消息；恢复后检查本轮恢复请求是否已消费。证据post-user-restart.json、resend-observer.json。无工具重启/QQ登录，生产仅写上述人工恢复信号。

## 当前排查：2026-10-29 用户报告QQ再次不回复，原因待确认
- 本轮实时只读：watch/机器人32368、NapCat3001监听35176、独立网页27228均在运行；32368至3001连接Established，NapCat身份及get_status只读探针通过、账号在线。旁路15秒收到1个在线心跳、0消息；没有同步测试消息，不能据此判定消息丢失。
- 未发消息、未登录、未启停、未改生产。已询问用户刚才群聊/私聊、完整指令及发送时间，等待据此定位收取/过滤/回复环节；不直接断言NapCat同步故障或再次重启。证据workflow-results/qq-no-reply-20261029/read-only-diagnostic.json。P07维护副本完成、未上线状态保持。

## 最新状态：2026-10-29 12:47 P07与P10合入维护副本，四处缺口已直接修复，未上线
- 用户明确直接修复，停止委外往返。15项摘要保护合入revision-1，旧watch编码修复保留；公开/本地卡名复用card_name、先后攻未知计数完整保留并展示、抽到固定主卡且后端拒绝Side/额外组合、详情预设仅初始化一次并修正JSON选项值。workflow新增decks与新回归映射，未引入文件名档位。
- 本次新执行P07及回归15项通过、真实Edge隔离合成5/5通过（初始化/改选/清空卡组、未知说明、抽到主卡锁定）。未重跑461项；低风险样式等沿用外部证据，不冒充本次通过。test-plan.json为实际全部变更规划而非全量执行。证据workflow-results/p07-direct-fix-20261029/完成说明.txt、stage-backup/、import-manifest.json、stage-changes.json、browser-check.json；测试tests-c7a22be88746fd3897b7de5f8e844ed6a9d9135e5389283168dc72fd8d3f2a7c.log。
- P07基础卡组统计、P10蓝绿橙灰配色在维护副本完成；P08/P09未开发。生产未写入、未启停、未发QQ消息，不能称线上已生效。既往仅网页一次重启例外已用完；此轮修复授权不视为新的重启授权。下一起点统一发布差异/备份与安全加载，P07接口与页面配套，QQ共享模板继续等watch安全加载。
- 当前人工任务未领取自动轮、未测共享额度，不推算本轮用量；无DeepSeek调用或新增外包费用。线上实际运行以先前11:43记录为历史证据，本轮未核对PID。

## 最新审核：2026-10-29 12:42 P07 revision-1仍有四处缺口，未合并
- 15项基线与交付摘要一致。集中审核复现：公开卡名索引只取name导致有名卡变卡号、先后攻未知结果被known预筛漏计、Side抽到返回主卡数据并标Side；源码确认单卡详情永久追加URL预设卡组，用户改选/清空后条件仍残留。workflow-results/p07-rev1-review-20261029/审核与返修.txt为本次完整反馈，reproductions.json/hash-review.json为证据。
- 精确排序同显示不同实际胜率的探针通过；实际分页/请求序号/门槛与配色等已有改善。只做四组合成探针，未重跑外部20项/7浏览器、461项或普通样式；mapping.patch仍有两条文件名PROFILES需顺手移除。不要求全面返修回归，仅四处定点用例与详情条件切换浏览器。
- 交付/source隔离副本留存，P07整包未合并/部署；P10方向接受但未单独上线。用户强调委外总协调成本，应集中一次反馈、控制复验。未调用DeepSeek/启停/访问生产或发QQ消息，未新领费用或自动额度。
- 下一起点：按本反馈审阅revision-2，不重复旧范围；原线上及独立watch编码修复待发布状态保持。当前人工审核未测额度，不推算消耗。

## 最新审核：2026-10-29 12:10 P07卡组统计交付需返修；未合并、未部署
- 交付P07-deck-statistics-P10-palette-20261029的15项基线/文件摘要已核对；P10蓝绿橙灰方向符合用户要求，整包暂不合并。四项合成复现：额外卡被main限定排除、未知结果计数丢失、NaN门槛返回非标准JSON、按舍入胜率导致排行颠倒。源码另确认分页不可操作、无单卡详情入口、等效最低局数未显示、详情请求缺竞态保护。返修清单见workflow-results/p07-review-20261029/返修要求.txt。
- 本次没有重跑外部461项/9浏览器，不把交付方证据当本次通过；四项复现见reproductions.json、隔离source/及hash-review.json。未调用DeepSeek或新增费用授权，P08/P09不扩入返修。
- 外部基线test_watch_unification失败是真实既有缺陷：此前参考JSON写回带BOM，watch旧utf-8读取后当空库。本次维护副本仅该处改utf-8-sig；编码合成回归1项（两种编码）新通过，实际参考库非空及首条匹配通过；baseline-backup/、baseline-fix.json及tests-a688d38620f9cbb91aa46927aca6015e566fd0ca315811463ec16b308db1cb9f.log。watch.py完整规划仍保守全量，本次未执行，不称全量通过。修复未部署/加载。
- 下一起点：用户决定是否交DeepSeek返修；验收核心统计与交互后再合并。线上运行保持下述11:43状态，本轮未查运行PID、未启停、未发QQ消息、未做生产写入。人工审核未领取自动轮，未测本轮共享额度，不推算消耗。

## 用户偏好更新：2026-10-29 后续委外配色修订，去掉棕色与紫色
- 用户明确不满意当前棕色和深紫色，要求后续再交DeepSeek。已同步计划.txt的P10，并准备DeepSeek_下一轮_配色修订任务_20261029.txt：蓝/薄荷绿/浅橙/中性灰，跨图及图例统一，已知3张以上与未知分开，业务数据/布局不变。
- 本次只更新文档与任务文本，没有改线上颜色、发消息或调用收费服务。新任务费用上限尚未填写，不能自动沿用历史5元/8元或剩余额度；文本不等于已经派发/开始执行。后续如外包已启动，以其执行状态与独立交付为准，避免并行修改同一批样式。
- 验证要求缩至1280/1024合成数据配色与可读性检查，不重复整套筛选/QQ回归。现有网页已上线、QQ待空档加载等运行状态保持，以紧接的运行交接为准。

## 最新状态：2026-10-29 11:43 独立统计网页已上线；查卡公开收录缓存修复源码已部署，QQ待空档加载
- 用户明确允许仅独立网页重启一次；本次已用完例外授权，旧网页PID12492→27228，watch32368不变、NapCat未动。23项网页源文件已备份/原子部署，verify-deployment 23项一致；真实生产只读接口与Edge验收13/13通过（无事实截图/正文导出）。证据workflow-results/unified-release-20261029/上线记录.txt、deployment.json、verify-deployment.json、live-web-verification.json。
- 独立8788对应的新样本比例、矩阵排序、用户只读边界、主题、系列/时间筛选及单请求快照优化已加载。P10构筑共享模板及P11全链性能仍未完成，P07/P08/P09未实现；手机/公网未验。share_build.py/statistics_build.html/reference_decks.json/test_share_build.py四项继续待安全watch联动加载，旧QQ页面配套保留；旧watch本机统计路由不随网页进程更新。
- 用户卡19144622已核实百鸽公开记录：OCG BLZD-JP016 2026-01-24；TCG BLZD-EN016 2026-05-08。当前源函数可正确解析，旧“暂不可用”混合网络/解析失败并缓存5分钟，不代表资料不存在；未复现当时具体失败，不硬断言原因。
- 查卡新增限量公开收录缓存；24小时内复用、刷新失败保留成功结果并标缓存、首次失败明确读取失败且30秒短缓存，TLS/网络时限/响应上限保留。已验证并种入该卡两条公开元数据（不是玩家事实）。2文件源码/测试备份部署，27项相关新测试通过，摘要一致；当前QQ运行尚未加载，不能称QQ回复已生效。
- 查卡证据workflow-results/card-release-19144622-20261029/核对与修复说明.txt、source-check.json、cache-verification.json、deployment.json、verify-deployment.json；测试workflow-results/tests-e5a9c1a6f18c07339f85e22ec5fcf66b79ade0fe2d8824caafbc3807c177d78d.log。仅一次activation-check仍在录2局，不重启/不循环，workflow-results/activation-last.json。
- 下一起点：安全空档加载watch及QQ分享相关剩余，工具不自行重启watch；网页已上线勿重部署/重启。当前人工工作未领取自动轮，最后共享实测15%/resetsAt1793262392，不作为新的自动预算授权。

## 最新状态：2026-10-29 11:30 统一发布包已准备，尚未部署；独立网页加载需一次重启例外授权
- 用户continue后继续统一发布准备。27项待发布文件均匹配已知交付/合并基线，未发现未知共享改动；源包release-files/及已有生产源码备份production-source-backup/位于workflow-results/unified-release-20261029/，release-plan.json记录完整摘要及来源。生产没有写入，没有启停服务。
- 组合候选本次新执行49项针对性检查通过，非缓存、非全量；日志workflow-results/tests-3e26f505413772cad3f0294ea43ff0ad0dc6e7603790fecb88dfa815acec0038.log。实际变更较宽测试计划另存，不误称已执行。部署前说明.txt记录候选范围、分批方案及限制。
- 实时只读：网页8788/PID12492/version3仍旧运行；watch32368在录2局。runtime-before.json及log-metadata.json为白名单元数据。未重复activation-check，不重启或截断录制。
- 完整分离尚未实现：网页可独立重载，QQ/分享与观战仍同进程。拟先部署23项独立网页候选；share_build.py/statistics_build.html/reference_decks.json/test_share_build.py等4项等安全watch加载，防止新模板/旧分享白名单404。旧watch本机统计路由也不随网页重载自动升级。
- AGENTS明确工具不重启，本次待用户明确允许仅统计网页重启一次后再做实际部署/上线验收；准备包不等于部署。未领取自动轮。开始共享48%旧窗口、最后3%新窗口（resetsAt1793262393），不能跨重置相减计算用量。

## 最新审核：2026-10-29 11:21 P16返修通过，系列/时间筛选与参数校验已合入维护副本，未部署
- revision-1四项摘要/基线一致；上轮系列搜索/标签缺失、参数校验遗漏、旧请求覆盖新错误均修复。4文件按基线保护并备份合入feature-stage-20261026-1529；独立交付未修改，生产未部署/启停。
- 本次另补recording_filters_version=3并保留card_filters_version=2；新录像页遇旧API明确拒绝展示，不静默忽略系列/时间。共享workflow最小合入交付两处映射，已检查backend/HTML均会选到新参数测试。
- 为节省重复验证，本次仅新执行参数模块9项通过与真实Edge合成浏览器6/6，覆盖系列实际点击/搜索/×、候选全选、旧成功/失败竞态、旧API兼容拒绝；未重跑外部155项/10浏览器，未验生产/公网/手机。日志workflow-results/tests-8a57676c9f0cf81d00a134393d02c085f426e894deacc42ccdbf63f3c4c53c57.log。
- 证据workflow-results/p16-rev1-review-20261029/审核说明.txt、hash-review.json、browser-review.json、test-plan.json、stage-merge.json、stage-backup/。P13/P14补充接受为设计参考，echo/msg_id能力限制已明确，仍未实施分离/窗口方案。
- 外部累计费用报2.4311元，不新领5元或自动预算。下一起点：P16连同已有P03/P04/P05/P10/P11待统一生产差异核验、备份、安全加载及生产验收；新模板接旧API会显示待更新。P16核心系列/时间源码已完成，对手证据不足原因计数仍缺；P07/P08/P09等继续按计划。工具不重启。

## 最新审核：2026-10-29 11:02 P16筛选交付发现三项缺口，暂不合并
- 交付deepseek-delivery/P16-filters-and-design-revision-20261029，独立round-p16-filters-20261029；4项完整摘要及维护基线一致，外部报费用0.2820元。原152项/9浏览器是外部证据，本次没有重复整跑。
- 本次针对性核验复现：①系列使用原生多选，缺要求的搜索/标签×交互；②internal=bogus、deck超长/101项仍返回200，统一校验未完成；③反向时间本地拒绝未递增request，延迟旧成功响应会覆盖新的错误提示。证据workflow-results/p16-review-20261029/parameter-review.json、browser-review.json。仅合成数据，未接生产。
- 已生成具体返修文本workflow-results/p16-review-20261029/返修要求.txt；新参数测试需补独立workflow映射。P13/P14旧7项多数已回应，仍只是设计；通知uncertain方案不能假设echo可用于持久查证或消息接收方能幂等展示，实施前需明确能力限制。
- 本轮不合并、不改独立交付、不部署或重启；维护副本原P16仍缺系列/时间，其他待部署项保持。未领取自动预算，未追加DeepSeek付费授权。返修须沿用已获准本轮累计上限，不能重置费用。

## 最新审核：2026-10-29 10:50 四项只读/样式交付已集中审核，两处样式合入维护副本
- 交付deepseek-delivery/P16-P13-P14-P10-20261029，费用外部报0.1878元，未新调用收费服务。两文件摘要/基线一致，备份后合入feature-stage-20261026-1529；补正已知4张及以上误用未知色，保留原数值口径。独立副本未改，生产未部署/启停。
- 本次节省重复验证：只新做4项合成真实Edge检查（1280/1024的4张以上配色、长标签/卡名换行）及3次只读参数核验；全部符合审核预期。外部74测试/4浏览器仅引用，不称本次新通过；相关套件已规划，未重复整跑。
- P16系列/时间缺口确认；非法outcome为200空结果，但非法card也是200+error，不是报告所称已有400。后续统一错误契约。D2改列解释性缺口，未知仍不匹配；D3改列遗留API清理，不恢复“全不选=排除全部”。两个否定卡组固定not_drawn，勿按四组均三模式实施。
- P13/P14仅作为设计参考：网页进程含写库worker，不是整个进程只读；多个事务写方不叫单写者，保留现有worker锁及幂等交接；停分享任务却要求8787继续访问存在矛盾，需先明确分享HTTP/隧道独立生命周期。关窗/Job Object/发送结果不明均需安全设计，不授权执行半方案或重启。
- 证据与完整实施前修订项：workflow-results/batch-review-20261029/集中审核说明.txt、hash-review.json、parameter-review.json、browser-review.json、stage-merge.json、stage-backup/。P16未开发G1/G2，P13/P14未实施，P10仍部分范围；后续读取上述修订项，不能直接照外部方案执行。已有待部署状态保留。

## 最新审核：2026-10-29 10:37 P10基础样式交付已审阅并合入维护副本，QQ主题资源遗漏已补修
- 交付deepseek-delivery/P10-style-20261029，独立round-p10-20261029-1015。12项完整摘要/基线一致。保留柔和饼图配色、图例和共享主题；P10仅部分范围，不称整项完成。外部费用报告1.3548元，无新收费调用或追加授权。
- 本次发现QQ分享构筑页引用新theme但分享资源白名单缺项，合法链接返回404；已复现并补修，增加有效/错误/到期分享链接回归，未扩大下载或管理权限。14项按基线保护并备份后合入feature-stage-20261026-1529；独立交付未修改，生产未部署或重启。
- 本次新相关测试126项通过（审核副本预加载公开卡名缓存，不访问无关卡库更新）；真实Edge合成数据14/14，补齐排行、详情、下载、两档布局及QQ主题与到期检查。外部103项/9项不当本次新通过，手机/公网/生产新版仍未验收。初轮环境缺目录导致6项报错，补齐后通过，详见审核说明。
- 证据workflow-results/p10-review-20261029/审核说明.txt、hash-review.json、share-theme-reproduction.json、browser-review.json、stage-merge.json、stage-backup/；测试workflow-results/tests-5850ca3f6a3496acce747097d66fb7ed37d40b0229cc9b7b833a92c3dbb1b5d8.log。共享workflow仅新增theme.css→web映射。
- 下一起点：P10连同P03/P04/P05/P11及P06优先级元数据仍待生产差异核验、备份部署、安全加载和生产/QQ分享页验收；不重复实施既有样式。P06剩40条、P07/P08/P09及后续事项仍按计划，工具不重启。

## 最新状态：2026-10-29 05:32 P03维护副本完成，P11减少卡片统计重复快照；均未部署
- 本轮最后实测共享用量2%→15%（13个百分点），已收尾并锁定窗口；P03/P11/P06相关新测试分别102/147/120项，互有重叠不相加。本窗口不追加或重开轮次。
- 同轮继续P06：已在内存解码新附件100条，60条与既有参考完全匹配且名称原已一致，确认57条既有参考name_priority=20261028；186条参考/182条解析规则及卡片、系列、阈值、分差不变，未改卡组名。另40条无完全匹配，未硬猜或新增长期玩家卡表副本，P06仍部分待核验。证据workflow-results/p06-reference-labels-20261029/核对说明.txt、audit.json、reference-before.json；新增一条reference_decks.json测试映射，相关新回归退出0，日志tests-5623703de3090a22e11a55f44971abcfedd06864c0d0ed1f1b32c250cba83da9.log。未部署或刷新生产分类。
- P03已从用户页/源录像弹窗移除排除、恢复及人工复核入口；旧管理GET路由404，统计门户POST一律403，本机合法网页凭据也无管理权限。没有另建HTTP管理员入口；原Python维护逻辑、既有排除、原到期与查询下载保留。修改在feature-stage-20261026-1529，生产未写入、未加载、未重启。
- P11仅完成单请求内快照共用：卡片统计排行/投入局数/样本N由3次eligible-fact快照改1次；没有跨请求缓存或事实落盘。每次新请求仍重新核验排除/榜单/来源/到期。整项性能优化未完成，不能称5秒延迟已解决。
- 本次新执行P03相关102项通过，P11后相关147项通过（有重叠不相加、非缓存）。纯合成事实的真实Edge验收9/9，含四页/弹窗无管理控件、查询下载保留、合法会话伪造写入403、旧管理入口404、优化前后完整响应相等。合成接口三次中位8.9→6.4ms，只作小样本对照，不外推生产或公网。
- 交付及证据：workflow-results/p03-20261029-0526/本轮交付.txt、changes.json、backup/、browser-acceptance.json、production-final-check.json；P11 workflow-results/p11-request-snapshot-20261029/changes.json、backup/、browser-timing.json。完整新测试日志路径在交付TXT。9个相关生产摘要未变；只读健康watch32368 running，不等于本轮代码已加载，不重复activation-check或重启。
- 下一起点：P03/P04/P05/P11待统一核对差异、明确部署范围并备份，再安全加载与生产浏览器验收；不能只部署新模板绕过旧API兼容问题。P06剩余40条需可靠证据且不扩展事实副本；下一开发项P07预计10—18点，本轮余量不稳妥，不新开；P07/P08/P09仍未开发。DeepSeek独立交付保留不动。

## 最新审核：2026-10-28 23:30 DeepSeek返修通过，P04/P05已合入维护副本，未部署
- 本轮共享实际用量42%→56%（14个百分点），已收尾并锁定当前窗口；没有领取或续用其他历史预算。
- 已只读审核revision-1的8项交付摘要、修改前生产/维护副本基线及外部费用报告（累计0.9174元）。原三项问题已修正；额外修复Fraction负阈值绕过校验与前端超过100%未拒绝的边界。独立交付目录未修改。
- 本次新执行原修订相关157项通过，边界修复后相关109项通过（互有重叠，不相加）；真实Edge合成数据10/10，包括精确门槛、旧API兼容、N=0、矩阵人数标签及滚动表头。外部84项及7/7不当成本次新通过。证据workflow-results/auto-rev1-review-20261028-2318/审核结论.txt、hash-review.json、browser-review.json；测试日志见审核结论。
- 按8项共享基线逐项保护并备份后合入feature-stage-20261026-1529，清单stage-merge.json与stage-backup/。生产没有写入、没有部署或重启；不能称运行已生效。P04未来卡组/对局内排行仍随P07/P08/P09实现，不因通用helper已写就标全部完成。
- P11只读诊断已审阅，当前证据支持统计接口计算/响应为热点，不能把load事件时间当数据就绪，也不能外推手机公网；报告一处5.4—9.7秒与表中样本不符，不采纳该范围。下一轮考虑重复snapshot/聚合及响应体，缓存必须守原14天到期与版本失效；本轮未做性能优化。
- 只读健康watch32368仍在录2局，不重复activation-check或重启。P02待安全加载缺口保留。下一起点：明确生产部署范围并备份核验，安全加载后生产浏览器验收；或在无加载授权时推进P03（预计4—8点），不重做已验收项。自动预算以JSON及最新20点指示为准，计划正文旧40点不构成新授权。

## 最新审核：2026-10-28 DeepSeek P04/P05已收件，审核发现问题，暂不合并
- 用户要求审核并在质量允许时交更多任务。固定交付deepseek-delivery/P04-P05-20261028/交付说明.txt，独立副本round-p04-20261028-2020，外部报费用0.3872元；8个交付摘要及生产修改前基线本次核验一致，未部署。
- 本次复现P05使用人数重读原始构筑deck_type，绕过可靠首局统一身份；P04前端将0.014%舍入0.01%后错误放行1/8000。另新HTML缺少sample_baselines兼容检查，旧API会被静默渲染为空结果。原外部150/68测试及浏览器8/8、7/7未覆盖这些情况，不当作本次新通过。
- 证据deepseek-delivery/P04-P05-20261028/evidence/gpt-review-reproductions.json；返修文本deepseek-delivery/P04-P05-20261028/GPT审核与返修要求.txt。尚未通过工具向DeepSeek发送，需用户转交此文本。P04/P05保持待返修，不自动部署。
- 后续仅在返修验收完成且原8元累计授权仍充足时建议P11只读性能诊断。不得重开8元预算，不改生产或共享副本。DeepSeek已披露曾改共享tools/project_workflow.py测试映射，后续要作为共享外部改动保留审阅。


## 最新状态：2026-10-28 20:15 P02已部署及生产网页验收，机器人加载待在录空档
- 用户直接要求先完成P02；本次已将5个实现文件及12个测试逐文件备份部署，生产基线匹配，17项verify-deployment摘要一致。清单与备份：workflow-results/p02-20261028/deployment.json、backup/；摘要证据verify-deployment.json。
- 本次新执行相关测试199项通过，workflow-results/tests-88f90258bf2c4c074db69079f6e2623578d3725fc761b3b74a61dfa1238dbd70.log。首轮受限本机接口卡住，仅终止本轮测试进程后重跑通过；不是缓存结果。
- 生产8788网页真实浏览器13/13通过，workflow-results/p02-20261028/browser-production.json；模板按请求读取磁盘，无网页重启。隔离Edge及本地会话已清理。
- 仅一次activation-check：watch32368在录2局，blocked_recording；没有加载或重启，不循环等待。P02仍缺机器人安全加载与加载后只读运行验证，不能标为全部完成。证据workflow-results/activation-last.json；收尾workflow-results/p02-20261028/收尾.txt。
- 共享用量31%→33%，resetsAt1793205451；仅记录实际共享变化，不领取自动轮、不复用历史预算。下一起点是安全加载及运行确认，已部署和已验收部分不重复实施。


## 最新交付：2026-10-28 20:10 P00合并、恢复提醒拆分、10项失败归因与浏览器验收
- 本轮按用户指定完成三项收尾：生产与维护副本差异归并、手动恢复提醒状态修正、10项失败逐项归因；并完成录像筛选的真实浏览器验收。未领取自动轮、未记录额度变化，共享用量本轮未观测。
- P00 已完成（维护副本内）：16个文件先按字节/编码/换行/内容四层分类，确认11个bot文件与4个测试为“生产=旧版+DeepSeek改动”，维护副本在这11个bot文件上无独立逻辑修改；而维护副本的 test_bot/test_groups/test_card_search/test_replay_delivery 比生产新（含 connected 前置、分享页与文案新断言），test_qq_recovery.py 仅存在于维护副本。合并规则改为“生产代码进副本 + 保留副本较新的测试 + test_card_extras 恢复 connected=True + test_bot 增加默认前100启动断言”，不是任一方整目录覆盖。合并前19个文件备份 workflow-results/stage-premerge-backup-20261028，清单 workflow-results/stage-merge-20261028.json，分类证据 workflow-results/reconcile-stage-vs-production-20261028.json。合并后16个文件中15个与生产逐字一致，test_card_extras 仅多一行前置状态。
- P01 已完成归因（不预设全部既有无关）：10项中4项在合并维护副本测试后直接通过（test_card_extras 群发、test_bot 分享页、test_card_search 卡图分段、test_groups 群指令文案），说明生产测试落后于副本；4项属“测试缺必要前置 connected=True”（test_groups 私聊、test_help_and_window×2、test_player_history）；1项旧文案断言（test_setup_and_runtime 期望“还没有订阅”，现为“未订阅，默认仅查看…”）；1项旧契约断言（test_standalone_replay_index 期望 visible_replays 返回 None，现返回空列表）。未发现需要修改实现的真实缺陷，也未删除测试、未放宽离线禁止发送等保护；修改后10/10通过，目标套件297项通过，日志 workflow-results/tests-33f575b2a380462d5de61f759ec2813a55e3687c74483e8c520daf467203d148.log。
- 任务2 已修正（仅维护副本）：RecoveryPolicy.reset() 拆为 reset_retry()，只清 failures/next_attempt_at，保留 alert/offline_since（同一故障不再重复提醒，稳定恢复后仍补发一次）；保留 reset 兼容别名。consume_resume_request 增加“状态损坏拒绝恢复”保护；run() 在启动与主循环统一消费恢复请求（暂停状态下丢弃启动前旧请求，避免重启自动解除暂停）；connection_status.py 与 launcher.py 不再删除 qq-recovery.json，恢复请求只清重试预算，不丢提醒去重状态。test_reliability 22项、startup组51项全部通过，覆盖用户列出的6类用例（含“重启后冷却与去重仍有效”“正常在线时start-all不额外连接”）。
- 任务4 浏览器验收：以隔离方式（Edge headless + CDP，独立配置目录）对“维护副本代码 + 生产事实库只读”的隔离站点(127.0.0.1:8791)执行13项真实点击验收，全部通过：双方各自“抽到A且没抽到B”、未抽到多张全部/任一、标签×删除、全选只作用于当前搜索候选、全不选=不限制、清空全部条件后标签/模式/勾选/请求一致、双方前100与卡片条件组合、榜单过期提示“按最近一次完整名单判断”、额外卡不进入抽到条件候选、没带进卡组不算没抽到、卡片统计页共用控件语义。证据 workflow-results/browser-acceptance-recordings-20261028.json。验收中发现“清空全部条件”未重置模式/关系下拉，已在维护副本修复并在隔离站点复测通过；生产页面仍是修复前版本（用生产8788复测为10/12，差异即该缺陷）。
- 状态区分：源码完成=维护副本（P00/P01/任务2/reset修复）；生产部署=未做，16个生产文件本轮哈希未变；运行加载=未做，未重启watch/NapCat/网页服务，未触发activation-check；实际验收=隔离站点浏览器13/13，生产页面仍为旧版，不能称已加载。未发QQ测试消息、未操作登录扫码、未复制或删除生产事实库、未购买服务、未截断在录。
- 仍缺：①把维护副本本轮改动安全合并回生产并部署（需另按流程备份+摘要）；②在录空档安全加载并只读确认 recovery 行为与默认前100自检；③生产页面加载 reset 修复后重跑同一浏览器清单；④“主卡类卡从Side换入当局主卡”当前库中无同时存在main/side的卡（workflow-results/side-swap-evidence-20261028.json 记录0例），只能由按局构筑语义与单元测试保证，待有真实样本再补运行验证。
- 本轮工具新增：tools/reconcile_stage_production.py、tools/merge_stage_from_production.py、tools/fix_failing_test_fixtures.py、tools/rewrite_recovery_tests.py、tools/browser_acceptance_recordings.py、tools/probe_side_swap_evidence.py；tools/project_workflow.py 增补 connection_status.py→startup、card_extras.py→card_search 映射。交付说明见工作区《QQ观战统计_本轮收尾_20261028-2010.txt》。

## 最新文档：2026-10-28 项目准备文件统一为readme.md和计划.txt
- 用户要求项目中准备readme.md和计划.txt。已在当前工作区根目录建立readme.md，说明项目位置、现状、启动/恢复/关闭边界、统计口径、合并/检查/预算约定；将完整18项详细计划迁移到计划.txt（UTF-8 BOM、Windows换行），作为唯一详细计划正文。
- QQ观战统计系统_详细计划.txt保留为旧链接兼容指引，QQ观战统计系统_未来修改计划.md也直接指向计划.txt，避免多份正文分叉。今后详细计划更新和交付使用计划.txt；PROJECT_HANDOFF仍唯一最新执行交接入口，预算JSON仍权威。
- 本次仅工作区文档整理，未覆盖生产D:/pythons/qq-replay-bot/README.md，没有合并源码、运行测试、部署、重启、认证或QQ消息。外部16文件差异及10项失败待归因仍保留，下一执行起点仍P00。检查“关闭窗口即停止”等目标未错误写成已实现。

## 最新计划：2026-10-28 纳入DeepSeek改动，后续详细计划统一TXT
- 用户提供C:/Users/12783/Documents/deepseek-harness/default-workspace/qq-replay-bot-对话改动说明-20261028.txt，要求据此修订计划，今后详细计划用TXT。已生成QQ观战统计系统_详细计划.txt（UTF-8 BOM、Windows换行），原QQ观战统计系统_未来修改计划.md改为指向TXT的入口；PROJECT_HANDOFF仍唯一最新执行交接入口，预算JSON仍权威，读取旧计划入口后须继续读取TXT。
- 已只读核对生产源码：手动恢复reset及冷却中消费请求、start-all探活后清冷却、随机一卡复用含发行信息的详情并加锁、默认前100启动自检、独立not_card/opponent_not_card、全选当前过滤候选/全不选解除限制、internal双方前100均有实现；调整为已有源码/待相应加载或剩余浏览器验收，不再重复全项开发。网页服务已加载及接口数据为外部说明报告，本次未重启或重新实测。
- 外部报告410项全量8失败2错误及相关新增用例通过，均未在本次重新运行，失败是否既有/无关尚未独立归因。后续先按失败项最小核查，不盲改测试掩盖真实缺陷。默认订阅录像按收录时对手排名，新增双方当前前100按快照，不能把启动自检当作规则已改成当前榜单；过期名单仍不能标实时。
- 外部列出的16个生产文件与feature-stage-20261026-1529均有字节差异，尚未同步；不能直接用旧stage或旧摘要清单覆盖。下一起点P00先核对并三方合并，保留外部更新，再按计划做P01/P02归因验收与安全加载。证据workflow-results/deepseek-handoff-reconciliation-20261028.json记录源码摘要和资料来源，不包含账户、消息或对局副本。
- TXT包含18项执行单元、现状、目标、验收和成本，剩余粗估120—238点（可读作约120—240点），仅规划估算、不追加预算。保留卡片/整体对策牌≥1%、矩阵排行≥10%、饼图优先、纯用户网页、完整网站接入、服务拆分、关闭运行窗口即停QQ/NapCat及start-all仅补启等要求；实际影响我方已取消。
- 本轮仅文档及只读核对，无功能源码修改、生产写入、测试、启动/停止服务、认证或QQ发信。资料中的执行步骤未自动执行；历史PID/在线及样本快照不当作当前运行事实。

## 最新追加：2026-10-28 关闭运行窗口即停止NapCat和QQ机器人（后续实施）
- 用户补充：之后运行start-all自动补启尚未运行的组件，已运行组件直接复用、不重复启动或重启。用户关掉NapCat/QQ运行窗口后保持停止，直到下一次明确运行start-all再恢复；检查窗口分别显示网页、观战、NapCat、QQ机器人真实状态，登录待确认不冒充在线。扫码/验证仍由用户处理，不做反复登录。
- 用户明确要求关闭命令行运行窗口就停止NapCat和QQ机器人，不再依赖任务管理器，并再次明确加入计划。本项覆盖此前“日志查看窗口关闭可不停止服务”的模糊方案：需有清晰的NapCat/QQ机器人运行窗口，其关闭动作负责停止两者，不只隐藏窗口留下后台实例。
- 仅停止本项目NapCat及QQ机器人收发，观战采集与统计网页继续运行；窗口清楚标注其控制范围。start-all启动检查结果窗口与服务运行窗口明确区分，不误把关闭检查窗口当作已关服务。现有QQ与watch同进程，实施须先隔离QQ任务生命周期或通过受控停止信号，不能为停止QQ而结束watch进程或截断在录。
- 停止后不得被启动器、Worker恢复或QQ重连循环自行拉起；待发送通知和订阅持久保留，用户下次明确启动再恢复。优先有序关闭，必要的进程兜底只定位本项目身份，不能误关个人QQ。验收窗口X/控制台关闭及异常退出、无残留/自动复活、在录与网页不中断、下次启动单实例。当前只登记，未执行关闭/重启或功能修改。

## 最新追加：2026-10-28 NapCat可见日志窗口（后续调整）
- 用户确认希望启动时能看到NapCat日志，方便处理掉线、扫码及错误；加入后续计划，不立即改动。此前单次授权重启使用后台启动，故start-all只显示检查窗口，不能把缺少第二个窗口当作未启动。
- 后续为NapCat提供可见日志窗口或可打开的日志查看入口，保留start-all检查结果窗口；已有实例仍复用，查看日志不能引起重复启动、登录或观战/网页重启。明确日志窗口关闭与服务停止的关系，避免误关；本机凭证及二维码不复制到公开页面、通知或诊断导出，分享诊断需脱敏。
- 本次仅登记准则，无生产修改、重启、测试或新预算。

## 最新状态：2026-10-28 用户授权仅重启NapCat一次，现需人工扫码
- 用户明确答复“允许，仅重启NapCat一次”，这是本次对AGENTS工具不重启规则的限定例外，不得扩大到watch/网页或后续重启。执行前复核本项目安装路径、主进程/Worker身份及健康PID，只停止匹配本项目的NapCat启动器和QQ进程，随后通过原bot.napcat_start --attempt启动一次；无删除/修改登录数据、无QQ测试消息、无认证接口操作。
- 单次操作记录workflow-results/napcat-once-restart-20261028.json，脚本restart_napcat_once_20261028.py有一次性记录锁，禁止重跑。重启后新二维码文件已更新，3001未就绪，需要用户手机确认，已停止进一步尝试；NapCat自身可能刷新等待中的二维码，不是本工具循环登录。已在Codex打开原本机二维码文件供用户手动扫码，没有复制或输出二维码链接/令牌。
- 观战watch3032、独立网页26308前后未变，运行继续。收到用户完成扫码的答复后，仅只读核对账号/在线状态及新群消息，不自动再重启；当前尚未宣称群回复恢复。旧watch尚未加载QQ恢复和查卡发行字段，不能把本次仅NapCat重启称watch升级。

## 最新确认：2026-10-28 工具号手机可见新群指令，NapCat未同步，等待单次恢复授权
- 用户明确工具号手机QQ可看到刚重发的群查卡指令，结合前次指定群历史停滞、OneBot接口/心跳在线，故障范围缩小为NapCat侧群消息同步/上报，而非消息未送达手机；仍不据此判定风控或具体底层原因。
- 已检查现有启动器只复用现存NapCat，不会自行修复这种接口在线的接收停滞。提出最小恢复方案：仅本项目NapCat单次重启，保留登录数据、不动观战/网页；若需扫码人工处理，不自动循环登录。AGENTS.md明确工具不执行重启，已向用户请求本次明确例外授权，未收到前不得执行。
- 本次只读核对并记录用户答复，未重启、未操作认证、未发送QQ消息、未改功能代码或运行测试。下一步先读取用户对单次NapCat重启的答复；授权后需重新核对目标PID/路径和观战健康，只处理本项目NapCat，恢复后验证新消息上报，不反复重启。

## 最新诊断：2026-10-28 群查卡不回复，QQ接口在线但消息同步待核对
- 用户报告群指令“查卡 神碑的锋芒”不回复，NapCat启动窗口无新消息，另一QQ向有工具号的指定群发送。只读检查账号绑定及get_status online通过、watch3032与3001已建立连接、群指令和免@及所有用户权限开启、ForcePushEvent开启；无qq-paused/qq-recovery文件，恢复模块仍未加载。未重登、未发测试消息或重启。
- 被动12秒只收到lifecycle与heartbeat，没有消息事件（不能据此断言测试消息恰在监听时间内）。用户重发后，指定唯一匹配群的最近20条及显式最新5条历史仍仅出现约十几分钟前的匹配指令及机器人回复，解析为card_search正常，最新消息年龄最后观察1124秒；机器人旧回复含候选与卡片详情，未输出或复制正文/身份。一次群成员信息查询超时，没有反复尝试。此现象提示NapCat/QQ收消息可能停滞，不足以认定风控或封号，也不证明代码过滤。
- 已请用户核对工具号手机QQ是否看得到刚重发的群消息，以区分服务器送达与NapCat同步问题。下一起点先看用户答复，再决定只读核对或最小恢复；不强制重登/反复启动，不中断观战。诊断证据workflow-results/qq-group-reception-readonly-20261028.json，无代码改动、测试或生产写入。

## 最新交付：2026-10-28 18:23 查卡增加发行卡包及日期，待安全加载
- 用户直接要求查卡追加格式如OCG BACH-JP044 (2021-10-16)。bot/card_search.py在准确命中及候选选卡详情末尾补OCG/TCG发行编号和发售日期，保留原卡名、效果、卡图与百鸽链接；搜索候选列表不逐张请求。普通查卡API没有发行字段，已核对百鸽卡片页avail中的地区/pack/日期对应关系；未声称穷举所有再版。
- 固定https://ygocdb.com/card/<卡号>直连、TLS默认校验、3秒超时和2MiB响应上限；128项内存缓存，成功24小时、失败5分钟。发行请求失败或无可靠记录显示暂不可用，不影响卡名效果；校验日期、不拼凑年份。只缓存公开卡库信息，不复制玩家事实。真实公开灰流丽核对得到OCG MACR-JP036 (2017-01-14)、TCG MACR-EN036 (2017-05-05)，workflow-results/card-release-public-verification-20261028.json。
- 24项相关本次通过，workflow-results/tests-4b38fb55b242118998212a6c054944e1fffbd6e7452012b357cdff737a38ffd3.log；首轮映射格式错误未执行测试，补正确profile后发现两处旧发送mock未设置connected（前次QQ保护要求），已补模拟在线状态后通过。只修改测试fixture，不撤销离线禁止发送保护。tools/project_workflow.py维护card_search映射，无全量或QQ真实消息。
- 仅card_search.py已备份部署、摘要一致，workflow-results/card-release-info-deployment-20261028.json。watch3032仍在录2局，本次只一次activation-check blocked_recording，未重启/等待/操作IDE，故尚未在线加载。前次QQ恢复也仍需安全加载，不能称已生效；下次固定PyCharm watch Run安全加载后一起验证。
- 本次为用户直接查卡功能跟进，不复用已结束的QQ20点预算，不领取自动轮。最后共享69%、resetsAt1793187319；后续从本交接继续，不重做已完成源码。

## 最新交付：2026-10-28 16:08 QQ掉线提醒与有限恢复源码已部署，待安全加载
- 用户本轮单独授权最多20个百分点，仅QQ掉线提醒与有限恢复。起点共享40%，resetsAt1793187319，58%停止新增、60%硬上限；最后实际56%，同窗共享增加16点，不代表全为本聊天独占消耗。未领取自动轮，不追加历史预算。
- 新bot/qq_recovery.py持久保存失败次数、下次重试和事件提醒状态；接口退避1/2/4/8/16秒，连续第6次失败进入15分钟冷却，此后每15分钟一次，只连接OneBot、不登录QQ。重启不清冷却，损坏或不可写状态停止自动尝试。运行watch已有单实例保护；连接失败路径不再反复调用WebUI认证探测，不启动或重启NapCat，不管理其内部二维码刷新，不能承诺阻止平台失效或改变NapCat自身重登策略。
- bot/qq.py建立接口后先核对绑定账号和get_status online，避免端口在线冒充账号在线；在线心跳变false立即阻止收发和指令分发、失败待响应，保留接口接收恢复心跳。在线稳定120秒才清故障计数和提醒事件；账号不一致、401/403、明确限制继续暂停，人工恢复保留原核验边界。原SQLite待发送录像通知在离线保留，恢复后沿用权限、订阅和原期限检查及去重续发，未新增事实副本。
- 本机Windows气泡提醒不依赖QQ，网络持续失败合并提示、账号离线/需处理提示同事件去重，稳定恢复提示一次，跨重启不重复轰炸。仅固定文本，无账号/凭证；Windows系统通知设置决定实际可见性。一次标注自检的真实通知进程exit0，workflow-results/qq-local-notice-self-test-20261028.json；未将进程成功当作实际视觉确认，未发QQ消息或扫码/认证操作。日志和qq-status.json另保留故障及冷却状态。
- 最终67项相关本次通过（非全量），workflow-results/tests-a826c01d0b7d50366ea31df6476a20aedb6a6f0efa5f39856a5b490348b22b6d.log，覆盖冷却跨重启、损坏/写失败熔断、端口在线账号离线、心跳恢复、限制暂停、原指令和录像推送。早期测试因失败连接重复关闭卡住已中止并修复，随后一次模拟时钟污染asyncio导致失败，改用独立时钟后通过；不隐瞒失败。tools/project_workflow.py维护qq_recovery映射。
- 生产仅qq.py/qq_recovery.py已备份部署、摘要一致，workflow-results/qq-finite-recovery-deployment-20261028.json。部署前只读watch3032、QQ状态online、最近20行日志错误0，运行recovery_version=0；workflow-results/qq-recovery-runtime-before-20261028.json。本轮只一次activation-check为blocked_recording、在录2局，未重启/操作IDE/等待，不称已加载。下一起点：安全空档固定PyCharm watch Run加载后只读确认recovery_version=1；真实离线/恢复链路及气泡实际可见性尚待后续运行验证，不为验收强制踢号、发消息或反复重登。

## 最新澄清：2026-10-28 卡组统计与矩阵对局分析分别呈现
- 用户随后删去矩阵下方重复的对局组合胜率展示：该胜率已在矩阵显示，下方只保留我方抽到后胜率较高的单卡排行（最低样本占比≥10%）和对应录像；保留所选双方卡组方向及排行实际样本说明。此纠正覆盖本节后文原三部分展示要求。
- 用户明确卡组统计仅负责：卡组整体表现、内部单卡胜率、常见对策牌、使用该卡组的当前前100牌手名单；点击牌手复用玩家排名的构筑详情。牌手按最新有效构筑与可靠归属列出，未采集/未识别不伪造构筑。
- 系列胜率矩阵点击格子后，在矩阵下方展开该对局组合分析，不另开主入口或跳到卡组统计：左侧卡组为我方，上方卡组为对手。只展示用户指定的该组合总体/先攻/后攻胜率及样本数、我方确证抽到后小局胜率较高的卡片排行、对应录像；不将卡组整体常见对策牌/牌手名单额外塞入矩阵下方。
- 矩阵对局内卡片排行单独采用最低有效样本占比≥10%，分母为该组合及本列筛选下已知胜负平的合格我方小局视角数，分子为确证我方抽到该卡且结果已知的小局数；含等于，显示n/N与等效最低局数。此处10%覆盖一般默认1%，卡片统计与卡组整体对策牌仍默认≥1%。样本稀少明确显示，不以高胜率宣称因果。
- 原始收录期限、当前资格与排除、起手计入/检索排除、录像范围等保持；本次只登记后续计划，无开发、测试、部署或预算追加。

## 最新准则：2026-10-28 网页纯面向用户，不暴露开发者功能
- 用户明确录像筛选去掉“排除此玩家的这局统计”，并将“开发者功能不要暴露到用户网页”定为统一准则。适用于本机“打开统计页面”完整网站、QQ接入网站与分享页；不能仅对公网隐藏、本机用户页仍保留。
- 按既定计划时间移除普通用户页中的事实排除/恢复、人工修改、清理及调试等开发者控制与调用；用户查询、筛选、详情和获准下载正常保留。开发者功能如需保留放入独立受保护管理入口，不只是隐藏按钮，普通用户访问不得拥有管理接口权限。既有排除事实和统计规则不因移除按钮而清空或恢复。
- 已登记未来计划，后续新增页面一并遵守；当前仅更新准则，未改功能源码、测试或部署，不能宣称按钮已在线移除。

## 最新取消：2026-10-28 不再实施“实际影响我方”筛选
- 用户明确取消“实际影响我方”筛选，从后续开发、验收和额度估算中移除；覆盖全部旧计划、交接及自动说明中将其最后实施的要求。不新增或扩展该条件，其他录像筛选和待办继续。
- 上次总估算约130—280点扣除本项15—30点后，剩余粗估约115—250点；只是规划估算，不是新预算授权或承诺消耗。本次仅更新计划，无代码修改、测试或生产操作。

## 最新追加：2026-10-28 双方前100录像筛选、系列矩阵按使用人数排序
- 用户要求录像筛选增加“双方都在前100”。计划按同一份当前有效榜单检查双方身份，不以收录时旧排名或仅我方资格代替；这是附加筛选，不改变原候选人群。榜单过期或缺失时明确显示不能确认当前双方在榜，不把旧名单标成实时。
- 用户要求系列胜率按使用人数降序，越多人使用越靠前。矩阵行列采用同一排序；使用人数沿用当前前100中已采集选手各自最新有效构筑，每位玩家按对应已确认类型/系列去重，不按录像局数或获胜次数计。人数相同稳定排序，人数及统计范围可见；系列多标签不拆名字猜测。
- 已写入未来计划，按用户既定计划时间执行；本次仅登记，无功能修改、测试、部署或预算追加。

## 最新纠正：2026-10-28 样本门槛统一为可调比例，默认≥1%
- 用户将对策牌原“严格大于10局”纠正为“大于等于10局”，随后最终选择按比例，默认1%，以后自行调整；卡片统计同样采用最低有效样本占比。最终执行比例要求，覆盖原10/11局固定门槛及卡片统计仅整数局数控件。
- 计划口径：分母为当前所选合格玩家小局视角中胜负平已知的总数；分子为各指标对应有效样本数。卡片投入胜率用当局投入且结果已知样本，抽到后/对策牌用确证己方/对手抽到且结果已知样本；先攻/后攻各按本列基准分母计算，未知结果不计。达到阈值含等于，默认n/N≥1%；显示n/N、比例及等效最低局数ceil(N×比例)，不以四舍五入后的百分比判入榜，N=0保持无有效样本。
- 此比例是样本覆盖门槛，不是携带率/胜率或置信度，不改变携带率按玩家最新构筑的分母。仅更新后续计划，尚未改UI、测试或部署。

## 最新追加：2026-10-28 饼图优先与卡组对策牌分析（计划时间实施）
- 用户明确：饼图可以清楚表达的内容优先用饼图，不再用条形图；此偏好覆盖此前要求条形图的同类展示，维持柔和低饱和配色。多卡组或多条件比较确需其他图形时以可读性为准，不机械把全部信息塞进饼图。
- 卡组统计增加“对手抽到哪些牌时，该卡组胜率较低”的对策牌分析。以所选卡组一方的玩家小局视角为基准，按对手确证抽到该卡且所选卡组方结果已知计算条件胜率；默认仅有效样本严格大于10局（至少11局），按所选卡组胜率从低到高展示20张，不足20张如实显示。支持搜索其他有记录的卡片并显示样本数，不把未达门槛牌伪装为默认榜单候选。
- 起手、通常及效果抽卡计入，检索回收不计，不用发动过反推抽到；同视角同卡去重，平局计入已知结果分母，未知结果排除。显示条件胜率、胜负平、有效小局数及同条件卡组基准，明确是相关性，不宣称抽到该卡造成败局。新增计划已写入未来修改计划；本次仅记录，无功能修改/测试/部署或新增预算。

## 最新安排：2026-10-28 录像负向卡片筛选、选择按钮与UI配色，按计划时间处理
- 用户反馈录像筛选仍偏向“有什么”，要求明确指定哪些牌没抽到；卡名筛选的全选/全不选无效。同时要求继续美化页面，现有饼图颜色突兀刺眼，参考此前用户图片的布局表达但需柔和配色。随后明确“这些都是在计划时间里完成”，当前只登记、不立即开发。
- 本次只读定位：statistics_recordings.html与statistics_recording_filters.py已有not_drawn模式，未知过程不应当作未抽到；statistics_filter_controls.js卡片按钮更新选中状态但没有直接发起查询，是否满足用户预期、搜索范围与全选含义需在计划执行时真实浏览器复现，不把源码存在当作用户问题已解决。未改功能源码、未跑测试、未部署或重启。
- 后续验收需明确未抽到条件、双方多卡关系、全选/全不选对实际请求与结果的影响，另做统一低饱和图表配色及可读性验收。具体已写入未来修改计划最新追加段。本次额度只读观察48%、窗口1793176109，不领取自动轮或新预算。

## 最新澄清：2026-10-28 QQ接入完整统计网站，而非仅卡组统计
- 用户明确“网页端接入机器人”指“打开统计页面”对应的完整统计网站，包含玩家排名、卡片统计、卡组统计、系列胜率、录像筛选及详情/下载流程。此前仅理解为卡组统计入口过窄，以本澄清覆盖。完整网站接入作为后续交付目标，复用同一前端与后端，不另造缩水版页面。
- 当前临时公网地址可能因通道重连、电脑休眠或网络变化失效，这限制可用性，不构成否定完整接入的理由。后续比较可持续访问的入口与断线恢复方式；统计只读浏览和获准下载范围，与本机管理、排除修改及其他写操作分开授权，不能把现有localhost页面所有接口原样公开。QQ分享和完整网站访问的身份、期限、个人录像范围须统一设计。
- 当前仅修正计划，未开放公网权限、未部署站点、未创建QQ指令或发送消息、不购买服务；稳定入口方案和权限具体设计实施时确认，继续遵守服务分离、事实原期限和少人工操作要求。

## 最新安排：2026-10-28 新增卡组统计入口与卡组内单卡胜率
- 用户进一步明确网页功能须接入QQ机器人：卡组统计计划包含QQ查询入口、对应卡组页面链接和页面内单卡详情跳转，不能只交付本机统计页面。沿用权限、分享链接到期和事实原期限；不直接公开私有统计入口。指令格式与公网授权范围实施时明确，当前不发QQ消息、不扩大既有分享权限。
- 用户追加“卡组统计”，入口位于“卡片统计”右边。最新主导航顺序：玩家排名、卡片统计、卡组统计、系列胜率、录像筛选；覆盖既往“仅四入口”要求，实施时所有主页面及详情共用导航同步，QQ分享构筑页仍按既有要求不显示主导航。
- 卡组统计先选择/点开一种可靠识别的卡组类型，再显示该类型小局中各张卡的胜率与有效小局数；沿用投入该卡的小局胜率、抽到后小局胜率及总体/先攻/后攻、最低有效小局数，不把全卡组胜率当作每张卡胜率。不由玩家最新卡组倒推历史小局类型；与单卡详情同条件结果一致。
- 已登记到未来计划；当前未开发、测试或部署，不领取新预算。其他后续任务与安全加载限制不变。

## 最新安排：2026-10-28 QQ掉线提醒与有限自动恢复
- 用户提供12:48日志：KickedOffLine登录失效后NapCat自行重建Worker，随后用户扫码确认，协议适配器重新启动；用户称已正常收发、无同账号其他NapCat、未收到提醒。仅能确认本次会话失效及后续恢复，不能据此认定封号、重复登录或检测原因；不复制日志中的令牌、二维码与账号信息。
- 用户要求后续解决，尽可能少手动操作，同时避免频繁登录增加风控风险。已登记到未来计划：区分连接断开与登录失效，连接重试退避限次、跨重启持久冷却、单实例和单一恢复控制、失效时停止自动登录循环、本机离线/恢复提醒、持久任务去重续发；需人工验证时只提醒一次。不保证能消除平台强制下线。
- 当前仅记录需求，无登录、认证、重启、QQ发信、配置调整或测试，不领取预算。后续先核对NapCat自带Worker恢复与本项目恢复逻辑，避免两个恢复器叠加；现有观战保护与服务分离计划保持。

## 最新资料：2026-10-28 用户提供前100卡组名称参考，后续更新使用
- 原附件：C:/Users/12783/.codex/attachments/5a571e6d-aefb-4e25-aa63-ac65619d4ba5/已粘贴的文本.txt。包含玩家、卡组名称、相对时间、分数及OURYGO构筑链接；用户明确要求后续可用来更新。本次只登记来源，不导入事实、不请求链接、不部署分类修改，也不新增长期事实副本。
- 后续按附件中具体构筑与名称的对应关系核对、更新命名参考：完全相同卡表优先采用最新用户标注，近似构筑保留现有阈值和冲突保护；不把玩家永久绑定卡组，不从卡组名字拆猜系列，不把附件排名/分数覆盖实时榜单，不凭相对时间延长原事实期限。不得仅凭本资料宣称分类已更新。

## 最新安排：2026-10-28 追加服务分离与不中断更新
- 用户要求未来网页端、QQ机器人、后端独立运行和更新，单方更新不影响其他运作，支持不停服务更新。已将分阶段拆分、稳定兼容API、版本发布/请求切换/回退、SQLite兼容迁移、任务与QQ消费交接、观战在录保护及验收标准写入QQ观战统计系统_未来修改计划.md对应新增段。
- 目标包含采集与网页/QQ生命周期隔离，保留start-all统一入口。不中断更新需新旧版本平滑交接；不承诺任意不兼容迁移或在录连接都能直接热替换。当前仅更新计划，未开发、测试、部署、迁移或重启，不领取预算；原默认前100待安全加载状态不变。加载速度优化与手机布局后置安排继续保留。

## 最新安排：2026-10-28 用户确认后续计划并追加加载速度优化
- 后续继续安全加载默认前100规则、QQ完整流程与采集保护整体验收、高级录像条件；手机布局后置。新增加载速度优化，先分别实测首屏、数据接口、官方PT、卡图和公网通道，再按瓶颈优化；对比本机/公网及首次/再次加载，不把先前CDN图片字节缩减当作整体加载已解决。
- 已写入QQ观战统计系统_未来修改计划.md最新安排。本次仅更新计划，无功能改动、无测试、无生产操作，不领取或追加预算；默认前100规则待安全加载的状态仍见下文。

## 最新状态：2026-10-28 11:43 未订阅录像默认前100，订阅继续SQLite
- 用户最新决定SQLite更好，已撤回独立JSON迁移，store.py与原生产字节一致，无subscriptions.json迁移或生产订阅数据写入。原订阅仍按QQ用户、玩家、rank_top、notify独立保存。
- 显式“录像 玩家”无需订阅：缺订阅时默认对手收录排名1—100，未知/榜外排除；不建立订阅、不打开推送或新增观战。已有订阅沿用自己的前N/全部条件。目录回复标明条件及收录时排名，帮助同步。原14天和链接到期、构筑观察与录像下载范围隔离保持。
- 52项相关本次通过，workflow-results/tests-4e53d20003be3f42ac1862d8300536bfdac71eb24d71444bf25f26564f15400f.log；覆盖默认100/101/未知/过期、玩家和用户隔离、显式条件覆盖、不产生订阅或通知。首轮受限本机端口导致模拟网络等待已中止；正常端口运行发现群聊旧“必须先订阅”断言，按新要求修正后通过，无全量重跑。
- 仅service.py/help.py已备份部署且摘要核对一致，workflow-results/qq-default-replay-scope-deployment-20261028.json。实时watch59584、最近15行日志错误计数0；一次activation-check为blocked_recording、在录2局，未重启、未操作IDE、未发QQ消息。新行为尚未由watch加载，不得称已在线生效；安全空档固定PyCharm watch Run加载后再验收。
- 最后共享额度21%，resetsAt1793176109；本次用户直接跟进，不领取自动新轮。下一步安全加载本项，其他待办沿用后续记录，不重复实现。

## 最新状态：2026-10-28 11:29 正式QQ构筑页已生效，卡图改为百鸽CDN直连
- 用户要求采用OURYGO的卡图方式，不由本机转发。已读取该站公开源码：列表jpg!thumb2、弹窗jpg!half、懒加载。QQ分享路径/s/的共用构筑JS现采用同样外部CDN；列表保留loading=lazy、decoding=async，图片no-referrer，避免把分享地址发给CDN。私有本机构筑页原取图方式保持。
- 仅修改statistics_build.js，现有分享服务每次读取脚本，无需重启。已备份部署且单文件摘要一致，workflow-results/qq-cdn-card-images-deployment-20261028.json。正式QQ分享链接真实浏览器验证：列表src直连cdn.233.momobako.com且以!thumb2结尾，本机图片请求数0；弹窗!half大图已加载。截图workflow-results/qq-cdn-public-card-20261028.png仅公开卡图，不含玩家或对局数据；证据workflow-results/qq-cdn-browser-20261028.json。
- 同一灰流丽实测：原本机整图78103字节，CDN缩略图2916字节、大图11404字节，CDN返回max-age=691200。只对卡图流量作比较，不把本机时间宣称手机/公网实际速度。
- 本轮读取现有正式QQ页面时已为新构筑页（HTML约0.019秒，构筑API约0.542秒、PT约0.748秒的前次诊断快照）。运行watch现为59584，表明外部已加载新服务；不能继续沿用此前14140仍旧页的阻塞状态。本轮未重启任何服务、未操作QQ认证或发消息。
- 按用户“只做必要检查”，本次只规划检查、单文件部署核对、CDN响应及正式浏览器验收，没有新增或重复跑测试套件。原观战保护与QQ完整收发、高级录像条件仍按计划待验，不因图片优化宣称全完成。最后额度新窗口1793176109已用1%；人工跟进不领取自动轮。

## 最新状态：2026-10-28 11:16 QQ录像页已部署源码，正式切换等待在录中断授权
- 用户要求QQ“录像 玩家”页面采用本机统计的玩家构筑详情，最多移除四个导航；随后明确“手机宽度往后，先切换”。用户指出录像葬夜仍是旧界面属实：正式分享HTTP与watch同进程，运行版尚未加载，不能把合成预览或源码部署称正式切换成功。
- 新bot/share_build.py复用statistics_build.html/JS/PT组件，QQ页无四入口，保留卡图/效果/Side证据、官方PT、逐局构筑、YDK/范围ZIP/整场ZIP。每资源/API均验证原分享token和原到期；玩家由链接固定，范围仅原replay_ids及独立deck_replay_ids，构筑授权不变成录像下载权限；改玩家/digest/范围不能越权。共享查询新增可选允许digest和录像范围，默认私有行为不变。
- 正式源码已备份部署，workflow-results/qq-build-page-deployment-20261028.json；watch实时14140（此前用户已换进程），本轮仅一次activation-check为blocked_recording，在录2局。未重启、未截断对局、未发QQ消息。用户要求立即切换与AGENTS.md“工具不执行任何重启…不得截断在录对局”冲突，需明确允许中断/重启才可立即加载；否则安全空档通过固定PyCharm watch Run加载。
- 128项相关本次通过，workflow-results/tests-c97c988944be5bba7bd28fa3e810f4665e202106d7a75cd8c68a42e9c868eaec.log。首轮因dashboard未映射意外全量，暴露新只读连接未关闭及旧页面静态文件名断言；连接已显式closing修复，映射补齐，旧断言改为直接验证新链接可下载新增录像，test_bot单模块最终通过workflow-results/tests-cc881eb2e3f44038ab4226f13a8b2646ecff12ee4fc24a8622473609704772b6.log；未重复全量。test_bot兼容断言修改仅维护副本，生产功能源码已部署。
- 真实浏览器仅合成数据验收：无nav、无/statistics私有链接，卡图弹窗效果正确，范围切换有效；390px body375已核对，后续手机工作按用户要求后置。合成PT不请求官方数据；截图workflow-results/qq-build-page-synthetic-20261028.png无真实玩家事实。合成预览8794仍在，preview_share_build.py；不将其当QQ正式页面。
- 下一步优先真正切换正式分享HTTP并用“录像 葬夜”原授权链接验收；需先解决在录2局的加载权限，不能重新实现界面或反复等同一阻塞。用户测试成本偏好保持：按实际改动跑必要相关检查。最后实际额度84%、窗口1793170801，人工跟进不领自动新轮。

## 最新状态：2026-10-28 10:30 主动尝试已打通，已改用当前在线QQ，待首次换号加载
- 用户最新明确要求旧暂停不能阻止主动尝试，且今后只做必要检查；此指示覆盖旧“确认解限前完全不尝试”的处理。用户先选择尝试原号，随后在发现实际登录号不同后明确选择“把当前登录账号作为机器人号”。不得退回旧号配置，不输出账号/凭证。
- start-all调用启动器时进入attempt模式；旧暂停不阻止本次启动/复用NapCat，NapCat单实例入口只在显式--attempt时允许本次打开。启动一次，不杀旧QQ、不反复登录、不自动处理扫码/验证；失败保留暂停，工具号在线且身份核对成功后才发恢复请求。普通后台仍尊重暂停。启动器在本模式不调用WebUI认证。
- 本轮实际打开一次start-all（启动窗口PID44104），NapCat已启动、3001接口真实可达。最初只读核验发现登录号与旧配置不同；用户授权后查询当前在线账号并备份原子更新config.json的expected_self_id，其余配置保留，未发QQ消息。证据workflow-results/tool-account-adopted-20261028.json；旧workflow-results/qq-manual-attempt-20261028.json是更新配置前快照，不代表当前最终状态。
- 新增带expected_self_id的原子恢复请求，新QQ客户端安全消费后同步账号并重新核验；非法请求保留暂停。状态发布account_handoff_version=1供启动器识别。旧运行进程账号不一致且尚未加载换号支持时，不发恢复请求，不让旧号配置反复误停。
- 实际再次运行启动器已显示统计网页就绪、NapCat复用、当前工具号在线；唯一剩余为运行中的watch仍使用旧号。仅一次activation-check仍blocked_recording，在录2局、watch17932，未重启/等待/重复检查。因此当前QQ本体在线、接口在线，机器人收发尚未恢复；安全空档需通过PyCharm固定watch Run加载一次，再运行start-all。之后换号可通过新版恢复请求同步，不要求每次重启watch。
- 最终仅34项启动/账号核验/暂停恢复相关测试本次通过（约2.4秒），未跑全量，workflow-results/tests-9c121a472ef536602ee5ba1cdb51c64fc24b32155419d07f8d328ab8dc052b85.log。前一版33项是加入换号支持前分项结果。tools/project_workflow.py维护startup映射，后续优先相关必要检查，已有成功不无故重复。
- 两批生产备份源码部署证据workflow-results/qq-attempt-deployment-20261028.json、qq-account-handoff-deployment-20261028.json，滚动摘要清单继续维护；启动器已实际加载，QQ客户端源码尚未由watch加载，必须区别。无新QQ消息、无认证操作、未重启观战；最后额度56%、窗口1793170801，人工跟进记录，不重开自动轮。

## 最新状态：2026-10-28 10:20 start-all闪退修复，QQ账号限制仍未解除
- 用户要求一键启动并补充当前start-all.bat点开闪退；同时明确答复工具号“仍有限制或需要验证”。暂停文件原因为用户报告账号受限。不得清除这个保护、尝试认证/反复登录或冒称QQ连通；等用户确认官方QQ限制解除后再继续QQ恢复。
- 根因：旧启动器在QQ暂停但watch已运行时返回成功，批处理只对失败pause，因此结果窗口立刻关闭。现在默认成功/失败都保留结果窗口；QQ暂停返回未全部完成，并区分“观战已运行、QQ仍暂停”。退出码1是当前真实部分就绪状态，不是Python崩溃。
- 启动器增加独立统计网页启动/复用，识别本项目health；陌生服务占端口则报未就绪，不杀进程、不重启。原唯一watch入口仍start.bat→PyCharm固定watch Run；已在录/已运行时复用。QQ受限不启动NapCat、不查询认证、不自动删除暂停标记。
- 最终394项全量本次新通过，workflow-results/tests-377e548d76b2b49e0dc4cc4b77c0a4a3329585b31d18da9d942a5e650464a73a.log；根工具7项本次通过。新增真实cmd隔离测试验证成功/失败均等待用户读结果；暂停已有watch不能报全就绪，缺网页只启动一次隐藏网页、陌生监听不替换。工具指纹纳入根批处理，避免旧缓存漏掉bat改动。
- 已备份部署bot/launcher.py、start-all.bat及两测试文件，workflow-results/startup-window-deployment-20261028.json；滚动摘要全通过。实测正式start-all.bat（受限暂停仍在、stdin仅继续结果pause）：统计已就绪、观战复用、QQ暂停、未全部完成提示均出现，返回1；暂停标记摘要不变，watch17932/web53316前后不变。证据workflow-results/start-all-actual-entry-20261028.json。未重启watch/QQ/网页、未执行认证或QQ消息。
- 下一步用户可重新双击正式start-all.bat查看保留的结果窗口；QQ连通的外部阻塞仍为账号限制，不能通过改启动脚本绕过。原统计两项修复已正式加载；watch新保护加载及QQ整链、高级条件仍待。最后实际额度41%、窗口1793170801；人工修复跟进独立记录，不解锁历史自动窗口。

## 最新状态：2026-10-28 10:11 已授权加载统计网页，QQ仍离线
- 用户明确允许仅重启独立统计网页服务；已执行并完成正式页验收。当前网页PID53316，watch17932前后不变，未重启watch/QQ、未操作认证、未发QQ消息。首次健康等待误用Windows venv启动器PID与实际服务子进程PID比较，出现“未确认”；随后只读确认服务PID及模块/root身份正确，没有再次重启。证据workflow-results/statistics-web-reload-20261028.json。
- 正式8788页最低500局仅3张卡（662/654/607为当时快照），双方卡片标签及实际请求已生效：我方灰流丽/增殖的G任一、对手灰流丽得到85视角。截图workflow-results/card-picker-production-20261028.png仅公开卡名和筛选标签。原8792只读验收进程50588已核实后清理，正式网页替代预览。
- 390项全量本次新通过，workflow-results/tests-0b2774671fa262d0621ed6004921196f6c189225f75700ed13726b9559ee32c8.log；覆盖原机器人指令与本次统计修复。原订阅/静默推送/录像查询与下载/查卡候选翻页/随机卡/猜卡/群指令代码保留；测试通过不等于QQ实际收发通过。
- QQ只读核查：配置本机127.0.0.1:3001不可达，qq-paused.json仍存在，qq-status为manual_attention，未发现NapCat进程。当前不能称已连上；需先启动NapCat并确认工具号在线及暂停原因，再恢复接口，认证由用户处理。未执行resume、登录、启动QQ或测试消息。证据workflow-results/qq-connection-readonly-20261028.json。
- 后续仍需观战安全加载及保护整体验收、QQ真实链路及高级录像条件；不因本次网页加载而宣称watch保护已加载。本次人工跟进最后实际额度26%、窗口1793170801；不解锁旧自动轮。

## 最新状态：2026-10-28 10:06 用户点名修复，最低小局样本与双方卡片标签
- 本次是用户直接要求修复，不续开已锁定自动窗口，不复用或追加历史20/30/40点；自动预算顶层保持原轮状态。人工跟进实际额度单独记录预算JSON latest_manual_followup（最后14%，新窗口1793170801；旧窗口最后观测25%，不能跨窗相减成消耗）。
- 最低有效样本原来仅作用抽到后排行，默认携带率忽略数字；输入框原来只在change时更新。现在输入即重算，所有排行先按有效小局门槛过滤再排序/截前100，并显示独立“有效小局数”列。携带率：当局投入该卡且胜负平已知的玩家小局样本；抽到后：确证抽到且结果已知，先/后攻各取本列，起手计入。同局双方各一视角，同一方多张同卡/多分区只计一次；不按人数、卡片张数或整场BO3数。门槛含等于，不改原按人携带率分母。
- 真实浏览器携带率阈值100→500，77张→3张（669/661/607局），669保留1张、670为0；输入框仍有焦点即更新。先攻抽到后门槛20，当前页25条均≥20，实际包含20边界。数字为验收快照。
- 录像筛选我方/对手分别搜索并点击多张卡片，不再依赖原生select的Ctrl多选；已选以“卡名 #卡号 ×”展示，逐张删除，双方独立全选/全不选/清空。各方独立抽到/未抽到/发动使用及任一/全部关系，双方条件同时满足。旧隐藏列表强制隐藏，初始筛选摘要同步。
- 对手证据只作有效我方小局的上下文，不扩展前100候选或卡片投入分母；同一digest来源存在/未到期、对手视角未排除，未抽到仍要求完整抽卡和当局主卡投入。缺对手证据不当未抽到，异画仍按已验证身份归一。新增双方交集/全部条件/排除对手/非法参数回归。
- 真实浏览器不按Ctrl连续选我方灰流丽+增殖的G，对手灰流丽；点×移除增殖后双方灰流丽均保留。任一我方两卡+对手灰流丽84视角，改双方灰流丽64视角，实际请求生效；390px下body375、标签宽285无溢出，视口已恢复。截图workflow-results/card-picker-controls-20261028.png仅公开卡名与用户筛选条件，无对局事实。
- 最终142项相关本次新通过，workflow-results/tests-6f29f6e4418e50460308373a08d09ccc428190b31aa6015667d4db3769600f98.log。已备份仅源码部署7文件，workflow-results/minimum-samples-deployment-20261028.json；滚动摘要核对通过，watch17932未动。正式统计后台尚未加载，新前端检测旧后端后明确提示，不能静默忽略对手条件。
- 独立只读验收页http://127.0.0.1:8792/statistics/recordings保留用于用户查看（PID50588，无采集/QQ/后台重放），旧验收进程36436/16876已核对身份后清理。AGENTS.md“工具不执行任何重启”尚有效，下一步需要用户明确允许仅重启独立统计网页服务，才能加载并完成正式页验收；不得把这个授权扩大到watch或QQ。原观战安全加载、QQ整链、高级录像条件仍未完成。

## 最新状态：2026-10-28 09:09 自动轮次，安全检查修复与运行核对
- 本窗口resetsAt1793152792，U0=5%，43%停止新增、45%硬上限；已登记running并锁窗，仅领本轮一次40点。最后实际额度和收尾状态以预算JSON为准，不因未耗尽重新开轮。
- 定位安全检查时间不一致：采集状态最多每10秒写一次，旧检查超过5秒一律unknown。现在15秒内的正在录制证据只用于保守阻止加载；空闲候选仍严格要求5秒内，并新增采集watch_pid与实时health PID一致的条件。过旧/未来/非数值/进程不匹配保持unknown，缺PID的旧状态不能授权空闲。
- bot/service.py原子采集状态写入增加自身PID，保留实际观测时间、不把写入时间伪装为观测时间。已按生产基线及最新清单核对、备份、仅部署源码，没有启动或停止任何进程。证据workflow-results/capture-status-deployment-20261028.json；滚动清单feature65-deployment-20261026.json摘要核对通过。首次部署脚本因滚动清单没有未改过的service条目而在写入前退出，改为合并基线后成功，未覆盖共享更新。
- 388项全量本次新通过，证据workflow-results/tests-484e4f24fb9d73247d35039b18d4957f2bf62e7ae3fa634b654005d5e02d6ddb.log；根工具另7项本次通过，覆盖身份/时间/在录边界。没有UI改动，不借此重复宣称浏览器验收。
- 本轮仅一次activation-check结果blocked_recording，实时watch17932、在录2局；不再重复检查，不等待、不重启、不操作IDE。新PID字段尚未由运行watch加载，原有待安全加载项也仍待验证；摘要一致不等于运行加载。
- 只读运行核对：榜单100人，版本1651、成功记录约96秒、未过期且连续失败0；事实库到期游戏0、超过原首次收录+14天记录0。日志尾部有历史榜单失败17条，不能与当前已恢复状态混淆；证据workflow-results/runtime-protection-readonly-20261028.json。没有复制事实库、修改事实或扩大副本清理范围。
- QQ最后发布状态manual_attention，记录距检查约17.6小时，原因未能归类；它不是实时连接证明。本轮未调用QQ/认证接口、未发消息。QQ整链仍未通过，需可信当前状态及原授权边界内后续核对，不能自动恢复或操作认证。
- 下一起点：安全空档通过固定PyCharm watch Run加载仍待验证（工具不重启）；QQ整链核对。高级录像系列/时间/其他来源卡片及实际影响条件继续按计划置于整体验收后，不为消耗预算越过顺序；阻塞时收尾，不反复探测。在录与QQ外部证据未解除，全部计划尚未完成，自动90保留ACTIVE每小时。

## 最新交付：2026-10-28 04:17 自动轮次（本窗口一次40点）
- 自动起点共享4%，resetsAt1793134220（±1秒同窗），42%停止新增、44%硬上限；未复用历史人工授权。最终实际用量与锁窗状态看预算JSON。
- 四入口及构筑详情改用共同statistics_nav.css/js，统一绿色导航栏、间距、字体和当前页状态，避免各页内联样式分叉。真实390×844浏览器下四个入口均14px，页面宽375无横向溢出，当前页正确高亮；视口已恢复。纯导航截图workflow-results/navigation-mobile-20261028.png不含玩家/对局事实。
- 新增录像展示名和下载文件名：日期、当天该玩家第几场、该场第几局、当前双方排名/玩家/可靠当场类型。按原首次收录时间在北京时间计场，跨午夜同场仍归首个观测日；筛选/分页/排除不改号，未知局次保持未知。原文件不重命名，文件名只在下载时用Windows安全形式生成。标题与对手筛选都沿用有效可靠首局类型，避免换边后对手变未知。
- 构筑页增加当前范围全部已收录录像ZIP、每场已收录录像ZIP，覆盖换边前后并去重；中文名由RFC5987下载头传输。打包仅内存生成，不写长期副本、不续期；拒绝缺失/变更/过期来源，最多1000份或128MiB，实际缺局仍明确提示，不冒称完整BO3。
- 真实HTTP整场ZIP3个yrp、构筑范围ZIP8个yrp，全部解包摘要与原来源相符，无多余文件；没有把ZIP保存到磁盘。证据workflow-results/recording-zip-http-20261028.json，可复核脚本verify_recording_zip_delivery.py。实际标题例“10/28 1 1 当前#1 葬夜 · 混沌道化 vs 当前#18 十香の鏖杀公 · 烙印星辰”。
- 窄屏PT自动加载官方188场，玩家胜率72.3%=136/188；点选第1场可读对手天道bz及+17PT。单卡页三个饼图存在、无整局抽到率行、页面不溢出。矩阵390px下scrollLeft87.33、scrollTop212，顶部左上角与容器top/left一致且首列left一致，完成横纵交叉固定验收。
- 最终387项全量本次新通过：workflow-results/tests-3347dd5fb954f177d6453dc90d88671a94de85d8785e088ea34084283d168a76.log。先前139/140项为分项回归；首次ZIP二进制响应类型错误已修复后重跑，不将首次失败称通过。覆盖权限、摘要、排除/缺失/替换/到期、编号不重排、跨午夜、同场类型统一。
- 生产已备份部署并摘要一致，清单workflow-results/feature65-deployment-20261026.json；网页最终47248、watch17932前后不变，均为快照。唯一activation-check仍unknown（采集状态缺失/过旧），未再检查、未重启/等待/关闭IDE。不得推断watch新逻辑已加载。
- 自有事实副本登记只读核查22项均未到期，无失效/变更到期项需删除，证据workflow-results/fact-copy-readonly-20261028.json。未扩大清理范围、未复制数据库。
- 自动90保持ACTIVE且每小时，已仅替换过时待办段落为以顶部最新交接为准，原资格/40点预算/通知/频率/线程均保留；不重复已完成的PT、Side、搜索、导航、ZIP。当前剩余：观战安全加载与运行保护整体验收、更多高级录像条件/其他来源卡片抽到语义、QQ整链验收（无新消息授权不发）。不删除自动任务。

以下历史需求与证据不覆盖上述最新交付状态。

## 历史UI需求：四入口导航统一（本轮已交付）
- 用户要求玩家排名、录像筛选页顶部四入口（玩家排名/卡片统计/系列胜率/录像筛选），统一采用卡片统计、系列胜率页的导航样式，包括布局、间距、字体、颜色、交互与当前页状态，窄屏换行一致。提取共享样式避免各页内联定义继续分叉；构筑详情亦保持同一规范。当前仅记录需求，源码未改，未部署；延续原额度停止状态。

## 历史需求：录像命名与批量下载（本轮已交付）
- 列表和下载名称：例如“10/27 1 1 当前#1 乾紗凪一番可愛 · 奥艺耀圣 vs 当前#94 练习打交 · 混沌闪刀”。第一个1为北京时间当天观测到该玩家的第1场对战，第二个1为该场第1小局；不是官方当天实际参赛场次。按玩家分别计场，可靠同场共享场次序号，顺序按当天首次观测时间；筛选/分页/换边不改编号，局次证据缺失就标未知，不猜。
- 下载文件名日期使用10-27等Windows安全形式，界面仍显示10/27；当前排名明确带“当前”，当场双方类型沿用可靠整场统一名称，不套用最新构筑名称。文件名清理非法字符，保留原始录像内容/摘要。
- 玩家卡组/构筑详情提供“一键下载该卡组全部已收录录像ZIP”，沿用当前玩家所选卡组/构筑关联整场范围，包含换边前后小局，不混入其他玩家；每场分组，按小局命名，同摘要去重，不新建长期事实副本。
- 每场对战另设“下载整场”，一个ZIP内包含已收录的2–3个yrp。实际缺局/尚在进行/来源到期或排除时提示数量与缺局，不伪造完整BO3；仅有1局也应说明，不靠复制凑2–3局。打包和下载沿用本机会话及原来源/期限检查，空范围无下载，ZIP按需生成，不续期。
- 需求已同步未来修改计划，未实现/未部署。预算仍为上一轮92%停止新增状态，无新增授权额度。

## 当前交付：2026-10-27 追加20点UI、排行、录像筛选与官方胜率
- 授权共享74%起，92%停止新增、94%硬上限，最终值看预算JSON。本轮已备份部署，网页最终10472、watch17932前后不变，未重启观战/发送QQ/操作认证。
- 卡片详情隐藏整局抽到率摘要及完整过程样本行，底层抽卡事实与抽到后胜率保留。增加主卡或额外/Side/总投入三幅饼图，人数和比例图例；灰色只代表确认0张，紫色标未知/不完整/异常；总投入正数按已记录下限明确标注。卡组条形图分段显示百分比，并按投入率排序。
- 卡片榜增加总体/先攻/后攻抽到后胜率排序、最低有效样本数、选择卡片控件。批量归一身份聚合，不先按携带率截候选，无样本不算0%。真实页面先攻榜“三战之才100% · 14/14”等已显示。
- 新statistics_filter_controls.js共用多选、全选、全不选、清空条件及已选摘要；详情卡组/系列/对手筛选和卡片榜卡片选择使用。全不选明确无匹配，清空条件为不限。
- 录像筛选现有实际API与页面：多选我方/对手卡组、卡片、先后攻、胜负，卡片条件支持整局抽到/未抽到/发动或使用，任一/全部关系、清空条件、真实来源弹窗和下载。只取有效前100视角；抽到条件为当局主卡投入身份，未抽到要求主卡投入且完整抽卡过程；其他来源卡片、实际影响我方仍后置，不能冒称所有F/J条件已覆盖。最多显示最新2000视角并提示细化。真实操作227视角→抽到灰流丽81视角→全不选0视角。
- 矩阵改为可键盘滚动区域并固定卡组表头，固定首列和左上层级分开。真实PageDown后scrollTop440，表头top与容器top均100.79，确认纵向固定；未完成手机窄屏和横向交叉的完整验收。
- 玩家胜率改为官方本月竞技胜率，由官方PT历史响应显示，不再用本地录像胜率。真实Shiloong官方327胜/524场=62.4%，页面注明官方2026-10；下方已收录小局胜率仍为本地统计并独立。官方暂不可用时暂无官方数据，不拿本地替代。
- PT旧全局锁导致不同玩家查询互相阻塞并可能1秒busy；改为按玩家协调，新增并发回归。保留官方域名直连/TLS校验/有限超时和内存缓存；保留真实玩家名尾部空格，不能承诺外部网络永不失败。
- 380项全量新通过：workflow-results/tests-f3cda64a1eb29ee244c0babaf47b46b69fa109bd2846c882c8c487e2c5291815.log；最后收尾3文件100项相关新通过：workflow-results/tests-48550ea422fd37fb4773c2467e065b194a8508358c0105978271e0534507d32d.log。新增录像正负证据/排除到期/总体先后攻排行测试。首轮测试初始选源无候选断言不适用于新增独立小局排行，改为验证按人投入保持未知且不补0。
- 未通过/下一起点：手机与完整横向滚动验收，录像更多系列/时间/实际影响等条件、来源不同卡片的抽到语义、官方全周期胜率需求若与本月不同需按明确周期扩展，采集保护/生命周期/QQ整体验收。自动90继续ACTIVE，原计划未全部完成，不删除。

## 最新追加需求：2026-10-27 21:27（仅计划，尚未实现）
- 卡片页去掉整局抽到率完整过程样本行及摘要，抽到后小局胜率与底层抽卡事实保留。
- 投入量改为参考图式主卡/Side/总投入饼图和分卡组横向堆叠条形图，0/1/2/3张人数及百分比明确；未知和未采集不当0张，总投入不完整仅已知下限，额外分区互斥。
- 矩阵向下滚动固定顶部卡组名称行，横向滚动同步、固定首列交叉正确，需真实滚动验收。
- 卡片榜增加抽到后小局胜率总体/先攻/后攻排序，携带率保留；显示有效样本数并支持最低样本筛选，无样本不算0%，不能先按携带率前100截候选。榜单与详情同条件同分母，额外卡不混入抽到排行。
- 详细新验收要求见QQ观战统计系统_未来修改计划.md“2026-10-27 最新追加UI与排行需求”。本次只登记需求，源码未修改，未声称已部署。既有30点窗口45%起、73%停止新增/75%硬上限仍有效；不能因追加需求自动追加预算或解锁自动新轮。

## 当前交付：2026-10-27 21:17 人工30点轮次
- 本轮授权共享45%起，73%停止新增、75%硬上限；预算最终实际用量看JSON。本窗口已领人工轮，不供自动任务重复开轮。
- 已移除独立本月竞技对战记录表及分页，PT自动曲线和选中场次详情保留。真实浏览器301场曲线自动加载，点击第1场显示对手、负、1000→988、-12PT；不再依赖列表或按钮加载。
- Side卡片弹窗现在显示可靠相邻小局的换入场景：对手整场类型、目标局实际先后攻、第几局、换入数量/分区、源录像；同场与历史同构筑分开。Shiloong的2729965真实弹窗验证“盈彩月夜／我方后攻／第2局换入2张”及对应录像；未知对手或先后攻保持未知，直接Side无换入证据明确无证据。缺局不跨局硬比、原期限与原构筑不修改。
- 玩家排名搜索扩展当前前100和订阅名单，榜外有有效来源可进详情，没采集显示等待，不伪造排名积分；真实浏览器噬魂梦魇显示榜外尚未采集，雨夜泪痕显示榜外并打开47种卡片的有效构筑详情。显式单玩家取源与默认前100统计隔离，卡片投入率分母不扩大。
- 最终377项全量本次新通过，证据workflow-results/tests-01e9cda7366fd3dbb6f06afa2200c882cdc5a9b9c6032228c2b50c2f7830637c.log；前一步64项是本轮PT/Side相关新回归，非最终全量替代。首个Side测试失败是预期误把未知先后攻写后攻，已改为验证None，代码未猜测。
- 真实矩阵筛选幕帘猫→盈彩月夜后为1视角1唯一小局，胜1/1；点格子再点来源可见实际构筑、先攻、胜和源录像下载链接，未改排除状态。本次只完成该条桌面操作链，不冒称矩阵所有口径/手机已全面验收。
- 抽卡后台只读核对：204份有效唯一录像已有报告，无待解析；320个完整抽卡视角initial_count全部5。3个failed报告保留不重试，其他live_complete也可能含部分视角，未用其状态冒称全部抽卡完整。
- 生产备份及摘要核对已完成：workflow-results/feature65-deployment-20261026.json。独立网页最终PID34436，watch17932前后不变为本轮快照；无QQ消息、无认证/IDE/观战重启操作。摘要一致不证明watch新加载。
- 总摘要workflow-results/manual30-20261027-summary.json。下一起点：真实手机窄屏验收（当前控制接口未完成窄屏设置，仍未验收）、卡片详情/矩阵余下场景、采集保护安全加载与生命周期/QQ整体验收；整个条件录像筛选仍最后。自动90 ACTIVE每小时，全部计划未完成，不删除。

## 最新修复：2026-10-27 16:39 新录像自动解析抽卡
- 用户清理旧录像后，实际有效数据54视角、完整抽卡0；62份可用索引来源无任何analysis报告。最近12份日志152条MSG_DRAW卡号全部隐藏。根因不是灰流丽没有抽到，是新录像自动解析缺失，上次只验证一份未修通自动链路。
- 新增bot/draw_analysis_worker.py，由独立统计网页main启动后台单并发队列；HTTP查询仍只读，不启动QQ/观战。每份独立进程40秒上限，无官方历史请求，完成即事务导入抽卡事实。OS锁防多个网页实例重复处理，按digest跳过已有报告及失败，重复副本不重试；删除/替换/到期后不保存，按最早原始saved_at和既有expires_at取期限，不续期。工作线程随统计网页生命周期存在，不是新的Codex自动任务。
- 已部署且实际运行：23个唯一录像自动处理，46个玩家视角中38完整、8部分，38个完整视角起手数均5。失败/部分视角不冒充完整，已知抽到仍保留，后台继续逐份补余下录像和后续新录像。
- 灰流丽实际API从无样本恢复到完整抽到9/13、已确认抽到10视角、抽到后6/10（当时快照）；真实浏览器后续快照完整10/15、抽到后8/12，网页明确显示剩余未知42，数字随后台推进变化，不是矛盾。证据workflow-results/ash-draw-live-20261027.json、auto-draw-worker-live-20261027.json、draw-identity-audit-20261027.json。12个完整视角报告对数据库数量无差异，3组实际异画指标一致。
- 最终146项相关测试本次新通过：workflow-results/tests-6563adec30cb1375d2689ddd7df63070319921d579c14e8602ccfec8931b7d2b.log。覆盖超时不重试/副本不续期/处理中删除及到期/真实导入不迁移。tools/project_workflow.py增加draw_worker测试映射。部署摘要已核对一致，清单feature65-deployment-20261026.json。网页11924、观战17932为实时快照；本次观战前后PID相同，未重启或做IDE操作。
- 浏览器灰流丽页已验收并保留tab4；旧数据库2076来源缺失已被查询排除，没有恢复用户删除的录像。原PT/Side弹窗/订阅搜索等待办继续，自动90 ACTIVE每小时；本次是用户人工修复，不领取自动窗口预算。

## 当前增量状态：2026-10-27 起手五张与抽卡样本复查
- 用户明确起手五张全部算抽到。既有17个当前前100未到期且抽卡完整的视角，initial_count合计均为5；起手不是被排除的原因。覆盖快照2087视角、17完整，2170份可用索引来源仅22份有解析报告（含重复来源计数，不等于唯一小局数），2148份无报告。证据workflow-results/initial-hand-coverage-20261027.json。
- 发现未解析录像导入未填start_hand，使已知实时事件不能验证起手完整性；已从真实录像参数读取，不猜5，损坏/不支持录像保持未知，隐藏卡号仍不能识别为某张卡。修复bot/statistics_import.py及起手五张专项回归已部署，370项本次全量新通过：workflow-results/tests-fd9d151f5996ef87d7d6b8936b624ee0113e0c48d47cff3d77e15b7eee617bd7.log。首次回归暴露ReplayError未捕获，修正后全量通过。
- 对一份未尝试解析且未到期的近期自有录像2171进行有界原生解析：双方initial_count均5、draw_count分别12和8、draw_record_complete均true；报告保存回源录像旁并导入，原expires_at未改变。未重试既往4个失败来源。证据workflow-results/one-opening-draw-replay-20261027.json；可复核脚本verify_one_opening_draw_replay.py每次会选择不同源，不作为定时任务重复执行。
- 已核对备份部署2文件，网页PID38552、watch5128未重启（仅本轮快照）；清单workflow-results/feature65-deployment-20261026.json。网页加载修复不代表watch加载，沿用待安全加载状态，不重复activation-check。
- 未完成：现有sync_replay_facts只导入已有报告/实时证据，没有新录像自动原生解析队列。因此低覆盖仍然存在，本次没有批量全重放或宣称全量抽卡已修复。下一起点优先设计有界、单并发、原期限不续期、失败不反复重试的新录像解析和存量补齐，再按原计划续跑。自动90仍ACTIVE每小时；本次人工核查未领取自动新轮预算。

更新：2026-10-26。前四批及本轮追加的同场展开、换入换出展示已部署验收。预算及最后共享用量只认qq-statistics-quota-state.json；本文件不授予新额度或恢复自动任务。

## 当前入口与源码

- 工作区双击：启动统计页面.cmd；生产双击：D:/pythons/qq-replay-bot/打开统计页面.cmd。自动启动/复用独立网页和私有会话，不启动QQ、不重启观战。
- 正式网页：http://127.0.0.1:8788/statistics；会话过期重新双击入口。使用说明：统计功能_怎么启动和使用.md。
- 当前维护副本：feature-stage-20261026-1529；生产：D:/pythons/qq-replay-bot。tools/project_workflow.py默认副本已同步。
- 最近网页健康：v3、PID61140；观战PID5128。均为本轮快照，后续操作必须读取实时健康接口，不能沿用旧PID。
- 自动任务90当前ACTIVE、每小时检查资格；历史65点授权已结束，不可复用。整个条件录像筛选仍未交付。

## 已交付

1. 本地卡库及卡图只读接入：data/card-library.json指向D:/MyCardLibrary/ygopro；优先cards.cdb，补充expansions，名称缺失才考虑百鸽。35269905已查证为“三战之号”。验收快照768个有效卡号无缺名，763张有本地卡图；缺图有占位。游戏库未修改。
2. 投入率强制限定当前前100，但分母是其中已采集构筑的选手数，每人一次，不按录像次数，不固定100。最新构筑先选、再筛卡组/系列；未采集单列不进分母，分区未知不补0。单卡、卡片表、分布共用取源。
3. 单卡页使用“所选对局胜率（基准）”“投入该卡的对局胜率”“抽到后小局胜率”，支持相对同列基准的正负百分点差。移除使用后主指标，底层事实保留。初始/通常/效果抽卡才算抽到，额外按成功出场独立。无样本和未知不显示假0%。
4. 单卡页按卡组提供主卡、Side、合计、额外投入分布。确认投入与精确张数完整度分开；主卡已确认投入但Side未知时，合计存在可以确认、精确总张数仍未知。单卡的按人数据与小局数据在同一事务/时刻快照返回，对手/先后攻等小局筛选不改变按人人群。
5. 前排列表已去系列标签；卡片表去4+列和显式异画提示，底层同名同效果归并继续；前排/系列/卡片统计列表均无卡图。
6. 点击构筑跳独立页面：玩家/当前排名/当前分数/收录范围胜率→主卡额外卡图与推测Side→对局与录像。玩家旁显示该场卡组；同一可靠场次每位玩家统一采用最早已识别名称，换边后未知或分类变化不改场次名称，逐局原分类保留，历史场次不套用最新名。没有直接Side且不完整时不再显示空的“Side直接记录0张”区块。
7. Side区分直接记录、同场换边推测、历史同构筑补充，保留卡片级来源。只用同玩家、可靠场次与原期限内来源；不猜完整15张、不写成side_complete、不参与已确认投入统计；冲突不能导出为完整卡组。
8. 构筑相关对局按涉及的整场展开，包含同场换边前后其他构筑，每局录像可下载。每局显示相邻上一局的主卡/额外换入、换出及张数；缺上一局、卡表不完整、局次冲突则明确未知。精确本页构筑局数与展开后的整场小局数分开。
9. 已核对用户截图2026-10-26 09:13:12的第三局：同场1/2/3局源录像均存在且摘要匹配，没有缺局。旧界面只显示第三局是按构筑筛选隐藏了前两局。
10. YDK直接记录导出及明确选择含推测Side的导出可用；对应源录像可追溯。复制的是本机私有详情链接，不含入口凭证、不扩大公网访问。

## 实际限制（不能宣称不存在的数据）

- PT按钮已复用player_history.PlayerHistory（与QQ“历史 玩家名”同逻辑、60秒内存缓存、不发QQ消息），本轮实际查询超时，未确认生产出图；无结果保持失败提示。页面收录小局统计仍独立于官方月统计。
- 对局当时排名未记录时显示未知；当前排名始终标为当前，不能回填成历史排名。
- 推测Side不是完整Side；未知类型仍需人工复核，未采集不代表没带。真实人数和局数持续变化，不把验收快照当实时值。
- watch源码的采集保护、收录理由、分类刷新与副本清理挂接仍需第五批安全加载核对。网页v3加载不代表watch已升级。

## 验收与部署证据

- 最终跨模块全量348项通过：workflow-results/tests-9b73cec6faa9de2994448d9e4ee76d257553d3c93a01285d5b95cdceae5f823b.log；结果索引workflow-results/feature65-final-full-result.json。工作流工具6项通过。
- 24份部署文件摘要清单及分阶段备份：workflow-results/feature65-deployment-20261026.json；只启动/重载独立网页，观战本轮前后PID保持5128。
- 真实只读接口：workflow-results/feature65-live-validation.json。验证卡片表与单卡分母一致、本地卡名/图片、YDK分区、源录像摘要；没有导出原子事实或数据库副本。
- 用户截图对应整场：workflow-results/feature65-screenshot-match-validation.json。换卡与相关整场夹具：test_statistics_feature65.py。
- 浏览器实际观测：workflow-results/feature65-browser-validation.json，桌面与手机文档无横向溢出；真实图片、同场三局、换卡与空Side隐藏已核对。接口验证脚本只引用这份独立证据，不写死浏览器通过。
- 自有截图位于phase1/preview-data/feature65-evidence，已登记生产data/fact-copy-retention.json，保守沿用最早原到期时间，其他登记项保留；证据workflow-results/feature65-evidence-retention.json。不得重新导出长期原子副本。
- 本轮虚构预览服务已退出，不保留临时观战器/加载助手，不关闭IDE。源代码和公开卡库不是事实副本。

## 下一起点

先读本文件和预算JSON，再看新版计划。前四批不重做，用户后续发现真实问题时追加回归。

下一批是安全加载/QQ与整体验收；只有新授权才继续。需要加载时只运行一次activation-check，在录/未知就记待加载，不重复运行旧activate_*_when_idle.ps1，不截断录制。唯一观战入口仍PyCharm固定watch Run。

QQ继续NapCat，SnowLuma仅备用，未批准迁移；不花钱、不操作认证、不发未授权消息。F/J整个条件录像筛选仍最后，实际影响我方更后置。原14天、动态前100/过期名单、排除恢复口径继续有效，不重迁14天、不重做已验收旧BO3，不硬试原生失败4份。

## 交接与测试纪律

使用tools/project_workflow.py按实际改动规划/执行测试；未知共享变更保守全量。根目录后端及公开卡库也参与缓存指纹，显式reuse才复用成功结果，缓存不能冒充本次新通过。UI另做浏览器验收，源码摘要不能冒充运行加载。

本次之前的完整交接、独立old_probability任务与旧预算快照原样保存在PROJECT_HANDOFF_前四项交付前历史_20261026.md。保留其他聊天改动；生产写入先备份/核对摘要，不输出凭证。每轮只更新本入口当前状态，历史不复制成多个“最新”。

本轮售后修复：同场卡组名称统一已上线（网页PID55932，观战5128未动）。47项相关测试新通过，证据 workflow-results/tests-7c0159541f6a7fed15bf01c6be19b61df173cac503c84a070fafbc5a017684f7.log；真实浏览器已核对用户所指16:21、16:43、16:48三局均显示奥艺耀圣 vs 闪刀，换卡列表仍在。首次受限权限测试无法访问Python基础路径，正常权限重跑通过；并非实际环境损坏。

## 最新20点UI轮次（2026-10-26晚）

- 新人工预算共享22%起，最多20点，40%停止新增、42%硬上限；自动90仍暂停。最后值只认预算JSON。
- 全部统计页导航统一四入口：玩家排名、卡片统计、系列胜率、录像筛选。录像筛选目前只有说明页，未实现筛选；订阅名单玩家搜索仍待实现，不能称四功能全部完成。
- 卡片榜默认全部卡种按前100玩家的确认总投入人数排序，前100张，搜索查全部已记录卡片。点击仅一个“查看详情”，进入投入分布+小局指标统一详情；隐藏个人来源名单。
- 本地只读cards.cdb及expansions读取描述与卡片类型，主卡/额外互斥且均可Side。详情按类型隐藏不适用分区。总投入=对应主卡或额外+Side；recorded_bins/recorded_copies展示已知张数，完整bins仍保留，不把未知Side补成完整0，不把推测Side灌入确认统计。
- 构筑卡图桌面10列最大760px，实测72.4px/张；手机8列。点击/键盘打开卡片图、名称、类型、效果描述弹窗，已核对三战之号。
- PT按钮复用原历史指令逻辑，查询仅用户点击后进行；公开结果只在内存缓存60秒，不保存新事实副本。生产实际查询超时，外部取源未通过；不要循环硬试。
- 本轮89项相关测试新通过（含player_history），日志workflow-results/tests-005cd8abad1e2d1da2858d176783938d8c8525b8632b2079c7416574cac89af6.log；之后仅修标题重复文字。部署清单仍workflow-results/feature65-deployment-20261026.json，备份并核对摘要，网页61140，watch5128未动。浏览器证据workflow-results/ui20-browser-validation.json。
- 自有截图phase1/preview-data/ui20-evidence/build-compact.png已登记原到期时间，仍受既定事实副本清理约束。未导出数据库或原子事实。
- 下一起点：订阅名单玩家搜索及榜外详情（需明确与前100统计人群隔离）、PT真实出图再验收、卡片视觉细化/手机验收、系列矩阵筛选，录像条件筛选最后。

用户最新PT交互纠正：进入玩家详情自动加载交互式PT走势，点击某场/某点查看对手、胜负、赛前赛后积分及正负变化；不接受手动加载按钮+静态PNG作为最终交付。参考安装包 D:/wechat1download/xwechat_files/wxid_gf6mbjensikw12_773a/msg/file/2026-10/base.apk.1 只读确认存在，尚未完成界面分析，未安装运行。后续从原公开history逐场记录生成交互数据。2026-10-26 12:00:42Z共享已用43%，已超过本轮42%硬停止线，停止实现；旧PT按钮尚未改动。

## 最新交互PT轮次：已部署，窗口重置中止验收（2026-10-27）
- 本轮人工20点授权共享59%起，77%停止新增、79%硬上限，原resetsAt=1793031069。旧窗口最后实际读取65%，不是最终耗用。2026-10-27 00:13:36Z读取新窗口resetsAt=1793078016、已用0%，按不跨窗口规则停止，只保存交接；不得凭旧预算续跑。
- 安装包只读查看classes.dex确认竞技助手使用LineChart、MarkerView、pta_ex/ptb_ex字段和同一sapi.moecube.com:444/ygopro/arena/history接口；未安装或运行APK，未操作认证。
- 新bot/statistics_pt.py按官方逐场历史生成当月完整PT JSON，复用player_history.monthly_stats/CST口径：对手、时间、胜负、赛前赛后PT、delta。25秒总期限、每次最多8秒、最多100页；缺页不展示伪完整曲线；成功60秒、失败15秒内存缓存，最多16玩家。无数据库事实写入或长期副本。
- 已定位默认系统代理访问官方history读超时；同一官方444入口直连1.58秒和标准443入口直连0.8秒返回100行/total2059。新网页取源使用固定官方444直连，TLS校验保留，不更改系统网络设置或QQ原逻辑，不访问APK认证URL。
- 新statistics_pt.js：玩家页自动加载SVG曲线，点/触曲线、点选圆点或键盘Enter/Space，展示对手、胜负、时间、赛前→赛后积分及正负PT；默认选最新场，表格每页15场，表格点击联动高亮。只在失败时出现重试按钮，旧手动加载PNG按钮已移除。公开竞技整场与采集小局录像明确分开。
- 93项本次相关回归通过：workflow-results/tests-740d670219cbf794f9b517070545573911864103fa83b303406345a2f57b7a27.log。新增test_statistics_pt覆盖a/b视角、增减分、月份边界、去重、未知胜负、完整翻页、空数据、失败缓存；接口鉴权在网络请求前验证。tools/project_workflow.py测试映射已维护。
- 本轮7个文件备份并摘要核对后部署，清单workflow-results/feature65-deployment-20261026.json，网页PID63228、watch5128未动（均当时快照）。verify-deployment全部匹配，不等于运行加载验收。
- 浏览器已刷新原玩家页，初始显示“正在自动读取本月PT走势…”且无加载按钮，但尚未读取最终出图结果、未验证实际点选、分页、手机布局，不能称交互PT全部验收完成。既有ui20截图不是新PT完成证据。下轮先验收现有部署，不重复实现或无脑重启。
- 其他待办保持：订阅玩家搜索/榜外详情、卡片视觉细化/手机验收、系列矩阵筛选，整个录像筛选最后。自动90保持暂停。

2026-10-27计划同步：QQ观战统计系统_未来修改计划.md顶部已恢复可见进度表及四入口最新要求。用户取消独立“本月竞技对战记录”列表/分页，保留自动曲线及选中场详情，采集录像列表不删。Side卡图弹窗需增加对战卡组、我方实际先后攻、换入数量/局次及源录像；采用可靠相邻小局证据，未知不猜，历史补充单列。两项代码尚未实施；原预算因窗口重置停止，不以更新计划恢复功能开发或自动任务。

2026-10-27用户明确恢复自动执行：任务90已由automation_update恢复ACTIVE，仍每10分钟检查，原资格门槛/每窗口一次40点/预留2点/不跨窗口保持；仅恢复调度，没有新领历史人工额度。自动指令已改为先读本交接和预算JSON，同步最新PT验收、删除独立月记录列表、Side卡图换入场景，再订阅搜索及其余计划，录像筛选最后。此前“自动90保持暂停”文字属于历史轮次，以本条和实际任务状态为准。预算历史窗口和实际耗用未修改。

## 2026-10-27：用户提供100份标注卡表，补识别及新名称优先
- 已只读解码附件“已粘贴的文本.txt”100份主卡/额外/Side，42种名称；补入89份参考，合计186份。只作为分类参考，不按玩家名强行指定、不作为新统计事实导入，不从卡组名拆系列标签。来源摘要workflow-results/ladder-reference-source-20261027.json。
- build_classification规则reference-v4：主卡+额外同名同效果归一后，唯一完全匹配优先，不降低0.80模糊阈值和0.08候选差距；同一卡表多名称先取最新name_priority=20261027，其次按用户允许固定随机选择（稳定seed，不随刷新跳名）。不同卡表近似竞争仍允许未知。
- 用户最终指示“新的卡组名优先于旧的卡组名”：同卡表的旧“时黑混沌”参考名更新为新名单“中庸混沌”；同等最新来源内部再固定选择，不让旧名参与同卡表竞争。人工手动分类仍保护，不盲目覆盖。
- 当前快照83人已采集，79人识别、4人未知。初始未识别31人，首轮补识别28份，曾有1份因不同卡表新竞争转未知；最终网页接口验证unknown=4。证据workflow-results/ladder-classification-live-20261027.json，预测分析workflow-results/ladder-classification-forecast-20261027.json。剩余未知是样本不足或不同卡表候选分差不足，不是同卡表多名。
- 360项最终全量测试新通过：workflow-results/tests-50ff40c607ad7ae1389f3ebebaccfec639fd2e6e36e91b09ae93fc627e55a9d5.log；此前359项是较早阶段。源代码/测试备份清单workflow-results/feature65-deployment-20261026.json；参考备份及事务分类结果workflow-results/ladder-reference-deployment-20261027.json。分类事务确认stat_games数量/时间/原到期值及stat_card_facts数量不变，无数据库事实副本导出。
- 网页PID14572、watch5128均当时快照。网页接口已验证79/83识别。watch仅一次activation-check返回unknown（采集状态缺失/过期），已记录待安全加载新代码，没等待/循环/重启/关闭IDE。运行中的旧watch可能重新应用旧算法；参考卡表的新名已在资料层同步，但新算法是否被watch加载不能由部署推断，下一轮按安全纪律处理。
- 部署辅助脚本首次读取中文JSON使用默认GBK失败，未写参考；改为显式UTF-8后部署成功。最终参考分类和HTTP复核均通过。其他聊天改动均保留。
- 这次是用户主动请求的分类修复，不是定时任务领取新轮预算；自动90保持ACTIVE，后续自动门槛与原窗口40点规则不变。PT及Side最新待办仍按计划推进。

## 2026-10-27追加：换边后不单独识别卡组
- 用户确认“换边后的卡组不纳入卡组识别的考量”。已落实：分类器跳过仅有可靠第2/3局来源的构筑；有效视角展示/筛选统一按同一玩家、同一session、同一双方组合的唯一有效首局继承类型。首局缺失/被排除/来源丢失/局次冲突时保持未知，不跨场、不跨对手借名。原换边卡表保留用于换入换出、卡片数据，不改变原构筑与事实。
- 新模块bot/statistics_match_identity.py提取共享capture_metadata，player_statistics继续兼容原导入；top100.eligible_views在来源有效性检查后继承首局类型，因此排名、卡片按卡组统计、小局矩阵共用口径。observed_deck_type仅留原判定供追溯，展示deck_type及分类来源为首局。
- 新参考优先规则补充：候选分数最高且达到阈值的新样本，与同等最新来源候选比较分差，不再被旧名称近似候选挡住；明显匹配更高的不同卡表不强行用新名。仍保护人工分类。
- 刚才4名未知为黑暗之星、椰羊超棒男友、天笑君、duelgame。前两人是换边误判，首局已知；天笑君首局因旧近似名称竞争，最新参考优先后解决。当前网页HTTP快照83人覆盖、82识别、仅duelgame未知。duelgame不在用户给的100份标注名单里，首局暂无明确参考，不通过第2局卡表硬猜。
- 365项最终全量测试通过：workflow-results/tests-eb16a164f1c87977fb2a1b263d6d6ac32e536d1fdc079d70c04198f24df93f82.log。覆盖同场首局继承、不同对手同session隔离、首局缺失/冲突/未知、换边卡表不参与分类、新样本对旧名称优先。事务证据workflow-results/first-game-classification-20261027.json，原始数量与原期限不变；网页HTTP证据workflow-results/ladder-classification-live-20261027.json（最新82/83，覆盖此前79/83）。
- 已备份部署6个文件，网页PID29548，watch5128未重启；仍不能声称运行中的watch已加载新算法。唯一activation-check已在本分类任务早前做过并未知，不重复等待。后续按既有安全加载约束处理。自动90仍ACTIVE。


## 2026-10-27：同主卡历史整场、duelgame确认、抽卡与异画核查
- 用户允许“主卡相同”纳入构筑相关整场，忽略额外/Side差异。默认按可靠同场首局的完整主卡（无首局才按展示构筑主卡）归一同名同效果卡号后比较，再展开每个关联整场；不按卡组名称泛匹配。主卡不完整不与其他不完整卡表合并；过期/排除/缺失来源继续过滤。精确构筑指纹仍保留用于追溯。
- 构筑API增加same_main_games、match_main_source_digest、match_scope_basis、matches_selected_main，页面显示同主卡和同场换边构筑。真实浏览器乾紗凪一番可愛由1组3小局扩展至6组18小局（主卡相同6份观测）；证据workflow-results/main-draw-browser-20261027.json。
- 用户明确duelgame为“原石金属化青眼”，已只给其当前可靠整场首局的构筑指纹人工确认，同场后续局继承；不绑定玩家所有历史、不捏造系列标签。事务确认stat_games数量/原时间/原期限未变，证据workflow-results/duelgame-user-confirmed-20261027.json。
- 同时发现旧watch可能重新按旧算法将天笑君首局置未知（与之前交接风险一致）；duelgame已解决不代表此刻全榜0未知。未绕过安全加载限制，也未重复activation-check；新进程加载仍待安全处理。
- 抽卡链路已核查：Events仅MSG_DRAW算抽到，初始手牌/通常/效果抽卡都计入；MSG_MOVE检索回收不算，隐藏0卡号保持未知，部分过程保留已知正向，不伪造完整过程。既有相关回归覆盖这些情形。
- 补异画兼容风险：新报告若事件卡号与构筑异画原号不同，统计导入按已验证同卡名同效果归一身份分配主卡/额外分区，原代码与原卡表保留，不增加构筑张数；旧other分区的同身份事件在查询时兼容，仅当该身份确实投入该分区，且没有同原卡号的正规分区记录，避免重导入双计。没有重放/迁移全部历史、没有续期。
- 本地公开卡库15155张核对，同名同效果同属性367组，仅两组衍生物未并（河马衍生物、扰乱衍生物），已备份后补入等价表，875→881个等价卡号。不合并不同名功能alias；普通灵摆怪兽的灵摆效果描述仍须一致，新增回归防止被当无效果叙述放过。
- 当前只读真实审计：1811有效玩家视角，20个完整抽卡视角，228个已确认抽到的归一单卡视角。9份已有完整解析报告与数据库数量对照0差异；3组实际有抽到记录的异画分别查询指标完全相同。最新12份日志95条抽卡消息卡号全隐藏，known_draws=0，所以不能宣称这些新日志已识别抽到哪张卡。证据workflow-results/draw-identity-audit-20261027.json、card-signature-audit-20261027.json。未重试原生失败4份或重复导出事实副本。
- 最终368项全量测试新通过：workflow-results/tests-3439315cf534ae0475aa823a3d3e2737dc4eea5cdb07add2aca199588693c3b5.log。此前64项是仅主卡关联的阶段回归。部署并摘要核对清单workflow-results/feature65-deployment-20261026.json及card-identity-extension-20261027.json，网页PID12380、watch5128为当时快照；网页已有兼容查询，新采集导入代码不等于已被watch加载。
- 新截图phase1/preview-data/main-draw-evidence/build-history.png已登记原事实最早到期时间；其他登记项保留。新资料备份均为源码/公开卡库，无事实数据库副本。
- 原待办PT最终验收、移除官方月对战列表、Side弹窗换入场景、订阅玩家搜索及其余计划保持，自动90 ACTIVE。本次仅用户人工修复/核查，未领取自动新轮预算。

















> 2026-11-13 本轮额度收尾：用量最终复查70%，高于本轮承接停止线68%；工具曾失败不构成追加授权。已停止新增工作，仅保存本条。后续额度必须重新明确，不能以换对话重置。

### 2026-11-16 统计链接与首局关联修复

> **统计链接恢复、首局关联修复（2026-11-16，已部署并恢复接单）**：链接旧代码吞异常，深层根因未定；service.py增脱敏异常链与短连接恢复，本机/服务器各5项通过，授权重启QQ后用户确认恢复。rawSHA a37977c2b6bd8f11，备份data/config-backups/stats-link-recovery-20261116-103031。4例首局均存在；3例多端session冲突/拆场，依同digest/局次/玩家及显式前驱链修复；ywkk现正常、此前断点未知。identity本机9+4+6项、服务器9项通过，真实12digest对照及单独查询一致；rawSHA e58ad3ea649ac4ef，备份data/config-backups/first-game-link-20261116-103442。用户授权web/QQ并明确允许立即重启collector：最终web2690952/QQ2690949/collector2691371；NapCat未动，8787/8788已200，collector任务板恢复，7端在线、已认领3任务，capture新PID且2.3秒新鲜。真实HTTP构筑详情先25秒超时、恢复后再测503，未称完整业务接口验收。未改安卓/采集参数。回滚先diff保全后续、恢复实际备份、chown、授权重启，不恢复数据库。详情docs/topics/STATS_LINK_FAILURE_20261116.md及CARD_USAGE_SESSION_TODO_20261115.md §4。

本轮补充：两项修复已分别提交并推送master f71b961 / c759717，ls-remote一致；其他未提交候选保留。collector约7分半后任务板恢复，后续7端在线、已认领3任务、capture PID2691371且2.3秒新鲜。启动阻塞堆栈：cleanup_old_files→Store.purge_expired_facts→statistics_facts.purge持Store锁；主事件循环top100_loop同步top100_snapshot等锁，watch API尚未启动。线上只读EXPLAIN确认stat_views按build查询为SCAN，缺build索引；删除触发器stat_unused_build_removed每删视角检查同build剩余视角，存在重复全表扫描风险。用户询问后续治本：补build索引、过期清理小批事务、移除观战事件循环同步等Store锁；本轮未追加实施该独立修改。根因证据为堆栈与执行计划，未测算索引单独提速比。

### 2026-11-23 22:05 单卡胜率结果扩到 Top 200

- 观测：Top 50 只覆盖 41.5% 使用量，近一天 `card_winrate` p50 88 s；先把结果档案覆盖扩到使用量 Top 200（76%）。
- 改法：`precompute_qq_card.py` 默认 `--limit 200`，快照 `top_codes` 重建为 200；`ygobot-qq-card-winrate.timer` 改 **00:30**，`--max-seconds 3600`（1 h，先于 03:20 玩家任务），Top 200 分夜补齐/刷新。
- 实测：200:200 底座就绪后，97 张新卡 241 s、剩余 86 张 94 s；**Top 200 已全量预热**，目录 203 个文件（含旧长尾）。快照重建 49 s / 21191 视角 / top_codes 200。
- 版本：`precompute_qq_card a702d44ae2a17958`；备份 `data/config-backups/winrate-basis-20261123/tools/`。无需重启 QQ（只换工具/定时器/档案）。
- 回滚：恢复工具备份、把 timer 改回 05:07/`--max-seconds 3300`；按需删除 `qq-card-winrate/` 中 200 名以外的档案。

### 2026-11-23 21:50 单卡胜率 200:200 底座上线

- 观测：近 1 天 `card_winrate` 34 次，最终回复 p50 **88.1 s**；`winrate_population` p50 38 s + `winrate_popular_decks` 11 s 是所有卡共用的成本。
- 新增 `qq_winrate_basis.py` + `precompute_winrate_basis.py` + `ygobot-qq-winrate-basis.timer`（每 30 分钟 :17/:47）：把 `population_scope('200','200')` 的 `eligible_views(check_files=False)` 和 Top5 卡组落为 1.3 MB 快照；`card_winrate._compute` 命中就直接用，缺失/过期回原路径。
- 实测：首次构建 44 s / 13,010 视角 / 5 个卡组；同一张卡实时 65–100 s → 有底座 **33.6 s**；staged 同库同 `now` 与实时 `_compute` 结果 `same=True`。
- 版本：`card_winrate b8d475b2ce844ef8`、`qq_winrate_basis 6c5d4e52d7f465ed`、`precompute_winrate_basis 1c2c3bae62e1e7bb`；备份 `data/config-backups/winrate-basis-20261123/`。QQ PID 209341→235241，health 200。
- 回滚：停 `ygobot-qq-winrate-basis.timer`，删 `data/cache/qq-winrate-basis.sqlite3`，恢复 `card_winrate.py` 并重启 QQ。

### 2026-11-23 18:30 前百构筑关键词改读名册索引

- 现象：`前百构筑 地机` 只回“请求已收到”，18:26 那条后台 job 持锁 **27.6 s**；原因是 `_top100_deck_text` 每次扫 `_top100_latest_views`（约 2 万视角）来映射 100 人的卡组名，而不是走刚上线的构筑档案。
- 改法：`qq_profile_cache.load_roster_index` 读 web 的 `data/cache/roster.json`（100 人/卡组，10 分钟刷新，QQ 读取上限 30 分钟）；`_top100_deck_text` 命中索引就不再扫最新视角，缺失才回原路径。唯一命中仍走构筑档案。
- 验证：生产 `地机` 命中 3 人，索引查询 **0.016 s**；QQ 重启 PID 204507→209341，NapCat 未动，8787/8788 均 200。版本：`service c107a03a82f27b25`、`qq_profile_cache 5bf52032e9e18b24`；备份 `data/config-backups/deck-index-20261123/`。
- 回滚：恢复上述两文件并重启 `ygo-qq`；不删 roster.json/qq-profiles。

### 2026-11-23 18:15 文档整理（无生产改动）

- 新增 [`docs/core/CURRENT_STATE.md`](docs/core/CURRENT_STATE.md) 作为唯一现状页；新增卡片/玩家两篇现行专题；INDEX/readme/AGENTS/core README/topics README/wrapup README/LEDGER/INTRODUCTION/ARCHITECTURE/FEATURES/OPERATIONS/DEPLOY/手册入口统一指向现状页。
- `PROJECT_HANDOFF.md` 改为滚动 10 条；旧流水（2026-11-02→11-23）原样归档到 [`docs/wrapup/HANDOFF_ARCHIVE_20261123.md`](docs/wrapup/HANDOFF_ARCHIVE_20261123.md)。文档链接已校验（新/改文件 ALL_LINKS_OK）。
- 回滚：从归档恢复旧 `PROJECT_HANDOFF.md`；删除新增 `CURRENT_STATE.md`/两篇专题并恢复各 INDEX 旧版（旧文件仍在归档/原目录历史中）。

### 2026-11-23 18:05 去掉发布日期备注

- `card_search._release_for` 有本地日期时不再追加“本地首发日期；再版见百鸽页”（百鸽批量本身只有首发）。
- 验证：青眼白龙输出只剩 `OCG/TCG/简中` 三行；`has_old_note=False`。QQ 重启一次，PID 204507，health 200。
- 版本：`card_search aa9033e212e37996`；回滚见 [`CARD_LOCAL_DATA_20261123.md`](docs/topics/CARD_LOCAL_DATA_20261123.md)。

### 2026-11-23 17:54 玩家构筑/胜率/换备中间数据

- 新增 `qq_profile_cache.py`、`precompute_qq_profiles.py`、`ygobot-qq-profile-refresh.timer`（15 min，构筑）、`ygobot-qq-profile-daily.timer`（03:20，胜率/换备）。
- 构筑 100 人 2m55s；缓存命中 0.03 s；胜率 15.4→0.00 s；换备 3.43→0.00 s；`latest_record` 改 `recorded_at`，验证 99/100 跳过。
- 版本：`qq_profile_cache 9c5de100597201a7`、`service 50ce81dee237e702`、`precompute_qq_profiles ed498af4c2830e9f`；详见 [`QQ_PROFILE_CACHE_20261123.md`](docs/topics/QQ_PROFILE_CACHE_20261123.md)。

### 2026-11-23 17:39 卡片详情/发布日期本地优先

- `_detail` 先合并本地 `cards.json`；`_reply_detail` 先读 `card-release-dates.json`，缺才回单卡页；格式 `OCG/TCG/简中 <卡包> (<日期>)`。
- 验证：青眼白龙 0.33 s、灰流丽 0.02 s；QQ 重启一次，health 200。
- 版本：`card_search` 当时 `35542687`（18:05 更新为 `aa9033e2`）、`service 44d4bd…`；详见 [`CARD_LOCAL_DATA_20261123.md`](docs/topics/CARD_LOCAL_DATA_20261123.md)。

### 2026-11-23 17:35 本地卡库每日增量同步

- `refresh_card_library.py` + `ygobot-card-library-refresh.timer`（04:32）：`cards.zip.md5` 不变就跳过 2.5 MB 下载；变化时校验后原子替换 `cards.json`，旧版留 previous；另存 `releaseDates.json`。
- 首跑 12.1 s；二次 3.2 s；`cards.json` 14,445 条 / md5 `ea787bc9…`；发布日期 14,445 条；无需重启即生效（`public_index` 按 mtime 重载）。
- 回滚：停 timer，用 `cards.previous.json` / `card-release-dates.previous.json` 覆盖。

### 2026-11-23 16:45 卡片快照/胜率档案

- `qq_card_cache.py` + `precompute_qq_card.py` + 10 分钟快照 timer + 05:07 胜率 timer；`service.py` 锁外快路径。
- 同库固定 `now` 对 4 张卡逐字段一致；快照 190 KB / 20k 视角；handler 0.3–2.5 s；胜率档案命中 0.88 s。
- 版本：`qq_card_cache 6cfa1940f50a8cb9`、`precompute_qq_card 82c9ab8bbf745884`；备份 `qq-card-cache-20261123/`。

> 更早的逐条流水（2026-11-02 → 2026-11-23）见
> [`HANDOFF_ARCHIVE_20261123.md`](docs/wrapup/HANDOFF_ARCHIVE_20261123.md)。

### 2026-11-23 22:46 卡图全量预取启动

- 新增 `tools/prefetch_card_images.py` + `ygobot-card-image-prefetch.timer`（每日 05:40，15 min，只补缺失）；原图落 `data/card-images/`，已有 `local_full` 跳过，限速 4 张/s、Nice 15、磁盘 <3 GB/内存/PSI 自动停。
- 候选 15,297 张，起始已有 483、缺失 14,814、估约 1.5 GB；先跑 120 s 试点 455 张/0 失败/健康 200，随后 systemd 瞬态 unit `card-image-prefetch-bulk` 跑首批（`--max-seconds 4200 --rate 4`）。
- 23:10 进度：已补 10,050/14,359、目录 11,052 张 / 892 MB、0 失败；预计 23:30 前后完成，剩余由 05:40 timer 续。QQ/网站在跑期间 8787/8788 均 200。
- 版本：`tools/prefetch_card_images.py 6e307aae11bd2388`；无 QQ 重启；未动数据库。回滚：停 `card-image-prefetch-bulk`/timer，删 `data/card-images/` 中新增原图即可。

### 2026-11-24 00:05 观测脚本升级 + 单卡胜率全量预热

- `qq_weekly_report.py` 新增：`--since/--until` 窗口切片、每命令最近样本时间、锁等待归属（statistics_wait→statistics_hold）、缓存命中率（`cache_result`）、预存缓存新鲜度/数量。全量日窗口复核：deck_build→card_winrate 重叠 256.5 s/2 段、card_winrate 自排队 917.9 s/10 段——与手工 trace 一致；22:05 后窗口 0/14 段等待有持锁方。
- `service.py` 打点 `cache_result`（card_usage/flow/winrate、deck_build、top100_deck_index、side_plan、game_winrate）；数字/next 选择消息标签改为 `deck_select`/`card_select`，不再一律 `unknown`。QQ 重启 PID 262492，8787/8788 200。
- `precompute_qq_card.py --limit` 默认 500；快照重建 42.9 s，`top_codes=454`；`--winrate` 补 252 张 / 149.5 s / 0 失败，**快照内全部 454 个卡号已预热**（目录 455 份）。夜间 00:30 仍 1 h 预算内刷新。
- 版本：`service 4ac3baa580954201`、`qq_weekly_report 79c05c4b7b92416f`、`precompute_qq_card d0210ed8b09d7ca4`；备份 `data/config-backups/observation-20261123/`。
- 回滚：恢复上述三文件并重启 QQ；档案 455 份保留无碍。

### 2026-11-24 00:16 观测脚本内存版

- `qq_weekly_report.py` 改为单遍流式聚合（原 `rows=list(...)` 整份载入，7 天窗口在 1.7G 机器上会顶内存）；等待/持锁/样本各设上限，锁归属按起始时间排序扫描，尾部打印本进程峰值 RSS。
- 实测：1 天与 7 天窗口峰值均 **33 MB**，输出数字与旧版一致（card_winrate p50 88.1 s、deck_build→card_winrate 256.5 s 等）。`ygobot-qq-weekly.service` 加 `MemoryHigh=250M/MemoryMax=350M/Nice=15`。
- 版本：`qq_weekly_report a039029c1a192a44`；旧版备份 `data/config-backups/observation-20261123/tools/qq_weekly_report.py.prev-memory`。无需重启服务。

### 2026-11-24 09:20 观测打点字段修复

- 数据发现：`cache_result` 的 `cache`/`code` 字段被 `qq_diagnostics.record` 白名单丢弃，报告中命中率一律显示 `cache=unknown`；`_WORD_FIELDS` 加 `cache`、`_NUMBER_FIELDS` 加 `code`。
- 离线验证 FIELDS_OK（cache_result/operation/cache/outcome/code 全部落盘）；QQ 重启 PID 352169，8787/8788 200。
- 版本：`qq_diagnostics 96871a1271a9aee6`；旧版备份 `data/config-backups/observation-20261123/bot/qq_diagnostics.py`（`c8b2e4c0d560a8e8`）。

### 2026-11-24 13:33 安卓 query-card 503 缓解（第一步）

- 事故：安卓查单卡 usage/winrate/flow 大量 503（用户端显 502）；根因是门户全局查询锁 8s 等锁超时 vs card-metrics 持锁 2分46秒，且 query-card 缓存被库 mtime 30s 粒度秒杀、几乎不命中。复盘 [`docs/incident/INCIDENT_2026-11-24_QUERY_503.md`](docs/incident/INCIDENT_2026-11-24_QUERY_503.md)。
- 改法：`statistics_portal.py` `_query_cache_stamp` 对 query-card 键返回常量 0，缓存改按设计 TTL 300s 纯时间失效；口径/取源/`generated_at` 不变（维护者同意）。
- 验证：仅重启 ygo-web（13:33:52，collector/QQ/NapCat 未动），8787/8788/8789 全 200；本机 owner 会话真实入口连打两次同卡同参数：冷查 200/13.4s（持锁 13,276ms）→ 命中 200/0.8ms（未持锁）。
- 版本：`statistics_portal e365b50ae407875d`（LF 归一化）；旧版备份 `data/config-backups/query-card-ttl-20261124/`（`84e34650…`）。回滚：恢复备份 + 重启 ygo-web。
- 后续：治本（query-card 复用 QQ 快照底座，覆盖外回退实时，先离线对齐口径）已另立目标；冷查询第一次仍 30–85s，此局限已如实告知。

### 2026-11-24 14:14 安卓 query-card 治本：快照底座 + 胜率档案店（第二步，已授权部署）

- 改动：portal query-card 三端点复用 QQ 底座——usage/flow 读 `qq-card-snapshot`（`inputs_for` → `collect/collect_flow` 注入），winrate 读新档案店 `data/cache/query-card-winrate/<code>.json.gz`（limit=20 存储，按请求 limit 前缀切片）；快照/档案不可用或 canonical 不一致回实时；非法卡号仍 404。`generated_at` 改为数据时间（快照/档案 built_at）。
- 新增 `tools/precompute_query_winrate.py` + `ygobot-query-card-winrate.{service,timer}`（每日 01:30，Top 200，flock batch.lock，Nice 15，内存/PSI/load 守卫）；**QQ 代码与进程零改动**（观察期不碰），仅重启 ygo-web（14:14，用户授权）。
- 离线验证（同一 sqlite backup 副本）：usage/flow 快照底座 vs 实时 **3/3 完全一致**；winrate 同底座窗口内 rows/limit/base/order/popular 与实时一致（limit 1/5，2 卡），唯 notes 在不足 limit 行时引用存储的 20（已记录）。另发现**既有行为**：200:200 底座两次构建在冻结库上相差 12/5124 行（eligible_views 运行间非确定性），生产无影响。
- 线上验收：usage 13.4s→**0.01s**（锁持 13,276ms→1.8ms）、flow 0.03s、winrate 档案 0.02s/20 行、limit=5 切片 0.01s、未预热卡实时回退 1.98s/7 行；404 正常；8787/8788/8789 200、四服务 active。预热 5 张高频卡，余下 Top 200 明晨 01:30 自动补齐。
- 版本：`statistics_portal f685e90d0c166681`（随后被 15:06 免锁快路径版 `e9b1a4c669981c61` 取代）、`precompute_query_winrate 2c0e3ad39756bf10`；备份 `data/config-backups/query-card-reuse-20261124/`（旧版 `e365b50a…`）。回滚：恢复 portal 备份 + 重启 ygo-web，删档案店与 timer。collector 进程仍跑旧 portal（不涉 query-card），下次自然重启即对齐。

### 2026-11-24 15:06 query-card 免锁快路径 + 快照 2 分钟检查（第三步修复）

- 现象：治本上线后 14:47–14:50 安卓单卡请求又大批 503。根因：① 名册每 ~2 分钟变化、快照每 10 分钟才检查 → 成员一变快照即失效，usage/flow 回实时（内存压力下持锁 207 s）；② 快路径（0.01 s 计算）仍排队等全局查询锁 8 s——被重接口长计算全灭。
- 改法（仅重启 ygo-web + 重启快照 timer，QQ 代码/进程未动）：`_query_card_fast_reply` 免锁快路径——快照/档案命中不经全局查询锁直接服务（含 300s 进程内缓存与 404/canonical 守卫，实时回退仍走原锁路径）；`ygobot-qq-card-snapshot.timer` OnCalendar 改 `*:0/2:00`（2 分钟检查，名册变化才重建，守卫不变）。
- 教训：部署前编辑把快路径代码块落在 `return` 之后成死代码、try 无 return 返回 None → 15:00:21–15:05 期间 query-card 全部 500（journal TypeError: cannot unpack NoneType）；已修正缩进并复验。本轮记录哈希曾用被引号污染的 `tr` 算错（eb7d66e2/73a383af 实为删字母 r 后的污染值），正确值见下。
- 验证：card-metrics 持全局锁 33.2 s 期间，usage/winrate/flow 并发返回 **0.01 s**（web-access 日志 hold=None 证实未碰锁）；三端点基础复测 usage 1.5s（冷导入）/winrate 0.01s/flow 0.04s；8787/8788 200。
- 版本：`statistics_portal e9b1a4c669981c61`；备份 `data/config-backups/query-card-fastpath-20261124/`（portal `f685e90d…` + 旧 timer）。回滚：恢复两文件 + 重启 ygo-web + 重启快照 timer。残余：名册成员变化窗口（≤2 分钟）内 usage/flow 仍回实时、可能慢，窗口已从 10 分钟大幅缩小。

### 2026-11-24 15:56 胜率档案店合一：QQ 档案同文件存 payload5+payload20（维护者要求）

- 原方案给安卓建了独立档案店（query-card-winrate，01:30 timer，Top 200）与 QQ 档案重复计算；维护者指出应合并。改为：`precompute_qq_card.py --winrate` 每卡**一次计算 limit=20**，同一文件写 `payload`（取前缀 5 行 = 原 QQ Top5 输出，行序已离线验证一致）+ `payload20`（安卓全量）；QQ 运行时代码未动、未重启（观察期合规），安卓 portal 读 payload20。
- 已删除独立档案店：`ygobot-query-card-winrate.{service,timer}`、`tools/precompute_query_winrate.py`、`data/cache/query-card-winrate/`。回填任务正在补 payload20（~491 卡，守卫+flock）。
- 版本：`statistics_portal e887e4f7496ff171`、`precompute_qq_card 8c23a1eeb517eed1`；备份 `data/config-backups/query-card-winrate-merge-20261124/`（portal `e9b1a4c6…`、工具旧版）。回滚：恢复两文件 + 重启 ygo-web；QQ 无需任何动作。

### 2026-11-25 11:00 矩阵首局命名制 + 平局不计入（维护者批准；离线候选，未部署）

- **维护者 2026-11-25 批准：矩阵改为首局命名制、平局不计入胜率。** 行/列都用 `eligible_views` 的 `deck_type`（同场第 1 局；第 2/3 局沿用），列不再取 `stat_builds.deck_type`；新增 `matrix_win_rate`（胜/(胜+负)），`statistics_matrix_cell` 同步；QQ 未引用、未改/未重启。
- 离线验证（09:03:55 只读副本，200/200）：视角 13,924、场次 2,614、小局 6,962 不变；14/14 同卡组格胜=负、50.0%；格数 2,364（旧 3,145，781 旧格并入，0 新键）；5 场（10 视角）缺第 1 局，暂沿用本局原始标签，待维护者定。
- 候选 LF sha16：`statistics_matrix 5aa64f327bdc3853`、`statistics_matrix_cell daec6dc77835e3c6`；备份 `data/config-backups/web-ui-20261125-matrix/`（旧 `7ca43f8b0f9fa61a` / `ace1780af6f9a1f7` + 旧 matrix 缓存）。回滚：恢复两文件与旧缓存 + 重启 `ygo-web`；部署需重建 `matrix-200-200.json`。详见 [`docs/topics/MATRIX_FIRST_GAME_20261125.md`](docs/topics/MATRIX_FIRST_GAME_20261125.md)。

### 2026-11-25 13:13 矩阵小样本视觉与上线方案（离线）

- 桌面与手机筛选、空白格和圆点通过本地 Edge 检查，十张截图已重截打包。缺首局五场的回退处理已确认。
- 十图已批准。收尾样式经本地 Edge 验证，HTML LF sha16 `788a1dad62cb20fd`，精简矩阵 Python 为 `dc54cedd42f95a99`。13:57–13:59 有 11–12 路远端观战，测量等待录制空窗。生产仍运行旧版，无需回滚；后续发布与回滚见[上线方案](workflow-results/web-ui-batch1-20261124/stage-4/矩阵上线方案.md)。

### 2026-11-25 QQ 回复改造第一阶段（离线候选，样例已审）

- 维护者 2026-11-25 批准：换备改为固定前百饼图前 5 卡组、先后攻各取最近一局（第二阶段待审后实现）。第一阶段单卡胜率、对局胜率的 QQ 展示按胜 /（胜 + 负），少于 10 局只显示战绩。维护者 2026-11-25 13:58 确认 QQ 回复统一去掉图标，段落标题用【】，提示以「注：」开头。单卡分实际使用、起手抽到两条，各自按档案原序列榜，满榜可超过 15 行。
- 五个候选文件通过语法检查。更新展示和双档案测试后 37 项通过 36 项，唯一失败是原版亦复现的构筑录像范围断言。 样例见 `workflow-results/qq-reply-batch1-20261125/`。
- 候选 LF SHA-256 前 16 位：`card_winrate.py 39d1432e890edfff`、`game_winrate.py c9d4f9aeb03b15ed`、`reply_format.py bf60f6b7d9bf0631`、`service.py a66e905f2ddeeb84`、`precompute_qq_profiles.py 6d266933b76f6f0b`。
- 备份与回滚见 [玩家资料中间数据](docs/topics/QQ_PROFILE_CACHE_20261123.md#qq-回复第一批--第一阶段离线候选)。

### 2026-11-25 QQ 回复改造第二阶段（离线候选，待审）

- 维护者 2026-11-25 批准换备按固定前百饼图前 5，先攻、后攻各取最近一局有效 Side。单卡胜率和对局胜率的 QQ 展示平局不计入分母。单卡两榜各按档案原序最多列 5 个，最好打的榜也保留胜率等于或低于 50% 的卡组。单卡胜率和对局胜率有胜负记录的各行均显示百分比，包括前百饼图榜与不足 10 局的样本。 换备、帮助、历史、当月历史、玩家合并记录已出样例。
- 12 个候选文件通过 py_compile。68 项检查通过 67 项，唯一失败是生产基线也复现的构筑录像范围断言。 样例见 `workflow-results/qq-reply-batch1-20261125/`。
- 候选 LF SHA-256 前 16 位：`card_winrate.py 12c1fa903b8a26cd`、`commands.py 50339b25eefb575e`、`game_winrate.py 283bac90bce9a1ec`、`help.py ce77df15d0366c45`、`player_history.py 05231732fc01115a`、`qq.py 296a3d1afe132fa5`、`qq_history_reply.py 5b30865c760a61fc`、`qq_side_reply.py a5ac1fb403132b80`、`reply_format.py 64c88f4a74ed6998`、`service.py e416ef61d39b2810`、`statistics_side_recent.py 43e5e21ee936ce58`、`precompute_qq_profiles.py f63bf6128a84ef6f`。
- 备份与回滚见 [玩家资料中间数据](docs/topics/QQ_PROFILE_CACHE_20261123.md#qq-回复第一批--第二阶段离线候选)。

### 2026-11-25 14:23 矩阵生产暂存测量中止

- 14:08 批次 14:12:09 结束。候选在 `data/matrix-measure-20261125/` 于 14:22:52 开始、14:23:43 被监控中止，systemd 峰值 280.2 MiB，未产生候选成品。8787 健康 200。
- 14:26 重测于 11 秒时因矩阵探针超时中止，systemd 峰值 67.7 MiB，暂存无成品。门户及统计健康验证恢复 200。
- 线上 LF sha16 矩阵 `3874c6dec220aacb`、格子 `ace1780af6f9a1f7`、页面 `e7a448018fc2a008`。此次无切换，仍运行旧代码及 14:12 成品。已有备份 `data/config-backups/web-ui-20261125-matrix/`，发布时再备份当时版本。

### 2026-11-25 QQ 回复改造第三阶段（离线候选，样例已审）

- 换备按固定前百饼图前 5，先攻、后攻各取最近一局有效 Side，按通用与多带、少带、多拆、少拆分行。单卡胜率和对局胜率的 QQ 展示平局不计入分母。前百饼图与明细沿用现有统计分组及人数，QQ 使用独立成品。
- 15 个候选文件通过 py_compile，77 项测试通过 76 项，唯一失败是原版也复现的构筑录像范围断言。 已核对 100 人快照的全部 51 个卡组，网页默认图相同。样例见 `workflow-results/qq-reply-batch1-20261125/`。
- 候选 LF SHA-256 前 16 位：`card_winrate.py 12c1fa903b8a26cd`、`commands.py 50339b25eefb575e`、`game_winrate.py 283bac90bce9a1ec`、`help.py ce77df15d0366c45`、`player_history.py 05231732fc01115a`、`qq.py 296a3d1afe132fa5`、`qq_history_reply.py 5b30865c760a61fc`、`qq_pie_reply.py 711fa704f19464b4`、`qq_side_reply.py 6becdf7ab3cc49ab`、`reply_format.py 64c88f4a74ed6998`、`service.py 0fbced774a715210`、`statistics_side_recent.py 43e5e21ee936ce58`、`top100_pie.py 8f384fd2c6777f34`、`precompute_deck_pie.py fac337ed9b1988f5`、`precompute_qq_profiles.py 503b5162f4ccc4cf`。
- 备份与回滚见 [玩家资料中间数据](docs/topics/QQ_PROFILE_CACHE_20261123.md#qq-回复第一批--换备重排与前百饼图)。

### 2026-11-25 14:48:36 QQ 回复第一批上线

- 维护者 2026-11-25 批准：换备改为固定前百饼图前5卡组、各取最近一局；单卡胜率、对局胜率平局不计入胜率。 换备续行对齐且每条最多 15 行。前百饼图标题显示数据时间，明细标题与脚注解释交集人数。
- `ygo-qq` 启动后已连接 NapCat，网页健康检查为 HTTP 200。在生产机以 ygo 身份从实际缓存走「单卡胜率 灰流丽」和「前百饼图」命令回复路径，两条胜率回复和饼图、明细 JPEG 均通过验证。维护者允许省略真实 QQ 消息发送。 NapCat 保持原运行实例。
- 线上 SHA-256 前 16 位：`bot/card_winrate.py 12c1fa903b8a26cd`、`bot/commands.py 50339b25eefb575e`、`bot/game_winrate.py 283bac90bce9a1ec`、`bot/help.py ce77df15d0366c45`、`bot/player_history.py 05231732fc01115a`、`bot/qq.py 296a3d1afe132fa5`、`bot/qq_history_reply.py 5b30865c760a61fc`、`bot/qq_pie_reply.py 8f64266a7d67c9d5`、`bot/qq_side_reply.py 252a4d7cde29b2cf`、`bot/reply_format.py 64c88f4a74ed6998`、`bot/service.py 0fbced774a715210`、`bot/statistics_side_recent.py 43e5e21ee936ce58`、`bot/top100_pie.py 006fd6c188fa1b6c`、`tools/precompute_deck_pie.py a8350452e68d667c`、`tools/precompute_qq_profiles.py 503b5162f4ccc4cf`。
- 核对线上摘要与此次版本后，从 `/opt/ygobot/data/config-backups/qq-reply-20261125/` 恢复 11 份原件，移除四个新增模块 `reply_format.py`、`qq_side_reply.py`、`qq_history_reply.py`、`qq_pie_reply.py`，经维护者同意后重启 `ygo-qq`。

### 2026-11-25 15:07 工作区规则：省额度、不做重复测试

- 维护者 2026-11-25 要求后续对话省额度、不做多余重复测试。`AGENTS.md` §2.5 重写为「额度与验证纪律」：动手前一次规划检查、同一改动不重复验证、已通过不重跑、只在新改动/上次失败/新风险/用户要求时补测、长输出落盘只回读摘要、交付即停。
- `docs/core/LESSONS.md` 新增 L50「重复验证是在烧额度」，记现象/根因/规矩/出处。
- 纯文档改动，未改业务代码或配置，未部署、未重启，无回滚项；`CURRENT_STATE` 无现状变化。

### 2026-11-25 QQ 走势图与前百饼图样式候选

- QQ 图样候选待审。历史走势图保持原有最近最多 100 局和 2000×1000 尺寸，只改画法；前百饼图候选为 1800×1350，只改布局与字号。网页默认图和前百明细使用同一快照对比，像素一致。
- 候选语法检查通过。离线重放验证最近 100 局、饼图尺寸、明细像素和网页默认渲染。77 项相关测试通过 76 项，唯一失败为已知构筑录像范围断言。手机尺寸模拟为 260/390 px，实际手机 QQ 截图待验。 样例见 `workflow-results/qq-chart-style-20261125/`。
- 候选 SHA-256 前 16 位：`qq_history_reply.py a3c58ae0d6b0a7da`、`qq_pie_reply.py bbd8cd4add95d269`、`top100_pie.py 893ba1985f222568`。
- 目前仅本地候选。批准上线时先另备份三个现行线上模块与 QQ 饼图成品，回滚时恢复这些原件并按确认时间仅重启 ygo-qq。

### 2026-11-25 19:31 矩阵限速生成超时

- 暂存候选在 CPUQuota=50%、Nice=19、idle I/O 下触及原 100 秒上限，内存峰值 280.2 MiB，无成品。8787 返回 200，未切换。第二批 UI 等矩阵切换后开始。
- 线上矩阵 LF sha16 `3874c6dec220aacb`、格子 `ace1780af6f9a1f7`、页面 `e7a448018fc2a008`。已有备份 `data/config-backups/web-ui-20261125-matrix/`，本次只写暂存目录。

### 2026-11-25 19:35:26 QQ 历史图恢复与前百饼图放大上线

- QQ 历史和当月历史恢复改造前绘图样式。普通历史图固定取已获取序列的最后 50 局，文字仍按原最近最多 100 局。当月沿用原完整月图。QQ 前百饼图切换为 1800×1350，明细与网页默认图保持原样。 仅重启一次 ygo-qq，NapCat 保持原实例。
- 旧画法单页回放与恢复图逐字节一致，终点 1633；月图与旧画法逐字节一致。生产命令回复路径已读取并解码 1800×1350 饼图及明细，历史渲染入口核对通过。NapCat 已重连接口，网页健康 HTTP 200。
- 线上 SHA-256 前 16 位：`bot/qq_history_reply.py 140202f40b987fb6`、`bot/qq_pie_reply.py bbd8cd4add95d269`、`bot/top100_pie.py 893ba1985f222568`。
- 回滚从 `/opt/ygobot/data/config-backups/qq-chart-style-20261125/` 恢复三份原模块及 `cache/deck-pie/qq-parts.zip`，经维护者确认后仅重启 ygo-qq。

### 2026-11-25 19:41 第二批网页静态发布，矩阵限速重跑中止

- Edge 七页×桌面/手机通过，线上 17 个静态资源强刷 SHA 一致，ygo-web PID 未变。备份 `data/config-backups/web-ui-batch2-20261125-194151/`，回滚恢复其中静态文件。首页 `ebc667de6ab0edbc`、主题 CSS `d5195e66a8317f4f`，全量见 manifest。
- 矩阵运行 79 秒，设备 API 探针超时后停止，峰值 264.2 MiB，无成品、未切换。后续暂存发布包保留矩阵三文件，避免覆盖本次静态更新。详见两份专题。

### 2026-11-25 QQ 查卡精简候选

- QQ「查卡」精简候选待审。单卡图片在前，下接一行首发日期与必要的 OCG 禁限；无图显示卡名、类型、效果和日期，多候选只列至多五个名称。匹配、排序和候选会话机制沿用原行为。
- 三个候选文件语法检查通过，命中、候选、数字选卡、OCG/TCG 回退、无图和 OneBot 拒收图片的离线检查通过。手机样图为尺寸模拟。 样例见 `workflow-results/qq-card-reply-20261125/`。
- 候选 SHA-256 前 16 位：`card_search.py 53649258a1f7f476`、`qq.py 4dfbb0f801e2cee3`、`service.py 80a96b1358387a6a`。
- 生产未替换。上线后的回滚恢复此次三份原件，按确认时间只重启 ygo-qq。

### 2026-11-25 19:49:44 QQ 查卡精简上线

- QQ「查卡」精简上线。单卡先图后文，只显示首发日期及适用的 OCG 禁限。有图发送失败或无图时退回文字。多候选最多五个卡名，编号沿用会话实际序号，提示「注：回复编号选卡，或输入完整卡名」。
- 语法、单卡、无图、图片拒收、翻页编号与数字选卡检查通过。生产 ygo-qq 已连接 NapCat，网页健康 HTTP 200。 仅重启一次 ygo-qq，NapCat 保持原实例。
- 线上 SHA-256 前 16 位：`bot/card_search.py b749dc6a8f687b15`、`bot/qq.py 4dfbb0f801e2cee3`、`bot/service.py 80a96b1358387a6a`。
- 从 `/opt/ygobot/data/config-backups/qq-card-reply-20261125/` 恢复 `bot/card_search.py`、`bot/service.py`、`bot/qq.py` 三份原件，经维护者确认后只重启 ygo-qq。

### 2026-11-25 19:52 额外卡与设备表手机热修

- 两页在 390px 截图回归、线上强刷 SHA 一致，额外卡 `3262fed3aa05ec2d`、设备 `6c3ca6e12baf7c77`。回滚恢复 `data/config-backups/web-ui-batch2-20261125-195221/` 中两份 HTML。ygo-web 无重启。
- 设备分段计时已完成本地快慢请求验证并暂存。待无在录窗口重启 ygo-web，再测一次矩阵候选。矩阵成品不切换。


### 2026-11-25 22:05 矩阵格子详情缓存上线

- 维护者要求实施格子详情减负。复用 200/200 矩阵视角分组，空闲时预热三个大样本格，其他访问格首次算完落盘。五小时额度起点已用 28%，阶段复查 49%。
- 四文件编译、五项矩阵排序、两个接口锁测试和 SQLite/HTTP 对照通过。LF SHA16：矩阵 4962687c83eddcf4、格子 b9c6a6941c670a5f、Portal 935971fb00ac2d35、后台工具 ac25573bb56fbeef。
- scp 上传四文件后只重启 ygo-web，8787 健康 200，QQ 和采集 PID 未变。回滚备份 data/config-backups/matrix-cell-cache-20261125-220503/。22:08 触发时共享锁被占，受控补跑 300 秒超时；默认矩阵仍命中旧成品（200，219 ms），格子索引待后续定时批次。


### 2026-11-25 22:00 网页巡检默认成品候选

- 命名默认接口实测 1.641 秒、100 行、stale。卡报默认 min 与旧预计算不一致。默认成品候选、静态候选及预览脚本已保存，五小时额度 47%→58% 后收尾。线上应用无变更、无需回滚。
- 续接额度已用 77%，停止遗留暂存生成，未部署。先发布卡组命名，再补两份成品和同频定时刷新；矩阵预览用线上当前成品并注明数据时间。矩阵当前 HTML LF sha16 `af666879b09c0774`。


### 2026-11-26 07:21 服务器自动清理上线

- 维护者要求上线自动清理并更新文档。每小时 :41 清理两类过期临时副本，沿用正式备份保留规则。语法和隔离用例通过，线上首次手工执行释放约 3.2 GiB，网页健康 HTTP 200。
- 脚本 SHA16 `5d74ce45732801d0`，cron `ca2d595cf204cd91`。回滚移除新增 cron 配置和脚本。见[告警与磁盘专题](docs/topics/ALERTING_AND_WAL_20261106.md#磁盘自动清理)。


### 2026-11-26 07:30 卡报默认成品与资源拒绝观测上线

- 维护者批准发布并重启。在录制空档仅重启 Web，QQ 和采集进程号未变。健康和真实默认 API 均 200，默认卡报命中预计算，95 行，161 ms。复用同条件成功结果，数据 03:28:16。首轮定时刷新待验。
- LF SHA16：Portal a9d8373bd85f3238、预计算 16d1683744aecfb2、观测 02c4ac9d53c29f7d、定时附加项 e370014395c6b327。备份 `data/config-backups/card-report-default-20261126-072954/`，回滚步骤见网页观测专题。


<!-- 滚动交接移入 2026-11-26 12:40 -->
### 2026-11-26 网站稳定性巡检与构筑修复候选

- 线上 11 个页面、两个缓存接口及轻量边界检查通过。构筑曾持锁 748.5 秒，已离线修正排队上限、版本竞争及资格过期缓存。
- 构筑相关离线 20 项通过。候选 Portal LF SHA16 9c755cdba71f0621，基线 a9d8373bd85f3238。五小时额度起点用 13%，阶段复查 21%。生产无变更，待授权发布。



### 2026-11-26 08:09 QQ 单条回复异常取证上线

- 维护者要求补全单次异常与慢成功的取证。现有巡检关联缓存、回执、资源采样和后台任务重叠，在原告警门槛下继续留证。
- 五项本地用例通过，真实日志隔离回放只录一条。08:10 下一轮定时执行成功、网页健康 200，QQ、NapCat、采集和 Web 进程未重启。五小时额度开工已用 14%，上线阶段复查 44%。
- LF SHA16 `cdf53a60fa3dfaed`。回滚恢复 `data/config-backups/qq-reply-evidence-20261126-080938/healthcheck.py`。见[分阶段观测专题](docs/topics/QQ_TIMING_OBSERVATION_20261115.md#单条回复异常取证2026-11-26)。


### 2026-11-26 08:12 查询等待与构筑合并补丁上线

- 维护者批准直接发布和重启。录制空档只重启 Web。默认卡报、矩阵及构筑缓存均 200；非默认矩阵 80 秒完成并落盘。后端 27 项、JS 4 项及两种尺寸浏览器测试通过。
- 五文件 LF SHA16：Portal 8fe6b6c7adbee07c、刷新 1ed22eefa064a16f / 7c12d5c7cd91c4fc、矩阵 HTML 970e6781782606f5、卡报 HTML ead764febf147a2e。备份 data/config-backups/query-wait-20261126-081150/。初查仍可能慢，纯 Python 阶段无法即时中断。




### 2026-11-26 查卡延迟只读检查

- 主交付为解释预存储后仍慢，保留现有语种、回复与 QQ 链路；验收核对真实请求、目标缓存和资源采样。选卡最终 43.34 秒，handler 40.06 秒，等锁仅 3.84 毫秒；旧原图已有，简中图本次才落盘，同期 QQ 大量主缺页。
- 原日志、线上源码摘要及巡检自动取证已核对，细节见卡片专题。未重放请求、修改生产或重启，无回滚项。线上 SHA16：card_search `6ebf852abb4cb64e`、service `710753b4616aa76b`、语种模块 `de9854fd2c5293b3`；缓存覆盖与持久禁限待后续修复。

### 2026-11-26 12:19 简中图补齐完成，禁限表每日缓存已上线

- 维护者批准本机离线加速、仅重启 QQ 及越过保留线完成补齐验收。原图与简中清单分别确认全覆盖；最后网络失败项补试成功，取图入口禁止联网后直接返回 SC。覆盖/大小/已校验源摘要回执核对通过，证据见 CURRENT_STATE，无额外生产重启。
- 禁限每日 04:32 复用卡库任务，失败保留旧表；前阶段 10 项用例、生产当前/历史表及查卡格式路径零联网通过。10:00:53 录制空档仅重启 QQ、NapCat 已连、健康 200（前阶段结果）。LF SHA16：card_extras `0f32a06edc98a8b9`、刷新 `69c71d0c921fb530`；回滚备份 `data/config-backups/card-cache-daily-20261126/`。起点额度 2%，到 60% 保留线后获专项批准，后续一次复查为 86%。

### 2026-11-26 超先行搜索候选遗漏只读复核

- 维护者要求补图后查看搜索遗漏，保留现有搜索/取源策略。确认卡已收录且代码会合并超先行；原词不满足本地逐词子串条件，共同关键词或完整名可命中。服务器实际入口零联网验证，证据见 CURRENT_STATE。
- 建议后续统一本地两库的卡名/别名匹配，不必复刻百鸽全部算法；本轮未改搜索代码或重启，无搜索回滚项。沿用上一条部署 SHA16：card_extras `0f32a06edc98a8b9`、刷新 `69c71d0c921fb530`。


### 2026-11-26 12:26 限定卡组卡报紧凑事实快照上线

- 仅预存前 200 内战，100/all timer 已禁用。紧凑事实并入原资格快照；七项对照通过。8 卡组＋25 卡＋4 组合首次 6.5 秒、重复 15 ms，事实读取 0.968 秒。进度条脚本及引用已核对。录制空档只重启 Web，QQ/采集 PID 未变。
- LF SHA16：eligible_snapshot 2e624038bb239b1b、statistics_card_report 65c0b61c6664b311、资格工具 8c3a0481e9562acb。功能备份 data/config-backups/card-facts-snapshot-20261126-122308/。范围工具 70662f3c32ee433f、unit baea46605aed7913，独立备份 data/config-backups/precompute-scope200-20261126-102745/。
- AGENTS.md 已记录网页统计仅预存前 200 内战、覆盖条件复用与按需落盘。首次汇总仍需计算，异步等待继续使用现有 pending 协议。续接额度起点已用 16%。

### 2026-11-26 12:28 QQ 本地统一查卡搜索上线

- 维护者要求修改搜索，批准部署、仅重启 QQ 及为上线验收越过保留线。公开卡别名与超先行同一规则匹配，保守多词容错保留编号确认，卡号精确查；本地命中零搜索联网。原词已在 QQ 精简候选路径列出超先行目标。
- 10 项用例、真实卡库与上线正常入口验证通过；录制/任务空档只重启 QQ，NapCat 已连，Web/采集 PID 未变，健康 200。LF SHA16 `e253228a342b5b29`；回滚备份 `data/config-backups/unified-card-search-20261126-122755/bot/card_search.py`，先保全后续变更再经批准仅重启 QQ。证据 `workflow-results/unified-card-search-20261126/`。

### 2026-11-26 12:40 百分比进度及预计剩余时间恢复上线

- 维护者明确要恢复旧版百分比和预计剩余时间，上轮滑动条不满足。共用条每秒更新估算百分比/剩余秒数，覆盖首个响应与旧结果刷新，参考同条件耗时；排队 0%，超出估算明确说明，保留等待上限。
- JS 语法、Edge 八项与线上两页/脚本入口核对通过，健康 200；未重启服务。LF SHA16：等待 JS f68e69a1214a39ba，卡报 HTML b593847a107ac07a，矩阵 HTML 943d4235a5bad90d。脚本 eta1，已有页面需 Ctrl+F5。
- 回滚：核对后续差异后恢复 data/config-backups/percentage-progress-20261126-124055/ 中三份静态文件。证据 workflow-results/percentage-progress-20261126/。额度起点 71%、阶段 77%，沿用本任务越线授权。

### 2026-11-26 12:56 前百饼图不可用只读定位

- 成品 06:38 更新，饼图/明细完整，正常 QQ 读取入口因三小时硬过期返回 None。08:38、10:38、12:38 同秒退出且无生成器日志，与外层非阻塞批锁跳过一致；历史持锁者无法确定。
- 用户命令只读成品，无刷新或旧结果兜底，“生成中”未实际生成。未改生产、无重启或新版本 SHA；后续需修刷新补试及过期兜底。见 CURRENT_STATE 与 QQ 分阶段观测专题。

### 2026-11-26 13:03 前百饼图等锁重试与旧结果兜底上线

- 维护者批准修改并重启，明确锁忙应等待。后台等锁十分钟、超时或守卫/生成失败两分钟后自动重试；旧成品一天内带时间兜底，修正生成中提示。
- 14 项用例与 Linux 等锁/超时实验通过，13:02 qq_ok；实际回复路径返回饼图/明细两部分。录制空档仅重启 QQ，NapCat 已连、Web/采集 PID 未变，健康 200。未发送测试 QQ 消息。
- LF SHA16：qq_pie_reply 74f74adeb879a4e8、service 1b710d1d5c4fa124、工具 a3f1d1c28f22edc1、unit 386b01e90cbc440a。备份 data/config-backups/pie-recovery-20261126-130209/；回滚恢复三源码并移除 75-wait-retry.conf、daemon-reload，经批准仅重启 QQ。

### 2026-11-27 15:42 历史超时回收及阶段观测上线

- 维护者批准本次越线与自由重启QQ，强调正常业务优先。QQ历史/当月及玩家聚合历史采用正常优先级单槽工作进程，超时/取消先回收再放行后续请求；原口径、图样及缓存兜底保留。分腿取数、绘图与回收事件进入现有取证，未完成阶段不伪造耗时。
- 9项专项、按修改补测及Linux回收用例通过；隔离真实两玩家100局与PNG、当月固定数据图及权限/绑定通过。录制/查询空档仅重启QQ且在线，Web/采集PID未变，健康200；未发QQ消息，群内实际收图待自然样本。
- SHA16：worker `bc758bb176691e01`、service `ee6f3eb9f4eb5166`、healthcheck `e96740073a4e1243`；全部版本见CURRENT_STATE。备份 `/opt/ygobot/data/config-backups/history-timeout-20261127-154253`，证据 `.tmp-ops/history-timeout-20261127/`。回滚保全后续差异、恢复四原件/删除新增worker，经批准仅重启QQ；本次起点额度87%，越线授权仅限本任务。

### 2026-11-28 21:43 构筑慢请求修复上线

- 按观测定位定时预热占用构筑专用闸，并触发单玩家质量校验的全库身份解析。预热移出网页进程，保留质量规则、缓存兼容与按需落盘。
- 9 项本地测试通过。生产隔离同玩家冷算 8.688 秒、读盘 53.287 毫秒。线上访问日志 176.946 毫秒 / precomputed。录制空档仅重启 Web，健康 200。原定时器首次自然运行待观察。
- LF SHA16：portal `5a9006e9bc62a9d6`、dashboard `02f1c8913ae8913e`、quality `8883025abd0c5455`、top100 `cd9de4af8076bad7`、series `dc5296ce36535a0d`、query cache `243e007f390e0ad7`、预热 `00bc24d0920c82db`。回滚七文件备份 `/opt/ygobot/data/config-backups/build-stall-20261128-214355`，仅经批准重启 Web。

### 2026-11-28 换备和玩家搜索阻塞修复已上线（2026-11-28 21:54:43）

- 观测定位换备持通用查询锁 222.3 秒、玩家搜索持锁 348.9 秒。换备去除完整详情的额外工作，玩家搜索批处理，使用各自单槽。
- 六文件语法、20 项本地测试通过。录制空档仅重启 Web，健康 200，实际接口 query-side-plan 200 / 9446.371 ms、player-search 200 / 2151.101 ms。访问日志分别为 9360.598 与 2148.746 毫秒，均记录各自专用锁。换备仍有 6.478 秒用于扫描未知结果局。
- LF SHA16：top100 `da2e07ac941535ce`、statistics_dashboard `e5a7600918c8c164`、statistics_build_detail `c845c5ddc24863d9`、statistics_side_recent `2e45afee878cd1b0`、statistics_portal `6edcad70370589e2`、web_perf_metrics `bb8a0994e976cd86`。回滚按备份 `/opt/ygobot/data/config-backups/web-stall-followup-20261128-215441` 中的清单恢复六文件，经批准在录制空档仅重启 Web。


### 2026-11-28 跨入口等价查询复用候选通过、按维护者要求暂停

- 合并单卡快慢路径、换备成功响应落盘、构筑资格及 Side 处理，保留入口权限和业务口径。
- 五文件语法与 7 项回归通过。已取消等待空档的发布进程。生产未写入，服务未重启。
- LF SHA16：statistics_portal `5e913b714c2d9c5d`、statistics_report_intermediate `13e7717d99973b25`、query_core `e30f92d7e312f19e`、qq_profile_cache `e9845d190e44570f`、statistics_build_detail `a65e5fccca779eeb`。发布包、生产原件与摘要见 `.tmp-ops/shared-queries-20261128/`。




### 2026-11-29 23:15 卡报预计算改为暂停等待+重试（跳过丢活修复）

- 页面默认 min10 成品 11-28 20:09 后每轮 2 小时预计算都被守卫跳过（00:08/02:14/08:08 io、18:11 load、20:08 mem、22:08 load），TTL 8h 过期后默认查询走实时；22:24 实时计算又因资格快照前 100 成员漂移被拒、回退全量源扫描 426s 超 300s 预算 → 503。旧实现 min10 被守卫挡下即无条件退出 0，一轮错过等 2 小时。
- 改法：precompute_card_report.py 所有「守卫/暂停/锁/错误」退出码 0→75；min10 与 200:200 同享「成品过期按请求端阈值放行」；主/force 两 unit 加 90-retry drop-in（flock -w 600 -E 75、Restart=on-failure、RestartSec=120s、StartLimitIntervalSec=0），同 unit 不并行、新 tick 自动合并顶替，与 deck-pie 75-wait-retry 同模式；force 纳入 batch.lock 单槽。
- 验证：服务器 py_compile、systemd-analyze verify 通过；23:01 启动后等锁 22s、guard_override 放行 200:200（361s 落盘），min10/矩阵因 io 78/load 4.6 退 75 进 auto-restart 每 2 分钟重试；min10 待后续轮次落盘。
- LF SHA16 `e1fc17fc962ff674`；备份 `/opt/ygobot/data/config-backups/card-report-defer-20261129-2325/`；回滚恢复工具原件、删除两个 90-retry*.conf、daemon-reload。未重启业务服务。详见 [网页观测专题](docs/topics/WEB_PERF_OBSERVATION_20261112.md)。

### 2026-11-29 22:14 当月历史翻页上限 8→16 页上线

- 维护者批准仅重启 QQ。WL无泪 11 月 461 局超过 8 页/400 局上限，触发“未能完整取得历史”；线上 trace `fdb54bb0bdad` 第 1–8 页全部成功、没有第 9 页。
- 线上部署文件实测 4.5 秒返回 489 局、胜率 64.62%、分数 1596.35、排名 9；本机旧上限复现原报错、新上限完整返回；461 局与月初边界用例、`py_compile` 通过。仅重启 `ygo-qq`（PID 1042470 → 1521458），NapCat 在线，健康 200。
- LF SHA16 `84d53eaf6ada9d49`；备份 `/opt/ygobot/data/config-backups/monthly-cap-20261129-221439`，回滚恢复该文件后经批准仅重启 QQ。证据 `.tmp-ops/monthly-history-cap-20261129/`。


### 2026-11-29 23:25 单卡胜率反向臂与网页对照上线

- 维护者批准网页与 QQ 同步增加反向臂。QQ 两条消息改为表格式：标题样本量（<200 标“样本量少”）、范围/基准、两臂+pp 差（始终计算，无有效局写 —）、卡组段同列；去掉注、数据时间与整局口径。网页保留整局，新增「没抽到/没使用」两行。
- 隔离真实数据、rates 夹具、py_compile 通过；生产 Web card-metrics 返回新指标，灰流丽档案重建 67 秒/4,039 字节并渲染通过。仅重启 Web/QQ，健康 200、NapCat 在线；22:35 按实际群输出把“样本少”从差值列移到标题并重启 QQ。
- LF SHA16：card_winrate `823b7c85930b49ef`、card_statistics `75eee38904a5510a`、js `fb6d097004eb5437`、qq_card_cache `f5d5e017b91c89ac`；备份 `data/config-backups/card-compare-20261129-231646`。旧档案 schema<2 改按未命中处理，首次查询实时补算并写回；决斗者之力重建 71 秒/3,808 字节后新版式通过。预存工具因另一会话在改预存机制已回退，未动定时器；回滚恢复四文件并重启 Web/QQ。
- 前200卡号清单扩到 937（top_codes 401 + 新增 536）；按维护者要求改为全自动增量：每 2 小时 :23 起跑、单批 15 分钟，锁忙或资源守卫触发时进入等待（退出 75，3 分钟后自动重试），到预算同样等待下一批，完成后停止。首批升级 4 张常用卡（42141493/10045474/97268402/23434538）；drop-in `50-2300.conf` + `91-auto.conf`，备份 `winrate-auto-20261130-000421`。
- 预存调度统一规格：三态（就绪/运行/阻塞）+ P0–P2 优先级 + 指数退避 + `data/cache/precompute-state/` 状态账本；QQ 卡胜率 P1（Nice 10 / IO 6，3→30 分钟）、锁忙由 `precompute_lock.py` 写 `blocked/batch_lock_busy`（00:23 实测自动等待）、卡片快照 P0 已接入。定时任务已切到 `tools/build_card_winrate_all.py` 批量构建器（预载构筑+分块 facts+复用摘要）；灰流丽/决斗者之力完整 payload 与 collect 逐字段 **0 差异**，单卡 42–77 秒、3 张 203 秒，热门优先、跳过 24h 内 schema2，按增量批次跑。详见 `docs/topics/PRECOMPUTE_SCHEDULING_20261130.md`。
- 预存统一改为增量分批，已写进 `AGENTS.md` §3.3.1（维护者 2026-11-30 确认）：所有预存/预计算有空跑一批、忙或到预算即停，不追求一次性全量。


### 2026-11-29 23:40 暂停等待+重试推广到全部后台预计算

- 按维护者「都推广」要求：deck-options、qq-card-snapshot、qq-card-winrate、qq-profile-daily/refresh、qq-winrate-basis 六个 unit 改为 flock -w 600 -E 75 + Restart=on-failure/RestartSec=120s/StartLimitIntervalSec=0（同 unit 不并行、新 tick 合并顶替）；roster、query-precompute、eligible-civil200 只加重试不套 batch.lock（roster 不能排在 1 小时长任务后；后两者工具自带锁）。
- 工具退出码 0→75：deck_options 守卫跳过、eligible 守卫/锁/错误/慢、query_cache 锁忙、qq_card/qq_profiles 守卫中断；预算到期仍退出 0（不算失败）。卡报 min10 超时 180s→900s（负载下全量扫描需约 6 分钟，短超时白烧还丢活）。
- 冲突处理：推送前发现 precompute_qq_card.py 被隔壁会话还原（8125→8004B、保留 11-24 mtime），以其线上版为底重做，对方删除的 payload/schema 校验两行原样保留。
- 验证：五文件服务器 py_compile、九 unit systemd-analyze verify 通过；卡报循环实测矩阵 23:18、200:200 23:07 已落盘，min10 因负载多次退 75 后自动重试（新 900s 预算）。未重启业务服务。
- 新 SHA16：deck_options `d966cd13a0444e2c`、eligible `1d039f406c3a2ac0`、query_cache `3cfd9d9f4aeeb166`、qq_card `bcc1e18316c2355a`、qq_profiles `eed3f148f94f3984`。备份 `/opt/ygobot/data/config-backups/precompute-retry-rollout-20261129-2335/`；回滚恢复工具原件、删除九个 90-retry.conf、daemon-reload。


### 2026-11-30 09:03 单卡胜率合并成一条聊天记录、差值后补样本数

- 维护者要求：`单卡胜率` 原来「使用」「起手」两条连发会刷屏，合并成一条聊天记录；每行的「差」后面再写两臂样本数，形如 `（样本数：11|2）`。
- 改动：`_card_winrate_pages` 改为返回带 `forward_cards` 的 CardReply（两个节点，标题与正文不变），合并转发失败仍退回逐条发送（与改前一致）；`_card_query_reply` 的卡片资料段优先取 `forward_cards`，`卡片` 内部仍是两条独立节点；`card_winrate._table_lines/_section_lines` 在差值后追加 `（样本数：胜+负|胜+负）`（与胜率同分母，平局不计）；慢命令提示改为「约几秒；完成后合并为一条聊天记录」。口径、档案、缓存与发送队列均未改。
- 验证：两文件 py_compile；本地专项新用例通过，`test_card_winrate` 候选与改前基线同为 5 项既有格式用例失败（未新增失败），服务层 15 项中 13 项通过、另 2 项为用例环境问题（缺 `test_bot` 路径、未注入 `card_extras`）；生产以 ygo 身份读真实档案渲染，`forward_nodes=2`、每行带样本数。仅重启 `ygo-qq`（1543361→1632106），state=online、NapCat 已连接、Web/采集 PID 未变，健康 200。
- LF SHA16：`card_winrate 5a797b6c4ede2dd7`、`service dd04b72b6a769482`；备份 `/opt/ygobot/data/config-backups/winrate-forward-20261130-0902/`（两文件原件）。回滚恢复两文件、`chown ygo:ygo`，经批准仅重启 QQ。


### 2026-11-30 09:06 磁盘清理：删旧快照 + 自动清理规则扩展

- 维护者要求执行 A 档并自动化：删除 11-02~11-06 手工整库快照、两份额外 `bot-before-*`、`side-inference` 迁移残留、`wrapup-20261122` 回滚备份与 pip 缓存，共约 3.9G，根分区 76% → 65%（可用 9.3G → 14G）；保留每日 gz、`bot.sqlite3`、replays、卡图，`/root/.cache/ms-playwright` 681M 暂留。
- `tools/cleanup_disk.py` 扩成规则表：`/tmp` 矩阵副本 18h、备份中间文件 48h、`/tmp/ygobot-*` 7d、`bot-before-*` 7d、`cache/*.migrated-*` 7d、`config-backups` 60d（磁盘 ≥80% 时 14d）；保留 `max(mtime,ctime)` 与 `fuser` 检查，无删除时静默。
- 验证：服务器 py_compile；`/tmp` 沙箱 + 平移时钟 6 删 4 留、二次运行静默；安装后删除 8 天前 `/tmp/ygobot-sync-20261122-215501`，cron 包装 rc=0；未重启服务，8787/8788=200。
- SHA16 `d880fea4cd15ec57`；备份 `data/config-backups/disk-cleanup-20261130/`；回滚恢复其中旧脚本为 `/usr/local/sbin/ygobot-disk-cleanup.py`（root:root 644），无需 daemon-reload。


### 2026-11-30 09:36 保留期改每日 03:50 批量清理（先删后算）

- 维护者选 B：删除从「逐条到点、≤60 秒轮询」改为每日 03:50 一批，排在 04:08 起卡报等预存之前；对外仍按 28 天过滤，实际窗口 28~29 天。`retention_policy.py` 新增 `next_daily_sweep`，`cleanup_loop` 改按它计时，进程重启先补跑一次并写日志。
- 验证：服务器 py_compile；五个时刻用例均落到下一个 03:50；`active_observations=0` 时重启 collector（970561→1638290），active、8787/8788=200。重启触发既有 `index-collector` 全量重导入（5.3 万场，>45 分钟仍在跑），首轮清理因 `database is locked` 每 60 秒重试，日志行待确认。
- 新 SHA16 `01926b86b90845d6` / `50fd702dc149e1ab`，旧 `f156872e646564fa` / `dd04b72b6a769482`；备份 `data/config-backups/retention-daily-20261130/`；回滚恢复两文件后经同意重启 collector。首次真实批量删除预计 12-02 03:50。



### 2026-11-30 10:12 启动事实同步按版本跳过，重启从 50 分钟降到 3 分钟

- 定位：重启后 `sync_replay_facts` 的签名缓存为空，逐场重解析 5.3 万场（CPU 57%、读 15G、写 2G、48 分钟），并与清理争锁报 `database is locked`。实测 `stat_games` 53,403 条全部 `report_version=4`、缺 0。
- 改动：`store.fact_versions()` 一次取版本表；`sync_replay_facts` 跳过 `report_version>=VERSION` 的场次，缺行/版本落后照常导入，`YGOPRO_FORCE_FACTS_RESYNC=1` 可强制全量。未加表、未改 schema。
- 验证：py_compile；`active_observations=0` 重启 collector（1638290→1646995）；10:08:22 索引完成、10:10:05 写出「保留期批量清理完成，下次约 1059 分钟后」；wchar 94MB/3 分钟（旧 2.0GB/41 分钟未完）；`stat_games` 53,403/版本 4 不变；三服务 active、8787/8788=200。
- SHA16 新 `cc7b19870cba16c5`/`78b14f1aacb8c059`，旧 `1e34bda8b48159d9`/`50fd702dc149e1ab`；备份 `data/config-backups/sync-skip-20261130/`；回滚恢复两文件后经同意重启 collector。只改 `store.py`/`service.py`，未碰 `card_winrate`/UI（隔壁会话）。

### 2026-11-30 10:40 单卡胜率拆综合/主卡局/Side局（一条聊天记录 6 条）

- 维护者要求：既然已进聊天记录，就按局次拆开，并且综合、主卡局、Side局三种情况的基准胜率都要算。`使用`/`起手` 各出 综合 · 主卡局 · Side局 三条，共 6 条，仍是一条合并转发。
- 口径：主卡局=该场第 1 局、Side局=第 2/3 局（沿用「对局胜率」），局次未知只进综合；每段自带两臂胜率、差值（不带 pp）、样本数、对前百饼图前5卡组、最好打的卡组与自己的全前200先攻基准。三段共用同一批人口/事实/对手，不新增取源、不改平局与未知处理。
- 档案 `schema=3`；`schema=2` 旧档案继续按有效结果返回、只出综合两条，不在请求路径重算，由 `ygobot-qq-card-winrate.timer` 每 2 小时一批按热门优先升级（批次锁忙/守卫触发退出 75 自动重试）。
- 验证：四文件 py_compile；专项 15 项中 5 项为既有旧版式断言失败（与基线一致，未新增），新增六页/schema2 两页/样本数/单条转发用例通过；生产以 ygo 身份读真实数据渲染灰流丽六页（基准 67.8/68.5/67.4%，档案 5.1 KB）。仅重启 `ygo-qq`（1632106→1650205），state=online、健康 200，Web/采集未重启。
- LF SHA16：`card_winrate 2bd4a3274bb94bfc`、`qq_card_cache ab484ebd3f5a7fc2`、`build_card_winrate_all 5e96630e865ea786`、`precompute_qq_card b584b432c2668c3e`；备份 `data/config-backups/winrate-split-20261130-1030/`、`winrate-split-20261130-1040/`、`-1105/`。回滚恢复对应原件、`chown ygo:ygo`，经批准仅重启 QQ。
- 注意：`bot/service.py` 线上已合并两边改动——隔壁的 `fact_versions` 跳过 + 本节 `forward_cards` + 命不中现场补算，现为 `eaf139b4f38e6e65`；以后改它必须以线上版为底 diff 后合并，不要用旧副本覆盖。
- 常态规则（维护者 2026-11-30 确认：预存没命中就现场补算）：`winrate_get` 只认 `schema=3`，旧档案按未命中走实时，`collect(limit=20)` 算完写回 `payload`（前 5 行）+ `payload20`（20 行，同结构），下次即命中。另临时提前跑一轮升级：`flock` + `nice 10` + `ionice -c3`、`--max-seconds 5400`（日志 `data/logs/winrate-catchup.log`）。实测 10:25 档案 663/859 已升 schema 3（10:20 首批 26 张，约 2–3 秒/张）。
- 四入口同一套逻辑（维护者 2026-11-30 重申）：`payload`（5 行）与 `payload20`（20 行）结构相同、都带 `sections`；QQ/网页/查询 API 统一走 `qq_card_cache.winrate_get(limit, payload_key)`，`statistics_portal` 删掉自带的 gzip 读取与 `_winrate_from_profile` 裁剪；档案 `_fresh` 要求两份都带 `sections`（重建后网页/安卓 API 返回三段）。SHA16：`card_winrate 40af9bd805f77187`、`qq_card_cache d41549d6de02ac1a`、`service 6f4be286310ac236`、`statistics_portal 01ed2667d627ae74`、`build_card_winrate_all 234bd883af208aa6`、`precompute_qq_card c7ced2a535b925fd`；备份 `data/config-backups/winrate-shared-20261130-1110/`。重启 QQ 与 Web（1652669→1654233 / 1535887→…），健康 200。
- 渲染定稿（Kimi 版式，维护者 2026-11-30 采纳）：一条聊天记录 4 条——使用·总表 / 使用·卡组 / 起手·总表 / 起手·卡组。总表内【综合】【主卡局】【Side局】各三行连续比较，顶部有效小局+读法+差值定义+三段环境基准，底部口径与 n 说明；卡组页只用综合，列「对前百饼图前5卡组」「使用胜率较高卡组」。放弃空格对齐（手机比例字体会歪），差值 `+6.5pp`/`-0.7pp`/`0.0pp`，样本 `n=A|B`，任一侧 n<30 标〔小样本〕。只改渲染，数据与档案 `schema=3` 不变。`card_winrate 3444e0df5ccb3083`；重启 QQ（→1662932，online），健康 200。

### 2026-11-30 11:31 线上成果同步 GitHub 与单卡胜率标题

- 维护者确认全部线上改动有用并授权上传 GitHub `master`；以线上最新文件整理源码、部署配置及现行文档，不含数据、备份、凭据与安卓代码。
- 验证：166 个源文件 LF 摘要核对一致；77 个 Python 文件 py_compile、5 个 JavaScript 文件 node --check 通过。本轮复用既有业务验收，不重跑全量测试。
- 追加标题「使用胜率较高卡组」→「这张卡好打的卡组」，只改文案。经明确同意、无录制时仅重启 QQ，online、三服务 active、健康 200；Web/采集 PID 未变。
- 文案版 LF SHA16 `6ce985847468b769`；回滚恢复 `data/config-backups/card-winrate-label-20261130-113052/card_winrate.py`，经批准仅重启 QQ。GitHub 回滚按主题 revert，不直接覆盖生产。

### 2026-11-30 13:45 卡片统计“排除60”改为显示上也剔除60卡组

- 维护者反馈网页“排除60卡组”像失效。核查：服务端 `deck_matches(no60)` 正常，13:10:48 一次对手侧 `opponent_no60=1` 的卡报请求已算完（458 局/29 行）；失效感来自前端——已选中的 `60…` 卡组仍留在 chips 和结果摘要（`summary()` 直接拼 `filters.opponent`），13:30 前后带筛选查询又因共用查询锁排队 401 秒后 503。
- 改动仅前端：`deckFilter` 增加 `onExclude` 钩子，`deckBatch` 在开启排除60时从已选集合移除 `60` 开头名字并重绘；`summary()` 显示时剔除被排除的 60 名字；卡片统计页脚本版本升到 `20261130no60`。统计口径、取数、缓存未改。
- 验证：两 JS `node --check`（v24.21.0）通过；线上 8788 静态资源与页面版本引用已确认为新内容；8787/8788 健康 200，三服务 active；未重启任何服务。浏览器需 Ctrl+F5（或重开页面）加载新脚本。
- LF SHA16：`statistics_autocomplete 0aa111a8a6c76f4d`、`statistics_cards_report af448f1a69a1dc24`、`statistics_cards_report.html c770d9f6ade931d6`；备份 `data/config-backups/no60-display-20261130-1344/`。回滚恢复三文件即可，无需重启。

### 2026-11-30 14:00 卡报快照刷新与阻塞保护

- 按维护者授权修改、部署、上传 master；仅重启 Web。修复快照状态缺字段与刷新兼容性校验，重报表单槽/独立锁、轻查询独立有界队列，保留双方排除60、同条件合并与按需落盘；详见现行网页观测专题。
- 验证：相关后端15项、新前端状态2项及语法通过；旧JS夹具5项在生产基线同样失败。一次HTTP验收五类条件均200、资格及事实快照均命中、重复条件复用落盘结果；默认全卡首次仍约30秒。三服务active、健康200；后台自然刷新待观测。
- 回滚：`data/config-backups/report-reuse-20261130-140055/` 七文件恢复后仅重启Web。LF SHA16：portal `fc7d9423925896d5`、refresh `f581b43679fa3988`、eligible `c5347835428a4d05`。额度周已用32%；维护者再次要求不反复跑用例，已补AGENTS，后续引用已通过结果。

### 2026-11-30 14:22 网页反向胜率、差值排序与历史卡组关键词

- 网页新增使用后标准、反向胜率/差值两列与差值排序，CSV同步；保留网页胜负平分母与正向结果，同快照计算、旧响应格式按需升级落盘。真实对照四标准与原正向、入口及两卡排序验收通过；不重复测试组。
- 维护者最终确认双方当前前200内战的历史录像/当时卡组均保留，候选不按最新构筑裁剪；修复超过100历史名称就拒绝展开，改为保留关键词。候选响应核对范围、切换范围清掉旧候选/展开项；113名专项一次通过。
- 六文件功能备份 `data/config-backups/web-reverse-20261130-141420/`，排序备份 `web-sort-20261130-141608/`，静态备份 `web-deck-match-20261130-142236/`；功能仅重启Web、静态未重启。LF SHA16：report `caf46ba72dcc8062`、JS `38c53465d9f4ac4c`、autocomplete `1e9b86d69873e4b7`；详见对应专题与CURRENT_STATE。

### 2026-11-30 前200内战全入口统一

- 维护者要求所有“前200内战／双方前200”按同一口径：双方当前名次均在1–200，保留期内历史录像按当时实际卡组匹配，包含同一玩家过去A和现在B，不以最新构筑裁剪。已固化到AGENTS与LOGIC_FREEZE，并关联网页专题；本次只更新规则文档。共用排名过滤与QQ双方200人口入口的现有源码读取结果与该定义一致，未重复测试、未部署运行文件、未重启服务。
- AGENTS LF SHA16: `18e4f63b560f00be`; rollback: git revert this documentation commit.

### 2026-11-30 14:54 前200资格版本与分批排名预存整合

- 按维护者授权整合现有rank_scope/共享排名缓存及原rank-refresh调度，所有Web/QQ成品、档案、候选、响应和矩阵下钻共用成员资格版本；生成/读取两端同门槛，保留历史录像、原分母及按需落盘。临时发布脚本不进入运行依赖。
- 16项定向用例分组通过且未重复已通过组；真实卡报4.173秒命中资格/事实预存；单QQ档案首次75.22秒后落盘，ygo身份可读；健康200、三服务active。首批99条及后续100条排名已保存，剩余按预算/退避更新，QQ底座原周期继续刷新。详见CURRENT_STATE与预存调度§9。
- 完整回滚 `data/config-backups/rank-membership-20261130-144658` 原18文件；经批准加载Web/QQ，采集/NapCat未动。LF SHA16：rank_scope `23a255cc7acdbeec`、rank-refresh `81a9f6f9b0dcb3b0`、eligible `df332e9f6527ce3c`。AGENTS同步预存与整合纪律。


### 2026-11-30 安卓统计与前百四功能基座候选完成（未上线）

- 按维护者批准完成前百饼图/构筑/使用量/流向共用选样及明细，接入安卓白名单、开关/features、错误状态、共用分页/套餐、限额签名ZIP与Range；交付[安卓对接Markdown](workflow-results/stats-unified-20261130/安卓统计接口说明.md)。未改安卓、未写生产运行目录、未重启业务服务。
- 32个当前用例按改动分组取得通过，Python 3.12.3与JS语法通过；首轮两项夹具错误已定向补测，未重复无关组。25运行文件与线上基线一致。首份成品准备让位于batch.lock和I/O守卫；实际nginx配置候选语法通过、未reload；后续需成品就绪和本轮加载授权。回滚：撤回本地候选，生产当前无变更。候选LF SHA16：qq_card_cache `d2a2fbb772b56719`、query_stats `fca36ddc8422c51e`、portal `39e77fa5d2b0e8a6`；版本只见CURRENT_STATE。

### 2026-11-30 携卡卡组胜率与安卓文档精简候选（未上线）

- 按维护者确认，在使用/起手两个总表的综合、主卡局、Side局标题下加携卡胜率及n；保留四节点和环境基准。原selected直接聚合，schema3追加carried并共用读取/写入/批量兼容检查；缺字段按原现场补一次及后台分批更新，不启动全量。
- 新增7项及4文件语法通过；上一批32项不重跑，累计39个当前用例有通过结果。对外Markdown按安卓开发方精简为接口与客户端约定。未写生产、未重启；回滚为撤回候选，发布后按实际备份。候选LF SHA16：card_winrate `2f7d8947a11b50f1`、qq_card_cache `fdc88985f85968d7`、batch `24e4fda1069b2685`；详见CURRENT_STATE和单卡胜率专题。


### 2026-11-30 API总文档内嵌安卓契约（仅文档）

- 按维护者要求将完整安卓对接契约整合至QUERY_API§11，携卡计数归入§10.4.5，补导航/总表/配置示例；修正独立精简版改名后的链接。候选仍标未上线，未部署或重启。
- 新章节及链接静态核对通过，沿用39项既有业务结果，不重跑代码测试。QUERY_API LF SHA16 `d99aeca351608f9a`；回滚原件 `.tmp-ops/stats-unified-20261130/QUERY_API-before-integration.md`。


### 2026-11-30 前百共用基座批量取数候选（未上线）

- 按维护者“先改基座”要求，在既有共用快照上补全卡/指定玩家读取，逐卡复用使用量结果及流向记录；包含Side独有卡，不受预热Top集限制。无新增表/快照字段/持久缓存，未接热卡命令、未改安卓、未部署或重启。后续热卡按最新前50/一条聊天记录/每10名一个节点，小卡组仍列榜仅注样本不足。
- Python3.12.16三文件语法及新增6项通过；上轮39项沿用，不重复验证。两源码和用例已并入原候选包，证据见CURRENT_STATE/卡片本地数据专题。回滚本轮两源码至 `.tmp-ops/top100-bulk-base-20261130/before/bot/` 并撤回新用例；LF SHA16：qq_card_cache `bef873411ac545fb`、card_usage_pie `f0c042b5bd82f996`。


### 2026-11-30 QQ前百热卡上线（仅新增QQ命令）

- 按维护者最终范围仅发布commands/help/service/card_usage_pie四文件；前50、每10名一个聊天记录节点，支持主卡、Side、卡组主卡，小样本仍列榜。原使用量/快照格式/缓存/表/网页/定时器均保持，帮助与FEATURES同步。
- 18个当前用例有通过结果；原有结果引用，不再追加测试或巡检。一次生产数据入口验收主卡/Side/卡组完成，未发QQ测试消息；仅重启QQ、online、health200，Web/采集PID未变。数据时间、耗时、三张排版预览见CURRENT_STATE及专题。
- 回滚 `/opt/ygobot/data/config-backups/qq-hotcards-20261130-164519` 原4文件，仅重启QQ；LF SHA16：commands `4e3a77509ec913d7`、help `02718781689152d9`、service `e4a6b2fb572686ee`、usage `daa6d1c407d8dd4f`。独立基座/API旧候选须先合并本次命令。


### 2026-11-30 固化“不要额外验证”纪律（仅文档）

- 按维护者要求写入AGENTS §2.5及LESSONS L50：发布/打包/换目录/上传/文档收尾不构成补测理由，已有通过结果直接引用；范围调整仅补受影响且尚未验证的具体用例，不整组重跑，必要验证完成即停。
- 本次仅文字维护，未运行测试、测速或健康检查，无部署或重启。AGENTS LF SHA16 `4d95fb734e533364`；回滚为撤回该文档提交。


### 2026-11-30 QQ命令逻辑与反应手册（仅文档）

- 按维护者要求直接扩充manual/07_qq：完整帮助、公共命令及别名、权限/静默、候选编号区别、等待与结果载体、各统计样本范围，以及正常/无数据/多候选/小样本/失败/保密发送样例；同步既有手册导航，避免新增同义手册。
- 只读代码、写文档；未运行测试或线上请求，未改业务或重启。手册LF SHA16 `e31167c250963ab0`；回滚该文档提交即可，服务无需回滚。

### 2026-11-30 QQ数字消歧与帮助 手册校准

- 按维护者建议只改QQ三文件：前百构筑1—100数字双命中先1/2消歧，选2接原关键词/天梯名次选人；范围外及热卡60规则不变。帮助补热卡参数/双构筑入口/起始手牌，Side注释改净换入人数；原统计算法和缓存不改。
- 3源码语法与新增4项一次通过，旧组不重跑；仅QQ重启后在线/health200，Web/采集未变。一次生产缓存入口断言完成，报告暂存权限失败后仅本地记载、未重跑；未发QQ消息。手册相关节在部署后更新，胜率选取依据按源码说明；手册SHA16 `0ab6114cacb18326`。
- 回滚 `/opt/ygobot/data/config-backups/qq-numeric-choice-20261130-174318` 原三文件，仅重启QQ；LF SHA16 service `5237de36699bf991`、help `a3fae01ad5ca2e4a`、usage `a821d9772d900665`。

### 2026-11-30 前百构筑60卡组显式关键词入口

- 维护者确认只匹配卡组名包含“60”：数字后加“卡组”直接进入原关键词分支，唯一匹配/天梯名次选人沿用原实现；裸60消歧不变。仅commands/help两运行文件及帮助、手册、FEATURES和原专题。
- 2源码语法及1个新增用例一次通过，旧组不重跑；一次生产缓存入口确认不消歧，未发QQ消息/生成图片/扫描源数据；仅QQ重启、online/health200，Web/采集未变。手册SHA16 `fa68e1f9e2e066f9`。
- 回滚 `/opt/ygobot/data/config-backups/qq-explicit-deck-20261130-175702` 原两文件，仅重启QQ；LF SHA16 commands `e5cb10534602fa0c`、help `a07fd5f1fe5d2b28`。

### 2026-11-30 PC录像库默认分页补修及实际界面验收

- 上次名称刷新补丁后维护者仍报默认页超时，已收回仅凭一次快接口认定全部修复的结论。补修默认页仍全遍历/求和的路径，改同一索引预存原total_bytes指标并直接切页；带筛选、名称后台分批、接口结构和客户端不变，不新建表/平行缓存。
- 新增3项与两文件Python3.12语法通过，原8项引用不重跑。仅录像库重启/health200、其他三服务PID未变；本次在E盘1.6.5实际窗口只点一次查询，已出表/分页，对应访问记录200/2.150s；不外推全部筛选或长期无超时。证据边界及产物见CURRENT_STATE/原专题。
- 回滚 `/opt/ygobot/data/config-backups/replay-pagination-20261130-201443/replay_api.py`，恢复并chown后仅重启录像库；当前LF SHA16 `3e53263c1c3d4faa`。本地master改动未提交/推送，未改安卓或其他服务。


### 2026-11-30 PC录像库同场G1标签本地阶段（已合并共用上线）

- 截图对应下载样本整场/三局JSON已一致，差异为ZIP原样使用入库旧文件名；候选让v2同场响应、逐局JSON与ZIP命名共用唯一显式G1标签，缺失/冲突/未识别G1不借换备局。录像字节、胜负、raw证据、磁盘原名及v1保持；不碰另一对话的观战设备/录像总数任务。
- Python3.12.14两文件语法与6项用例一次通过（含实际下载样本离线ZIP），不重跑旧组。当时无生产写入；后续已获准合并本页顶部共用发布并完成真实API验收，详见CURRENT_STATE与原专题。
- 候选LF SHA16 `0032295d6ac4601c`，取源基线`3524c21f51a7b73c`；本地回滚撤回`.tmp-ops/replay-g1-20261130/replay_api.patch`，不得将该旧基线覆盖随后线上文件。未提交/推送。


### 2026-11-30 观战设备录像局数与QQ质量口径（独立部分已完成）

- 已完成设备总数/双方当前前200内战局数、QQ与网页同质量配置，以及顺序扫描/预存跳过无用today扫描。原统计对局和设备其他信息保留；仅QQ重启，API/命名/采集/NapCat和隔壁共用模块未改。
- 7项最小用例已有通过记录，仅补实际新增项，旧组不重跑；真实生产device_message入口一次成功命中既有资格预存，未发QQ消息。现状数字、数据时间、耗时与证据只见CURRENT_STATE。单位差异、旧缓存质量兼容性继续交隔壁统一。
- 最后增量回滚 `/opt/ygobot/data/config-backups/qq-device-counts-20261130-215619/bot/game_counts.py`；完整回滚及前两份备份见CURRENT_STATE。LF SHA16 watch `f6d617823ce3062e`、counts `28616855fa1882b3`、service `ae1efa05acae7fbd`。设备基线已独立提交master，原7项及验收不重跑；无后台等待器。



### 2026-11-30 G1归类、质量与玩家视角统一上线并上传master

- 最新生产增量发布共用G1归类、双方筛选、质量与缓存兼容；QQ明示玩家视角，保留逐局卡片/胜负/分母和设备三文件。业务提交516723c已推GitHub master，无新分支，安卓/NapCat未动。
- 原14项及设备7项引用，仅补受影响项；四角色加载、必要health200。真实录像详情/ZIP、QQ只读档案、默认卡报和带筛选矩阵完成，筛选结果已落盘；默认HTTP证据保存失败后只补同参数读取记录，未重发默认查询。未发QQ消息；数据时间、资格变化及验证边界见CURRENT_STATE。
- 回滚`/opt/ygobot/data/config-backups/g1-shared-20261130-230531`，先合并最新生产、代码与旧格式成品配套恢复；设备三文件保留。归类/API LF SHA16 `11f71c31e36e8f6f`/`858e67c840e52cb4`。



### 2026-12-01 QQ多种命令变慢与缓存链路断点只读排查

- 续查生产确认单卡异常中止整批、抢锁/退避与资格变更后的刷新衔接不畅、QQ使用量/流向未接共用快照补写、写入False未处理及玩家超时线程继续运行；已明确原模块最小修改范围，数据/时间/边界只见CURRENT_STATE。
- 预存与单卡落盘确实存在，现场样本因成员版本变化被拒绝；使用量快照当前已恢复命中。12份相关源码与昨晚交付一致；排除构筑年龄不一致假设，不逐次伪造历史miss原因。
- 本轮无业务改动/部署/重启/测试消息/业务测试/health探针，无生产回滚。证据`workflow-results/qq-slow-20261201/cache-chain-findings.json` SHA16 `48c0b3a78969976e`，运行版本沿用现行部署。



### 2026-12-01 QQ缓存链路修复上线

- 随后只读核对定期底座清单与线上timer，补齐现状表的卡片摘要/卡报中间材料/矩阵格子/候选及本次补写、依赖衔接说明；未新增线上操作或验证。
- 按维护者明确重启授权，最新生产基线增量部署原批量异常/等锁让位、资格依赖衔接、QQ原快照补写及写入结果、真实worker生命周期与缓存免排队；只加载QQ/Web及原预热配置，采集/录像API PID保持，NapCat/安卓/口径未动。
- 原11项及语法结果引用；必要health200、QQ在线，默认和limit共用缓存入口通过。验收客户端缺请求头的403仅修正失败项；未重跑业务组、重复重启或发QQ测试消息。新预热已产底座并开始增量批，不宣称全量完成，数据/耗时边界见CURRENT_STATE。
- 回滚`/opt/ygobot/data/config-backups/qq-cache-repair-20261201-153313`，先diff最新生产，只撤本轮9代码与原unit配置，不回滚数据。合并结果SHA16 `06fc01b661fcb1cd`，源码版本及证据见CURRENT_STATE；未提交GitHub。



### 2026-12-01 预存底座清单与分层写入文档

- CURRENT_STATE §4统一维护完整清单、消费者、周期与有效性规则；原预存专题新增共用底座、局部中间材料、结果成品和基础资料的分层说明，同步专题导航。
- 仅文档，无生产操作、测试、探针或重启；回滚只撤本轮文字，运行版本保持。
- 专题LF SHA16 `8f2da8e7009e32df`；周期只在CURRENT_STATE维护，专题不重复抄写。


### 2026-12-01 QQ使用量轻量绘图上线

- 真实慢请求已命中缓存，剩余主要在出图；仅用已有Pillow替换使用量三图绘图，统计/取数AST一致，保留图义/文字/颜色/格式，无新依赖或缓存。此前JSON入口验收不代表QQ出图已快。
- 两图形分支及该文件语法通过；ygo真实缓存出图通过，未加载Matplotlib/NumPy，不含QQ发送。另纠正此前依赖内联阻塞，只补异步衔接两项，原unit后置触发原service；临时非核心让位，未新增timer或再重启业务。旧组引用，资格不绕过，验收目录失败仅补该入口。
- 备份`/opt/ygobot/data/config-backups/qq-usage-render-20261201-173716/bot/card_usage_pie.py`，先diff后仅退该文件；源码SHA16 `65fcb9b285d9453b`，结果SHA16 `77e861212b0f6ef5`。具体数据/耗时/边界见CURRENT_STATE。


### 2026-12-01 超先行转正式录像两份离线修复

- 按维护者最新指示先修好两份样本，定时服务器处理/限定超先行转正式/导出补漏保留后续；未动生产、调度、客户端、安卓或统计口径。
- 已核验旧/正式身份并保持原头、种子及牌序；第二份另按旧环境实际选卡语义转换一项响应，解决换号后候选重排造成的后续报错。记录内重放与事件对应一致；无终局原因，不声称补出胜负，详情与证据见CURRENT_STATE及原录像专题。
- 第一份通过项引用，第二份最终文件仅做必要落盘重放与播放器入口；未追加业务组、生产探针或服务重启。回滚只撤离线副本/文档，原片保留；结果LF SHA16 `9a2ef92cddaa554c`。


### 2026-12-01 服务器录像批量检测修复脚本准备；维护者重启ChatGPT前暂停

- 已授权修改部署并启动首批；最新范围为脚本自动分批重放全体保留原片、去重断点续跑，定时增量及少量抽查、自动维护先行转正式映射和旧资料，原片保留。详细验收/环境约束仅见CURRENT_STATE。
- 只读取生产并取九份最新基线到`.tmp-ops/replay-compat-module-20261201/`；未写通用模块、部署、安装timer、启动首批、重启或推送。当前请求是先稍等重启ChatGPT，恢复后从实现继续，不重做上轮两份样本验证。
- 原线上统计卡库缺正式号/脚本，不能冒充PC播放环境；后续使用独立目标资料。回滚只撤本轮准备文档；来源清单SHA16 `6431d9478444d90a`。


### 2026-12-01 上下文过长时接续新对话授权

- 维护者要求本轮换新对话，并允许今后上下文明显过长时先保存交接再主动换对话；AGENTS已记录，原任务/额度/验证边界不因换对话改变。旧对话停止实施，服务器录像脚本任务从CURRENT_STATE已保存位置接续。
- 仅规则及交接文字，无业务测试、生产写入、部署或重启；回滚撤本条规则即可。AGENTS LF SHA16 `f8d4eb420f380d0e`。


### 2026-12-01 录像自动批量检测修复模块部署；首轮等待资源

- 已部署独立自动脚本/环境归档/保守映射/原生语义闸门及timer，仅加载录像API；原片、统计、QQ/NapCat和安卓保持。首轮仍按全体保留原片去重覆盖，当前被高优先级、batch锁与I/O压力挡住，未产生首批真实重放，不宣称全面修复完成；现场、版本和下一步仅见CURRENT_STATE。
- 9项定向契约与相关源码语法通过，修改只补受影响项；旧两样本引用。必要health200及唯一真实鉴权下载200/原片字节一致，没有重复业务验证。维护者重申省额度、程序与现成本地模型优先，已记AGENTS（SHA16 `5e39f49f459b58f9`）。
- 回滚先停模块并放disabled，下载即回原片；需退API时diff后用`/opt/ygobot/data/config-backups/replay-compat-20261201-183015/bot/replay_api.py`，仅加载API。汇总SHA16 `b6948aeff89fe41b`；无新分支/GitHub推送。


### 2026-12-01 录像初始化续跑修正；首轮仍等待

- 状态查询确认实际新增检测/修复仍0；三份环境快照已完整，初始化重试仍重复扫描。只修首次初始化复用完整归档及具体中断落盘，原每日刷新/原生检测/下载与资源保护保持；最新加载观察因高优先级等待退出，未宣称首批已开始。
- 两工具语法及1个新增边界用例一次通过，旧组/样本/health/下载均未重跑。只启停本模块后台，无业务服务重启；具体状态、证据和下一步见CURRENT_STATE。
- 回滚`/opt/ygobot/data/config-backups/replay-bootstrap-resume-20261201-195919`，diff后仅恢复两工具；LF SHA16 repair `ed560b962fc6d4d8`、environment `580e7ee87fc8dfb4`。无新分支/推送；等待交程序，不追加云端轮询。

### 2026-12-01 失败抓取不再误作高优先级就绪等待

- 具体阻挡来自后台胜率底座实际持锁与排名刷新fetch_failed退避，非前台网页/QQ使用。共用precompute_state仅排除fetch_failed，真实排队和资源守卫保持；新读取已不再有高优先级等待，录像最新因I/O压力退出，实际首轮进度仍0。
- 1文件语法及1个新增双分支用例一次通过，旧组/health/下载不重跑；无业务服务重启。现状、证据、后续程序续跑见CURRENT_STATE及预存专题。
- 回滚先diff，再恢复`/opt/ygobot/data/config-backups/precompute-fetch-wait-20261201-200341/bot/precompute_state.py`，只供后续后台进程加载；LF SHA16 `a58cbc4431735685`。无新分支/推送。


### 2026-12-01 三态与防饥饿边界核对；环境初始化已完成

- 已有程序证据确认独立环境初始化成功，但实际首轮重放仍未开始。三态/共用锁仍在；静态P2尚未实现文档中等待老化及公平排队，不能把自动重试当作进度保证。近期I/O反复超门槛，现有样本不足以认定全天常态，具体状态与退出统计见CURRENT_STATE。
- 本次仅合并读取既有日志/状态、澄清调度专题与现状，无代码/参数改动、业务测试、health或服务重启。回滚只撤诊断文字，生产版本保持；后续调度/独立环境方案尚未实施。


### 2026-12-01 明确前台优先与后台安全/活性/公平；接续实施

- 维护者明确后台必须让位真实前台，但前台空闲时后台应能推进，后台P0不能冒充前台占用；授权在原三态/批锁落实安全性、活性和公平性。主交付仍含原首轮全部录像检测修复；新调度尚未实施，停点/信号线索/授权边界见CURRENT_STATE。
- 当前对话上下文长，依既有授权保存后切接续对话；旧对话停止写入/部署，timer保持。仅更新规则与交接，无新增业务测试、探针、服务重启或口径改动。
- 回滚仅撤本轮原则文字；生产版本保持。AGENTS LF SHA16 `6e86841b263e79a9`；接续不重跑已通过组，不重置额度，不新建Git分支。


### 2026-12-01 真实前台与公平调度候选通过；QQ/Web加载待同意

- 原状态/批锁内实现真实前台生命周期、等待老化/FIFO、额度消费和有界后台批次，统一6个原flock入口；11源码语法及9个隔离Linux定向用例通过。未部署或重启，已请求仅QQ/Web及原配置加载同意，旧组/health/下载不重跑。
- 原timer已有3个真实新摘要pending，因目标缺先行号及映射歧义/未核验身份，未算成功修复；首轮全面覆盖继续按预算推进，状态时间/版本/证据仅见CURRENT_STATE。
- 候选state/lock LF SHA16 `d1a933804ec2cea8`/`d34b041f1311e4e9`，候选与发布脚本在`.tmp-ops/fair-scheduling-20261201/`；未部署无生产回滚，撤候选即可，后续备份恢复范围见预存专题§12。额度仍周75%、无五小时数据，无新分支/推送。


### 2026-12-01 真实前台与公平调度上线；原录像timer续批

- 维护者明确同意后仅加载QQ/Web及原调度配置；生产预检发现遗漏drop-in，补齐到12个原入口并复用query继承FD。原9用例/11源码语法引用，只补新源码与2个锁衔接用例；必要health一次200、QQonline，采集/录像API进程保持。
- 一次新录像批次锁忙退让，无新增重放；此前程序已产生真实修复结果，首轮全覆盖仍未完成，具体进度/时间/版本/证据只见CURRENT_STATE，原timer自动按预算继续。未追加旧组/下载/业务探针。
- 备份`/opt/ygobot/data/config-backups/fair-scheduling-20261201-221159`；diff后恢复本轮12源码、移除12份95-fair.conf并按授权窗口加载QQ/Web，保留数据。state/lock LF SHA16 `d1a933804ec2cea8`/`d34b041f1311e4e9`，query工具`81ed78940d9bd0e2`；无新分支/推送。

### 2026-12-01 录像停滞修正；有界等锁与空批保留等待

- 定位到瞬时抢锁与获槽后资源退让仍消费等待额度；只修录像工具，等锁包含原总预算，空批保留老化但不标READY。原3项新增用例通过后，实际观察暴露空批边界，仅补2项通过；旧组/health/下载不重跑。
- 最终只加载录像后台service，一次原预算批次实际推进，新增结果仍为待判定；具体进度/时间仅见CURRENT_STATE。首轮全覆盖未完成，工具版本/语义复检闸门保持，原timer自动继续；QQ/Web/采集未重启。
- repair LF SHA16 `e8e97ff77a7a3117`；整轮回滚`/opt/ygobot/data/config-backups/replay-wait-20261201-225835/tools/repair_replays.py`，diff后只恢复此工具，数据保留。候选和包均同步；无Git新分支/推送。

### 2026-12-01 录像预载/fork加速上线；自然批次已有吞吐证据

- 两源码复用只读清单/卡库、逐份独立fork及新Core，收结果即时唤醒；原CPU/内存/前台/资源与原生复检保护保持。原timer空闲缩短、同预算条数上限放宽，不增timer或统计实体。
- 4项新增契约和修复/缺卡/修复原生报告对照通过；首组仅补未通过的2项驱动依赖，旧组/样本/health/下载不重跑。初次加载I/O让位，随后自然有效批次已有进度与内存证据；具体数字及低置信度新ETA只见CURRENT_STATE，全库检测/修复未完成。
- 两源码/96覆盖项备份`/opt/ygobot/data/config-backups/replay-speed-20261201-233008`，timer备份`/opt/ygobot/data/config-backups/replay-idle20s-20261201-233325`；diff后只退本模块，数据保留。LF SHA16 compat `d756faf8a742e75d`、repair `1430697a976bd36f`，包同步；未重启业务，无Git分支/推送。

### 2026-12-01 授权本地PC分担；WSL同引擎预检完成后接续

- 维护者要求把部分首轮交本机，当前优先交付变为可控一批离线检测/修复与核验回传；原完整覆盖/语义闸门/正常业务保持，不扩为通用分布式调度。只做硬件、WSL和Linux引擎依赖预检，结果与停点见CURRENT_STATE。
- PC可用现成Ubuntu24 WSL，未取原片、未安装导入/租约工具、未跑本地重放或回传；服务器原timer保持。上下文长，按既有授权接续，旧对话停止实施，不重跑旧组、不重置额度。
- 无生产回滚事项；撤本轮准备文字/预检即可。预检文件LF SHA16 `6cf8afd4c6b96412`，运行源码版本保持上一条；无Git分支/推送。

### 2026-12-02 本地PC首批检测修复与回传复用完成

- 按维护者最新优先级实际导出未处理原片，以WSL同一Linux引擎/工具/环境调用既有worker，先小批端到端再程序推进本批；逐份核验回传并实际命中修复副本，真实计数与时间只见CURRENT_STATE，整库首轮仍未完成。
- 5项助手新用例及语法通过，旧组/旧样本/health/下载不重跑；清理暂停模块遗留READY预约。原timer保持，限时租约已释放，无QQ/Web/采集/API重启；身份不符、不能证明语义或损坏副本不发布。
- 备份`/opt/ygobot/data/config-backups/replay-pc-20261201-235815`；diff后释放租约、撤97覆盖项并daemon-reload，保留数据/原timer。helper/97 LF SHA16 `6dfae1d0051bc912`/`e4af682fdcbe68ca`，原五工具未改；无Git分支/推送。


### 2026-12-02 历史版本逐录像证明与本机自动续批

- 按维护者“继续交本机并修改、人工最多两小时省额度”落实，02:40 +08:00提前交脚本自行运行，不再云端守候；已检测与已解决分开。保留全局身份/脚本冲突，仅唯一身份/属性候选经过全部历史源参照一致、原转换与写出副本独立原生复检才发布；真实原生执行增量与未解决数只见CURRENT_STATE。
- 两核心工具真实指纹更新，PC/生产同Linux引擎；已有成功全部复检保留，本轮回传全部发布，无重复计账。新增定向用例/语法及一次新修复共用下载选择通过，旧组不重跑。无人客户端已独立运行，按有界小批/断点/租约继续；真实阶段见本机状态文件，未解决仍未解决，无业务重启。
- 核心备份`/opt/ygobot/data/config-backups/replay-native-versioned-20261202`，helper备份`/opt/ygobot/data/config-backups/replay-pc-continue-20261202`；diff后核心与current/mappings配套回退，停止续批保留新版紧凑导入账助手/数据/原timer。LF SHA16 repair `fb5ebff310966155`、refresh `87e295f27ccbbbe3`、helper `5a9dcc96b97488be`；tool `526edfd7b95678ff`。周77%→78%，无五小时数据，无Git分支/推送。

### 2026-12-02 工作区统一额度/时间纪律；冻结候选接续

- 维护者明确所有工作区对话均避免无必要测试/检查，已写AGENTS§2.5；此前已许可主动接续，本轮保存后旧对话停止实施。人工截止仍11:11:35 +08:00，周78%→79%，换对话不重置。
- 最终原生tool`91358b0c25d4ad86`已冻结，迁移与汇总脚本已在独立后台运行，精确阶段/进程/已通过18项用例与后续见CURRENT_STATE及`.tmp-ops/replay-rootcause-20261202/handoff.json`。禁止重复启动、重跑旧组或反复轮询；只处理新异常、原定发布验收并收尾，无业务重启。
- AGENTS LF SHA16 `bf38bbd8966b4b91`、helper `790d831d5a220fda`。助手备份及候选整体切换回滚见CURRENT_STATE/专题；保留原片/副本/断点/原timer，无Git分支/推送。尚未宣称全部修复或最终候选已上线。


### 2026-12-02 QQ单卡胜率预存拒用只读诊断

- 按维护者提问定位真实请求：结果已发送确认，慢在缓存未命中后的现算；基座年龄有效，但检查时资格版本不兼容，现场结果写档案亦被rank_membership拒绝。完整耗时、比较边界与待办见CURRENT_STATE及单卡胜率专题。
- 仅复核既有日志、相关代码和小型元数据；未重跑统计/测试、未发消息、未改生产或重启。代码版本/SHA保持，生产无回滚事项；本机仅保存脱敏证据与诊断文档，不推Git、不介入录像任务。


### 2026-12-02 预存治本与其他基座审计已上线

- 按维护者要求修共用排名并发/迟到与核验时间、实际资格版本、原子发布、原依赖接续和退出预约；确认资格/胜率/卡报/矩阵同类，其他底座按自身范围审计。主交付及边界、证据和版本清单见CURRENT_STATE及调度专题，不介入录像/安卓/NapCat。
- 维护者明确允许立即部署重启后，备份diff并于无在录窗口统一加载QQ/Web/采集，QQ在线、必要health200；一次QQ补算/四节点/档案落盘及HTTP默认/limit5复用通过，旧测试/健康/已通过QQ流程未重跑，未发测试消息。首次HTTP脚本漏内部头被403拦截，只补调用继续剩余项。包SHA16 `48e6a798be257158`；回滚`/opt/ygobot/data/config-backups/cache-coherence-20261202-105253`成套文件，先diff并保留数据与其他任务。周80%→81%，无五小时窗口，无Git分支/推送；精确版本/耗时与证据只见CURRENT_STATE。

### 2026-12-02 未解决录像继续修复；验收统一为完整正常播放

- 尚未完成整体发布/唯一入口验收；永久PC接续与真实阶段只见CURRENT_STATE。维护者重申检测/修复/上传交本机，首批量大分批断点续办；13:14:03 +08:00人工截止不重置，周起点81%、阶段82%，工具最新周读数0%（不延时），无五小时读数。
- 修本轮暂存输出权限、当前旧成功资格核对及计划后新增缺项接续；只补新增原生输入，已通过批次/旧用例/既有包直接复用。变更辅助文件语法与实际断点恢复证据见CURRENT_STATE及workflow-results/replay-unresolved-20261202，无业务重启。
- 回滚/备份实际状态见CURRENT_STATE：/opt/ygobot/data/config-backups/replay-unresolved-native-20261202（预定，未取得成功commit证据）；两核心/helper/results/progress成套，保留原片/成品/断点/原timer及此后新增成果。
- tool `497e64ed0be8b14b`，compat `38d69df2b49085eb`、repair `f092c7aead87abb8`、helper `17bfe339f4a0262e`；不改统计/安卓/NapCat，无Git分支或推送。

### 2026-12-02 继续修复剩余录像；两小时人工后交本机续跑

- 保留维护者人工两小时与绝对截止，新旧范围/数量/真实发布状态只见CURRENT_STATE；本轮已形成有证据的新成品，集中处理链菜单/唯一效果描述及隔离源缺项，未重跑旧成功/旧批/health。
- 独立生成器源码与SHA、未修改497原生验证器的完整播放/全部响应/事件轨迹证据和本机交付断点保留于`.tmp-ops/replay-508-20261202/`；真实tool `497e64ed0be8b14b`，两包SHA16 `d9500544ad9e3919`/`780bbd3e83cf4c06`。真实原仓库历史身份闭包经现有资格器内存视图核验，不改全局缓存，私有身份上下文单列，不把新生成算法冒充旧tool。
- 成品经现有PC契约、P2公平槽与batch.lock增量导入，程序等待旧497发布后执行；生产备份及回滚见CURRENT_STATE，不改旧候选/原片/统计/安卓/QQ登录/NapCat，不重启业务，不建分支或推送。新失败仍未解决，不补猜新增选择。
- 源码语法、必要新增边界及受影响失败原生验证完成；已通过结果复用。一次无新增输入的退休源路径误重复失败组，已记账并停用；不再新开试验/补测。归档缺失/网络失败不当作原片损坏，剩余工作与截止交接见本轮handoff.json。

### 2026-12-02 公开统计免费安全防护；主机层已加载

- 维护者要求保留公开分享；复用已有HTTPS/证书/自动续期，补旧网页HTTP跳转、引用保护/nosniff，保留watch/replay/8443接口与既有限流；SSH禁密码、保留root密钥。只reload nginx/ssh，业务PID保持，不改统计/安卓/NapCat或并行录像/单卡任务。
- 配置语法、必要health及公开首页/安全边界验收通过；当时无有效分享链接，未宣称筛选查询全流程，未重跑业务测试。主机证据与云侧登录缺口只见CURRENT_STATE及公网安全专题。
- 回滚先diff最新，仅退本轮两sites-enabled配置和新增SSH drop-in，保留密钥会话后校验/reload；备份路径见CURRENT_STATE。SHA16：8787 `b4ab64d14eab89eb`、443 `d4f2cd1560218c881`、SSH `801bc88927993c81`；无Git提交/推送。

### 2026-12-02 所有预存旧结果优先已上线；多对话协作规则固化

- 维护者明确旧预存优先并授权立即部署重启，已按最新基线diff/备份，在原批锁、前台保护和无在录窗口统一加载QQ/Web/采集；QQ在线、必要health200。实际版本、耗时及发送确认只见CURRENT_STATE。
- 原语法/定向用例复用，仅新发布助手做必要语法；一次QQ旧档案处理/合并排版及HTTP默认/卡组筛选均复用旧代际，保留原资格/数据时间。未发QQ测试消息、未重跑统计或旧测试组。包SHA16 `1a562df89ba94277`，证据见workflow-results/qq-card-winrate-1430-20261202。
- 回滚`/opt/ygobot/data/config-backups/stale-precompute-20261202-151402`：先diff最新生产，仅退本轮清单源码并在获准窗口加载对应角色，保留数据、缓存及其他对话成果。不动安卓/NapCat/网安配置/录像源码，无Git分支、提交或推送。
- AGENTS§2.4要求所有对话识别并行任务、职责/文件/资源边界及共享文档局部合并，LF SHA16 `ee4e3e4b2d0887c8`；最新读旧规则同步AGENTS/LOGIC_FREEZE与原专题。

### 2026-12-02 录像按开局时间寻找官方版本，常规PC客户端接续同类失败

- 第三批成品及逐份证据已保存，真实数量和发布状态见CURRENT_STATE；原生验证器SHA16 `497e64ed0be8b14b`，批包 `9144f4a7ef42411a`。
- 录像专题登记判据、处置与拒绝条件，普通PC客户端增加官方版本查找、同源去重、断点与收取新失败。四个客户端文件指纹见 dated/handoff.json。
- 实际失败代表、现有资格器和离线边界已记录；线上完整闭环等待既有迁移，按第三批before-import定向回滚。人工截止后仅保存本次交接。

### 2026-12-02 录像客户端规则、历史发布配置与按证据自动续修

- 复现客户端读卡规则和录制期 server_clear 脚本配置，新增同卡实例、区域选择及已验证副本复用。逐份证据和交付数量见 CURRENT_STATE 与录像专题。
- 两代验证器按实际指纹分开回传，六批均有生产逐项结算；当前验证器 SHA16 `8dede42844376737`，完整交付包 SHA16 `fc70bef0b80a259b`。常规 PC 从既有断点续跑。
- 回滚先核对来源，按批次 before-import 与 replay417-client-reader 备份处理；原片和其他对话内容保留。

### 2026-12-02 磁盘清理补已结算回传包，保留录像证据

- 按维护者要求补独立清理脚本，复用原P2公平批锁/前台/资源守卫，按完整接收、全部结算、包身份及解包证据回收运输副本；活跃租约/旧回执保留，批次目录和逐份JSON不删；修正普通暂存文件漏清。
- 一次语法、12项新增安全用例及一次生产实际清理/入口通过；现状与证据只见CURRENT_STATE。安装LF SHA16 `74f51237dff2f486`，cron未改，四业务PID保持，无Git提交/推送。
- 回滚先diff线上最新，仅恢复`/opt/ygobot/data/config-backups/disk-cleanup-20261202-220111/ygobot-disk-cleanup.py.bak`并保留root:root/0644；无需业务重启，不恢复已回收运输包，业务成品与解包证据保持。

### 2026-12-02 本机重启后登录接续录像流水线

- Windows 登录触发任务已登记为 Ready，使用普通用户与现有客户端；断点阶段及实际重启验证状态见 CURRENT_STATE。客户端 LF SHA16 `eb3b8b4f8c1a5d38`。
- 回滚仅禁用 `Ygobot-Replay-PC-Resume`，保留当前进程、批次状态、原件及服务端导入记录。

### 2026-12-02 云侧免费防护核验；智能体试用未启用

- 登录后核验实际实例安全组、SSH来源白名单和目标IP的DDoS基础防护正常；原规则保留，清洗触发阈值不冒充最大防护能力。精确现状/来源及边界见CURRENT_STATE与公网安全专题。
- 维护者询问余额提醒后放弃试用，核验智能体页面为免费版/未启用防护，未代下单或创建提醒，关闭购买页；历史异常登录告警未忽略/加白，详情导航被浏览器安全检查拦截，未绕过。
- 本阶段仅浏览器只读与文档，生产无新增变更/重启，无新增回滚；主机版本沿用8787 `b4ab64d14eab89eb`、443 `d4f2cd1560218c881`、SSH `801bc88927993c81`，备份/回滚见CURRENT_STATE。旧主机验证直接复用，无Git提交/推送。

### 2026-12-03 录像内存预算、已结算证据压缩与到期生命周期

- 按“期待治本”修现有运维worker：去父进程全卡库预加载、回收回调循环，子进程从unit余额扣算内存，超预算如实pending并交原PC队列；冻结原生验收不改。材料维护只压已结算无租约证据，首次覆盖后还须原片及主库索引均无引用才到期回收；原cron预算/守卫保留，改为每10分钟尝试。当前版本、真实资源和待完成回收/备份只见CURRENT_STATE。
- 原8组定向与一个待修原件前后对照通过；吞吐/索引保护仅补实际受影响项。初次加载发现冻结worker软链依赖，已固定更新前原件恢复真实指纹，窗口核对无数据改写；一次实际压缩与共用副本选择器通过，未重放旧成功/重启业务。PC旧进程不在且无STOP，只触发原任务从import断点恢复，不把examined冒充published。
- 最终SHA16：worker `60047212830e31dc`、PC helper `853a2b726879104d`、清理 `6df763df3858bdf2`、cron `3f643d31ba26dc84`。回滚按CURRENT_STATE两层备份先diff；保留gzip读取及真实冻结原件，完全旧helper须先有界恢复明文。证据`workflow-results/replay-resource-root-20261203/`，无Git提交/推送。

### 2026-12-03 录像客户端导出中断诊断

- 从实发源码、批清单、归档结构与两次错误核定故障链。登录已自动恢复，导出在验证器源码符号链接及未封口的输入包处先后中断。现行生产助手 SHA16 `853a2b726879104d`。
- 仅在内存副本复现续包报错，保留所有原片与回执。处置条件及证据见 CURRENT_STATE 与录像专题，本次无程序或生产数据回滚项。
