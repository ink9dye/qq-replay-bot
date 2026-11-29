# 预存调度统一规格：三态 + 优先级（2026-11-30）

> 维护者 2026-11-30 确认：预存/预计算不追求一次性全量。用「就绪 / 运行 / 阻塞」三态分配，忙则等待、恢复续跑。本文只写机制与落地；现状数字见 [`../core/CURRENT_STATE.md`](../core/CURRENT_STATE.md)。

## 1. 三态

| 状态 | 含义 | 退出行为 |
|---|---|---|
| READY 就绪 | 定时到点或退避到期；有 backlog，等待 `batch.lock` | 不驻留，由 timer/重启拉起 |
| RUNNING 运行 | 已持有 `batch.lock` 且资源守卫通过；按预算处理 | 到预算回 READY，不算失败 |
| BLOCKED 阻塞 | 锁被占、守卫不通过、预算用完 | 退出 75，按退避回 READY |
| IDLE 空闲 | backlog=0 | 退出 0，等下个 timer 快速扫描 |

`batch.lock` 是唯一运行槽，同一时刻只允许一个 RUNNING；运行中不抢占，一张卡算完再让。

## 2. 优先级

| 级别 | 任务示例 | 单批预算 | 调度权重 |
|---|---|---|---|
| P0 | 卡片快照、胜率底座、资格、玩家档案刷新、健康检查 | ≤5 分钟 | 最高，随时插队 |
| P1 | 卡报默认、query 预存、前百饼图、QQ 卡胜率热门卡 | 10–15 分钟 | 次高 |
| P2 | QQ 卡胜率冷门卡补齐、卡图同步、历史回填 | 30 分钟 | 有空才跑 |

- READY 按 `(优先级, 等待时长)` 排序；P0 就绪时 P1/P2 不启动。
- 老化：每等 10 分钟提升一档，最高到 P0，防止 P2 饿死。
- P2 只在低 load / 内存充足时运行；守卫触发即 BLOCKED。

## 3. 阻塞与退避

- 锁忙或守卫不通过：退出 75，`RestartSec=180s` 起，按 `RestartSteps=3`、`RestartMaxDelaySec=30min` 指数退避；恢复后回 READY。
- 预算到点：同样退出 75，下一轮继续，已完成结果保留。
- 连续失败（非守卫）达到阈值告警，不无限重试。
- 退避加抖动，避免多个任务同时撞锁。

## 4. 状态账本

`data/cache/precompute-state/<task>.json`，由 `bot/precompute_state.py` 原子写：

```json
{"task":"qq-card-winrate","state":"blocked","priority":"P1","reason":"max_seconds",
 "updated_at":...,"total":930,"remaining":930,"last_code":null,"seconds":0.0}
```

日志事件：`winrate_wait`（阻塞）、`winrate_done`（空闲）、`snapshot_skip/ok` 等保留；任务接入后统一补 `state_*` 语义。

## 5. systemd 落地

- P1 示例（QQ 卡胜率）：`Nice=10`、`IOSchedulingClass=best-effort`、`IOSchedulingPriority=6`；`Restart=on-failure`、`RestartSec=180s`、`RestartSteps=3`、`RestartMaxDelaySec=1800s`。
- 定时：每 2 小时 `:23` 起跑，单批 15 分钟；作为 READY 的踢源。
- 锁：由 `tools/precompute_lock.py` 非阻塞抢 `batch.lock`；抢不到写 `blocked/batch_lock_busy` 并退出 75，抢到后 exec 目标命令并持有锁 FD。
- P0 任务保持各自短周期 timer 与更小 Nice；P2 任务用 `Nice=19`、idle IO。

## 6. 接入现状

- QQ 卡胜率：已落地三态账本、P1 权重、15 分钟预算、3→30 分钟退避；清单 937 个卡号，热门优先；定时任务已切到批量构建器（见 §8）。
- 卡片快照：已写 running/idle/blocked 状态（P0）。
- 卡报预计算：隔壁会话已按 75-retry/等待模式改造，沿用其 drop-in，不重复实现。
- 其余预存任务：保持现有预算与守卫，新增/改动时按本规格接入状态账本与优先级。

## 7. 验证与回滚

- 验证：`--winrate --max-seconds 0` 返回 75 并写 `blocked/max_seconds`；`systemctl show` 核对 Nice/IO/退避；下次 timer 运行后账本应出现 running→blocked/idle。
- 回滚：删除 `91-auto.conf` 与 `50-2300.conf`，恢复备份 `data/config-backups/winrate-auto-20261130-000421/`，`daemon-reload` 并重启 timer；删除 `bot/precompute_state.py` 不影响主服务。

## 8. 批量构建器（2026-11-30）

- `tools/build_card_winrate_all.py`：预载 `stat_build_cards`（8.8k 构筑，约 16 秒）→ 按 20 张卡分块查 `stat_card_facts`（EXISTS 选中集）→ 复用 `card_winrate._summarize`/`_deck_bucket` 生成 payload5+payload20 → 原子写档案。
- 口径验证：灰流丽、决斗者之力 完整 payload 与 `card_winrate.collect` 逐字段比较 **0 差异**（matchups、popular、other、baseline、sample、opening、not_used、opening_not）。
- 性能：实测单卡 42–77 秒、3 张 203 秒（受 I/O 压力影响）；热门优先、跳过 24h 内 schema=2 档案；覆盖 937 张需数小时，按增量批次跑。
- 服务：卡胜率 `91-auto.conf` 的 `ExecStart` 已切到该工具；状态账本、guard、预算等待语义复用。
- 回滚：恢复 `91-auto.conf` 旧 `ExecStart`（`precompute_qq_card.py --winrate`），`daemon-reload`；新工具不写数据库，删除不影响主服务。
