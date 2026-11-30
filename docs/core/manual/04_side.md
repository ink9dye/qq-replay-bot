# 04 · Side 换备推断

> 手册第 4 章 ｜ 更新 2026-11-15 ｜ 上游：[03 构筑](03_deck_and_naming.md) ｜ 下游：[06 网站](06_web.md) §3.2、[07 QQ](07_qq.md) `换备`
>
> **一句话**：录像头里没有备牌，所以「他换进了什么」只能靠**同场第 2/3 局比第 1 局多出来的卡**反推。
>
> 这一章解释三件事：**候选怎么来**、**超过 15 张怎么裁**、**为什么网页和 QQ 有时给出不同方向**。

---

## 1. 为什么 Side 只能「推断」

| 事实 | 后果 |
|---|---|
| YGOPro 录像头只带 main + extra | 备牌没被记录 |
| 第 2/3 局的主卡 = 第 1 局主卡 ± 换备 | 差集就是换入/换出 |
| 但玩家可能同时改主卡（临时塞卡） | 差集不一定全是 Side |

所以系统把结果叫「**推断**」而不是「Side 列表」，并在页面上标注证据强度。`LOGIC_FREEZE` 把「Side 筛选」列为冻结项，就是因为这里最容易「看起来能改好、其实改坏」。

---

## 2. 两套实现，两套口径（先记住这个）

| 用途 | 入口 | 实现 | 先/后攻分栏依据 |
|---|---|---|---|
| 构筑页「Side 面板 / 全部历史」 | `/statistics/build` → `side-analysis` | `statistics_build_detail.infer_side` + `statistics_side_analysis` | **场次首局座位**（game1 的 `first_player`） |
| QQ `换备` / 网页「最近 5 场」 | `side-recent` | `statistics_side_recent` | **换边局自己的座位** |

同一场比赛在两边可能被归到不同方向（先攻/后攻）。这是**登记在案的已知差异**，不是 bug；要统一需另开改动并取得授权。

另有一套更老的 `watch.py:499-522 sided_decks`（按「局内出现张数 − 首局」取 max），仍被 `bot/match_history.py:37` 使用。三套并存，查问题时先确认看的是哪一套。

---

## 3. 推断主流程（构筑页口径）

`infer_side`（`statistics_build_detail.py:256-393`）

### 3.1 前置条件（不满足就直接放弃）

| 条件 | 不满足的结果 |
|---|---|
| 所选局 main + extra 完整 | 不推断 |
| 直接 Side 不完整（否则无需推断） | 用直接 Side |
| 同场有**唯一可靠 game1** | `first_game_unavailable` |

### 3.2 找候选：哪些局可以比

历史场次要同时满足（`:293-298`）：

1. 该场 game1 的 main + extra 与基准**完全一致**；
2. 双方配对唯一（不能一对多）；
3. 局次唯一（同一局不能重复计）。

满足的局进入候选池，按卡取**各局最大张数**：

```
pool = ∪ max(copies per game per card)
candidate = pool − combined(当前选中的局)
inferred[code] = max(所有局观测到的张数)
```

**关键：取 max，不累加、不链式。** 第 2 局换进 3 张、第 3 局换进 2 张，结果是 3，不是 5；也不会拿第 3 局去减第 2 局。

### 3.3 打分：先信「本场」，再信「近期」

`weighted_score`（`:319-344`）：

```
score = max( Σ exp(-Δt / 30天),  1.5 × 同对手卡组 tag 加权和 )
score_tau_days = 30
```

- 第一项：越近的场次权重越高（30 天半衰）；
- 第二项：对手是同一副卡组时加成 1.5 倍——因为「对同一个卡组换同样的备牌」是最强证据；
- 取 max 而不是相加，避免两个弱证据叠成一个强证据。

### 3.4 裁到 15 张

| 观测并集 | 处理 |
|---|---|
| ≤ 15 | `full_union`：全保留，**不足不补** |
| > 15 | 排序 `(本场 same_match 优先, score 降, 观测张数降, 卡号升)`，取前 15 |
| 落选 | 写 `latent_cards`：保留但不展示，也不用来补满 |
| 并集本身 > 15 | 标 `conflict` |
| 直接 Side ∪ 推断 > 15 | 同样标 `conflict` |

**为什么不补满 15**：没有证据的卡写进去，等于编数据。页面显示 12 张 Side 是正常的。

### 3.5 每局换入换出明细

`swap_changes`（`:240-253`）逐局对 game1 比较，分区不完整时标 `partial`。
汇总侧 `_combine_change_rows`（`statistics_side_analysis.py:162-178`）同样取 `max` 不求和——与 §3.2 一致。

---

## 4. 构筑页 Side 面板还算了什么

`_side_payload` / `_investment_and_usage`（`statistics_side_analysis.py:287-353`）：

| 指标 | 分母 | 分子 |
|---|---|---|
| 投入率 | 有换边证据、且至少一个换边局胜负明确的场次 | 该卡出现在 Side 的场次 |
| 使用后胜率 | 该卡「换入且 `used=1`」的小局 | 其中获胜的小局 |

- 座位计数按首局 `first_player` 分栏（`:441-445,517-530`），未知单列（`:640-642`）。
- 平局进分母（与全站胜率一致，见 05）。

---

## 5. QQ「换备」：对手视角

`bot/statistics_side_recent.py`：

| 参数 | 默认 | 含义 |
|---|---|---|
| `MAX_TOP_DECKS` | 6 | 取对手前 6 副卡组 |
| `RECENT_MATCHES` | 5 | 每副取最近 5 场 |
| `MIN_SIDE_GAMES` | 3 | 少于 3 局不展示 |
| `OPPONENT_RANK_LIMIT` | 200 | 对手必须是当前前 200 |

流程：

1. 用当前榜单把「我」最近的对局按对手卡组分组；
2. 每组取最近 5 场，收集第 2/3 局相对第 1 局的差集；
3. 按**换边局自己的座位**分「我先攻 / 我后攻」两栏；
4. 每栏不足 3 局不展示，避免 1 局就下结论。

**口径收紧的后果**：`当前构筑 50 场` 在换备里可能只剩 23 场，因为对手必须当前前 200。这是设计，不是丢数据。

---

## 6. 批量推断与缓存

| 组件 | 作用 | 出处 |
|---|---|---|
| `bot/side_inference.py` | 按每人最新视角逐条推断，写缓存 | `:32-101` |
| `bot/side_cache.py` | `entries(build PK, payload, updated)`，只 `INSERT OR IGNORE` | `:18-24,92-108` |
| `bot/side_runner.py` | 单实例锁 + 内存门槛（低于阈值不跑） | `:1-30` |

缓存键是**构筑指纹**，不是玩家：同构筑的人共享推断结果。
`INSERT OR IGNORE` 意味着已存在的条目不会被刷新——构筑没变就不重算；构筑变了指纹就变，自然是新条目。

`side-inference` 已从 web 进程移出（`statistics_server.py:158-160` 注释），由 `side-inference.timer` 独立 oneshot 执行。**该 timer 的 unit 文件不在本地 `deploy/` 里**（见 §9）。

---

## 7. 一个具体的读法示例

某玩家构筑页显示：

```
Side（推断）  12 张
  先攻 3 局：灰流丽 ×2、墓穴 ×1
  后攻 5 局：增殖的G ×3、闪电风暴 ×2
  latent：5 张（未展示）
```

怎么读：

- 12 张 < 15 → 并集本身不足，**没有补满**；
- 先攻/后攻分栏按**首局座位**，不是换边局座位；
- latent 有 5 张 → 说明历史候选超过 15，被裁掉了；想看全量要去 `/statistics/build` 的「全部历史」模式；
- 「3 局」样本很小，页面仍展示，但不要当结论。

---

## 8. 失败模式速查

| 现象 | 原因 | 处理 |
|---|---|---|
| Side 面板空白 | 同场没有唯一 game1 / 构筑不完整 | 正常降级 |
| Side 只有 8 张 | 并集不足，按规则不补 | 正常 |
| 出现「冲突」标记 | 并集 > 15 或 直接 Side ∪ 推断 > 15 | 看 `conflict` 明细 |
| 网页与 QQ 方向相反 | 两套座位口径 | 已知差异，不是 bug |
| 换备里场次远少于构筑页 | 对手必须当前前 200 | 口径收紧 |
| 推断结果长期不变 | 缓存按指纹，构筑未变 | 正常 |

---

## 9. 核实记录（2026-11-15 逐条回查）

> 记号：✅ 成立并补证据 ｜ 🔧 需修正 ｜ ⏳ 仍需线上

| # | 原问题 | 结论 | 依据 |
|---|---|---|---|
| 1 | `side-inference.timer` 的实际调度 | ⏳ 仓库 `deploy/` 无该 unit，但 `statistics_server.py` 的启动注释明确写「同一批次由 side-inference.timer（独立 oneshot，带内存门槛）继续执行」→ **线上存在**。频率与 unit 内容仍不可核。 | `bot/statistics_server.py:151-154` |
| 2 | `side_runner` 的内存门槛数值 | 🔧 默认是 **900MB**，不是 767MB：`--min-available-mb` 默认 900，文件头示例也是 900；`--max-seconds` 默认 300，`TimeoutStartSec=900` 属 unit 层（仓库无）。767MB 应是某次实测的缺口值。 | `bot/side_runner.py:8-18, 125-126, 148-150` |
| 3 | 三套 Side 实现的一致性 | ⏳ 仍成立：`statistics_build_detail.infer_side`、`statistics_side_recent`、`watch.py` 的 `sided_decks` 各算一份；未找到对齐计划或共享内核。 | grep 三个模块 |
| 4 | `side-analysis` 的 `opponent_range` | 🔧 **原判断错**：路由用 `parse_ranges(args)` 从 query 读 `self_range`/`opponent_range`，支持 `100/200/all`，默认 `100/all`；矩阵分支再包一层 `scoped_query`。不是写死 200。 | `bot/statistics_portal.py:606-611, 608-609` |
| 5 | `latent_cards` 是否有出口 | ✅ **有**：构筑页把它们渲染成 `latent N名` 的 chip，门户侧还会补卡名。 | `bot/statistics_build.js:162`；`bot/statistics_portal.py:630` |

---

## 10. 相关文档

- [`../DECK_BUILD_SIDE.md`](../DECK_BUILD_SIDE.md)：Side 口径的权威说明
- [`../../topics/SIDE_ANALYSIS_20261106.md`](../../topics/SIDE_ANALYSIS_20261106.md)：Side 分析的实现与性能
- [`../../wrapup/WRAPUP_WEB_MEMORY_SIDE_INFERENCE_20261109.md`](../../wrapup/WRAPUP_WEB_MEMORY_SIDE_INFERENCE_20261109.md)：Side 推断移出 web 的决策
- [`../../wrapup/WRAPUP_SIDE_CARD_RESOURCES_20261114.md`](../../wrapup/WRAPUP_SIDE_CARD_RESOURCES_20261114.md)：Side 卡资源与阻塞修复
