# 工作区整理总方案（2026-11-09）

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

> **状态：方案，未移动/删除任何文件。** 本文件只描述现状、目标结构与执行批次；每一步都需要维护者确认后另行执行。
> **范围：** 本地工作区 `C:\Users\12783\Documents\ChatGPT\qq机器人`。**不含**线上 `/opt/ygobot`、不含 GitHub 仓库结构。
> **配套清单：** [`WORKSPACE_INVENTORY_20261109.csv`](WORKSPACE_INVENTORY_20261109.csv)（348 个根文件逐条 + 顶层目录体积，可直接当执行勾选表）。

---

## 0. 一页结论

| 项 | 现状 | 目标 | 主要动作 |
|---|---|---|---|
| 根目录文件 | **348 个**（186 py / 89 json / 33 log / 19 png） | **≤ 8 个**（入口 3 + 启动器 + 白名单） | 分 10 族归档到 `tools/oneoff/`、`evidence/` |
| 本地占用 | **9.3 GB / 15.3 万文件** | **≈ 3.5–4 GB** | 清 `.tmp-*`（约 4.5 GB）与阶段残留（约 2 GB） |
| `docs/` | **58 份**平铺，长期文档与一次性报告混放 | 三层：核心 7 / 现行专题 17 / 归档 31 | 建 `docs/archive/`，重写引用链接 |
| `PROJECT_HANDOFF.md` | **4,264 行 / 851 KB / 227 个 `##`** 单文件流水 | 顶部摘要 ≤ 60 行 + 当月在用，历史分卷 | 按日期切 3 卷，全文留只读备份 |
| 根目录"孤儿"文件 | **337/348** 未被任何文档引用 | 引用率 100%（归档文件有台账） | 归档时同步写入 `evidence/INDEX.md` |

**建议执行顺序：** 批次 0（冻结+清单）→ 批次 5（handoff 分卷，纯文档、零风险）→ 批次 2/3（根目录归档，收益最大）→ 批次 4（docs 分卷，改链接最多）→ 批次 1（清临时目录，需先核对 git 工作树）。

**一句话红线：** `.tmp-ops` 下有 ≥ 10 个 git 工作树（含 `delivery-query-perf-20261106`、`delivery-web-perf-20261109`），**未逐个核对未推送提交与未提交改动前，一个字节都不能删**。

---

## 1. 现状盘点（2026-11-09 23:00 实测）

### 1.1 总量

| 指标 | 数值 |
|---|---|
| 工作区总大小 | **9.3 GB**（9,299 MB） |
| 文件总数 | **153,353** |
| 根目录文件 | 348 个，合计 6 MB |
| 顶层目录 | 72 个可见 + 24 个隐藏（`.` 开头） |
| `docs/` | 58 份 .md，约 0.6 MB |
| `PROJECT_HANDOFF.md` | 851,135 字节 / 4,264 行 |
| `workflow-results/` | 791 个条目 / 590 MB |

### 1.2 体积 top 12（本地）

| 目录 | 大小 | 文件数 | 性质 |
|---|---|---|---|
| `.tmp-ops/` | 1,704 MB | 79,476 | **临时交付工作树**（98 个顶层子目录，含多个 `.git`） |
| `series-naming-stage-20261102/` | 1,642 MB | 12,368 | 已完结的阶段工作树（含 bot 副本、evidence、tests） |
| `.tmp-gradle/` | 1,161 MB | 5,414 | Android 构建缓存 |
| `.tmp-test/` | 1,059 MB | 5,484 | 测试残留 |
| `.toolchain/` | 910 MB | 11,511 | Android SDK/NDK 工具链（重建 apk 时需要） |
| `workflow-results/` | 590 MB | 7,810 | 一次性验证证据（约定内，按主题保留） |
| `deepseek-delivery/` | 353 MB | 1,331 | 交付快照 |
| `price-watch/` | 335 MB | 1,530 | 独立子项目（价格监控） |
| `exports/` | 264 MB | 5,816 | 客户端发布包 v1.1–v1.9.1 |
| `tools/` | 80 MB | 177 | **已沦为第二个堆放区**（大量 `apply_*.py` 一次性补丁） |
| `query-503-fix/` | 70 MB | 7,007 | 已完结阶段 |
| `_inspect/` | 27 MB | 973 | 逆向/协议探查临时目录 |

### 1.3 根目录 348 个文件按族分类

| 族 | 数量 | 体积 | 典型文件 | 建议 |
|---|---|---|---|---|
| A 项目入口/说明 | 6 | 0.9 MB | `AGENTS.md`、`readme.md`、`PROJECT_HANDOFF.md`、`TESTING_PROMPT.md`、`QQ观战统计系统_未来修改计划.md`(+`.previous`) | 保留（`.previous` 归档） |
| B 一次性部署脚本 | 54 | 0.1 MB | `deploy_*.py` 49 个、`portal_*.py` 5 个 | `tools/oneoff/2026-10_11/` |
| C 一次性审计/校验脚本 | 71 | 0.2 MB | `audit_*` 9、`validate_*` 13、`verify_*` 13、其余一次性改数脚本 | 同上 |
| D 一次性准备/预览/构建脚本 | 53 | 0.2 MB | `prepare_*` 9、`preview_*` 7、`build_*` 6、`update_*` 8、`save_*` 8 | 同上 |
| E 本机运维脚本 | 15 | <0.1 MB | `activate_*.ps1` 4、`*.bat` 2、`启动统计页面.cmd`、`restart_napcat_once_20261028.py`、`probe_*` | `tools/ops/`（**含观察期禁用项，见 R1**） |
| F 运行时状态变体 | 12 | 0.1 MB | `qq-statistics-quota-state.json` 及 11 个 `.previous/.before-manual*/.paused*` 变体 | 只留现行 1 个，其余 `evidence/quota-state-2026-11/` |
| G 一次性部署/校验记录 | 79 | 0.8 MB | `*-deployment.json`、`*-validation.json`、`*-baseline.json`、`*-activation-ide-result.json` | `evidence/2026-10_11/` |
| H 一次性验证日志 | 33 | 1.3 MB | `*-stage-validation.log`、`*-regression-*.log` | `evidence/2026-10_11/logs/` |
| I 一次性截图 | 19 | 1.0 MB | `statistics-*-desktop.png`、`*-live*.png`、`draw-facts-ui.png` | `workflow-results/screenshots-20261026/` |
| J 其他资源 | 6 | 0.1 MB | `arena-api-source.js`、`verify_ourygo.js`、`draw-facts-preview.html`、`本轮_最终运行核对.json` | 人工判定 |

> 体积可忽略（根目录合计仅 6 MB）——**根目录问题的本质是"可读性/可判断性"，不是磁盘**。真正的磁盘在 `.tmp-*` 与阶段目录。

### 1.4 `PROJECT_HANDOFF.md` 结构拆解

| 行段 | 内容 | 问题 |
|---|---|---|
| L1–L47 | 标题 + **38 条 `>` 摘要**（全部 2026-11-09，一天 20+ 条） | 当天条目重复度高，读 47 行才到第一条详情 |
| L48–L1465 | `### 2026-11-09 …` 详细条目（倒序） | 单日 ≈ 1,400 行 |
| **L1466** | `## 当前状态：2026-11-06 11:42（QQ 机器人无响应，需扫码）` | **过期"当前状态"，与顶部 11-09 正常状态冲突**（见 R2） |
| L1467–L2530 | 2026-11-06 前后的条目 | 尚可 |
| L2531–L2541 | `## 迁移记录：2026-11-02（历史）` | 应独立成卷 |
| L2542–L4264 | `# 以下为历史记录`，2026-10-27～11-02 共 130 条 | 与 11 月条目交叉，末尾还夹着 10-27 条目 |

条目总量：**227 个 `##` + 281 个 `###`**，其中 2026-10 **130 条** / 2026-11 **85 条**。

### 1.5 `docs/` 58 份的分层现状

- **核心长期文档 6 份**：ARCHITECTURE、OPERATIONS、DEPLOY、FEATURES、KNOWN_ISSUES、LOGIC_FREEZE；
- **规则/清单 3 份**：DECK_BUILD_SIDE、WEB_CHECKLIST、QQ_OBSERVATION_PERIOD_RULES；
- **现行专题 ≈ 17 份**（QUERY_API、REPLAY_LIBRARY、SIDE_ANALYSIS、CARD_MATCHUPS、CARD_IMAGE_SUPERPRE、WRAPUP_CARD_CODE_IDENTITY 等，仍需被查）；
- **一次性收尾/事故/方案 ≈ 31 份**（`WRAPUP_*` 12 份、`QUERY_*` 6 份、`ANDROID_*` 2 份等），除追溯外不再打开。

逐一处置见 **附录 A**。

---

## 2. 六个具体问题（带证据）

### R1 根目录 337/348 个文件没有任何文档引用 → 执行误判风险
交叉比对（`PROJECT_HANDOFF.md` + `docs/*.md` + `AGENTS.md` + `readme.md`）只有 **11 个**根文件被提到：`AGENTS.md`、`readme.md`、`PROJECT_HANDOFF.md`、`TESTING_PROMPT.md`、`build_card_equivalence.py`、`card-series-reference.json`、`preview_share_build.py`、`qq-statistics-quota-state.json`、`restart_napcat_once_20261028.py`、`verify_one_opening_draw_replay.py`、`verify_recording_zip_delivery.py`。
其余 337 个既无出处也无失效标记——**同一件事有 3–5 个近似脚本**（如 `deploy_statistics_web_20261026.py` / `deploy_statistics_portal.py` / `portal_deploy_entry.py`），新对话无法判断哪个还能用。
**最危险的一个**：`restart_napcat_once_20261028.py` 明摆在根目录，而 `QQ_OBSERVATION_PERIOD_RULES.md` 明令观察期内禁止重启 NapCat——这类"违反硬规则的现成脚本"不该放在最顺手的位置。

### R2 交接文档 L1466 有一条过期"当前状态"
该行原文：*"当前状态：2026-11-06 11:42（QQ 机器人自 11:37:41 起无响应…需账号本人扫码恢复）"*。当前实际状态是 11-09 全部 active（顶部摘要）。**任何按关键词「当前状态」检索的做法都会命中这条假的**，且它出现在历史段中间、不在顶部，肉眼很难发现。这是当前最容易误导接手者的单点缺陷，修复成本却最低（改标题为"历史快照"或移入历史卷）。

### R3 交接文档无分卷，单文件已 851 KB
`AGENTS.md` 要求"新对话先读 handoff 顶部"，但顶部 47 行摘要 + 单日 1,400 行详情意味着：每次接手都要在 4,264 行里定位，且历史条目与现状条目在同一文件内。

### R4 临时与构建目录占 4.5 GB，且含 git 工作树
`.tmp-ops`（1.70 GB / 79,476 文件 / 98 个顶层子目录）里至少有 10 个独立 git 仓库/工作树（`android-contribution-20261105`、`build-command-fix`、`card-image-fix-20261106`、`daily-card*`、`deckbase`、`delivery-query-perf-20261106`、`delivery-web-perf-20261109`…）。`.tmp-gradle` + `.tmp-test` + `.tmp-build` 另有约 2.3 GB 纯缓存。**这批必须先"读后删"，不能按名字扫。**

### R5 运行时状态文件与手工备份混放（12 个变体）
`qq-statistics-quota-state.json` 有 11 个历史变体散在根目录（`.handoff-backup`、`.previous`、`.previous-window-1792944885.json`、`.before-manual10-20261026-1447.json`、`.manual20-…`、`.paused-…`、`.pre-manual-60.json`、`.pre-evening-manual.json`…）。这些既不是文档也不是脚本，是**程序运行态**；与脚本混放后极易出现"改了备份文件以为改了状态"或"把旧窗口状态捡回来"的事故（历史上已出现过中文 JSON 编码误读）。

### R6 `docs/` 引用与实际不一致
- `docs/INDEX.md` §3 写 "`WATCH_DEVICE_TOKENS.md`（见仓库 `docs/`，含设备令牌）" —— **本地 `docs/` 里没有这个文件**（可能刻意不落本地，需确认，不擅自处理）；
- `docs/archive/HISTORY_README_20261102.md` 是 readme 存档，内部 13 条相对链接全部失效（`AGENTS.md`、`docs/core/ARCHITECTURE.md`…）——作为历史存档可接受，但应在文件头标注"链接已失效，仅存档"；
- `tools/` 已堆积 177 个文件（大量 `apply_p04/p05/p07/p10/p16_*.py`），实际成了第二个根目录。

---

## 3. 目标结构

```
qq机器人/
├── AGENTS.md                    # 唯一入口（保留）
├── readme.md                     # 保留
├── PROJECT_HANDOFF.md            # 瘦身：顶部状态 + 近 14 天（≤ 400 行）
├── 启动统计页面.cmd               # 本机启动器（保留）
├── docs/
│   ├── INDEX.md                  # 唯一导航（重写）
│   ├── (核心 6 份 + 规则 3 份)
│   ├── topics/                   # 现行专题（17 份，仍在用）
│   ├── handoff/                  # 交接分卷 2026-10.md / 2026-11.md / migration-20261102.md
│   └── archive/                  # 一次性报告 31 份（只读）
├── tools/
│   ├── ops/                      # 仍会重复用的：健康检查、探测、启动器、守卫
│   ├── build/                    # 参考表构建：build_card_equivalence.py 等
│   └── oneoff/2026-10/ 2026-11/  # 一次性部署/校验/预览脚本（178 个）
├── evidence/
│   ├── INDEX.md                  # 归档台账（谁、何时、干什么、结论）
│   ├── 2026-10/ 2026-11/         # 部署记录 json(79) + 校验 log(33)
│   └── quota-state-2026-11/      # 运行态历史变体(11)
├── workflow-results/             # 维持既有约定（791 项），只做增量清理
├── archive/                      # 旧实现只读（维持）
├── exports/ clients/             # 交付物（维持）
├── series-naming-stage-20261102/ # 阶段工作树 → 核对后压缩或删除
├── price-watch/                  # 独立子项目（维持）
├── data/ bot/                    # 本地仅 health-watch / 3 个脚本，勿当全量源码
└── .tmp-ops/ .tmp-gradle/ .tmp-test/ .tmp-build/  # 核对后清空
```

**根目录白名单（今后只允许这 5 类）**：`AGENTS.md`、`readme.md`、`PROJECT_HANDOFF.md`、启动器（`*.cmd`）、以及临时性的 `本轮_*.md`（任务结束前必须归档）。

---

## 4. 分批执行计划

> 通用要求：每批 ≤ 10 项 → 校验 → 下一批；每批开始前生成 `manifest-<批次>.tsv`（路径 + sha256 + 大小）；移动一律用"复制→校验→删除"而非直接 `mv`；涉及受版本控制的目录先 `git status`。

### 批次 0：冻结与清单（只读，约 20 分钟）
1. 生成全量 `manifest-全量.tsv`（`find` + `sha256sum`，排除 `.tmp-*`、`.toolchain`、`node_modules`）；
2. 对 `.tmp-ops` 的每个 `.git` 执行 `git -C <dir> status --porcelain` 与 `git log --branches --not --remotes`，输出"有未推送/有未提交改动"清单；
3. 把结论写入 `evidence/INDEX.md` 头两行。
**回滚：** 无（只读）。**校验：** manifest 行数 = 文件数。

### 批次 1：交接文档分卷（纯文档，零风险，建议**最先做**）
| 动作 | 明细 |
|---|---|
| 备份 | `PROJECT_HANDOFF.md` → `docs/handoff/PROJECT_HANDOFF_20261109_full.md`（只读留档） |
| 切分 | L48–L1465 + L1467–L2530 → `docs/handoff/2026-11.md`；L2542–L4264 → `docs/handoff/2026-10.md`；L2531–L2541 → `docs/handoff/migration-20261102.md` |
| 改标 | L1466 的 `## 当前状态：2026-11-06 11:42` → `## 历史快照：2026-11-06 11:42（QQ 掉线，已恢复，不作现状）` |
| 重写顶部 | `PROJECT_HANDOFF.md` 新顶：<br>① 当前状态 6 行（服务/health、版本 sha、QQ 状态、磁盘/内存）<br>② 最近 3 条变更（每条 ≤ 5 行）<br>③ 待办与风险<br>④ 分卷导航（指向 `docs/handoff/*`） |
| 校验 | 新文件总行数 ≥ 原始 4,264 行（只移动不删）；`grep -c '^###'` 三卷合计 = 281 |
**回滚：** 用备份覆盖。**收益：** 首读量 851 KB → 约 30–40 KB（≈ 95% 降幅）。

### 批次 2：根目录证据类归档（129 项：79 json + 33 log + 19 png − 已引用项）
1. 建 `evidence/2026-10_11/`、`evidence/2026-10_11/logs/`、`workflow-results/screenshots-20261026/`；
2. 按 `WORKSPACE_INVENTORY_20261109.csv` 的"建议处置"列分批移动 G/H/I 三族；
3. 每移动 10 个，在 `evidence/INDEX.md` 追加一行（原名 → 新路径 → 来源任务日期）；
4. **排除**：`card-series-reference.json`、`qq-statistics-quota-state.json`（仍被程序/文档引用）。
**校验：** 移动后 `ls *.json *.log *.png | wc -l` 应为 2（保留项）+ 0。
**回滚：** 按 `evidence/INDEX.md` 反向移动。

### 批次 3：根目录脚本归档（178 项 py——B/C/D 三族）
1. 建 `tools/oneoff/2026-10/`、`tools/oneoff/2026-11/`（按文件 mtime 或文件名日期分月）；
2. **先做一次引用复查**：`grep -rn "<文件名>" bot/ tools/ docs/ *.md`，命中即改为保留并登记；
3. 把 `tools/` 里已有的 177 个 `apply_*.py` 一次性补丁一并并入 `tools/oneoff/`；
4. `tools/ops/` 只收 4 个 `activate_*.ps1` + 启停/NapCat 相关脚本，目录内放 `README.md` 写明"观察期内禁止执行 `restart_napcat_once_*`"。
**校验：** 根目录 `ls *.py | wc -l` = 0；`tools/oneoff/` 计数 = 178 + 原 tools 一次性脚本数。
**回滚：** 按移动日志反向。

### 批次 4：`docs/` 分层与链接重写（31 份归档）
1. 建 `docs/topics/`、`docs/archive/`；
2. 按附录 A 移动；
3. **链接重写**：`docs/archive/*.md` 内指向同层文档的相对链接加 `../`；`docs/INDEX.md`、`PROJECT_HANDOFF.md`、`readme.md`、`AGENTS.md` 内被移动文件的链接同步改写；
4. 归档文件头统一插入一行：`> 归档于 2026-11-09；本文为当时结论，不代表现状。`；
5. 重写 `docs/INDEX.md`：§2 核心、§3 现行专题、§4 规则、§5→改为"归档索引（指向 `docs/archive/`，列文件名+一句结论）"。
**校验：** 自写检查脚本遍历 `docs/**.md` 相对链接，缺失数必须为 0（当前基线：1 处 `WATCH_DEVICE_TOKENS.md` 需人工确认）。
**风险：** 链接改写量最大（预计 150–200 处），**建议单独一轮做，不要和其他批次混**。

### 批次 5：临时目录清理（最大回收，风险最高）
| 对象 | 大小 | 前置条件 | 处置 |
|---|---|---|---|
| `.tmp-gradle`、`.tmp-test`、`.tmp-build`、`.tmp-*` 其余 | ≈ 2.6 GB | 无（纯缓存/中间产物） | 直接删 |
| `.tmp-ops` | 1.70 GB / 79,476 文件 | 批次 0 的 git 核对结论 | 已推送且无改动的 → 删；有未推送的 → 先推 `master` 或导出 patch 到 `archive/patches-20261109/` |
| `series-naming-stage-20261102` | 1.64 GB | 确认结论已进 handoff/文档 | 压缩为 zip 存 `archive/`，或直接删 |
| `query-503-fix`、`_inspect`、`-stage` 系列（约 12 个） | ≈ 0.4 GB | 同上 | 压缩归档 |
| `.toolchain` | 910 MB | 仍需重建 apk 则保留 | **保留** |
**校验：** `du -sm .` 目标 ≤ 4,000；`.toolchain`、`data/`、`exports/`、`workflow-results/` 大小不变。
**回滚：** 本批不可回滚——**只对已确认无未推送改动的目录执行**，删除前把目录清单写入 `evidence/deleted-20261109.tsv`。

---

## 5. 规范（防止再乱）

### 5.1 落盘位置规则（唯一判据：**这份东西 30 天后还有人看吗？**）
| 内容 | 位置 |
|---|---|
| 长期结论（口径、架构、规则） | `docs/` 或 `docs/topics/` |
| 一次性执行脚本 | `tools/oneoff/<YYYY-MM>/`，文件名带主题，禁止 `final2`/`fix3` |
| 一次性执行记录（json/log） | `evidence/<YYYY-MM>/`，**文件名必须能被 grep 到主题** |
| 截图/证据链 | `workflow-results/<主题>-<YYYYMMDD>/`（既有约定，保持） |
| 阶段工作树 | `.tmp-*`，**任务结束当轮删除**，最长 7 天 |
| 运行态文件 | 只在 `data/`，根目录禁止出现 `*-state.json` |

### 5.2 脚本三档
- **ops**（会重复用，如健康检查/启停）：参数化、带 `--help`、有 `README`；
- **build**（周期性重建参考表）：幂等、可重跑；
- **oneoff**（一次性）：归档即可，**不要求能跑**，但顶部必须有一行 `# 用途 / 日期 / 结论`。

### 5.3 交接文档分卷阈值
- `PROJECT_HANDOFF.md` 只保留"当前状态 + 近 14 天"，**超过 400 行当月切卷**；
- 每月 1 日把上月条目移入 `docs/handoff/<YYYY-MM>.md`，顶部加一行"本月已归档，见 …"。

### 5.4 每轮 5 分钟收尾（写进 `AGENTS.md` §3.4）
1. 新增 root 文件 → 当轮归档到对应目录；
2. 新结论 → `docs/topics/` 或既有文档，**不再新建 `WRAPUP_*`**（除大版本收尾）；
3. `docs/INDEX.md` 与 `evidence/INDEX.md` 各补一行。

---

## 6. 禁止事项（对齐 `AGENTS.md`）

1. **不动线上**：本方案全部在本地；任何 `scp`、服务重启、NapCat 操作都不在此列；
2. **不删** `data/`、`bot/`、`exports/`、`clients/`、`workflow-results/`、`archive/`；
3. **不删** 任何带 `.git` 的目录，除非批次 0 已证明"无未推送提交 + 无未提交改动"；
4. **不改** `LOGIC_FREEZE.md` 覆盖的算法/参数，整理只是搬家；
5. **不处理** `WATCH_DEVICE_TOKENS.md`、设备令牌、`notify.env` 等凭据文件（是否落地由维护者决定）；
6. **不重命名** `bot/` 下的文件（与线上 `/opt/ygobot` 逐字节对应，改名会让 `sha256` 核对失真）。

---

## 7. 验收标准

| 指标 | 当前 | 通过线 |
|---|---|---|
| 根目录文件数 | 348 | ≤ 8 |
| 根目录"无引用无台账"文件 | 337 | 0 |
| `PROJECT_HANDOFF.md` 行数 | 4,264 | ≤ 400（明细在 `docs/handoff/`） |
| `docs/` 顶层 md 数 | 58 | ≤ 26（核心 6 + 规则 3 + 专题 17） |
| 文档相对链接失效数 | 1（待确认）+ 13（历史存档，标注豁免） | 0 + 已标注 |
| 本地占用 | 9.3 GB | ≤ 4 GB |
| `evidence/INDEX.md` 覆盖 | 不存在 | 每个归档项 1 行 |

---

## 附录 A：`docs/` 58 份逐一处置

### A1 入口与核心（保留原位，7 份）
| 文档 | 处置 |
|---|---|
| `INDEX.md` | 重写（§5 改归档索引） |
| `ARCHITECTURE.md` | 保留 |
| `OPERATIONS.md` | 保留 |
| `DEPLOY.md` | 保留 |
| `FEATURES.md` | 保留 |
| `KNOWN_ISSUES.md` | 保留（33 KB，最需定期删已修复项） |
| `LOGIC_FREEZE.md` | 保留（规则，不可改内容） |

### A2 规则与清单（→ `docs/topics/` 或保留，3 份）
`DECK_BUILD_SIDE.md`（保留，口径）、`WEB_CHECKLIST.md`（保留，验收清单）、`QQ_OBSERVATION_PERIOD_RULES.md`（保留，硬规则）。

### A3 现行专题（→ `docs/topics/`，17 份）
| 文档 | 现行为什么还要留 |
|---|---|
| `QUERY_API.md` | 服务端总接口（27 KB，仍在扩） |
| `REPLAY_LIBRARY_20261106.md` | 录像库/客户端 v1.1–v1.6 |
| `SIDE_ANALYSIS_20261106.md` | Side 口径（11-09 还在改座位口径） |
| `CARD_MATCHUPS_20261109.md` | 单卡胜率 + 对前百 Top5（新功能） |
| `CARD_IMAGE_SUPERPRE_20261109.md` | 卡图串卡修复（机制文档） |
| `WRAPUP_CARD_CODE_IDENTITY_20261109.md` | **卡号身份/`card-equivalence.json` 的现行机制说明**，建议改名 `CARD_IDENTITY.md` 升为核心 |
| `WEB_ISSUES_20261109.md` | 剩余慢接口清单（未修完） |
| `ALERTING_AND_WAL_20261106.md` | 告警 v2 现行配置 |
| `STRESS_ANDROID_20261107.md` + `STRESS_RESULT_20261107.md` | 容量结论，建议合并为 `CAPACITY_20261107.md` |
| `BANDWIDTH_ACCESS_ANALYSIS_20261106.md` + `BANDWIDTH_P0_NGINX_GZIP_20261106.md` + `BANDWIDTH_ANDROID_PATCH_20261106.md` | 3M 带宽依据，建议合并为 `BANDWIDTH_20261106.md` |
| `WATCH_CAPACITY_20261105.md` | 观战容量 |
| `SMALL_WORLD.md` | 小世界检索口径 |
| `SERVICE_BOUNDARIES_20261105.md` | 服务边界（被引用 9 次，最高） |
| `CARD_IMAGE_AND_DEVICE_DOWNLOAD_20261106.md` | 可并入 `CARD_IMAGE_SUPERPRE` 附录 |

### A4 归档（→ `docs/archive/`，31 份；归档后仅在 INDEX §5 列名 + 一句结论）
`WRAPUP_20261106`、`WRAPUP_REPLAY_CLIENT_20261106`、`WRAPUP_DAILY_CARD_PROBABILITY_20261107`、`WRAPUP_PIE_LEGEND_20261107`、`WRAPUP_REPLAY_DECK_NAMES_20261107`、`WRAPUP_WEB_LATENCY_20261107`、`WRAPUP_MEM2G_20261108`、`WRAPUP_PLAYER_HISTORY_20261108`、`WRAPUP_CARD_REPORT_PRECOMPUTE_20261108`、`WRAPUP_MATRIX_PRECOMPUTE_20261109`、`WRAPUP_WEB_MEMORY_SIDE_INFERENCE_20261109`、`WRAPUP_QQ_BIND_SIDE_PLAYER_20261109`、`INCIDENT_2026-11-03_MEMORY`、`QUERY_API_DEPLOYMENT_20261105`、`QUERY_LATENCY_DIAGNOSIS_20261106`、`QUERY_MIGRATION_MERGE_RECOMMENDATIONS_20261105`、`QUERY_PERF_DESIGN_20261106`、`QUERY_PERF_PATCH_PLAN_20261106`、`QUERY_REPLAY_AUTH_DOWNLOAD_20261106`、`STATISTICS_PERFORMANCE_20261105`、`STATISTICS_QUERY_OPTIMIZATION_PLAN_20261106`、`STATISTICS_QUERY_FINAL_PLAN_20261106`、`WEB_PERFORMANCE_NIGHT_20261106`、`ANDROID_REPLAY_EVIDENCE_REPAIR_PLAN_20261105`、`ANDROID_SERVER_EVIDENCE_FIX_20261105`、`DEEPSEEK_SESSION_IDENTITY_HANDOFF_20261104`、`TOKEN_TASK_CACHE_CANDIDATE_20261104`、`QQ_SEND_GUARD_AND_LOGIN_EVIDENCE_PLAN_20261106`、`QQ_PROBE_DEPLOY_20261107`、`QQ_CONFIDENTIAL_AND_HINTS_20261107`、`HISTORY_README_20261102`（另加"链接已失效"标注）。

## 附录 B：根目录根文件全表
见 [`WORKSPACE_INVENTORY_20261109.csv`](WORKSPACE_INVENTORY_20261109.csv)：348 行，列 = 类型 / 名称 / 大小KB / 修改日期 / 归类 / 文档引用 / 建议处置，末段附全部顶层目录体积，可直接按"建议处置"列分批勾选。
