# 运维手册（云端）

> 2026-11-05当前运维边界：web短停只影响网页，collector不执行统计回退；重启web无需重启观战分发/接收。已实测web停启时collector PID/启动时间不变、status200、空上传413。具体边界及回滚见[SERVICE_BOUNDARIES_20261105.md](../topics/SERVICE_BOUNDARIES_20261105.md)，此项覆盖旧统计更新必须重启collector的描述。

所有命令默认在服务器 `root@101.201.108.188` 执行。

小世界网页的使用、卡库错误排查、加载范围与回滚依据见 [SMALL_WORLD.md](../topics/SMALL_WORLD.md)。卡库忙为429、读取失败为503；它不读取事实库，不能通过数据库维护处理此类错误。

**当前服务/缓存/定时器/资源余量以 [`CURRENT_STATE.md`](CURRENT_STATE.md) 为准**；本文只保留日常体检、故障处置和通用原则，下面历史 cloud-watch 示例不代表当前启用状态。

## 1. 日常体检

```bash
systemctl is-active ygo-collector ygo-web ygo-qq ygo-cloud-watch nginx
ss -lntp | grep -E '8787|8789|8788|3001|8791'
docker ps --filter name=napcat --format '{{.Status}}'
curl -s -o /dev/null -w 'share=%{http_code}\n' http://127.0.0.1:8787/health    # nginx
curl -s -o /dev/null -w 'upstream=%{http_code}\n' http://127.0.0.1:8789/health  # share 本体
curl -s -o /dev/null -w 'web=%{http_code}\n'   http://127.0.0.1:8788/health
free -h
df -h /
tail -20 /opt/ygobot/data/logs/health.log
```

预期：四个 `active`（collector / web / qq / cloud-watch）+ `nginx` active；8787（nginx）/8789（share 本体）/8788/3001/8791 都在；napcat `Up`；三个 200。

2026-11-02 基线：空闲 available 约 334Mi；8 局在录时 available 约 266MB、collector CPU 约 109%。磁盘 9.6G/40G（26%），swap 未用。

## 2. 服务控制

```bash
systemctl restart ygo-collector     # 只发现/派发 + 8787；不再本地进房
systemctl restart ygo-cloud-watch   # 云端客户端（只丢它当前那一间）
systemctl restart ygo-web           # 8788 统计后台
systemctl restart ygo-qq            # QQ 指令
systemctl reset-failed ygo-collector
```

重启 collector 会重置远程任务板：云端客户端当前任务可能 `report` 409，但已录文件仍会
`/watch-api/upload` 入库；重启 `ygo-cloud-watch` 只影响它当前那一间。

构筑/Side/排序相关模块（`bot/statistics_build_detail.py`、`bot/deck_sort.py`、`bot/statistics_match_identity.py`、`bot/statistics_population.py`、`bot/deck_image.py`、`bot/service.py`、`bot/statistics_build.html/js`）同时被 `ygo-web`、`ygo-qq`、`ygo-collector` 加载：改这些必须三服务重启，只重启 web/qq 时 8787 公开分享页仍会跑旧代码。`deck_sort.py` 为 2026-11-03 新增文件。

## 3. 日志

| 文件 | 内容 |
|---|---|
| `data/logs/bot.log` | 业务日志 |
| `data/logs/watch-manual.log` | 观战手动/启动输出 |
| `data/logs/watch-events.jsonl` | 进场、失败、夜间模式等事件 |
| `data/logs/watch-metrics.jsonl` | 采集指标 |
| `data/logs/join-diagnostics.jsonl` | 进场诊断（含 silent_ip） |
| `data/logs/qq-diagnostics.jsonl` | QQ 收发诊断 |
| `data/logs/web-access.jsonl` | 8788 访问 |
| `data/logs/health.log` | 巡检告警/恢复 |
| `data/logs/health-cron.log` | cron 每次运行输出 |
| `data/logs/backup.log` | 每日备份 |
| `data/logs/deck-naming.log` | 卡组命名审计（时间/IP/构筑/新旧名） |
| `/var/log/nginx/ygobot.access.log` | 公网 8787 真实 IP 访问日志（含扫描器） |
| `/var/log/nginx/ygobot.error.log` | nginx 错误与限流（`limiting requests`） |

常用：

```bash
journalctl -u ygo-collector -n 80 --no-pager
journalctl -u ygo-cloud-watch -n 80 --no-pager
journalctl -u ygo-qq -n 80 --no-pager
grep -iE 'error|Traceback|失败' /opt/ygobot/data/logs/bot.log | tail -20
```

## 4. 备份与恢复

- 每天 **04:15** 由 `ygo` 执行 `/opt/ygobot/tools/backup.sh`，输出到 `data/backup/`。
- 当前是 sqlite `.backup` + gzip，保留 3 天；2026-11-02 起脚本用 `nice -n 10` 跑。备份后的收尾不再直接 `wal_checkpoint(TRUNCATE) || true`（失败会被吞掉），改由 `tools/wal_guard.py` 接手：WAL >256MB 且无在录时，在 10 分钟窗口内反复抢一次 TRUNCATE（每次 `busy_timeout=3s`），结果写 `data/logs/wal-guard.jsonl`；抢不到会在 `backup.log` 留一行提示。2026-11-10 起生效。
- 2026-11-02 20:19 已生成 `bot-2026-11-02.sqlite3.gz`（94MB）。
- 另有手工快照 `pre-functional-20261102.sqlite3`（355MB），不要当每日备份。
- **手工全量备份注意事项**：`.backup` 期间持长读事务，WAL 会持续增长（2026-11-02 23:02 曾涨到 323MB，导致机器人写分享链接报“database is locked”）。手工备份请
  `nice -n 10 sqlite3 ... ".backup ..."`，结束后补一次 `PRAGMA wal_checkpoint(TRUNCATE)`；不要和命名重算等重活同时跑。

手工备份：

```bash
sudo -u ygo sqlite3 /opt/ygobot/data/bot.sqlite3 ".backup '/opt/ygobot/data/backup/manual-$(date +%F-%H%M).sqlite3'"
```

恢复（先停服务）：

```bash
systemctl stop ygo-collector ygo-web ygo-qq
cp /opt/ygobot/data/bot.sqlite3 /opt/ygobot/data/bot.sqlite3.before-restore
gunzip -c /opt/ygobot/data/backup/bot-YYYY-MM-DD.sqlite3.gz > /opt/ygobot/data/bot.sqlite3
chown ygo:ygo /opt/ygobot/data/bot.sqlite3
systemctl start ygo-collector ygo-web ygo-qq
```

恢复前确认备份日期与完整性；恢复会丢当天数据。

## 5. 告警

**邮件怎么读（2026-11-08 v2）**：主题决定要不要动手。

| 主题 | 含义 | 要做什么 |
|---|---|---|
| `[需处理]` | 已经出事，或不做会出事 | 按正文「需要你做什么」执行；做完不用回复 |
| `[留意]` | 已自动恢复 / 影响有限 | 不用动手；同一天反复出现再查 |
| `[已恢复]` | 此前报过的问题好了 | 不用做任何事 |
| `[YGO 日报]` | 每天 09:00 汇总 | 通常不用做；出现「仍需注意」才看 |

- 配置：`/etc/ygobot/notify.env`（600），当前只有 `SMTP_*`（HOST/PORT/USER/PASS/TO）。
- 测试：`python3 /opt/ygobot/tools/healthcheck.py test-notify`。
- 干跑（只体检、不重启、不发通知）：`python3 /opt/ygobot/tools/healthcheck.py check`，输出当前 issues 与详情，约 1 秒。
- 2026-11-02 测试：SMTP 成功发送一次；PushPlus **未配置**（`PUSHPLUS_TOKEN` 不在文件里）。
- 若以后加 PushPlus，healthcheck 会优先用它；失败再回落 SMTP。
- 巡检每 5 分钟：检查三个 unit + `nginx`、8787（nginx）/8789（share 本体）/8788/3001、watch 指标新鲜度、磁盘、内存；unit 死了会尝试 `systemctl restart` 并推送。
- **QQ 链路探针**（2026-11-02 新增，`healthcheck.py check_qq`）：用 OneBot WS 只读查询
  - `QQ 未登录（需要扫码）`：账号不在线，去 `127.0.0.1:6099` WebUI 扫码；
  - `QQ 接口无响应（OneBot 未连接）`：WS 连不上或查询超时；
  - `QQ 可能假在线（长时间没有新消息）`：10:00–24:00 之间连续 4 小时没有任何群消息（监控前 3 个群），
    常见于 QQ 端静默掉线而 NapCat 仍报 `online`——处理：`docker restart napcat`，必要时扫码。
  - 三类的告警正文会带详情（多久没消息、监控几个群等）。


历史噪音：2026-11-02 19:25 因 8787 TIME_WAIT 连续告警，19:30 恢复；属于已修问题。另有一次重启窗口内误报（`c61a92e` 已修）。

### 5.1 本机外部探针（`tools/server_health_watch.ps1`，2026-11-08 v2）

- 运行方式：本机 Windows 计划任务 `YgoServerHealthWatch`，每 2 分钟一次；服务器资源探针每 10 分钟一次 SSH，一次取全。
- 只报“需要动作”或“已经出事”：服务器不可达（连续 3 次）、OOM、WAL >2GB、盘 <8GB 弹窗+邮件；服务异常重启、非良性 Traceback 只发【留意】邮件；`BrokenPipeError`/连接重置视为良性，不告警。
- 恢复：不可达要连续 2 次正常才发一封“已恢复”；服务器端 P1 要稳定 5 分钟才发恢复；P2 不发恢复，只进日报。
- 内存 PSI 只在 `avg300 ≥ 40%` 且健康耗时 >2s（或非 200）时发【留意】，夜间只发邮件，6 小时不重复。
- 文案固定四段：发生了什么 / 影响 / 需要你做什么 / 不处理会怎样；主题前缀 `[需处理]` / `[留意]` / `[已恢复]`。
- 09:00 日报改由服务器端发（见 5.2），本机不再发日报。
- 状态与日志：`data/health-watch/state.json`、`data/health-watch/watch.log`；阈值常量在脚本顶部；脚本必须保留 UTF-8 BOM。
- 教训：08:18 只看 `PSI ≥10%` 把日常统计扫描当成故障；而同日 WAL 涨到 10.5GB、collector 因 `database is locked` 崩了 4 次，反而没有任何告警。告警应绑定后果，不绑定压力表。

### 5.2 服务器端巡检（`tools/healthcheck.py`，2026-11-08 v2）

- 运行方式：`ygo-health-resources.timer` 每 30 秒（内存/磁盘）、`ygo-health-heartbeat.timer` 每 60 秒（unit/端口/8787 health/QQ/采集心跳）；都是 oneshot，不需要常驻。
- 去抖：端口 180s、health 600s、QQ 120–180s、unit 失败立即；恢复要稳定 300s；同一事件 6 小时内不重复；P2（内存、重启、Traceback）不发恢复。
- 内存：`<80MB` 持续 5 分钟才报（`HEALTH_MIN_AVAILABLE_MB=80`，`HEALTH_RESOURCE_HOLD_SECONDS=300`）。**300MB 在这台机是常态，不再作为告警线**；整机卡死由本机外部探活兜底。
- 日报：每天 09:00 一封，主题 `[YGO 日报]`，正常时直接写“今天不需要你操作”；事件流水 `data/logs/alert-events.jsonl`。
- 配置：`/etc/ygobot/notify.env` 的 `HEALTH_*`（阈值、hold、重复间隔、磁盘百分比），改完下一次 timer 生效，不需要重启服务。
- 验证：`python3 /opt/ygobot/tools/healthcheck.py check`（只体检、不重启、不发通知）、`--resources --dry-run`（打印当前判据）。
- 回滚：覆盖 `/opt/ygobot/tools/healthcheck.py` 备份 + 恢复 `notify.env` 旧值；定时器会自动用回旧逻辑。

## 6. 故障处置

### 6.1 8787 连不上（浏览器 ERR_CONNECTION_REFUSED）

```bash
ss -lntp | grep -E '8787|8789'
journalctl -u ygo-collector -n 40 --no-pager
systemctl status nginx --no-pager -l | head -5
```

- 8787 没有监听但 8789 在：nginx 没起 → `systemctl restart nginx`。
- 8787 是 nginx、但访问返回 **502**：share 本体（8789）挂了 → 看 `journalctl -u ygo-collector`。
- 两个都没有：`systemctl restart ygo-collector`；看日志是否 `Address already in use`。
- `EADDRINUSE` 但 `ss` 看不到：老版本 TIME_WAIT；当前已设 `allow_reuse_address = os.name != "nt"`，若复发确认 `bot/share.py` 是否被旧文件覆盖。
- 起来后 `curl http://127.0.0.1:8787/health` 应为 200。

### 6.2 SSH 超时

1. 本机查公网 IP：`(Invoke-RestMethod https://ipinfo.io/ip)`。
2. 阿里云 → 安全组 → 入方向 → SSH(22) → 来源加 `新IP/32`。
3. 仍不行用控制台 **Workbench**。
4. 不要反复重试；fail2ban 可能临时封禁。
5. 若 `ping` 正常、TCP 22/8787 能建立连接，但 SSH banner 和 8787 HTTP 都超时，通常不是安全组或密钥，而是主机内存/IO 卡死：用控制台 **Workbench/VNC**；VNC 也进不去就直接在控制台**重启实例**。2026-11-03 22:10 出现过该现象（见 6.4）。

### 6.3 QQ 机器人不说话

```bash
systemctl is-active ygo-qq
docker ps --filter name=napcat
journalctl -u ygo-qq -n 60 --no-pager
ss -lntp | grep 3001
```

- NapCat 掉线通常要重新扫码，需要电脑/Workbench 打开 `127.0.0.1:6099` WebUI。
- bot 日志出现 `NapCat 接口已连接` 才代表 OneBot 通了；QQ 账号在线是另一层。

本机便捷入口（2026-11-12）：桌面 `QQ重新登录.lnk` 调用 `tools/open_cloud_qq_login.ps1`，自动建立 SSH 别名 `ygo` 的隧道 `127.0.0.1:16099 → 服务器127.0.0.1:6099`，打开 `http://127.0.0.1:16099/webui/`。已有同参数隧道复用，端口被其他程序占用则报错；仅本机回环监听，不改线上配置、不重启服务、不含凭据。按用户11-12追加要求，入口每次通过SSH在内存读取服务器现有WebUI token，使用NapCat原生token链接自动认证并跳转QQ登录页，无需手填token；token不写脚本、快捷方式或日志，浏览器按WebUI原有机制保存会话。若启用2FA仍须用户完成验证码。扫码遵守观察期 SOP：确认无同号PC登录、掉线至少10分钟、原手机原网络、不反复扫码。成功登录后，现有 `ygo-qq` 每300秒探测一次，正常应在约5分钟内接回；探测从转人工起最多24小时，过期需单独处理，不能反复扫码解决。工具已验证PowerShell语法、HTTP200与重复使用隧道、现有token API认证，以及实际双击桌面快捷方式后自动进入QQ登录页（URL已清除token）；已切至扫码标签，真实扫码恢复待用户验收。11-12后续加固：固定Windows OpenSSH和用户SSH配置路径；读取超时20秒，网络类失败仅重试一次，不自动重复QQ登录。脱敏阶段码写入 `data/qq-login/launcher.log`，不记录token、响应正文或含token的URL。用户曾遇到读取报错，复测成功，尚未定位其当时具体根因；浏览器连接不可用时仅有启动与认证检查证据，不能当作用户扫码恢复成功。关闭浏览器不会关闭隧道；移除工具时按进程命令行确认并结束本工具的 `ssh.exe -N ... 127.0.0.1:16099:127.0.0.1:6099 ygo`，不要结束其他SSH会话。

### 6.4 内存紧张 / 应用层无响应

2026-11-03 22:10 事故：21:58–22:10 journald 连续报 **115 次** “Under memory pressure”，22:10:51 后日志中断；主机 `ping` 正常、TCP 22/8787 可连接，但 SSH banner 和 8787 HTTP 超时，8789 拒连。用户 22:38 通过控制台重启实例后恢复，重启后 available 约 704MB。实例类型 `ecs.e-c1m1.large`（经济型共享 CPU），**CPU 使用率低不代表有余量**；未保留到 OOM-killer 记录。

2026-11-03 22:54 复发：16 次 “Under memory pressure”（22:54:14–22:58:42）后 fork 堵死——8787 `/health` 仍 200，但 SSH banner 超时、VNC `login` 不出 `Password:`、QQ 不回命令；23:08 控制台重启。恢复后已给 `ygo-web` 加 drop-in（`MemoryHigh=420M`/`MemoryMax=500M`，初设 350M 过紧后上调）并把观战改成 2+4（线上 2 个 `c4-*`、本机 4 个 `pc-*`）。**这次卡死前没有发出任何提醒**（阈值 150MB 太晚、巡检与发信都在同机、22:54:48 邮件 `SSLEOFError`、无外部探活），完整复盘与余量分级见 `docs/incident/INCIDENT_2026-11-03_MEMORY.md`。看 web 是否顶到上限：

```bash
systemctl show ygo-web -p MemoryCurrent -p MemoryPeak -p MemoryHigh -p MemoryMax
cat /sys/fs/cgroup/system.slice/ygo-web.service/memory.events   # 关注 high/max 计数是否增长
```

处理顺序：

```bash
free -m
uptime
vmstat 1 5
ps -eo pid,rss,comm --sort=-rss | head -10
dmesg -T | tail -40
```

- 先看 `vmstat` 的 `wa`、`ps` 的 `D` 状态、`dmesg` 的 I/O/hung task；CPU 低但 `wa`/load 高说明在等磁盘，不是 CPU 空闲。
- 不要随意 kill collector；优先 `systemctl restart ygo-web` 释放统计缓存。
- 应用层无响应时不要反复 SSH；用控制台 VNC，VNC 也不行就重启实例。
- 长期方案：升 2C4G 或换非经济型实例，或把 web 拆到另一台；减少 6 个 watch worker/大查询并发。
- 红线：available < 200MB 不做非必要备份/全库校验/并发重启；< 150MB 不重启 collector；不要对 545MB 备份跑 `PRAGMA integrity_check`/`quick_check`。

#### 6.4.1 后台任务的生产保护

QQ 收发、网页实际查询、观战采集优先。预计算、缓存、预热和旁路验证只使用有余量的资源。重型首轮全量或压测在独立环境运行；必要的生产抽样从少量开始，用单实例、限并发、限资源、可中止的方式执行。避免与现有重任务重叠。

- **启动前**用近期真实业务延迟、录制状态、可用内存、交换空间和 I/O 压力核对余量，沿用上一节的运维红线。
- **运行中**同时看业务请求和主机压力。`/health` 200 只能确认健康入口可访问。低优先级与进程内存上限也要结合整机 I/O 和交换压力验收。业务变慢、录制异常或资源告警时，立即停本轮可中止的非核心任务，保留已发布的有效快照，复查常规服务。
- **缓存刷新**只在后台进行。失败、退让或超时后，按有效期和权限继续用上次成功结果，或者明确返回暂不可用。缓存未命中不允许把全量生成带入正常请求。恢复后再按容量逐步恢复后台任务。

前百构筑图、前 200 卡组候选等为首次查询准备的中间数据，按数据种类配置后台刷新周期和可接受的数据年龄。上线前用实际变化和资源数据验证周期；优先复用已有调度及计算结果，只刷新变化项。记录快照核验时间、覆盖、每轮开销和跳过原因，按实际观测调整频率。

### 6.5 数据库忙 / 查询慢

- 统计接口有 30 秒缓存桶，重复请求应 <0.1s。
- 首次慢是已知：`recordings` / `card-report` 在录制高峰约 13–25 秒，不是故障。
- `database is locked`：先看 `journalctl -u ygo-collector --since '-30 min'`。写锁等待自 2026-11-06 起为 30 秒（原 5 秒），`top100_loop` 也不会再因单次异常退出进程。若仍频繁，查 WAL 大小与长查询（见 6.8）。
- 不要在生产库上跑 `VACUUM`（会锁库）。

### 6.6 统计链接 410 / 页面空白

- token 2 小时过期，群里重新发「统计」。
- 想临时长期：`config.json` 的 `share.stats_link_hours` 改 0 → 重启 `ygo-qq`。
- 已发出的旧链接不会自动延长。

### 6.7 collector 崩溃循环

```bash
journalctl -u ygo-collector -n 100 --no-pager | tail -40
```

常见：8787 绑定失败、DB 权限、配置路径。修完 `systemctl reset-failed ygo-collector && systemctl start ygo-collector`。

2026-11-06 起 `database is locked` 不会再打死进程（`top100_loop` 有兜底，写锁等待 30s）；若仍看到 collector 反复重启，按 6.8 查 WAL 与长读事务。

### 6.8 WAL 膨胀 / 盘将满

判据：`bot.sqlite3-wal` 正常应 ≤128MB（`journal_size_limit`），>2GB 异常；盘可用 <8GB 立即处理。

**2026-11-10 起多一层早期判据**：超过 512MB 且连续 **6 小时**没回落 → 服务器 `healthcheck.py` 报 P2「数据库临时文件一直没缩回去」（只发邮件、不弹窗，随日报汇总）；>2GB 仍由本机探活的 P1 兜底。

**用词**：WAL 没有「压缩」这个动作，只有 `checkpoint` + 自动 `reset` 把文件缩回 128MB。本机探活告警与 `watch.log` 已按此改写（标题为「需要回收」），并在告警证据和每 10 分钟的 `probe ... walgap=` 里给出**未写回主库的字节数**：`walgap` 很小而文件很大 = 有读事务钉住快照；`walgap` 也很大 = checkpoint 长期没推进。

```bash
stat -c %s /opt/ygobot/data/bot.sqlite3-wal
sqlite3 /opt/ygobot/data/bot.sqlite3 'PRAGMA busy_timeout=30000; PRAGMA wal_checkpoint(TRUNCATE);'
```

- 返回 `0|0|0` = 成功，文件归零；返回 `busy=1`（如 `1|-1|-1`、`0|log|1`）说明有长读事务钉住快照。
- 仍 busy：`systemctl restart ygo-web` 再试；还不行就短暂 `systemctl stop ygo-collector ygo-web`，截断后立刻 `start`（几秒，避开在录高峰）。
- 截断前可 `sqlite3 .backup` 留快照；**不要删 WAL 文件本身**，也不要 `VACUUM`。
- 2026-11-06 实测：10.57GB→0、1.98GB→0，随后稳定 128MB。写入来源尚未定位（约 10MB/s；已排除 `stat_card_facts` 整表重写，该表按 digest/player UPSERT），叠加偶发长读事务；现由 2GB 告警兜底。详见 `docs/topics/ALERTING_AND_WAL_20261106.md`。
- **2026-11-10 实测（4.4GB，22.5 小时没有一次 reset）**：只读 `-shm` 头看到 `nBackfill` 卡在 1,092,825、`mxFrame` 继续涨 → 有读事务钉住快照；**只重启 `ygo-web`，37 秒后 WAL 自动缩回 128MB**，全程没用手动 TRUNCATE。所以顺序是：先看 `wal-guard.jsonl` 昨晚是否 busy → 再只重启 `ygo-web`（比停 collector+web 轻）→ 仍不缩才停双服务。详见 `docs/topics/ALERTING_AND_WAL_20261106.md` §E。

## 7. 磁盘清理

服务器每小时清理过期的矩阵验证数据库和备份中间文件。清理规则、日志与停用方法见[磁盘自动清理](../topics/ALERTING_AND_WAL_20261106.md#磁盘自动清理)。下表为历史手工清理候选，执行前需确认。

| 项 | 大小 | 说明 |
|---|---|---|
| `bot/*.bak-*`（494 个） | 9.6MB | 历次改代码备份，可只留最近 10 个 |
| `data/bot-before-pathfix.sqlite3` | 346MB | 路径修复前快照 |
| `data/bot-before-relpath-repair.sqlite3` | 347MB | rel_path 修复前快照 |
| `data/backup/pre-functional-20261102.sqlite3` | 355MB | 手工快照 |
| `/opt/ygobot/C:\Users\...`、`/opt/ygobot/D:\pythons\...` | 小 | Windows 路径误建目录，确认无引用后删 |

清理前先 `ls` 确认，保留最近一份可用备份。

## 8. 定时任务

```
*/5 * * * * root /usr/bin/python3 /opt/ygobot/tools/healthcheck.py >> data/logs/health-cron.log 2>&1
15 4 * * * ygo /opt/ygobot/tools/backup.sh >> data/logs/backup.log 2>&1
```

修改后 `systemctl restart cron` 不必；cron 自动读。

## 9. 每设备观战令牌（`令牌分发`）

- QQ 群/私聊发 `令牌分发` 自动签发绑定 `worker` 的 `wt_...`；数据库 `watch_tokens` 只存 SHA-256，默认 30 天，可过期/吊销。
- 管理员私聊：`令牌分发 列表`、`令牌分发 吊销 <客户端名称>`、`令牌分发 吊销 QQ <QQ号>`。
- 只对保密名单开放：`remote.token_groups`/`token_users`，未配置时沿用 `statistics.allowed_groups`/`private_users`；群聊不因管理员身份绕过群名单。
- 只改 QQ 命令/名单配置重启 `ygo-qq`；改 `watch_api.py`/`watch.py` 才重启 collector。详细说明与回滚见主仓库 `D:/pythons/qq-replay-bot/docs/WATCH_DEVICE_TOKENS.md`。
- 资源实测（2026-11-03 21:39）：2 vCPU / 1740MB RAM，available **276MB**（部署前低到 146–160MB）；磁盘 40GB，used 12GB / available **26GB**；本次 DB 备份 **545MB**；collector 峰值 307.7MB、qq 24.4MB。
- 低资源红线：available < 200MB 不做非必要备份/全库校验/并发重启，< 150MB 不重启 collector；磁盘可用 < 2GB 停止新备份/部署，< 1GB 先清旧备份/日志但**不要删** `bot.sqlite3`/WAL/SHM/`data/replays`。
- 不要对 545MB 备份跑 `PRAGMA integrity_check`/`quick_check`，不要 `VACUUM`，不要 `cp` 热复制正在写的 DB；一次只保留一份待确认的全量备份。2026-11-03 曾因整库校验造成 SSH 短暂无响应。
- 例行只跑 `free -m`、`df -h /opt/ygobot`、`du -sh data/backup data/logs`；令牌表本身很小，不是磁盘增长主因。

## 10. 2026-11-03 构筑/Side/排序修复部署记录

- 提交：`9d62844`（本地主仓库）；新增 `bot/deck_sort.py`，修改 `statistics_build_detail.py`、`statistics_match_identity.py`、`statistics_population.py`、`deck_image.py`、`service.py`、`statistics_build.html/js`、`statistics_deck_naming.py`。
- 备份：`/opt/ygobot/data/config-backups/deck-fix-20261103-2239/`（8 个旧文件）。
- 部署：9 文件 `install -o ygo -g ygo`、`py_compile`、SHA256 逐文件对照，`systemctl restart ygo-collector ygo-web ygo-qq`；三服务 active、8787/8788 health 200、NapCat 已重连。
- 验收：owner-cookie 调 `build-detail`，祈祈巧默认第 1 局主卡 40、宇宙性飓风 0、Side 推测 2；第 2 局主卡 2、Side 中 0。证据 `workflow-results/deck-fix-production-20261103.txt`、`deck-fix-deployment-20261103.txt`。
- 回滚：从上述备份目录拷回 8 个文件（`deck_sort.py` 删除或保留但不被旧代码 import），`chown ygo:ygo`，重启三服务。
- 未做：未发真实 QQ 测试消息；8787 token 分享页未做浏览器点击级验收（collector 已重启加载新代码）。


## 2026-11-05 统计性能发布补记

web已设单核CPU时间预算及较低相对权重；data/logs/statistics-query-timings.jsonl记录耗时并有界轮转，CPU上限不覆盖其他服务。 详见[统计性能与CPU保护](../archive/STATISTICS_PERFORMANCE_20261105.md)，发布证据见根交接当前状态。

最终修正以STATISTICS_PERFORMANCE_20261105.md顶部与末节为准：后台Side/录像分析不持有网页查询锁；6013751已部署，CPU预算保留。GitHub收尾8dd6112。

## 11. 2026-11-06 Side 批次与预热运维

- Side：`systemctl status side-inference.service`、`systemctl list-timers side-inference.timer`；状态 `data/side-inference-state.json`；跳过原因 `memory_low / active_observations / capture_status_stale / already_running / partial(max_seconds) / conflict`；锁 `data/side-inference.lock` 在死进程或超 2 小时时自动接管。
- 预热：config `prewarm` 段（`enabled / scopes / interval_seconds / include_recordings / include_card`），默认关闭；状态 `data/prewarm-state.json`（每 key 的 `saved_at / age_seconds`、`last_step / last_skip`、cursor）；跳过原因 `refresh_busy / side_batch_running / memory_low / meminfo_unavailable`。
- 观察：`statistics-query-timings.jsonl`、`free -m`、web RSS、`data/bot.sqlite3-wal`（`journal_size_limit` 128MB）、`stat_games/stat_card_facts` 计数。
- 回滚 Side：恢复备份的 `side_cache.py / side_inference.py`，删 `side_runner.py`，config 去掉 `side_inference`（或改 `external=false`），`chown ygo:ygo`，`systemctl restart ygo-web`，停用 timer。
- 回滚预热：恢复备份的 `statistics_server.py`，删 `statistics_prewarm.py`，**只删 config 的 `prewarm` 段**（不要整份恢复，避免覆盖其他对话的配置），`chown ygo:ygo`、`chmod 600 config.json`，`systemctl restart ygo-web`，核对 `sha256sum`、`/health` 200、`prewarm` 段不存在。
- 版本摘要（sha256 前 16）：`statistics_server.py 9d2d8304`、`statistics_prewarm.py d16c2c66`、`side_cache.py 17c3cc0e`、`side_inference.py 1a462fc6`、`side_runner.py 2881fb4e`；备份 `/opt/ygobot/data/config-backups/side-out-of-process-20261106-172352/`、`side-lowmem-20261106-180251/`、`prewarm-both-20261106-183039/`（路径记录在 `/root/last-*-backup`）。
## 12. 2026-11-06 页面提速运维项

- CPU：web 的 `CPUWeight=200` 在 `/etc/systemd/system/ygo-web.service.d/cpu-budget.conf`（改后 `daemon-reload` + 重启 web 才生效）；collector `systemctl set-property ygo-collector CPUQuota=120%`（立即生效、无需重启 collector）。
- 缓存预算：`bot/statistics_refresh.py` `MAX_KEYS=256`、`MAX_BYTES=64MB`；目录 `data/query-cache/last-success`（受 `MAX_AGE=1800` 约束）。
- 构筑详情：走 QueryRefresh，key 为 `('deck-detail', 玩家名)`，**不按查询串归一化**；last-success 跨重启。
- 预存：config `prewarm`（scopes 100/100+200/200，interval 300，include_matrix，`builds={enabled, interval_seconds:15, stale_seconds:1200}`）；状态 `data/prewarm-state.json`。
- 观察：`data/logs/statistics-query-timings.jsonl`（kind 含 deck-detail/roster/matrix）、`free -m`、web RSS、WAL、last-success 文件数。
- 回滚：web 权重 `/root/ygo-web-cpu-budget.conf.bak-*`；roster `/root/last-roster-cache-backup`；构筑预热 `/root/last-build-prewarm-backup`；portal `/root/last-deck-detail-backup`；矩阵/系列 `/root/last-matrix-roster-backup`。恢复后 `chown ygo:ygo`、重启 web、核对 sha256 与 `/health`。
- 版本摘要：`top100 0fd37ea2`、`card_series 6e5fe2b6`、`statistics_dashboard 84d126fb`、`statistics_refresh 5935234f`、`statistics_portal baab1698`、`statistics_prewarm 4c7a2245`、`statistics_server 1b46b199`。
## 2026-11-07 00:30 QQ 机器人同步

- QQ `前百饼图`（top100_pie）与网页同数据源；新增 payload 2 分钟缓存 + 原有 PNG 缓存，重复请求约 11s → 9ms。已部署 `top100_pie.py ad6e752d`，观察期未重启 ygo-qq，下一次重启生效；回滚 `/root/top100_pie.before-cache.py`。
- QQ 其他统计命令走门户 API，门户提速后自动变快。
