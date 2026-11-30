# 03 · 构筑提取与卡组命名

> 手册第 3 章 ｜ 更新 2026-11-15 ｜ 上游：[02 事实](02_analysis_facts.md) ｜ 下游：[04 Side](04_side.md)、[05 统计](05_statistics.md)
>
> **一句话**：先从录像头里取出「40 张主卡 + 15 张额外」，再用系列表把卡翻译成字段，最后按张数阈值拼成「刻魔蛇眼」这样的名字。
>
> 这一章回答两个最常见的问题：**「这个人的构筑是哪一副」** 和 **「这个名字是怎么来的、为什么少了某个字段」**。
> 算法与参数属**冻结项**（[`LOGIC_FREEZE.md`](../LOGIC_FREEZE.md)），本章只解释，不构成改动许可。

---

## 1. 两个独立的功能，别混在一起

| 功能 | 输入 | 输出 | 谁用 |
|---|---|---|---|
| **构筑提取** | 录像头里的主卡/额外列表 | 一副「构筑」（`stat_builds` + `stat_build_cards`） | 构筑页、YDK、Side 推断、投入率 |
| **卡组命名** | 构筑里的卡号集合 | 一个中文名（如「圣音ftk恶魔刻魔无垢大艺术光道」） | 排名页、饼图、QQ |

命名**不影响**任何统计分子分母；它只是给人看的标签。名字错了数字还是对的——但用户会以为数字错了，所以它很关键。

---

## 2. 构筑从哪来

### 2.1 源头：录像头，不是解析结果

`watch.py:459-496` `decks_from_replay`：读 YRP 头里的 `main`（≤80 张）与 `extra`（≤15 张），输出前 **reverse**（`:495`，让卡序与游戏内一致）。

- **只有 main 和 extra**，没有 side。YGOPro 录像头本来就不带备牌。
- 导入时要求 sidecar 的 main/extra 与录像头 `Counter` 完全一致（`statistics_facts.py:161-166`），否则整条不导入。

### 2.2 落库

`import_replay` 只写 `main` + `extra` 两个分区（`:181-184`），`side_complete` 恒为 0；Side 由第 4 章的推断补。

### 2.3 指纹

`build_fingerprint`（`statistics_facts.py:87-92`）：

```
main_complete  = main 非空 且 每张 copies 为正整数
extra_complete = extra 全部为正整数
side_complete  = False（导入时）
```

指纹相同 = 同一副构筑，不同玩家/不同场次共享一行 `stat_builds`。这让「同构筑的人数」可以直接 `COUNT`。

### 2.4 构筑有效性

`validate_build`（`:11-64`）：

| 规则 | 结果 |
|---|---|
| main ≤ 60、extra ≤ 15、side ≤ 15 | 超出即 `blocking` |
| main 完整但 < 40 张 | 记 warning（不阻断） |
| 同卡号跨三区合计 > 3 | `blocking` |
| 禁限表 | **不检查**（显式声明 `banlist_checked=False`） |

「不检查禁限」是有意的：录像可能是无限制房、也可能是旧表；用禁限表去卡会误杀真实对局。

---

## 3. 一个人有很多副构筑，展示哪一副

`statistics_population.latest_views`（`:4-33`）：

1. 按 `(session_id, 双方玩家)` 分组；
2. 只保留「有确证 game1」的场次；
3. 取**最近一场的 game1**。

构筑页再由 `main_anchor` 校正为「同场首局且主卡相同」的视角（`statistics_build_detail.py:106-110`，`match_scope_basis` `:219`）。

**为什么必须是第 1 局**：第 2/3 局已经换过备牌，主卡不再是「原始构筑」。用第 2 局当构筑会把 Side 混进主卡，投入率全错。

**已知取舍**：玩家一天换三副卡组时，页面只显示最近那副；想看历史要用录像筛选页按时间翻。

---

## 4. 命名：从卡号到中文名

### 4.1 注册表怎么建

`bot/card_series.py:reference` 读 `data/card-series-reference.json`（官方系列 tag + 人工补丁），`series_naming.build_registry`（`:345-509`）逐条展开：

| 指令 | 作用 | 出处 |
|---|---|---|
| tag | 官方标签下的成员卡 | `:411` 之前 |
| `add` | 往组里加卡（人工补录） | `:411-414` |
| `remove` | 从组里删卡（人工剔除） | `:413-414` |
| `optional` | 仅当核心卡在场时，才把这些卡补进组 | `:429-435` |
| `includes` | 递归并入另一个组的成员 | `:439-455` |
| 等价闭包 | 成员按 `card_identity.expand` 展开成整组卡号 | `:416-417` |
| `ignore_fields` | 这些组不参与反查（避免「泛用卡」抢字段） | `:469-475` |

### 4.2 每张卡算多少张

`count_fields`（`:530-583`）：

```
weighted = main 张数 × 1.0 + extra 张数 × 0.5
```

- 主卡 1 张 = 1；额外 1 张 = 0.5（因为额外只 15 张，不能和主卡同权）。
- 同一张卡**只对自己的字段计一次**，但同时计入所有 `ancestors`（父系列）（`:556-562`）——所以「蛇眼」的卡也会给「炎属性」类父组加分，但不会重复加到同一个组。
- 核心卡（`core_members`）若一张都不在 → 该字段清零（`:571-573`），防止「只有杂鱼卡也算这个系列」。

### 4.3 什么时候出现、出现几个

`DEFAULT_CONFIG`（`:107-126`）：

| 参数 | 默认 | 含义 |
|---|---|---|
| `primary_threshold` | 5 | 主字段门槛（weighted ≥ 5） |
| `secondary_threshold` | 4 | 次字段门槛 |
| `max_fields` | 4 | 名字里最多几个字段 |
| `cluster_specific_ratio` | 0.6 | 主字段的「专属度」要求 |
| `min_main_copies` | 20 | 主卡少于 20 张不命名 |
| `require_primary` | true | 没有主字段就不命名 |

`compose_name`（`:661-703`）：

1. 主字段：weighted ≥ 5，**或在必含集里**；
2. 次字段：weighted ≥ 4，且总数 ≤ `max_fields - 1`；
3. **必含**（`mandatory`）：核心卡全齐的组**无条件加入**，不受 5/4 门槛与 4 字段上限约束（`:679-682`）；
4. 例外（`exceptions` / `exception_order`）：命中即出现，可指定前缀/后缀位置（`:690-697`）；
5. 排序：按「张数升序 → 名长短 → 字典序」拼接（`:688`）——**张数少的放前面**，这是既定风格，不是 bug；
6. 超过 120 字放弃命名（`:699-701`）。

### 4.4 必含（mandatory）的判定

```
qualified = 该组 core_classes 每一类至少有一张在场
mandatory = qualified ∩ 显式组名 − ignore
```

`count_fields` 用**等价类**判定核心是否齐全（`:577-581`），这是 2026-11-15「卡号口径统一」后的行为：同一张卡的不同印刷号算同一张。

### 4.5 版本串

`version_for`（`:290-296`）：

```
series-fields-v3+<等价表摘要前12>:<配置 hash 前16>
```

例：`series-fields-v3+b1e1c0ea3565:e75075536978af74`

用途：判断某副构筑的命名是否需要重算。

**三条通道，按急不急分（2026-11-15 定稿）**：

1. **改组合名 → 只立刻改「页面在展示」的那批**：网页「组合编辑」改名后，`series_naming_admin` 起后台线程跑 `rename_builds()`；它先用 `visible_builds()` 划出前端口径（每人最新一场 ∪ 前百名册/饼图 ∪ 近 `RENAME_FRONT_DAYS=3` 天有对局），这批按 100 副一批立刻重算，其余写进慢速队列。线上实测 `地机`→`地机ftk` 共 820 副，其中只有 **31 副**是页面正在展示的，另 **789 副**入队。进度写 `data/logs/naming-rename.log`，HTTP 立刻返回。
2. **慢速队列 → 历史构筑慢慢追**：`stat_naming_queue`（构筑指纹 + 原因 + 入队时间，持久化、重启不丢）由 `naming_loop` 每轮先取最早 200 副插到待办最前面，消费后 `drop_naming_queue`。空闲 200 副/2 分钟，忙时 50 副/30 分钟。
3. **改阈值/改系列归属/卡库变化 → 全量重算**：版本串会变，待重算是全站量级；同样由 `naming_loop`（每 120 秒一次，`service.py`）在**机器空闲时**按批追：空闲判定 `getloadavg()[0] < max(1.0, 核数×0.6)`，空闲每轮 200 副；忙时每半小时 50 副（用不解析录像的 SQL 口径）。日志「组合命名待重算 N 个…空闲时按批处理」/「忙时小步推进」/「忙时小步更新」。

三条通道共同的底线：**没有任何"立刻全量重算"的入口**。页面上的名字几十秒内正确，历史构筑在机器闲下来以后自己追平。

为什么不再挂在 `sync_replay_facts` 末尾：那里启动要重扫几百个录像，十几分钟不返回，命名会跟着一起“消失”（2026-11-15 实测 15 分钟零日志）。

不需要再手动跑 `python -m bot.series_naming --apply`（一次全量会把 load 顶到 6+、推进几十副，已废弃该用法）。
`apply_plan` 即使跳过也会写版本串（`:1074-1077`），`assign` 会递增 `stat_classification_state.revision`。

---

## 5. 一个真实例子：为什么名字里没有「混沌」

这是 2026-11-15 排查过的案例，能同时说明「必含」「等价类」「字段名额」三件事。

某玩家（当时第 81）最新构筑命名结果：`圣音ftk恶魔刻魔无垢大艺术光道`。
字段张数：光道 8、无垢大艺术 5、刻魔 4.5、恶魔 4、**混沌 3**、预幻 2。

- 「混沌」组核心卡 3 张：`24088928`、`33599853`、`44001993`。
- 玩家用的是 `44001994`（同卡异画），构筑里前两张核心都在，第三张「等价但不同号」。
- 当时 `series_naming` 还没接等价索引 → `qualified=False` → 退回张数判定 → 混沌只有 3 张 → 不到 4，且次字段名额已被「无垢 5 / 刻魔 4.5 / 恶魔 4」占满。
- 即使张数到 4 也进不去（要 ≥5 才能挤掉恶魔）。

**这解释了三条通用规律**：

1. 名字里少一个字段，先看**核心卡是否用了异画号**（现在已按等价类判定，理论上不会再有这个坑）；
2. 次字段有**名额竞争**，不是「够 4 张就一定有」；
3. 想强制出现某字段，正解是加进 `exceptions`（张数 > 0 即出现，绕开门槛与上限），而不是降阈值——影响面小得多。

---

## 6. 卡号身份：一张卡、多个号

### 6.1 为什么会有多个号

- **异画/复刻**：同一张卡不同插画，卡号不同；
- **先行号**：≥1 亿的多为超先行（如 `71599345` 与 `101307067`）。

### 6.2 身份表

`data/card-equivalence.json`：478 组 / 1102 个卡号（截至 2026-11 文档记载；以文件实际为准）。
`bot/card_identity.py`：

| 函数 | 作用 |
|---|---|
| `reference` | 读等价表，带缓存与校验 |
| `codes(code)` | 取同组全部卡号 |
| `canonical(code)` | 取代表号 |
| `expand(codes)` | 展开成整组 |
| `facts` | 查询侧合并：布尔量「有 1 即 1、全 0 才 0、否则 None」；计数「全非空才求和」（`:119-131`） |

### 6.3 曾经的坑

旧逻辑取「最小卡号」，正好落到没有记录的空号 → 「使用量 / 单卡流向」全是 0，约 200 张卡受影响。
现在按身份组汇总。卡库更新后应重跑 `tools/build_card_equivalence.py`；不重跑也不会再出现全 0（因为查询侧已合并）。

---

## 7. 参数在哪、能不能改

| 文件 | 内容 | 谁改 |
|---|---|---|
| `data/series-naming.json` | 阈值、例外、ignore、字段上限 | 网页 `/statistics/deck-naming`（唯一写接口） |
| `data/card-series-reference.json` | 系列归属、core/add/remove/optional | 工具脚本 + 人工 |
| `data/card-equivalence.json` | 卡号身份组 | `tools/build_card_equivalence.py` |
| 代码常量 `DEFAULT_CONFIG` | 上面那批默认值 | 改代码（冻结，需授权） |

**边界**：`normalize_config` 强制 `respect_manual=False`、`overwrite_reference=True`，否则直接报错（`:212-213`）。即「人工命名」不能凌驾于自动命名之上——这是为了避免两套真相。

---

## 8. 失败模式速查

| 现象 | 原因 | 先看 |
|---|---|---|
| 整副卡组叫「未命名」 | 没有主字段（< 5 或无核心） | 构筑页字段张数明细 |
| 名字少了某系列 | 张数不够 / 名额被占 / 核心卡异画号 | §5 三条规律 |
| 名字里出现奇怪的小字段 | `exceptions` 命中（强制出现） | `series-naming.json` 的 exceptions |
| 改阈值后全站名字都变了 | 版本串变化触发全量重算 | `stat_classification_state.revision` |
| 某卡「使用量 0」 | 卡号身份未合并（旧数据） | `card-equivalence.json` 是否含该组 |
| 饼图与构筑页名字不一致 | 饼图用旧快照，构筑页实时 | 缓存时间戳 |
| **改了组合名，饼图/识别还是旧名** | 名字只存在 `stat_builds.deck_type`；旧版「待重算 >5000 就跳过且不记签名」导致永久不重算。现在改名只立刻改前端口径那几十副（`visible_builds`），其余进 `stat_naming_queue` 由后台空闲时追——所以历史构筑（老对局/老链接）会比页面晚几小时才对 | `data/logs/naming-rename.log`（改名进度）；`SELECT count(*) FROM stat_naming_queue`（还有多少在排）；`bot/service.py` 的「组合命名」日志 |

---

## 9. 核实记录（2026-11-15 逐条回查）

> 记号：✅ 成立并补证据 ｜ 🔧 需修正 ｜ ⏳ 仍需线上

| # | 原问题 | 结论 | 依据 |
|---|---|---|---|
| 1 | `optional` 的语义边界 | ✅ 边界清楚，**不存在无条件计入**：optional 卡只并入 `members` 与 `optional_card_groups`；随后若该字段的**核心不在场，`counts[field]` 直接被清零**，所以 optional 卡撑不出一个字段。`optional_counts` 另记一份，只用于展示/诊断，不参与命名。 | `bot/series_naming.py:429-435, 492-497, 571-573` |
| 2 | `cluster_specific_ratio` 的作用点 | ✅ 就在主流程：`select_fields` 里 `floor = filtered[broad] * ratio`，子系列张数 ≥ 该门槛时用更具体的子系列名（命运英雄 优先于 英雄）。 | `bot/series_naming.py:636-648` |
| 3 | `min_main_copies=20` 与「未命名」 | ✅ 生效：`total < min_main_copies` 直接不命名。**本地库实测：10,039 副构筑里 0 副主卡 <20 张**（`stat_builds` join `stat_build_cards.partition='main'`），即这条路径在现有数据上从未触发。 | `bot/series_naming.py:1031`；本地 `data/bot.sqlite3` |
| 4 | 人工命名与自动命名的优先级 | ✅ 已被移除，不是「谁覆盖谁」：`apply_name()` 直接 `raise ValueError('manual_naming_removed')`。`respect_manual` 现在只决定「重算时要不要跳过带人工标记的构筑」，不再表示命名优先级。 | `bot/statistics_deck_naming.py:333-335`；`bot/series_naming.py:830-831` |

---

## 10. 相关文档

- [`../DECK_BUILD_SIDE.md`](../DECK_BUILD_SIDE.md)：构筑与 Side 的口径说明（与本章互补）
- [`../LOGIC_FREEZE.md`](../LOGIC_FREEZE.md)：命名阈值属冻结项
- [`../../topics/WRAPUP_CARD_CODE_IDENTITY_20261109.md`](../../topics/WRAPUP_CARD_CODE_IDENTITY_20261109.md)：卡号身份的决策过程
- [`../../topics/BOT_FREEZE_TODO_20261110.md`](../../topics/BOT_FREEZE_TODO_20261110.md)：命名相关的待办
