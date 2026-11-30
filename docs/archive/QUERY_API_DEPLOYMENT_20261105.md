# 查询服务端部署收尾记录

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

日期：2026-11-05。本文记录本聊天已完成的部署及验证边界，不代表收尾时再次巡检生产。

## 最终状态

服务端查询候选036d2b71e63792b8c7b92c76820bbfb589732b46已安装到生产，GitHub master已同步至该提交。安卓源码、APK及其证书信任配置未修改。

查询功能已启用，订阅写入总开关仍为关闭。原有8787分享/观战入口保留，新增独立8443 HTTPS查询入口；管理接口只允许受保护的直接回环访问。

**用户已明确说明服务器存在出入站限制。** 本机访问外网8443时出现URLError，只能说明该来源的访问校验未通过，不能据此认定服务故障、部署失败，或断言安全组未开放8443。本轮没有修改安全组、主机防火墙或来源IP放行规则，也不要求向全部公网IP开放。

| 项目 | 已记录的结果 | 结论边界 |
|---|---|---|
| 运行源码 | 21项部署后SHA一致，远程verify-deployment通过 | 文件一致；另外结合重启和接口响应确认加载 |
| 服务加载 | collector、QQ、web已重启，nginx已平滑加载；当时均active | 不是长期稳定性证明 |
| 健康检查 | 部署结束时8787、8788均200 | 不是全业务/全部录像验收 |
| 服务器内TLS查询入口 | 使用生成证书验证，/query-api/status返回401 | 未登录请求被认证拦截，符合预期 |
| 服务器内TLS管理路径 | /query-api/admin/list返回404 | 该nginx入口阻断管理路径 |
| 直接回环管理接口 | 正确管理令牌请求返回200 | 管理令牌没有输出或放入Git |
| 外网来源访问8443 | 本机两次路径请求均记录URLError | 未完成允许来源的外网端到端验收，具体原因未细分 |
| 本地查询专项 | 最终50项通过 | 未通过真实QQ发送或正式设备登录补作验收 |
| 相关广回归 | 416项初次49异常；18项公共缓存输入缺失，补齐后通过；另31项原候选同现 | 历史失败未扩成新修复任务；未宣称全量全绿 |
| 管理页面 | JS语法检查通过 | 浏览器工具初始化超时，真实点击未完成 |

## 本次加入和保留的内容

- 加入独立查询认证库、一次性激活码、access/refresh轮换、QQ私聊“开通查询”，以及前百、玩家积分/历史/构筑、单卡、搜索、饼图、录像和本人订阅接口。
- 加入必要管理接口/UI、query配置、独立nginx TLS模板及证书生成脚本。
- 保留每设备观战令牌、worker绑定、任务生命周期、身份确认、小世界及冻结规则；部署包含此前7930ab0候选的令牌/查询缓存依赖。
- 补选卡命令入口及构筑卡名附加回调；未引入附件room_lost派发算法，未调整命名/Side参数或借机修复安卓旁证。
- 查询验证码、刷新并发、用户间链接缓存隔离和真实Store订阅方法等合入兼容问题已修正。

接口路径、输入、错误码、权限及配置契约见候选中的[QUERY_API.md](../../.tmp-ops/query-merge-20261105/docs/QUERY_API.md)。GitHub源码见[已部署提交](https://github.com/ink9dye/qq-replay-bot/commit/036d2b71e63792b8c7b92c76820bbfb589732b46)。

## 部署过程与授权

最初一次activation-check发现6个已认领任务，按项目约定先备份并暂存，没有循环等待。用户随后明确表示可以直接部署，并再次要求“现在部署”，本次才按该明确例外在任务未排空时切换。已保存切换前任务上下文，不猜旧任务令牌代次；未逐局核验既有任务的补传，不能宣称切换对在录任务零影响或无遗漏。

第一次切换在TLS连接检查阶段遇到ConnectionRefused，脚本自动回滚。补上nginx平滑加载后的短时、有上限就绪等待后，第二次部署成功。两次结果均保留，未把首次失败记为成功。

本轮额度共享读数从25%到最后64%，约增加39个百分点，接近用户授权的40个百分点；不能精确归因到单一聊天。用户随后要求只做文档收尾，本次没有新增线上诊断、功能开发、网络放行、重启或自动任务。

## 文件、配置和备份位置

| 用途 | 位置 |
|---|---|
| 本地源码候选 | .tmp-ops/query-merge-20261105，提交036d2b7 |
| 本地交付包 | exports/query-server-candidate-20261105.zip |
| 部署清单 | exports/query-server-candidate-20261105/manifest.json；30项包含测试/文档/模板，实际安装21项运行文件 |
| 生产源码 | /opt/ygobot |
| 切换前备份 | /opt/ygobot/data/config-backups/query-server-20261105-036d2b7 |
| 服务器暂存与结果 | /tmp/query-server-20261105-036d2b7 |
| 真实配置 | /opt/ygobot/config.json，含query段，权限600；不在交付包/Git中 |
| 查询认证库 | /opt/ygobot/data/query-auth.sqlite3 |
| 新nginx配置 | /etc/nginx/conf.d/ygobot-query.conf |
| TLS证书及私钥 | /etc/nginx/ssl/ygobot-query.crt、ygobot-query.key；私钥600，未离开服务器 |
| 导出公钥证书 | exports/query-server-candidate-20261105/ygobot-query.crt |

证书为自签IP证书，调用方需显式信任该证书。不能把公网访问许可与证书信任混为一谈；本次没有替半成品安卓工程配置该信任，也不建议通过关闭证书校验接入。

## 回滚依据

如后续确需回滚，先核新变更和任务状态，再依据备份及manifest恢复受影响源码、config-before-activation.json和原nginx配置，移除本次新增的nginx查询入口后先nginx -t，再按授权重载/重启。不能拿旧备份覆盖其他聊天后来产生的新改动。

新增查询认证库、任务归属账本及兼容新增表应保留留证；不删除录像、事实库、SQLite WAL/SHM，不以删除数据解决回滚问题。回滚或关闭查询入口不会自动恢复本次切换前的内存任务板，也不能假定客户端补传已全部完成。

## 未完成项与续跑边界

1. 如需外部设备使用8443，先核预期调用来源是否应获许可，再按现有最小来源范围核对网络规则；仅从允许来源验证。未经新的明确需求，不自行放宽到全公网。
2. 对获准来源分别确认TCP连通、TLS证书信任和接口认证。现有证据没有区分安全组、主机防火墙、本机代理或TLS问题，不能先认定其中某项为根因。
3. 管理UI真实点击、QQ本人开通、正式设备端到端和在录切换后的补传仍待验收；不因HTTP健康成功替代这些验收。
4. 安卓旁证、假名录像查询等问题按各自专项文档继续，不能与本次查询部署混算为已修复。

本文不创建自动任务，不承诺后台持续监测或自动续跑。用户要求本次收尾后，保留已部署状态和现有网络限制。

## 证据索引

统一目录：workflow-results/query-migration-comparison-20261105/。

- query-final-tests.json：最终查询专项及对应指纹、日志。
- merge-test-result.json、baseline-comparison.json、environment-corrected-result.json：广回归与基线/输入差异。
- deploy-preflight.json、deploy-backup.json、deploy-staging-result.json：首次阻塞、备份及暂存验证。
- activation-first-rolled-back.json：首次切换失败及自动回滚。
- activation-result.json：最终安装、重启和服务器内接口检查。
- production-source-verification.json：远程verify-deployment的21项源码结果。
- public-tls-check.json：本机外网访问未通过的原始结果。

最新续跑入口仍为[PROJECT_HANDOFF.md](../../PROJECT_HANDOFF.md)，不得用较早“候选未部署”或“在录待加载”的历史段落覆盖最终状态。

## 2026-11-06 更新：外网 8443 已放行

- 08:13 前外网超时的根因是**阿里云安全组未放行 8443**，不是 nginx/服务：nginx 8443 正常监听、主机无防火墙、tcpdump 抓不到外部 SYN。
- 用户给安全组 `sg-2zeeo98na5xbmuxgdk3n` 增加入方向 TCP `8443/8443`、源 `0.0.0.0/0` 后恢复；`08:13:27` 起 nginx 记录 `MoeCardQuery/1.3` 的 `POST /query-api/login 200`、`GET /query-api/top100 200`、`GET /query-api/subscriptions 200`。
- 手机开 VPN 时的 `SSLHandshakeException: connection closed` 是 VPN 本地代理先接下 TCP、连不到服务器再断开造成的假象；关 VPN 后表现为正常超时。
- 8443 现对全网开放，登录仍需 QQ + 一次性激活码；后续可考虑限速或来源白名单。安卓 v1.3 未改。
