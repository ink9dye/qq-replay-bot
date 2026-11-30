# 02 · 录像重放与事实抽取

> 手册第 2 章 ｜ 更新 2026-11-15 ｜ 上游：[01 采集](01_capture.md) ｜ 下游：[03 构筑](03_deck_and_naming.md)、[05 统计](05_statistics.md)
>
> **一句话**：把 `.yrp` 丢给 `ocgcore` 重放一遍，记录「谁在第几回合抽到/使用了哪张卡、谁赢」，落成一张张可查询的事实表。
>
> 这是全系统**唯一**把「录像」变成「数字」的地方。这里出问题，上面所有统计都不对。

---

## 1. 定位与边界

| 做 | 不做 |
|---|---|
| 重放录像，产出 `*.analysis.json` | 不猜构筑（构筑直接读录像头部，见 03） |
| 记录抽卡、使用、登场、胜负 | 不判断「这局算不算有效」（→ 05 的有效小局） |
| 失败也留墓碑，避免反复重试 | 不自动重试失败录像（人工删 sidecar 才会重来） |

**为什么这么设计**：2 核机器上重放很贵（单条几十秒），而失败大多来自录像本身（版本不一致、脚本缺失），重试没有意义。所以「一次不成就永久放弃，但留下证据」。

---

## 2. 触发：谁在跑、什么时候跑

`bot/statistics_server.py:161` 在 **web 进程**里启动 `draw_analysis_worker`；它是 daemon 线程，不是独立服务。

| 机制 | 规则 | 出处 |
|---|---|---|
| 线程名 | `draw-analysis` | `draw_analysis_worker.py:207` |
| 候选快照 | 每 60 秒重建一次（不是每条都扫库） | `:182-186` |
| 两条间隔 | 成功/失败后 5 秒，其它 2 秒 | `:202` |
| 进程锁 | `data/draw-analysis.lock` 字节锁，防多进程同时跑 | `:114-135,159-163` |
| 内存门 | `MemAvailable < 250MB` 暂停，回升到 300MB 恢复 | `:37-48`，阈值 `:18-19` |
| 内核缺失 | 没有 `runtime/ocgcore.so|.dll` → **线程根本不启动** | `:150-154` |
| 单条超时 | 子进程 `timeout=40` 秒 | `:81-84` |

> 注意：它跟 web 抢内存。内存告急时先停解析、保查询——顺序是刻意的（查询是用户可见的，解析可以晚点）。

---

## 3. 候选与跳过：哪些录像不会被解析

`candidates()`（`:51-66`）只取 `replays.saved_at > now - 14 天`，且路径通过 `safe_replay_file` 校验。
截止时间取 `MIN(最早 saved_at + 14 天, stat_games.expires_at)`（`:54-57`）。

| 跳过条件 | 含义 | 还会不会重试 |
|---|---|---|
| `already_attempted` | 同组任一文件已有 sidecar | **永不**（sidecar 即墓碑） |
| `source_gone` | 文件被 14 天清理删了 | 否 |
| `identity_mismatch` | 文件名/摘要与库记录不符 | 否 |
| 未到 deadline | 还没到期 | 下一轮会再看到 |

**关键行为**：失败也会写 sidecar（`playback='failed', players=[]`），所以「失败 = 已尝试 = 永久跳过」（`:89-111`）。
要重试只能手工删掉对应的 `<xxx.yrp>.analysis.json`——这是运维已知操作，不是 bug。

---

## 4. 重放：`replay_analysis` 怎么跑

`process_one` 用子进程 `python -m bot.replay_analysis <path> --game-root ...`（`:81-84`），避免 ctypes 崩溃带走 web 进程。

| 环节 | 规则 | 出处 |
|---|---|---|
| 引擎 | ctypes 加载 `runtime/ocgcore` | `replay_native.py:618` |
| 版本 | 只接受 `replay_version == 0x1362` | `replay_analysis.py:186-187` |
| 架构 | 只接受 64 位 Python | `:184` |
| 洗牌复现 | YRP2 用 `create_duel_v2(seeds)`；YRP1 用 `mt19937_first(seed)` | `:192-196,312-321` |
| 初始卡组 | `set_player_info` + `new_card(main, loc=1 / extra, loc=64)` | `:199-202` |
| 步数上限 | 10 万步 | `:206,240` |
| 终局判定 | 胜负已分但仍有未消费操作 → 拒绝确认 | `:225-229` |
| 操作耗尽 | `playback='responses_exhausted'`（仍算可用） | `:232-236` |

### 4.1 产出的 sidecar 结构

路径：`<xxx.yrp>.analysis.json`（`:24-25`），`version=4`。

```jsonc
{
  "version": 4, "digest": "...", "recorded_at": 0, "replay_version": 4962,
  "engine_sha256": "...", "database_sha256": "...", "script_sha256": "...",
  "players": [{
    "name": "...", "main": [/* 卡号 */], "extra": [...], "deck_type": "",
    "used_cards": {...}, "extra_appearances": {...},
    "drawn_cards": {...}, "draw_source": "draw|unknown", "draw_record_complete": true
  }],
  "events": [/* 每回合事件摘要 */],
  "first_player": 0, "turns": 7,
  "winner": 0, "result": "win", "result_source": "...", "win_reason": "...",
  "responses_consumed": 1234,
  "warnings": [], "evidence": {...}
}
```

`engine/database/script` 三个 sha256 是**可复现性指纹**：版本不一致时重放结果可能与当时不同，这也是约 0.2% 录像失败的主因。

---

## 5. 导入事实表

`bot/statistics_facts.py:import_replay`（`:132-304`）读 sidecar，写 7 张表。

### 5.1 表关系

```
stat_games(digest)  ──1:1──  stat_fact_revisions(digest)
      │ 1:N
      ├── stat_files(replay_id → replays.id)      // 同一录像的多个副本
      ├── stat_views(digest, player)  ──N:1── stat_builds(fingerprint)
      │        │ 1:N
      │        └── stat_card_facts(digest, player, partition, code)
      ├── stat_exclusions(digest, player, scope)
      └── stat_evidence(digest, kind)
```

| 表 | 关键字段 | 语义 |
|---|---|---|
| `stat_games` | `digest PK, recorded_at, received_at, expires_at, report_version` | 一场录像（不是一局） |
| `stat_views` | `digest+player PK, player_index, build, outcome, first_player, usage_complete, draw_complete` | 一个玩家视角 |
| `stat_builds` | `fingerprint PK, main_complete, extra_complete, side_complete, deck_type` | 构筑内容（同构筑共享） |
| `stat_build_cards` | `build, partition(main/side/extra), code, copies` | 构筑明细 |
| `stat_card_facts` | `digest, player, partition, code, drawn, used, appeared, ...` | 单卡单局事实 |
| `stat_exclusions` | `digest, player, scope, reason` | 人工/规则排除 |
| `stat_evidence` | `digest, kind, source, payload_json` | 旁证（截图/外部证据） |

**两个触发器**：删最后一个 `stat_files` 会自动删 `stat_games`；删最后一个引用某 fingerprint 的 `stat_views` 会自动删 `stat_builds`（`:68-77`）。所以事实表不会留孤儿。

### 5.2 导入的硬校验

| 校验 | 规则 | 出处 |
|---|---|---|
| 人数 | 恰好 2 人、名字互异、非 `[Server]` | `:156-159` |
| 卡组一致 | sidecar 的 main/extra 必须与录像头 `decks_from_replay` 的 `Counter` 完全一致 | `:161-166` |
| 只落两分区 | 只写 `main` + `extra`；`side` 由 Side 推断补（→ 04） | `:181-184` |
| 版本不倒退 | 低 `report_version` 不覆盖高版本已确认事实 | `:188-197` |

> 第 2 条很重要：它挡住了「解析出的卡组与录像头不一致」的坏数据。宁可这局没有事实，也不能让错的卡组进统计。

---

## 6. 抽卡、使用、起手：三个最容易被误解的判定

### 6.1 起手

- 来源：YRP 头里的 `start_hand`（`replay_native.py:429`）。
- 判定：`turn == 0 and remaining[actor] > 0` 时逐张扣减（`replay_analysis.py:57-61`）。
- **含义**：只有第一个回合开始前的抽卡算起手；后续 `MSG_DRAW` 都算「抽到」而不是起手。

### 6.2 抽卡

| 规则 | 实现 |
|---|---|
| 只认 `MSG_DRAW(90)` | `:53-67` |
| 报文长度必须 `2 + 4*count` | `:54-55`，长度不符整条丢弃（防脏数据） |
| 卡号取 `& 0x7fffffff` | 去掉高位标记 |
| `0` 记 `unknown_draws` | 未知卡不计入抽到率分子 |
| 检索/回收不算 | `MSG_MOVE` 不产生抽卡事实（注释 `:134`） |
| 不由「使用」反推 | 用了但没抽到（如从卡组特召）不算抽到 |

### 6.3 使用

| 标签 | 含义 |
|---|---|
| 60 | 召唤 |
| 62 | 特殊召唤 |
| 64 | 反转召唤 |
| 70 | 发动（魔法/陷阱/效果） |

- 归属：`MSG_CHAINING` 取第 8 字节（发动方），其余取第 4 字节（控制方）（`:80-82`）。
- 召唤被无效：由 61/63/65 回填，`MSG_MOVE` 用于撤销待定召唤（`:92-103`）。
- 额外怪兽「登场」单独计 `extra_appearances`，不与「使用」混算（`:126-130`）。

### 6.4 可信度

```
complete = playback ∈ {completed, responses_exhausted}
trusted  = complete 且 initial_draws_accounted 且 unknown_draw_count == 0
```

已有完整记录不被覆盖（`:140-144`）。`draw_complete=0` 的视角在统计里会被单独排除（→ 05）。

---

## 7. 卡号身份：为什么「同一张卡」可能是两个号

见 [03 §6](03_deck_and_naming.md)。这里只记导入层的行为：
「在 other 分区但等价于主/额外卡」的卡会被归并回该分区（`statistics_facts.py:203-212`），避免异画号把一张卡拆成两条事实。

---

## 8. 数据保留与过期

| 对象 | 期限 | 实现 |
|---|---|---|
| 录像文件 | 14 天 | `retention_policy.py`，采集进程清理 |
| 事实（`stat_games.expires_at`） | 14 天 | 导入时写死 |
| sidecar | 跟随录像文件 | 与 `.yrp` 同目录 |
| 解析失败墓碑 | 跟随 sidecar | 删 sidecar 才重试 |

**「14 天」是硬边界**：所有「最近 N 场」「当月」统计都在这个窗口内取数。跨月查询看起来缺数据，先确认是不是被清理了。

---

## 9. 失败模式速查

| 现象 | 原因 | 处理 |
|---|---|---|
| 页面某玩家「抽到率」为空 | 该局 `draw_complete=0` | 正常，样本被排除 |
| 某录像永远没有事实 | sidecar 存在但 `playback=failed` | 需人工删 sidecar 才重试 |
| 解析线程不启动 | 缺 `ocgcore` 或脚本目录 | 看启动日志一行 `Auxiliary is nil` 之类 |
| 解析卡住不动 | 内存门长期低于 250MB | `free -m`，先降其它进程 |
| 事实与录像头卡组不一致 | 被 `Counter` 校验挡住，未导入 | 正常保护，查录像本身 |
| `report_version` 升级后旧数据变少 | 旧 sidecar 版本不匹配，降级为 base-only | 需重新解析（删 sidecar） |

---

## 10. 核实记录（2026-11-15 逐条回查）

> 记号：✅ 成立并补证据 ｜ 🔧 需修正 ｜ ⏳ 仍需线上

| # | 原问题 | 结论 | 依据 |
|---|---|---|---|
| 1 | `VERSION` 升级后的降级路径 | ✅ 两段都读实：`load_report` 版本不符 → 只给构筑/胜负的 base 报告并打 `_facts_base_only=True`；导入侧只在 `version >= old.report_version` 时才替换用卡/抽卡。**并且没有任何清理或重算旧 sidecar 的代码**——worker 的候选只挑「完全没有 sidecar」的 digest，失败也会写一份 `playback='failed'` 的 sidecar 从而永不再试。结论：VERSION 从 4 往上加，**历史录像不会自动重算**，只会让新导入的降级为 base。 | `bot/statistics_import.py:42-45`；`bot/statistics_facts.py:188-197`；`bot/draw_analysis_worker.py:57-67, 89-92` |
| 2 | `turn==0` 起手判定的极端情形 | ✅ 判定就是 `turn==0 and initial_remaining[actor] > 0`，`initial_remaining` 初值 = `start_hand`，每张减一；减到 0 后即使 turn 仍是 0 也不再算起手。所以「非起手被算进起手」只可能发生在 `start_hand` 报大的场景，不是脚本花样。 | `bot/replay_analysis.py:45-72` |
| 3 | `report_version` 内容级防回退 | 🔧 **版本级防回退是有的**：`version < old['report_version']` 直接 `continue`。真正没保护的是「同版本内容变差」——此时 `new_version=False`，但只要这次 `usage_complete` 为真就会替换。 | `bot/statistics_facts.py:188, 195-197` |
| 4 | draw-analysis 与 web 的 CPU 竞争 | ✅ 子进程受同一 cgroup：`deploy/web-cpu-budget.conf` 是 ygo-web 的 drop-in（`CPUQuota=100%`、`CPUWeight=50`），worker 用 `subprocess.run` 起子进程且不另设 cgroup → 与 web 共享这 1 核；另有一道 `MemoryGate` 低内存暂停。 | `deploy/web-cpu-budget.conf`；`bot/draw_analysis_worker.py:46-52, 80-84` |

---

## 11. 相关文档

- [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §数据库
- [`../../topics/QUERY_API.md`](../../topics/QUERY_API.md)：事实表如何被查询
- [`../../topics/RECORDINGS_PERF_20261113.md`](../../topics/RECORDINGS_PERF_20261113.md)：录像链路的性能观测
- [`../KNOWN_ISSUES.md`](../KNOWN_ISSUES.md)：解析失败的已知案例
