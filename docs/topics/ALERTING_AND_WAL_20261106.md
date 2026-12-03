# 告警重构与 WAL 治理（2026-11-06）

本轮把 08:18 的「可用 620MB / PSI 49.29%」误报改成“只报需要动作或已经出事”，同时处理当天暴露的 WAL 膨胀与 collector 崩溃。改动只涉及本机探活脚本和 `bot/` 两个模块；安卓端未改动。

## A. 告警重构（原 O6）

原则：有自动兜底且兜底正常的不弹窗；只弹需要人介入或已产生后果的事件；消息必须带动作与证据。

| 类别 | 判据 | 行为 |
|---|---|---|
| 保留 | 8787 + SSH banner + 对照站连续 3 次失败 / 恢复 | 邮件+弹窗 |
| 降级 | PSI `avg300 >= 40%` **且**（健康耗时 >2s 或非 200） | 才弹窗；00–08 点只发邮件 |
| 新增 | 内核 `oom_kill` 计数增加 | 弹窗，带前后计数与 `dmesg` 建议 |
| 新增 | `ygo-web/ygo-collector/ygo-qq` NRestarts 增加 | 弹窗，带服务名、最后异常行 |
| 新增 | 三服务 journal 在最近 16 分钟出现新的 Traceback | 弹窗，带异常行 |
| 新增 | WAL > 2GB 或 `/opt` 可用 < 8GB | 弹窗，带增长速率与耗尽时间估算 |
| 新增 | 每天 09:00 资源摘要（available/swap/PSI/WAL/DB/重启次数） | 只发邮件 |

- 同类冷却：PSI/WAL/磁盘 60 分钟，OOM/重启/Traceback 30 分钟；恢复通知照旧。
- 脚本：`tools/server_health_watch.ps1`（本机计划任务 `YgoServerHealthWatch` 每 2 分钟运行，内存/资源探针每 10 分钟一次，一次 SSH 取全部判据）。
- 状态文件：`data/health-watch/state.json`（旧字段自动兼容，缺失按“未知”处理，不会在升级瞬间误报）。

实测（2026-11-06 09:46）：`available=983MB swapfree=1818MB psi10=0.02 psi300=4.39 oom=0 restarts=(0,0,0) wal=6MB disk=23.1GB trace=2`，判据全部未越线，仅发每日摘要。

## B. WAL 治理与 collector 写锁崩溃

### 事故
- 09:38 `bot.sqlite3-wal` 涨到 **10.57GB**（08:20 为 6.7GB，≈3GB/h），系统盘可用降到 14GB；`bot.sqlite3` 850MB。
- 同一时段 `ygo-collector` 因 `sqlite3.OperationalError: database is locked` 两次退出（05:36:08、05:58:22，09:41–09:43 又两次），systemd 自动拉起，当时在录对局可能中断。
- 崩溃点固定在 `bot/top100.py: replace() → DELETE FROM stat_current_top100`；`service.py top100_loop` 只捕获 `OSError/ValueError/TypeError`，`sqlite3.Error` 直接打死进程。

### 处置
1. 备份：`sqlite3 .backup /opt/ygobot/data/backup/pre-wal-20261106.sqlite3`（811MB，含 WAL 内容，188s）。
2. 截断：`PRAGMA wal_checkpoint(TRUNCATE)` 首轮 `busy=1`（有长读事务）；先 `PASSIVE` 完成全部帧（`0|262881|262881`），重试即 `0|0|0`，**WAL 10.57GB → 0**，磁盘回到 24GB 可用。
3. 代码（已部署到 `/opt/ygobot`）：
   - `bot/store.py`：写连接 `busy_timeout 5000 → 30000`；新增 `journal_size_limit=134217728`，checkpoint 重置时把 WAL 截到 128MB。
   - `bot/service.py`：`top100_loop` 增加兜底 `except Exception`，记录“已跳过本轮，下轮重试”并在失败表登记 `runtime_error`，不再因单次写锁/磁盘异常退出整个 collector。

### 第二次膨胀与稳态确认（09:52）
截断后 WAL 在 5 分钟内又涨到 **1.98GB**（约 6MB/s），`PASSIVE` 只能推进到第 1381 帧——有连接从 09:47 起钉住旧快照，checkpoint 无法 reset。停 `ygo-collector` + `ygo-web` 后 `wal_checkpoint(TRUNCATE)` 一次成功（`0|0|0`），重启两服务，WAL 追到 `journal_size_limit` 后**稳定在 128MB 整**。

写入来源尚未定位：重启后 collector 的 `/proc/<pid>/io` 写入约 **10MB/s**，但 `bot.sqlite3` 大小不变、行数不变（`stat_card_facts` 1,057,320）——不是数据增长，而是同一批页被反复重写。已排除 `stat_card_facts` 整表重写：该表按 `(digest,player)` UPSERT 增量更新（`statistics_facts.py` 的 `ON CONFLICT ... DO UPDATE`）。候选是报表缓存 BLOB（`entries.payload`）或周期性刷新循环，待测量。这属 I/O 与 SSD 磨损问题，但十几 MB/s 的写入叠上长读事务就足以把 WAL 推到 GB 级——所以告警阈值从 8GB 下调到 2GB（正常稳态 128MB）。

### 部署证据
- 备份原文件：`/opt/ygobot/data/config-backups/wal-fix-20261106-1793929468/`（store.py `6332009f…`、service.py `ad1de920…`）。
- 新文件摘要：store.py `f7bed1dab2f926c8…`、service.py `d5e346bd13ff104a…`（与仓库一致）。
- 重启：`ygo-collector` 09:44:28，`NRestarts=0`，8787 health 200；`官方当前前100已刷新：09:44:29，版本7527`。
- `ygo-web` 未加载新代码（只读连接不受影响），本轮重启过一次（09:43:26）。

### 回滚
```bash
cp /opt/ygobot/data/config-backups/wal-fix-20261106-1793929468/store.py /opt/ygobot/bot/store.py
cp /opt/ygobot/data/config-backups/wal-fix-20261106-1793929468/service.py /opt/ygobot/bot/service.py
systemctl restart ygo-collector
```
WAL 截断不可逆但无数据损失（已 checkpoint 进主库，且有 811MB `.backup` 快照）；不要回滚/删除主库 WAL。

### 未解决
- WAL 为什么会涨到 10GB 的根因（长时间持有读事务的查询/连接）未定位；`journal_size_limit` 只限制重置后的文件大小，若有进程长期钉住快照，WAL 仍会增长。
- 现由探活脚本的 `WAL > 2GB` 判据兜底；`/etc/cron.d/ygobot` 04:15 备份脚本本就会尝试 `wal_checkpoint(TRUNCATE)`，但历史上一直静默失败。
- 其他后台循环若遇到 `sqlite3.Error` 仍可能退出进程，本轮只修了已复现的 top100 路径。

## C. 本机弹窗通道修复（800A0409）

### 现象
- `%TEMP%\ygo-alert-<pid>.vbs` 弹「行 1 / 字符 46 / 未结束的字符串常量」，错误码 `800A0409`，告警内容从不显示。
- 邮件一路正常（`Send-Alert` 先发信、后弹窗），等于“嘴在、眼睛瞎了”：10:28 的 Traceback 告警、前一夜 4 次「内存持续偏低」都只到了邮箱。

### 根因
`Show-AlertPopup` 把含 CRLF 的多行正文整体塞进一个 `"..."`。VBScript 字符串不能跨行，编译器在第一处换行就判“未结束”，`MsgBox` 一行都没执行。

### 修法
只改 `tools/server_health_watch.ps1` 的 `Show-AlertPopup` 一个函数：

- 逐行转字面量，用 `& vbCrLf &` 拼接：`MsgBox "行1" & vbCrLf & "行2", 64, "标题"`。
- 双引号仍替换成单引号；正文截断到 900 字（MsgBox 显示能力有限）。
- 剔除末尾空行；每次告警顺手删除 2 天前的 `ygo-alert-*.vbs`。
- toast 仍是首选通道，但本机 WinRT 不可用（`找不到类型 Windows.Data.Xml.Dom.XmlDocument`），实际全部走 VBS 兜底——所以这条链路必须可靠。

### 验证方法（不用真发告警）
1. 用 `Parser::ParseFile` + `Find(FunctionDefinitionAst)` 从脚本里单独取出 `Show-AlertPopup` 调用，避免执行整个探针。
2. 把生成的 `.vbs` 首行 `MsgBox ` 换成 `WScript.Echo `，再用 `cscript //nologo` 执行：`exit=0` 说明 VBScript 引擎接受这段表达式，`Echo` 输出就是最终文案。
3. 用例要覆盖：多行含 `"` 与 `%`、超长 1200 字、空正文、结尾多余空行。

### 编码约束（本轮踩过）
- `tools/server_health_watch.ps1` 必须保留 **UTF-8 BOM**。5.1 的 `powershell -File` 对无 BOM 文件按 ANSI(GBK) 解析，中文变乱码并直接语法报错，任务静默不执行。
- 改完必须复查首字节是 `EF BB BF`。
- 生成的 `.vbs` 用 `Set-Content -Encoding Default`（本机 =GBK），与 WSH 的 ANSI 读取一致；不要写成 UTF-8。

### 排错速查

| 报错 | 含义 | 处理 |
|---|---|---|
| `800A0409 未结束的字符串常量` | 字符串里有裸换行或未转义引号 | 按上面的逐行拼接写 |
| 弹窗不出现、日志也没有 `popup failed` | `wscript` 未启动或路径被拦 | 查 `%TEMP%` 是否生成了 `.vbs` |
| 日志只有 `toast failed` | 正常，已退 VBS 兜底 | 不用处理 |
| 中文变乱码 / 任务直接不跑 | ps1 丢了 BOM | 补回 `EF BB BF` |

## D. 2026-11-08 告警降噪 v2（可读化、去抖、单日报）

### 现象

- 11-08 一天：服务器 `data/logs/health.log` 有 **160 条 alert + 160 条 recovered**（内存 142 对、8787 health 18 对）；本机另有 **9 条 traceback** 告警。合计约 **329 封告警邮件**，平均 4 分钟一封，且几乎每封后面都跟一封“已恢复”。
- 用户反馈：太多太密、看不懂、不知道要做什么；警报恢复得很快，等于没有信息量。

### 根因

1. **内存阈值 300MB + hold 60s**：这台 2C2G 常驻 180–300MB，“低于 300MB”是常态而不是故障；恢复又没有滞回，30–60 秒就发“已恢复”，于是 alert/recover 成对循环。
2. **8787 /health 单次失败即报**（无 hold），1 分钟内自愈也发一对邮件。
3. **本机探活把 `BrokenPipeError` 当异常**：客户端提前断开是正常现象；16 分钟窗口内“有新增”就报、30 分钟冷却 → 每天 6–12 封。
4. **正文没有信息**：只有一句现象 + 主机名，没有影响/动作；两套系统各自发日报，主题都叫「异常」。

### v2 规则

| 事件 | 判据 | 级别 | 通道 | 恢复通知 |
|---|---|---|---|---|
| 服务器不可达 | 本机探活连续 3 次失败（约 6 分钟） | P1 | 弹窗+邮件 | 连续 2 次正常后 1 封 |
| 服务未运行且自动重启失败 | 立即 | P1 | 邮件 | 5 分钟稳定后 1 封 |
| QQ 未登录 / 接口断 | 持续 2–3 分钟 | P1 | 邮件 | 5 分钟稳定后 1 封 |
| QQ 假在线 | 10:00–24:00 连续 4 小时无群消息 | P1 | 邮件 | 5 分钟稳定后 1 封 |
| 采集心跳停 | `watch-metrics` 15 分钟未更新 | P1 | 邮件 | 5 分钟稳定后 1 封 |
| WAL > 2GB / 盘可用 < 8GB / 盘 > 85% | 越线即报 | P1 | 弹窗+邮件 | 不发（日报体现） |
| OOM kill | 内核计数增加 | P1 | 弹窗+邮件 | 不发（日报体现） |
| 内存低 | available < 80MB 持续 5 分钟 | P2 | 仅邮件 | 不发（日报体现） |
| 8787 /health 非 200 | 持续 10 分钟 | P1 | 仅邮件 | 5 分钟稳定后 1 封 |
| 服务异常重启 | NRestarts 增加 | P2 | 仅邮件 | 不发（已自动拉起） |
| 非良性 Traceback | 16 分钟内 ≥3 处（排除 BrokenPipe/连接重置） | P2 | 仅邮件 | 不发 |

### 去抖参数

- 服务器 heartbeat：端口 180s、health 600s、QQ 120–180s、unit 失败立即；恢复要稳定 **300s**；同一事件 **6 小时**内不重复；P2 不发恢复。
- 服务器 resources：内存 **<80MB 持续 300s**，恢复 600s；磁盘 >85% 立即；采样间隔中断 >300s 不算连续故障。
- 本机：不可达连续 3 次；Traceback 只算非良性且 16 分钟内 ≥3 处；OOM/WAL/磁盘越线立即；重复冷却 6 小时。
- 夜间 **23:00–08:00 只发 P1**；P2 与恢复留到日报。

### 文案约束

- 主题前缀只有四种：`[需处理]`、`[留意]`、`[已恢复]`、`[YGO 日报]`。
- 正文四段：**发生了什么 / 影响 / 需要你做什么 / 不处理会怎样**；必要时加【证据】。
- 动作要能直接照做（命令、控制台路径）；不贴整段原始日志。
- 正常日报的主题就是「一切正常，今天不需要你操作」。

### 日报

- 每天 **09:00 一封**，由服务器端 `healthcheck.py` 发；本机脚本不再发日报（避免同一件事两封）。
- 结论先行：24h 告警/自愈次数 → 当前内存/磁盘/WAL/重启 → 仍需注意的事项。
- 事件流水落 `data/logs/alert-events.jsonl`，可追溯每次 alert/recovered/夜间静默。

### 预期量

- 正常：**1 封/天**（日报）。
- 真异常：每件事 1 封【需处理】+ 恢复后 1 封【已恢复】；P2 只有 1 封【留意】。
- 11-09 起用 `health.log` 与 `alert-events.jsonl` 复核；若仍 >3 封/天，继续收紧。

### 文件与部署（2026-11-08 21:52）

- `tools/healthcheck.py`（服务器，root:root 644，sha256 `be741533…`）；备份 `/opt/ygobot/data/config-backups/alerting-20261108/healthcheck.py.bak`。
- `tools/server_health_watch.ps1`（本机，**必须保留 UTF-8 BOM**）；计划任务 `YgoServerHealthWatch` 直接跑这个文件，无需重注册。
- `/etc/ygobot/notify.env`：`HEALTH_MIN_AVAILABLE_MB=80`、`HEALTH_RESOURCE_HOLD_SECONDS=300`、`HEALTH_REPEAT_SECONDS=21600`、`HEALTH_MAX_DISK_PERCENT=85`；备份同目录 `notify.env.bak`。
- **不需要重启任何服务**：两个 systemd timer 下一次运行即生效；已手动 `systemctl start` 验证 `Result=success`。
- 回滚：把备份覆盖回 `/opt/ygobot/tools/healthcheck.py`，`notify.env` 恢复 300/60/1800/80；本机脚本用 `git checkout` 或 `data/config-backups` 备份。
- 验证：`--resources --dry-run` 输出 `hold_seconds=300`；两个 state 文件变为 `_version: 2`；21:47 后无新 alert。

### 取舍与风险

- 内存阈值从 300MB 降到 80MB：300MB 在这台机是常态，继续按它报只会淹没真正的问题。整机卡死由**外部**探活兜底（3 次失败 = 6 分钟），这也正是 11-03 事故里最可靠的信号。
- 代价：内存从 300MB 掉到 80MB 的过程没有单独告警；若发生 OOM 或卡死，会由 OOM 计数/外部探活补上。
- 8787 health 要持续 10 分钟才报；短于 10 分钟的自愈只进日报（历史观测都在 1 分钟内恢复）。

## E. 2026-11-10：WAL 涨到 4.4GB 的定位，以及「守卫 + 停滞告警」

### 现象

11-09 16:48 回到 128MB 之后，WAL 再没回落过：11-10 08:50、14:58 各报一次「WAL 过大」，15:28 达 **4.2GB**、盘只剩 14.0GB（约 2 天见底）。

### 定位（全程只读，未 checkpoint、未重启）

- `-shm` 头：`mxFrame` 15:35→15:39 从 1,111,460 涨到 1,117,679，而 `nBackfill` **恒定 1,092,825**，且 `aReadMark[1]` 与它完全相等 → checkpoint 每轮只推进到那个读事务的位置就停。
- 4.4GB 里真正没写回主库的只有 24,854 帧 ≈ **98MB**，其余全是文件高水位：帧早写回主库了，但 `nBackfill != mxFrame` 就不能 reset，只能往后追加。
- `-shm` 读锁：`ygo-web` 两把（其中字节 124 只有它持有、跨 6 次采样不放）、`ygo-qq`/`ygo-collector` 各一把，`side-inference` 只在 5 分钟批次内持有。锁字节语义用 `/tmp` 上的 sqlite 3.45.1 对照实验校准（`shm_lock_probe.py`），不碰生产库。

### 处置

15:42:17 只重启 `ygo-web`（1275131→1455882）：15:42:39 `nBackfill` 追平，15:42:54 **WAL 4,398MB→128MB**、盘回到 19GB；**全程没有用手动 TRUNCATE**。collector/QQ 未动，当时 `active_observations=0`。

### 机制结论

- `wal_autocheckpoint=1000` 与 `journal_size_limit=128MB` 一直是好的；但 `journal_size_limit` 只在 **reset 那一刻**截断，而 reset 需要"没有读事务钉住快照"。被挡住时整条链路静默地不缩。
- 所以 `wal_checkpoint(TRUNCATE)` 在服务常开时经常 `busy=1`；04:15 备份里那句 `|| true` 把失败藏了整整一天。
- 口径限定：**22.5 小时没有一次 reset** 解释不了于单次 25 分钟的读事务，只能说明"反复钉住"或"每个 checkpoint 时刻都有读者"，要等观测数据再归因。

### 改动（2026-11-10 16:07 部署，均不重启服务）

| 文件 | 归属 | 改动 |
|---|---|---|
| `tools/wal_guard.py`（新增） | ygo:ygo 755 | 仅当无在录且 WAL >256MB 时，在 10 分钟窗口内反复抢 `wal_checkpoint(TRUNCATE)`（`busy_timeout=3s`、间隔 20s）；结果写 `data/logs/wal-guard.jsonl`；退出码 0=成功/跳过，1=一直 busy |
| `tools/backup.sh` | ygo:ygo 755 | 备份后的收尾改为调用 `wal_guard.py`；抢不到时在 `backup.log` 留一行，不再 `|| true` |
| `tools/healthcheck.py` | root:root 644 | `--resources`（每 30 秒）多读一次 `-shm`：新增 `wal_stall` 判据——WAL >512MB 且连续 6 小时没回落 → **P2 邮件**（夜间静默、随日报），正文带"尚未写回主库 X MB"以区分「被读事务钉住」和「checkpoint 没跑」；日报的 WAL 行也带上未写回量 |

### 本机探活口径同步（2026-11-10 16:30）

原 `tools/server_health_watch.ps1` 的 WAL 告警写的是「需要压缩」，容易让人以为要去 gzip 某个文件；正文动作也只有「手动 TRUNCATE，busy 就重启 web」。一并改掉：

- 标题/弹窗：`【需处理】数据库 WAL 过大，需要回收（不是压缩）`；正文第一句直接说明「SQLite 要等没有读事务钉住快照时才会自动 reset」，全文不再出现「压缩」这一动作。
- 动作顺序改为最轻的在前：① 先看 `data/logs/wal-guard.jsonl` 昨晚是 ok 还是 busy；② 无在录时**只** `systemctl restart ygo-web`（37 秒自动缩回、collector 不用停）；③ 仍不缩才停 collector+web 手动 `TRUNCATE`，并写明不要删 `-wal`、不要 `VACUUM`。
- 探针多取一行 `-shm` 头（offset 14 页大小 / 16 `mxFrame` / 96 `nBackfill`，`od` 只读 4 字节，无锁）：告警「证据」段增加**未写回主库 X MB**，`watch.log` 每 10 分钟的 probe 行追加 `walgap=`——周末可直接看这条曲线区分「读者钉住」还是「checkpoint 没跑」。
- 约束：文件必须保留 **UTF-8 BOM**（5.1 `-File` 无 BOM 会按 GBK 解析、中文乱码且语法报错）。本次用 `utf-8-sig` 读写，首字节仍是 `EF BB BF`。

验证：`[Parser]::ParseFile` 0 错误（`5.1.26100`）；`-DryRun` 在临时 `-DataDir` 下实跑（不写正式 state）→ `probe ... wal=128MB ... walgap=256KB`、退出码 0；正式 `watch.log` 的 16:30 定时 probe 已带上 `walgap=7MB`；告警正文另用临时副本（阈值降到 1 字节、清 cooldown）实跑渲染，四段 + 证据段完整，证据为 `WAL 128MB；未写回主库 8MB；DB 1.4GB；盘可用 18.1GB。`。sha256 `9ac2d9c63eadd1af…`（28,899 B）。

### 验证

- `healthcheck.py --resources --dry-run` → `{"issues": [], "observation": "可用内存 350 MB，磁盘使用 49.0%，WAL 128MB（未写回 2MB）", "hold_seconds": 300}`。
- 停滞判据单测（伪造 2GB + 7 小时）：`WAL 连续 7 小时未回落（当前 2.0GB，峰值 2.0GB；尚未写回主库 40MB（典型的长读事务钉住））`，`issue_id → wal_stall`，能进 `update_alerts` 成为 active；文件回落到 128MB 时 `_wal` 自动清除。
- `systemctl start ygo-health-resources.service` / `ygo-health-heartbeat.service` → `Result=success`、`ExecMainStatus=0`；`runuser -u ygo -- python3 tools/wal_guard.py` → `skip:small before=128MB`，`wal-guard.jsonl` 正常写入。
- sha256：`healthcheck.py b45069fe2b05fec8…`、`wal_guard.py 32d2a5832823853b…`、`backup.sh 9a20ebc30a146eb9…`。

### 回滚

```bash
cp -a /opt/ygobot/data/config-backups/wal-guard-20261110/healthcheck.py.bak /opt/ygobot/tools/healthcheck.py
cp -a /opt/ygobot/data/config-backups/wal-guard-20261110/backup.sh.bak /opt/ygobot/tools/backup.sh
rm -f /opt/ygobot/tools/wal_guard.py
```

两者都是 timer / cron 触发，回滚不需要重启任何服务。

### 2026-11-11 复盘：守卫实测「busy」+ 网页 DB 连接数进观察行

**04:15 首次真跑（结论：守卫挡不住 web 读者，只能重启）**

- `data/logs/wal-guard.jsonl` 第 2 行：`{"ts":1794342415,"before_mb":1543.7,"after_mb":1556.8,"result":"busy:1|395118|391377:attempt=27"}`；`data/logs/backup.log` 同步留了 `wal-guard busy ... before=1544MB after=1557MB` 与一行提示。10 分钟窗口内 27 次 `wal_checkpoint(TRUNCATE)` 全部 busy，文件反而又涨 13MB。
- 原因：`TRUNCATE` 要独占，而 `ygo-web` 里存在**没人使用、也没真正关闭的读连接**（`py-spy dump` 两次都是 8 个线程全 idle，`/proc/<pid>/fd` 却挂着 4–11 个 `bot.sqlite3`）；只要有一个持有快照，checkpoint 就停在那一格 `nBackfill` 上。
- `walgap` 锯齿（本机 `data/health-watch/watch.log`）：03:50 111MB → 04:00 16KB → 05:00 78MB → 05:10 3MB → 06:52 169MB → 07:02 588KB → 08:02 83MB——**checkpoint 能追上，但每次追上的瞬间都有读者，reset/truncate 从不发生**，文件只按 `mxFrame` 涨，只有重启 `ygo-web` 才回到 128MB。
- 结论：守卫保留（能证明"不是没跑"、无读者时能真回收），但**不要**改成自动重启 web（会打断录制）；人工顺序仍按上面「本机探活口径同步」那条：先看 `wal-guard.jsonl` → 无在录时**只**重启 `ygo-web`。
- `wal_stall` P2 在 05:55 首次按真实条件触发（quiet、随日报）：`WAL 连续 6 小时 5 分钟未回落（当前 1.7GB…尚未写回主库 74MB（典型的长读事务钉住））`，链路正常。

**新增观察字段：网页 DB 连接数（2026-11-11 08:12 部署，不重启服务）**

- `tools/healthcheck.py` 新增 `read_web_db_fds()`：从 `/sys/fs/cgroup/system.slice/ygo-web.service/cgroup.procs` 取 pid，数 `/proc/<pid>/fd` 里指向 `bot.sqlite3` 的条目（只读、不连库、不起 `systemctl` 子进程）；读不到返回 `None`，不影响原有告警判定。
- `--resources` 观察行追加 `，网页 DB 连接 N 个`（实测：`可用内存 402 MB，磁盘使用 54.4%，WAL 1.9GB（未写回 99MB），网页 DB 连接 5 个`）；日报【当前状态】新增一行 `· 网页 DB 连接：5 个（正常 1–2；持续上涨说明读事务没关，会把 WAL 钉大）`。
- 判读：正常 **1–2**；≥3 且持续上涨 = 泄漏在累积；配合 `walgap` 长期 >50MB 即可确诊「读者钉住」。
- 验证：`py_compile` 通过；`--resources --dry-run` → `has_fd=True`、`fd_tail='5 个'`，与 `ls -l /proc/1515728/fd | grep -c 'bot.sqlite3$'` = 5 一致；日报与旧版逐行比对（数字归一化）**只多这一行**，`subject` 不变；部署后 08:12:33 定时器自然运行 `Result=success / ExecMainStatus=0`、state 正常推进、未产生新通知。
- 版本：`healthcheck.py b45069fe2b05fec8…`（40,727 B）→ **`cc2aa658355b1705…`（42,164 B，root:root 644）**；备份 `data/config-backups/fd-observe-20261111/healthcheck.py.bak`。
- 回滚：`cp -a /opt/ygobot/data/config-backups/fd-observe-20261111/healthcheck.py.bak /opt/ygobot/tools/healthcheck.py`（timer 触发，无需重启任何服务）。

### 未解决（2026-11-11 更新）

22.5 小时无 reset 的原因已定位到「web 僵尸读连接」（见上），但**具体哪条路由/哪段代码**还没定死：只读 fd 探针 11-10 22:48→11-11 01:18 只抓到 1 次泄漏（23:28:53 `db 4→5`），紧邻 `/statistics/api/build` 两次 503 与 `deck-pie.png` 200（都是内网 `Python-urllib`），单样本不足定案。周末按 `PROJECT_HANDOFF` 的 S1 修（close 前 commit/rollback + finalize cursor），验收看日报里的「网页 DB 连接」是否长期 1–2、以及 `walgap` 能否回落。
## 磁盘自动清理

由原服务器 cron 以低 CPU 和 I/O 优先级执行 `/usr/local/sbin/ygobot-disk-cleanup.py --apply`；现行频率见CURRENT_STATE，不带`--apply`只预览。只匹配下表的已知产物；主库、WAL/SHM、原录像和卡图不在删除规则内。

| 位置 | 内容 | 年龄阈值 |
|---|---|---|
| `/tmp/web-ui-matrix-<8 位后缀>/bot.sqlite3` | 矩阵离线验证副本 | 18 小时 |
| `/tmp/ygobot-backup-<6 位后缀>.sqlite3` | 每日备份中间文件 | 48 小时 |
| `/tmp/ygobot-*`（文件或目录） | 一次性验证/暂存产物 | 7 天 |
| `/tmp/pc-<批次名>-output.tar` | 已完整接收、全部结算且原解包证据仍完整的重复运输包 | 24小时；磁盘≥80%时15分钟，文件年龄和结算年龄均须满足 |
| `/tmp/{winrate-test,qqprofile-test,qqdeck-test,qqobs-test}/bot/` | 顶层模块 `.py` / `.py.bak-*` 与 `__pycache__/*.cpython-*.pyc` 旧测试副本 | 7天；逐沙箱每轮最多128份 |
| `bot/*.py.bak-*` | 已有模块的旧代码回滚副本，每模块最新一份始终保留 | 60天；磁盘≥80%时14天；每轮最多128份 |
| `/var/cache/apt/archives/*.deb` | 已下载的软件包归档，不卸载已安装软件 | 7天；每轮最多128份，须取得APT原有POSIX锁 |
| `data/bot-before-*.sqlite3` | 改动前的临时整库快照 | 7 天 |
| `data/cache/*.migrated-*` | 缓存迁移残留 | 7 天 |
| `data/config-backups/<目录>` | 配置/代码回滚备份 | 60 天；磁盘 ≥80% 时 14 天 |
| `data/replay-compat/pc-batches/<已结算批次>/returned/output/*.json` | 无损压缩逐份证据；内容仍保留并可透明读取 | 已完整结算、身份/回执相符、无活跃租约后，沿用正常/压力等待窗口 |
| `data/replay-compat/results/*.json`、`copies/*.yrp`及已结算旧批次材料 | 仅首次覆盖完成后，原件在磁盘及主库索引均不存在时按预算回收 | 额外保护期及轮转见CURRENT_STATE；最新续跑批次、未结算/活跃/未知材料保留 |

- 年龄按 `max(mtime, ctime)` 判定：刚复制进来但 mtime 很旧的文件不会被误删（2026-11-30 沙箱实测）。只处理属主 root/`ygo`、单硬链接、非组或其他人可写的常规文件；目录要求非软链接。删除前用 `fuser` 确认无进程打开，删除前再 `lstat` 一次防并发替换。
- 经 `systemd-cat` 写入 journal（`journalctl -t ygobot-disk-cleanup --no-pager`）；原规则只打印删除和错误，回传包另记保留/退让理由，便于区分无可删文件、证据不完整与资源忙。journald 自身已限 `SystemMaxUse=200M`，不再另做日志清理。
- 回传包规则复用现有P2公平调度、`batch.lock`、前台和资源守卫，每轮最多20秒/16包。核对 `returned/verified.json` 与 `progress.pc_imported` 的身份和包摘要、完整接收/结算位图、原包dev/inode/size/mtime及全部索引解包文件的存在、类型、属主和大小；删除前再查活跃租约与占用。缺少新版回执、未结算、仍在使用或证据变化时保留，并写明原因；资源忙则退让。没有整库哈希、原生重放或重新计算统计。
- **批次目录不是垃圾目录**：逐份验证证据在仍被原录像使用、首次覆盖未完成、未结算或有活跃租约时保留；完整旧批次允许无损压缩，不改变证据内容。首次覆盖完成且原件在磁盘与现有主库索引都不存在后，才按保护期/预算回收已到期材料。原目录或主库不可读、改名/身份不明均保留；原片、仍有效的正式副本、未结算批次和运行环境不由此清空。具体边界见[录像材料生命周期](REPLAY_LIBRARY_20261106.md#有界内存与材料生命周期2026-12-03)。
- 旧测试代码只限表中四个已识别沙箱，源码/标准CPython字节码副本逐文件处理，根目录/报告/JSON/录像/其他缓存/未知目录均保留。检查 `/proc` 的cwd、参数和环境对沙箱的引用（不输出或保存其内容），无法确认或预算不足即保留，再逐文件按原年龄/属主/权限/硬链接/占用规则删除。与回传包、模块备份、APT下载包共用同一次P2槽、守卫和20秒执行预算；公平等待批锁另计，原最长等待不变。不新增定时器，不调整业务缓存或卡图库的保留政策。
- 模块备份只处理当前同名 `.py` 仍存在的常规文件，按可信备份的最新mtime/ctime排序，最新一份不受年龄或磁盘压力影响；其余沿用配置备份的既定年龄。APT只处理根目录旧 `.deb`，用原有 `archives/lock` 的 `fcntl.lockf(LOCK_EX|LOCK_NB)` 与包管理器互斥，锁忙即保留；不创建/删除锁，不触碰已安装软件、索引、配置或 `partial/`。
- 容器层按Docker自身的容器/镜像引用和空间账目判断，不直接删 `/var/lib/containerd` 或快照文件。当前归属与是否可回收只见CURRENT_STATE；没有闲置对象时不执行无意义的prune，QQ观察期内不重启/升级NapCat，不动其登录数据。
- 手工预览：`sudo /usr/bin/python3 /usr/local/sbin/ygobot-disk-cleanup.py`。沙箱测试可用 `YGOBOT_DATA_DIR`、`YGOBOT_TMP_DIR` 指向临时目录。
- 验证（2026-11-30）：服务器 `py_compile`；`/tmp` 沙箱 + 平移时钟夹具覆盖过期、未过期、ctime 保护、目录递归、幂等，结果 6 删 4 留，第二次运行静默；安装后 `--apply` 删除 8 天前的 `/tmp/ygobot-sync-20261122-215501`，cron 包装运行 `rc=0`，未重启任何服务，8787/8788 均 200。
- 验证（2026-12-02）：`python3 -m py_compile tools/cleanup_disk.py tools/test_cleanup_disk.py`；`python3 tools/test_cleanup_disk.py`，12项覆盖实际删除/预览/幂等、租约、未结算、身份/包变化、缺失证据、软链接、正常/压力保留期、前台/占用、旧回执/预算及普通暂存文件。一次生产实际执行和入口结果见本轮证据（本地 `workflow-results/disk-cleanup-20261202/deployment.json`），不重跑旧业务测试。
- 同日追加仅运行 `python3 tools/test_cleanup_disk.py OldTestCodeCleanupTests` 的4项新增用例及变更语法，覆盖已知旧源码的分批推进/报告保留、新文件/进程/前台/预算保护、软链接及实际进程引用读取；原12项直接复用。安装后一次入口的真实回收或退让见补充证据（本地 `workflow-results/disk-cleanup-20261202/extra-deployment.json`），不以补充发布追加健康或旧测试。
- 同日按维护者“小冗余也清”指示补旧字节码、非最新模块备份和APT归档，运行5项新用例及仅受分批上限影响的1项旧用例。首次APT删除用例默认WSL uid1000不符合root缓存场景，生产代码正确保留；改为root夹具，仅补该失败项和加强后的实际跨进程POSIX锁用例，其余通过结果复用。原12+4组未重跑，语法仅检查实际变化文件。见首轮定向输出（本地 `workflow-results/disk-cleanup-20261202/small-tests.txt`）、root场景补验（本地 `workflow-results/disk-cleanup-20261202/small-tests-root.txt`）及本次安装执行（本地 `workflow-results/disk-cleanup-20261202/small-deployment.json`）。
- 本轮安装入口遇资源忙后，由有绝对截止的一次性程序按原资源守卫等待，仅在资源允许时申请原P2槽；取得窗口后完成一批即退出，其余交原cron。实际逐文件删除及分类见回执（本地 `workflow-results/disk-cleanup-20261202/small-cleanup-result.json`），未为取得结果放宽负载/前台保护，也没有手动重跑旧测试或健康检查。
- 2026-12-03的材料维护复用该P2执行段，压缩与到期回收共用预算；为避免某类长期无机会，按时段安排先后顺序。已完成压缩的批次跳过重复头部校验，已取得的结算证明在同一锁内复用。实际吞吐与周期调整只见CURRENT_STATE；不放宽前台/内存/I/O守卫，不借维护频率变化重跑业务测试。
- 当前安装版本、空间及生产备份路径只见 [CURRENT_STATE](../core/CURRENT_STATE.md)。回滚前diff线上最新与本轮发布版，只恢复本轮备份脚本为 `/usr/local/sbin/ygobot-disk-cleanup.py`（`root:root 644`）；cron未改，无需 `daemon-reload` 或业务重启。已删除的冗余运输包不会随脚本回滚恢复，解包证据和业务成品保持；彻底停用可移除 `/etc/cron.d/ygobot-disk-cleanup`。
- 边界：本任务只回收“可再生成/已过期”的产物，不解决主库、录像和每日 gz 备份的增长；那部分要靠保留期或扩盘，不能靠清理脚本。
- **备份失败与峰值空间防护（2026-12-03）**：本地`deploy/backup.sh`对应线上`tools/backup.sh`，保留原04:15 cron、压缩方式、`-mtime +3`和WAL守卫。开始前按主库文件体积、近期压缩备份体积（至少主库的四分之一，再留20%压缩估量余量）与既有2GiB服务红线检查空间；不足退出75并记录skip，不生成整库副本。EXIT/INT/TERM回收本轮SQLite/压缩临时件，压缩成功才在备份目录内原子发布，失败不覆盖同日既有成品。该预检是业务保护，不代表已完成当天备份；磁盘余量恢复至预算之前，新备份仍待恢复。SIGKILL/断电不执行shell trap，残件仍交既有已知临时件规则，不改变其48小时年龄阈值。
- 该变更一次`bash -n`及三个隔离用例覆盖成功成品、压缩失败保留旧成品/无残留、空间不足无临时件；不跑真实整库备份或全库校验。证据见备份生命周期验证（本地 `workflow-results/resource-incident-20261203/backup-validation.json`），一次安装后的实际预算入口见部署（本地 `workflow-results/resource-incident-20261203/backup-deployment.json`）。生产LF版本/备份回滚位置只见CURRENT_STATE；回滚先diff最新，仅恢复该shell脚本并保留ygo:ygo/0755，无需业务重启，不重建已清理失败件。
- **录像保留不等于总容量封顶**：原录像按既有每日到期清理；PC修复批次、逐份证据、正式副本、运行环境和整库备份不因有新录像就一对一删除。现有PC证据保留边界保持；是否随源录像到期回收仍须独立明确。磁盘写满还会使SQLite删除报错，不能指望满盘后原到期任务必然自行释放空间。异常清理只针对确认失败、无人使用的具体中间件，不把整批目录当垃圾删除。
- 容量基线（2026-11-30 实测）：主库 53,353 场 / 27.5 天、4.14G、`freelist 0`；首个到期点 **12-01 21:16**，但 2026-11-30 起保留期改为每日 03:50 批量删除，实际首批在 **12-02 03:50**，此后每天 03:50 约删 2,000 场，库文件停在峰值约 4.2G（SQLite 不缩体积，空页复用），录像约 2.4G。此前 2.2G→4.1G 的增长是 11-17 把保留期 14→28 天后的“填窗”，不是稳态增长，不能用它外推。见[每日批量清理](RETENTION_SWEEP_20261130.md)。
