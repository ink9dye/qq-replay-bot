# 单卡胜率与“对前百卡组 Top5”（2026-11-09）

## 12-12 反向胜率由原服务器任务自动回填

- 现有两个单卡档案生成入口按实际保存的 5 行和 20 行投影查缺，综合、主卡局和 Side 局均检查未使用、起手无、各先后攻分组及已展示对手的反向统计。检查完整性不走读者的备用投影。零有效样本保留零计数，不以缺失或未知记录补零。卡报抽到后对照未抽到继续要求抽卡过程完整，投入后仍无反向组。
- 全卡任务先补当前适用范围内缺失、不完整、过期或不兼容的档案，完整可读而仅资格待刷新的排在后面。当前榜单与一小时内的合格底座不一致时，仅用该底座自己的成员、来源时间和首局身份补缺。已可读的旧结果不为换榜而反复重做。新榜资格刷新仍交原任务，换代在批次边界退让，失败不计完成。
- 首张单独准备，之后估算携带视角数和等价卡号数，按预估 512 个键与原张数上限拆分，超限单卡独立处理。每一批都沿用原资源保护与公平退让。一批内按实际投入的构筑生成临时的对局、玩家、等价卡号键，通过已有索引精确取事实。保留同名卡合并、原主卡分区、完整性与胜负分母。archive_coverage 分列完整同代、仅资格变化、缺档、文件结构不完整、过期或失配。batch_ok 为本轮成功回执，不能据此推断每份都包含有效反向样本。
- 测试使用 tests/test_winrate_reverse_backfill.py。恢复 qq_card_cache.py、build_card_winrate_all.py 和 precompute_qq_card.py 后由原定时入口加载，无需重启 QQ、变更表结构或删除成品。

## 12-12 QQ 卡组胜率的可用性与进度

详细名称精确优先，片段歧义时返回候选。沿用网页前 200 内战合格快照与首局身份。单参数先列前百饼图热门对手，再在非镜像对手中挑满足原大局门槛的最低项。该门槛不参与卡名检索，也不参与网页卡报的可编辑小局筛选。

QQ 的单卡使用、流向、单卡及卡组胜率从本机收命令起最多等 20 ms，卡片资料、指定范围对局数、玩家胜率和换备最多等 120 ms。观察窗内结果就绪直接回复。其余情况先排进度消息，发送流程结束才释放结果。发送回执受队列和网络影响。卡组胜率在合格快照缺失时释放统计锁和前台标记，最多等待 6 分钟。每 8 秒只检查一次文件身份，发现新一代后按原资格校验重读一次。数据库忙只等 2 秒后重试一次。过期、无权限、取消、普通读取异常分别处理。继续按原会话发送，进程重启不会恢复等待任务。诊断事件 deck_winrate_unavailable 仅含拒绝类型及已有请求关联信息。

验证见 tests/test_qq_stat_feedback.py。回滚恢复 service.py、game_winrate.py、qq_diagnostics.py 后加载 QQ。无需动 NapCat、清数据或放松资格限制。

## 单卡查询与 QQ 数据时间（2026-12-03 已上线）

QQ 的单卡命令和统计服务的 `query-card/winrate` 共用 `card_winrate_query.cached` 和 `query`。前者在计算槽外查原档案，必要时通过原等价表找正卡的档案；后者入槽后复读，缺失时调用原聚合一次，按 20 行生成并同时发布原 5/20 行表示。各入口只设置 limit、控制访问/排队、映射错误和输出。QQ 排版在 `qq_card_winrate_reply`，旧的 `card_winrate.message/messages` 调用仍可用。

投影沿用原指标和局次规则，行数说明随 limit 裁剪，旧短档只覆盖它的实际范围。发布使用原 gzip 原子替换和有界跨进程文件锁，合格的较新完整档案优先；写入失败可返回已算出的结果，并回收本次临时文件。排名文件与胜率档案各用自己的锁路径。现有后台预存继续使用原生成及调度入口。

离线回归覆盖冷 API 写盘后 QQ 快读、5 行旧档补齐、等价卡命中、晚到写入、发布锁竞争、写盘失败、错误映射与分行说明。发布时把 QQ 调用处合入已有构筑分享修复的 `service.py`，保留只读取证通道更新过的 `card_winrate.py` 计算逻辑。合并后仅复验冷查写盘到 QQ 快读的入口。生产验收通过 QQ 命令的快速处理方法读取真实磁盘档案，核对转发节点和首节点的数据时间。[版本与验收清单](../../workflow-results/github-release-20261203/manifest.json)

回滚前逐文件比较生产最新版本与本次清单，恢复同批备份的 `bot/service.py`、`bot/card_winrate.py` 并恢复属主。在获准窗口加载 QQ，待旧调用方生效后再撤除本轮新增的 `bot/qq_card_winrate_reply.py`。归档数据、构筑分享与只读 API 沿用各自现有版本。

## 完整旧档案与底座优先（2026-12-02已加载）

后续真实请求再次在旧档案/底座未复用后进入人口和热门卡组重算；原后台资格构建又出现发布前成员变化拒发及资源暂停。精确请求耗时、发送确认和单卡成功落盘只见CURRENT_STATE与本轮证据（本地 `workflow-results/qq-card-winrate-1430-20261202/diagnosis.json`）。此前已部署的衔接修复没有解决这一可用性问题。

维护者明确旧预存优先，且同样适用于其他预存。已在原共享读取函数中区分可读旧代际与后台新鲜度：QQ与网页同份单卡档案保留原结构和limit参数；缺成品时可复用旧胜率底座，不再因当前排名变化重扫人口/热门卡组。源资格身份、质量/范围、数据时间和原年龄上限保留，落盘不把旧数据改标为当前时间。机制、验证与回滚统一见[调度专题](PRECOMPUTE_SCHEDULING_20261130.md#完整旧预存优先2026-12-02已加载)；生产状态只见CURRENT_STATE。

本轮已实际加载业务服务，旧资格档案经真实QQ处理方法直接读取并保留原节点及数据时间；默认与筛选HTTP入口复用旧成品通过，未发送QQ测试消息或重跑历史统计。精确版本、耗时及回滚只见CURRENT_STATE。

## 预存基座拒用诊断与修复（2026-12-02，已部署）

本次真实请求确认：有基座文件且年龄有效，并不保证复用；`qq_winrate_basis.load`仍须通过共享排名资格版本和质量兼容检查，失败会走现有现场人口/热门卡组分支。请求后的元数据核对发现基座及单卡档案均不匹配当前资格；真实请求的结果写回又被`winrate_put`以`rank_membership`拒绝。发送已确认成功，尚有重复冷算风险。精确时间与版本比较边界见CURRENT_STATE及脱敏证据（本地 `workflow-results/qq-card-winrate-stall-20261202/diagnosis.json`）。

维护者随后要求治本并检查其他底座；已在原共用排名、基座、档案和刷新入口修衔接，保持资格校验及现有统计口径，机制与回滚统一见[调度专题](PRECOMPUTE_SCHEDULING_20261130.md#资格变更后的依赖接续2026-12-02已加载)。实际数据人口形成后再记录其版本；从快照取数时继承快照版本，避免新取一次当前版本给旧人口重新贴标。元数据不兼容时不先解码全部视角；批量档案缺底座先让原依赖任务推进，不逐卡回退扫描人口。维护者授权后已部署并加载业务服务；定向用例引用此前结果，实际QQ取数/补算/四节点排版与落盘、HTTP默认及参数入口共用同一档案代际均已验收。没有发送QQ测试消息，具体耗时、版本、部署备份和回滚见CURRENT_STATE。

## 2026-11-30 携卡卡组胜率候选（未上线）

使用·总表与起手·总表在综合/主卡局/Side局标题下显示“携卡卡组胜率：百分比（n=胜+负）”。两条卡组细分页、四节点合并转发、环境基准及原使用/起手对比保留。

共用build_payload直接从该段selected携卡视角汇总wins/losses/draws/games，无新SQL、无新取源、无单独基座；主卡投入来自每个小局的实际构筑，同卡身份归一沿用原_card_views。缺事件事实也可进入携卡指标；局次未知只进综合；平局保留计数，QQ百分比与n仍按胜+负。根carried及sections.main/side.carried结构一致，原shrink和5/20行档案原样保留，schema仍3。

has_carried为读取、写入及两个既有批量入口共用字段兼容检查；缺字段档案按原未命中路径现场补一次并写回，原后台按预算分批补齐，不新建调度或手工全量。新增7项覆盖实际主卡/异画身份、Side换出、缺事件、未知局次、胜负平分母、展示位置、四页、裁剪、档案两端与两个生成器；不重复上一批已通过组。状态及候选SHA只见CURRENT_STATE。

回滚：发布前实际备份为准，恢复card_winrate/qq_card_cache及两个既有预计算工具；当前只有候选，无生产回滚操作。测试预览为夹具数据，不代表生产胜率。


> 状态：**已上线**（网页 + QQ），线上验收通过。本文是这次改动的长期说明；一次性截图与浏览器证据在 `workflow-results/card-matchups-20261109/`。

## 1. 需求

用户要在卡片详情页看到：这张卡**对哪些前百卡组好用**，并给出各自胜率；随后明确 QQ 端也要输出“单卡胜率 + 对前百卡组最高的五个卡组及胜率”。

确认后的口径：

| 项 | 取值 |
|---|---|
| 我方 | 当前前 100 玩家（`stat_current_top100`） |
| 对手 | **也必须是当前前 100 玩家**；对手不在榜、对手卡组未知、对手不唯一的对局不计入本表 |
| 指标 | 主卡 `used=1` 的小局胜率；平局进分母 |
| 对手分组 | 对手构筑的 `deck_type`（精确卡组名） |
| 每行样本 | 至少 10 局；不足 5 个卡组时用 5–9 局补足并标“样本少” |
| 排序 | 胜率降序，同胜率局数多者优先，再按卡组名 |

“使用后”只认 `stat_card_facts.used=1`；额外卡在网页端按 `appeared=1` 显示为“出场后胜率”。QQ 命令固定主卡。

## 2. 统计实现

- `bot/card_statistics.py`
  - `matchups(db, selected, facts, partition, limit=5, min_games=10, fallback_games=5, opponents=None)`：只读聚合，返回 `base`（双方前100、使用后、胜负明确的总局数/胜率）、`rows`（对手卡组、胜/负/平、局数、胜率、Wilson 95% 区间、`low_sample`）、`notes`。
  - `query(..., matchups_enabled=False)`：只有显式请求才计算，避免影响既有调用。
  - 选中集先落连接内临时表 `_card_statistics_selected`，卡片事实与卡数只取选中构筑；`annotate_series` 仅在按系列筛选时开启，减少无关全表注解。
- `bot/card_identity.py`
  - `facts()` 在传入选中集时改为 `stat_card_facts f CROSS JOIN 选中集 s`：先从 `(code,partition)` 取该卡的少量事实，再回连选中集；避免先扫全卡事实再逐行回连（单卡查询从约 60s 降到约 20–46s，QQ 专用路径更快）。
- `bot/statistics_portal.py`
  - `/statistics/api/card-metrics` 新增 `matchups=1` 参数；只接受 `0/1`，结果随原有 600s 查询缓存。
- `bot/card_winrate.py`（QQ 专用）
  - 复用 `top100.eligible_views` 与 `card_statistics.matchups`；只保留双方前100的视角。
  - 30 秒“双方前100人口快照”（按名册版本、分类 revision、有效对局数/最新入库、排除数失效）+ 每张卡 30 秒结果缓存；最多 4 份人口快照、16 份卡结果。
  - 实测：灰流丽冷查询约 3.8s，同卡二次 0.17s；另一张卡（增殖的G）约 1.55s。

## 3. 展示

### 网页

`/statistics/cards?code=…` 在指标卡与投入分布之间新增面板：

- 标题随分区变化：“对前百卡组 · 使用后胜率 Top 5” / “出场后胜率”；
- 口径说明 + 总体（胜/负/平、局数）；
- 表格：对手卡组、胜率、胜/负/平、样本、95% 区间；“样本少”标记；
- 固定按双方当前前100重算，不受上方“我方/对手范围”下拉影响；卡组、先后攻、分区等筛选仍生效。

### QQ

新增命令：

```
单卡胜率 卡名
单卡胜率 14558127
```

输出顺序：总体使用后胜率 → 对前百卡组最高的五个 → 口径说明。示例（灰流丽，2026-11-09 14:24 数据）：

```
前100单卡胜率：灰流丽（14558127）
使用后胜率 52.2%（143胜/131负/0平，共274局；双方当前前100）
对前百卡组最高的5个（使用后）：
1. 白鸦艮神鬼 66.7%（8胜/4负/0平，12局）
...
口径：双方当前前100；主卡实际使用且胜负明确；平局计入分母；每行至少10局，不足时用5局以上补足并标注。
```

命令已加入慢命令队列（先回“单卡胜率统计中，约几秒…”），并写入 `help.py`。

## 4. 验证

- 单测：新增 `test_card_statistics` 2 项、`test_card_winrate` 2 项、`test_qq_new_commands` 1 项；连同相关套件共 8 项通过。
- 静态：`py_compile`、`node --check` 通过；页面 `$('id')` 与 `matchup*` ID 全部存在。
- 线上接口：`/statistics/api/card-metrics?code=14558127&partition=main&self_range=100&opponent_range=100&first=all&matchups=1&full=1` → 200；灰流丽总体 274 局 / 52.2%，5 行。
- 真实浏览器：headless Edge 桌面 1400×1800、移动 390×1600 均加载出面板、5 行、无 `window.error`/`unhandledrejection`。证据（工作区）：`workflow-results/card-matchups-20261109/acceptance.json`、`acceptance-mobile.json`、`card-matchup-panel.png`、`card-matchup-panel-mobile.png`。
- 服务：`ygo-web` / `ygo-qq` / `ygo-collector` active；8787/8788 health=200；QQ `online`、无 Traceback；web RSS 约 133MB、qq 约 30MB。
- 已知测试噪音：`test_card_statistics` 整套的既有 `missing_source_views` 用例会受 `top100._ALIVE_CACHE` 跨测试污染，单跑通过；`test_card_identity` 整套同样有 1 个顺序相关失败，单跑通过。均与本次改动无关。

## 5. 部署、回滚、版本

- 备份：`/opt/ygobot/data/config-backups/card-matchups-20261109/bot/`
- 部署方式：`scp` → `chown ygo:ygo` → 服务器 `py_compile` → 14:22:54 重启 `ygo-web`（1249947）、14:22:59 重启 `ygo-qq`（1249964），与另一会话的 14:22 名次快照部署同批；QQ 重启已获用户确认（观察期）。
- 版本（sha256 前16）：
  - 新：`card_statistics 2542e9ae`、`card_identity 156fab6d`、`card_winrate b0fd8278`、`statistics_portal 5cdd9ca8`、`service 27d52288`、`commands 6d794674`、`help 195a865f`、`statistics_card_metrics.html 5c7cfb6b`、`statistics_card_metrics.js 6dd91a97`
  - 基线：`card_statistics 7554146d`、`card_identity f88cfa85`、`portal 90948229`、`service 42321cd1`、`commands b8f5b1a4`、`help 2b1ac56c`、`html b105e860`、`js 46957a3a`
- 回滚：恢复备份目录中的 9 个文件（`card_statistics`、`card_identity`、`store`、`statistics_portal`、`commands`、`service`、`help`、`statistics_card_metrics.html/js`），删除 `bot/card_winrate.py`，`chown ygo:ygo`，`py_compile`，`systemctl restart ygo-web ygo-qq`。
- GitHub：`664a7af`（代码+测试）+ `799268d`（冻结清单授权记录），已推送 `master`。

## 6. 影响面与边界

- 只新增只读接口字段、网页面板和 QQ 命令；既有卡片统计口径、排序、命名、取源不变；未改 NapCat/QQ 链路。
- 网页冷查询仍受 `CARD_METRICS_CACHE_SECONDS=600` 影响，首次约 20–46s；已有缓存后很快。静态 JS 有 1 小时缓存，验收需 `Ctrl+F5`。
- 对手卡组按精确 `deck_type` 分组；同名不同构筑变体会分开统计，因此前五可能被同一主大类的多个变体占据。若要改按“主大类”合并，需要另立口径，不在本次范围。
- 样本不足时只显示能达标的行，或标“样本少”；不会用 0 局/1 局伪造 100%。
- `matchup` 只负责“使用后”胜率，不表示因果提升；页面仍保留原有“抽到后”等指标。

## 单卡胜率对比：使用 vs 没使用、起手有 vs 起手无（2026-11-29）

维护者 2026-11-29 批准：QQ 与网页卡片详情都增加反向臂，用来回答“带这张卡的卡组里，抽到/用到和没抽到/没用到差多少”。

**口径**
- 两臂都限定主卡 `copies>0`、双方当前前 200、胜负明确；未知使用、未知起手不计入对应臂。
- 平局进分母，胜率 = 胜 /（胜 + 负）。
- 基准取全部前 200 的先攻胜率（后攻 = 100 − 先攻），只显示先攻一个数；不显示总体基准（恒约 50%）。
- 差值是百分点差，始终计算；QQ 用上下箭头表示方向并带 %（如 `↑6.5%`、`↓1.7%`，相等时只写 `0.0%`），表头与卡组段列名写「差值」，**不写 pp**，避免被读成「百分比变化」。某一侧没有有效局时写 —。样本量 <200 时标题的样本量后标「（样本量少）」，不再在差值列写“样本少”。

**QQ**
- 两条消息：`使用`（使用 vs 没使用）与`起手`（起手有 vs 起手无）；标题带该臂已知合计样本量。
- 表头 `项目｜使用｜没使用｜差`（起手为`起手有｜起手无`）；卡组段同样三列。
- 去掉注脚、数据时间和整局抽到/没抽到口径。

**网页**
- `card_statistics.rates` 增加 `not_drawn_win_rate`、`not_used_win_rate`；卡片详情表新增「没抽到时」「没使用时」两行，并显示较基准差值。
- 原有整局抽到率、抽到后胜率等行保留。

**验证与回滚**
- 隔离真实数据渲染、`rates` 夹具、`py_compile` 通过；生产 Web `card-metrics` 返回新指标，灰流丽档案重建 67 秒（4,039 字节），生产消息渲染通过。
- 旧版档案（`schema<2`）在 `qq_card_cache.winrate_get` 按未命中处理，首次查询实时补算并写回 `schema=2`；`qq_card_cache` LF SHA16 `f5d5e017b91c89ac`。
- 回滚恢复 `data/config-backups/card-compare-20261129-231646/` 的 `bot/card_winrate.py`、`bot/card_statistics.py`、`bot/statistics_card_metrics.js`、`bot/qq_card_cache.py`，`chown ygo:ygo`，重启 `ygo-web` 与 `ygo-qq`。

## 单卡胜率合并成聊天记录与差值样本数（2026-11-30）

维护者 2026-11-30 要求：`单卡胜率` 原来「使用」「起手」两条连发会刷屏，合并成一条聊天记录发出去；每行的「差」后面再写一个样本数，形如 `（样本数：11|2）`。

**展示**
- QQ 只发一条合并转发（聊天记录），两个节点依次是「使用」与「起手」，标题与正文内容不变。
- `_table_lines` / `_section_lines` 在差值后追加 `（样本数：A|B）`：A 为左臂（使用/起手有）、B 为右臂（没使用/起手无）。
- 样本数 = 胜 + 负，与胜率、差值同一分母；平局不计。某一侧无有效局时差值仍是 —，样本数照写（如 `0|33`）。
- 标题里的「样本量」仍是该臂已知合计局数（含另一臂与平局），与逐行样本数不是同一指标。

**实现**
- `bot/card_winrate.py`：新增 `_samples(left, right)`；`_table_lines`、`_section_lines` 调用它拼接在差值单元格后。
- `bot/service.py`：`_card_winrate_pages` 不再返回 `TextPages`，改为返回 `CardReply` 并设置 `forward_cards = [{'text': 页1}, {'text': 页2}]`；`_slow_text_job` 的既有合并转发分支直接生效，转发失败时仍按节点逐条发送（与改前一致）。
- `_card_query_reply` 的「卡片」资料段改为优先读 `forward_cards` 再回退 `pages`，所以 `卡片` 里仍是两条独立节点，总节点数不变。
- 慢命令提示：`单卡胜率统计中，约几秒；完成后合并为一条聊天记录。`

**验证与回滚**
- 两文件 `py_compile`；新增用例 `test_compare_table_puts_arm_samples_after_difference`、`test_reply_merges_both_messages_into_one_chat_record`、`test_slow_job_sends_one_forward_instead_of_two_messages` 通过；`test_card_winrate` 与改前基线同为 5 项既有格式用例失败（旧版式断言，未新增失败）。
- 生产以 `ygo` 身份读真实档案（`data/cache/qq-card-winrate/14558127.json.gz`）走 `_card_winrate_pages`：返回 CardReply、`forward_nodes=2`，每行带样本数。
- LF SHA16：`card_winrate 5a797b6c4ede2dd7`、`service dd04b72b6a769482`；备份 `/opt/ygobot/data/config-backups/winrate-forward-20261130-0902/`（两文件原件）。回滚恢复两文件、`chown ygo:ygo`，经批准仅重启 `ygo-qq`。

## 综合、主卡局、Side局三段（2026-11-30）

维护者 2026-11-30：既然已经是一条聊天记录，就按局次拆开，并且三种情况的基准都要算。先后试过 6 条、2 条，最终采纳外部评审（Kimi）的方案：**一条聊天记录 4 条**。

| 节点 | 内容 |
|---|---|
| 使用·总表 | `【综合】`/`【主卡局】`/`【Side局】` 各三行（总体、先攻、后攻），纵向连续比较；顶部是有效小局、读法、差值定义、三段环境基准；底部是口径与 `n` 说明 |
| 使用·卡组 | 只用综合段：`【对前百饼图前5卡组】` 与 `【这张卡好打的卡组】`，每行带 `n=` 与小样本标记 |
| 起手·总表 / 起手·卡组 | 同结构，只把「使用/没使用」换成「起手有/起手无」 |

**为什么这样排**

- 彻底放弃空格对齐：手机 QQ 比例字体下空格表格会歪，改成「每行一条记录」。
- 总表与卡组是两件事，分节点；综合/主卡/Side 仍在同一条里连续，不会再出现「翻三条才比出差异」。
- 差值统一 `+6.5pp` / `-0.7pp` / `0.0pp`，任一侧无有效局写 `—`；`pp` 与胜率的 `%` 从字符上分开，避免读成相对提升。
- 样本数 `n=A|B` 跟在每行末尾；任一侧 `n<30` 才追加 `〔小样本〕`（只影响展示，不改入选与排序）。
- 按维护者 2026-11-30 最新要求，分组标题统一为「这张卡好打的卡组」；沿用现有排序（`card_statistics.matchups` 按 rate 降序），仅修改文案。
  此次一处字串替换已通过语法与字串检查，经批准仅重启 QQ 后 online、健康 200。回滚恢复 `data/config-backups/card-winrate-label-20261130-113052/card_winrate.py`，经同意仅重启 QQ；无须重建胜率档案。
- 「有效小局」= 该臂已知胜负合计（使用+没使用），避免被读成「用了 15413 局」。
- 每条都自带读法与口径，因为合并转发里的单条可能被单独点开。

**实现**

- 渲染：`_head`（标题/读法/差值定义/三段基准）、`_row_line`、`_deck_lines`、`_summary_page`、`_decks_page`；`messages()` 出 4 页，`_card_winrate_pages` 有一点发一点。
- 数据与档案 `schema=3` 不变（`sections` 存三段），本次只改渲染，不重建档案。

**验证与回滚**

- `py_compile`；专项 16 项中 5 项为旧版式断言的历史失败（与基线一致），新增「4 页 / 三段块 / n 与小样本 / 卡组页只用综合 / schema2 仍 4 页」用例通过。
- 生产以 `ygo` 身份读真实档案渲染灰流丽：4 页；总表 5 行头 + 三段各 3 行；卡组页两段各 5 行。
- LF SHA16：`card_winrate 3444e0df5ccb3083`（其余同前：`qq_card_cache d41549d6de02ac1a`、`service 6f4be286310ac236`、`statistics_portal 01ed2667d627ae74`、`build_card_winrate_all 234bd883af208aa6`、`precompute_qq_card c7ced2a535b925fd`）。
- 回滚：恢复 `data/config-backups/winrate-shared-20261130-1110/` 里的上一版 `card_winrate.py`，`chown ygo:ygo`，经批准仅重启 QQ。

QQ胜率底座、档案及网页/API复用还须匹配共用排名资格身份；schema保持不变，详情与调度统一见[预存调度§9](PRECOMPUTE_SCHEDULING_20261130.md#9-排名资格与所有预存的共用版本)。

## 网页统计的反向胜率与差值（2026-11-30）

维护者要求卡片统计整表新增两列，并确认增加“使用后”标准。起手中对比起手无，抽到后对比未抽到，使用后对比未使用；投入后保留原口径，两列显示—。差值是当前胜率减反向胜率，单位pp；下拉排序及点击差值表头按差值降序，无比较样本置尾，差值相同按小局数及卡号稳定排列。CSV附other_rate（0–1）和difference_pp。

同一资格、卡片事实和筛选下计算反向臂，仅统计投入该卡的视角；未抽到要求draw_complete=1、未使用要求usage_complete=1，起手无要求initial_count明确为0，缺失/未知不当作0。沿用网页既有胜负平分母及win_rate返回结构，不把QQ胜负分母直接替换到网页。行字段other复用已有胜率字典结构，difference为百分点。组合行的反向臂是起手记录明确但未同时抓到组合。入选门槛、正向胜率、人数和既有排序不变。

响应version=2。旧版默认成品及响应缓存缺少反向字段时按未命中处理，正常入口计算一次落盘，后续复用；后台定时器自然生成新版成品，本轮未追加全量预热。一次真实快照对照核对四标准及原正向结果不变，反向结果对照既有rates/win_rate；部署后一次实际入口核验新标准/字段，追加排序仅补两卡定向验收，无重复测试组。源文件版本与具体结果见CURRENT_STATE。

完整回滚：核对后续差异后恢复 `data/config-backups/web-reverse-20261130-141420/` 六文件；若同时回滚后续关键词修复，再恢复 `data/config-backups/web-deck-match-20261130-142236/bot/statistics_autocomplete.js`，chown ygo:ygo，仅重启Web。只回滚差值排序可恢复 `data/config-backups/web-sort-20261130-141608/` 三文件。
