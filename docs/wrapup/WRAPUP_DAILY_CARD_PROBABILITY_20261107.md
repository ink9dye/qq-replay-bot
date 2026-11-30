# 收尾：QQ 机器人「每日一卡」+「概率运算」（2026-11-07）

> 状态：**代码已装到线上 `/opt/ygobot`，但 `ygo-qq` 未重启**（按要求由维护者在另一个对话重启）。
> 在重启之前，线上进程仍跑 10:37 的旧代码，两个新命令**不会生效**。

## 1. 需求

1. **每日一卡**：本质是「随机一卡」的换皮，但绑定 QQ 号一天——同一 QQ 当天群聊/私聊/换群都是同一张卡，隔天换。
2. **概率运算**：`概率运算 40 5 5 1` = 40 张牌里有 5 张 A，抽 5 张**至少**抽到 1 张 A 的概率。
3. 两个命令都要在「帮助」里说清楚用法。

## 2. 改动

| 文件 | 改动 |
|---|---|
| `bot/daily_card.py`（新增） | `DailyCards`：`data/daily-cards.sqlite3`，主键 `(user_id, day)`，值为抽到的卡片 JSON；只保留今天和昨天；先抽卡再拿写锁，抽卡/下载失败不落库；`INSERT OR IGNORE` + 回读兜底并发 |
| `bot/probability.py`（新增） | 超几何分布计算与中文输出；参数校验（总数 1–2000、目标数/抽取数/至少命中数的范围）；极小概率不显示成 `0.00%` |
| `bot/card_extras.py` | 新增 `daily_card` 动作（回复 `每日一卡｜YYYY-MM-DD（北京时间）` + 原查卡详情与卡图）；`sqlite3.Error` 纳入兜底，每日一卡单独的失败文案 |
| `bot/commands.py` | 新增 `每日一卡`（不接受多余参数）与 `概率运算`（必须 4 个数字，否则给格式示例） |
| `bot/service.py` | `daily_card` 用 **QQ 号**（`user`）而不是群会话键分派；`probability` 调 `probability_message`，`ValueError` 转成用户提示 |
| `bot/help.py` | 每日一卡改为说明「按QQ号固定一天、群聊/私聊/换群同一张、北京时间0点换」；新增【🎲概率】段，含参数顺序与 `40 5 5 1` 示例 |
| `tests/test_daily_card.py`（新增） | 14 项：存储、跨群/私聊、重启、换日、失败不缓存、非法 QQ 键、路由、免@、权限、帮助 |
| `tests/test_probability.py`（新增） | 7 项：示例数值、互补和 100%、抽完整副牌、非法参数、命令解析、帮助、群/私聊免@、权限 |

## 3. 口径与行为

**每日一卡**

- 绑定键是 **QQ 号 + 北京日期**，不是群号/会话；群聊、私聊、换群同一天都是同一张。
- 首次抽卡写入 `data/daily-cards.sqlite3`；重启后直接读库，不重抽。
- 北京时间 0 点换卡；只保留今天和昨天（不会积累成永久历史）。
- 卡库/网络失败时返回「每日一卡暂时无法获取，请稍后重试；今天已经抽到的卡片不会改变。」，且**不写入失败结果**。
- 群内免@：`parse_command` 能识别就免@（`qq.py` 无需改动，与「随机一卡」一致）。
- 未授权用户与其他命令一样被拒。

**概率运算**

- 参数：`总数 目标数 抽取数 至少命中数`，无放回抽样（超几何分布）。
- 输出：至少命中概率、未达到（命中 0…k-1 张）概率、期望命中张数、口径说明。
- 边界：抽完整副牌且至少命中数=目标数 → 100%；至少命中数上限为 `min(目标数, 抽取数)`。
- 上限 2000 张，避免一条指令把进程算久。

## 4. 验证

测试环境：线上同版本 **Python 3.12.3**（服务器 `/tmp/daily-card-test`，生产代码副本 + 候选文件；不碰生产数据与 QQ）。

| 项目 | 结果 |
|---|---|
| `test_daily_card.py` | 14/14 通过 |
| `test_probability.py` | 7/7 通过 |
| `test_card_extras.py` | 13/13 通过 |
| `test_bot.py` | 20/20 通过 |
| `test_groups.py` | 2 项失败，**改前同样失败**（既有测试未跟 `SLOW_COMMAND_HINTS` 的「录像」提示同步，与本改动无关） |
| Windows 全量套件 | 改前 868 项 / 改后 881 项，失败+错误集合**逐条一致**（86 项，均为环境/过时测试） |

线上安装后只读校验（不重启、不发消息）：

- 6 个文件 sha256 与本机一致；`py_compile` OK。
- `parse_command('每日一卡')` → `{'op': 'daily_card'}`；`parse_command('概率运算 40 5 5 1')` → `{'op': 'probability', 'values': [40, 5, 5, 1]}`。
- 帮助含 3 行新说明。
- 用假卡库跑部署后的 `BotService`：同 QQ 跨群/私聊同一张、不同 QQ 不同、重启不重抽、次日换卡（`PROD_CHECK_PASS`）。
- **未重启**：`ygo-qq` MainPID 707404（启动于 10:37:34）、`NRestarts=0`、`qq-status=online`；`ygo-collector`/`ygo-web` active，8787/8788 health 200。

## 5. 部署与回滚

- 备份：`/opt/ygobot/data/config-backups/daily-card-20261107-105738/`（原始 `card_extras.py`、`commands.py`、`help.py`、`service.py` + `SHA256SUMS.before`）。
- 当前线上文件（sha256 前 16）：

| 文件 | sha256 前 16 |
|---|---|
| `bot/daily_card.py` | `4819eccf6f816063` |
| `bot/probability.py` | `b9e10434b9c480fd` |
| `bot/card_extras.py` | `e756f1cc0590875a` |
| `bot/commands.py` | `1b4130cd81b23d04` |
| `bot/help.py` | `26ee67d3267e05e7` |
| `bot/service.py` | `97a6af0283735dc3` |

回滚（会把两个新命令一起去掉，之后需要再重启一次 `ygo-qq` 才生效）：

```bash
b=/opt/ygobot/data/config-backups/daily-card-20261107-105738
cp -a $b/bot/card_extras.py $b/bot/commands.py $b/bot/help.py $b/bot/service.py /opt/ygobot/bot/
rm -f /opt/ygobot/bot/daily_card.py /opt/ygobot/bot/probability.py
chown ygo:ygo /opt/ygobot/bot/*.py
systemctl restart ygo-qq
```

## 6. 重启后怎么验（给下一个对话）

> 观察期内不要为了测试主动发群消息；等真实用户触发，或只在私聊/自测号验证。

1. `systemctl is-active ygo-qq`、`NRestarts=0`、`qq-status.json` 的 `state=online`。
2. `journalctl -u ygo-qq --since '5 min ago' | grep -iE 'traceback|importerror'` 无输出。
3. 真实发一句 `每日一卡`：应回「每日一卡｜YYYY-MM-DD（北京时间）」+ 卡图 + 效果；同一 QQ 再发一次、换个群发、私聊发，都应是同一张。
4. 真实发一句 `概率运算 40 5 5 1`：应回「至少命中 1 张：50.66% / 未达到（命中 0 张）：49.34% / 期望命中：0.625 张」。
5. 首次使用若卡库过期，会先下载卡库（与「随机一卡」相同，可能多等几秒）。
6. 新状态文件：`/opt/ygobot/data/daily-cards.sqlite3`（首次使用后出现，属正常，不进 git）。

## 7. 证据

`workflow-results/daily-card-20261107/`：

- `full-tests-before.log` / `full-tests-after.log`（Windows 全量套件改前/改后）
- `daily-card-tests*.log`、`probability-tests*.log`
- `prod-check.py`（部署后行为校验）、`verify-installed.py`（安装校验）
- `deploy-final.sh`（本次安装脚本，含「未被其他会话改动」的前置校验）
- `sitecustomize.py`（Windows 沙箱下跑测试用的临时 shim，仅测试用）

交付分支：`delivery/daily-card-20261107`（基于 `1bd0852`），本地提交 **`d15b97c`**（10 个文件，+463/−1）。
**推送状态**：本机缺少 GitHub 凭据（`could not read Username for 'https://github.com'`），`git push` 未成功；提交已在本地分支，凭据可用时直接
`git push -u origin delivery/daily-card-20261107` 即可。
