# 组合改名的两条速度（2026-11-15，已部署并推送）

> 一句话结论：**改名只立刻改「页面正在展示」的那几十副，其余几百副历史构筑进持久队列，由后台在机器空闲时按批追；全量重算不再有任何"立刻完成"的通道。**
> 提交 `1c942fb`（master 已 push，ls-remote 一致）；备份 `data/config-backups/rename-tier-20261115-1955/`。

## 1. 起因

上一版把「改名 = 立刻重算所有名字含该字段的构筑」当成默认（线上 820 副、183 秒）。用户提出：
**这类全量的事都不急、慢慢改；只有前端页面相关的才立刻改。**

先量了一下影响面（线上只读实测，`地机ftk` 820 副）：

| 口径 | 副数 |
|---|---|
| 名字含该字段的总量 | 820 |
| 其中「每人最新一场」 | 29 |
| 其中「前百名册/饼图」 | 2 |
| 前两者并集（页面正在展示） | **31** |
| 剩下的历史构筑 | **789** |

也就是说 96% 的工作量花在页面上根本看不到的构筑上，还要在录制高峰抢 CPU。

## 2. 改法（三条通道，按"急不急"分）

| 通道 | 触发 | 节奏 | 覆盖 |
|---|---|---|---|
| ① 立刻改 | 网页「组合编辑」改名保存 | 后台线程，100 副/批，几十秒 | 前端口径构筑（`visible_builds`） |
| ② 慢速队列 | ①剩下的构筑写进 `stat_naming_queue` | 空闲 200 副/2 分钟；忙时 50 副/30 分钟 | 历史构筑，持久化、重启不丢 |
| ③ 全量重算 | 改阈值/改系列归属/卡库变化 | 同 ②，但清单来自版本串比对 | 全站 latest 构筑 |

代码落点：

- `bot/series_naming.py`
  - `RENAME_FRONT_DAYS = 3`：多久算"前端还在展示"。
  - `visible_builds()`：`latest_builds`（每人最新一场）∪ `scope_builds('top100')`（名册/饼图口径）∪ 近 3 天有对局的构筑。
  - `queue_builds/queued_builds/drop_queue`：慢速队列读写，只认还存在的构筑（join `stat_builds`）。
  - `rename_builds()`：把 `rename_targets` 的结果切成 front/rest，front 立刻重算，rest 入队；返回 `total/front/changed/queued`。
- `bot/statistics_facts.py`：SCHEMA 新增 `stat_naming_queue(fingerprint PK, reason, queued_at)`，随 `initialize()` 自动建表，无需手工迁移。
- `bot/store.py`：`queued_naming_builds(limit)` / `drop_naming_queue(builds)` 薄封装。
- `bot/service.py`：`maintain_series_names` 每轮先把队列里最早的 200 副插到 backlog 前面，消费完 `drop_naming_queue`；空闲/忙时节奏不变（200 副 或 50 副）。
- `bot/series_naming_admin.py`：改名日志改成
  `改名完成 A → B：共 N 副，前端页面立刻改 X 副（实际改名 Y 副），其余 Z 副进慢速队列由后台空闲时重算`。

## 3. 验证

- 本机 `tests/test_naming_chunk_refresh.py` **7/7**，新增两项：
  - `test_rename_defers_builds_the_pages_are_not_showing`：`visible=set()` 时一副都不改、全部入队；后台按批处理后名字才变、队列清空；
  - `test_rename_immediately_fixes_builds_visible_on_pages`：同一批里页面上的那副立刻改，另一副留在队列。
- 服务器 Python 3.12 同文件 **7/7**。
- 线上部署：备份 5 文件 → 上传 → `py_compile` 通过 →（`active_observations=0`，QQ/NapCat 未动）重启 `ygo-web` + `ygo-collector` → 三服务 active、`/health` 200、`stat_naming_queue` 表已建。
- 队列消费实测（线上真库）：插 1 条 self-test 行 → `queued_naming_builds` 取出 → `name_series_builds` 重算 → `drop_naming_queue` 归零；日志 `组合命名维护失败` 计数 **0**。
- 提交 `1c942fb`，远端一致。

## 4. 回滚

```bash
cp -p /opt/ygobot/data/config-backups/rename-tier-20261115-1955/*.py /opt/ygobot/bot/
chown ygo:ygo /opt/ygobot/bot/*.py && cd /opt/ygobot && python3 -m py_compile bot/{series_naming,series_naming_admin,store,service,statistics_facts}.py
systemctl restart ygo-web ygo-collector   # 需授权
```
回滚后退回「改名即全量重算 820 副」的旧行为。`stat_naming_queue` 表留着无害（旧代码不读它）。

## 5. 遗留

1. `card-series-reference.json` 的摘要仍未进版本串：**改系列归属（加卡/删卡）仍需一次全量重算**，会走通道 ③ 慢慢追。
2. 队列无 TTL：构筑被删后行还在表里（读取时 join 过滤，不会报错也不会重算）；量级很小，暂不清理。
3. `RENAME_FRONT_DAYS=3` 是经验值：想更保守可调到 7（立刻改的量翻倍，仍远小于全量）。
