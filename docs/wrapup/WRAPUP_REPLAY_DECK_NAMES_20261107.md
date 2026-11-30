# 回放库卡组名一致性收尾（2026-11-07）

> 状态：已部署并重启 `ygo-replay-api`（2026-11-07 21:01:35，MainPID 853010）。
> 结论：第 1 项（索引实时刷新）和第 2 项（ZIP 目录带卡组）已完成；第 3 项（PC 本地 `reference_decks.json`）暂不做。
> 范围：只改回放库的“取哪一局 / 卡组名缓存 / ZIP 目录名”。构筑推断、Side 筛选、命名算法与参数未改，`LOGIC_FREEZE.md` 继续有效。

## 1. 问题

同一名玩家连续几场，回放库显示的卡组名不一致：

```text
11-07 09:47  阿不思轮回虫龙
11-07 09:40  烙印轮回虫龙
11-06 08:44  轮回虫龙
```

PC 端下载的对局文件夹里还有：

```text
1_1 13-44 “沐 风”（未知）vs“Sanae_”（未知）【烙印星辰】.yrp
```

看起来像“同一套牌被识别成三个名字”或“卡组又变成未知”。

## 2. 根因

不是单一原因，是四层叠在一起：

1. **系统按“每一局的主卡组”命名。** `build_fingerprint` 只算主卡 + 额外，不算 Side；BO3 换 Side 后主卡变了就是新 build，名字也跟着重算。
2. **回放库和玩家页取的不是同一局。** 回放库原来取“最后录到的一局”，玩家页取“最早一局”，所以同一场在两个页面可能显示不同名字。
3. **`烙印` / `阿不思` 是同一个字段的两代显示名。** `阿不思` 是命名配置里 `烙印` 组的 `small_name`；旧 build 在配置变更前写成 `烙印`，后台增量命名不会自动重算全部历史构筑，所以两代名字共存。
4. **回放库索引缓存了卡组名，但失效条件没包含分类 revision。** `_data_fingerprint()` 只看 `replays` 的 `COUNT/MAX(id)`；卡组名后来被 `stat_builds` 改了，索引不一定重建；第一次查询又先返回旧索引、后台再重建，PC 客户端不会自动再查。

另外，PC 端 `.yrp` 文件名里的 `（未知）` 是**排名未知**，不是卡组未知；卡组写在后面的 `【...】`。文件名是保存时定死的，后来服务器识别出卡组也不会回写。

文件名拆开看：

```text
1_1 13-44 “沐 风”（未知）vs“Sanae_”（未知）【烙印星辰】.yrp
                 ↑排名未知              ↑排名未知   ↑保存时识别出的卡组
```

沐风没有 `【轮回虫龙】`，是因为 PC 端保存时本地 `reference_decks.json` 里没有这个卡组；服务器统计库后来已经识别出来，ZIP 的 `1_game.json` / `match.json` 里也有，数据没有丢。

## 3. 改动

### 3.1 对局标签改为第 1 局优先

`ReplayStore._player_deck()` 从“按 `recorded_at` 倒序取最后一局”改为：

- 按 `game_no` 升序，第 1 局优先；
- 第 1 局没有卡组名时，顺延到下一局；
- 与玩家页 `statistics_build_detail.match_deck_names()` 的“最早一局”口径一致。

代码：[replay-api/bot/replay_api.py](../../replay-api/bot/replay_api.py#L403-L410)。

### 3.2 卡组名按分类 revision 实时刷新

`replay-api` 的索引拆成两层：

- **结构索引**（对局、玩家、局数、文件）继续缓存；
- **卡组名/系列**在每次 `matches()` 前检查 `stat_classification_state.revision`，变化时同步覆盖缓存：
  - `_build_index()` 的 view 增加 `build` 字段；
  - `_classification_revision()` 读取当前修订号；
  - `_refresh_decks()` 用当前 `stat_builds` / `stat_build_series` 覆盖 `view["deck"]`、`view["series"]`，再重算 `match["decks"]`；
  - 不重建整索引，不返回旧名字，也不依赖后台重建完成。

代码：[replay-api/bot/replay_api.py](../../replay-api/bot/replay_api.py#L192-L268)。

实测：7853 场结构索引构建 6.4s；revision 变化后的 deck 覆盖约 **0.31s**。

### 3.3 ZIP 目录名带当前卡组名

`ReplayStore.folder_name()` 改为：

```text
日期_玩家_卡组_vs_玩家_卡组
```

例：

```text
20261107-1344_沐 风_轮回虫龙_vs_Sanae__烙印星辰
```

- 卡组未知时省略该段，不留尾随下划线；
- 玩家名/卡组名各截 20 字，整个目录名最多 100 字，避免 Windows 路径过长；
- **不改** ZIP 内原始 `.yrp` 文件名和证据路径；
- `Sanae_` 末尾本身有下划线，所以会显示成 `Sanae__烙印星辰`。

代码：[replay-api/bot/replay_api.py](../../replay-api/bot/replay_api.py#L569-L577)。

## 4. 验证

### 4.1 自动化

Linux 临时副本运行 `replay-api/tests/test_replay_api.py`：**20 项全部通过**。

新增覆盖：

- `test_player_deck_uses_first_game`：第 2 局时间更晚，仍取第 1 局；
- `test_player_deck_falls_back_to_next_identified_game`：第 1 局无名时顺延；
- `test_deck_names_refresh_without_new_replay`：没有新录像，只改 `deck_type` + `revision`，API 也能返回新名字；
- 目录名断言：`_甲_耀圣_vs_乙_珠泪`、`_丙_烙印_vs_丁`。

### 4.2 生产数据只读核对

13:44 这场（session `76ab1d79`）：

| 局 | 玩家 | 卡组 |
|---|---|---|
| 第 1 局 | 沐 风 | 轮回虫龙 |
| 第 1 局 | Sanae_ | 烙印星辰 |
| 第 2 局 | 双方 | `None` |
| 第 3 局 | 沐 风 | 轮回虫龙 |
| 第 3 局 | Sanae_ | 烙印星辰 |

- 新 `_player_deck` 取第 1 局：`沐 风: 轮回虫龙`、`Sanae_: 烙印星辰`；
- ZIP 内 `1_game.json` / `3_game.json` / `match.json` 与之一致；`2_game.json` 两边为空；
- 目录名：`20261107-1344_沐 风_轮回虫龙_vs_Sanae__烙印星辰`。

### 4.3 线上启动

```text
active
MainPID=853010
ActiveEnterTimestamp=Sat 2026-11-07 21:01:35 CST
[录像库] 对局索引就绪：7853 场，耗时 6.4s
GET /replay-api/ping → 401（鉴权正常）
```

## 5. 部署与回滚

| 项 | 值 |
|---|---|
| 线上文件 | `/opt/ygobot/bot/replay_api.py` |
| 当前 sha256 | `17ad811b053f9129d54523142bc2597a433e143173bf340d711c8f281f7f462a` |
| 当前备份（1+2 初版） | `/opt/ygobot/data/backup/replay_api.py.20261107-210126`（`0d5604…`） |
| 仅第 1 局改动的备份 | `.../replay_api.py.20261107-205946`（`daeb…`） |
| 原始版本备份 | `.../replay_api.py.20261107-140728`（`110c…`） |
| 服务 | `ygo-replay-api`，只影响录像库查询/下载；不影响录制、QQ、统计网页 |

回滚：

```bash
# 回到 1+2 初版（仍含第1局逻辑）
cp -a /opt/ygobot/data/backup/replay_api.py.20261107-210126 /opt/ygobot/bot/replay_api.py
chown ygo:ygo /opt/ygobot/bot/replay_api.py
systemctl restart ygo-replay-api

# 只回滚第1局改动（保留 1+2；同样要 chown + restart）
cp -a /opt/ygobot/data/backup/replay_api.py.20261107-205946 /opt/ygobot/bot/replay_api.py

# 全部回滚（同样要 chown + restart）
cp -a /opt/ygobot/data/backup/replay_api.py.20261107-140728 /opt/ygobot/bot/replay_api.py
```

## 6. 没做的事 / 已知限制

1. **没有全库重算历史名字。** `烙印` / `阿不思` 两代命名仍共存；本次只统一“取哪一局”，不重写历史标签。要统一需单独批准全库 `series_naming` 重算。
2. **没有更新 PC 端 `reference_decks.json`。** 原始 `.yrp` 文件名仍可能缺 `【轮回虫龙】`；但分享页/下载文件名已在 2026-11-08 改为优先取统计库（见 §9），不再回退 `类型待识别`。
3. **原始 `.yrp` 文件名不会回写。** 已下载的旧文件夹保持旧名字；重新下载才有新目录名。
4. **deck 覆盖会扫全部 `stat_builds` / `stat_build_series`。** 当前 0.31s，可接受；如果 API 并发升高，可改为只查缓存里出现的 build。

## 7. 验收步骤

1. PC 客户端点一次“检索/刷新”；
2. 13:44 那行应显示 `沐 风 · 轮回虫龙`、`Sanae_ · 烙印星辰`；
3. 重新下载该场，顶层目录应带两个卡组名；
4. 打开 `1_game.json` / `match.json`，确认 `decks` 与页面一致；
5. 若仍显示旧名，先确认客户端是否重新查询，再看 `journalctl -u ygo-replay-api` 是否有新的“对局索引就绪”。

## 8. 后续可选

- **全库统一历史名字**：先 dry-run `python3 -m bot.series_naming --root /opt/ygobot --scope everything`，确认影响面后在低峰 `--apply`；会改大量历史标签，需单独授权。
- **让 `.yrp` 文件名在保存时就带卡组**：更新 PC 端 `reference_decks.json` 并重新发客户端；只影响以后保存的录像。
- **进一步降 API 延迟**：deck 覆盖改为只查当前缓存里出现的 build，或加短 TTL 缓存。

## 9. 追加（2026-11-08）：分享页/下载文件名优先取统计库

问题：分享页/下载文件名仍是 `17-51 “给点机会”（32）【类型待识别】vs“小梦白”（99）【混沌巳剑】.yrp`，但统计库里 `给点机会` 已是 `混沌时黑`。

根因：`deck_links.matchup_labels()` 只用 `watch_core.deck_title_for()`（本地 `reference_decks.json` + 卡名兜底），不读 `stat_builds.deck_type`；`混沌时黑` 不在本地参考，回退 `类型待识别`。

改法：

- `deck_links.py` 新增 `_stat_titles(db, replay)`：按 `replay.digest` 查 `stat_views` + `stat_builds`，取当前 `deck_type`；
- `matchup_labels(..., db=None)` 用统计库名字覆盖本地结果，取不到才回退；
- `page_ui.py` / `share.py` 把 `app.store._db` / `self.store._db` 传进去。

验证：新增单测 `StatTitleTests`；用生产库 + 真实 replay 调 `ShareApp.download_name()` 返回：

```text
17-51 “给点机会”（32）【混沌时黑】vs“小梦白”（99）【刻魔混沌巳剑】.yrp
```

部署：`deck_links.py 5411b54b…`、`page_ui.py 2beb0436…`、`share.py e76a439d…`；备份 `data/backup/deck-labels-20261108-220100/`；`ygo-web` 22:01:57 重启，MainPID 1072685，8788/8787 health=200；public `/s/` 的 `ygo-collector` 22:04:07 重启（MainPID 1073372，8789/8787 health=200），已加载新代码。

注意：旧下载文件不会改名；统计库名可能比本地参考更全（`混沌巳剑`→`刻魔混沌巳剑`）。
