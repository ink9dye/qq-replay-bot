# 事故复盘导航（incident）

> **本目录就是「事故复盘」层，正文就在本页旁边。** 目前 1 份；以后新复盘放本目录，
> **文件名用 `INCIDENT_<YYYY-MM-DD>_<主题>`**，并在下表补一行。
> 返回总导航：[`../INDEX.md`](../INDEX.md) ｜ 其他分类：[`../core/`](../core/README.md) · [`../topics/`](../topics/README.md) · [`../wrapup/`](../wrapup/README.md) · [`../archive/`](../archive/README.md)

## 什么时候看这一类

出故障、或要判断「现在这个状态会不会再炸一次」时。事故复盘和收尾文档的区别：
收尾写「我做了什么」，复盘写「**为什么没挡住**、下次靠什么挡住」。

## 清单

| 文档 | 一句话 | 结论去向 |
|---|---|---|
| [`INCIDENT_2026-11-24_QUERY_503.md`](INCIDENT_2026-11-24_QUERY_503.md) | 安卓 query-card 503 洪峰：全局查询锁 8s 等锁超时 vs 2分46秒持锁；query-card 缓存被库 mtime 30s 粒度秒杀、几乎不命中 | 第一步已上线（query-card 改 300s 纯时间 TTL）；治本复用 QQ 快照底座另立目标 |
| [`INCIDENT_2026-11-03_MEMORY.md`](INCIDENT_2026-11-03_MEMORY.md) | 内存耗尽导致整机卡死：SSH banner 超时、只能控制台重启；并专门解释**为什么卡死前告警没发出来** | 资源红线（available <200 MB 不做备份、<150 MB 不重启 collector）已写进 `../topics/README.md` 与 `../OPERATIONS.md` |

## 读事故的正确姿势

1. 先看「触发条件」和「当时监控看到什么」——这决定你现在要不要紧张；
2. 再看「为什么告警没生效」——多数事故的损失来自**发现太晚**，不是故障本身；
3. 最后看「已落地的防线」是否还在（配置/脚本是否被后来的改动覆盖掉）。
   相关教训编号见 [`../LESSONS.md`](../core/LESSONS.md) 的「性能与资源」一组。
