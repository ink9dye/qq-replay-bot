# 事故复盘：安卓查询 503 洪峰（2026-11-24）

> 状态：已缓解（第一步已上线）；治本（第二步）见文末「下一步」。回滚点与版本号见
> [`../../PROJECT_HANDOFF.md`](../../PROJECT_HANDOFF.md) 2026-11-24 条目。

## 1. 现象与时间线

- 安卓萌卡查询（UA `MoeCardQuery/1.3`）查单卡 `使用量/胜率/流向` 大量失败；用户端显示 502，
  **服务端 nginx 日志实为 503**（43 字节 `{"ok":false,"error":"query_unavailable"}`），无 502。
- 爆发窗口：12:39–12:44、13:01–13:04、13:14–13:16（安卓每 ~10 s 重试形成洪峰）；
  12:06–12:08、13:15 前后另有零星。告警时间线（`data/logs/alert-events.jsonl`）：
  - 12:08:49 `web_slow`：query-card/usage 39.1 s 持全局查询锁；
  - 12:14:10 `web_5xx_mild`：10 分钟 5 次 5xx，全部「等查询锁超时」；
  - 12:40:20 `web_stall`：**card-metrics 持全局查询锁 2 分 46 秒**；
  - 12:42:36 `web_5xx` 大面积：10 分钟 24 次 5xx（63%），usage 13 / winrate 9 / flow 1；
  - 12:43:43 又一个 card-metrics 持锁 1 分 56 秒；13:02:08 再持 54.3 秒；
  - 12:56/12:59/13:18 陆续 recovered/self_healed。13:19 后自行恢复。
- QQ 机器人全程不受影响（`使用量/流向/胜率` 走 QQ 快照底座；bot.log 该时段无异常）。

## 2. 根因链条

1. 安卓 → nginx 8443 → collector:8791 `/query-api/card/{code}/usage|flow|winrate`
   → 门户 8788 `/statistics/api/query-card/*`。
2. 门户所有重查询**串行排全局查询锁，等待上限 8 s**（`QUERY_WAIT_SECONDS=8.0`，
   `statistics_portal.py`）。日志铁证：失败请求 `lock_wait_ms≈8000`、`lock_timeout:true`。
3. 锁被长计算占住：网页 `card-metrics` 2分46秒/1分56秒/54秒；query-card 冷算 usage
   30–85 s、winrate 19–20 s、flow 18–41 s（实时扫合格视角，2C2G 机器）。
4. **query-card 缓存几乎永远不命中**：命中判定按 bot.sqlite3 的 mtime 30 秒粒度
   （`_query_cache_stamp`），采集进程持续写库 → 命中窗口 ≤30 s → 每次查询都全量重算。
5. 恶化因素：ygo-web 内存贴 `MemoryHigh 480M` 上限（`memory.events` high=19,986 次，
   swap 185M）→ systemd 节流换页，把重计算拖成分钟级。
6. collector 把门户失败翻译成 503 `query_unavailable`；安卓显示为 502。

## 3. 为什么没挡住

- 缓存层**形同虚设**：设计 TTL 300 s，实现里被「DB 一写即失效」架空；这是本次的主因。
- 监控是「报」不是「防」：`web_stall`/`web_5xx` 告警当天全打出来了，但没有自动缓解，
  安卓端 8 s 等锁超时后只有失败重试一条路。
- 全局锁把网页与安卓两波流量绑在一起：谁先开网页卡片页，谁就把安卓全灭。

## 4. 处置（第一步，2026-11-24 13:33 已上线）

- 改动：`statistics_portal.py` 的 `_query_cache_stamp` 对 `query-card` 键返回常量 0，
  缓存改按**设计 TTL 300 s 纯时间失效**（不再被库 mtime 秒杀）；口径、取源、
  `generated_at` 数据时间均不变。
- 部署：备份 `data/config-backups/query-card-ttl-20261124/`（旧版 sha `84e34650…`）；
  `py_compile` 通过；仅重启 **ygo-web**（collector/QQ/NapCat 未动，录制未中断）；
  8787/8788/8789 健康 200。
- 真实入口验收（本机 owner 会话 + `X-Query-Internal:1`，同卡同参数连打两次）：
  第 1 次 200 / **13.4 s**（真实计算，持锁 13,276 ms），第 2 次 200 / **0.8 ms**
  （命中缓存、未持锁）。
- 版本：LF 归一化 sha 前 16 `e365b50ae407875d`。
- 回滚：恢复备份文件 + `systemctl restart ygo-web` 即可。
- 局限（如实）：只压住重复查询与洪峰；**冷查询第一次仍 30–85 s**，若排在长计算后仍会
  8 s 超时 503。

## 5. 下一步

- 治本（第二步）**已于 2026-11-24 14:14 完成上线**：usage/flow 复用 QQ 前百人口快照底座、winrate 新增安卓胜率档案店（`tools/precompute_query_winrate.py` + `ygobot-query-card-winrate.timer` 每日 01:30，limit=20 前缀切片），均带实时回退；`generated_at` 改为数据时间。离线对齐：usage/flow 3/3 与实时一致、winrate rows/limit/base/order/popular 一致（limit 1/5）。线上验收：usage 13.4s→**0.01s**（锁持 13,276ms→1.8ms）、flow 0.03s、winrate 档案 0.02s、未预热卡实时回退 1.98s；404 语义不变。仅重启 ygo-web（用户授权），QQ/collector/NapCat 未动。版本 `statistics_portal f685e90d0c166681`，回滚见 handoff 14:14 条。
- **第三波修复（2026-11-24 15:06）**：治本后 14:47 仍复发——名册每 ~2 分钟变化导致快照频繁失效回实时（持锁 207 s），且快路径仍排队等全局锁 8 s。已加**免锁快路径**（快照/档案命中不经全局查询锁）+ 快照 timer 改 2 分钟检查；验收：card-metrics 持锁 33.2 s 期间 usage/winrate/flow 并发 0.01s 返回（日志 hold=None）。版本 `e9b1a4c669981c61`，回滚见 handoff 15:06 条。
- **胜率档案店合一（2026-11-24 15:56，维护者要求）**：安卓 winrate 复用 QQ 档案同文件（`payload`=Top5 前缀供 QQ，`payload20`=limit=20 供安卓，一次计算不重复），删除独立档案店与 01:30 timer；QQ 运行时代码与进程未动。
- 已知限制：档案切片 `notes` 文案在不足 limit 行时引用存储的 20（QQ 输出不使用 notes，无影响）；名册成员变化窗口（≤2 分钟）内 usage/flow 仍回实时、可能慢。
- 独立小问题（非本次 502 原因）：`ygo-card-image-maintenance.service` 13:21 因
  systemd 启动超时被 TERM 杀掉，等下一轮 timer 重试。

## 6. 相关教训

- 已有教训「缓存必须落盘复用/缺失回实时」适用；本次新增的认知：**失效判定不能比
  数据写入频率更敏感**，否则缓存永远长不出来。细节与回滚见 handoff 与
  [`../topics/QUERY_API.md`](../topics/QUERY_API.md) §9 变更记录。
