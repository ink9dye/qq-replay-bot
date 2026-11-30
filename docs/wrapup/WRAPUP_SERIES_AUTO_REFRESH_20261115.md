# 组合命名改完不生效：改成「按批自愈」（2026-11-15）

> 触发：用户在卡组命名页把组合「地机」改名成「地机ftk」，饼图与卡组识别仍是「地机」，怀疑饼图没刷新。
> 结论：**不是缓存问题**，是后台自动重算被一道「待重算 > 5000 就整体跳过」的闸门永久挡住。

## 1. 根因（三层，逐层可证）

| 层 | 事实 | 依据 |
|---|---|---|
| 配置已生效 | `data/series-naming.json`（17:53）含 `{"name":"地机ftk","sources":[],"add":[4334811,56910167,92359409]}`；当前版本串 `series-fields-v3+b1e1c0ea3565:5c61d512693b0cc0` | 线上文件 + `version_for()` |
| 名字没重算 | 36,314 副构筑仍挂在旧版本 `…:e75075536978af74`，`deck_type LIKE '%地机ftk%'` 为 **0** | `stat_builds` 聚合 |
| 自动重算被跳过 | `bot.log` 17:54 起每 1–3 分钟：`组合命名待初始化 5,4xx 个构筑；数量过大，先手动运行 bot.series_naming 初始化`；实测 `pending_latest=5,443` | `bot/service.py` 旧 `sync_replay_facts` |

旧逻辑两个致命细节：

1. 闸门 `pending > 5000 → 跳过`。可任何**改名/改阈值**都会让全站版本串变化，待重算必然 5,400+，于是这条路径永远走「跳过」分支。
2. 跳过时**不写 `_series_rules_signature`**，所以每个循环都重新判断「配置变了」，无限重试、无限跳过，永远不会自愈。

下游之所以「全都还是地机」：名字只存在 `stat_builds.deck_type`。饼图 `deck_pie.match_fields()` 解析这个字符串归类，`deck_naming` 直接读字段，饼图/roster 缓存又只按 `stat_classification_state.revision` 失效——名字没变、revision 没涨，刷新缓存自然没用。

## 2. 改法（治本：自愈，不再需要手动跑全量）

| 文件 | 改动 |
|---|---|
| `bot/series_naming.py` | 新增 `pending_series_builds()`（与 `apply_names` 同口径的待重算清单）与 `apply_names_chunk(limit=…)`（只算一批，返回剩余）；`plan/apply_plan` 口径不动 |
| `bot/store.py` | 新增 `pending_series_builds()` / `name_series_builds()`（沿用 `self._lock`，不新开连接） |
| `bot/service.py` | `sync_replay_facts` 去掉 5000 跳过：配置签名一变就落笔 → 取一次待办清单 → 每轮最多重算 `SERIES_NAME_BATCH=800` 个 → 日志写「更新 N 个；剩余 M 个」，直到清零；无新录像时 300s 内不重复建清单 |

设计要点：**待办清单只算一次**（`pending_latest_main` 实测 36.6s，每轮都算会把机器拖死），之后按批消耗；每批实测 400 副 5.3s / 800 副 10.4s，单轮开销约 10 秒，不碰 QQ/NapCat，不新增线程。

## 3. 验证

- 新增 `tests/test_naming_chunk_refresh.py` 3 项：只处理 limit 个并正确报剩余、改名后旧构筑全部刷成新名、无待办时是 no-op。本机与线上 Python 3.12 均 3/3 通过。
- `py_compile` 三文件通过；线上 raw sha256：`series_naming b4cbcb9c79df7cef`、`store fd276dded3ad85b0`、`service bef301f941cbde77`。
- 部署：备份 `data/config-backups/series-auto-refresh-20261115-1830/`（原 sha `6adcdf6717d3905d` / `1e2393828bffd0e1` / `b638f35f88baa538`）→ `scp` → `chown ygo:ygo` → `py_compile` → 重启 **ygo-collector**（用户同意；`active_observations=0`，未碰 QQ/NapCat）。
- 重启后三服务 active，8787/8788 健康 200；`stat_builds` 新版本计数从 68 持续上涨，`地机ftk` 命名开始出现。

## 4. 回滚

恢复备份目录三文件 → `chown ygo:ygo` → 重启 `ygo-collector`（需授权）。回滚后行为退回「待重算过多就跳过」，即改名仍不会自动生效，不要只回滚不告知用户。

## 5. 未做 / 已知

- **参考表变更仍不会触发重算**：版本串只含「等价表版本 + 配置 hash」，不含 `card-series-reference.json` 的摘要。改系列归属（加卡/删卡）仍要手动跑一次；如要治本，需把参考文件摘要纳入版本串，代价是全站一次性重排，未在本次做。
- 阈值边缘的构筑会掉字段：`地机ftk` 组当前只有 3 张卡，主卡 3 张 + 额外 3×0.5 + 1×0.5 = 5.0，刚好压线；投入更少的构筑会整个丢掉该字段（属既有算法，不是本次回归）。想强制出现应加到「例外」。
- 重启瞬间 `_fact_signatures` 为空，会把窗口内录像重扫一遍（既有行为），本次重算实际由「入库命名 + 按批重算」两条路径共同完成。

## 6. 事后修正（2026-11-15 19:03）

上面第 1–3 节的方案**把范围放大了**：改名只需要重算「名字里含该组字段」的构筑，不需要全站 latest 5.4k 副。实际一步到位的做法：

- 定向集合：`SELECT fingerprint FROM stat_builds WHERE deck_type LIKE '%地机%'` → 818 副；
- 逐批 100 副调 `apply_names_chunk(..., builds=..., replay_root=None)`，**不解析录像**，183s 跑完，改名 768 副；
- 结果：库内已无「地机」旧名，全部为「地机ftk…」；`revision` 自增，饼图缓存 TTL 300s 自然过期，无需重启。

结论定稿：**改名 = 定向改名（几十秒级）；后台按批只用于「改阈值/改系列归属」这类真正影响全站的变更**，且不该是改名的第一手段。旧「>5000 跳过且不记签名」仍是真 bug，保留已部署的修复，但不要再把它当作改名的通道。
## 7. 定稿实现（2026-11-15 19:35，已部署并推送）

**改名的正确通道**（几十秒到 3 分钟，不解析录像）：
- `bot/series_naming.py`：`rename_targets()` 取「名字里含该组字段」的构筑（排除只是更长字段一部分的），`rename_builds()` 按 100 副一批重算；
- `bot/series_naming_admin.py`：`update_group(op='rename')` 保存配置后立即 `_queue_rename()` 起后台线程跑上述重算，HTTP 立刻返回，进度写 `data/logs/naming-rename.log`；
- 沙盒实测（线上库副本，820 副）：**34 秒全部改完**；线上真实跑（818 副）：183 秒。

**全量重算的正确姿势**（只在空闲时慢慢做）：
- 独立循环 `naming_loop`（120 秒一次），不再挂在 `sync_replay_facts` 末尾——那里启动重扫 498 个录像，实测 15 分钟不返回，命名日志一条都不出（本次踩到）。
- 空闲判定 `getloadavg()[0] < max(1.0, 核数×0.6)`（2 核=1.2）：空闲每轮 200 副；忙时每半小时 50 副，且用不解析录像的 SQL 口径建清单。
- 上线实证：`[19:30:07] 组合命名待重算；机器正忙，等空闲再继续（忙时只小步追）` → `[19:30:14] 待重算 2667 个构筑，忙时小步推进` → `[19:30:19] 忙时小步更新 0 个；剩余 2617 个`。
## 8. 后续修正：改名再分两层（2026-11-15 20:05，已部署）

第 6–7 节的「改名=定向重算全部含该字段的构筑（820 副/183 秒）」仍然偏重：实测这 820 副里只有 **31 副**是页面正在展示的（每人最新一场 29 + 前百名册 2），其余 789 副只出现在历史对局/老链接里。

现状（以 [WRAPUP_RENAME_TIERED_20261115.md](WRAPUP_RENAME_TIERED_20261115.md) 为准）：
- 立刻改：`visible_builds()` 划出的前端口径（每人最新一场 ∪ 前百 ∪ 近 3 天有对局），几十秒；
- 慢慢改：其余进 `stat_naming_queue` 持久队列，`naming_loop` 空闲 200 副/2 分钟、忙时 50 副/30 分钟消费；
- 改阈值/系列归属仍是版本串全量，同样只在空闲时追。
