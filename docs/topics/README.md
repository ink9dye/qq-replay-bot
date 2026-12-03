# 现行专题导航（topics）

> **一个子系统一篇**；这里只列“现在仍然有效”的机制/口径/边界。历史过程去 [`../wrapup/`](../wrapup/README.md)，
> 现状数字去 [`../core/CURRENT_STATE.md`](../core/CURRENT_STATE.md)。返回总导航：[`../INDEX.md`](../INDEX.md)。

## 什么时候看

要改某个**具体功能**（卡片、玩家资料、查询接口、录像、Side、卡图、性能、容量、QQ）时，先在这里找对应专题；
找不到再按 [`../core/ARCHITECTURE.md`](../core/ARCHITECTURE.md) 的端口/模块表定位。

## 卡片 / QQ

| 文档 | 一句话 | 状态 |
|---|---|---|
| [`CARD_LOCAL_DATA_20261123.md`](CARD_LOCAL_DATA_20261123.md) | **本地卡库每日同步 + 本地发布日期 + 卡片人口底座 + 前 50 卡胜率档案 + 锁外快路径** | 现行（2026-11-23） |
| [`QQ_PROFILE_CACHE_20261123.md`](QQ_PROFILE_CACHE_20261123.md) | **玩家构筑 1 h、胜率/换备 24 h；历史/当月实时；分享链接实时** | 现行（2026-11-23） |
| [`WRAPUP_CARD_CODE_IDENTITY_20261109.md`](WRAPUP_CARD_CODE_IDENTITY_20261109.md) | 卡号身份合并：同名多号（先行/异画）合并，`card-equivalence.json` | 现行（名字带 WRAPUP） |
| [`CARD_MATCHUPS_20261109.md`](CARD_MATCHUPS_20261109.md) | 单卡胜率 + 对前百卡组 Top5：双方前 100 口径与实现 | 现行 |
| [`CARD_USAGE_SESSION_TODO_20261115.md`](CARD_USAGE_SESSION_TODO_20261115.md) | 单卡图分母与“最新场缺首局”待办 | **待办** |
| [`CARD_IMAGE_PLACEHOLDER_20261116.md`](CARD_IMAGE_PLACEHOLDER_20261116.md) | 卡图统一入口、600 s 冷却、占位图、缺图台账 | 现行 |
| [`CARD_IMAGE_NAMING_SAFETY_20261117.md`](CARD_IMAGE_NAMING_SAFETY_20261117.md) | 串卡治本：写入只按卡密/卡号、猜号只作读兜底 | 现行 |
| [`CARD_IMAGE_SUPERPRE_20261109.md`](CARD_IMAGE_SUPERPRE_20261109.md) | 超先行同号图不可信，只认 super-pre | 现行 |
| [`CARD_IMAGE_AND_DEVICE_DOWNLOAD_20261106.md`](CARD_IMAGE_AND_DEVICE_DOWNLOAD_20261106.md) | 卡图本地缓存、缺图回退、设备页录像下载 | 补充材料 |
| [`QQ_TIMING_OBSERVATION_20261115.md`](QQ_TIMING_OBSERVATION_20261115.md) | QQ 命令排队/线程/计算/出图/发送分阶段观测 | 现行（观测） |
| [`BOT_FREEZE_TODO_20261110.md`](BOT_FREEZE_TODO_20261110.md) | QQ 进程级卡顿 30–110 s、超时后结果丢失 | **待办** |

## 预存 / 调度

| 文档 | 一句话 | 状态 |
|---|---|---|
| [`PRECOMPUTE_SCHEDULING_20261130.md`](PRECOMPUTE_SCHEDULING_20261130.md) | 预存对象分层、共用底座/局部材料/成品边界、三态与优先级、退避和状态账本；周期清单指向CURRENT_STATE | 现行（2026-12-01） |

## 公网安全

| 文档 | 一句话 | 状态 |
|---|---|---|
| [`PUBLIC_WEB_SECURITY_20261202.md`](PUBLIC_WEB_SECURITY_20261202.md) | 公开统计HTTPS、兼容入口、后台隔离、防刷与SSH密钥登录 | 主机与云侧基础核验完成 |

## 接口 / 录像 / Side / 网站

| 文档 | 一句话 | 状态 |
|---|---|---|
| [`QUERY_API.md`](QUERY_API.md) | 服务端总接口契约；§10 为安卓 7 个端点 | 现行（最权威） |
| [`REPLAY_LIBRARY_20261106.md`](REPLAY_LIBRARY_20261106.md) | `/replay-api`：按对局检索、整场下载、限速 | 现行 |
| [`SIDE_ANALYSIS_20261106.md`](SIDE_ANALYSIS_20261106.md) | Side 换入换出：入口、口径、矩阵集合、验收 | 现行 |
| [`MATRIX_FIRST_GAME_20261125.md`](MATRIX_FIRST_GAME_20261125.md) | 矩阵首局命名制、平局不计入胜率；离线候选 | 待部署（2026-11-25） |
| [`WEB_ISSUES_20261109.md`](WEB_ISSUES_20261109.md) | 网页剩余慢接口与结构性问题 | **未修完，待办** |
| [`WEB_PERF_OBSERVATION_20261112.md`](WEB_PERF_OBSERVATION_20261112.md) | 网页耗时观测：分来源排行与探针关联 | 现行 |
| [`WEB_PERF_PHASES_20261114.md`](WEB_PERF_PHASES_20261114.md) | 录像分阶段观测与轮转读取 | 现行 |
| [`RECORDINGS_PERF_20261113.md`](RECORDINGS_PERF_20261113.md) | 录像筛选首屏/队列：部分上线、后端推进 | 现行（部分） |
| [`PLAYER_SEARCH_EMPTY_20261115.md`](PLAYER_SEARCH_EMPTY_20261115.md) | 名册页搜前 100 外玩家“假空结果” | **待办**（仅前端） |
| [`STATS_LINK_FAILURE_20261116.md`](STATS_LINK_FAILURE_20261116.md) | 统计链接失败与恢复：短连接重试、脱敏诊断 | 现行 |
| [`SMALL_WORLD.md`](SMALL_WORLD.md) | 小世界 YDK 网页：浏览器解析/推荐，服务端只读 CDB | 现行 |
| [`SERVICE_BOUNDARIES_20261105.md`](SERVICE_BOUNDARIES_20261105.md) | 观战与网页更新边界（`YGO_STATISTICS_REMOTE_ONLY=1`） | 现行 |

## 容量 / 告警 / 带宽

| 文档 | 一句话 | 状态 |
|---|---|---|
| [`ALERTING_AND_WAL_20261106.md`](ALERTING_AND_WAL_20261106.md) | 告警重构（PSI/重启/OOM/WAL/磁盘）与降噪 | 现行 |
| [`RETENTION_SWEEP_20261130.md`](RETENTION_SWEEP_20261130.md) | 保留期改每日 03:50 批量清理，排在预存之前；窗口 28~29 天 | 现行 |
| [`FACT_SYNC_SKIP_20261130.md`](FACT_SYNC_SKIP_20261130.md) | 启动事实同步按解析版本跳过，重启由 50 分钟降到约 3 分钟 | 现行 |
| [`STRESS_ANDROID_20261107.md`](STRESS_ANDROID_20261107.md) | 容量结论：查询 1–2 人、观战 30–50 台，瓶颈内存/全局锁 | 现行 |
| [`STRESS_RESULT_20261107.md`](STRESS_RESULT_20261107.md) | 受控压测原始结果 | 现行（数据） |
| [`BANDWIDTH_ACCESS_ANALYSIS_20261106.md`](BANDWIDTH_ACCESS_ANALYSIS_20261106.md) | 3M 带宽访问/容量分析 | 现行 |
| [`BANDWIDTH_P0_NGINX_GZIP_20261106.md`](BANDWIDTH_P0_NGINX_GZIP_20261106.md) | nginx JSON gzip 候选 | 候选（未应用） |
| [`BANDWIDTH_ANDROID_PATCH_20261106.md`](BANDWIDTH_ANDROID_PATCH_20261106.md) | 安卓带宽/访问补丁（debug APK 单测） | 候选（未真机） |
| [`WATCH_CAPACITY_20261105.md`](WATCH_CAPACITY_20261105.md) | 观战客户端容量测试程序 | 工具说明 |

## 研究

| 文档 | 一句话 | 状态 |
|---|---|---|
| [`REPLAY_RESEARCH_ROADMAP_20261126.md`](REPLAY_RESEARCH_ROADMAP_20261126.md) | 《从游戏王录像到环境理解》第十二版（双审精修）：离线研究路线（对齐 12-02 本机 WSL 管道与生产现状；第 2 层默认本机 WSL 仅对 L0 离线采集、不增加生产重放负担与代码改动风险，明确历史可重放边界与 `compat_repaired` 四条准入白名单；显式校验 T1 主动认输与技术未知；A 级确证 / B 级附录探索双轨分层与 `τ_0` 闭式公式；DeepSeek 一次性出理解含卡池熟悉度诊断与实测模型 ID 核对） | 现行（第十二版，2026-12-02 双审开工基线） |

## 维护

1. 新机制只建**一篇**专题；不要用“又一版收尾”覆盖旧文；
2. 新文档在本表加一行；历史过程写 `../wrapup/` 并在 `WRAPUP_LEDGER.md` 加一行；
3. 现状数字（缓存量、进度、版本）不写在这里，统一放 `../core/CURRENT_STATE.md`。

- [网页 UI 第二批](WEB_UI_BATCH2_20261125.md) · 七页静态改动、验收及回滚。
