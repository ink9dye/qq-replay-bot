# 2026-11-03 内存耗尽整机卡死复盘（含「为什么没能在卡死前发出告警」）

- 服务器：`101.201.108.188`，Ubuntu 24.04，实例 `ecs.e-c1m1.large`（**2 vCPU / 1740MB**，经济型共享 CPU）
- 事故：2026-11-03 **22:54:14–22:58:42** 内存压力，**23:08 用户控制台重启**，23:10:02 服务恢复
- 性质：不是某个服务崩溃，而是**整机余量耗尽 → fork 堵死**；`ygo-qq` 因此无法回消息
- 相关变更：`ygo-web` cgroup 上限、观战拓扑 2+4、本机 4 个 `pc-*` worker
- 证据目录：`workflow-results/incident-20261103-2310/`

---

## 1. 摘要

1. 22:54:14 起 journald 连续 16 次 `Under memory pressure`，22:54:44 之后巡检、SSH、VNC 登录全部无法新建进程。
2. 表现具有强误导性：**8787 `/health` 一直 200**（collector 已有进程在 `accept`，不需要 fork），QQ 由 NapCat 容器维持在线，但**任何需要 fork 的操作都失败**——机器人不回话、SSH banner 超时、VNC `login` 输入 `root` 后不出 `Password:`。
3. **告警没有在卡死前送达**：阈值 150MB 太晚、巡检与发信都在同一台正在窒息的机器上、唯一触发的一条邮件在 22:54:48 因 `SSLEOFError` 发送失败、也没有外部「死信开关」。
4. 根因是**余量**：2C2G 常驻已占 1.3–1.55GB，事故时只剩几十到一两百 MB 可调度；重启只能把余量恢复到约 700MB，不减少常驻就会再次耗尽（22:10 已发生过一次，22:54 复发）。

---

## 2. 时间线（精确到秒，均可在证据里复查）

| 时间 | 事件 | 证据 |
|---|---|---|
| 22:53:29–22:53:30 | 常规 resources 巡检正常完成 | `journalctl -b -1` |
| 22:53:58 | heartbeat 巡检开始 | 同上 |
| 22:54:00 | resources 巡检开始 | 同上 |
| **22:54:14** | **第一条 `Under memory pressure`**（journald） | 同上 |
| 22:54:43–22:54:44 | 该次 resources 巡检结束（**最后一次成功巡检**） | 同上 |
| 22:54:47–22:54:53 | journald/resolved 继续刷 `Under memory pressure` | 同上 |
| 22:54:53–22:54:54 | heartbeat 巡检结束 | 同上 |
| **22:54:48** | 唯一触发的一条告警：`QQ 可能假在线（长时间没有新消息）`，**邮件发送失败 `SSLEOFError`** | `data/logs/health.log` |
| 22:55:00–22:55:02 | 继续 `Under memory pressure` | `journalctl -b -1` |
| 22:55 左右 | 用户发现机器人不回话；本机开始尝试 SSH | 会话记录 |
| 22:55:14（应触发） | 下一次 resources 巡检**没有启动**（systemd 无法 fork oneshot） | `journalctl -b -1` 无对应记录 |
| 22:55–23:08 | 8787 `/health` 仍 200；SSH 22 端口 TCP 可连但 **banner 超时**；VNC tty1 `login` 不出 `Password:` | 会话记录/VNC 截图 |
| 22:57:21–22:58:42 | 最后 4 条 `Under memory pressure`，之后日志中断 | `journalctl -b -1` |
| 23:08 | 用户阿里云控制台重启实例 | 会话记录 |
| 23:10:02 | `ygo-collector`/`ygo-web`/`ygo-qq` 恢复；23:10:28 `NapCat 接口已连接` | `systemctl`/`bot.log` |
| 23:12 | `ygo-web` drop-in（MemoryHigh/Max）生效 | 本轮变更 |
| 23:17 | 观战改 2+4；`/watch-api/status` 6 个 online | `watch-status-2plus4.txt` |
| 23:22–23:23 | 发现 350M 上限过紧（high 事件 78k、PSI 50%），调至 **420M**，压力立即回落 | `snapshot-03-final.txt` |

---

## 3. 机理：为什么是「半死不活」

**fork 需要可调度内存和可创建的任务结构。** 当内存回收进入抖动（thrash），内核会阻塞在直接回收上，新进程创建（`fork`/`exec`）拿不到资源：

- **8787 还 200**：collector 的监听 socket 早已打开，`accept` 一个连接不需要 fork 新进程，所以健康检查接口还能回。
- **QQ 显示在线**：QQ 登录态在 NapCat 容器里，容器进程早就跑着；但 `ygo-qq` 处理消息、起线程/子任务需要内存，于是「在线但不回话」。
- **SSH banner 超时**：TCP 三次握手由内核完成（所以端口"能连"），但 sshd 子进程/PAM 起不来，banner 发不出去。
- **VNC `login` 不出 `Password:`**：`login` 已显示提示符，但 PAM 会话创建卡住。
- **swap 没救场**：`/swapfile` 2GB 存在但 `used=0B`；事故时没有换出任何页（当时没有逐秒 `meminfo`/PSI 留档，无法精确还原是哪些页导致抖动，这点如实说明）。可证实的是：**没有 OOM-killer 记录**，机器不是"被杀"，而是"卡住"。

结论：这不是容器/单个 Python 进程的故障，**重启服务无效**（fork 都起不来），只能控制台重启实例。

---

## 4. 为什么没能在卡死之前发出告警（重点）

现有告警链是：`systemd timer → healthcheck.py → SMTP（/etc/ygobot/notify.env）`，三个环节**全部运行在同一台机器上**。本次三个环节依次失效：

### 4.1 触发太晚：阈值 150MB、且要持续 120 秒

- `healthcheck.py --resources` 的阈值来自 `HEALTH_MIN_AVAILABLE_MB`，**默认 150MB**（`notify.env` 里只有 5 个 `SMTP_*`，未覆盖该值）。
- 告警状态机 `update_alerts(..., hold=120, max_gap=90)`：需要**连续 120 秒**低于阈值才发；两次检查间隔超过 **90 秒**就重置状态。
- 也就是：从 22:54:14 首次压力到 22:55 左右卡死，只有约 **45 秒**；即便 22:54:44 那次巡检看到内存偏低，也远远不够 120 秒的 `hold`。
- 历史对照：21:29:30、21:34:00 曾因 `可用内存低于 150MB（124/116 MB）` 正常告警，说明阈值机制本身可用——**问题是这个阈值离"死亡点"太近**。

### 4.2 巡检和执行都在同一台机器上：机器一卡，巡检先死

- `ygo-health-resources.timer`（`OnUnitInactiveSec=30s`）与 `ygo-health-heartbeat.timer` 都是 **systemd oneshot**：每次检查都要 fork 一个 Python 进程。
- 22:54:44 之后，下一次（约 22:55:14）**没有留下任何 `Starting ygo-health-resources.service` 记录**——systemd 无法创建新进程，巡检直接停摆。
- 更糟的是 `max_gap=90`：巡检一旦停 90 秒，内存告警状态会被**重置**。等于「机器越接近卡死，越不可能告警」。

### 4.3 唯一触发的那条告警，邮件没发出去

- `22:54:48 alert: QQ 可能假在线（长时间没有新消息）`——heartbeat 巡检**确实发现了异常**。
- 同一秒：`22:54:48 mail failed: SSLEOFError(8, '[SSL: UNEXPECTED_EOF_WHILE_READING] ...')`——SMTP 连接在内存抖动中直接断掉。
- 更早的同类失败：`22:00:28`、`22:10:21` 均为 `mail failed: gaierror(-2, 'Name or service not known')`（DNS 在内存压力下不可用）。
- 结论：**告警通道本身在事故条件下不可靠**，不能作为兜底。

### 4.4 没有外部探活 / 死信开关

- 16 条 `Under memory pressure` 只写在**本机** journald；没有外发。
- `/proc/pressure/memory`（PSI）完全没有采集；本次事后实测事故后 PSI `some avg60` 一度到 **50%+**（web cgroup 抖动），这是比 150MB 更早的危险信号，但当时无人看到。
- 没有任何运行在**服务器之外**的检查：本机（Windows）、另一台机器、云监控、或"5 分钟无心跳就报警"的死信开关都不存在。

### 4.5 一句话总结

> 报警的「触发、执行、投递」全都跑在正在窒息的那台机器上；阈值又设在死亡线附近。**机器不是没有报警，而是报警和机器一起死了。**

---

## 5. 余量（本次事故的核心）

### 5.1 余量 ≠ `free`

看**`MemAvailable`**（可回收后仍能分配的内存），而不是 `free`；并且要扣掉**正常峰值**再看。2C2G 上，"已用 1.2GB、available 500MB" 听起来安全，但一次大查询/一次备份/6 个 worker 同时进房就能把 500MB 吃掉。

### 5.2 内存预算（2026-11-03 实测/文档值）

| 项 | 占用 | 说明 |
|---|---|---|
| `ygo-web`（8788） | **334–395MB**（anon 约 317MB） | 最大变量；已加 cgroup 上限 420M/500M |
| NapCat / QQ 容器 | **约 230–500MB**（`qq` 进程 RSS 232+71MB 等） | 容器内多进程，比文档早期"约 280MB"更高 |
| `ygo-collector` | 280MB 当前、峰值曾 **450MB** | 录制 + 8787 分享 |
| `ygo-qq` | 约 20MB | 进程本身很小，但需要能 fork 才能干活 |
| 线上 2 个 `c4-*` worker | 约 120MB | 从 6 个降下来，省约 230MB |
| dockerd / fail2ban / 系统 | 约 100–200MB | 固定开销 |
| page cache / slab | 其余 | 可回收，但回收本身要耗 CPU，回收不过来就抖动 |

### 5.3 事故前 vs 现在

| 指标 | 22:54 事故前（6 个 worker） | 23:23 现状（2+4） |
|---|---|---|
| `MemAvailable` | 低至约 150–270MB（文档/历史实测） | **480–570MB** |
| PSI `some avg60` | 事后无法取到（未采集）；同类事故必然很高 | 10.4%（从 54.9% 回落中），`avg10` < 1% |
| `ygo-web` | 350–450MB 且无上限 | 334MB / 峰值 395MB，**上限 420M/500M** |
| 线上 worker | 6 个（~350MB） | 2 个（~120MB） |
| 整机可调度余量 | 几十 MB，fork 开始失败 | 约 480MB+ |

### 5.4 建议的余量分级（比现有 150MB 提前）

| 级别 | `MemAvailable` | 建议动作 |
|---|---|---|
| 🟢 绿 | > 400MB | 正常 |
| 🟡 黄 | 300–400MB | 不做备份/全库校验/并发重启 |
| 🟠 橙 | 200–300MB | 只读运维；暂停大查询；考虑重启 `ygo-web` 释放缓存 |
| 🔴 红 | < 200MB | 立即释放：重启 `ygo-web`、暂停部分 `c4-*`；**禁止**再叠加操作 |
| ⚫ 黑 | < 150MB | 文档红线：**不重启 collector**、不做备份/校验；准备控制台 |

**为什么 150MB 太晚**：从第一次压力到 fork 失败只有约 45 秒；而且要连续 120 秒低于 150MB 才告警。等它触发，机器已经没有能力执行和发送告警了。

### 5.5 当前真实余量

- `MemAvailable` 480–570MB（观测区间 23:18–23:24）；
- `ygo-web` 峰值 395MB、硬顶 500MB → 最坏再涨约 **100MB**，仍有约 380MB 缓冲；
- PSI `avg10` 已回到 1% 以下，`high` 事件在调到 420M 后**停止增长**（78,168 → 78,168）；
- 若以后把 worker 加回 6 个，余量会再少约 230MB，届时需要重新评估（见 §7）。

---

## 6. 本次已做的变更（23:12–23:23，均已验证）

1. **`ygo-web` cgroup 上限**：`/etc/systemd/system/ygo-web.service.d/memory.conf`
   ```ini
   [Service]
   MemoryAccounting=yes
   MemoryHigh=420M
   MemoryMax=500M
   ```
   - 最初按 350M 设置，现场发现 `memory.events high=78168`、cgroup PSI `avg60=51%`——说明 350M **低于 web 的实际工作集**（anon 317MB），持续回收反而制造抖动。
   - 23:22 调整为 **420M**（live `systemctl set-property`，不重启）：`high` 事件停止增长，系统 PSI `some avg60` 从 54.9% 降到 10.4% 并继续下降；`max=0`、`oom=0`。
2. **观战拓扑 2+4**：线上只留 `c4-yumao`（冰冷羽毛）、`c4-binglengyu`（冰冷羽）；`c4-bingmo/c4-cangxue/c4-tingfengmian/c4-yunshenxu` 已 `disable --now`。本机跑 `pc-bingmo/pc-cangxue/pc-tingfengmian/pc-yunshenxu`，每个账号独立 data 目录，带 `PYTHONIOENCODING=utf-8`。
3. **验证**：`/watch-api/status` 6 个 online、`rooms=5/claimed=5`；8787/8788 health 均 200；本机 4 个进程均在（PID 41956/11900/35744/42456）。

---

## 7. 待办建议（均需用户批准，本轮未实施）

1. **外部探活（最高优先级）**：在本机或另一台机器上每 1–2 分钟请求 `http://101.201.108.188:8787/health` 并检查 QQ 心跳；连续 3 次失败即报警（走本机 SMTP/微信，不依赖服务器）。这是唯一能在「整机 fork 堵死」时仍能喊出来的方案。
2. **余量分级外发**：把 `MemAvailable` 的 300/200MB 两级和 PSI `some avg60 > 10%` 纳入巡检，**不要等 150MB**；`hold` 从 120 秒降到 30–60 秒，`max_gap` 与告警重置逻辑要分开（停机不应"洗掉"告警）。
3. **告警通道冗余**：SMTP 从本机改由外部机器发送，或至少保留一条不依赖 DNS/TLS 新连接的通道。
4. **PSI 留档**：每分钟把 `MemAvailable`、PSI、各 cgroup `memory.current` 写一行日志，便于下次复盘（成本 <1MB/天）。
5. **systemd-oomd（可选）**：配置在整机僵死前杀掉 `ygo-web` 或最占内存的 worker，用"死一个服务"换"整机活着"。
6. **升配评估**：若上述仍不够，2C4G 或把 `ygo-web` 拆到另一台；这是文档一直保留的兜底方案。
7. **本机 worker 自启**：目前 PC 重启后 4 个 `pc-*` 不会自动恢复，需要手工命令或（经批准后）建计划任务。

---

## 8. 回滚

```bash
# 回滚 web cgroup 上限
rm -f /etc/systemd/system/ygo-web.service.d/memory.conf
systemctl daemon-reload
systemctl set-property ygo-web MemoryHigh=infinity MemoryMax=infinity
systemctl restart ygo-web

# 恢复 6 个线上 worker（会重新占用约 230MB）
systemctl enable --now ygo-cloud-watch@c4-bingmo ygo-cloud-watch@c4-cangxue \
  ygo-cloud-watch@c4-tingfengmian ygo-cloud-watch@c4-yunshenxu

# 停本机 4 个 worker：结束对应 python.exe 进程（watch_worker_instance.py）
```

---

## 9. 证据

- `workflow-results/incident-20261103-2310/snapshot-01.txt`（重启后 23:11 基线）
- `workflow-results/incident-20261103-2310/snapshot-02-2plus4.txt`（2+4 拓扑、web 337MB/峰值 367MB）
- `workflow-results/incident-20261103-2310/snapshot-03-final.txt`（420M 调整后：high 停止增长、PSI 回落）
- `workflow-results/incident-20261103-2310/watch-status-2plus4.txt`（6 个 online）
- `workflow-results/incident-20261103-2310/memory-events.txt`、`pc-workers.txt`
- 服务器侧：`journalctl -b -1`（22:53–22:58）、`/opt/ygobot/data/logs/health.log`（22:54:48 SSLEOFError）、`/etc/ygobot/notify.env`（600，只有 SMTP）
- 代码：`tools/healthcheck.py` 的 `resources_main()` / `update_alerts()`（阈值 150MB、hold 120s、max_gap 90s）
