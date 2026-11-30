# 10 · 数据模型与文件布局（附录）

> 手册附录 ｜ 更新 2026-11-15 ｜ 被引用于：[01](01_capture.md)、[02](02_analysis_facts.md)、[07](07_qq.md)、[09](09_jobs_and_resources.md)
>
> **一句话**：整套系统只有**一个主库**（`bot.sqlite3`）+ 若干**单用途小库** + 一堆**文件缓存**。
> 这一章把所有库、表、目录列全，排障时不用再猜「这个数据在哪」。

---

## 1. 目录布局（线上 `/opt/ygobot`）

```
/opt/ygobot/
├─ watch.py  linux_boot.py  statistics_server.py   # 入口脚本
├─ config.json                                     # 线上配置（含密钥，600，不提交）
├─ reference_decks.json  retention_policy.py
├─ bot/                                            # 业务模块
├─ runtime/ocgcore.so                              # 重放内核
├─ tools/                                          # 预计算/备份/诊断
├─ ygopro/  cards.cdb  expansions/  script/  pics/ # 卡库、脚本、卡图
└─ data/
   ├─ bot.sqlite3 (+ -wal, -shm)                   # 主库
   ├─ replays/<玩家>/<文件>.yrp                     # 录像（14 天）
   ├─ replays/.../*.analysis.json                  # 解析 sidecar
   ├─ cache/                                       # 预计算与图片
   │   ├─ roster.json  card-report-*.json  matrix-200-200.json
   │   ├─ deck-images.json  deck-pie/*.png  qq-build-images/*.jpg
   │   └─ side-inference.sqlite3
   ├─ query-cache/last-success/<sha256>.json       # 磁盘 last-success
   ├─ card-images/  card-thumbs/                   # 卡图缓存
   ├─ backup/                                      # 每日 04:15 gzip
   └─ logs/                                        # 运行日志 jsonl
```

---

## 2. 数据库清单

| 库 | 路径 | 用途 | 写入方 |
|---|---|---|---|
| **主库** | `data/bot.sqlite3` | 录像、场次、绑定、订阅、链接、令牌、统计事实、榜单 | collector / web / qq |
| 上传会话 | `data/watch-upload-sessions.sqlite3` | 上传去重 `(digest, job)` | collector |
| 归属账本 | `data/watch-task-owners.sqlite3` | 任务归属与对账 | collector |
| 解析确认 | `data/first-game-confirmations.sqlite3` | 首局确证 | web |
| Side 缓存 | `data/cache/side-inference.sqlite3` | 按构筑指纹缓存推断 | side-inference |
| 卡片中间结果 | `data/cache/card-report.sqlite3` | card-report 中间态（96 条/64MB） | web |
| 查询账号 | `data/query-auth.sqlite3` | 激活码、token、失败计数 | 查询平台 |
| 每日一卡 | `data/daily-cards.sqlite3` | 按 QQ 号固化当天卡 | qq |

> 主库之外的库都是「可重建」的：删了会丢缓存或登录态，但不会丢录像与事实。
> **唯独 `bot.sqlite3` 不能删**，包括 `-wal` / `-shm`（删了等于丢数据，且是明令禁止的「解锁」手法）。

---

## 3. 主库表结构

### 3.1 录像与场次

| 表 | 字段 | 说明 |
|---|---|---|
| `replays` | `id PK, digest, focus_player, rel_path, players_json, ranks_json, recorded_at, saved_at`；唯一 `(digest, focus_player)` | 一条录像 × 一个焦点玩家 |
| `replay_sessions` | `replay_id PK, session_id, game_no` | 把三局串成一场 |

### 3.2 统计事实（`bot/statistics_facts.py:13-78`）

| 表 | 主键 | 说明 |
|---|---|---|
| `stat_games` | `digest` | 一场录像；`expires_at` = 14 天边界 |
| `stat_fact_revisions` | `digest` | 事实版本号（防低版本覆盖） |
| `stat_files` | `replay_id` | digest ↔ 物理文件（一录像多副本） |
| `stat_builds` | `fingerprint` | 构筑内容；`main/extra/side_complete` |
| `stat_build_cards` | `(build, partition, code)` | 分区只能是 `main/side/extra` |
| `stat_views` | `(digest, player)` | 玩家视角；唯一 `(digest, player_index)` |
| `stat_card_facts` | `(digest, player, partition, code)` | 抽到/使用/登场计数 |
| `stat_exclusions` | `(digest, player, scope)` | 排除标记（人工或规则） |
| `stat_evidence` | `(digest, kind)` | 旁证 JSON |

**两个级联触发器**（`:68-77`）：

- 删最后一条 `stat_files` → 自动删 `stat_games`；
- 删最后一条引用某 `fingerprint` 的 `stat_views` → 自动删 `stat_builds`。

所以「录像被清理」会顺着级联把事实一起清掉，不会留孤儿行。

### 3.3 榜单与分类

| 表 | 字段 | 说明 |
|---|---|---|
| `stat_current_top100` | `player PK, rank UNIQUE 1..100, points, official_id` | 当前榜单快照 |
| `stat_roster_state` | `singleton=1` | 版本号、上次成功/失败、连续失败数 |
| `stat_classification_state` | — | 命名 revision（`build_classification.py:11-19`） |
| `stat_build_series` | — | 构筑 → 系列归属 |

### 3.4 用户与推送

| 表 | 字段 |
|---|---|
| `qq_bindings` | `user_id PK, player, updated_at` |
| `subscriptions` | `id, user_id, player, rank_top, notify, created_at`，唯一 `(user_id, player)` |
| `notifications` | `user_id, replay_id, player, status, attempts`，主键 `(user_id, replay_id)` |

### 3.5 链接与令牌

| 表 | 字段 | 说明 |
|---|---|---|
| `share_links` | `token PK, user_id, player, created_at, expires_at, replay_ids_json, range_start` | `/s/` 链接 |
| `stats_links` | `token PK, user_id, created_at, expires_at` | `/stats/` 链接 |
| `watch_tokens` | `id, token_hash UNIQUE, token_hint, worker, owner, label, created_at, expires_at, revoked_at, revoked_by` | 只存 SHA-256 |

### 3.6 归属账本（小库）

`owners(job PK, worker, generation, state, expires, updated)` —— 任务归属，用于上传鉴权与 5 秒对账。

---

## 4. 关系图

```
replays ──1:1── replay_sessions
   │ 1:N (digest)
stat_games ──1:1── stat_fact_revisions
   ├──1:N── stat_files
   ├──1:N── stat_views ──N:1── stat_builds ──1:N── stat_build_cards
   │            └──1:N── stat_card_facts
   ├──1:N── stat_exclusions
   └──1:N── stat_evidence

stat_current_top100 ──(名称匹配)── stat_views.player
subscriptions ──(user_id)── qq_bindings
notifications ──(replay_id)── replays.id
```

**注意**：`stat_views.player` 是**名字**，不是 ID。改名/同名会让关联出错——这是系统一直以来的取舍（名字对齐逻辑见 07 §4.3）。

---

## 5. 文件缓存

| 路径 | 内容 | 失效方式 |
|---|---|---|
| `cache/roster.json` | 排名页数据 | 900 秒 |
| `cache/card-report-100-100.json` / `-200-200.json` | 卡片宽表 | 3600 秒 |
| `cache/matrix-200-200.json` | 矩阵 | 1800 秒 |
| `cache/deck-images.json` | 卡组代表卡 | 30 分钟 |
| `cache/deck-pie/*.png` | 饼图（含分片） | key 含图片可用性签名 |
| `cache/qq-build-images/*.jpg` | 构筑图 | 32 份/64MB，按 key |
| `cache/ocg-pie.json` | OCG 饼图 base64 | 6 小时 |
| `query-cache/last-success/*.json` | 查询 last-success | 256 key/64MB，30 分钟上限 |
| `card-images/` / `card-thumbs/` | 卡图落盘 | 无自动过期 |

**排查顺序**：页面数字不对 → 先看对应 `cache/*.json` 的 mtime → 再看 `query-cache` 的 `saved_at` → 最后才怀疑数据。

---

## 6. 保留与清理

| 对象 | 期限 | 谁清理 |
|---|---|---|
| `.yrp` / `.ydk` | 14 天 | collector（`retention_policy.py`） |
| sidecar | 随 `.yrp` | 同上 |
| 统计事实 | 14 天（`expires_at`） | 级联删除 |
| 备份 gzip | 3 天 | `tools/backup.sh` |
| 分享/统计链接 | 5h / 2h（可长期） | 查询时判过期 |
| 通知记录 | 随 replay | 无独立清理 |
| 卡图缓存 | 长期 | 手动 |

---

## 7. 查询时的三个硬规矩

1. **只读打开**：`sqlite3.connect(uri + '?mode=ro')`，不要用写连接跑统计。
2. **不要热复制**：正在写的库复制出来是坏的；要备份用 `backup.sh` 的 sqlite backup API。
3. **不要 `VACUUM`、不要删 `-wal`**：2 核机器上会锁死全站，且可能丢数据。

---

## 8. 核实记录（2026-11-15 逐条回查）

> 记号：✅ 成立并补证据 ｜ 🔧 需修正 ｜ ⏳ 仍需线上

| # | 原问题 | 结论 | 依据 |
|---|---|---|---|
| 1 | `stat_build_series` / `stat_classification_state` 的字段 | ✅ 已读实：`stat_build_series(build, series)`；`stat_classification_state(singleton, revision)`（单行版本号，用于判断整套分类是否需要重算）。 | `PRAGMA table_info`（本地 `data/bot.sqlite3`） |
| 2 | `first-game-confirmations.sqlite3` 的表结构 | ✅ 单表 `confirmations(digest, session, number, first_digest, players)`。采信条件很严：`session == 'verified-log:' + first_digest`、`number` 在 1–20、且 `players`（JSON）与 `stat_views` 里该 digest 的两名玩家排序后一致。本地无此文件（只有 `bot.sqlite3`），结构由读取 SQL 反推。 | `bot/statistics_identity_confirmations.py:19-35` |
| 3 | `watch-task-owners.sqlite3` 与内存任务板的一致性 | ✅ 读实：单表 `owners(job, worker, generation, state, expires, updated)`，三个索引按 `updated / state+expires / state+job`。对账**不是启动时一次性**，而是 `TaskLifecycle` 线程每 5 秒调 `reconcile()`：扫一批 active 记录，设备令牌失效或 `expires` 过期就 `invalidate`。 | `bot/watch_task_state.py:47-110`；`bot/watch_task_api.py:122-155` |
| 4 | `card-report.sqlite3` 的 96 条 / 64MB 上限来源 | ✅ 常量就在文件头：`MAX_BYTES = 64*1024*1024`、`MAX_ENTRIES = 96`；建库时另用 `PRAGMA max_page_count = 96MiB/page_size` 把文件本身也压在 96 MiB 内。注意「96 条」与「96 MiB」是**两个不同上限**，不是同一个数。 | `bot/statistics_report_intermediate.py:12-13, 63` |

---

## 9. 相关文档

- [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §数据库
- [`../OPERATIONS.md`](../OPERATIONS.md)：备份与恢复
- [`../../topics/QUERY_API.md`](../../topics/QUERY_API.md)：查询侧如何使用这些表
