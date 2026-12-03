#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""刷新单卡胜率 200:200 人口底座（data/cache/qq-winrate-basis.sqlite3）。

只写这一个缓存文件；不写业务库。名册/分类口径与 card_winrate._matched_basis 相同：
population_scope('200','200') + eligible_views(check_files=False, annotate_series=False)。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

PAUSE_FILE = Path('/run/ygobot-batch-pause')
AVAILABLE_MIN_MB = 220
PSI_MAX = 85.0
LOAD_MAX = 5.0


def available_mb():
    try:
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) / 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def io_pressure():
    try:
        for line in Path('/proc/pressure/io').read_text().splitlines():
            if line.startswith('some'):
                return float(line.split('avg10=')[1].split()[0])
    except (OSError, ValueError, IndexError):
        return 0.0
    return 0.0


def load_average():
    try:
        return os.getloadavg()[0]
    except (AttributeError, OSError):
        return None


def guard(force=False):
    from bot import precompute_state
    reason = precompute_state.background_reason()
    if reason:
        return reason
    if force:
        return None
    if PAUSE_FILE.exists():
        return 'batch_pause'
    free = available_mb()
    if free is not None and free < AVAILABLE_MIN_MB:
        return 'memory_low %.0fMB' % free
    pressure = io_pressure()
    if pressure >= PSI_MAX:
        return 'io_pressure %.0f' % pressure
    load = load_average()
    if load is not None and load > LOAD_MAX:
        return 'load_high %.2f' % load
    return None


def emit(event, **fields):
    print(json.dumps(dict(event=event, at=round(time.time(), 3), **fields),
                     ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--schedule-if-needed', action='store_true')
    parser.add_argument('--output', default=None, help='测试输出路径')
    parser.add_argument('--database', default=str(ROOT / 'data' / 'bot.sqlite3'))
    parser.add_argument('--data-dir', default=str(ROOT / 'data'))
    args = parser.parse_args()
    if args.schedule_if_needed:
        return schedule_if_needed(args.database)
    return refresh(args.database, force=args.force, output=args.output)


def _reports_invalid(database):
    from tools.precompute_card_report import artifact_age
    cache = Path(database).parent / 'cache'
    return any(artifact_age(cache / name) is None for name in
               ('card-report-200-200-min10.json', 'matrix-200-200.json'))


def schedule_if_needed(database):
    """Advance existing dependencies from root post-steps, never build inline."""
    from bot import qq_winrate_basis
    if PAUSE_FILE.exists():
        return 0
    from tools.precompute_eligible import snapshot_compatible
    from bot.eligible_snapshot import RANK200_FILE_NAME
    now = time.time()
    if not snapshot_compatible(database, now, ('200', '200'), False, RANK200_FILE_NAME):
        units = ['ygobot-eligible-civil200.service']
    else:
        units = []
        if qq_winrate_basis.load(database, now, metadata_only=True) is None:
            units.append('ygobot-qq-winrate-basis.service')
        if _reports_invalid(database):
            units.append('ygobot-card-report-precompute.service')
    if not units:
        return 0
    try:
        subprocess.run(['systemctl', 'start', '--no-block', *units],
                       check=True, timeout=5)
    except (OSError, subprocess.SubprocessError) as exc:
        emit('basis_schedule_error', error=type(exc).__name__)
        return 0  # The original basis timer remains the fallback.
    emit('basis_scheduled', units=units)
    return 0


def refresh(database, *, force=False, output=None, only_if_needed=False):
    from bot import qq_winrate_basis
    if only_if_needed and qq_winrate_basis.load(database, time.time()) is not None:
        return 0
    reason = guard(force)
    if reason:
        emit('basis_skip', reason=reason, available_mb=available_mb(),
             psi=round(io_pressure(), 2), load=load_average())
        from bot import precompute_state
        precompute_state.write('qq-winrate-basis', 'blocked', priority='P0', reason=reason)
        return 75
    started = time.monotonic()
    from bot import precompute_state
    precompute_state.write('qq-winrate-basis', 'running', priority='P0')
    try:
        payload = qq_winrate_basis.build(database, Path(database).parent / 'replays', time.time())
        target = qq_winrate_basis.publish(database, payload, target=output)
    except Exception as exc:
        emit('basis_error', error=type(exc).__name__, detail=str(exc)[:120],
             seconds=round(time.monotonic() - started, 2))
        precompute_state.write('qq-winrate-basis', 'blocked', priority='P0', reason=type(exc).__name__)
        return 75
    emit('basis_ok', seconds=round(time.monotonic() - started, 2),
         views=payload['meta']['views'], popular=payload['meta']['popular'],
         bytes=target.stat().st_size if target.is_file() else None,
         available_mb=available_mb(), psi=round(io_pressure(), 2))
    precompute_state.write('qq-winrate-basis', 'idle', priority='P0', seconds=time.monotonic()-started)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
