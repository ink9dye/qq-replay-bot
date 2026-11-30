# QQ 登录失效取证与发送保护方案（2026-11-06，v2 实测修订）

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

> **v2 结论：原计划的 P0/P1/P2 三项，两项生产已有，一项被自有数据否定。本轮不改代码。**
> 修订依据：生产 `bot/qq.py`（sha256 `f193f99b…`）实读 + 服务器 `data/logs/qq-diagnostics.jsonl*` 只读统计（11-02 16:58 → 11-06 12:29）。
> 未改代码、未重启、未登录、未发 QQ 消息；仅只读查询。

---

## 1. 实测数据（真实分布）

| 指标 | 值 |
|---|---|
| 覆盖窗口 | 11-02 16:58 → 11-06 12:29（约 3.8 天，含 3 个轮转文件） |
| 命令数 | 554 |
| 发送数 | 846（reply_queued 314 + 历史轮转） |
| 每分钟发送 | p50 = 2，p95 = 6，**max = 10** |
| 每分钟接收 | p95 = 17，max = 32 |
| 发送失败 | 1 次（reply_complete success=false） |
| api_error | 20 次，全部 `TimeoutError`，均标记 `delivery_uncertain` |
| 连接错误 | 586 次：`IncompleteReadError` 222、`ConnectionResetError` 206、`TimeoutError` 93、`ConnectionError` 63、`ConnectionRefusedError` 2 |
| 重连间隔 | p50 = 13s，p95 = 60s |
| 连接错误聚类 | 11-04 02 时 135 次、08 时 88 次、09 时 62 次；11-06 11 时 106 次 |

**关键对照**：现有 `OutboundGate` 参数是 `send_interval=1s`、`destination_interval=2s`，理论上限 60 条/分钟；实测峰值 10 条/分钟。**限速闸门从未成为约束**，收紧或重建队列都没有数据依据。

---

## 2. 现有能力核对（生产 `bot/qq.py`）

| 原计划 | 生产现状 | 结论 |
|---|---|---|
| P0 发送审计 | `bot/qq_diagnostics.py` 写 `data/logs/qq-diagnostics.jsonl`（8MB×3 轮转，90 天清理），含 `api_begin`/`api_response`（**retcode、elapsed_ms**）/`api_error`（error_type/error_site/delivery_uncertain）/`reply_queued`/`reply_complete`/`heartbeat`/`connection_state`，带 trace id 串联 | **已存在，无需新建** |
| P1 三态守卫 | `connection_state` 已区分 `online` / `qq_offline` / `reconnecting` / `cooldown`；`pause_for_attention` 持久化 `qq-paused.json`；心跳 `online=false` 立即置 `qq_offline` 并停止收发，**明确不自动登录** | **已存在** |
| P1 告警区分 | `deploy/healthcheck.py` 已有三条：`QQ 未登录（需要扫码）`（probe `get_login_info`）、`QQ 接口无响应（OneBot 未连接）`（端口/NapCat）、`QQ 可能假在线（长时间没有新消息）` | **已存在** |
| P2 有界队列 | `OutboundGate`（容量/节流/重复回复抑制）+ `RequestGuard`（命令冷却/去重） | **已存在，且实测远未触顶** |

---

## 3. 本次掉线时间线（合并三方证据）

| 时间 | 事件 | 来源 |
|---|---|---|
| 11:36:02 | 本机 QQ 启动，登录**同一账号 3528698561**（用户已确认） | PC 进程 + 用户确认 |
| 11:37:11–11:37:26 | 连续 5 条发送（正常业务量级） | diagnostics |
| 11:37:41 | `KickedOffLine` 下线通知 | NapCat 日志 |
| 11:37:45–11:55:01 | 本地 WS 重连 106 次，固定 10s 间隔（`RETRY_DELAY_CAP=10`） | diagnostics |
| 11:55:25 | 恢复收发（扫码完成后） | diagnostics |

**归因**：同号双端登录是已确认事实，时间顺序吻合，是首要解释。
发送在这 30 秒内偏密，但全样本中"连接错误前 120 秒内有发送"仅 13/586（2.2%），**不构成发送突发导致掉线的证据**。

---

## 4. 修订后的行动

### 已取消
- **P2 发送队列**：数据不支持，现有闸门余量 6 倍以上；不引入新参数。
- **P0 发送审计**：已存在；`api_response` 已含 retcode/elapsed_ms。
- **P1 三态状态机**：已存在；不重复实现。

### 保留（操作项，零代码）
1. **PC 上退出 3528698561**，只用手机扫码；这是本次互踢的直接修复。
2. 每周读一次 diagnostics（现成文件，不需要新工具），关注：`qq_offline` 次数、`connection_error` 聚类、`api_error` 中的 `delivery_uncertain`。

### 唯一可选的代码改动（1 行文案，非逻辑）
`deploy/healthcheck.py` 的 `QQ_API_ALERT` 描述追加一句：
“若刚出现掉线，先确认没有其他设备登录同一账号（同号双端会互踢）。”
——只改提示文案，不改判定、不改参数、不重启 QQ。

---

## 5. 明确不做

- 不改 `send_interval` / `destination_interval`（无数据支持）。
- 不改重连退避（10s 是本地接口重试，不触达腾讯；且 `GIVE_UP_AFTER_FAILURES=150` 已有上限）。
- 不改 NapCat 版本/镜像，不自动重登，不做内容级去重。
- 不把任何数值写成“风控阈值”。

---

## 6. 证据

- 生产诊断：`/opt/ygobot/data/logs/qq-diagnostics.jsonl{,.1,.2.gz,.3.gz}`
- 状态文件：`/opt/ygobot/data/qq-status.json`（当前 `state=online`，`expected_self_id=3528698561`）
- 代码基线：`bot/qq.py` sha256 `f193f99b…`（本地三份副本一致）
- 交接：`PROJECT_HANDOFF.md` 2026-11-06 12:45 条
