# QQ 观战统计系统

YGOPro/萌卡观战采集 + 统计网站 + QQ 机器人。线上跑在阿里云 2C2G；本机可关机。

**文档入口：先读 [`docs/INDEX.md`](docs/INDEX.md)，再看 [`docs/core/CURRENT_STATE.md`](docs/core/CURRENT_STATE.md)。** 现状只信 CURRENT_STATE；历史看 `docs/wrapup/`。

## 服务入口

| 项 | 值 |
|---|---|
| 服务器 | `101.201.108.188`（Ubuntu 24.04，2C/2G，3M 带宽） |
| 代码 | `/opt/ygobot`（手工 scp，不是 git 仓库） |
| 服务 | `ygo-collector`、`ygo-web`（8788）、`ygo-qq`、`ygo-replay-api`（8792）、NapCat（Docker） |
| 公网 | `https://101.201.108.188`（公开统计/分享）；旧8787网页路径跳HTTPS，watch/replay/health兼容入口保留 |
| 管理 | `127.0.0.1:8788`（`/statistics` 需 owner 鉴权） |
| 健康 | `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/health` |

部署版本、资源预算和缓存状态见[当前状态](docs/core/CURRENT_STATE.md)。使用单卡查询或对接只读 API 时，可查[单卡胜率与 QQ 展示](docs/topics/CARD_MATCHUPS_20261109.md)和[查询接口契约](docs/topics/QUERY_API.md)。录像客户端的断点、导入与回收规则见[录像专题](docs/topics/REPLAY_LIBRARY_20261106.md)。

## 新对话接手顺序

1. [`docs/INDEX.md`](docs/INDEX.md)；
2. [`docs/core/CURRENT_STATE.md`](docs/core/CURRENT_STATE.md)；
3. 本文件；
4. [`docs/INDEX.md`](docs/INDEX.md) §1 按任务找专题；
5. 规则类先读 [`LOGIC_FREEZE.md`](docs/core/LOGIC_FREEZE.md) 与 [`QQ_OBSERVATION_PERIOD_RULES.md`](docs/core/QQ_OBSERVATION_PERIOD_RULES.md)；
6. 部署前读 [`DEPLOY.md`](docs/core/DEPLOY.md)，动手前扫 [`LESSONS.md`](docs/core/LESSONS.md)。

## 常用命令

```bash
systemctl status ygo-web ygo-qq ygo-collector --no-pager
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/health
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8788/health
systemctl list-timers --all --no-pager | grep -E 'ygobot|query-precompute|side-inference'
tail -n 20 /opt/ygobot/data/logs/qq-diagnostics.jsonl
tail -n 20 /opt/ygobot/data/logs/statistics-query-timings.jsonl
free -m; cat /proc/loadavg
```

## 目录

| 路径 | 用途 |
|---|---|
| `bot/` | 服务代码（web/QQ/采集/统计/出图） |
| `tools/` | 预计算、刷新、诊断、部署脚本 |
| `data/` | 线上数据（sqlite、replay、cache、日志）；**不入库** |
| `docs/` | 长期文档（入口 `docs/INDEX.md`） |
| `workflow-results/` | 一次性验证产物/截图（按主题-日期） |
| `archive/` | 旧实现存档（只读） |
| `.tmp-ops/` | 临时工作树/交付分支/本轮决策草稿 |

## 历史

旧版 readme（2026-11-02）在 [`docs/archive/HISTORY_README_20261102.md`](docs/archive/HISTORY_README_20261102.md)；
旧交接流水在 [`docs/wrapup/HANDOFF_ARCHIVE_20261123.md`](docs/wrapup/HANDOFF_ARCHIVE_20261123.md)。
