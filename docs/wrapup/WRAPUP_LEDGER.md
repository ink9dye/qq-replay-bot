# 收尾文档台账（WRAPUP 索引）

> **用途**：`docs/` 里有 20+ 篇 `WRAPUP_*`，每篇都是一次任务的完整收尾（背景/改动/验证/回滚/限制）。
> 本文把它们**按主题编成台账**，回答三个问题：这件事做过吗？结论是什么？现在还算数吗？
>
> 配套：[`LESSONS.md`](../core/LESSONS.md)（从这些文档里提炼的可复用教训）、[`INDEX.md`](../INDEX.md)（全量导航）、[`wrapup/README.md`](README.md)（收尾类分类导航，含写收尾的规矩）。
> 更新：2026-11-23 18:15 ｜ 只做索引，不改原文；原文仍是唯一依据。
> 2026-11-23 的卡片/玩家中间数据是**现行专题**（不是收尾），见下方 §0.1，不计入本台账的 WRAPUP 清单。

---

## 0. 怎么用

| 你的问题 | 去哪看 |
|---|---|
| 某个功能为什么这么做？ | 下表按主题找到对应 `WRAPUP`，看「§根因」「§口径」 |
| 这个结论现在还有效吗？ | 看本文「状态」列；被后续取代的会标出来 |
| 当时怎么验证/怎么回滚？ | 原文的「§验证」「§回滚」，通常含 sha256 与备份路径 |
| 还有哪些没做完？ | 本文 §3「待办与未完成项」 |
| 踩过什么坑？ | [`LESSONS.md`](../core/LESSONS.md) |

**状态含义**：`现行` = 做法/口径仍在线；`现行（部分替代）` = 主体仍在，个别结论被后续文档更新；`历史` = 仅作证据，不代表现状；`待办` = 问题仍在。

## 0.1 2026-11-23 现行专题（不在本台账）

| 文档 | 主题 | 状态 |
|---|---|---|
| [`CARD_LOCAL_DATA_20261123.md`](../topics/CARD_LOCAL_DATA_20261123.md) | 本地卡库/发布日期、卡片人口底座、前 50 卡胜率、锁外快路径 | 现行 |
| [`QQ_PROFILE_CACHE_20261123.md`](../topics/QQ_PROFILE_CACHE_20261123.md) | 玩家构筑 1 h、胜率/换备 24 h、历史/当月实时 | 现行 |

现状数字与定时器统一看 [`CURRENT_STATE.md`](../core/CURRENT_STATE.md)；旧交接流水见 [`HANDOFF_ARCHIVE_20261123.md`](HANDOFF_ARCHIVE_20261123.md)。

---

## 1. 网站与统计口径

| 文档 | 日期 | 主题 | 一句话结论 | 状态 |
|---|---|---|---|---|
| [`WRAPUP_WEB_LATENCY_20261107.md`](WRAPUP_WEB_LATENCY_20261107.md) | 11-06→07 | 网页耗时全量优化 | CPU 隔离 + QueryRefresh/last-success + 系列标注缓存；热态 HTML 3ms、API 4–50ms | 现行（部分替代） |
| [`WRAPUP_PIE_LEGEND_20261107.md`](WRAPUP_PIE_LEGEND_20261107.md) | 11-07 | 前百饼图与图例 | 网站生成并保存 PNG，机器人直接取图；切片/交集/图例一套规则 | 现行（交集于 11-12 修） |
| [`WRAPUP_CARD_REPORT_PRECOMPUTE_20261108.md`](WRAPUP_CARD_REPORT_PRECOMPUTE_20261108.md) | 11-08 | 卡片统计/构筑详情预计算 | 8.7 / 5.7 / 20.2ms；约 39% 轮次被守卫跳过 | 现行 |
| [`WRAPUP_CARD_CODE_IDENTITY_20261109.md`](../topics/WRAPUP_CARD_CODE_IDENTITY_20261109.md) | 11-09 | 卡号身份合并 | 478 组 / 1102 号；「决斗者之力」从全 0 恢复到 67/100 人带 | 现行 |
| [`WRAPUP_WEB_MEMORY_SIDE_INFERENCE_20261109.md`](WRAPUP_WEB_MEMORY_SIDE_INFERENCE_20261109.md) | 11-09 | web RSS 60→480MB | 进程内 side inference 整份加载 171MB，已移出 + 改 SQLite | 现行 |
| [`WRAPUP_MATRIX_PRECOMPUTE_20261109.md`](WRAPUP_MATRIX_PRECOMPUTE_20261109.md) | 11-09 | 卡组胜率矩阵提速 | 关掉不用的 series 标注 59→8.1s，默认 200/200 预计算 24–44ms | 现行 |
| [`WRAPUP_CARD_USAGE_GAME1_20261111.md`](WRAPUP_CARD_USAGE_GAME1_20261111.md) | 11-11 | 使用量/单卡流向口径 | 统一走「最近一场有确证首局」；备牌只能报换入证据；无局次全局忽略 | 现行 |
| [`WRAPUP_CARD_WINRATE_ORDER_20261111.md`](WRAPUP_CARD_WINRATE_ORDER_20261111.md) | 11-11 | 单卡胜率先后攻拆分 | 按每个小局的 `first_player`，不是整场首局 | 现行 |
| [`WRAPUP_PIE_INTERSECTIONS_20261112.md`](WRAPUP_PIE_INTERSECTIONS_20261112.md) | 11-12 | 饼图交集漏画 | 均摊后算交集；阶梯宽度按切片份额限幅 | 现行 |
| [`WRAPUP_PIE_REP_IMAGE_20261115.md`](WRAPUP_PIE_REP_IMAGE_20261115.md) | 11-15 | 前百饼图代表卡无图纯蓝 | 代表卡优先选有图编号 + 嵌套卡图兜底 + 缓存键含图源；无垢 23133136→36270527 | 现行 |
| [`RECORDINGS_PERF_20261113.md`](../topics/RECORDINGS_PERF_20261113.md) | 11-13 | 录像筛选慢的全过程 | 观测→排队→预存→事实前移；**起手首次仍约 90 秒** | 现行 + 未完成 |
| [`WRAPUP_RECORDINGS_OPENING_SAMPLE_20261113.md`](WRAPUP_RECORDINGS_OPENING_SAMPLE_20261113.md) | 11-13 | 录像筛选/起手/详情下载 | 起手条件 v3；详情与下载不再重算构筑；下载字节与 digest 一致 | 现行 |

## 2. QQ 与客户端

| 文档 | 日期 | 主题 | 一句话结论 | 状态 |
|---|---|---|---|---|
| [`WRAPUP_DAILY_CARD_PROBABILITY_20261107.md`](WRAPUP_DAILY_CARD_PROBABILITY_20261107.md) | 11-07 | 每日一卡 + 概率运算 | QQ 号+北京日期固定一张；超几何分布无放回计算 | 现行 |
| [`WRAPUP_PLAYER_HISTORY_20261108.md`](WRAPUP_PLAYER_HISTORY_20261108.md) | 11-08 | QQ「当月历史」 | 当月场次/胜率/分数/排名 + 积分走势图 | 现行 |
| [`WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md`](WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md) | 11-09 | 绑定/订阅空格/换备/玩家资料 | §8 换备按换边局座位；§9 只看对手前 200；名次快照 14 天 | 现行 |
| [`WRAPUP_CARD_PROFILE_20261111.md`](WRAPUP_CARD_PROFILE_20261111.md) | 11-11 | 卡片模糊搜索 + 合并资料 | 关键词唯一命中直出，多候选数字选卡；资料合并成一条转发 | 现行 |
| [`WRAPUP_QQ_DELEGATION_TEMP_PRIVATE_20261112.md`](WRAPUP_QQ_DELEGATION_TEMP_PRIVATE_20261112.md) | 11-12 | 管理员代开通 + 临时私聊 | 仅两位 QQ 可代办；临时私聊必须核实保密群成员 | 现行 |
| [`WRAPUP_QUERY_API_ANDROID_20261112.md`](WRAPUP_QUERY_API_ANDROID_20261112.md) | 11-12 | 安卓查询 API 补齐 | 7 个端点可用；**只补服务端，不改安卓代码** | 现行 |
| [`WRAPUP_REPLAY_429_20261110.md`](WRAPUP_REPLAY_429_20261110.md) | 11-10 | 批量下载 429 | 独立 `zone=replay`（20r/s）+ 客户端退避重试 + 节流 | 现行 |
| [`WRAPUP_REPLAY_CLIENT_20261106.md`](WRAPUP_REPLAY_CLIENT_20261106.md) | 11-06 | 安卓带宽补丁/延迟诊断/录像 503 | 含「整文件覆盖导致录像再次 503」事故记录 | 历史（教训现行） |

## 3. 采集与录像库

| 文档 | 日期 | 主题 | 一句话结论 | 状态 |
|---|---|---|---|---|
| [`WRAPUP_20261106.md`](WRAPUP_20261106.md) | 11-06 | 录像库/接口文档合并/构筑 Side | 三个接口的契约摘要；构筑 Side 口径已被后续多次修正 | 历史（接口部分现行） |
| [`WRAPUP_REPLAY_DECK_NAMES_20261107.md`](WRAPUP_REPLAY_DECK_NAMES_20261107.md) | 11-07 | 回放库卡组名一致性 | 对局标签第 1 局优先；按 classification revision 实时刷新；ZIP 目录带卡组名 | 现行 |
| [`WRAPUP_WATCH_TOP200_PRIORITY_20261112.md`](WRAPUP_WATCH_TOP200_PRIORITY_20261112.md) | 11-12 | 前 200 内战最高优先级 | 先分两档（双前 200 / 其余），再在各档内按原 300 秒批次规则 | 现行 |

## 4. 资源与稳定性

| 文档 | 日期 | 主题 | 一句话结论 | 状态 |
|---|---|---|---|---|
| [`INCIDENT_2026-11-03_MEMORY.md`](../incident/INCIDENT_2026-11-03_MEMORY.md) | 11-03 | 内存压力整机假死 | 两次应用层无响应，只能控制台重启；CPU 低不代表有余量 | 证据（风险仍在） |
| [`WRAPUP_MEM2G_20261108.md`](WRAPUP_MEM2G_20261108.md) | 11-07→08 | 2GB 内存治理 + 安卓查询性能 | 内存腾挪 / roster 预计算 / payload 瘦身 18× / card-metrics 缓存 | 现行（部分替代） |
| [`ALERTING_AND_WAL_20261106.md`](../topics/ALERTING_AND_WAL_20261106.md) | 11-06→08 | 告警重构、WAL、降噪 v2 | 160 对/天 → 每天 1 封日报；P1 才弹窗；WAL 截断结论 | 现行 |
| [`STRESS_ANDROID_20261107.md`](../topics/STRESS_ANDROID_20261107.md) / [`STRESS_RESULT_20261107.md`](../topics/STRESS_RESULT_20261107.md) | 11-07 | 容量与带宽 | 查询 1–2 人、观战 30–50 台；瓶颈是内存与全局锁，不是带宽 | 证据 |

## 5. 待办与未完成项（问题侧）

| 事项 | 状态 | 出处 |
|---|---|---|
| 网页查询仍以 `503 query_busy` 表示“已受理、正在算”（前端自动重试 + 进度条）；不重试的客户端会把它当失败，监控也按错误计数。22:15 安卓查构筑的 504 已另案修复（改请求线程计算 + 落盘），当前 `/query-api` 503/429 为 0 | **P3 设计债，暂不改**。若出现非网页客户端 503、或告警误报增多，再改「异步任务」（202 + `refresh_id` + 轮询），需改请求路径与前端 | [`PROJECT_HANDOFF.md`](../../PROJECT_HANDOFF.md) 22:15 条、`.tmp-ops/query-progress-20261122/README.md`（临时） |
| **QQ 偶尔卡死**（心跳缺口 30–110 秒、发送超时丢消息） | P1 待修，已立案取证清单 | [`BOT_FREEZE_TODO_20261110.md`](../topics/BOT_FREEZE_TODO_20261110.md) |
| 网页剩余慢接口（`side-analysis` 12s、`recordings` 26s 等） | 待办，按 P0–P3 排序 | [`WEB_ISSUES_20261109.md`](../topics/WEB_ISSUES_20261109.md) |
| **名册页搜前100以外玩家显示「没有符合条件的玩家」**（本地先过滤 + 等待期无“搜索中”，接口 2.5–16 s） | 待办，仅前端，方案已定未改代码 | [`PLAYER_SEARCH_EMPTY_20261115.md`](../topics/PLAYER_SEARCH_EMPTY_20261115.md) |
| 录像筛选「起手」首次约 90 秒 | 明确未完成，不许当已解决 | [`WRAPUP_RECORDINGS_OPENING_SAMPLE_20261113.md`](WRAPUP_RECORDINGS_OPENING_SAMPLE_20261113.md) |
| 重型 `card-table` 长计算堵队头（197–497 秒） | 未修，需把候选从重型统计分离 | [`RECORDINGS_PERF_20261113.md`](../topics/RECORDINGS_PERF_20261113.md) |
| WAL 约 10MB/s 异常写入来源 | 未定位，靠 2GB 告警兜底 | [`KNOWN_ISSUES.md`](../core/KNOWN_ISSUES.md) P1 |
| 数据库写锁长期持有者 | 未确认，仅有缓解 | [`KNOWN_ISSUES.md`](../core/KNOWN_ISSUES.md) P1 |
| 无异地备份 | 未做（每日本地 gzip，3 天） | [`KNOWN_ISSUES.md`](../core/KNOWN_ISSUES.md) P1 |
| 无 HTTPS / 域名 | 未做 | [`KNOWN_ISSUES.md`](../core/KNOWN_ISSUES.md) P3 |
| 卡组识别覆盖 88%（10 人未命名） | 部分解决 | [`KNOWN_ISSUES.md`](../core/KNOWN_ISSUES.md) P3 |
| 「全部历史 Side」与「最近 5 场」座位口径不一致 | 已知差异，改需授权 | [`WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md`](WRAPUP_QQ_BIND_SIDE_PLAYER_20261109.md) §8 |
| Side 缓存连接未显式关闭 / 查卡跨用户锁 | **已于11-14修复部署**，原“未修”状态由本条更正；QQ卡顿仍另案待查 | [`WRAPUP_SIDE_CARD_RESOURCES_20261114.md`](WRAPUP_SIDE_CARD_RESOURCES_20261114.md) |
| 工作区 348 个根文件 / `.tmp-*` 4.5GB 未整理 | 方案已出，未执行 | [`WORKSPACE_CLEANUP_PLAN_20261109.md`](../archive/WORKSPACE_CLEANUP_PLAN_20261109.md) |

---

## 6. 台账维护约定

1. **新增收尾文档**：在对应主题表加一行（文档 / 日期 / 主题 / 一句话结论 / 状态），并在 [`LESSONS.md`](../core/LESSONS.md) 补该轮的教训（没有新教训就写「无新增」）。
2. **结论被推翻时**：不要删旧行，把状态改成 `历史`，并在新行写明「取代了谁」。
3. **状态列只写四种**：`现行` / `现行（部分替代）` / `历史` / `待办`，便于检索。
4. **待办项结案后**：从 §5 移除，把结果写进对应 `WRAPUP` 与 `LESSONS`。
