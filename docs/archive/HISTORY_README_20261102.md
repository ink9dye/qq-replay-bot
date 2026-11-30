# QQ 观战统计系统（云端版）

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

YGOPro/萌卡观战采集 + 统计网站 + QQ 机器人。2026-11-02 起整套运行在阿里云，本机可关机。

## 当前状态（2026-11-02 20:35）

| 项 | 值 |
|---|---|
| 服务器 | `101.201.108.188`（Ubuntu 24.04，2C2G，3M） |
| 代码 | `/opt/ygobot`（不是 git 仓库，手工 scp 部署） |
| 四个服务 | `ygo-collector`（分享本体 8789，经 nginx 在 8787 对外）、`ygo-web`（8788）、`ygo-qq`、`ygo-replay-api`（8792，只读录像库 `/replay-api/`） |
| 公网入口 | nginx 1.24：监听 8787 → 反代 `127.0.0.1:8789`；只放行 `/stats/*`、`/s/*`、`/health`、`/`，按 IP 限流（页面 10r/s、`/statistics/api/` 5r/s）、单 IP 连接 20 |
| NapCat | Docker 容器，`restart=always`，OneBot `127.0.0.1:3001` |
| 公开统计 | `http://101.201.108.188:8787/stats/<token>`，token 由群里「统计」生成，默认 2 小时 |
| 健康 | 三服务 + `nginx` active，8787（nginx）/8789（share 本体）/8788 返回 200；内存 available 约 330MB，磁盘 26% |

最近一次功能测试（2026-11-02 20:30）：

- 网站 7 个主页面全部通过；下载链路通过（YDK 648B/71 行、单场 ZIP 3 个录像、筛选 ZIP 131 条目、样本 magic `yrp2`）。
- 链接权限：有效 200、过期/撤销 410、不存在 404、`/statistics/access` 403。
- QQ 首批 8 条命令均有回复；完整订阅写法通过并清理。
- 运维：三服务 active、health 200、手动备份 94MB gzip 校验、SMTP 通知一次成功。
- 待做：8787 生产重启回归、PushPlus 未配置、部分 QQ 命令跳过、默认订阅未在 QQ 复测。
- 报告与截图：`D:\pythons\qq-replay-bot\TEST_REPORT.md`、`test-evidence\README.md`。

## 文档索引

| 文件 | 内容 |
|---|---|
| [`docs/core/ARCHITECTURE.md`](../core/ARCHITECTURE.md) | 组件、端口、数据流、数据库表、数据口径、外部依赖 |
| [`docs/core/OPERATIONS.md`](../core/OPERATIONS.md) | 日常体检、日志、备份恢复、告警、故障处置、清理候选 |
| [`docs/core/DEPLOY.md`](../core/DEPLOY.md) | 改代码流程、文件→服务映射、配置/密钥、回滚、常见坑 |
| [`docs/core/FEATURES.md`](../core/FEATURES.md) | QQ 命令、网页路由、链接权限、卡图卡名、推送 |
| [`docs/core/KNOWN_ISSUES.md`](../core/KNOWN_ISSUES.md) | 当前问题、限制、已修复清单 |
| [`docs/topics/ALERTING_AND_WAL_20261106.md`](../topics/ALERTING_AND_WAL_20261106.md) | 告警重构（PSI/重启/OOM/WAL/磁盘阈值）与 WAL 截断、写放大结论、回滚 |
| [`docs/topics/QUERY_API.md`](../topics/QUERY_API.md) | **服务端总接口文档**：查询 `/query-api`、录像库 `/replay-api`（PC v1.5）、统计网页录像筛选 `/statistics/api/recordings` |
| [`docs/topics/REPLAY_LIBRARY_20261106.md`](../topics/REPLAY_LIBRARY_20261106.md) | 录像库：按对局检索/整场下载接口（`/replay-api`）、场次来源、限速、客户端 v1.1–v1.5、部署与限制 |
| [`docs/wrapup/WRAPUP_20261106.md`](../wrapup/WRAPUP_20261106.md) | 2026-11-06 收尾：交付清单、接口变更（含构筑 Side）、生产状态、验证、限制与遗留 |
| [`docs/topics/SIDE_ANALYSIS_20261106.md`](../topics/SIDE_ANALYSIS_20261106.md) | Side 分析（候选）：玩家排行/对战矩阵两个入口、逐场换入换出口径、有效分母、算法候选与验收 |
| [`PROJECT_HANDOFF.md`](../../PROJECT_HANDOFF.md) | 唯一最新交接入口；顶部状态，下面是历史 |
| [`AGENTS.md`](../../AGENTS.md) | 工作区约定 |
| [`TESTING_PROMPT.md`](../../TESTING_PROMPT.md) | 全功能测试提示词（查价除外） |
| `archive/pre-cloud-2026-11-02/` | 迁移前阶段文档，只作历史证据 |

## 快速入口

```powershell
# 本机
ssh root@101.201.108.188
```

```bash
# 服务器
systemctl is-active ygo-collector ygo-web ygo-qq
ss -lntp | grep -E '8787|8788|3001'
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/health
journalctl -u ygo-collector -n 50 --no-pager
```

改代码：

```powershell
py -3 -m py_compile bot\xxx.py
scp bot\xxx.py root@101.201.108.188:/opt/ygobot/bot/
```

```bash
chown ygo:ygo /opt/ygobot/bot/xxx.py
systemctl restart <对应服务>
```

文件与服务对应关系见 [`docs/core/DEPLOY.md`](../core/DEPLOY.md)。

## 对外地址

- 统计网页：`http://101.201.108.188:8787/stats/<token>`（2 小时）
- 分享链接：`/s/<token>`（最长 5 小时）
- 本机后台：`http://127.0.0.1:8788/statistics`（需 owner cookie）
- 健康检查：`/health`（8787、8788）

## 已知限制（摘要）

- 自动卡组识别约 51/52
- 只有本地每日备份，异地备份未配
- 告警走 SMTP，PushPlus 未配置
- 统计链接 2 小时过期
- 少数卡两个 CDN 都没有
- 服务器 3M 出站，图片走 CDN，ZIP/HTML 受带宽限制
- 首查偏慢：`recordings`/`card-report` 在录制高峰 13–25 秒；有 30 秒缓存

完整列表见 [`docs/core/KNOWN_ISSUES.md`](../core/KNOWN_ISSUES.md)。

## 数据口径

- 投入率：当前前 100 中已采集玩家每人一次；未采集不进分母
- 胜率：玩家小局视角，未知不算负，平局进分母
- 抽到：起手+通常/效果抽卡，排除检索/回收
- Side：观测并集 ≤15 直接用；>15 按 support/latent 收敛
