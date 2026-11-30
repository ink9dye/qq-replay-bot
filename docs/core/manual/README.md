# 功能详解手册（总纲）

> **这是什么**：把系统里**每一个功能**拆开写——它解决什么问题、用户从哪进、代码在哪、内部按什么步骤算、参数与阈值是多少、什么情况下会失败或降级。
>
> **和别的文档什么关系**：`INTRODUCTION.md` 是 10 分钟全貌，`FEATURES.md` 是功能清单（有什么），本手册是**功能逻辑**（怎么算出来的）。
> 口径的**合法性**仍以 [`LOGIC_FREEZE.md`](../LOGIC_FREEZE.md) 为准；本手册只解释现状，不代表可以改。
>
> 代码根：线上 `/opt/ygobot`（手工 scp，不是 git 仓库）；本地部署源副本 `D:/pythons/qq-replay-bot`。
> 文中 `文件:行号` 均指本地源副本的 `bot/` 下文件（除注明 `watch.py`、`statistics_server.py` 等根目录文件外）。
> 更新：2026-11-15（章节结构）。**现状数字/定时器/缓存清单以 [`../CURRENT_STATE.md`](../CURRENT_STATE.md) 为准**；
> 2026-11-23 新增的卡片/玩家中间数据见 [`../../topics/CARD_LOCAL_DATA_20261123.md`](../../topics/CARD_LOCAL_DATA_20261123.md)、
> [`../../topics/QQ_PROFILE_CACHE_20261123.md`](../../topics/QQ_PROFILE_CACHE_20261123.md)，本手册不复制那份现状表。
> **代码改了要同步改对应章节**，否则下一轮接手会被旧描述误导。

---

## 0. 一页看懂：十章 + 一章接口契约覆盖什么

```
                      ┌──────────────── 01 采集 ────────────────┐
萌卡房间推送 ──▶ 选房/派发 ──▶ 观战端录制 .yrp ──▶ 上传入库（replays）
                      └──────────────────┬──────────────────────┘
                                         ▼
                      ┌──────────────── 02 解析 ────────────────┐
                    ocgcore 重放 ──▶ *.analysis.json ──▶ 事实表（stat_*）
                      └──────────────────┬──────────────────────┘
                    ┌────────────────────┼────────────────────┐
                    ▼                    ▼                    ▼
         03 构筑提取 + 卡组命名    04 Side 换备推断      05 统计口径聚合
                    └────────────────────┼────────────────────┘
                                         ▼
              ┌──────────────── 06 网站 ───────────┐   ┌──── 07 QQ ────┐
              页面 / API / 缓存 / 预计算 / 卡图       命令 / 出图 / 订阅
              └───────────────┬────────────────────┘   └───────┬───────┘
                              ▼                                ▼
                     08 录像库与分享下载              09 定时任务与资源
```

| 章 | 主题 | 一句话 | 主要代码 |
|---|---|---|---|
| [01](01_capture.md) | 观战采集与派发 | 谁去录、录哪一间、录不到怎么办 | `watch.py`、`bot/watch_*.py`、`bot/join_throttle.py` |
| [02](02_analysis_facts.md) | 重放解析与事实 | `.yrp` 怎么变成「抽到/使用/胜负」 | `bot/draw_analysis_worker.py`、`bot/replay_analysis.py`、`bot/statistics_facts.py` |
| [03](03_deck_and_naming.md) | 构筑与卡组命名 | 40 张主卡怎么变成「刻魔蛇眼」四个字 | `bot/series_naming.py`、`bot/card_series.py`、`bot/card_identity.py` |
| [04](04_side.md) | Side 换备 | 第 2/3 局多出来的卡是怎么推的 | `bot/statistics_build_detail.py`、`bot/statistics_side_*.py` |
| [05](05_statistics.md) | 统计口径 | 投入率、胜率、矩阵、饼图各自的分子分母 | `bot/card_statistics.py`、`bot/statistics_matrix*.py`、`bot/deck_pie.py` |
| [06](06_web.md) | 统计网站 | 每个页面/接口算什么、缓存怎么命中、权限怎么判 | `statistics_server.py`、`bot/statistics_portal.py`、`bot/share*.py` |
| [07](07_qq.md) | QQ 机器人 | 命令怎么解析、为什么排队、图怎么画 | `bot/qq.py`、`bot/commands.py`、`bot/service.py` |
| [08](08_replay_library.md) | 录像库与下载 | 8792 接口、分享链接、ZIP 打包 | `bot/replay_api.py`、`bot/share*.py` |
| [09](09_jobs_and_resources.md) | 定时任务与资源 | 谁在后台跑、内存不够时先牺牲谁 | `deploy/*.timer`、`bot/statistics_refresh.py` |
| [10](10_data_model.md) | 数据模型（附录） | 有哪些库、表、缓存文件，数据在哪 | `bot/store.py`、`bot/statistics_facts.py` |
| [11](11_query_api.md) | 查询接口 `/query-api` | 客户端账号、双令牌、两把闸门、门户适配与签名下载 | `bot/query_api.py`、`bot/query_auth.py`、`bot/query_core.py` |

---

## 1. 按角色选读

| 你是 | 读这几章 | 为什么 |
|---|---|---|
| 刚接手、要改一个功能 | 本页 → 该功能所在章 → [`LESSONS.md`](../LESSONS.md) 对应主题 | 先知道边界，再动手 |
| 只看数字对不对 | [02](02_analysis_facts.md) → [03](03_deck_and_naming.md) → [05](05_statistics.md) | 数字从录像来，口径在中间两层 |
| 改网页 | [06](06_web.md) → [`WEB_CHECKLIST.md`](../WEB_CHECKLIST.md) | 缓存/权限/静态文件三条都会咬人 |
| 改 QQ 命令 | [07](07_qq.md) → [`QQ_OBSERVATION_PERIOD_RULES.md`](../QQ_OBSERVATION_PERIOD_RULES.md) | 观察期内重启有纪律 |
| 查「为什么没录到 / 为什么没数据」 | [01](01_capture.md) §11 → [02](02_analysis_facts.md) §9 | 两处失败模式完全不同 |
| 排性能问题 | [06](06_web.md) §4–§5 → [09](09_jobs_and_resources.md) | 先看缓存，再看谁抢 CPU/内存 |
| 对接客户端 / 调 `/query-api` | [11](11_query_api.md) → [`../../topics/QUERY_API.md`](../../topics/QUERY_API.md) | 本章讲内部路径，QUERY_API 讲字段契约 |

---

## 2. 功能索引（功能 → 入口 → 代码 → 细节）

### 2.1 采集侧

| 功能 | 用户入口 | 核心实现 | 章节 |
|---|---|---|---|
| 房间发现 | 无（后台） | `watch.py` `candidate_sources` / `RoomBoard` | [01](01_capture.md) §4 |
| 选房优先级（前 200 内战优先） | 无 | `CaptureMonitor.candidates`、`room_is_top200_duel` | [01](01_capture.md) §5 |
| 远端任务板 | 观战客户端 claim | `bot/watch_jobs.py`、`bot/watch_api.py` | [01](01_capture.md) §6 |
| 设备令牌 `wt_` | QQ `令牌分发` | `bot/watch_tokens.py`、`bot/watch_token_command.py` | [01](01_capture.md) §8 |
| 录像上传/入库 | 客户端自动 | `/watch-api/upload` → `service.on_replay_saved` | [01](01_capture.md) §9 |

### 2.2 解析与口径

| 功能 | 用户入口 | 核心实现 | 章节 |
|---|---|---|---|
| 录像重放 | 后台线程 | `draw_analysis_worker.py` → `replay_analysis.py` | [02](02_analysis_facts.md) §2–§3 |
| 抽卡/使用事实 | 网页/QQ 指标 | `Events`、`stat_card_facts` | [02](02_analysis_facts.md) §4 |
| 构筑提取 | `构筑` / 构筑页 | `decks_from_replay`、`latest_views` | [03](03_deck_and_naming.md) §2–§4 |
| 卡组命名 | 排名页/饼图/构筑页 | `series_naming.compose_name` | [03](03_deck_and_naming.md) §5–§7 |
| 卡号身份合并 | 全站 | `card_identity`、`card-equivalence.json` | [03](03_deck_and_naming.md) §8 |
| Side 推断 | 构筑页 Side 面板 | `infer_side`、`side_inference` | [04](04_side.md) |
| 换备（对手视角） | QQ `换备` | `statistics_side_recent` | [04](04_side.md) §5 |
| 投入率/胜率/矩阵/饼图 | 网页 + QQ | `card_statistics`、`statistics_matrix`、`deck_pie` | [05](05_statistics.md) |

### 2.3 展示侧

| 功能 | 用户入口 | 核心实现 | 章节 |
|---|---|---|---|
| 玩家排名页 | `/stats/<token>` 首页 | `statistics_dashboard.query` | [06](06_web.md) §3.1 |
| 卡组胜率矩阵 | `/statistics/matrix` | `statistics_matrix.query` | [06](06_web.md) §3.4 |
| 卡片统计 | `/statistics/cards-report` | `card-report` + 预计算 | [06](06_web.md) §3.3 |
| 录像筛选 | `/statistics/recordings` | `api/recordings`、`recordings-zip` | [06](06_web.md) §3.5 |
| 构筑详情 | `/statistics/build?player=` | `statistics_build_detail.query` | [06](06_web.md) §3.2 |
| 卡组命名管理 | `/statistics/deck-naming` | 唯一写接口 | [06](06_web.md) §6 |
| 设备看板 | `/statistics/devices` | `bot/device_dashboard.py` | [01](01_capture.md) §7 |
| 小世界路径 | `/statistics/small-world` | `bot/small_world.py` + 前端 JS | [08](08_replay_library.md) §5 |
| QQ 命令全套（逻辑/帮助/回复/样例） | 群/私聊 | `bot/qq.py` + `bot/service.py` | [07](07_qq.md) §3 |
| 前百饼图出图 | QQ `前百饼图` | `statistics_pie_image` → `top100_pie` | [07](07_qq.md) §6 |
| 订阅推送 | QQ `订阅` | `subscriptions` / `notifications` | [07](07_qq.md) §7 |
| 录像库 API | PC/安卓客户端 | `bot/replay_api.py`（8792） | [08](08_replay_library.md) §2 |

### 2.4 对外接口

| 功能 | 用户入口 | 核心实现 | 章节 |
|---|---|---|---|
| 查询账号开通 | QQ `开通查询` | `Service._query_enroll` → 回环 `/query-api/admin/issue` | [11](11_query_api.md) §5 |
| 登录 / 刷新 / 登出 | 客户端 | `QueryAuth.login/refresh/logout` | [11](11_query_api.md) §5.2 |
| 统计类查询（前百/玩家/单卡） | `https://:8443/query-api/*` | `query_api._query_get` → `QueryCore` → 门户 8788 | [11](11_query_api.md) §6–§7 |
| 绑定 / 订阅 | 客户端写接口 | `QueryCore.binding_*` / `subscribe`（`qq_bindings`、`subscriptions`） | [11](11_query_api.md) §7 |
| 录像认证下载 | 客户端 / 浏览器 | `/query-api/replay/<id>` + HMAC 短期签名 | [11](11_query_api.md) §10 |
| 管理台 | 仅回环 `:8791/query-api/admin/ui` | `QueryHandlerMixin.ADMIN_UI_HTML` | [11](11_query_api.md) §5.4 |

---

## 3. 六个必须先记住的机制（后面各章会反复出现）

1. **录像 = 唯一事实源**。没有卡表上传接口；一切构筑、Side、胜率都从 `.yrp` 反推。反推不出来的就是「未知」，系统**不猜着补**。
2. **14 天窗口**。录像、小局、订阅推送都以 `expires_at` / `saved_at` 为界；翻旧账先看数据还在不在。
3. **两层缓存**：进程内（30s 左右）→ 磁盘 last-success（stale 30 分钟内先给旧值再后台刷新）。缓存**不延长事实有效期**。
4. **两把锁**：全站查询计算锁（一次只算一个重查询）+ QQ 侧统计命令串行锁。慢不是 bug，是 2 核机器的设计。
5. **多卡号 = 一张卡**。`data/card-equivalence.json` 是身份表，绕过它就会出现「使用量全 0」这类假数据。
6. **两种 Side 口径并存**：构筑页「全部历史」按首局座位分栏，QQ「最近 5 场」按换边局自身座位分栏。差异登记在案，不是 bug。

---

## 4. 术语补充（INTRODUCTION 名词表的延伸）

| 词 | 在本手册里的精确含义 |
|---|---|
| 视角 / view | `stat_views` 一行 = 一场录像里一个玩家的视角；同一场比赛有 2 行 |
| 小局 / game | BO3 中的第 1/2/3 局；`replay_sessions.game_no` 标识 |
| 基准局 / game1 | 取构筑用的「同场首局」，Side 推断以它为基准 |
| 指纹 / fingerprint | 构筑内容的哈希，`stat_builds` 主键；同构筑不同人共享一行 |
| 必含 / mandatory | 某系列核心卡全在场时，即使不到 5 张也强制出现在卡组名里 |
| latent | Side 候选超过 15 张时被挤出、保留但不展示的卡 |
| stamp / 版本戳 | 缓存 key 的一部分，由库文件与配置文件的 mtime/size 组成 |
| 预计算 / precomputed | 后台算好落盘、请求直接读文件的路径（响应头 `X-Statistics-State: precomputed`） |
| 回执 | 慢命令先回一句「查卡中，完成后发到这里」，再单独发结果 |

---

## 5. 写法约定与维护

- 每章统一结构：**定位 → 用户看到什么 → 代码位置 → 流程 → 参数/阈值 → 边界与失败 → 核实记录 → 相关文档**。
- 每章末尾原是「未确认」清单；**2026-11-15 已逐条回查本地部署源并改写成「核实记录」表格**，每格标 ✅（成立）/ 🔧（原判断需修正）/ ⏳（仍需线上环境）。⏳ 的条目**不要当成结论引用**。
- 阈值、端口、超时这类数字，凡本手册写死的，都以「代码默认值」为准；线上 `config.json` 可能覆盖，二者不一致时以线上为准并回来改本章。
- 新增功能：在 §2 索引加一行 + 写对应章节（或并入现有章）；同时到 [`../README.md`](../README.md) 与 [`../../INDEX.md`](../../INDEX.md) 各补一行。
