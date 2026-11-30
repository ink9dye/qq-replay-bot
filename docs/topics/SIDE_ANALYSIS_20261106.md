# Side 分析（玩家排行入口 / 对战矩阵入口）

2026-11-06。状态：**离线候选，未部署、未重启、未加载生产**。本文件说明两个只读入口的口径、矩阵集合定义、接口、验证与部署依赖；Side/构筑/命名/排序算法未改动。

> 2026-11-09 增补：QQ `换备` 与网页默认「最近5场」使用新接口 `/statistics/api/side-recent`（当前构筑 × 对手前6 × 每个对手最近5场，先/后攻分列），口径见 [`DECK_BUILD_SIDE.md`](../core/DECK_BUILD_SIDE.md) §2.6；本文的 `side-analysis` 聚合口径保留，供「全部历史」和矩阵使用。

## 1. 入口与复用

| 入口 | 路径 | 过滤方向 | 展示 |
|---|---|---|---|
| 玩家排行 → 构筑 | `/statistics/build?player=...` 新增「Side 对阵分析」面板 | 玩家 + 对手卡组（可选「全部对手」） | 逐场明确换入/换出、频次与单场张数、支持玩家数、有效分母、未计入原因；既有算法 Side 候选单独显示 |
| 对战矩阵 → 格子 | `/statistics/matrix` 格子展开新增「Side 换边证据」 | 我方（行）卡组 + 对手（列）卡组，方向固定行 → 列 | 双方各自的明确换入/换出、样本分布、逐场证据；按需点击「分析本格换入 / 换出」 |

两个入口共用 `bot/statistics_side_analysis.py` 与 `GET /statistics/api/side-analysis`，没有新建独立平台、表、缓存文件或后台任务。

## 2. 矩阵集合定义（本次重点校正）

- 矩阵 Side 的资格集与现有矩阵/矩阵格子一致：`eligible_views` + `statistics_rank_scope` 的 `self_range`/`opponent_range` + 实时录像来源检查。
- 前 100：当前官方/榜单名单；前 200：按现有规则逐个核验官方名次（`ranks_for`），未核验、待核验或范围外**不计入**，不当作已满足。
- 只有双方都通过本次范围资格的小局才进入候选；方向先用“行视角卡组 + 对手当场卡组”匹配（与 `statistics_matrix` 的格子一致），再按同一 `session_id` + 同一双方玩家归场；同一场的其它局只用于换边比较。
- Side 以场为单位；矩阵格的视角数可能大于 Side 场次数（同一场多局、或方向匹配但无法可靠关联到场的视角）。差额以 `unassociated_views` 和 `sample.excluded` 明示，不按时间补猜。
- **不放宽范围扩大样本**；不足时如实显示证据不足。
- 矩阵入口**不计算玩家全历史 `infer_side` 候选**；算法候选只在玩家页展示，避免把历史数据当作本格结论。

## 3. 证据口径（固定，不另造）

- 逐场证据直接调用 `statistics_build_detail.swap_changes`：只比较**同一场第 2/3 局对第 1 局**的主卡+额外；不链式比较。
- 玩家页的推断候选直接调用 `statistics_build_detail.infer_side`（当前冻结的算法、参数、证据规则）；不设“取前 N 名玩家”的上限（玩家页只有一位玩家）。
- 直接记录的 Side 作为独立证据单列：它只能说明当时 Side 内容，**不表示换入/换出方向**，不当作逐场换边证据。
- 未知不当作“没有换牌”：缺唯一首局、局次冲突、场次未可靠关联、身份不可靠、卡表不完整的场次单独计数并显示，不进入有效分母。

### 3.1 统计单位与去重

- 单位：**场**（同一 `session_id` + 同一双方玩家）。内战按玩家-场次分别作为我方，单位明确为 `player_side`。
- 同一场多局同一张卡取各局新增/减少的**最大张数**，不跨局相加；`observed.added[].copies` 是“单场张数分布”，`sessions` 是“出现该方向的场次数”，`players` 是“支持该方向的玩家数”，三者分开表达。
- 频次 = 出现场次 / 有效场次；有效场次只要求唯一可靠首局 + 至少一个换边局，且首局与参与比较的换边局主卡+额外完整。缺中间局次时仍按已观测局汇总，并显示缺局数；缺局不表示没有换牌。
- 场次频次可能被同一玩家多场放大；支持玩家数单列，避免把高频玩家习惯当作普遍结论。

### 3.2 排除原因（`sample.excluded`）

`missing_first_game`、`ambiguous_sequence`、`identity_unreliable`、`partial_build`、`missing_build`、`pair_conflict`、`no_later_games`、`unassociated`。另有 `unassociated_views`：方向匹配但没有唯一 session/双方关联的有效视角；`seat_filtered`：被实际先后攻筛选排除的方向匹配场次。两者都不做时间补猜。

### 3.3 投入率与使用后胜率

- **投入率按场**：分母为 `valid_outcome_sessions`，即换边证据完整、该场至少一个“首局可靠 + 换边比较完整 + 该换边小局胜负明确”的有效换边小局的场次；分母包含“该场明确没有换入这张卡”的场次。分子只计这些有效换边小局中该卡被明确换入的场次数；同场多局不重复计场；单场张数分布另列。
- **使用后胜率按小局**：只取“该卡相对首局被换入的那个有效换边小局”，且该小局 `used=1`；该小局胜负明确是进入有效集合的前提。使用 `card_statistics.win_rate` 的既有胜率/平局公式。整场胜负、未换入该卡的小局、明确未使用的小局都不进入分母。
- **不能借用同场另一局**：第 2 局胜负明确但未换入 A、第 3 局换入 A 但胜负未知时，该场可作为有效场次（由第 2 局取得资格），但 A 不进入投入分子、支持玩家数、张数分布或使用后胜率；A 只在 `observed.unknown_outcome` 单列。
- **使用状态**：`used=1` 是正向使用证据；`used=0` 只有在 `usage_complete=1` 时才算“明确未使用”；否则 `usage_unknown_games`，不当作未使用，也不进入胜率分子/分母。
- **明确胜负**：所有相关小局胜负均未知的场次仍可用于逐场换边证据，但不进入投入率/使用率分母；`sample.outcome_unknown_sessions` 单列。使用小局胜负未知时只计入 `used_unknown_outcome_games`，不当作负。
- **张数/支持玩家/最近出现**：正式指标都来自同一有效换边小局集合；胜负未知的换入证据单列，不混入。
- **实体卡边界**：若首局已有该卡、换边只增加张数，`used=1` 只能证明该卡号在该小局被使用，不能证明用到的是新换入的那一张；页面明确此边界，不做实体卡追踪或推断。
- **等价卡**：换边差量与使用事实都按既有 `card_identity` 归并后的 canonical code 匹配；不新增使用判据。
- 每张换入卡输出：`investment.sessions/denominator/percentage/copies/players` 与 `usage.side_in_games/used_games/used_known_games/used_unknown_outcome_games/explicit_unused_games/usage_unknown_games/win_rate`。

### 3.4 矩阵格的样本复用

矩阵格先算出的候选样本会在本进程保留 120 秒，并返回一次性 `side_token`；Side 按需请求带上 token 时直接复用这批样本，不再扫全库、不再重复排名核验。token 最多 16 个、只在内存、不写磁盘；过期或缺失时回退到完整矩阵查询。该优化只复用同一格的候选集合，不改变矩阵/Side 口径。

## 4. API

`GET /statistics/api/side-analysis`（需本机/分享统计会话，GET only）

| 参数 | 说明 |
|---|---|
| `mode` | `player`（默认）或 `matrix` |
| `player` | player 模式必填，≤128 字 |
| `deck` | matrix 模式必填：我方/行卡组 |
| `opponent_deck` | 可选：对手/列卡组；player 模式为“面对该卡组” |
| `algorithm` | 仅 player 模式有效；matrix 固定只返回逐场观测（历史候选不参与矩阵） |
| `first` | `all`/`first`/`second`：玩家页按该玩家首局实际先后攻筛逐场 Side；矩阵按行玩家 A 的实际先后攻（对手侧也看 A），与矩阵格一致 |
| `cell_token` | 仅 matrix 可选：矩阵格返回的同进程一次性样本 token；缺失/过期时回退完整查询 |
| `self_range` / `opponent_range` | 仅 matrix，语义与矩阵页一致（`100`/`200`/`all`），复用 `statistics_rank_scope` |
| `internal` | 仅 matrix，前 100 内战语义与矩阵一致 |

响应顶层：`version/mode/generated_at/filters/semantics/roster/classification_revision/data_quality/sides/notes`；matrix 还带 `rank_scope`。每个 side：`key/role/deck/sample/observed/sessions/sessions_total/sessions_truncated/algorithm/notes/filters`。

- `sample`：`unit/sessions_matched/valid_sessions/valid_outcome_sessions/outcome_unknown_sessions/sessions_with_changes/sessions_without_changes/sessions_with_gaps/later_games/game_counts/seat/seat_filtered/players/opponents/excluded/unassociated_views/by_player/by_opponent_deck/own_decks/date_range`。
- `observed.added`：`code/sessions/percentage/max_copies/copies/partitions/players/first_seen/last_seen/examples/investment/usage`。
  - `investment`：`sessions/denominator/percentage/copies/players/copies_max`（按场；有明确胜负的换边有效场次）。
  - `usage`：`side_in_games/used_games/used_known_games/used_unknown_outcome_games/explicit_unused_games/usage_unknown_games/win_rate`（按换入且使用的小局）。
- `observed.removed`：`code/sessions/percentage/max_copies/copies/partitions/players/first_seen/last_seen/examples`（换出没有使用后胜率）。
- `observed.unknown_outcome`：`cards/code/sessions/players/copies/max_copies/examples`；胜负未知的换入证据单列，不进入正式指标。
- `observed.direct_side`：`sessions/cards`（无方向）。
- `algorithm`：player 模式为既有 `infer_side` 候选；matrix 固定 `available=false, reason=matrix_observed_only`，不作为矩阵结论。
- 响应缓存 30 秒（`_cached_query_reply`，按完整查询串与数据库版本）；不新增持久缓存。

## 5. 页面行为

- 玩家页自动读取「全部对手」，随后按对手卡组和「该玩家先后攻」切换；先后攻按该玩家首局自己的实际座位筛选（不是对手座位），重算/切换对手时保留当前选择。换入表显示“投入场次 / 有明确胜负的有效场次（投入率）”、单场投入张数分布、支持玩家数、使用后胜率（胜/负/平、有效使用小局/已使用小局）和最近出现；无有效样本显示“无有效样本”，不是 0%；逐场证据可展开，胜负未知的换入证据另列；算法候选独立黄色区域，标注不是事实。
- 矩阵页点格子只加载原有胜率/录像；Side 证据按需按钮触发，避免每次浏览都做一次全量资格扫描。Side 与矩阵格使用同一个“实际先后攻”筛选；页面显示范围、核验完整性、全范围排除计数、矩阵格视角数与 Side 场次数；表头明确“按场”的投入率和“按换入使用小局”的胜率。
- 矩阵不展示历史推断候选；空样本、证据不足都有独立文案，不使用“没有换牌”替代未知。

## 6. 验证

- `tests/test_statistics_side_analysis.py`：**19 项通过**（最大新增不累加、单场张数分布、支持玩家数、无效分母、缺首局/局次冲突/未关联/卡表不完整、矩阵双向、内战玩家-场次、直接 Side 不赋方向、矩阵先后攻方向、**玩家页先后攻筛选**、矩阵不生成历史候选、矩阵来源存活检查与矩阵格一致、矩阵格 token 复用同一集合、投入率分母/分子、使用后胜率与平局、使用未知不当作未使用、明确未使用单列、**第2局明确未换入A/第3局换入A但未知→A不进入投入分子/支持玩家/使用胜率**、首局不可靠整场排除、与 `build_detail` 一致、只读、路由鉴权/参数）。
- 回归子集与 78ff25b 基线比较：失败/错误集合完全相同（既有环境/fixture 失败，无新增）。
- 玩家固定样本（只读本地库、固定 `now=1793600000`、Shiloong vs 盈彩月夜）：13/13 有效场次与 `build_detail.match_groups` 的逐局差量完全一致；算法候选 code/张数与同锚点 `build_detail` 完全一致；投入率/使用后胜率固定样本见 `workflow-results/side-analysis-20261106/metrics-fixed-sample.json`（如卡 78114463：投入 10/13、使用 1 局 1 胜；卡 43262273：投入 10/13、使用 2 局 1 胜 1 负）。
- 矩阵固定样本（烙印星辰 vs 混沌烙印，200/200）：矩阵格 3 视角、Side 3 场 3 有效，场集合与矩阵格样本一致；双方各 3 场，无范围外混入。
- 真实浏览器（本机 8799、Edge 无头、只读本地数据 + 离线 PT 桩）：**8 项通过**；截图见 `workflow-results/side-analysis-20261106/`。
- **生产页面验收（2026-11-06 19:47–19:59，只读线上库，Edge 无头 + SSH 隧道）**：玩家页与矩阵页 **2/2 通过**；玩家页「该玩家先后攻」选择存在，生产 API 全部 132 场/先攻 64 场/后攻 68 场。矩阵页在默认 100/100 范围验收，前100按当前榜单，格内 Side 面板、投入/使用列正常。200/200 经 API 验证：矩阵格首次计算较慢（既有矩阵格性能），随后带 `cell_token` 的 Side 请求 **0.32s**，返回双方 6 场匹配/5 场有效。
- 生产请求：玩家 API 约 3.3s（132 有效/133 匹配、27 种换入），页面无白屏；矩阵 token 复用不增加矩阵格首算成本。
- 端点耗时（本机只读库）：玩家全部对手 0.34s 冷/0.00s 热；指定对手 0.10s 冷；矩阵 100/100 0.78s 冷；200/200 2.66s 冷（按需 + 30s 缓存）。

## 7. 部署与回滚（已执行）

- 已部署 2026-11-06 19:44–19:49（首版）、19:56（玩家页先后攻选择）与 **20:15（把文案明确为“该玩家先后攻”）**，**只重启 `ygo-web`**；当前 `MainPID 506878`、`/health` 200。Side 外置批次状态未动：`side-inference.timer active`、`side-inference.service inactive`、无 `side_runner` 进程；`side_cache.py`/`side_inference.py`/`side_runner.py`/`statistics_server.py`/`statistics_prewarm.py` 哈希与部署前一致。
- 线上文件：`bot/statistics_side_analysis.py`（新）、`bot/statistics_portal.py`、`bot/statistics_build.html/js`、`bot/statistics_matrix.html`、`bot/statistics_matrix_cell.py`（仅增加矩阵格候选 token 复用；不改变矩阵指标/排序/Side 口径）。共 6 个 web 文件，加本文件和测试。**不改** Side 批次四文件、采集/QQ/NapCat/nginx/systemd/config。
- 无新表、无持久缓存文件、无后台批次；矩阵格 token 只在 web 进程内保留 120 秒，最多 16 个，用于同一格 Side 复用，不是持久层。
- 备份：`/opt/ygobot/data/config-backups/side-analysis-20261106-191639/bot`（部署前四个 web 文件）；`/opt/ygobot/data/config-backups/side-analysis-final-20261106-194139/bot`（token 优化前四个文件，其中 `statistics_matrix_cell.py` 是原始文件）；`/opt/ygobot/data/config-backups/side-analysis-first-20261106-195624/bot`（先后攻选择前三个文件）；`/opt/ygobot/data/config-backups/side-analysis-ownseat-20261106-201515/bot`（文案明确前两个 build 文件）。`/root/last-side-analysis-backup` 指向第一份。
- 回滚（整功能）：恢复第一份的四个 web 文件 + 第二份的 `statistics_matrix_cell.py`，删除新增 `statistics_side_analysis.py`，`systemctl restart ygo-web`；不碰其他服务/config。仅回退文案：恢复 ownseat 备份的两个 build 文件后重启 `ygo-web`。
- 生产观察：矩阵页默认 100/100 验收通过；矩阵格首次计算本身较慢（既有矩阵格性能），Side 带 `cell_token` 约 0.32s。未对 200/200 矩阵格首算做额外提速，也未改既有矩阵算法。玩家页先后攻生产 API：全部 132 场、先攻 64 场、后攻 68 场。

## 8. 已知限制

- 矩阵格首次计算（尤其 200/200）沿用既有矩阵格性能，可能较慢；Side 的 token 复用只保证点按钮后的第二次查询快，不改变矩阵格首算。token 过期/缺失时 Side 会回退完整查询，可能重新遇到 `query_busy`，页面有自动重试。
- 逐场明细最多显示最近 60 场；`by_player` 分布最多列 20 名玩家；两者都只是显示上限，频次/分母/支持玩家数仍按全部有效场次与全部玩家计算。
- 投入率分母要求**至少一个有效换边小局**（首局可靠、比较完整、该小局胜负明确）；某卡只有在这些有效小局中明确换入才计入。不能用一个已明确小局给另一个胜负未知小局的换入取得资格；未知证据单列。
- 使用后胜率要求“该卡在同一有效换边小局 used=1 且该小局胜负明确”；明确未使用、使用未知分别计数，都不当作负或未使用；无有效样本显示“无有效样本”，不是 0%。
- 矩阵 Side 不展示玩家历史推断候选；玩家页的算法候选是历史支持度推断，不等于某一场事实。
- 内战（A vs A）的 Side 证据按玩家-场次分开；先后攻筛选在内战格不重复套用，页面注明。
- 直接 Side 记录仅作独立证据，不推断方向；禁限表未校验，沿用既有说明。
- 若首局已有某卡、换边只增加张数，使用事实只能证明卡号被使用，不能证明用到新换入的那一张；不做实体卡追踪，页面注明。
- 测试环境未连官方历史接口，PT 区块显示不可用，与 Side 功能无关。

## 网页与查询 API 共用换备结果

- 两个入口共用计算和卡名补全。玩家名、录像摘要、对手卡组数、最近场次数、最少换备局数及对手排名范围完全相同才共用一份 30 秒进程内结果。
- 网页保留默认最近五场。查询 API 保留筛选全部对手或指定参数的能力。没有可用构筑时网页返回 JSON 空值，查询 API 返回 `404 no_build`。QQ 按实战座位各取最近一局，复用 `statistics_side_recent.query`，其档案缓存和出图照常。
- 回滚以当前状态记录的备份恢复 `bot/statistics_portal.py`，保留后续改动，经批准在录制空档仅重启 Web。
