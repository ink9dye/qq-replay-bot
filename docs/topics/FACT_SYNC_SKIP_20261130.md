# 启动事实同步按解析版本跳过（2026-11-30）

## 结论

collector 启动时不再把窗口内 5.3 万场全部重新解析入库：库内 `stat_games.report_version` 已达到当前 `replay_analysis.VERSION` 的场次直接跳过。实测重启从 50 分钟以上降到约 3 分钟，剩余时间主要是录像目录扫描。

## 背景

- `sync_replay_facts` 的签名缓存只存在内存，重启后为空，于是逐场 `load_report()` 重新解析 `.yrp` 并写库。09:18 那次重启后持续 48 分钟、CPU 约 57%、读 15GB、写 2GB，还与保留期清理争写锁（10:00 报 `database is locked`）。
- 2026-11-30 实测：`stat_games` 53,403 条**全部** `report_version=4`，缺事实 0 条。所以“全量重导”在正常重启时没有收益。

## 改动

- `bot/store.py` 新增 `fact_versions()`：一次查询返回 `{digest: report_version}`。
- `bot/service.py::sync_replay_facts`：先取版本表，`report_version >= VERSION` 的场次跳过；缺行的（新录像）和版本落后的照常导入；`YGOPRO_FORCE_FACTS_RESYNC=1` 可强制全量重扫。
- 事实变化（新证据、重新解析）由入库与证据钩子处理；解析版本升级（`VERSION` 变化）后这些行版本落后，会在下次同步自动补导。
- 没有新增表、没有改 schema。

## 取舍

- 跳过依据是“入库版本”，不再逐文件比对 mtime/size：进程停机期间被外部工具改写、且解析版本没变的 sidecar，不会被启动同步发现。这类改写应走入库 API，或显式设 `YGOPRO_FORCE_FACTS_RESYNC=1`。
- 目录扫描（`index_existing_replays` 的 `rglob` + `resolve`）仍在，约 1 分钟；下一步可只处理新增文件，但本轮未做。

## 验证（2026-11-30 10:07 重启）

- 服务器 `py_compile`；`active_observations=0` 时重启 collector，PID 1638290 → 1646995。
- 10:08:22 `已索引 12 个本地已有录像`；10:10:05 `保留期批量清理完成，下次约 1059 分钟后（每日 03:50）`。
- 对比：09:18 重启 wchar 2.0GB、41 分钟仍未完成；本次 wchar 94MB、约 3 分钟完成。`stat_games` 53,403 条、版本全为 4、缺失 0，前后一致。
- 三服务 active，8787/8788 均 200。

## 回滚

恢复 `data/config-backups/sync-skip-20261130/{store.py,service.py}`（`ygo:ygo 644`），重启 `ygo-collector`（需同意并避开录制）。SHA16：旧 `store.py 1e34bda8b48159d9`、`service.py 50fd702dc149e1ab`；新 `cc7b19870cba16c5`、`78b14f1aacb8c059`。
