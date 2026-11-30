# 待办：机器人偶尔卡死（QQ 进程级卡顿）

> **关键词**：机器人偶尔卡死 / 偶尔卡死 / 没反应 / 卡住 / ygo-qq 卡顿
> **状态**：待修复（2026-11-10 立案，只做过只读排查，未改任何代码与线上配置）
> **优先级**：P1（用户可感知；每次影响 1–2 条回复，单次卡顿 30–110 秒）
> **影响面**：QQ 回复延迟/丢失；网页、采集、录像不受影响
> **入口**：新对话可以直接说「修机器人偶尔卡死」，先读本文件，再按 §6 取证、§5 选方案。
> **2026-11-11 增补**：§11 登记两处以线上文件为基准、已隔离复现的 P2 待办（Side 缓存连接释放、查卡跨用户锁阻塞），均未修复；尚未确认与本页主故障的因果关系。

---

## 1. 一句话

不是掉线、不是崩溃：机器人在**内存/IO 打满**时，整个 QQ 进程（含 WS 读循环与心跳）被换出或阻塞几十秒到两分钟，期间消息全部堆积，恢复后一次性处理；个别发送会撞上 8 秒超时，那条回复**永久丢失**。

## 2. 用户视角现象

- 群里发指令后，机器人几十秒到一两分钟没反应，之后突然连着回好几条；
- 偶尔某条结果**永远不来**（例如 `前百饼图` 只回了「生成中」，图没到）；
- 同一时间网页、采集一切正常；过一会儿自己就好了，从不留 `Traceback`。

## 3. 已确认事实（2026-11-10 11:38–11:50，只读取证）
| 时间 | 事实 |
|---|---|
| 11:38:41 | `前百饼图` → 回了「生成中，约几秒…」 |
| 11:38:55 | 出图的 `send_group_msg` **超时 8.8s**（`TimeoutError`、`delivery_uncertain=true`）→ NapCat 无发送记录，**图确实丢了** |
| 11:39:03 | `前百构筑 亚马逊` 的确认语发送超时 8.0s（同一 trace 的结果 11:39:43 正常送达） |
| 11:39:13 | NapCat：`Timeout: NTEvent serviceAndMethod:NodeIKernelMsgService/sendMsg` |
| 11:41:45 → 11:43:33 | **心跳缺口 109 秒**（正常 60 秒一次）；期间 11:42:28–11:43:18 的消息全部堆到 11:43:34 一次性处理，11:43:37–44 集中回复 |
| 11:50 | 恢复：`online`、`queued=0`、`reconnect_failures=0`，单条回复 0.4–1.3s |

同期资源（同日 memory-samples / PSI）：

- IO PSI `full avg10 = 35%`（当天唯一 ≥20 的分钟，正好在 11:39）；
- `available` 最低 **180MB**、中位 390MB；swap 用量 **0.78–1.40GB**（zram 活跃）；
- `ygo-qq` cgroup 内存 8MB → **峰值 342MB**（11:41:51 的 `玩家` 指令前后），随后被整片换出（之后 ps RSS 只剩 15MB）；
- `ygo-web` 中位 201MB / p90 245 / 峰 414（`MemoryHigh=420M` 的 `high` 计数已 417）；`ygo-collector` 中位 275MB / 峰 473。

频次（不是偶发个例）：

- 2026-11-10 当天 **8 次 ≥90 秒心跳间隔**：01:06 / 01:50 / 05:06 / 07:46 / 08:56 / 10:08 / 10:18 / 11:41；
- 2026-11-09 有 **6 次发送超时**：14:07:37、14:46:09（私聊）、14:47:37、15:09:03、16:15:09、20:04:13；
- 其中 11-09 14:47 与 11-10 11:39 的 NapCat 日志有对应的 `NTEvent sendMsg` 超时。

### 3.1 持续观察（2026-11-10 12:12 起）

`ygobot-card-precompute-watch.service`（每 5 分钟、24h 滚动窗口、长期运行）已扩展为同时记录：

- QQ 回复端到端（`message_received`/`command_start` → `reply_complete`）p50/p95/max、≥8 s 条数；
- 发送 API（`api_response.elapsed_ms`）p50/p95/max、≥3 s 次数；`api_error` 与 `delivery_uncertain` 次数；
- 命令处理（`command_complete.elapsed_ms`）p50/p95/max；
- 心跳缺口 >90 s 的次数与最大值（从 `qq-diagnostics.jsonl` 增量解析）；
- 同期资源：PSI io full / mem some、MemAvailable、Swap、`ygo-qq` cgroup current/peak 与 RSS。

数据在 `data/observation/`：逐样本 `.jsonl`、窗口报告 `card-precompute-watch-report-w<N>-*.md`、跨窗口累计 `card-precompute-watch-cumulative.md`；随时 `python3 tools/watch_card_precompute.py --status` 查看。QQ 指标从 12:12 起算（此前的 8 次心跳缺口与 6 次超时以 §3 表格为准）。

按命令回放发送延迟时，在服务器运行下列命令。区间按命令开始时间取样，结束时间省略时使用当前时间。默认看骰子，可用 `--qq-operation card_search` 指定其他命令。

```bash
python3 tools/watch_card_precompute.py --qq-latency-since '2026-11-20T22:15:50+08:00' --qq-latency-until '2026-11-20T22:17:00+08:00'
```

输出按同一追踪关联入队前耗时、发送排队、入队时在途发送和 OneBot 返回。统计汇总带样本数，超时单独计数。OneBot 超时表示发送结果未确认，实际到达须对照群消息或 NapCat 日志。此模式只读当前与轮转日志，不写观察状态。

## 4. 根因假设（按可能性排序，均待现场取证确认）

| # | 假设 | 支持证据 | 不能解释的部分 / 如何验证 |
|---|---|---|---|
| H1 | **内存→swap 抖动**：2C2G 上 QQ 工作集被换出，进程整体停摆 | 卡死窗口恰好 PSI/swap 峰值；cgroup 8→342MB 后骤降；恢复后积压一次性处理 | 需在卡死瞬间抓 `memory.stat` / `smaps_rollup` 的 swapped；可用 H1 复现脚本 (§6) |
| H2 | **事件循环被同步长任务阻塞**（`玩家`/`构筑`/饼图的 payload 构建、图片 base64、转发节点拼装） | 卡死多在重指令之后；`玩家` 是「5 段顺序读取 + 合并转发」 | 代码里 `_player_profile_job` 已是 `create_task` + `to_thread`，但 `forward()` 组装/大图 base64 位置未逐行确认；卡死时 `py-spy dump` 主线程栈可一锤定音 |
| H3 | **NapCat / QQ NT 侧 `sendMsg` 超时** | 11:39:13 有直接报错；容器 284MiB/450MiB | 只解释「丢一条」，不解释 109 秒无心跳 |
| H4 | 发送 8 秒超时偏紧，网络/上传抖动就丢消息 | 8 次超时全是 8–9s 卡在边界 | 单独看只是放大器；与 H1/H2 叠加才是用户可见故障 |

## 5. 修复候选（按性价比排序，实施前先取证）

**P0 — 先让"卡死"可观测（改动小、收益最大）**

1. 心跳里记录 `asyncio` 事件循环延迟（`loop.time()` 漂移），超过 10 秒写一条诊断事件；
2. 心跳缺口 >90 秒时自动 `py-spy dump`（或 `faulthandler.dump_traceback_later`）落盘一次栈；
3. `send_group_msg` 超时（`delivery_uncertain`）单独计数并写日志，便于统计真实丢失率（**不要盲目重发**，会重复）。

**P1 — 降常态占用，给 QQ 让出内存**

1. `ygobot-roster-precompute.timer`（约 4 分钟一轮）与 `ygobot-card-report-precompute.timer`（约 15 分钟）错峰、降频，观察 QQ 峰值是否回落；
2. `ygo-web` 预计算的内存上限/并发收紧（当前 p90 245MB、峰 414MB）；
3. `side-inference` 批次限定低峰时段（已有 `--min-available-mb` 门槛，可上调）。

**P2 — 结构上把「收消息」和「发消息」解耦**

1. WS 读循环不 `await` 发送：收到的消息先入队，由独立 worker 处理；
2. 大图/合并转发走单独队列，减少对读循环的占用；
3. 评估图片改用 URL 而非 base64 内联（减少单次 payload 与内存峰值）。

**P3 — 告警接入**

- 心跳缺口 >90s、`/proc/pressure/io` full avg10 >20、`ygo-qq` cgroup >300MB 三条进 `tools/healthcheck.py` 的 P2 告警，按现有日报降噪规则合并。

## 6. 下次取证清单（复现时的只读命令）

```bash
# 1) 卡顿当下的现场
cat /proc/pressure/io /proc/pressure/memory; free -m; cat /proc/loadavg
cat /sys/fs/cgroup/system.slice/ygo-qq.service/memory.stat | head -6
ps -o pid,rss,etime,cmd -p $(systemctl show -p MainPID ygo-qq | cut -d= -f2)

# 2) 主线程卡在哪（需装 py-spy，安装前先取得同意）
py-spy dump --pid $(systemctl show -p MainPID ygo-qq | cut -d= -f2)

# 3) QQ 侧收发与超时
tail -n 60 /opt/ygobot/data/logs/qq-diagnostics.jsonl
journalctl -u ygo-qq --since '-20min' --no-pager | grep -v findfont | tail -40
docker logs --since 20m napcat 2>&1 | grep -E 'NTEvent|error|LongTask' | tail -20

# 4) 心跳缺口（>90s 才算异常；正常 60s 一跳）
python3 - <<'PY'
import datetime, json
last = None
for line in open('/opt/ygobot/data/logs/qq-diagnostics.jsonl', encoding='utf-8'):
    if '"heartbeat"' not in line:
        continue
    d = json.loads(line)
    t = d.get('time') or 0
    if last and t - last > 90:
        print(datetime.datetime.fromtimestamp(last).strftime('%m-%d %H:%M:%S'), '->',
              datetime.datetime.fromtimestamp(t).strftime('%H:%M:%S'), '%.0fs' % (t - last))
    last = t
PY

# 5) 资源历史（按分钟）
tail -n 40 /opt/ygobot/data/logs/memory-samples/memory-samples-$(date +%Y%m%d).jsonl
```

## 7. 纪律与边界（必须先读）

- `docs/core/QQ_OBSERVATION_PERIOD_RULES.md`（观察期，有效期至 2026-12-06）：**不换号、不重启 NapCat、不改登录链路、不 PC 同号登录**；
- 重启 `ygo-qq` 需维护者明确同意（只是重连 WS，不涉及扫码），且避开正在录制的对局；
- 发送超时/重试属于业务链路，先取证再改；**不要**为了「看起来不卡」而缩短/取消提示语；
- 口径相关（取源、卡图、构筑推断、Side、命名）见 `docs/core/LOGIC_FREEZE.md`，本待办**不涉及**口径调整。

## 8. 验收标准

1. 连续 7 天无 ≥90 秒心跳缺口；
2. 发送超时 ≤1 次/天，且能在日志里定位到具体指令与原因；
3. 群内不再出现「卡住了」「没反应」类反馈；
4. 回归不退化：回复延迟 p95 不高于当前（0.4–1.3s 常见值）、`ygo-qq` cgroup 峰值 <300MB、`/health` 与 QQ `online` 保持。

## 9. 相关文件与文档

| 路径 | 说明 |
|---|---|
| `PROJECT_HANDOFF.md` 顶部 2026-11-10 11:50 条 | 本次只读排查的完整记录 |
| `bot/service.py` | 指令分发、`_player_profile_job`、慢指令任务 |
| `bot/qq.py` | WS 客户端、心跳、发送超时 |
| `bot/player_history.py` / `card_flow.py` / `card_usage_pie.py` | matplotlib 出图（字体见 §10） |
| `docs/topics/ALERTING_AND_WAL_20261106.md` | 告警规则与降噪口径（P3 接入用） |
| `docs/topics/WEB_ISSUES_20261109.md` | 网页侧慢接口清单（与本次卡顿的共性：内存/锁竞争） |

## 10. 顺带发现（不阻塞主任务）

今日 318 条 `findfont: Font family 'Noto Sans CJK JP' not found`：`/home/ygo/.cache` 不存在（matplotlib 无缓存），root 的 `fontlist-v330.json` 停在 11-02。图表里没显式传 `fontproperties` 的中文可能显示为方框。修法：重建字体缓存或渲染前 `font_manager.addfont(...)`，**需要重启才生效**，可与主修复同批做。

## 11. 线上基准测试新增待办（2026-11-11，本地已修复、未部署）

以下两项单独跟踪，不视为已定位 §4 的卡死根因，也不作为修改冻结策略或重启服务的授权。证据见[线上基准测试报告](../../workflow-results/bug-audit-20261111/REPORT.md)及同目录 `online-reproductions.jsonl`；复现直接使用 `/opt/ygobot/bot` 文件，在服务器 Python 3.12.3 下操作临时目录/受控 fetch，未发送 QQ 消息、未操作业务数据库。

### 11.1 P2：Side 缓存连接未显式关闭

- **状态**：2026-11-14 本地已修复，新增12项回归在本机及服务器Python3.12.3隔离环境通过；未部署，待重启授权。详见 `PROJECT_HANDOFF.md` 顶部及2026-11-14条目、`workflow-results/side-card-fix-20261114/manifest.json`。
- **线上版本**：`bot/side_cache.py` SHA256 前16 `105874e5772c9748`；`get` 第61行、`__len__` 第73行、`commit` 第96行。
- **事实**：`with connect(...) as db` 只提交/回滚事务，不关闭 SQLite 连接；缺少显式关闭。在暂时关闭循环 GC、模拟两次回收间隙的探针中，20次 `get` 后20个连接仍可执行 SQL，探针结束时已显式关闭并恢复 GC。
- **影响与边界**：连接和文件描述符可在 GC 前积累，释放时间不确定；不是永久泄漏。这里是 Side 缓存库，不能据此认定主事实库 WAL 膨胀或 QQ 进程卡死由它导致。
- **修复方向**：明确关闭所有成功/异常路径的连接，同时保留原有事务提交/回滚语义，不改 Side 推断、缓存口径或持久化格式。
- **验收**：重复读取、计数、提交及异常路径结束后连接及时关闭，不依赖 GC；事务成功提交、失败回滚；现有键不覆盖、新键插入与并发提交行为不退化；临时目录可清理。测试需按当前 SQLite 缓存接口编写，不能照搬旧 JSON 缓存断言。
- [x] 修复并完成隔离回归；部署待授权，仍须核对线上最新版本、备份并提供回滚，重启按 §7 另行取得同意。

### 11.2 P2：查卡网络等待持全局锁，跨用户阻塞候选检查

- **状态**：2026-11-14 本地已修复，新增12项回归在本机及服务器Python3.12.3隔离环境通过；未部署，待重启授权。详见 `PROJECT_HANDOFF.md` 顶部及2026-11-14条目、`workflow-results/side-card-fix-20261114/manifest.json`。
- **线上版本**：`bot/card_search.py` SHA256 前16 `e503e0a7e14dd109`；`handle` 第398行、`has_candidates` 第389行、详情请求第229–242行。
- **事实**：搜索/详情网络请求位于实例共享锁内；A用户搜索等待受控 fetch 时，B用户 `has_candidates` 连续200ms无法返回，释放A后B才完成。没有实际向查卡站点发送请求。
- **影响与边界**：慢查卡会跨用户阻塞候选检查及其他查卡操作；尚未证明所有 QQ 命令或整个事件循环都会阻塞，不能据此解释此前109秒心跳缺口。
- **修复方向**：评估将网络等待移出候选状态锁，保持每用户会话一致性与现有同卡请求合并；涉及冻结的取源/缓存策略时先说明具体变更并取得新授权，不自行扩大为队列框架改造。
- **验收**：A用户 fetch 挂起期间B用户候选检查可完成；不同用户候选不串页；同用户并发、翻页/选择/过期与错误回退正确；原有缓存与同卡请求合并约束不退化。用事件同步的隔离测试，不靠真实 QQ 测试消息或外网延迟制造故障。
- [x] 修复并完成隔离回归；部署待授权，遵守 QQ 观察期及 §7，不自行重启 QQ/NapCat。

### 2026-11-14 部署更新

§11两项已获授权并部署，版本、验收和回滚见[收尾](../wrapup/WRAPUP_SIDE_CARD_RESOURCES_20261114.md)。上文待部署描述为修复阶段记录，当前状态以本段和交接顶部为准。
