# 部署与改代码

> 2026-11-05已上线网页/观战执行分离（a8c517a）。生产启用remote-only gateway；普通统计/网页/分享渲染代码只重启ygo-web，QQ改动重启QQ，任务/上传/入库共同依赖或gateway才涉及collector。下文旧三服务/collector兜底映射不再作为统计更新的默认步骤；具体按[SERVICE_BOUNDARIES_20261105.md](../topics/SERVICE_BOUNDARIES_20261105.md)。

## 1. 代码来源

2026-11-04小世界网页已按8文件清单加载到 `ygo-web`，备份及回滚见 [SMALL_WORLD.md](../topics/SMALL_WORLD.md)。此功能正常公开GET沿已有代理到web，本次未重启collector/QQ，collector兜底portal仍旧。后续部署29ee5cd或其他portal/nav整文件前，必须合并保留小世界改动并核对最新摘要。

| 项 | 值 |
|---|---|
| 本地交付目录 | 在项目工作区的 `.tmp-ops/delivery-*` 使用与远端同版的干净 `master` 副本 |
| GitHub | `https://github.com/ink9dye/qq-replay-bot`，分支 `master` |
| 服务器目录 | `/opt/ygobot` |
| 服务器是否 git 仓库 | **不是**，只是文件副本 |
| 部署方式 | 手工 `scp` 覆盖 + `chown` + 重启对应服务 |

GitHub 只是备份/历史，**服务器不会自动拉取**。改了 GitHub 不等于上线。

反向同步线上成果到 GitHub 时，使用干净的 `master` 副本，以线上当前文件的 LF SHA-256 核对基线，逐项下载并按主题提交；不要把旧 Git 文件反向部署。`/etc/systemd/system/` 的项目 unit 与 drop-in 对应保存到 `deploy/`，磁盘清理安装脚本对应 `tools/cleanup_disk.py`。文档沿用工作区已整理的现行目录，不用服务器历史文档覆盖。排除数据、备份、日志、凭据和安卓源码；只有另行批准的新改动才部署和重启对应服务。

## 2. 标准流程

反向同步 nginx 配置时，以实际加载的 `/etc/nginx/sites-enabled/ygobot` 和 `ygobot-https` 为准。两个 Git 路径 `deploy/backup.sh`、`tools/backup.sh` 目前对应同一份生产备份脚本。仅在 PC 或 WSL 运行的客户端按实际使用的版本收录；本机状态、历史数据、工作草稿和原始日志留在工作区。交付清单按文件说明生产版本，另列本机专用文件。

先据线上最新文件和 LF 摘要核对基线，在本机应用补丁并验收实际将发布的文件。上线前再核对基线、备份、拟发布文件摘要及本次明确授权的服务范围。详见 [发布产物对版](LESSONS.md#以线上基线生成并验收实际发布文件) 和 [重启条件](LESSONS.md#按服务确认重启条件)。

```powershell
# PC
py -3 -m py_compile "D:\pythons\qq-replay-bot\bot\xxx.py"
scp "D:\pythons\qq-replay-bot\bot\xxx.py" root@101.201.108.188:/opt/ygobot/bot/
```

```bash
# 服务器
chown ygo:ygo /opt/ygobot/bot/xxx.py
python3 -m py_compile /opt/ygobot/bot/xxx.py && echo OK
systemctl restart <对应服务>
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8787/health
```

```powershell
# PC 提交
cd D:\pythons\qq-replay-bot
git add -A
git commit -m "中文说明"
git push origin master
```

## 3. 文件 → 服务映射

> 2026-11-23 新增的卡片/玩家中间数据 timer 与当前备份路径见 [`CURRENT_STATE.md`](CURRENT_STATE.md) §4/§6；
> 本节只维护“改哪个文件要重启哪个服务”的长期映射，不重复写定时器时间表。

| 改了什么 | 需要重启 |
|---|---|
| `watch.py` | `ygo-collector` |
| `bot/watch_api.py` | `ygo-collector`（`/watch-api` 鉴权与每设备令牌） |
| `bot/watch_tokens.py` | `ygo-collector` + `ygo-qq`（两边都 import） |
| `bot/watch_token_command.py`、`bot/commands.py`、`bot/help.py` | `ygo-qq`（QQ `令牌分发`） |
| `bot/share.py`、`bot/statistics_proxy.py` | `ygo-collector`（8787 分享在其进程内） |
| `bot/statistics_portal.py`、`bot/statistics_*.html/js/css` | `ygo-web` + `ygo-collector`（公开页由 collector 内 portal 代理） |
| `bot/statistics_build_detail.py`、`bot/deck_sort.py`、`bot/statistics_match_identity.py`、`bot/statistics_population.py`、`bot/deck_image.py`、`bot/statistics_build.html/js`、`bot/statistics_deck_naming.py` | `ygo-web` + `ygo-qq` + `ygo-collector`（构筑页/QQ 构筑图/8787 公开页都加载；collector 重启会中断录制） |
| `bot/series_naming.py`、`bot/series_naming_admin.py` | `ygo-web` + `ygo-collector`（两边都会 import） |
| `bot/deck_pie.py`、`bot/statistics_dashboard.py` | `ygo-web` + `ygo-collector` + `ygo-qq`（网页、公开页、QQ 饼图都用） |
| `bot/replay_native.py`、`bot/replay_analysis.py`、`bot/draw_analysis_worker.py`、`runtime/ocgcore.so`、`ygopro/script/` | `ygo-web`（先后手分析 worker 在 web 进程里；重启不影响录制。缺 `.so` 或 `script/` 时 worker 会跳过并打一行日志） |
| `bot/top100_pie.py` | `ygo-qq`（QQ“前百饼图”） |
| `data/series-naming.json`、`data/card-series-reference.json` | 只传文件，不覆盖其他 `data/`；下次重算/刷新生效 |
| `bot/service.py`、`bot/store.py` | `ygo-collector` + `ygo-qq`（两边都 import） |
| `bot/qq_card_cache.py`、`bot/card_usage_pie.py`、`bot/card_flow.py`、`bot/card_winrate.py` | `ygo-qq`（卡片快照/胜率档案） |
| `bot/qq_profile_cache.py` | `ygo-qq`（玩家构筑/胜率/换备档案） |
| `tools/precompute_qq_card.py`、`tools/precompute_qq_profiles.py`、`tools/refresh_card_library.py` + 对应 `.service/.timer` | 不重启业务服务；`daemon-reload` 后 `enable --now`/`start` timer |
| `bot/card_search.py`、`bot/deck_image.py`、`bot/statistics_local_cards.py` | 三个都重启（QQ 查卡、构筑图、网页都可能用） |
| `bot/collector.py`、`bot/collector_service.py` | `ygo-collector` |
| `linux_boot.py`、unit 文件 | 先 `cp` 到 `/etc/systemd/system/`，再 `systemctl daemon-reload` + 重启 |
| `bot/replay_api.py` | `ygo-replay-api`（独立只读进程，8792；重启不影响录制，见 `workflow-results/replay-api-20261106/README.md`） |
| `/etc/nginx/sites-available/ygobot`、`snippets/ygobot-proxy.conf` | `nginx -t && systemctl reload nginx`（不动 collector） |
| `config.json` | 对应进程重启；不要覆盖服务器版本 |

每设备观战令牌（`令牌分发`）的部署/回滚/排障见主仓库 `D:/pythons/qq-replay-bot/docs/WATCH_DEVICE_TOKENS.md`。只在改 `watch_api.py`/`watch.py`/`store.py` 时需要重启 collector；只改 QQ 命令或 `remote.token_groups`/`token_users` 时重启 `ygo-qq` 即可。

2C2G/磁盘约束：部署前先看 `free -m` 和 `df -h /opt/ygobot`。2026-11-03 实测 available 146–276MB、磁盘 40GB 中 26GB 可用、DB 备份 545MB；available < 200MB 不做非必要备份/整库校验，< 150MB 不重启 collector；磁盘可用 < 2GB 暂停新备份/部署。不要对 545MB 备份跑 `PRAGMA integrity_check`/`quick_check`，不要 `VACUUM`，不要 `cp` 热复制正在写的 `bot.sqlite3`；2 vCPU 下串行操作。

实例类型为 `ecs.e-c1m1.large`（经济型共享 CPU）；2026-11-03 21:58–22:10 曾因内存压力（journald 115 次 Under memory pressure）整机应用层无响应，22:38 控制台重启恢复。**CPU 使用率低不代表有余量**；部署前若发现 SSH banner/HTTP 超时但 TCP 可连，先按 `OPERATIONS.md` 6.4 用 VNC/控制台重启，不要反复 SSH。

拿不准就三个都重启；重启 collector 会中断当前录制对局，尽量在空闲时做。

## 4. 配置文件

- 路径：`/opt/ygobot/config.json`，权限 `600`，属主 `ygo`。
- 模板：`config.example.json`。
- 关键段：
  - `share`：`mode=inline`、`bind_host=127.0.0.1`、`bind_port=8789`（8787 由 nginx 反代）、`public_base_url=http://101.201.108.188:8787`、`link_hours=5`、`stats_link_hours=2`
  - `qq`：`onebot_ws=ws://127.0.0.1:3001`、`access_token`、`expected_self_id`、`group_commands`
  - `statistics`：`allowed_groups`（2 个群）、`private_users`
  - `watch`：进场时间、并发、poll 间隔
  - `price_watch`：查价（当前不在维护范围）
- **永远不要把 `config.json` 提交到 git，也不要在聊天里贴 token。**

## 5. 密钥与凭据位置

| 凭据 | 位置 | 备注 |
|---|---|---|
| NapCat / OneBot token | `config.json` 的 `qq.access_token` | bot 读这个键 |
| 8788 本机入口 | `data/statistics-owner.key` | `/statistics/access/<key>` |
| SMTP 告警 | `/etc/ygobot/notify.env` 的 `SMTP_*` | 600；当前只有 SMTP |
| PushPlus（可选） | 同文件 `PUSHPLUS_TOKEN` | 未配置 |
| SSH | 本机 `~/.ssh/id_*` | 无密码登录 |
| QQ 账号 | `config.json` 的 `mycard` | 不提交 |

## 6. 回滚

- 改前备份：`cp file file.bak-$(date +%Y%m%d-%H%M)`（服务器上已有 494 个这类备份）。
- 回滚：把 `.bak` 覆盖回去，重启服务，`py_compile` 验证。
- 数据库回滚见 `OPERATIONS.md` 的备份恢复。
- GitHub 回滚：`git revert <hash>` 或 `git checkout <hash> -- <file>` 后重新 scp。

## 7. 部署后验证清单

```bash
systemctl is-active ygo-collector ygo-web ygo-qq
ss -lntp | grep -E '8787|8789|8788|3001'
curl -s -o /dev/null -w 'share=%{http_code}\n' http://127.0.0.1:8787/health   # nginx
curl -s -o /dev/null -w 'upstream=%{http_code}\n' http://127.0.0.1:8789/health # share 本体
curl -s -o /dev/null -w 'web=%{http_code}\n' http://127.0.0.1:8788/health
journalctl -u ygo-collector -n 20 --no-pager | tail -10
```

网页类改动还要浏览器强刷（`Ctrl+F5`），因为 HTML/JS 可能被缓存。通过真实页面核对一次提交是否完整出表，性能记录注明首次或复用及实际命中。依赖预计算的发布应在切换前核验首份产物，切换后分别确认实际读路径与定时成功刷新。详见 [真实入口验收](LESSONS.md#先跑一条真实冷查询覆盖报错和统计口径) 和 [快照验收](LESSONS.md#先核对首份快照再验收自动刷新)。

## 8. 常见坑

- **scp 没生效**：以为传了，其实路径写错或没重启；用 `grep` 确认服务器文件内容。
- **只重启了一个服务**：`service.py`、`statistics_local_cards.py` 被多个进程 import。
- **权限**：scp 后属主可能变 root，必须 `chown ygo:ygo`，否则服务读不到。
- **CRLF**：Git 在 Windows 会把 `.py` 转 CRLF，Linux Python 能跑；`.sh` 不行，部署脚本要 LF。
- **端口 TIME_WAIT**：已修；若又出现，确认 `bot/share.py` 的 `allow_reuse_address` 没被旧文件覆盖。
- **配置路径**：`data_dir`、`replay_dir`、`ygopro_dir` 都是 Linux 路径；不要从 Windows 配置直接复制。
- **服务器不是 git 仓库**：`git pull` 无效，必须 scp。
- Windows 推送时若 schannel 返回 `SEC_E_NO_CREDENTIALS`，可在本轮的 Git 交付目录执行 `git -c http.sslBackend=openssl push origin master`，仅为该命令使用 OpenSSL 后端。

## 9. 服务器目录里的历史遗留

- `bot/` 下有 494 个 `.bak-*`（约 9.6MB），来自历次手工备份。
- `/opt/ygobot/` 下存在 `C:\Users\...`、`D:\pythons\...` 这类 Windows 路径目录，是早期配置误建；确认无引用后可删。
- `data/` 下有两份 300MB+ 的修复前数据库快照；确认当前库正常后可清理。

清理不属于部署必需步骤，执行前先 `ls` 并保留最近一份备份。

磁盘清理任务独立部署。用 `scp` 将 `tools/cleanup_disk.py`、`deploy/ygobot-disk-cleanup.cron` 上传到 root 私有暂存目录。若目标已存在，先与线上版本比较并备份。再用 `install -o root -g root -m 0644` 将脚本安装为 `/usr/local/sbin/ygobot-disk-cleanup.py`，将 cron 安装为 `/etc/cron.d/ygobot-disk-cleanup`。确认 `cron` 为 active，核对线上 SHA-256。cron 自动加载配置，无需重启应用服务。执行验证与回滚见[磁盘自动清理](../topics/ALERTING_AND_WAL_20261106.md#磁盘自动清理)。

## 10. 2026-11-03 构筑/Side/排序修复部署记录

- 代码：主仓库提交 `9d62844`；新增 `bot/deck_sort.py`，修改 `bot/statistics_build_detail.py`、`bot/statistics_match_identity.py`、`bot/statistics_population.py`、`bot/deck_image.py`、`bot/service.py`、`bot/statistics_build.html/js`、`bot/statistics_deck_naming.py`。
- 备份：`/opt/ygobot/data/config-backups/deck-fix-20261103-2239/`（8 个旧文件；`deck_sort.py` 原本不存在）。
- 流程：`install -o ygo -g ygo` → `py_compile` → SHA256 与本地 manifest 对照 → `systemctl restart ygo-collector ygo-web ygo-qq`；三服务 active、8787/8788 health 200、NapCat 已重连。
- 验收：owner-cookie 调 `build-detail`：祈祈巧默认第 1 局主卡 40、宇宙性飓风 0、Side 推测 2；第 2 局主卡 2、Side 中 0。见 `workflow-results/deck-fix-production-20261103.txt`、`deck-fix-deployment-20261103.txt`。
- 回滚：备份目录拷回 8 个文件、`chown ygo:ygo`、重启三服务；`deck_sort.py` 可保留，旧代码不会 import。
- 未做：未发真实 QQ 测试消息；8787 token 分享页未做浏览器点击级验收。


## 2026-11-05 统计性能发布补记

本轮只加载web，collector与QQ未重启；CPU drop-in为/etc/systemd/system/ygo-web.service.d/cpu-budget.conf。回滚使用实际manifest，恢复源码/移除新增文件与drop-in，daemon-reload后只重启web。 详见[统计性能与CPU保护](../archive/STATISTICS_PERFORMANCE_20261105.md)，发布证据见根交接当前状态。

最终修正以STATISTICS_PERFORMANCE_20261105.md顶部与末节为准：后台Side/录像分析不持有网页查询锁；6013751已部署，CPU预算保留。GitHub收尾8dd6112。
