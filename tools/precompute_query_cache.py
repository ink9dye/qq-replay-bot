# -*- coding: utf-8 -*-
"""低峰预计算查询层构筑缓存。

顺序：当前前 100 → 订阅玩家；每组按缓存文件 mtime 从旧到新（没缓存的最前）。
只写 data/query-cache/build/*.json，不改数据库、不发 QQ。
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import signal
import sqlite3
import sys
import time
from contextlib import ExitStack, closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bot.query_precompute import (MISS, cache_path, cleanup, collect_build, latest_replay_at,
                                  read_build, write_precomputed)  # noqa: E402
from bot.statistics_portal import open_readonly  # noqa: E402
from bot.statistics_quality import enable as enable_quality_filter  # noqa: E402
from bot.web_perf_metrics import measure, request_metrics  # noqa: E402

PSI_MAX = 80.0
AVAILABLE_MIN_MB = 250
LOAD_MAX = 4.0
MAX_RUNTIME_SECONDS = 5400


class BuildTimeout(RuntimeError):
    pass


def _timeout_handler(signum, frame):
    raise BuildTimeout()


def _psi_some_avg10(resource="memory") -> float:
    try:
        with open(f"/proc/pressure/{resource}", encoding="ascii") as stream:
            for line in stream:
                if line.startswith("some "):
                    return float(line.split("avg10=", 1)[1].split()[0])
    except (OSError, ValueError, IndexError):
        pass
    return 0.0


def _available_mb() -> float:
    try:
        with open("/proc/meminfo", encoding="ascii") as stream:
            for line in stream:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) / 1024.0
    except (OSError, ValueError, IndexError):
        pass
    return 1e9


def _load1() -> float:
    try:
        return float(os.getloadavg()[0])
    except (AttributeError, OSError):
        return 0.0


def _lock_handle(path):
    inherited = os.environ.get('PRECOMPUTE_LOCK_FD') if path.name == 'batch.lock' else None
    if inherited is None:
        return path.open('a')
    handle = os.fdopen(os.dup(int(inherited)), 'a')
    try:
        owned, expected = os.fstat(handle.fileno()), path.stat()
        if (owned.st_dev, owned.st_ino) != (expected.st_dev, expected.st_ino):
            raise OSError('inherited batch descriptor does not match batch.lock')
        return handle
    except BaseException:
        handle.close()
        raise


def _guards_tripped() -> str:
    from bot import precompute_state
    reason = precompute_state.background_reason()
    if reason:
        return reason
    # 2026-11-22: aligned with the other precompute jobs -- pause marker first,
    # and thresholds that this 2 GB box can actually meet (was 400MB/40/2.5,
    # which blocked every run on 11-21 and 11-22 with 0 processed).
    try:
        if Path('/run/ygobot-batch-pause').exists():
            return 'batch_pause'
    except OSError:
        pass
    psi = _psi_some_avg10()
    if psi > PSI_MAX:
        return f"psi={psi:.1f}>%d" % PSI_MAX
    io = _psi_some_avg10("io")
    if io > PSI_MAX:
        return f"io_psi={io:.1f}>%d" % PSI_MAX
    available = _available_mb()
    if available < AVAILABLE_MIN_MB:
        return f"available={available:.0f}MB<%dMB" % AVAILABLE_MIN_MB
    load = _load1()
    if load > LOAD_MAX:
        return f"load={load:.2f}>%s" % LOAD_MAX
    return ""


def _log(path: Path, message: str) -> None:
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + message
    print(line, flush=True)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as stream:
            stream.write(line + "\n")
    except OSError:
        pass


def _targets(db: sqlite3.Connection) -> list[str]:
    names = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    ordered: list[str] = []
    if "stat_current_top100" in names:
        ordered.extend(str(row[0]) for row in db.execute("SELECT player FROM stat_current_top100"))
    if "subscriptions" in names:
        ordered.extend(str(row[0]) for row in db.execute("SELECT DISTINCT player FROM subscriptions"))
    seen = set()
    result = []
    for name in ordered:
        name = str(name or "").strip()
        if name and name not in seen:
            seen.add(name)
            result.append(name)
    return result


def _stamp(data_dir: Path, player: str) -> float:
    try:
        return cache_path(data_dir, player).stat().st_mtime
    except OSError:
        return 0.0


def _register_research(config, data_dir, replay_root, remaining, log_path):
    try:
        opts = config.get("research_manifest") or {}
        if opts.get("enabled") is not True:
            return
        items = int(opts.get("budget_items", 32))
        seconds = min(float(opts.get("budget_seconds", 5)), remaining)
        if items <= 0 or seconds <= 0 or _guards_tripped():
            return
        from bot.research_manifest import RESERVE, ResearchManifest
        catalog = ResearchManifest(ROOT, data_dir=data_dir, replay_dir=replay_root,
                                   min_free_bytes=int(opts.get("min_free_bytes", RESERVE)),
                                   max_retained_mutable_bytes=int(opts.get("max_retained_mutable_bytes", 0)),
                                   resource_guard=_guards_tripped)
        result = catalog.scan(budget_items=items, budget_seconds=seconds)
        _log(log_path, f"research_manifest {json.dumps(result)}")
    except Exception as exc:
        _log(log_path, f"research_manifest_failed {type(exc).__name__}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="/opt/ygobot/config.json")
    parser.add_argument("--data-dir", default="")
    parser.add_argument("--limit", type=int, default=60)
    parser.add_argument("--timeout", type=float, default=300.0)
    parser.add_argument("--ttl-hours", type=float, default=24.0)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    config = {}
    try:
        config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        config = {}
    data_dir = Path(args.data_dir or config.get("data_dir") or "/opt/ygobot/data")
    replay_root = Path(config.get("replay_dir") or data_dir / "replays")
    quality = (config.get("statistics") or {}).get("quality_filter") or {}
    enable_quality_filter(bool(quality.get("enabled")))
    log_path = data_dir / "logs" / "query-precompute.log"
    signal.signal(signal.SIGALRM, _timeout_handler)

    try:
        os.nice(10)
    except (AttributeError, OSError):
        pass

    db_path = data_dir / "bot.sqlite3"
    try:
        db = open_readonly(db_path, timeout=3)
    except sqlite3.Error as exc:
        _log(log_path, f"db_open_failed {type(exc).__name__}")
        return 1
    with closing(db), ExitStack() as locks:
        targets = _targets(db)
        if not targets:
            _log(log_path, "no_targets")
            return 0
        # 前 100 优先；组内按缓存 mtime 从旧到新（没缓存的 mtime=0 最前）。
        names = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        top_players = set()
        if "stat_current_top100" in names:
            top_players = {str(row[0]) for row in db.execute("SELECT player FROM stat_current_top100")}
        indexed = list(enumerate(targets))
        head = sorted((item for item in indexed if item[1] in top_players),
                      key=lambda pair: (_stamp(data_dir, pair[1]), pair[0]))
        tail = sorted((item for item in indexed if item[1] not in top_players),
                      key=lambda pair: (_stamp(data_dir, pair[1]), pair[0]))
        ordered = [player for _, player in head + tail]

        if args.dry_run:
            for player in ordered[: args.limit]:
                latest = latest_replay_at(db, player)
                fresh = read_build(db, data_dir, player, latest, time.time(), allow_negative=True) is not MISS
                _log(log_path, f"dry_run player={player!r} latest={latest:.0f} fresh={fresh}")
            _log(log_path, f"dry_run_done targets={len(ordered)}")
            return 0

        for path in (data_dir / "cache" / "batch.lock", data_dir / "query-cache" / "precompute.lock"):
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                lock = locks.enter_context(_lock_handle(path))
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                _log(log_path, f"skip_lock {path.name}")
                return 75

        started = time.monotonic()
        processed = 0
        ok = skipped = failed = 0
        for player in ordered:
            remaining = MAX_RUNTIME_SECONDS - (time.monotonic() - started)
            if processed >= max(1, args.limit) or remaining <= 0:
                break
            reason = _guards_tripped()
            if reason:
                _log(log_path, f"stop_guard {reason}")
                break
            now = time.time()
            try:
                signal.setitimer(signal.ITIMER_REAL, min(max(0.1, args.timeout), remaining))
                try:
                    db.execute("BEGIN")
                    with request_metrics("build-precompute") as metrics:
                        with measure("build_cache_version_ms"):
                            latest = latest_replay_at(db, player)
                            cached = read_build(db, data_dir, player, latest, now, allow_negative=True)
                        if cached is not MISS:
                            skipped += 1
                            continue
                        processed += 1
                        payload = collect_build(db, data_dir, replay_root, now, player)
                finally:
                    signal.setitimer(signal.ITIMER_REAL, 0)
                    db.rollback()
            except (BuildTimeout, sqlite3.Error, OSError) as exc:
                failed += 1
                _log(log_path, f"stop_compute {type(exc).__name__}")
                break
            ttl = 600 if payload is None else int(args.ttl_hours * 3600)
            try:
                path = write_precomputed(data_dir, player, payload, latest, ttl,
                                         snapshot_started_at=now)
                ok += 1
                _log(log_path, f"ok player={player!r} size={path.stat().st_size} metrics={json.dumps(metrics)}")
            except OSError as exc:
                failed += 1
                _log(log_path, f"write_failed player={player!r} {type(exc).__name__}")
        removed = cleanup(data_dir, 7)
        _log(log_path, f"done ok={ok} skipped={skipped} failed={failed} removed={removed} processed={processed}")
        _register_research(config, data_dir, replay_root,
                           MAX_RUNTIME_SECONDS - (time.monotonic() - started), log_path)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
