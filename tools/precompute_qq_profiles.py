#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QQ 玩家中间数据：构筑 1h、胜率/换备 24h；历史/当月不缓存。

只写 data/cache/qq-profiles/，不写业务库；资源不足/暂停标记时跳过。
构筑只算有新录像的玩家；胜率/换备按 24h 年龄补齐。
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

PAUSE_FILE = Path('/run/ygobot-batch-pause')
AVAILABLE_MIN_MB = 220
PSI_MAX = 85.0
LOAD_MAX = 5.0
BUILD_AGE = 3600.0
SECTION_AGE = 24 * 3600.0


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


def players(database):
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                 uri=True, timeout=5)) as db:
        return [row[0] for row in db.execute(
            'SELECT player FROM stat_current_top100 ORDER BY rank LIMIT 100')]


def do_build(args, database, data_dir):
    from bot import qq_profile_cache
    done = skipped = failed = 0
    started = time.monotonic()
    for player in players(database):
        if time.monotonic() - started > args.max_seconds:
            emit('build_stop', reason='max_seconds', done=done, failed=failed)
            break
        reason = guard(args.force)
        if reason:
            emit('build_skip', reason=reason, done=done, failed=failed)
            return 75
        cached = qq_profile_cache.load_build(data_dir, player, time.time(), BUILD_AGE)
        latest = qq_profile_cache.latest_record(database, player)
        if cached is not None and not args.force and latest <= float(cached.get('latest_recorded_at') or 0):
            skipped += 1
            continue
        card_started = time.monotonic()
        try:
            computed = qq_profile_cache.compute_build(
                database, Path(database).parent / 'replays', data_dir, time.time(), player)
            if computed is None:
                failed += 1
                continue
            payload, image = computed
            qq_profile_cache.save_build(data_dir, player, payload, image)
        except Exception as exc:
            failed += 1
            emit('build_error', error=type(exc).__name__)
            gc.collect()
            continue
        done += 1
        emit('build_ok', seconds=round(time.monotonic() - card_started, 2),
             bytes=qq_profile_cache._build_png(data_dir, player).stat().st_size)
        gc.collect()
    emit('build_done', seconds=round(time.monotonic() - started, 2),
         done=done, skipped=skipped, failed=failed)
    return 0


def do_winrate(args, database, data_dir):
    from bot import game_winrate, qq_profile_cache
    done = skipped = failed = 0
    started = time.monotonic()
    for player in players(database):
        if time.monotonic() - started > args.max_seconds:
            emit('winrate_stop', reason='max_seconds', done=done, failed=failed)
            break
        reason = guard(args.force)
        if reason:
            emit('winrate_skip', reason=reason, done=done, failed=failed)
            return 75
        cached = None if args.force else qq_profile_cache.load_section(
            data_dir, player, 'winrate', time.time(), SECTION_AGE)
        if cached and isinstance(cached.get('payload'), dict):
            skipped += 1
            continue
        card_started = time.monotonic()
        try:
            payload = game_winrate.collect(database, Path(database).parent / 'replays',
                                           time.time(), player)
            qq_profile_cache.save_section(data_dir, player, 'winrate',
                                          {'payload': payload}, time.time())
        except Exception as exc:
            failed += 1
            emit('winrate_error', error=type(exc).__name__)
            gc.collect()
            continue
        done += 1
        emit('winrate_ok', seconds=round(time.monotonic() - card_started, 2))
        gc.collect()
    emit('winrate_done', seconds=round(time.monotonic() - started, 2),
         done=done, skipped=skipped, failed=failed)
    return 0


def do_side(args, database, data_dir):
    from bot import qq_profile_cache, qq_side_reply
    done = skipped = failed = 0
    card_label = qq_side_reply.card_labels(data_dir)
    replay_root = Path(database).parent / 'replays'
    labels = None
    started = time.monotonic()
    for player in players(database):
        if time.monotonic() - started > args.max_seconds:
            emit('side_stop', reason='max_seconds', done=done, failed=failed)
            break
        reason = guard(args.force)
        if reason:
            emit('side_skip', reason=reason, done=done, failed=failed)
            return 75
        cached = None if args.force else qq_profile_cache.load_section(
            data_dir, player, 'side', time.time(), SECTION_AGE)
        if cached and cached.get('format') == qq_side_reply.CACHE_FORMAT and isinstance(cached.get('reply_pages'), list) and cached['reply_pages']:
            skipped += 1
            continue
        card_started = time.monotonic()
        try:
            with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                         uri=True, timeout=10)) as db:
                db.row_factory = sqlite3.Row
                db.execute('BEGIN')
                now = time.time()
                if labels is None:
                    labels = qq_side_reply.opponent_labels(db, replay_root, now)
                plan = qq_side_reply.collect(db, replay_root, now, player, labels=labels)
            if plan is None:
                failed += 1
                continue

            pages = qq_side_reply.messages(plan, card_label)
            qq_profile_cache.save_section(data_dir, player, 'side',
                                          {'format': qq_side_reply.CACHE_FORMAT, 'reply_pages': pages}, time.time())
        except Exception as exc:
            failed += 1
            emit('side_error', error=type(exc).__name__)
            gc.collect()
            continue
        done += 1
        emit('side_ok', seconds=round(time.monotonic() - card_started, 2))
        gc.collect()
    emit('side_done', seconds=round(time.monotonic() - started, 2),
         done=done, skipped=skipped, failed=failed)
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', action='store_true')
    parser.add_argument('--winrate', action='store_true')
    parser.add_argument('--side', action='store_true')
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--max-seconds', type=float, default=600.0)
    parser.add_argument('--database', default=str(ROOT / 'data' / 'bot.sqlite3'))
    parser.add_argument('--data-dir', default=str(ROOT / 'data'))
    args = parser.parse_args()
    if not (args.build or args.winrate or args.side):
        parser.error('need --build/--winrate/--side')
    database, data_dir = args.database, args.data_dir
    rc = 0
    if args.build:
        rc |= do_build(args, database, data_dir)
    if args.winrate:
        rc |= do_winrate(args, database, data_dir)
    if args.side:
        rc |= do_side(args, database, data_dir)
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
