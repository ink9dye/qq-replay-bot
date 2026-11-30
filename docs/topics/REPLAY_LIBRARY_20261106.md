# 录像库（/replay-api）：按对局检索与整场下载

## 共用归类、质量与视角单位统一（已上线）

本轮从录像命名延伸到统计共用层：唯一显式可靠G1按玩家、同场身份和实际双方配对提供卡组及series/series_status/series_origin/series_membership。没有可靠首局、首局冲突或该方首局未识别时不拿换备局补标签。原始逐局build与卡片事实仍保留，卡报/矩阵/单卡使用与起手的统计单位、胜负与分母不因归类被改写。

对手筛选共用statistics_card_report的读取，与自身使用同一首局归类；已有有效视角完整时直接复用，缺一方时仅按已验证首局摘要补所需对手，保留未知，不回退本局原标签。资格快照完成实际构筑的系列注解后再次继承G1，防止后注解覆盖首局系列。录像标题和候选只消费共用归类，不保留另一套命名查询或空值时的本局兜底。录像API复用同一G1选择函数，保留原场次聚合来源与文件内容。

QQ标题的有效样本单位明确为玩家视角；去重小局是另一计数。使用、没使用、起手有/无各自保留原事实完整性要求；比较网页和QQ时必须使用同一快照、参数、卡片身份及事实条件。共享质量开关对后台首次初始化同样生效，显式QQ/Web配置不被覆盖；底座和胜率档案按与资格快照相同含义的quality_enabled标记拒绝不匹配或缺失字段。数据年龄和质量兼容是独立条件，旧归类通过原格式/成品键版本隔离；不增加平行存储。

验证包含同一线上资格快照的完整场次小样本、使用/起手条件分别核对，以及明确标注的受控非零起手事实。线上样本没有已知起手记录时只证明双方均未知，不能据此宣称非零起手已实测或历史全量差值已解决。具体结果、版本、成品数据时间与生产备份只维护在CURRENT_STATE。本次按最新生产增量发布并保留设备计数/QQ初始化三文件；兼容预存先在原守卫与分批预算内准备，随后加载服务。默认和带筛选真实入口均验收，QQ只读档案与格式化、不发测试消息。回滚按CURRENT_STATE备份逐文件合并，旧代码与旧格式成品配套恢复，不覆盖随后并行修改。


## 同场G1构筑标签与下载命名（已上线）

维护者报告同场三局的下载文件名出现不同卡组名。截图对应下载样本的match.json及逐局JSON已经一致，差异来自原始录像文件名中残留的历史命名；ZIP直接使用game.name，未同步当前G1分类。另有原_player_deck按局次排序后取首个已识别名称的兜底，缺少/未识别G1时会借用G2/G3，须一并收紧。

录像库在响应和打包边界投影显示标签：唯一显式game_no=1提供按玩家名对应的deck/series；重复G1或首局玩家视角冲突视为未知，某玩家G1未识别时不借换备局。match.decks及原卡组筛选仍共用_player_deck；列表/详情/match.json的games[].views与逐局game.json同步使用该场G1标签。返回的逐局name及ZIP条目以同一双方顺序生成`【我方G1卡组 vs 对方G1卡组】`后缀，替换历史后缀；未知项显示“未知”。下载目录及原时间/局次前缀规则保留。

不改stat_views/stat_builds或命名算法，不改原始录像字节、磁盘文件名、逐局胜负及raw证据。原局视角仍留在内部索引，G2/G3实际换备事实不被覆写；不加表、缓存字段或平行实体。v1/search及单份download保持历史原文件名，仅v2同场表示和整场打包使用G1标签。既有结构分批、后台名称刷新和默认页切片均从本轮读取的生产基线保留。

原Python3.12语法及6项定向用例结果直接引用，未随发布重跑。真实鉴权API详情与整场ZIP已对原问题场次验收：各视角和三局文件名G1标签一致，三份yrp字节与原下载一致；不代表长期性能或所有筛选已压测。实际结果与回滚位置见CURRENT_STATE。

档案后台生产器复用qq_card_cache.winrate_get的schema/质量/资格/年龄判断，不再固定旧schema跳过。默认网页卡报与矩阵的现有成品包装同时检查新口径格式及质量标记；矩阵先读同一资格底座，带行列条件同样过滤汇总，不因筛选退回全量源读取。沿用原按需计算落盘与后台分批刷新，不手工补全所有卡片。

## 检索超时修复：后台名称更新与默认页切片（2026-11-30）

最初采样已确定请求在持索引锁同步刷新全量构筑名称时被拖到超时；第一次发布移除了该同步路径，但随后维护者仍报告默认页超时，因此一次启动后的快接口不足以作为完整验收。补查发现默认无筛选查询仍遍历全部索引并重复求总大小，进程大量索引数据在交换区时，这种访问会放大冷页读取停顿。本轮没有抓到后续失败请求的栈，不能声称逐段还原那笔请求；应区分已确认的代码全扫描和内存快照支持的风险判断。原始同步阻塞证据见[旧诊断](../../workflow-results/replay-search-20261130/blocking-diagnosis.json)，后续与真实界面证据见[本轮记录](../../workflow-results/replay-followup-20261130/gui-acceptance.json)。

### 当前实现

- 前台读取完整索引，名称修订更新及录像指纹检查由现有replay-index单路后台执行；名称只对索引引用构筑做有上限的IN查询，冷建也复用该读取函数。
- 名称按场次分批且限制每轮时间/批次，未完成进度保留在原ReplayStore内。资源守卫让位，SQL失败退避；独立结果完整且修订兼容后短锁发布，旧完整索引继续服务。维护检查复用原预热线程，停止服务时停止检查。
- 默认无筛选分页直接切当前页；原total_bytes指标在索引发布时求和，使用matches的内部可选参数同锁返回索引及总大小，保证发布切换时版本一致。没有新表、平行结果缓存或响应字段。带筛选仍按原玩家/日期/卡组/排名角色与范围过滤并汇总，不套用默认总数。

名称更新期间可能显示上一版完整结果，高压力时允许延后。原命名算法、同场聚合、首局优先、胜负、下载内容及限速不变；客户端无需更新。当前版本、预算、资源阈值、进程及回滚路径统一见CURRENT_STATE。

### 验证与回滚

第一批定向用例已有通过记录，后续不重跑；本轮只补默认分页不遍历完整索引、带筛选统计及结构发布总大小一致性。真实验收是在维护者已经打开的E盘新版录像窗口关闭旧提示后，只点一次查询并观察到列表/分页，随后对上同一请求的服务端访问记录。此结果只覆盖默认页，不外推所有筛选或长期无超时；未追加下载测试、重复请求或额外巡检。验证见[本地记录](../../workflow-results/replay-followup-20261130/local-results.json)与[界面记录](../../workflow-results/replay-followup-20261130/gui-acceptance.json)。

仅替换replay_api并重启录像库服务，其他服务、客户端及内存限额未改。回滚为恢复CURRENT_STATE中的上一版文件、修复所属者后仅重启ygo-replay-api；无数据库或客户端需回滚。最新备份及SHA见[部署记录](../../workflow-results/replay-followup-20261130/deployment.json)，前一轮发布证据保留在原workflow-results目录。

日期：2026-11-06。本文是本轮新增功能的唯一说明文档，替代散落在交接里的片段；上线记录与回滚证据见
`workflow-results/replay-api-20261106/README.md`，接口契约同时登记在
`docs/topics/QUERY_API.md` 第 7 节。

## 1. 它是什么

给观战客户端（PC / 安卓 / 脚本）一个**只读**接口，按“对局”检索服务器上已保存的录像，并整场下载。
补齐原来只能靠分享链接（`/s/<token>`，最长 5 小时）看录像的缺口。

- 一条记录 = 一场对局（`replay_sessions.session_id` 相同的多份录像合成一场）；
- 下载单位 = 整场，一个文件夹，含每局 `.yrp`、每局 `N_game.json`、整场 `match.json`；
- 只读：SQLite 以 `mode=ro` 打开，不写库、不写录像目录、不领取观战任务；
- 独立进程 `ygo-replay-api`，重启不影响观战录制。

## 2. 组件

| 组件 | 位置 | 说明 |
|---|---|---|
| 服务 | `bot/replay_api.py`（生产 `/opt/ygobot/bot/replay_api.py`） | `ThreadingHTTPServer`，监听 `127.0.0.1:8792` |
| systemd | `deploy/ygo-replay-api.service` | `User=ygo`，`Restart=always`，启动后预热对局索引 |
| nginx | `/etc/nginx/sites-enabled/ygobot` 的 `location ^~ /replay-api/` | 反代到 8792，`zone=api` 限流，`proxy_buffering off` |
| 客户端 | `clients/MoeCardWatch`（Windows，v1.5） | 右上角「录像库」窗口 |
| 客户端辅助 | `clients/MoeCardWatch/app/replay_api_client.py` | 不依赖 Tk 的接口封装，可单测 |

公网入口：`http://<服务器>:8787/replay-api/`。服务只监听回环，不直接暴露。

## 3. 鉴权

- `Authorization: Bearer wt_...`，校验 `watch_tokens` 表（只存 SHA-256，过期/吊销即 401）；
- 令牌由 QQ 群/私聊「令牌分发」签发（保密名单内），回复含服务器地址、接口令牌、客户端名称、有效期；
- `令牌分发 吊销 <客户端名称>` 立即失效；
- **令牌等于全库读权限**：任何有效令牌都能检索、下载 14 天保留期内的所有录像（按 2026-11-06 用户选择）。
  只私发，不进群、不进日志、不进 URL。

## 4. 接口

### 4.1 `GET /replay-api/ping`

```json
{"ok": true, "worker": "android-123456789", "version": 2}
```

### 4.2 `GET /replay-api/matches`

| 参数 | 说明 |
|---|---|
| `player` | 我方玩家名，包含匹配，≤64 字 |
| `opponent` | 对手玩家名，包含匹配，≤64 字；与 `player` 同时填时要求是同一场的两个不同玩家（谁在哪边都行） |
| `self_deck` / `opponent_deck` | 我方/对手卡组，**以对战为单位**取该场展示的卡组，**子串、忽略大小写** |
| `self_rank` / `opponent_rank` | `all` 或 `100`；取当前榜单 `stat_current_top100`，不是录像当时排名 |
| `from` / `to` | 日期 `2026-11-06`，本地时区（Asia/Shanghai），含起止日 |
| `page` / `page_size` | 默认 1 / 30，`page_size` 上限 100 |

角色语义：填了 `player` 时我方=该玩家；填了 `opponent` 时对方=该对手；都没填时按席位——我方=`players[0]`（左方）、对方=`players[1]`（右方）。
两个排名都选 `100` 即“前100内战”。

响应：

```json
{
  "ok": true, "page": 1, "page_size": 30,
  "total": 6338, "total_bytes": 6500000,
  "items": [{
    "key": "s:f00822f6…", "session": "f00822f6…",
    "players": ["甲", "乙"],
    "decks": {"甲": "耀圣", "乙": "珠泪"},
    "score": "2:1", "winner": "甲", "decided": 3,
    "start": 1793940116.0, "end": 1793940716.0,
    "game_count": 3, "bytes": 2100, "available": true,
    "folder": "20261106-1200_甲_vs_乙",
    "download": "/replay-api/match.zip?key=s%3Af00822f6…",
    "games": [{
      "id": 14930, "digest": "…", "game_no": 1, "name": "…yrp",
      "size": 688, "evidence": true,
      "views": [{"player": "甲", "outcome": "win", "deck": "耀圣", "series": ["耀圣"]}],
      "download": "/replay-api/download?id=14930"
    }]
  }]
}
```

- `total_bytes` 只算 `.yrp`（全库约 6.5 MB）；`score` 只在胜负已知时给出；`bytes`/`available` 反映文件是否还在盘上；
- 排序：`end` 倒序（最近一场在前）。

### 4.3 `GET /replay-api/match?key=<key>`

单场详情，结构与列表项一致；404 `match_missing`。

### 4.4 `GET /replay-api/match.zip?key=<key>[&raw=1]`

整场 zip（`Content-Type: application/zip`，带 `Content-Length`）：

```
20261106-1200_甲_vs_乙/
  1_<原文件名>.yrp
  1_game.json      # winner、players、decks、outcomes、captured_from_start、source
  2_….yrp / 2_game.json
  match.json       # 整场：key、session、players、decks、score、winner、games[]
```

`raw=1` 时额外附原始 `.yrp.evidence.json`（40KB 级，含完整事件流；默认不带）。

### 4.5 v1 兼容

`GET /replay-api/search?player=&from=&to=&page=&page_size=`（单份录像，返回 `players`/`focus`/`session`/`game_no`）
与 `GET /replay-api/download?id=`（单份 `.yrp`）保留，旧客户端仍可用。

### 4.6 错误码

| HTTP | error | 含义 |
|---|---|---|
| 400 | `bad_date` / `bad_id` | 日期格式错、`from` 晚于 `to`、id 不是整数 |
| 401 | `unauthorized` | 没带令牌、过期或已吊销 |
| 404 | `not_found` / `file_missing` / `match_missing` | 路径不对、文件已删、对局不存在 |
| 500 | `search_failed` / `resolve_failed` / `zip_failed` | 数据库或文件系统意外错误 |
| 503 | `busy` | 检索并发已满（2 路）或下载并发已满（4 路） |

## 5. 场次与胜负/卡组从哪来

这是本轮最容易踩坑的地方，**信息没丢，是聚合表的写入口断了**：

1. `replay_sessions`（首选）：历史数据完整（9,844 行，最后一行 2026-11-03 21:19）。
2. 上传账本 `data/watch-upload-sessions.sqlite3` 的 `capture` 字段（`session_id`/`game_no`）：
   11-04 之后的新录像主要靠它。
3. 录像旁 `.yrp.evidence.json` 的尾部 8KB（`session_id`/`game_no`）：兜底。

**根因**：真实场次只由本地 Spectator 在整场结束时写入（`service.py:2059 on_session=store.record_session`
→ `watch.py:2210` → `store.py:313 record_session`）。11-03 切 server-only（`watch.local_watch=false`）后
服务器不再本地观战，这条路径不再触发；`recover_sessions_from_prefix` 已是 `return 0` 兼容桩；
远端上传的证据/账本没有被回填进 `replay_sessions`。

**影响**：`service.session_map`、构筑/详情页的同场分组等读取点对 11-04 后数据退化；录像库已用上面三级回退兜住。
**待办**：`QQ观战统计系统_未来修改计划.md` §6 R7（A 入库回填 / B 一次性回填 / C 只读兜底），决策项 D8。

胜负/卡组取 `stat_views`（`outcome`、`build`）+ `stat_builds.deck_type` + `stat_build_series`；
刚入库的对局可能短暂为空（统计入库有延迟），刷新即可。

## 6. 带宽与限速

3 Mbps 出口不能被打满：

- 所有下载共享一个**全局令牌桶：200 KiB/s（≈1.6 Mbps）**，给网页、上传、QQ 留余量；
- 并发下载 4 路，检索 2 路；超时返回 503；
- 单份录像平均 ~700 B，全库 `.yrp` 约 6.5 MB；`match.json`/`game.json` 每场约 1–2 KB；
- 客户端按「已下载/总大小 + 实测速度」显示进度和预计剩余时间。

## 7. 客户端（MoeCardWatch）

| 版本 | 变化 |
|---|---|
| v1.1 | 录像库窗口（按单份录像检索/下载） |
| v1.2 | 改为按对局：列表一场一行、勾选、下载全部、进度/预计时间、每场文件夹；标题带版本号 |
| v1.3 | 「我方排名 / 对手排名」（全部 / 前100） |
| v1.4 | 玩家名改成双边可填（我方 / 对手） |
| v1.5 | 卡组也改成双边（我方卡组 / 对手卡组）；筛选区重排为标签在上、四个输入一行 |

客户端只负责发参数和展示；筛选全部在服务端完成（否则只能筛当前页、总数和“下载全部”会错）。

## 8. 部署与回滚

部署（详见 `workflow-results/replay-api-20261106/README.md`）：

```bash
scp bot/replay_api.py root@<服务器>:/opt/ygobot/bot/
chown ygo:ygo /opt/ygobot/bot/replay_api.py
python3 -m py_compile /opt/ygobot/bot/replay_api.py
scp deploy/ygo-replay-api.service root@<服务器>:/etc/systemd/system/
systemctl daemon-reload && systemctl enable --now ygo-replay-api
# nginx 加 location ^~ /replay-api/ → 127.0.0.1:8792（见仓库 deploy/nginx-replay-api.conf）
nginx -t && systemctl reload nginx
```

只重启 `ygo-replay-api`，**不要重启 collector**（会打断在录）。

回滚：

```bash
systemctl disable --now ygo-replay-api
rm /etc/systemd/system/ygo-replay-api.service /opt/ygobot/bot/replay_api.py
systemctl daemon-reload
cp /root/nginx-backups/ygobot.bak-replay-api-20261106-125841 /etc/nginx/sites-enabled/ygobot
nginx -t && systemctl reload nginx
```

备份文件不要放进 `sites-enabled/`（会被 nginx 当配置加载）。

## 9. 已知限制

- **全库只读**：任何有效令牌可读 14 天保留期内全部录像；令牌泄露需 `令牌分发 吊销`；
- 仍是 HTTP，没有 TLS；公共网络下不建议直接用；
- 榜单是“当前排名”，不是录像当时排名；要做历史排名得读 `replays.ranks_json`；
- 新录像的场次/卡组/胜负要等统计入库，通常几分钟内；索引每 120 秒按数据指纹后台重建；
- 刚重启服务时首个索引构建约 5–13 秒（启动时预热，之后查询 0.05 秒级）；
- 8787 的网页录像筛选（玩家名输入）需要 collector 重启才生效（本轮已重启一次）；
- 客户端只做了 Windows；安卓仍用现有 APK，不读这个接口。

## 10. 验证记录（2026-11-06）

- 服务端单测 17 项、客户端单测 23 项；本地 Tk 端到端（检索→勾选→整场下载→文件夹内容）通过；
- 生产（临时令牌，测完删行）：`matches` total 6,338；`match.zip` 含 3 个文件、`match.json` 比分正确；
- 筛选实测：`deck=幕帘` 287 vs 精确 134；`self_deck=幕帘` 308（以对战为单位）；`player=Ssaumel` 2、`opponent=罗夏hb` 35、两者同时 1；`self_rank=100` 2,065、`opponent_rank=100` 2,060、双方前100 472；
- 无令牌/错令牌 401；`/watch-api/` 与 `/health` 不受影响；collector MainPID 在只重启 replay-api 时保持不变。

## 11. 相关文件

- 服务源码：`replay-api/bot/replay_api.py`（仓库 `bot/replay_api.py`）
- 客户端：`clients/MoeCardWatch/app/replay_api_client.py`、`replay_browser.py`
- 上线/回滚证据：`workflow-results/replay-api-20261106/README.md`
- 接口契约：`docs/topics/QUERY_API.md` §7
- 场次表根因与待办：`QQ观战统计系统_未来修改计划.md` §6 R7

