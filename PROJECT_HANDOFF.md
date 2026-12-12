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

### 2026-12-12 QQ 卡组胜率接续、矩阵汇总与日片差量发布

- 已按授权加载 Web、QQ，交付分支为 master。21 项定向测试通过，真实 1803 格先后攻逐项一致。八张指定卡入口 200，precomputed，106.914 ms，显示 6 行。先攻正常入口 200，1116.863 ms，1743 格。沿用线上统计口径，未发送测试消息。
- 反向胜率由服务器自动查缺。qq_card_cache 0eaa2d7942e45d10、build_card_winrate_all 7e54e09b31bcff67、precompute_qq_card 7fe57cd04b7c9959，回滚 data/config-backups/reverse-backfill-20261212-2220/，仅回退分批策略用 data/config-backups/winrate-fair-20261212-2228/。
- 另获授权的日片 statistics_daily_views 85908788997a384c，2026-12-12T22:17:47 daily_ok days=29 views=9186 bytes=3383296 mode=replace changed=29 removed=0 shared=2。回滚使用 data/config-backups/daily-delta-20261212-2203/ 原文件，随下批加载。
- 仅回退提示时限用 data/config-backups/qq-feedback-20261212-2208/。LF SHA16 为 service 77c649b7031ed36c、qq_diagnostics 77152187d7710dde、game_winrate 121b96e066758b10、statistics_matrix 63bc36a277e32604、statistics_matrix_cell 98dc13fe88676f27、precompute_state d74e5ba4ef596fd7。回滚从 data/config-backups/frontend-20261212-2152/ 恢复 6 文件、属主 ygo:ygo，按授权重启 Web、QQ。详见[调度](docs/topics/PRECOMPUTE_SCHEDULING_20261130.md)与[QQ 卡组胜率](docs/topics/CARD_MATCHUPS_20261109.md)。

### 2026-12-12 前台优先架构、增量卡报与命名调度
- 维护者授权正式加载和 master 交付，四服务依次重启后补采集写入协调。语法、离线事实与卡报一致性、锁竞争、健康及命名实证通过。跨入口 1 秒反馈及按消耗分配仍为设计项。
- LF SHA16 service a04b2a18376223e7、series_naming 48a745a6cf75ccca、eligible_snapshot e8a16431fafdccbc、precompute_card_report 8666797c03b59bf2。回退按[调度专题](docs/topics/PRECOMPUTE_SCHEDULING_20261130.md)逐组撤回，不回写旧库。

### 2026-12-03 QQ 单卡胜率上线与 GitHub 积压交付

- 从 `f022dd5` 起按生产版本同步预存调度、录像、备份、公网、观战派发、只读查询与 QQ。提交和逐文件摘要见[交付清单](workflow-results/github-release-20261203/manifest.json)，清单 LF SHA16 `136a0a8f2b1c5b5b`。GitHub 回滚按主题执行 `git revert`。
- QQ 单卡胜率已接入共用查询，真实档案返回四节点并显示数据时间。首次切换因验收程序读取空心跳自动回滚，修正后已取得新进程心跳；采集器继续运行。生产回滚见[单卡专题](docs/topics/CARD_MATCHUPS_20261109.md)。

### 2026-12-03 录像PC客户端从E盘恢复第13批导入

- 启动原 Windows 计划任务，核对单客户端运行、原导入阶段及同批有效租约。资源让位与后续结算沿用既有机制。
- 客户端 LF SHA16 `eb3b8b4f8c1a5d38`。本次仅恢复运行，暂停沿用原 PC STOP；保留回传文件与线上结算记录。

### 2026-12-03 只读证据与离线研究同步架构上线（WP1–WP5 全套生产已加载）

- 先将漂移的 `precompute_qq_card.py`、`precompute_query_cache.py`、`replay_api.py` 基于线上最新原件精准 rebase（34/34 非-socket + 8792 回环通过）使 14/14 生产基线全部一致；备份至 `/opt/ygobot/data/config-backups/research-evidence-20261203-212404`，14 文件原子替换、13 源码线上编译通过，重启 `ygo-web` / `ygo-collector` / `ygo-replay-api`，`ygo-qq`（PID `2606170`）全程未动。
- 生产一次验收通过：8787/8788 健康 200，8788 真实返回冻结 1.0 `winrate`（200）及 1.1 `card_profile`（200、`schema_1_1_valid=true`、零重算部分交付）/ `meta_overview` / `meta_matrix` / `meta_card_report`（均 200），8791 与公网 8443 未登录 401，8792 研究路由未授权 403。未推 `master`。回执与回滚见 部署回执（本地 `workflow-results/research-evidence/deployment.json`）、验收回执（本地 `workflow-results/research-evidence/acceptance.json`）、发布清单（本地 `workflow-results/research-evidence/RELEASE_RUNBOOK.json`）。

### 2026-12-03 前百构筑分享链接写锁恢复（QQ 已上线）

- 17:29 的命令已命中构筑档案，链接写入阶段失败。生产原版在临时库复现写锁释放后旧事务持续写失败；本地修复后，再发「前百构筑 2」能取得链接，持续占锁时也能看到构筑图。
- 复用 Python 3.12 语法和 5 项定向验证（本地 `workflow-results/deck-share-lock-20261203/tests.txt`）。补丁（本地 `workflow-results/deck-share-lock-20261203/candidate.patch`） SHA16 `16eea0bd79a0c17b`。维护者授权录制期间只重启 QQ，18:02 收到新进程在线心跳，健康 200，采集器 PID 保持。生产验收与备份（本地 `workflow-results/deck-share-lock-20261203/deployment.json`），回滚按[构筑专题](docs/topics/QQ_PROFILE_CACHE_20261123.md)恢复两份源码。

### 2026-12-03 单卡胜率只读证据通道上线

- Web 与采集器已加载。门户返回真实成品，公网 TLS 与未登录 401 验收通过。离线验证覆盖契约、带身份的网关请求和零补算。验收记录（本地 `workflow-results/query-evidence-20261203/acceptance.json`）
- B 和接线补丁 SHA16 为 `a79d6f687e263b25`、`9a4c57ffed575de6`。回滚按[查询专题](docs/topics/QUERY_API.md)和现状记录中的本次备份执行。QQ 专属补丁待单独授权加载，Git 提交按整文件 SHA 要求暂缓。

### 2026-12-03 前百录像覆盖缺口定位与采集派发修复

- 将线上网页名册、现存录像双方名单、玩家统计视角与萌卡战绩及两场房间日志逐一对应，定位到采集派发阶段。数据时间和缺样本玩家见 [CURRENT_STATE](docs/core/CURRENT_STATE.md)。
- 对 edo 场次已补入逐毫秒派单顺序、服务器逐房间随机间隔和本机 PC 接单设备归属，区分日志实录与原因推断。
- 全局冷却及前百单次补盲已加载，仅重启采集器一次，临时停派已撤销。Python 3.12 语法和 15 项定向用例通过，启动清理后完成加载核验。版本 SHA16 `8fe52c76a1b36368` / `6961da0f0d6be983`。成对回滚原件与已结束任务的核对见 [当前状态](docs/core/CURRENT_STATE.md)。

### 2026-12-03 单卡胜率用例、档案处理及 QQ 展示分层（本地候选）

- QQ 和统计查询 API 共用快读、入槽复读和按需落盘；保留快照资格、来源时间与原档案格式。Python 3.12 语法及8项离线用例通过，入口用固定统计样本和真实临时档案。
- 补丁 SHA16 `3e321b589bfb6d5b`，见清单（本地 `workflow-results/card-winrate-query-20261203/manifest.json`）。未上线；本地撤回本次候选即可，后续发布回滚见单卡专题。录像批次无操作。

### 2026-12-03 录像输入包断点自恢复与同批续办

- 生产导出助手以真实源码字节核验签发身份，并将可续写位置与成员摘要一起提交；旧无回执半包自动重建。第13批通过实际下载和WSL输入核验，详见 CURRENT_STATE。
- 助手 SHA16 `e02b4a49d55730cc`。回滚取 `data/config-backups/replay-export-resume-20261203/replay_pc_batch.py`，先核对当前版本；保留已签发批次、原片和其他任务改动。
