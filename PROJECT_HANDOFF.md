# 项目交接（滚动日志）

> **现状看 [`docs/core/CURRENT_STATE.md`](docs/core/CURRENT_STATE.md)**，不要在本页找“现在是什么”。
> 本页只保留最近 10 条改动，每条 2–4 行；详细做法进对应 `docs/topics/`，历史流水进
> [`docs/wrapup/HANDOFF_ARCHIVE_20261123.md`](docs/wrapup/HANDOFF_ARCHIVE_20261123.md)。
>
> 维护规则：一次变更 = ① 改 `CURRENT_STATE` 的现状表/版本；② 改对应 topic 的细节；③ 在本页顶部加一条（含日期、验证、回滚、sha 前 16）；
> ④ 不再往 `docs/INDEX.md` 或本页堆新闻。超过 10 条时，把最旧的移进归档。

## 现在是什么

现状、缓存、定时器、版本和待办统一看 [`docs/core/CURRENT_STATE.md`](docs/core/CURRENT_STATE.md)。本页只记最近改动，不重复状态表。

## 最近改动

### 2026-11-30 11:31 线上成果同步 GitHub 与单卡胜率标题

- 维护者确认全部线上改动有用并授权上传 GitHub `master`；以线上最新文件整理源码、部署配置及现行文档，不含数据、备份、凭据与安卓代码。
- 验证：166 个源文件 LF 摘要核对一致；77 个 Python 文件 py_compile、5 个 JavaScript 文件 node --check 通过。本轮复用既有业务验收，不重跑全量测试。
- 追加标题「使用胜率较高卡组」→「这张卡好打的卡组」，只改文案。经明确同意、无录制时仅重启 QQ，online、三服务 active、健康 200；Web/采集 PID 未变。
- 文案版 LF SHA16 `6ce985847468b769`；回滚恢复 `data/config-backups/card-winrate-label-20261130-113052/card_winrate.py`，经批准仅重启 QQ。GitHub 回滚按主题 revert，不直接覆盖生产。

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
### 2026-11-30 10:12 启动事实同步按版本跳过，重启从 50 分钟降到 3 分钟

- 定位：重启后 `sync_replay_facts` 的签名缓存为空，逐场重解析 5.3 万场（CPU 57%、读 15G、写 2G、48 分钟），并与清理争锁报 `database is locked`。实测 `stat_games` 53,403 条全部 `report_version=4`、缺 0。
- 改动：`store.fact_versions()` 一次取版本表；`sync_replay_facts` 跳过 `report_version>=VERSION` 的场次，缺行/版本落后照常导入，`YGOPRO_FORCE_FACTS_RESYNC=1` 可强制全量。未加表、未改 schema。
- 验证：py_compile；`active_observations=0` 重启 collector（1638290→1646995）；10:08:22 索引完成、10:10:05 写出「保留期批量清理完成，下次约 1059 分钟后」；wchar 94MB/3 分钟（旧 2.0GB/41 分钟未完）；`stat_games` 53,403/版本 4 不变；三服务 active、8787/8788=200。
- SHA16 新 `cc7b19870cba16c5`/`78b14f1aacb8c059`，旧 `1e34bda8b48159d9`/`50fd702dc149e1ab`；备份 `data/config-backups/sync-skip-20261130/`；回滚恢复两文件后经同意重启 collector。只改 `store.py`/`service.py`，未碰 `card_winrate`/UI（隔壁会话）。

### 2026-11-30 09:36 保留期改每日 03:50 批量清理（先删后算）

- 维护者选 B：删除从「逐条到点、≤60 秒轮询」改为每日 03:50 一批，排在 04:08 起卡报等预存之前；对外仍按 28 天过滤，实际窗口 28~29 天。`retention_policy.py` 新增 `next_daily_sweep`，`cleanup_loop` 改按它计时，进程重启先补跑一次并写日志。
- 验证：服务器 py_compile；五个时刻用例均落到下一个 03:50；`active_observations=0` 时重启 collector（970561→1638290），active、8787/8788=200。重启触发既有 `index-collector` 全量重导入（5.3 万场，>45 分钟仍在跑），首轮清理因 `database is locked` 每 60 秒重试，日志行待确认。
- 新 SHA16 `01926b86b90845d6` / `50fd702dc149e1ab`，旧 `f156872e646564fa` / `dd04b72b6a769482`；备份 `data/config-backups/retention-daily-20261130/`；回滚恢复两文件后经同意重启 collector。首次真实批量删除预计 12-02 03:50。

### 2026-11-30 09:06 磁盘清理：删旧快照 + 自动清理规则扩展

- 维护者要求执行 A 档并自动化：删除 11-02~11-06 手工整库快照、两份额外 `bot-before-*`、`side-inference` 迁移残留、`wrapup-20261122` 回滚备份与 pip 缓存，共约 3.9G，根分区 76% → 65%（可用 9.3G → 14G）；保留每日 gz、`bot.sqlite3`、replays、卡图，`/root/.cache/ms-playwright` 681M 暂留。
- `tools/cleanup_disk.py` 扩成规则表：`/tmp` 矩阵副本 18h、备份中间文件 48h、`/tmp/ygobot-*` 7d、`bot-before-*` 7d、`cache/*.migrated-*` 7d、`config-backups` 60d（磁盘 ≥80% 时 14d）；保留 `max(mtime,ctime)` 与 `fuser` 检查，无删除时静默。
- 验证：服务器 py_compile；`/tmp` 沙箱 + 平移时钟 6 删 4 留、二次运行静默；安装后删除 8 天前 `/tmp/ygobot-sync-20261122-215501`，cron 包装 rc=0；未重启服务，8787/8788=200。
- SHA16 `d880fea4cd15ec57`；备份 `data/config-backups/disk-cleanup-20261130/`；回滚恢复其中旧脚本为 `/usr/local/sbin/ygobot-disk-cleanup.py`（root:root 644），无需 daemon-reload。

### 2026-11-30 09:03 单卡胜率合并成一条聊天记录、差值后补样本数

- 维护者要求：`单卡胜率` 原来「使用」「起手」两条连发会刷屏，合并成一条聊天记录；每行的「差」后面再写两臂样本数，形如 `（样本数：11|2）`。
- 改动：`_card_winrate_pages` 改为返回带 `forward_cards` 的 CardReply（两个节点，标题与正文不变），合并转发失败仍退回逐条发送（与改前一致）；`_card_query_reply` 的卡片资料段优先取 `forward_cards`，`卡片` 内部仍是两条独立节点；`card_winrate._table_lines/_section_lines` 在差值后追加 `（样本数：胜+负|胜+负）`（与胜率同分母，平局不计）；慢命令提示改为「约几秒；完成后合并为一条聊天记录」。口径、档案、缓存与发送队列均未改。
- 验证：两文件 py_compile；本地专项新用例通过，`test_card_winrate` 候选与改前基线同为 5 项既有格式用例失败（未新增失败），服务层 15 项中 13 项通过、另 2 项为用例环境问题（缺 `test_bot` 路径、未注入 `card_extras`）；生产以 ygo 身份读真实档案渲染，`forward_nodes=2`、每行带样本数。仅重启 `ygo-qq`（1543361→1632106），state=online、NapCat 已连接、Web/采集 PID 未变，健康 200。
- LF SHA16：`card_winrate 5a797b6c4ede2dd7`、`service dd04b72b6a769482`；备份 `/opt/ygobot/data/config-backups/winrate-forward-20261130-0902/`（两文件原件）。回滚恢复两文件、`chown ygo:ygo`，经批准仅重启 QQ。

### 2026-11-29 23:40 暂停等待+重试推广到全部后台预计算

- 按维护者「都推广」要求：deck-options、qq-card-snapshot、qq-card-winrate、qq-profile-daily/refresh、qq-winrate-basis 六个 unit 改为 flock -w 600 -E 75 + Restart=on-failure/RestartSec=120s/StartLimitIntervalSec=0（同 unit 不并行、新 tick 合并顶替）；roster、query-precompute、eligible-civil200 只加重试不套 batch.lock（roster 不能排在 1 小时长任务后；后两者工具自带锁）。
- 工具退出码 0→75：deck_options 守卫跳过、eligible 守卫/锁/错误/慢、query_cache 锁忙、qq_card/qq_profiles 守卫中断；预算到期仍退出 0（不算失败）。卡报 min10 超时 180s→900s（负载下全量扫描需约 6 分钟，短超时白烧还丢活）。
- 冲突处理：推送前发现 precompute_qq_card.py 被隔壁会话还原（8125→8004B、保留 11-24 mtime），以其线上版为底重做，对方删除的 payload/schema 校验两行原样保留。
- 验证：五文件服务器 py_compile、九 unit systemd-analyze verify 通过；卡报循环实测矩阵 23:18、200:200 23:07 已落盘，min10 因负载多次退 75 后自动重试（新 900s 预算）。未重启业务服务。
- 新 SHA16：deck_options `d966cd13a0444e2c`、eligible `1d039f406c3a2ac0`、query_cache `3cfd9d9f4aeeb166`、qq_card `bcc1e18316c2355a`、qq_profiles `eed3f148f94f3984`。备份 `/opt/ygobot/data/config-backups/precompute-retry-rollout-20261129-2335/`；回滚恢复工具原件、删除九个 90-retry.conf、daemon-reload。

### 2026-11-29 23:25 单卡胜率反向臂与网页对照上线

- 维护者批准网页与 QQ 同步增加反向臂。QQ 两条消息改为表格式：标题样本量（<200 标“样本量少”）、范围/基准、两臂+pp 差（始终计算，无有效局写 —）、卡组段同列；去掉注、数据时间与整局口径。网页保留整局，新增「没抽到/没使用」两行。
- 隔离真实数据、rates 夹具、py_compile 通过；生产 Web card-metrics 返回新指标，灰流丽档案重建 67 秒/4,039 字节并渲染通过。仅重启 Web/QQ，健康 200、NapCat 在线；22:35 按实际群输出把“样本少”从差值列移到标题并重启 QQ。
- LF SHA16：card_winrate `823b7c85930b49ef`、card_statistics `75eee38904a5510a`、js `fb6d097004eb5437`、qq_card_cache `f5d5e017b91c89ac`；备份 `data/config-backups/card-compare-20261129-231646`。旧档案 schema<2 改按未命中处理，首次查询实时补算并写回；决斗者之力重建 71 秒/3,808 字节后新版式通过。预存工具因另一会话在改预存机制已回退，未动定时器；回滚恢复四文件并重启 Web/QQ。
- 前200卡号清单扩到 937（top_codes 401 + 新增 536）；按维护者要求改为全自动增量：每 2 小时 :23 起跑、单批 15 分钟，锁忙或资源守卫触发时进入等待（退出 75，3 分钟后自动重试），到预算同样等待下一批，完成后停止。首批升级 4 张常用卡（42141493/10045474/97268402/23434538）；drop-in `50-2300.conf` + `91-auto.conf`，备份 `winrate-auto-20261130-000421`。
- 预存调度统一规格：三态（就绪/运行/阻塞）+ P0–P2 优先级 + 指数退避 + `data/cache/precompute-state/` 状态账本；QQ 卡胜率 P1（Nice 10 / IO 6，3→30 分钟）、锁忙由 `precompute_lock.py` 写 `blocked/batch_lock_busy`（00:23 实测自动等待）、卡片快照 P0 已接入。定时任务已切到 `tools/build_card_winrate_all.py` 批量构建器（预载构筑+分块 facts+复用摘要）；灰流丽/决斗者之力完整 payload 与 collect 逐字段 **0 差异**，单卡 42–77 秒、3 张 203 秒，热门优先、跳过 24h 内 schema2，按增量批次跑。详见 `docs/topics/PRECOMPUTE_SCHEDULING_20261130.md`。
- 预存统一改为增量分批，已写进 `AGENTS.md` §3.3.1（维护者 2026-11-30 确认）：所有预存/预计算有空跑一批、忙或到预算即停，不追求一次性全量。

### 2026-11-29 23:15 卡报预计算改为暂停等待+重试（跳过丢活修复）

- 页面默认 min10 成品 11-28 20:09 后每轮 2 小时预计算都被守卫跳过（00:08/02:14/08:08 io、18:11 load、20:08 mem、22:08 load），TTL 8h 过期后默认查询走实时；22:24 实时计算又因资格快照前 100 成员漂移被拒、回退全量源扫描 426s 超 300s 预算 → 503。旧实现 min10 被守卫挡下即无条件退出 0，一轮错过等 2 小时。
- 改法：precompute_card_report.py 所有「守卫/暂停/锁/错误」退出码 0→75；min10 与 200:200 同享「成品过期按请求端阈值放行」；主/force 两 unit 加 90-retry drop-in（flock -w 600 -E 75、Restart=on-failure、RestartSec=120s、StartLimitIntervalSec=0），同 unit 不并行、新 tick 自动合并顶替，与 deck-pie 75-wait-retry 同模式；force 纳入 batch.lock 单槽。
- 验证：服务器 py_compile、systemd-analyze verify 通过；23:01 启动后等锁 22s、guard_override 放行 200:200（361s 落盘），min10/矩阵因 io 78/load 4.6 退 75 进 auto-restart 每 2 分钟重试；min10 待后续轮次落盘。
- LF SHA16 `e1fc17fc962ff674`；备份 `/opt/ygobot/data/config-backups/card-report-defer-20261129-2325/`；回滚恢复工具原件、删除两个 90-retry*.conf、daemon-reload。未重启业务服务。详见 [网页观测专题](docs/topics/WEB_PERF_OBSERVATION_20261112.md)。

### 2026-11-29 22:14 当月历史翻页上限 8→16 页上线

- 维护者批准仅重启 QQ。WL无泪 11 月 461 局超过 8 页/400 局上限，触发“未能完整取得历史”；线上 trace `fdb54bb0bdad` 第 1–8 页全部成功、没有第 9 页。
- 线上部署文件实测 4.5 秒返回 489 局、胜率 64.62%、分数 1596.35、排名 9；本机旧上限复现原报错、新上限完整返回；461 局与月初边界用例、`py_compile` 通过。仅重启 `ygo-qq`（PID 1042470 → 1521458），NapCat 在线，健康 200。
- LF SHA16 `84d53eaf6ada9d49`；备份 `/opt/ygobot/data/config-backups/monthly-cap-20261129-221439`，回滚恢复该文件后经批准仅重启 QQ。证据 `.tmp-ops/monthly-history-cap-20261129/`。

