# 架构说明（2026-11-02 云端版）

> 2026-12-12 [前台优先与 28 天增量调度设计](../topics/PRECOMPUTE_SCHEDULING_20261130.md)包含读写边界、更新范围、磁盘分配和验收条件。实施状态以 CURRENT_STATE 为准。

> 2026-11-05执行分离已上线：collector的统计与公开录像页面经轻量gateway进入ygo-web，web不可用503；不再在collector运行统计portal或回退渲染。任务板/上传接口仍在collector，QQ独立；数据库与机器资源仍共享。见[SERVICE_BOUNDARIES_20261105.md](../topics/SERVICE_BOUNDARIES_20261105.md)。

## 总览

2026-11-04新增小世界工具：公开请求沿既有分享代理进入web，服务端仅只读公开CDB参数，YDK解析及推荐在浏览器执行，不查询统计事实库。模块、路由及角色加载边界见 [SMALL_WORLD.md](../topics/SMALL_WORLD.md)。

**当前拓扑/缓存/定时器以 [`CURRENT_STATE.md`](CURRENT_STATE.md) 为准**；本文只保留长期架构与端口，不重复写会过期的状态。

```
萌卡房间推送 (wss://tiramisu.moecube.com:8923)
        │
        ▼
ygo-collector ── watch 线程 ── 进入对局、保存 .yrp、写 stat_* 表
        │
        └── share 线程 ── 0.0.0.0:443（nginx HTTPS 前置）→ 127.0.0.1:8789 ── /stats/<token>/... 公开统计
                                                    │
ygo-web ── 127.0.0.1:8788 ── StatisticsPortal ◄─────┘（collector 代理转发）
        │
ygo-qq ── OneBot WS 127.0.0.1:3001 ── Docker: napcat ── QQ
```

- collector 与 web 共用同一个 `data/bot.sqlite3`（WAL）。
- 公开页由 collector 校验 token 后，通过 `statistics_proxy` 以本机 owner cookie **反向代理到 8788**；统计查询在 ygo-web 进程执行，避免与录制抢 GIL。8788 只监听回环。
- 代理转发前必须对 path 做百分号编码（`quote(..., safe='/?&=%:')`），否则中文组名/玩家名会导致 `urllib` 抛异常、连接被关闭，前端只看到 `Failed to fetch`。
- QQ 命令在 ygo-qq 进程；它读同一份库，主要写订阅/缓存。

## 服务

| unit | 用户 | 启动命令 | 端口 | 作用 |
|---|---|---|---|---|
| `ygo-collector` | ygo | `/usr/bin/python3 /opt/ygobot/linux_boot.py collector` | 8787 | 房间发现/派发 + 分享服务（server-only，不进房） |
| `ygo-cloud-watch` | ygo | `/usr/bin/python3 /opt/ygobot/tools/watch_worker.py --config /opt/ygobot/tools/worker-cloud.json` | 连本机 8791 | 云端观战客户端：单账号单间录制/上传 |
| `ygo-web` | ygo | `/usr/bin/python3 -m bot.statistics_server --root /opt/ygobot --port 8788` | 127.0.0.1:8788 | 本机统计后台 |
| `ygo-qq` | ygo | `/usr/bin/python3 /opt/ygobot/linux_boot.py qq` | 无 | QQ 指令与推送 |
| `napcat`（Docker） | root | 容器 | 127.0.0.1:3001 / 6099 | QQ 协议端 |
| `nginx` | root | 系统包 | 443 / 8787 / 8443 / 80 | 公开统计HTTPS、兼容API、查询TLS和ACME；限流 / 超时 / 路径白名单 |

`ygo-collector`/`ygo-web`/`ygo-qq` 三个 unit 以及 6 个 `ygo-cloud-watch@c4-*` 实例都是 `Restart=always`、`RestartSec=5`、`WantedBy=multi-user.target`，已 `enable`。

> 2026-11-03 起生产为 server-only：`watch.local_watch=false`，collector 只发现/派发；
> 录制由 `ygo-cloud-watch`（服务器账号）和 PC/安卓客户端各自单间完成，录像仍回到
> `data/replays/` 由 collector 入库。任务板并发按公网 IP 限：单 IP 7，多 IP 时每个 IP 各自 6。

## 端口

| 端口 | 绑定 | 说明 |
|---|---|---|
| 443 | 0.0.0.0（nginx） | 公开统计/分享HTTPS，证书自动续期；后台经8789代理 |
| 8787 | 0.0.0.0（nginx） | 网页路径跳HTTPS；watch/replay/health沿原兼容入口，其余路径404 |
| 8443 | 0.0.0.0（nginx） | 既有查询API TLS入口；管理路径拒绝 |
| 80 | 0.0.0.0（nginx） | 仅ACME webroot挑战，其余路径404 |
| 8789 | 127.0.0.1 | share 线程本体（分享页 + 统计 token 校验 + 代理到 8788） |
| 8788 | 127.0.0.1 | 统计后台，仅本机；通过 `/statistics/access/<key>` 换 cookie |
| 3001 | 127.0.0.1 | NapCat OneBot WebSocket（docker-proxy） |
| 6099 | 127.0.0.1 | NapCat WebUI |
| 22 | 云安全组指定来源白名单 | 仅密钥登录，拒绝密码；保留既有管理来源网段 |

## 代码与数据布局

```
/opt/ygobot/
├─ watch.py                 # 采集主程序（房间、排队、录像）
├─ linux_boot.py            # Linux 启动垫片：collector / qq 角色分发
├─ config.json              # 线上配置（含密钥，600，不提交）
├─ config.example.json
├─ reference_decks.json     # 参考构筑
├─ retention_policy.py      # 14 天保留
├─ bot/                     # 业务模块（~16MB，含 494 个 .bak，见已知问题）
├─ runtime/
│  └─ ocgcore.so            # 录像重放内核（Linux 版，1.6MB；Windows 是 ocgcore.dll）
├─ tools/                   # healthcheck / backup / recover / 诊断 / 修复脚本
├─ data/
│  ├─ bot.sqlite3           # 主库（约 357MB，WAL 13MB）
│  ├─ replays/              # 录像（约 187MB）
│  ├─ decks/                # ydk（1.2MB）
│  ├─ cache/                # 百鸽 cards.json（14MB）等
│  ├─ backup/               # 每日备份（94MB gz + 一份 355MB 快照）
│  ├─ logs/                 # 运行日志
│  ├─ card-images/          # 查卡原图缓存（按卡密，本地优先）
│  ├─ card-thumbs/          # 构筑/网页缩略图（WebP）
│  ├─ card-image-ids.json   # 卡密→百鸽 image id 映射
│  └─ statistics-owner.key  # 8788 本机入口凭据
└─ ygopro/
   ├─ cards.cdb             # 本地卡表（约 6MB）
   ├─ expansions/           # 扩充 cdb + expansions/script（552 个扩展脚本）
   ├─ script/               # 基础脚本库（13,577 个 lua，54MB；缺了会报 Auxiliary 为 nil）
   └─ pics/                 # 本地卡图（有则优先，缺图走 CDN）
```

- `ygo-web` 里的 `draw-analysis` 线程用 `runtime/ocgcore.so`（Windows 上自动换 `ocgcore.dll`）+ `ygopro/script` 解析录像，写 `*.analysis.json` sidecar 并导入抽卡事实；没有引擎时只打一行日志、不启动（失败 sidecar 会被永久跳过，见已知问题）。

## 数据库

主表：

| 表 | 作用 |
|---|---|
| `replays` / `replay_sessions` | 录像文件与整场关联 |
| `stat_games` / `stat_views` | 小局与玩家视角（胜负、先后攻、有效期） |
| `stat_builds` / `stat_build_cards` / `stat_build_series` | 构筑、卡表、系列 |
| `stat_card_facts` | 抽到/使用事实 |
| `stat_current_top100` / `stat_roster_state` | 当前榜单与状态 |
| `stat_classification_state` / `stat_exclusions` | 分类版本、排除 |
| `stat_files` / `stat_evidence` | 文件与证据 |
| `subscriptions` / `notifications` | 订阅与推送 |
| `share_links` / `stats_links` | 分享/统计 token |
| `watch_tokens` | 每设备观战令牌 SHA-256、worker 绑定、过期/吊销 |
| `stat_manual_decks` | 人工命名 |

2026-11-02 20:30 计数：`replays 9157`、`stat_games 7821`、`stat_views 15642`、`stat_builds 10513`。

## 数据口径

- 录像保留 **14 天**（`retention_policy.py`）。
- 分享链接最长 **5 小时**（`share.link_hours`）。
- 统计链接默认 **2 小时**（`share.stats_link_hours`，0 为长期）。
- 投入率：当前前 100 中已采集玩家的最新有效构筑，每人一次；未采集不进分母。
- 小局胜率：玩家视角；未知不算负，平局进分母。
- 抽到：起手 + 通常/效果抽卡；排除检索与回收。
- Side：capture 优先，缺失时只用唯一 `replay_sessions` 关联；同场第 2/3 局分别相对第 1 局取最大新增，不累加；历史仅在首局主卡+额外一致时参与；>15 才按当前场优先/近期/对手标签筛选，剩余保留 latent（`statistics_build_detail.infer_side`）。

## 构筑与 Side 代码路径（2026-11-03）

- **数据来源**：只有观战端上传的 `.yrp` 录像；客户端没有卡表/YDK 上传通道。录像卡表块只有 `main`+`extra`、没有 side 数组，所以 `side_complete` 恒 0、`stat_build_cards` 无 side 分区，Side 只能由换入/换出推断（详见 `DECK_BUILD_SIDE.md` §0）。
- **选择**：`statistics_match_identity.capture_metadata` 先读显式 capture；缺失时用唯一 `stat_files → replay_sessions` 关联，冲突/缺局不回退。`statistics_population.latest_views` 只在**有确证首局**的场次里取最近一场；没有局次信息（`game_no` 未知）的视角由 `top100.eligible_views` 统一丢弃，不进任何统计。
- **推断**：`statistics_build_detail.infer_side` 要求当前 session 有唯一首局（否则 `first_game_unavailable`）；同场以第 1 局为减数取每卡最大新增；换边局再减去所选局主卡+额外，避免同一卡同时出现在两处；历史仅在首局主卡+额外完全一致时合并。
- **排序**：`bot/deck_sort.py` 只读 `data/card-library.json` 指向的本地 `cards.cdb` + `expansions/*.cdb`；主卡/Side 怪兽→魔法→陷阱，额外融合→同调→超量→连接。用于构筑页、QQ 构筑图、YDK、卡组命名详情。
- **校验/导出**：`validate_build` 合并已验证异画身份，检查主卡+额外+Side 实体 ≤3、主卡 40–60、额外/Side ≤15；分区超量或实体 >3 时阻止推测 Side 并入 YDK，原始记录保留；禁限表缺版本标未校验。`ydk()` 按 `side_order` 输出合并后的 Side。
- **进程**：`ygo-web`（8788 后台）、`ygo-qq`（QQ 构筑/YDK 链接）、`ygo-collector`（8787 公开分享页进程内 portal）都 import 这些模块；改构筑/Side/排序代码需同时重启三者。`deck_sort.py` 为新增文件。
- **性能**：每次构筑查询只按本副牌卡号打开本地卡表，不联网、不写缓存；排序参数缺失的卡稳定置后。2026-11-03 生产 `build-detail` 冷查询仍在 portal 的 8 秒等待窗内，重启预热后正常。

## 运行时依赖

- Python 3.12.3，标准库为主。
- `matplotlib 3.6.3`（apt `python3-matplotlib`），用于走势图。
- Docker + NapCat 镜像；`--restart=always`。
- 字体：`/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc`（构筑图中文）。
- 无 Node、无 Redis；nginx 1.24 作为 8787 公网前置反代。

## 性能基线（2026-11-02 21:10）

| 场景 | 数值 |
|---|---|
| 8 局在录，collector CPU | 约 109% |
| 8 局在录，available 内存 | 约 266MB |
| 空闲 available 内存 | 约 334–840MB（重启后） |
| `recordings` / `card-report` / `cards-extra` 首查（ygo-web 8788） | 1.85 / 3.8 / 4.2 秒（优化前 19–20 秒；30 秒缓存命中 <0.2s） |
| 公开 8787 首查（代理到 8788，不再与录制同进程） | `/api/roster` 用户侧命中缓存 **<0.05s**（冷查询 4–9s 由后台保活线程消化）；卡组命名约 0.14s、组合列表约 1s、热 0.1s；启动后后台预热 |
| 公开 8787 旧版（进程内 portal） | 约 16s / 0.4s（GIL 抖动），已废弃 |
| 构筑页卡图（41 张 thumb2） | 约 128KB |

覆盖索引：`stat_card_facts_digest`（59MB）、`stat_card_facts_extra`（62MB）；`ANALYZE` 已跑。回滚只需 `DROP INDEX`。
2C2G 下公开页的下一步不是加索引，而是把统计查询移出 collector 进程（转发到 8788）或升配。

`/api/roster` 缓存 ttl **300 秒且命中不续期**，所以在 `statistics_server.py` 里加了 `_roster_keepwarm` 线程，每 240 秒调 `portal.keep_roster_warm()` 强制重算（`_cached_query_reply(force=True)`），把过期后的 4–9 秒冷查询挡在用户请求之外（2026-11-03 01:31 部署，提交 `17f0013`）。代价是每 4 分钟约 6.7s CPU、榜单最多陈旧 ~5 分钟。

## 网络与外部依赖

| 依赖 | 用途 | 失败影响 |
|---|---|---|
| `tiramisu.moecube.com:8923` | 房间推送 | 不进新局 |
| `tiramisu.moenext.com:8911` | 对局服 | 无法观战 |
| `sapi.moecube.com:444` | 竞技排名 | 排名缺失，排队退化 |
| `cdn.233.momobako.com` | 普通卡图 | 卡图裂 |
| `cdntx.moecube.com/ygopro-super-pre` | 先行卡图 | 先行卡裂 |
| `ygocdb.com` | 百鸽卡名 | 新卡名缺失 |
| SMTP（QQ 邮箱） | 告警 | 无邮件通知；机房 IP 可能被拒 |
| PushPlus（可选，未配置） | 告警备选 | 无微信通知 |


## 2026-11-05 统计性能发布补记

独立web三个统计入口共用有界单后台刷新；Side批次与录像分析使用同一计算锁，collector仍轻量转发。 详见[统计性能与CPU保护](../archive/STATISTICS_PERFORMANCE_20261105.md)，发布证据见根交接当前状态。

最终修正以STATISTICS_PERFORMANCE_20261105.md顶部与末节为准：后台Side/录像分析不持有网页查询锁；6013751已部署，CPU预算保留。GitHub收尾8dd6112。
