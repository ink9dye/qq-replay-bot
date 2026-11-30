# 统计查询最终实施与验收方案（卡片统计 + 录像筛选）

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

日期：2026-11-06。状态：**方案，未启动实现、未部署。** 沿用已有测量，不重复 profiling。

## 1. 目标与边界

- 最终目标：卡片统计与录像筛选在真实页面默认条件、代表性带卡条件、卡片宽表及重报表并发下通过生产验收，然后封版。
- 保持：统计口径、未知值、等价卡、分母、资格规则、phase 语义、冻结算法。
- 允许：共享查询层、批量处理、窄中间表；新增写入必须说明一致性、回填和 WAL 成本。
- 不承诺：2s/3s/5s 是候选目标，不是未经验证的承诺；达不到时给出证据、可实现水平和必要代价。

## 2. 已有证据（不再重复测量）

- 录像默认（离线，10-23～11-06）：**14.58s**；单卡 **32.27s**；排除卡 16.12s；`eligible_views` 热 4.16s / 冷 11.66s；`check_files=False` 冷 2.98s；`snapshot(no facts)` 8.99s。
- 录像 phase：默认四 phase 全选时，旧实现会排除 `first_player/observed_game_no` 未知行；只跳过 phase 的用例结果不一致，不算优化。
- 卡片宽表：cProfile 77.4s；`raw_tables` **55.86s**（32 bucket，单桶 `read_raw_tables` 约 1.5s）；单次全量 facts **16.94s / 225,386 行 / 峰值 83.6MB**（与 55.9s 不可直接比较，仅下界参考）；`_selected_rows` 8.2s（`eligible_views` 8.0s）；`_merge_fact_rows` 4.18s；query 自身 6.95s。
- 门户：`ThreadingHTTPServer`、每请求独立只读连接、临时表随连接；`QueryRefresh` 单 worker + `_query_compute_lock`。轻路径 canary 曾出现资源回退（原因未定位），已回滚；无自然 recordings/card-report，真实并发未验。

## 3. 推荐总体实现（一条主线）

### 3.1 共享资格/存活/phase 快照

新增两个**窄中间表**（只增列/增表，不改旧表）：

- `replay_alive(digest TEXT PRIMARY KEY, alive INTEGER NOT NULL, checked_at REAL NOT NULL)`
  - 由导入/清理事务维护；读请求只查表，不再每次对 14k 文件做 `safe_replay_file`。
  - 缺失行或 `checked_at` 过旧时回退文件检查并回填，避免误排除。
- `stat_view_phase(digest TEXT, player TEXT, observed_game_no INTEGER, updated_at REAL, PRIMARY KEY(digest,player))`
  - 从 capture metadata/导入流程写入；未知保持 NULL，不当作已知。
  - 缺失行回退 `decorate` 的 phase 计算，保证语义不变。

共享查询层 `query_snapshot()`：一次返回合格视角 + alive + phase + deck/build 基础字段；录像和卡片报表共用同一资格/phase 规则。**不做跨请求事实缓存**；表是派生投影，不是新口径。

### 3.2 录像筛选

- 默认/日期/胜负/先后手/phase：在 `query_snapshot()` 上直接筛选；phase 来自表，缺失回退 decorate。
- 只对**当前页**做对手上下文 hydrate 和 `decorate`；`total/unique/metrics` 在全量合格筛选结果上计算。
- 卡条件：保留现有 `stat_card_facts`/`stat_build_cards` 语义；先 SQL/候选集缩小，再按现有规则做精确判断；不改变未知/等价卡。
- 不新增 offset；现有 API 只有 limit，页面上限 2000；如产品要 offset 需单独决定。
- 目标：默认首次结果候选 **2s**、代表带卡 **3s**；达不到则按实测报告。

### 3.3 卡片宽表

- `_selected_rows` 使用共享 `query_snapshot()`；不再重复 `eligible_views`/文件检查。
- `raw_tables`：
  - facts 改为**单次有序读取 + 按 32 bucket 流式聚合**，保留原 `_identity` key（selected keys、versions、builds、projection）和桶缓存失效语义；不再 32 次独立查询/临时表往返。
  - copies 同理单次读取。
  - 逐 bucket 的 `_put/_get` 保留，避免改变 last-success 行为。
- `_report_builds` 先去重再批量插入。
- `_merge_fact_rows`、`ident['codes']`、未知 `None`、`win_rate` 分母保持不变。
- 目标：卡片宽表首次候选 **5s**；不建持久聚合表，不取消分桶。

### 3.4 门户排队

- 查询耗时降下来后，再做**一个有界 light worker**（1 个，不增加多个），预算合计保持原上限（例如 8+8 key、4+4MB、4+4 queue；目录分离），compute 不拿重计算锁。
- 保留 QueryRefresh 的 last-success/提示/后台刷新/失败退避/同条件合并。
- 先做资源校准和 canary；若再次出现未定位资源回退，回滚并停止该项，不把它当作查询提速的替代。

## 4. 新增写入：一致性、回填、WAL

- `replay_alive`、`stat_view_phase` 都是**派生投影**，不改原始事实；读取侧缺失即回退旧路径，避免投影错误改变结果。
- 写入与导入/清理同事务/同批次；只有新增/变化视角写，不对每次查询写。
- 回填：一次性脚本按 `stat_files`/`replays`/capture metadata 生成；幂等，可重跑；回填期间读侧仍可回退。
- WAL：两表规模约 1.4 万/2.6 万行，持续写入仅新录像/变化视角；预计远小于事实表写入；回填一次性 WAL 需 checkpoint 并记录增量。实测后再确认。
- 一致性核对：抽样对比表结果与文件系统/decorate 结果；发现不一致以回退路径为准并修复投影。
- 回滚：代码可忽略两表；表为 additive，保留或删除均不影响旧路径；不删除原表/列。

## 5. 实施阶段、成本、风险

| 阶段 | 内容 | 粗估 |
|---|---|---:|
| P0 | 冻结验收快照/参数、旧实现基线（同环境、交替少量轮次） | 0.5–1h |
| P1 | 两窄表 + 回填 + `query_snapshot()` + 回退路径 | 2–3h |
| P2 | 录像默认/带卡路径、当前页 hydrate、phase | 2–3h |
| P3 | 卡片 `raw_tables` 单次流式 + build 去重 | 3–4h |
| P4 | light worker + 预算分离 + 资源校准 | 1–2h |
| P5 | 生产验收、证据、封版 | 2h |

合计约 **9–14h**，按 5 小时额度分阶段；每阶段结束检查余量，不足则停在可回滚状态。

主要风险：

- 投影表与实际文件/metadata 不一致 → 读侧回退，抽样核对。
- 流式 facts 峰值内存 → 先测基线，设上限；不一次装 225k 行。
- 单 worker/light worker 资源竞争 → 受控 canary，异常回滚。
- 语义漂移 → 固定快照逐字段对照；未知/等价卡/分母单独用例。

## 6. 最终验收

### 用例

1. 真实页面默认：录像四 phase 全选、默认范围；卡片默认宽表。
2. 代表性带卡：单卡、多卡 all/any、not_card、used。
3. 卡片宽表：默认 drawn/1/people。
4. 重报表并发：一张卡片宽表运行时的无卡录像请求。

### 指标

- 首次完整结果（冷，离线固定副本）与缓存结果（生产/同进程）；
- 正确性：固定快照完整字段/顺序/总数/unique/metrics/分母；动态线上差异用新录像/revision 解释；
- 峰值内存：同环境重测旧实现为基准，新实现不超过基准 +10%（177MB 仅暂定参考，不是整机保证）；
- 入库 p95、WAL 增量、web CPU/RSS/线程、503/排队时间；
- 性能：旧、新交替少量轮次，区分冷/热/缓存命中；落在波动内记“未证明收益”。

### 候选目标（非承诺）

- 录像默认首次 ≤2s；代表带卡 ≤3s；卡片宽表 ≤5s；缓存结果更快。
- 重报表并发下无卡录像不以 `query_busy` 等待重锁/worker；允许 light 自身有界排队，但不承诺消除全部 503。

## 7. 完成与停止

- **生产验收通过才算交付**；通过后冻结，不主动追加功能或持续优化。
- 若现有资源下达不到候选目标：提交证据、可实现水平、必要代价（内存/写入/并发取舍），由用户决定接受或停止；不无限扩实验。
- 任一阶段出现正确性、线程/缓存异常或明显资源回退：回滚该阶段，不进入下一阶段。

## 8. 需要用户集中决定

1. 是否批准两个窄中间表及回填/WAL 成本（不批准则目标预计退到 5–10s 级）。
2. 候选目标 2s/3s/5s 是否作为验收目标；达不到时接受“可实现水平”还是停止。
3. 重报表并发验收是否允许一个受控窗口（指定请求/时长），还是只等自然流量。
4. light worker 的预算分配/是否保留（在 P4 资源校准后决定）。

## 9. 当前状态

- 本方案仅文档；未启动新实现/生产操作。
- 下次开始前先检查五小时用量；按 P0→P5 连续推进，不回到零散原型。
