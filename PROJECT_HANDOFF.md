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

### 2026-12-03 录像客户端导出中断诊断

- 从实发源码、批清单、归档结构与两次错误核定故障链。登录已自动恢复，导出在验证器源码符号链接及未封口的输入包处先后中断。现行生产助手 SHA16 `853a2b726879104d`。
- 仅在内存副本复现续包报错，保留所有原片与回执。处置条件及证据见 CURRENT_STATE 与录像专题，本次无程序或生产数据回滚项。

### 2026-12-03 录像内存预算、已结算证据压缩与到期生命周期

- 按“期待治本”修现有运维worker：去父进程全卡库预加载、回收回调循环，子进程从unit余额扣算内存，超预算如实pending并交原PC队列；冻结原生验收不改。材料维护只压已结算无租约证据，首次覆盖后还须原片及主库索引均无引用才到期回收；原cron预算/守卫保留，改为每10分钟尝试。当前版本、真实资源和待完成回收/备份只见CURRENT_STATE。
- 原8组定向与一个待修原件前后对照通过；吞吐/索引保护仅补实际受影响项。初次加载发现冻结worker软链依赖，已固定更新前原件恢复真实指纹，窗口核对无数据改写；一次实际压缩与共用副本选择器通过，未重放旧成功/重启业务。PC旧进程不在且无STOP，只触发原任务从import断点恢复，不把examined冒充published。
- 最终SHA16：worker `60047212830e31dc`、PC helper `853a2b726879104d`、清理 `6df763df3858bdf2`、cron `3f643d31ba26dc84`。回滚按CURRENT_STATE两层备份先diff；保留gzip读取及真实冻结原件，完全旧helper须先有界恢复明文。证据`workflow-results/replay-resource-root-20261203/`，无Git提交/推送。
