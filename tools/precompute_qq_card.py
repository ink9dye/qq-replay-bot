#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QQ 卡片中间数据：前百人口快照 / 前 50 卡胜率档案。

快照只读业务库，写 data/cache/qq-card-snapshot.json.gz；胜率档案写
data/cache/qq-card-winrate/<code>.json.gz。资源不足或暂停标记存在时整轮跳过，
保留上一版；单实例由 systemd flock 保证。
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
    row = dict(event=event, at=round(time.time(), 3), **fields)
    print(json.dumps(row, ensure_ascii=False), flush=True)


def snapshot(args, database, data_dir):
    from bot import precompute_state, qq_card_cache
    if not args.force:
        meta = qq_card_cache.snapshot_meta(database)
        if meta and isinstance(meta.get('built_at'), (int, float)):
            age = time.time() - float(meta['built_at'])
            current = qq_card_cache.current_roster_members(database)
            if (0 <= age < args.min_age and len(current) == 100
                    and tuple(meta.get('roster_members') or ()) == current):
                emit('snapshot_fresh', age=round(age, 1))
                return 0
    reason = guard(args.force)
    if reason:
        precompute_state.write('qq-card-snapshot', 'blocked', priority='P0', reason=reason)
        emit('snapshot_skip', reason=reason, available_mb=available_mb(),
             psi=round(io_pressure(), 2), load=load_average())
        return 1
    precompute_state.write('qq-card-snapshot', 'running', priority='P0')
    started = time.monotonic()
    meta = qq_card_cache.build_snapshot(database, data_dir, time.time(), limit=args.limit)
    if args.output:
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        qq_card_cache._atomic_gzip(target, meta)
    else:
        target = qq_card_cache.write_snapshot(database, meta)
    precompute_state.write('qq-card-snapshot', 'idle', priority='P0',
                           seconds=time.monotonic() - started)
    emit('snapshot_ok', seconds=round(time.monotonic() - started, 2),
         people=len(meta['people']), builds=len(meta['copies']),
         views=meta['views'], top_codes=len(meta['top_codes']),
         bytes=target.stat().st_size if target.is_file() else None,
         available_mb=available_mb(), psi=round(io_pressure(), 2))
    return 0


def _expanded_codes(database, meta, now):
    """前百快照卡号 + 前 200 内战有效构筑里出现的全部主卡卡号（按出现构筑数排序）。"""
    codes = [int(code) for code in (meta.get('top_codes') or [])]
    seen = set(codes)
    try:
        from bot import qq_winrate_basis
        snapshot = qq_winrate_basis.load(database, now)
    except Exception:
        snapshot = None
    rows = (snapshot or {}).get('rows') or []
    if not rows:
        return codes
    builds = sorted({row['build'] for row in rows})
    counts = {}
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                 uri=True, timeout=5)) as db:
        for start in range(0, len(builds), 400):
            chunk = builds[start:start + 400]
            marks = ','.join('?' for _ in chunk)
            for code, count in db.execute(
                    'SELECT code,COUNT(*) FROM stat_build_cards WHERE partition=? '
                    'AND build IN (' + marks + ') GROUP BY code', ['main', *chunk]):
                counts[int(code)] = counts.get(int(code), 0) + int(count)
    for code in sorted(counts, key=lambda item: (-counts[item], item)):
        if code not in seen:
            seen.add(code)
            codes.append(code)
    return codes


def _fresh_archive(qq_card_cache, database, code, now):
    item = qq_card_cache._load_winrate(qq_card_cache.winrate_path(database, code))
    if not item:
        return False
    built = item.get('built_at')
    payload = item.get('payload')
    return (item.get('version') == qq_card_cache.VERSION
            and isinstance(item.get('payload20'), dict)
            and isinstance(payload, dict)
            and payload.get('schema') == 2
            and isinstance(built, (int, float))
            and 0 <= now - float(built) <= qq_card_cache.WINRATE_MAX_AGE)


def winrate(args, database, data_dir):
    from bot import card_winrate, precompute_state, qq_card_cache
    import copy as _copy
    meta = qq_card_cache.snapshot_meta(database)
    if not meta or not meta.get('top_codes'):
        emit('winrate_skip', reason='snapshot_missing')
        return 1
    codes = _expanded_codes(database, meta, time.time())
    if args.only_code:
        codes = [int(args.only_code)]
    backlog = [code for code in codes if not _fresh_archive(qq_card_cache, database, code, time.time())]
    precompute_state.write('qq-card-winrate', 'running', priority='P1',
                           total=len(backlog), remaining=len(backlog))
    started = time.monotonic()
    done = skipped = failed = 0
    for code in codes:
        if time.monotonic() - started > args.max_seconds:
            precompute_state.write('qq-card-winrate', 'blocked', priority='P1',
                                   reason='max_seconds', total=len(backlog),
                                   remaining=len(backlog) - done,
                                   seconds=time.monotonic() - started)
            emit('winrate_wait', reason='max_seconds', done=done, failed=failed)
            return 75
        reason = guard(args.force)
        if reason:
            precompute_state.write('qq-card-winrate', 'blocked', priority='P1',
                                   reason=reason, total=len(backlog),
                                   remaining=len(backlog) - done,
                                   seconds=time.monotonic() - started)
            emit('winrate_wait', reason=reason, done=done, failed=failed)
            return 75
        now = time.time()
        # 档案含 payload20（安卓 limit=20 用）且未过期即跳过；缺 payload20 时补算。
        item = qq_card_cache._load_winrate(qq_card_cache.winrate_path(database, code))
        if item is not None and not args.force:
            built = item.get('built_at')
            if (item.get('version') == qq_card_cache.VERSION
                    and isinstance(item.get('payload20'), dict)
                    and isinstance(item.get('payload'), dict)
                    and item['payload'].get('schema') == 2
                    and isinstance(built, (int, float))
                    and 0 <= now - float(built) <= qq_card_cache.WINRATE_MAX_AGE):
                skipped += 1
                continue
        card_started = time.monotonic()
        try:
            payload20 = card_winrate.collect(database, Path(database).parent / 'replays',
                                             now, code=code, limit=20)
            # QQ 端只展示 Top5：按同一筛选顺序取前缀 5 行（与 collect(limit=5) 行一致，
            # 已离线验证；notes/limit 字段 QQ 输出不使用）。
            payload5 = _copy.deepcopy(payload20)
            for section in (payload5, payload5.get('opening') or {}):
                matchups = section.get('matchups')
                if isinstance(matchups, dict):
                    rows = matchups.get('rows') or []
                    matchups['rows'] = rows[:5]
                    matchups['limit'] = 5
        except Exception as exc:
            failed += 1
            emit('winrate_error', code=code, error=type(exc).__name__)
            gc.collect()
            continue
        item_out = dict(version=qq_card_cache.VERSION, built_at=float(now),
                        code=int(code), payload=payload5, payload20=payload20)
        try:
            qq_card_cache._atomic_gzip(qq_card_cache.winrate_path(database, code), item_out)
            ok = True
        except (OSError, TypeError, ValueError):
            ok = False
        done += 1
        path = qq_card_cache.winrate_path(database, code)
        emit('winrate_ok', code=code, seconds=round(time.monotonic() - card_started, 2),
             stored=bool(ok), bytes=path.stat().st_size if ok and path.is_file() else None)
        del payload20, payload5
        gc.collect()
    precompute_state.write('qq-card-winrate', 'idle', priority='P1',
                           total=len(backlog), remaining=0,
                           seconds=time.monotonic() - started)
    emit('winrate_done', seconds=round(time.monotonic() - started, 2),
         done=done, skipped=skipped, failed=failed, total=len(codes))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--snapshot', action='store_true')
    parser.add_argument('--winrate', action='store_true')
    parser.add_argument('--limit', type=int, default=500)
    parser.add_argument('--max-seconds', type=float, default=7200.0)
    parser.add_argument('--min-age', type=float, default=3000.0,
                        help='快照年龄小于它且名册未变时跳过重建')
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--output', default=None, help='快照输出路径（测试用）')
    parser.add_argument('--only-code', type=int, default=None, help='只算一张卡（测试用）')
    parser.add_argument('--database', default=str(ROOT / 'data' / 'bot.sqlite3'))
    parser.add_argument('--data-dir', default=str(ROOT / 'data'))
    args = parser.parse_args()
    if not args.snapshot and not args.winrate:
        parser.error('need --snapshot or --winrate')
    database = args.database
    data_dir = args.data_dir
    if not Path(database).is_file():
        emit('error', reason='database_missing')
        return 2
    rc = 0
    if args.snapshot:
        rc |= snapshot(args, database, data_dir)
    if args.winrate:
        rc |= winrate(args, database, data_dir)
    return rc


if __name__ == '__main__':
    raise SystemExit(main())


