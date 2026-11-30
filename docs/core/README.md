# 核心文档导航（core）

> **本目录就是「结论与规则」层，正文就在本页旁边**（12 份 + 本页 + [`manual/`](manual/README.md) 功能手册 11 章）。
> 返回总导航：[`../INDEX.md`](../INDEX.md) ｜ 其他分类：[`../topics/`](../topics/README.md) · [`../wrapup/`](../wrapup/README.md) · [`../incident/`](../incident/README.md) · [`../archive/`](../archive/README.md)

## 什么时候看这一类

接手项目、改口径/规则、动网页、动 QQ 链路之前。**这 12 份是「结论 + 规则」，其余目录都是「过程 + 证据」。**
如果时间只够读两份：先 [`CURRENT_STATE.md`](CURRENT_STATE.md)（现在是什么），再 [`LESSONS.md`](LESSONS.md)（怎么不踩坑）。

## 清单

| 文档 | 一句话 | 性质 |
|---|---|---|
| [`CURRENT_STATE.md`](CURRENT_STATE.md) | **唯一的“现在是什么”**：服务、数据流、缓存/定时器、版本、待办、验证/回滚入口 | **现状** |
| [`INTRODUCTION.md`](INTRODUCTION.md) | 全貌导读：四块拼图、数据怎么走完全程、统计口径、性能与容量、已知风险、上手路径 | 导读 |
| [`LESSONS.md`](LESSONS.md) | 教训库：40+ 条「现象→根因→规矩→出处」+ 一页速查（部署前/验收前/改口径/改性能/改前端/查故障/写收尾） | **动手前必读** |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | 组件、端口、数据流、数据库表、统计口径、外部依赖 | 长期 |
| [`OPERATIONS.md`](OPERATIONS.md) | 日常体检、日志、备份恢复、告警、故障处置、扩容与清理 | 长期 |
| [`DEPLOY.md`](DEPLOY.md) | 改代码流程、文件→服务映射、配置与密钥、回滚、常见坑 | 长期 |
| [`FEATURES.md`](FEATURES.md) | QQ 命令、网页路由、链接权限、卡图与卡名、推送 | 长期 |
| [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md) | 按影响排序的当前问题、限制、已修复清单 | 长期 |
| [`LOGIC_FREEZE.md`](LOGIC_FREEZE.md) | 冻结清单：取源、卡图、构筑推断、Side 筛选、命名算法与参数 | **硬规则，不得擅改** |
| [`DECK_BUILD_SIDE.md`](DECK_BUILD_SIDE.md) | 构筑、Side 与排序规则的具体口径与实现 | 口径 |
| [`WEB_CHECKLIST.md`](WEB_CHECKLIST.md) | 网页改动自检清单：动 `statistics_*.html` / `*.js` / `statistics_portal.py` 必须逐条过 | **硬规则** |
| [`QQ_OBSERVATION_PERIOD_RULES.md`](QQ_OBSERVATION_PERIOD_RULES.md) | QQ 账号观察期纪律、掉线 SOP、换号判据 | **硬规则** |
| [`manual/README.md`](manual/README.md) | **功能详解手册（11 章）**：采集/解析/构筑/命名/Side/统计/网站/QQ/录像库/资源/查询接口，逐个功能写清流程、参数、失败模式 | 长期 |

## 三条最容易踩的边界

1. `LOGIC_FREEZE` 列的项**不许**以「提速」「顺手优化」为由改动，先问维护者；
2. `WEB_CHECKLIST` 是验收门槛，不是建议清单；
3. 观察期内 `restart_napcat_once_*.py` 这类现成脚本在根目录摆着，**不要执行**。
