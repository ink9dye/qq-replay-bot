# 归档导航（archive）

> **本目录就是「归档」层，正文就在本页旁边**（19 份 + 1 份清单 + 本页）。每份归档件开头都加了「归档于 2026-11-13」的行为提示。
> 返回总导航：[`../INDEX.md`](../INDEX.md) ｜ 其他分类：[`../core/`](../core/README.md) · [`../topics/`](../topics/README.md) · [`../wrapup/`](../wrapup/README.md) · [`../incident/`](../incident/README.md)

## 这里是什么

**当时写给当时人看的**：一次性方案、部署记录、候选补丁、迁移建议。
共同特点：**结论要么已被后续改动取代，要么从未落地**。读它们的唯一理由是**追溯「为什么当时这么做」**，
**不要拿这里的结论当现状** —— 现状看 [`../core/README.md`](../core/README.md) 与 [`../topics/README.md`](../topics/README.md)。

19 份文档 + 1 份清单，按主题分四组。

## 一、录像/查询链路（6 份）

| 文档 | 一句话 | 现在的替代品 |
|---|---|---|
| [`QUERY_API_DEPLOYMENT_20261105.md`](QUERY_API_DEPLOYMENT_20261105.md) | 查询服务端首次部署收尾（`/query-api` 落地过程） | [`../QUERY_API.md`](../topics/QUERY_API.md) |
| [`QUERY_API_ANDROID_20261112.md`](QUERY_API_ANDROID_20261112.md) | 安卓 API 跳转页（仅 9 行，参数已并入总契约 §10） | [`../QUERY_API.md`](../topics/QUERY_API.md) §10 |
| [`QUERY_LATENCY_DIAGNOSIS_20261106.md`](QUERY_LATENCY_DIAGNOSIS_20261106.md) | 「录像/构筑很慢」的只读诊断（未改代码） | [`../RECORDINGS_PERF_20261113.md`](../topics/RECORDINGS_PERF_20261113.md) |
| [`QUERY_REPLAY_AUTH_DOWNLOAD_20261106.md`](QUERY_REPLAY_AUTH_DOWNLOAD_20261106.md) | 录像 503 改认证下载 + 5 小时签名 URL（**机制现行**，故留档） | [`../REPLAY_LIBRARY_20261106.md`](../topics/REPLAY_LIBRARY_20261106.md) |
| [`QUERY_MIGRATION_MERGE_RECOMMENDATIONS_20261105.md`](QUERY_MIGRATION_MERGE_RECOMMENDATIONS_20261105.md) | 安卓查询功能合入建议 | 已落地，见 `../WRAPUP_QUERY_API_ANDROID_20261112.md` |
| [`TOKEN_TASK_CACHE_CANDIDATE_20261104.md`](TOKEN_TASK_CACHE_CANDIDATE_20261104.md) | 令牌任务生命周期、手坑套餐、磁盘缓存候选（未部署） | — |

## 二、性能方案稿（5 份）

| 文档 | 一句话 | 备注 |
|---|---|---|
| [`STATISTICS_PERFORMANCE_20261105.md`](STATISTICS_PERFORMANCE_20261105.md) | 统计等待与 CPU 保护的最初版本 | 已被夜间专项取代 |
| [`QUERY_PERF_DESIGN_20261106.md`](QUERY_PERF_DESIGN_20261106.md) | 查询层性能与可用性设计（设计稿，未改代码） | 部分实现 |
| [`QUERY_PERF_PATCH_PLAN_20261106.md`](QUERY_PERF_PATCH_PLAN_20261106.md) | 查询层补丁设计（示意，未应用） | 未应用 |
| [`STATISTICS_QUERY_OPTIMIZATION_PLAN_20261106.md`](STATISTICS_QUERY_OPTIMIZATION_PLAN_20261106.md) | 卡片统计与录像筛选查询优化方案（P1b/P2/P3） | 部分实现 |
| [`STATISTICS_QUERY_FINAL_PLAN_20261106.md`](STATISTICS_QUERY_FINAL_PLAN_20261106.md) | 上述方案的最终执行计划与验收口径 | 部分实现 |

> 这五份的价值在于**当时的测量数据**（哪些接口几秒、瓶颈在哪），结论请用
> [`../topics/README.md`](../topics/README.md) 里的现行文档。

## 三、QQ 与安卓（5 份）

| 文档 | 一句话 | 备注 |
|---|---|---|
| [`QQ_SEND_GUARD_AND_LOGIN_EVIDENCE_PLAN_20261106.md`](QQ_SEND_GUARD_AND_LOGIN_EVIDENCE_PLAN_20261106.md) | 登录失效取证 + 发送保护方案（实测峰值 10 条/分，限速闸门从未成为瓶颈） | 方案 |
| [`QQ_PROBE_DEPLOY_20261107.md`](QQ_PROBE_DEPLOY_20261107.md) | QQ 转人工后自动探测恢复的部署与回滚 | 已上线 |
| [`QQ_CONFIDENTIAL_AND_HINTS_20261107.md`](QQ_CONFIDENTIAL_AND_HINTS_20261107.md) | 保密命令收紧 + 慢命令延迟提示 + 周报巡检 | 已上线 |
| [`ANDROID_REPLAY_EVIDENCE_REPAIR_PLAN_20261105.md`](ANDROID_REPLAY_EVIDENCE_REPAIR_PLAN_20261105.md) | 安卓录像局次与胜负旁证修复方向（方案，未真机） | 方案 |
| [`ANDROID_SERVER_EVIDENCE_FIX_20261105.md`](ANDROID_SERVER_EVIDENCE_FIX_20261105.md) | 安卓与服务器录像旁证修复清单（方案） | 方案 |

## 四、迁移、存档与工作区（3 份 + 1 表）

| 文档 | 一句话 | 备注 |
|---|---|---|
| [`DEEPSEEK_SESSION_IDENTITY_HANDOFF_20261104.md`](DEEPSEEK_SESSION_IDENTITY_HANDOFF_20261104.md) | 首局场次修复与小轴必含命名的专项交接 | 已完成 |
| [`HISTORY_README_20261102.md`](HISTORY_README_20261102.md) | 2026-11-02 的 `readme.md` 原文存档（**链接已失效，仅存档**） | 存档 |
| [`WORKSPACE_CLEANUP_PLAN_20261109.md`](WORKSPACE_CLEANUP_PLAN_20261109.md) | 工作区整理总方案：根目录 348 文件、`.tmp-*` 4.5 GB、`docs` 58 份的盘点与分批计划 | **本目录结构的来源** |
| [`WORKSPACE_INVENTORY_20261109.csv`](WORKSPACE_INVENTORY_20261109.csv) | 上述方案的配套清单：348 个根文件逐条 + 目录体积 | 数据表 |

## 关于这次整理

`WORKSPACE_CLEANUP_PLAN_20261109.md` 的批次 4 原计划把 `docs/` 物理拆成分类目录并批量改链接。
2026-11-13 执行了：74 份文档 + 1 份清单按 `core/` `topics/` `wrapup/` `incident/` `archive/` 归档，
全库 262 处相对链接同步改写，归档件统一加了头部提示。首个方案曾尝试「只加导航、不搬移」，
在维护者允许移动后改为真分层 —— 现在目录结构本身就是分类，不再依赖导航页兜底。
