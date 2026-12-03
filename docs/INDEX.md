# 文档索引（唯一导航入口）

> 只做导航，**不写现状、不追加新闻**。现状看 [`core/CURRENT_STATE.md`](core/CURRENT_STATE.md)；
> 最近改动看 [`../PROJECT_HANDOFF.md`](../PROJECT_HANDOFF.md)；历史过程看 [`wrapup/`](wrapup/README.md)。

## 0. 先读顺序（新对话）

1. 本页（知道去哪找）；
2. [`core/CURRENT_STATE.md`](core/CURRENT_STATE.md) —— **现在是什么**：服务、缓存、定时器、版本、待办；
3. [`../readme.md`](../readme.md) —— 项目定位、常用命令；
4. [`core/INTRODUCTION.md`](core/INTRODUCTION.md) —— 全貌、数据流、口径；
5. 动手前扫 [`core/LESSONS.md`](core/LESSONS.md) 对应主题；
6. 规则类任务读 [`core/LOGIC_FREEZE.md`](core/LOGIC_FREEZE.md) 与 [`core/QQ_OBSERVATION_PERIOD_RULES.md`](core/QQ_OBSERVATION_PERIOD_RULES.md)。

## 0.1 文档结构（从整体到部分）

```text
docs/
├─ INDEX.md                  ← 本页：只做导航
├─ core/
│  ├─ CURRENT_STATE.md       ← 现状：服务/缓存/定时器/版本/待办（唯一）
│  ├─ INTRODUCTION.md        ← 全貌导读
│  ├─ ARCHITECTURE/OPERATIONS/DEPLOY/FEATURES/KNOWN_ISSUES
│  ├─ LOGIC_FREEZE/QQ_OBSERVATION_PERIOD_RULES/WEB_CHECKLIST  ← 硬规则
│  └─ manual/                ← 11 章功能详解
├─ topics/                   ← 现行专题：一个子系统一篇
│  ├─ CARD_LOCAL_DATA_20261123.md
│  ├─ QQ_PROFILE_CACHE_20261123.md
│  └─ …（接口/录像/Side/卡图/性能/容量/带宽）
├─ wrapup/                   ← 历史收尾 + 台账 + 旧交接归档
├─ incident/                 ← 事故复盘
└─ archive/                  ← 一次性方案/旧部署记录（只读）
```

## 1. 按任务找文档

| 任务 | 先看 |
|---|---|
| 改卡片查卡/本地卡库/发布日期 | [`topics/CARD_LOCAL_DATA_20261123.md`](topics/CARD_LOCAL_DATA_20261123.md) |
| 改 QQ `构筑`/`玩家`/胜率/换备缓存 | [`topics/QQ_PROFILE_CACHE_20261123.md`](topics/QQ_PROFILE_CACHE_20261123.md) |
| 改网页、统计口径、卡报/矩阵/饼图 | [`topics/`](topics/README.md) + [`core/manual/06_web.md`](core/manual/06_web.md) + [`core/manual/05_statistics.md`](core/manual/05_statistics.md) |
| 改 QQ 命令、后台任务、出图 | [`core/manual/07_qq.md`](core/manual/07_qq.md) + [`core/manual/09_jobs_and_resources.md`](core/manual/09_jobs_and_resources.md) |
| 部署/回滚/备份 | [`core/DEPLOY.md`](core/DEPLOY.md) + [`core/CURRENT_STATE.md`](core/CURRENT_STATE.md) §9 |
| 线上体检/故障/资源 | [`core/OPERATIONS.md`](core/OPERATIONS.md) + [`core/KNOWN_ISSUES.md`](core/KNOWN_ISSUES.md) |
| 查「以前做过没/当时怎么定」 | [`wrapup/WRAPUP_LEDGER.md`](wrapup/WRAPUP_LEDGER.md) + [`wrapup/`](wrapup/README.md) |
| 一次性方案/旧部署记录 | [`archive/`](archive/README.md) |
| 事故复盘 | [`incident/`](incident/README.md) |

## 2. 五类目录

| 分类 | 导航 | 装什么 | 什么时候看 |
|---|---|---|---|
| 核心 | [`core/README.md`](core/README.md) | 现状、导读、架构、运维、部署、功能、问题、冻结、口径、教训、功能手册 11 章 | 接手、改规则、动网页/QQ、查口径 |
| 现行专题 | [`topics/README.md`](topics/README.md) | 卡片本地数据、玩家档案、接口、录像、Side、卡图、性能、容量、带宽 | 改某个具体功能 |
| 历史收尾 | [`wrapup/README.md`](wrapup/README.md) | 每轮任务的完整收尾 + 台账 + 旧交接流水 | 追溯决策/数字/坑 |
| 事故 | [`incident/README.md`](incident/README.md) | 2026-11-03 内存耗尽整机卡死复盘 | 出故障、判断会不会再炸 |
| 归档 | [`archive/README.md`](archive/README.md) | 一次性方案、部署记录、候选补丁、迁移建议 | 追溯「为什么当时这么做」 |

## 3. 运行环境速查

| 项 | 值 |
|---|---|
| 服务器 | `101.201.108.188`（Ubuntu 24.04，2C2G） |
| 代码 | `/opt/ygobot`（手工 scp，不是 git 仓库） |
| 入口 | 公网统计 `https://101.201.108.188`（nginx → 8789）；旧8787网页跳HTTPS、兼容接口保留；统计后台 `127.0.0.1:8788` |
| 服务 | `ygo-collector`、`ygo-web`、`ygo-qq`、`ygo-replay-api`、NapCat（Docker） |
| 健康 | `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/health` |
| 现状/交接 | [`core/CURRENT_STATE.md`](core/CURRENT_STATE.md) · [`../PROJECT_HANDOFF.md`](../PROJECT_HANDOFF.md) |

## 4. 文档之外的入口

| 位置 | 内容 |
|---|---|
| [`../AGENTS.md`](../AGENTS.md) | 接手顺序、硬性规则、部署/协作约定、文档维护规则 |
| [`core/manual/README.md`](core/manual/README.md) | 11 章功能手册（采集/解析/构筑/命名/Side/统计/网站/QQ/录像库/资源/查询接口） |
| [`../QQ观战统计系统_未来修改计划.md`](../QQ观战统计系统_未来修改计划.md) | 待办总表（历史遗留/已完成） |
| [`../workflow-results/`](../workflow-results/) | 一次性验证产物/截图/证据 |

## 5. 文档维护约定（避免叠加）

1. **现状只写 [`core/CURRENT_STATE.md`](core/CURRENT_STATE.md)**；代码/配置/定时器变更后先改它。
2. **每个子系统只有一份现行专题**（`docs/topics/`）。改功能时改该专题，不新建“又一篇收尾”来覆盖旧文。
3. **本页只做导航**；不要在 INDEX 末尾追加“某天某功能上线”的流水。
4. **`PROJECT_HANDOFF.md` 是滚动日志**：最多 10 条，超过就把最旧移入 [`wrapup/HANDOFF_ARCHIVE_20261123.md`](wrapup/HANDOFF_ARCHIVE_20261123.md)。
5. **历史收尾只追加、不改正文**；新收尾放 `docs/wrapup/`，在 [`WRAPUP_LEDGER.md`](wrapup/WRAPUP_LEDGER.md) 加一行，不在 INDEX 重复。
6. 同一事实只保留一个“最新版本”；其他位置用链接。
7. `docs/` 顶层只放 `INDEX.md`；新文档放进对应分类并在该层 `README.md` 补一行。
