# DeepSeek 续跑：首局场次修复与小轴必含命名

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

本文件是本次任务的专项说明。**唯一最新状态入口仍为 PROJECT_HANDOFF.md。先读入口和架构、运维、部署、功能、问题五份文档，再核对现场。** 以下生产状态是2026-11-04的历史快照，不等于你接手时的实时状态。

## 1. 当前到底做到了哪里

> **2026-11-04 18:20 更新：本包已由 DeepSeek 部署并完成 24 条历史修复。** 生产 13 文件已安装、三服务与 PC 6 worker 已重启加载；`repair-plan.json` 已 `--apply`，24 条 prefix 关联删除、事实行未变；详见文末「执行结果」。下面 §1 保留交接时的历史状态，不再代表当前。

- **没有部署本次候选，没有重启服务，没有执行历史关联修复。** 不要向用户说线上已修好。
- 隔离 Git 工作树：`C:/Users/12783/Documents/ChatGPT/qq机器人/.tmp-ops/input-candidates-20261104`，HEAD `4b57ebb128f782f9834bfb521036b82ca7045799`；最后检查工作树干净。
- 提交链：`584994e`小轴必含；`7d9858a`场次来源/可信度/展示/历史工具；`4b57ebb`修复root创建新账本后的服务属主。
- 候选包目录：`exports/session-identity-20261104/`。`manifest.json`列出13个文件、真实生产before与候选after SHA256、备份路径和提交号。before=null表示新文件，部署前必须仍不存在。
- 全部候选Python语法、命名页内联JS语法及13项payload摘要检查通过。**用户要求跳过功能和浏览器测试，没有运行测试套件，也没有QQ发送验收。** 不得将语法或只读预览称为功能验证。
- 18:04生产检查：三个服务active，8787/8788 health均200，可用内存771MB。这是快照，不代表稳态或此刻状态。
- 本轮停止是Codex五小时额度已用95%。用户后来把停止线明确改为剩5%；这不是项目永久预算，不限制其他模型自行可用额度。不要自动调用额度重置。

## 2. 环境、路径与授权边界

工作区：`C:/Users/12783/Documents/ChatGPT/qq机器人`。生产：`root@101.201.108.188`、Ubuntu24.04、`/opt/ygobot`，2vCPU、1740MB内存+2GB swap。服务是`ygo-web`、`ygo-collector`、`ygo-qq`；8787由nginx代理公开分享，8788回环统计。数据库`/opt/ygobot/data/bot.sqlite3`。

本机默认ssh曾命中拒绝shim，已验证可用的是`C:/Windows/System32/OpenSSH/ssh.exe`及同目录scp.exe。SSH超时先核对公网IP/安全组，不反复重试。不要打印令牌、配置凭证或私人消息。

`D:/pythons/qq-replay-bot`是旧主仓库，存在其他聊天改动；不能整目录覆盖或假定它仍是PC入口。保留小世界网页、先前名称包含筛选和胜率列等已上线改动。

用户已批准这次代码修改；最后的部署要求是“能在5%额度内的话立刻部署”，本轮因不能保证而没有启动。**不得把前两次部署的在录重启例外沿用到这次。** 接手后遵守AGENTS.md的重启同意及在录保护；若用户粘贴的请求另有明确部署授权，以该新授权为准。不要启动旧等待脚本或循环等空闲。

安卓不能改，令牌已解决不要再动。网页、卡图取源/缓存、Side模型及其他命名参数仍冻结；本包仅落实用户明确的新命名要求与场次bug修复。不要顺手补别的提速：`29ee5cd`在card_statistics.py、statistics_recording_filters.py还有两处未部署旧候选，见交接17:31条，与本包无关。

## 3. 已证实根因，不要再按截图猜

远程`tools/watch_worker.py::run_job`每个任务新建ReplayWriter，内存计数重置。不同比赛文件名前缀都可为1。旧`recover_sessions_from_prefix`却用“玩家+保存日期+前缀”作场次，再按录制时间连续排局次。共享metadata还把这些legacy行当作captured_from_start=True，造成虚假的首局可信度。

- 混沌梓龙：构筑63882999e914已被原始规则识别，但6局被合成一场；实际上传日志是两个任务。当前对手的一组三局误编号4/5/6，没有game1，显示层又把名字清空。
- 麻烦了：构筑c9541f14391e已识别“磁石战士”，18局误合成一场，实际为6个任务。与祈沐丶的两次三局任务分别为eacd5031276d、bcd64711c24d，**同一对手也不能直接合并**。
- 限定查询的24份录像均存在，但stat_evidence.capture为空、同名evidence sidecar均不存在。日志任务ID可以证明比赛分组，**不能据此自动证明真实第1局**。不能每三局切一场、按时间间隔猜、把最早上传当首局。
- PC旧上传回调在Spectator同步证据前便删除录像，导致后续_sync_replay_evidence无法补证据，是未来证据链需一并处理的问题。

证据：`workflow-results/session-evidence-20261104.json`及两份`unnamed-build-*-20261104.json`。

## 4. 候选具体行为与涉及文件

1. `bot/match_history.py`：停用文件名前缀恢复；QQ旧导出也不信任prefix分组。
2. `bot/watch_upload_sessions.py`新增独立小SQLite账本`data/watch-upload-sessions.sqlite3`，按digest+job持久记录来源及小capture；400个digest一批查询，保留15天，每次最多清200行，不扫描事实库、不做常驻全量历史。任务来源不等于首局；冲突保留不确定；root修复创建账本时对齐事实库属主。
3. `bot/watch_api.py`：录像上传先保存任务来源；后到且能校验录像digest的证据，另存身份，避免必须重跑整库分析。
4. `bot/statistics_match_identity.py`：显式capture优先，共享账本次之；旧prefix隔离，legacy不再自动声称完整开局。未知局次内部为0，传给页面时为None。缺首局不能抹去当前观测构筑的字段名称；单独维护first_game_status。
5. `bot/statistics_population.py`：只有有完整开局证据的game1才能优先作为首局。
6. `bot/statistics_build_detail.py`、`bot/statistics_recording_names.py`：去掉各自提升legacy可信度的重复回退，统一解析；不确定局次不计算换入换出/Side。
7. `bot/statistics_deck_naming.py`和`.html`：显示当前观测名字，以及“已确认首局/已关联同场首局/首局未确认”；不把两个不同状态混成“未识别”。
8. `bot/service.py`：QQ未确认首局时说明图片为当前观测构筑；缓存键纳入来源账本更新时间。
9. `tools/watch_worker.py`：保留本次录像，观战结束、迟到胜负证据同步完成后再上传sidecar，并在上报任务结束前完成。这份脚本**在服务器落盘不代表PC进程已加载**。
10. `tools/repair_upload_sessions.py`：带严格before检查的历史关联工具，默认只读。
11. `bot/series_naming.py`：用户新规则——显式组合必要卡齐全，就绕过张数门槛、字段上限和父子吞并，必须出现在名字里；按原张数少在前、多在后，额外权重仍0.5。圣音ftk已有生产配置add=[27869883]，不需要改组合配置或写死特殊卡。小轴名切换规则沿用；只有可选卡不触发。候选规则版本v3让既有有限批次重评估，不做整库回算。

原有真正有首局证据的核心一致性保护和Side模型没有调整。历史资料不足的场次，最终仍可能显示“首局未确认”；这不是允许把换边构筑冒充首局。

## 5. 历史修复清单与操作

`exports/session-identity-20261104/repair-plan.json`是24行/8任务清单，带原始证据文件SHA。已用新工具在生产库做过默认只读预览：applied=false、rows=24、jobs=8、first_games_invented=0，退出0。证据`workflow-results/session-identity-repair-preview-20261104.json`。

远程预览目录曾为`/tmp/session-identity-preview-mc_o34t8`，只作为临时证据，不保证一直存在，且该预览包早于最后属主小修；**实际部署取最终13文件manifest**。

最终工具用法（先部署正确代码，再运行）：

```text
python3 /opt/ygobot/tools/repair_upload_sessions.py --db /opt/ygobot/data/bot.sqlite3 --plan <已核对的repair-plan.json>
```

上面默认mode=ro。真正写入必须显式加`--apply`。它先重新核对每行ID、digest、路径、时间、旧session/game_no、双方玩家和无显式capture，最多1000行；备份精确受影响行到`data/config-backups/session-repair-*.json`，写来源账本，删除错误prefix关联，更新分类revision。保留所有录像/胜负/卡片事实，**不补造首局编号**。

不要直接手工批量UPDATE整个replay_sessions。工具前后摘要、备份和applied结果均应保存。账本与事实库是两个数据库，失败时来源账本可能先写入部分有效来源；不要宣称跨库原子事务。重新执行前先核对实际状态。原关联备份可供受控恢复，但本包没有一个已验证的自动DB回滚命令。

## 6. 部署顺序与风险边界

1. 先读最新PROJECT_HANDOFF，检查其他聊天的新改动、HEAD和13项候选摘要。
2. 重新核对生产每项原始SHA与manifest.before；有变化则停下来合并，不能覆盖。生产部分文件是CRLF，manifest保存的before是**真实原始字节SHA**；不要仅归一换行就声称原始摘要匹配。
3. 已有旧源备份`/opt/ygobot/data/config-backups/session-identity-20261104-180436`，含manifest。证据`workflow-results/session-identity-backup-20261104.json`。重新核对备份，不能因它存在便跳过校验。
4. 查真实远程在录状态，不能用capture-status本地active=0判定空闲。需要加载时仅一次activation-check，unknown或在录按约定待加载；除非用户另有这次明确例外，不重启。
5. 候选py_compile、上传暂存、原子替换、chown ygo:ygo，重启对应角色，curl健康检查、verify-deployment真实源码摘要。涉及web、collector、QQ三个服务；只重启一个不完整。
6. 失败应恢复旧源并恢复服务；新增文件before=null回滚时才移除。备份在前、替换在后。部署前至少300MB available、每服务重启前至少200MB等既有保护可参考旧部署脚本；不要批量预热/整库扫描。
7. 新代码加载后再预览并受控应用24行修复，记录备份和结果。再以只读接口核对两位玩家的构筑名/first_game_status与来源，不能声称未知首局已恢复。
8. 核实PC实际worker入口、磁盘副本及空闲加载方式；本轮没有找到本机python/pythonw/python3*/py命令行含watch_worker.py的进程，**这不证明所有远程worker离线**。不要拿D盘旧入口猜。PC当前仍未复制/加载新脚本；安卓保持不改。
9. 用户跳过浏览器及功能测试；最小源码/进程/health/自然上传检查仍要做，报告清楚边界，不发送QQ消息。不把文件hash一致当作进程已加载证明。

旧`.tmp-ops/install_continuation_remote_20261104.py`、`deploy_continuation_20261104.py`可参考回滚结构，**不要直接运行**：它们写死旧清单、旧备份和`user_allowed_inflight_restart=True`，不是本次已准备好的安装器。

## 7. 续跑入口与交付要求

- `exports/session-identity-20261104/manifest.json`：最终13文件清单。
- 同目录`repair-plan.json`：24行待修复关联。
- `workflow-results/session-identity-test-plan-20261104.json`：仅规划、未执行。
- `.tmp-ops/prepare_session_repair_20261104.py`：由证据生成清单。
- `.tmp-ops/prepare_identity_candidate_20261104.py`：导出/语法/基线/备份准备，不部署；重跑会新增备份。
- `.tmp-ops/preview_identity_repair_20261104.py`：仅/tmp暂存与生产库只读预览，不部署。
- `.tmp-ops/session-identity-draft-20261104.patch`是**早期WIP**，不能重套；以4b57ebb和manifest为准。

交付时分别报告源码是否安装、哪些服务何时加载、历史修复是否apply、PC是否加载、未知首局还有哪些，以及哪些检查按用户要求跳过。只更新PROJECT_HANDOFF当前状态和证据路径，保留其他聊天记录。不要把候选当已上线，不留无法运行的半套生产文件。

## 执行结果（2026-11-04 18:16–18:20）

- **源码**：13 文件已原子安装到 `/opt/ygobot`；生产 before / 暂存 after / 安装后 after 三组摘要全部匹配；`py_compile` 通过；旧源备份 `/opt/ygobot/data/config-backups/session-identity-20261104-180436`。
- **服务加载**：`ygo-web` 18:16:58 PID72044、`ygo-qq` 18:17:04 PID72064、`ygo-collector` 18:17:14 PID72089；三服务 active、NRestarts=0、8787/8789/8788=200、NapCat 已重连、无 import/语法错误。18:18:11 一条 `watch_api.py` `BrokenPipeError` 是停 worker 导致的长轮询断开，属预期。
- **历史修复**：预览 `rows=24 jobs=8 first_games_invented=0`；`--apply` 结果相同；备份 `/opt/ygobot/data/config-backups/session-repair-1793787457869191646.json`（本地 `workflow-results/session-repair-backup-20261104.json`）。24 个 replay 的 `replay_sessions` 24→0；`stat_games` 24→24、`stat_views` 48→48、`stat_evidence` 39→39 未变；分类 revision 491867→491868；账本 24 行/8 任务、owner ygo(999)；18:17 后新 prefix 关联 0。
- **展示核对（只读 API，非浏览器）**：混沌梓龙 `刻魔恶魔无垢大艺术光道`、麻烦了 `磁石战士`；`inferred_side.reason=first_game_unavailable`，main/extra 完整、side=false，名称保留。
- **PC**：真实入口 `tools/watch_worker_instance.py` → `tools/watch_worker.py`；before `838a6a94…`→after `143b172c…`，备份 `.bak-session-identity-20261104`；6 个 `pp-c4-*` 18:18:11 重启，服务端 6/6 online；18:18 后新上传 2 个，账本 26 行/9 任务。
- **跳过/遗留**：功能、浏览器、QQ 测试按用户要求跳过，未发 QQ；24 条之外的 41 条旧 prefix 关联未批量改写（新代码隔离）；PC 文件未提交；`29ee5cd` 两处提速模块仍缺；安卓、令牌、磁盘/WAL/快照未动。
- **证据**：`workflow-results/session-identity-deploy-20261104.json`、`workflow-results/session-repair-backup-20261104.json`。
