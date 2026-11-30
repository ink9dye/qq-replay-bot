# 网页改动自检准则（2026-11-02 起强制执行）

这份清单是因为多次“改完直接上线 → 页面卡死/按钮点不动”补出来的。以后任何 `bot/statistics_*.html`、`*.js`、`statistics_portal.py` 的网页改动，必须逐条过。

## 1. 改代码
- **禁止用 PowerShell/命令行字符串替换直接改内联 JS**。这次 `const r=const op=` 就是这么来的。
- 优先把逻辑放进独立 `.js` 文件；必须改内联脚本时，用 Python 补丁脚本 + 改完 `git diff` 人工看一遍。
- 一次只改一个功能点，不把“命名/拖拽/饼图/缓存”混在同一个大补丁里。

## 2. 每次必做静态检查
- 抽出页面里所有内联 `<script>`，至少做一次 JS 语法检查；没有 Node 就用 headless Edge 打开页面并抓 `Uncaught SyntaxError`。
- 检查所有 `$('id')` / `getElementById('id')` 在 HTML 里存在；删了 `#gIncludes` 就必须同步删引用。
- 检查重复函数名、重复 `const`、未定义变量。
- 检查 `fill="none"` 的可点击 SVG path：必须显式 `pointer-events="all"`，否则只有描边能点。

## 3. 每次必做真实浏览器验收
- 本地起服务，用 Edge headless 至少验证：
  - 页面无 `Uncaught`/`SyntaxError`/`ReferenceError`；
  - 目标 Tab 能打开（如 `#combo` 后 `#panelCombo` 必须可见）；
  - 卡片搜索能输入并出候选；
  - 拖拽/点击/删除至少模拟一次；
  - 截图保存到 `evidence/`。
- 只截图不点，不算验收。

## 4. 性能门禁
- 记录接口冷/热耗时：页面 HTML < 0.5s；列表 API 冷 < 2s、热 < 0.5s。
- 公开 8787 的统计查询和录制抢 GIL，冷查询可能 10s+；改接口后要分别测 8787 和 8788。
- 加缓存时必须写明粒度（30s/300s）、失效条件和数据陈旧上限。

## 5. 部署顺序
1. 本地浏览器验收通过；
2. `py_compile`；
3. 备份线上文件（`.bak-时间`）；
4. `scp` + `chown ygo:ygo`；
5. 重启对应服务；
6. `curl` 页面/API + 浏览器复验；
7. 只提交本次文件，`git push`。
任何一步失败先回滚，再排查。

## 6. 线上问题排查顺序
- 先量：ping、`uptime`、`free`、`capture-status`、页面/API `time_total`。
- 区分：网络 RTT、HTML 加载、API 查询、JS 报错、浏览器缓存。
- 不先改代码；先用数据定位。

## 7. 界面约定
- 一个控件只承担一个职责：搜索框不兼任“必要/可选”选择，移动用拖拽。
- 全局样式必须限定作用域（如 `.memberlist button`，不要 `div` 全量）。
- 删除/移动等破坏性操作要二次确认，后端原子完成，不能拆成两个请求。
- 删除组要同时处理：配置项、includes 引用、exception_order、ignore_fields。

## 8. 收尾
- 更新 [`CURRENT_STATE.md`](CURRENT_STATE.md) 的现状/版本、对应专题，以及 `PROJECT_HANDOFF.md` 的滚动一条；不要往 INDEX 追加新闻。
- 明确写出“已验证/未验证”，不把计划中的验收写成已完成。

## 9. 反向代理/URL 规则（2026-11-02 补）
- 公开 `/stats/<token>/...` 由 collector 校验 token 后转发到 `ygo-web` 8788；统计查询必须在 ygo-web 进程，不允许再回退到 collector 进程内查库（会和录制抢 GIL）。
- 转发前必须重新百分号编码：`quote(upstream, safe='/?&=%:')`。`share.py` 会先 `unquote`，直接拿中文路径请求 `urllib` 会抛异常、连接被关闭，前端只看到 `Failed to fetch`。
- 代理层所有异常必须返回明确状态码，不能让它冒泡到 socket 处理器把连接关掉；否则浏览器只显示 `Failed to fetch`，无法定位。
- 改完必须用**中文组名/玩家名**各测一次 GET 详情和 POST 保存，不能只测 ASCII 路径。
- 公开页 `Failed to fetch` 优先查：代理是否断开、路径编码、ygo-web 是否 active、cookie 是否有效；不要先怀疑前端。

## 10. 这次踩过的具体坑（禁止重犯）
1. 用 PowerShell 字符串替换改内联 JS，产生 `const r=const op=`，整页脚本解析失败，页面永远“正在读取…”。
2. 同一批替换把 `$('groupDialog').close()` 写成 `$('\groupDialog.close()`，公开页再次全挂。
3. 只看本地文件/截图，没有解析**线上实际返回的 HTML**；结果线上一直是旧错误脚本。
4. 用卡图铺扇区时点击路径写成 `fill="none"`，扇区只有描边能点，外环筛选完全失效。
5. 把“必要/可选”做成搜索框旁的下拉，挤坏搜索框；正确做法是搜索只加必要卡，拖拽切可选。
6. 接上代理后没有测中文路径，组合详情报 `Failed to fetch`。

强制动作：
- 每次改完，先 `curl` 线上实际 HTML，抽出 `<script>`，用浏览器 `new Function(src)` 或等价解析器确认 `JS_OK`；
- 再 headless Edge 打开线上 URL，截图并确认状态区不再是“正在读取”、目标 Tab 可见；
- 最后才报告完成。

## 11. 数据库锁/维护窗口（2026-11-02 补）
- 批量命名、`wal_checkpoint(TRUNCATE)`、大范围统计查询都不要在录制中执行；它们会拿 SQLite 写锁/checkpoint 锁，collector 重启时直接报 `database is locked`。
- 出现 collector 反复重启且日志是 `database is locked`：
  1. `pgrep -af 'bot.series_naming|wal_checkpoint|python3 -'` 找挂起的读/checkpoint 进程；
  2. `fuser -v /opt/ygobot/data/bot.sqlite3` 看锁持有者；
  3. 杀掉挂起的临时读/checkpoint（不要杀 ygo-collector/ygo-web/ygo-qq），再 `systemctl restart ygo-collector`；
  4. 用 `sqlite3 ... 'select revision from stat_classification_state;'` 快速确认可读，再决定是否 `quick_check`。
- 命名 CLI 必须加 `timeout`，不要让它无限等锁。
