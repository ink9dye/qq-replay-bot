# 观战与网页更新边界（2026-11-05）

生产 collector 通过 systemd 的 collector-web-boundary.conf 设置 YGO_STATISTICS_REMOTE_ONLY=1。这是生产部署选项；未设置时保持原有本地单进程用法。

| 业务 | 执行服务 | 后续正常更新重启范围 |
|---|---|---|
| 房间发现、等待/派发、claim/report/heartbeat、录像/旁证上传与入库 | ygo-collector（8791接口，8789兼容入口） | 改这些才重启collector |
| 统计后台、公开统计链接查询、录像分享页/构筑/分析页面与下载 | ygo-web（8788） | 网页Python模块重启web；静态文件通常下次请求即读取 |
| QQ消息接收、命令、回复、分享链接生成 | ygo-qq | QQ相关代码重启qq |
| 8787公网入口与路径转发 | nginx | 改转发时nginx检验后reload |

排查前百覆盖时，网页名册的 `current_players` 计上榜人数，`covered_players` 计有观测的人数。可先从同一份 `data/cache/roster.json` 的 `people` 找到 `observed=false` 的玩家，再对照保留中的录像双方名单和玩家统计视角。追查具体对局时，用官方竞技战绩的开局时间定位 collector 房间日志。「已看到开局」表示发现房间，「到达进入时间，开始观战」写在远程派发之前。成功派发、实际收到录像各有独立记录。[2026-12-03 实例](../core/CURRENT_STATE.md)

远程派发从上次成功派单计时。服务器按顺序检查候选房间，逐房间重新抽取派单间隔的随机增量，条件未满足就继续检查下一间。因此同一轮里先检查的房间也可能被后面的房间先拿到名额。追查时用成功派单的毫秒时间和当时的 `interval`、`jitter` 判断，日志未记录每次随机取值。

collector 的 statistics_gateway 只签本机会话、转发请求，不实例化统计后台。公开统计链接继续在collector做轻量权限检查后转发；公开录像链接在web用只读Store核权限并渲染。web不可用返回503，不回退到collector计算，不转移或取消观战任务。入口、链接格式、过期/撤销规则、冻结的卡图/缓存/命名/构筑算法不变。网页解析请求仍可能更新既有分析缓存，不作“全业务只读”的承诺；Store连接只读且不迁移。

这是进程职责分离，并非整机资源隔离：仍共享SQLite、磁盘、CPU/内存；更新共同被观战入库使用的底层模块、数据库结构、gateway或任务/上传接口，仍可能需要collector重启。部署前依据实际调用关系选择服务，不再以“任何统计文件变化”默认三服务重启。

第一次切换需collector和web各加载一次。以后验收web更新：记录collector PID与启动时间、watch-api/status；仅重启web；核collector PID和启动时间不变、watch-api仍响应，再核网页恢复。web短暂停止时不制造真实任务或上传测试录像污染业务库。生产验收记录维护在PROJECT_HANDOFF.md所指证据路径。

设备页“等待认领”按用户口径等于QQ“等待观战”：取data/capture-status.json的waiting_rooms，采用同样90秒有效期。任务板pending另留为task_board_pending，不混用。采样缺失/过期显示“—”；页面最多5秒快照缓存和自动刷新间隔意味着两次非同时查询可以略有时间差。

回滚：还原本次运行文件，删除或还原本次新增drop-in，daemon-reload后重启collector/web；不要卸载客户端或改配置/业务库。部署清单和真实字节备份以生产记录为准。

## QQ观战设备录像计数与共用资格（2026-11-30）

`观战设备` 保留设备容量、正在/等待观战、最近9小局及来源，增加“已存录像”和“其中前200内战”两行。小局按录像digest去重；仅当前28天保留范围，不是累计录制量、整场match数或玩家视角数。总数复用 `game_counts.GameCounter.query()`；同一局保存两份或有两个玩家视角仍只计一次。

内战使用同一计数器的 `query(limit=200, internal=True, snapshot_only=True)`，直接读取 `eligible_snapshot.report_basis` 的200/200共同底座并按digest汇总。QQ在 `BotService` 初始化时与网页读取同一 `statistics.quality_filter.enabled` 配置，通过原 `statistics_quality.enable` 启用同一质量规则；没有设备命令专用的质量开关、读取豁免或平行预存。原常规 `统计对局` 取数入口继续保留。

资格要求双方当前已核验名次均为1–200；保留历史录像及当时构筑，不按最新构筑裁剪。预存读取继续校验成员版本、年龄、名册、质量、修订和排除。计数器沿用有界30秒进程缓存，预存模式命中缓存前还核对当前成员版本与最大年龄。显示总数核验时间和内战预存时间；刷新后尚未进入底座的新录像不伪装成已计入。缺失、过期或不兼容时内战行显示暂不可用，其余设备信息继续返回，不在该命令内重建资格或联网逐人核验；后台沿用原timer。

总数已加载的修正沿用原SQL去重/时间条件，仅为 `replays` 指定 `NOT INDEXED` 顺序扫描，避免SQLite为了GROUP BY走digest索引、在冷页上逐行随机取表数据而超出3秒预算；不新建索引/表/磁盘缓存，不延长请求预算。预存模式不显示今日数，因此跳过原today整表扫描并返回today=None；常规统计对局仍计算今日数，原参数和统计规则不变。API、录像命名、录制/上传、NapCat及调度不随本改动修改。

验证覆盖计数去重与保留期、设备原信息、失败降级、成员变化与年龄失效、原普通计数路径、QQ/网页同配置同预存，以及顺序扫描路径、预存模式禁止无用replays扫描。已有通过结果不重复运行；部署加载、失败入口补验与证据边界见 [CURRENT_STATE](../core/CURRENT_STATE.md) 所列本轮产物。

回滚：恢复本轮首份 `qq-device-counts-20261130-212927` 备份中的 `bot/watch_devices.py`/`bot/game_counts.py`，以及 `qq-device-counts-20261130-213502` 中的 `bot/service.py`，设置属主ygo:ygo并在获准后仅重启QQ；不回滚数据、快照或其他服务。仅撤回设备展示时可保留QQ/网页质量统一的初始化改动。
