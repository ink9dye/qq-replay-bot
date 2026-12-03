"""Budgeted official-rank refresh using the shared rank cache and batch scheduler.

Completed checks survive pauses. Failed checks never renew an old rank timestamp.
"""
import argparse
import json
import os
import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def guard(minimum=250):
    from bot import precompute_state
    reason = precompute_state.background_reason()
    if reason:
        return reason
    if Path('/run/ygobot-batch-pause').exists():
        return 'batch_pause'
    try:
        available = next(int(line.split()[1]) // 1024 for line in
                         Path('/proc/meminfo').read_text().splitlines()
                         if line.startswith('MemAvailable:'))
        if available < minimum:
            return 'memory_low'
        pressure = Path('/proc/pressure/io').read_text().split('avg10=')[1].split()[0]
        if float(pressure) >= 80:
            return 'io_pressure'
        if os.getloadavg()[0] > 4:
            return 'load_high'
    except (OSError, AttributeError, ValueError, StopIteration, IndexError):
        pass
    return None


def pending(players, known, now, max_age):
    todo = [name for name in players if name not in known or now-known[name][1] >= max_age]
    return sorted(todo, key=lambda name: (
        0 if name in known and 0 < known[name][0] <= 250 else 1,
        known.get(name, (0, 0))[1], name))


def run_batch(data_dir, todo, fetch, *, max_seconds=120, limit=100, workers=2,
              pressure=guard, clock=time.monotonic):
    """Bound submissions, persist successes, stop between small network batches."""
    from bot.statistics_rank_cache import update
    started = clock()
    planned = todo[:limit] if limit else todo
    done = attempted = 0
    reason = None
    width = max(1, min(2, workers))
    with ThreadPoolExecutor(max_workers=width) as pool:
        for offset in range(0, len(planned), width):
            reason = pressure()
            if reason or clock()-started >= max_seconds:
                reason = reason or 'max_seconds'
                break
            jobs = {}
            for name in planned[offset:offset+width]:
                checked = time.time()
                jobs[pool.submit(fetch, name)] = (name, checked)
            values = {}
            for future, (name, checked) in jobs.items():
                attempted += 1
                try:
                    rank = future.result()
                    if type(rank) is int and rank >= 0:
                        values[name] = (rank, checked)
                except Exception:
                    pass
            if values:
                for checked in sorted({value[1] for value in values.values()}):
                    update(data_dir, {name:rank for name,(rank,at) in values.items() if at==checked}, checked)
                done += len(values)
    remaining = len(todo)-done
    if reason is None and remaining:
        reason = 'batch_limit' if attempted == len(planned) and done == attempted else 'fetch_failed'
    return dict(done=done, attempted=attempted, remaining=remaining,
                reason=reason, seconds=round(clock()-started, 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='/opt/ygobot')
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--max-age-hours', type=float, default=1)
    parser.add_argument('--min-available-mb', type=int, default=250)
    parser.add_argument('--max-seconds', type=float, default=120)
    parser.add_argument('--limit', type=int, default=100)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    from bot import precompute_state
    from bot.arena_profile import fetch_profile, parse_profile
    from bot.statistics_rank_cache import load
    root = Path(args.root); data_dir = root/'data'
    with closing(sqlite3.connect((data_dir/'bot.sqlite3').resolve().as_uri()+'?mode=ro', uri=True)) as db:
        roster = {str(r[0]).strip() for r in db.execute('SELECT player FROM stat_current_top100')}
        players = {str(r[0]).strip() for r in db.execute('SELECT DISTINCT v.player FROM stat_views v '
                   'JOIN stat_games g ON g.digest=v.digest WHERE g.expires_at>?', (time.time(),))}-roster
    todo = pending(players, load(data_dir, time.time()), time.time(), args.max_age_hours*3600)
    if args.dry_run:
        print(json.dumps(dict(todo=len(todo), budget=args.max_seconds, limit=args.limit)))
        return 0
    reason = guard(args.min_available_mb)
    if reason:
        precompute_state.write('rank-refresh', 'blocked', priority='P0', reason=reason, remaining=len(todo))
        return 75
    precompute_state.write('rank-refresh', 'running', priority='P0', total=len(todo))
    def fetch(name):
        started = time.time()
        return parse_profile(fetch_profile(name), name, started)['rank']
    result = run_batch(data_dir, todo, fetch, max_seconds=args.max_seconds,
                       limit=args.limit, workers=args.workers,
                       pressure=lambda: guard(args.min_available_mb))
    precompute_state.write('rank-refresh', 'blocked' if result['remaining'] else 'idle',
                           priority='P0', reason=result['reason'], remaining=result['remaining'],
                           total=len(todo), seconds=result['seconds'], extra={'completed':result['done']})
    print(json.dumps(result), flush=True)
    return 75 if result['remaining'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
