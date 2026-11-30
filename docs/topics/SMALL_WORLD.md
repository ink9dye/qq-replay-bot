# 小世界 YDK 网页：使用与维护

本功能于 **2026-11-04 12:32（北京时间）**加载到生产 `ygo-web`。本文维护功能说明与部署记录；全项目最新运行状态仍以 [PROJECT_HANDOFF.md](../../PROJECT_HANDOFF.md) 顶部为准。

## 使用方式

1. 打开有效的统计分享网页，在顶部导航点击“小世界”。原有统计链接的有效期和权限继续适用。
2. 点击“选择 YDK 文件”，或展开“粘贴 YDK 内容”后点击“分析卡组”。“试用示例”可用于熟悉页面。
3. 在“牌组里的检索路径”选择手牌怪兽和目标怪兽，查看已有中转及每一段唯一相同的参数。
4. 在“推荐加入的中转卡”查看新候选；可指定“重点检索目标”、展开“连接详情”，或点击“显示更多”。每次显示20项。

YDK只在当前浏览器内读取和计算，不上传、不保存。服务器只提供公开卡片参数；没有卡组上传接口、保存接口或对应QQ小世界命令。

## 输入与计算口径

- 文件导入接受不超过64KB的 `.ydk`；粘贴内容同样受长度限制。识别 `#main`、`#extra`、`!side`，支持BOM与常见换行；重复分区、无效卡号或缺少有效主卡会报错。
- 分区上限为主卡60、额外15、Side15。允许不足40张的局部卡表分析，不代表构筑合法。
- 只分析主卡中的怪兽，融合、同调、超量、连接和衍生物排除；魔法、陷阱、额外和Side只显示忽略数量。
- 未知主卡号跳过并提示结果可能不完整；没有可分析怪兽时不生成结果。
- 按归一化卡名及五项参数合并同名异画，展示投入张数；这不是对所有规则同名关系的裁定。
- 每一段都要求**种族、属性、等级、攻击力、守备力中恰好一项相同**。未知参数不视作相同；灵摆等级取CDB等级字段低8位，负攻击力或守备力按未知处理。
- 既有中转只从导入主卡怪兽中找；新增候选从服务器卡库的主卡怪兽中找，排除已投入身份与重复异画。指定重点目标时，候选必须与该目标直接连接。
- 覆盖率按不同怪兽的起点与目标组合计算，包含同名另一张的理论情形，投入张数不加权。推荐按加入一种候选后的理论覆盖降序，再按直接连接数降序、卡号升序排列。它不是起手概率，也不验证手牌/牌组剩余张数、当前禁限表或对局效果限制。

算法参考 [KennethJAllen/ygo-small-world](https://github.com/KennethJAllen/ygo-small-world)，用浏览器位集合实现两步可达及候选评分，保留 [MIT许可](../../.tmp-ops/small-world-web/licenses/ygo-small-world-MIT.txt)。

## 模块与数据流

| 文件或路由 | 职责 |
|---|---|
| `bot/small_world.py` | 只读本地 `cards.cdb` 与 `expansions/*.cdb`，基础库优先，扩展补缺 |
| `bot/small_world_engine.js` | YDK解析、身份合并、五参数连接、覆盖与推荐评分 |
| `bot/statistics_small_world.html/js/css` | 导入、选择路径、候选表格、错误提示与窄屏布局 |
| `bot/statistics_portal.py` | 复用owner鉴权，新增页面、资产及卡参数GET接口 |
| `bot/statistics_nav.js` | 在现有统计导航增加“小世界”并标记当前页 |
| `/statistics/small-world` | 页面入口 |
| `/statistics/api/small-world-cards` | 紧凑卡参数JSON；沿用统计页面鉴权 |

卡库位置沿用 `data/card-library.json` 指定的本地路径，缺省指向项目 `ygopro`。服务端按需读取公开卡库，使用独立非阻塞锁，繁忙返回429，卡库失败返回503；不占统计事实计算锁，不查询事实库，不增加服务端常驻全库缓存。浏览器在当前页面内复用已读取的参数，切换重点目标在浏览器重新计算。

公开请求沿既有链路 `nginx:8787 → collector:8789（校验分享token）→ web:8788`。此次只加载 `ygo-web`；collector进程内的兜底portal没有重新加载。无需为该工具中断录制或重启QQ，也未改变冻结中的卡图、构筑、Side、排序或命名策略。

## 部署及回滚

源码提交为 `b6d7e60`，基线 `af1632a`，源码保留在隔离副本 `.tmp-ops/small-world-web`；尚未合入主仓库、未push。部署包为 [exports/small-world-web](../../exports/small-world-web/manifest.json)，清单含8个生产文件及逐文件部署前后SHA256。

已执行：重新暂存 → 核对原摘要 → 备份旧文件 → 安装并设属主 `ygo:ygo` → Python编译 → `verify-deployment`核摘要 → 只重启一次 `ygo-web` → 实际HTTP及健康检查。启动瞬间一次health为000，启动完成后200，未再次重启。

生产备份目录：`/opt/ygobot/data/config-backups/small-world-web-20261104-123147`，包含原 `bot/statistics_portal.py`、`bot/statistics_nav.js` 及本轮清单。新模块原本不存在。

**后续部署须合并：**29ee5cd提速包在本次部署时仍未加载。若它或其他候选包含portal/nav，先核对最新生产摘要并保留本功能路由、卡库独立锁与导航，禁止用旧整文件覆盖。反向合并到主仓库也应保留其他会话改动，再按实际文件规划测试。

需要回滚时，先核对当前摘要是否仍匹配本轮 `after`，有新改动则先备份并合并；恢复上述两个旧文件、设置属主、编译，再按项目约定取得重启同意后只重启web，复核health和旧页面。新增模块可以保留，旧路由不会引用。无需恢复数据库或修改认证配置；本轮没有执行回滚。

## 验收与证据

以下均为此前已执行结果，本次收尾只核对本地证据，不称本轮重新跑过测试或生产巡检。

| 验收层次 | 结果及边界 |
|---|---|
| 新增用例 | Python5项、JavaScript7项通过，含位集合评分与矩阵公式对照 |
| 全量回归 | 候选621项，38失败/19错误；基线616项，37失败/39错误；按测试身份比较无新增失败/错误ID，不称全量通过 |
| 静态/部署检查 | Python编译、JS语法、diff空白检查及8文件摘要核对通过；摘要不单独证明进程加载 |
| 本地真实浏览器 | 导入YDK、重复投入、额外/Side排除、目标切换、推荐详情/更多、无效输入、未知卡号、token路径重写已验；390px无横溢出，console无error/warn |
| 生产实际运行 | 页面、三份专用资产、导航、卡参数API均200；卡参数15162张，JSON825309字节；8787/8788健康200，三服务active |
| 生产公开浏览器 | **待补**：验收时未找到剩余有效期超过5分钟的现有分享token；没有自行签发token或发送QQ测试消息 |
| 其他角色 | collector兜底portal尚未加载；未重启collector/QQ，不将它们算作已加载本功能 |

关键证据：

- [测试汇总](../../exports/small-world-web/validation.json)、[最终回归](../../workflow-results/small-world-web-final-run.json)、[基线比较](../../workflow-results/small-world-web-test-comparison.json)、[JS用例](../../workflow-results/small-world-web-engine-tests.txt)。
- [本地桌面截图](../../workflow-results/small-world-web-preview.jpg)、[窄屏截图](../../workflow-results/small-world-web-mobile.jpg)。截图为本地隔离预览，不是生产截图。
- [生产安装和摘要](../../workflow-results/small-world-web-install-20261104.txt)、[生产页面与API](../../workflow-results/small-world-web-live-20261104.txt)、[生产健康快照](../../workflow-results/small-world-web-health-20261104.txt)。

待后续补做的公开页验收：使用正常取得的有效统计链接，点击顶部“小世界”，导入示例YDK，切换目标并打开推荐详情，确认资产/API保持token前缀且页面无错误；通过后只更新真实结果，不借此新增令牌、QQ消息或自动任务。生产部署和文档收尾已完成，公开浏览器验收、主仓库合并及collector兜底加载仍按上述边界保留。
