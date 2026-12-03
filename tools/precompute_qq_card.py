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
    from bot.statistics_quality import enabled
    quality = enabled(database)
    meta = qq_card_cache.build_snapshot(database, data_dir, time.time(), limit=args.limit)
    meta['quality_enabled'] = quality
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
    rank_version = None
    item = qq_card_cache._load_winrate(qq_card_cache.winrate_path(database, code))
    if not item or not isinstance(item.get('payload20'), dict):
        return False
    for key in ('payload', 'payload20'):
        payload, _ = qq_card_cache.winrate_get(database, Path(database).parent, now,
            code=code, payload_key=key, _item=item)
        if payload is None:
            return False
        if rank_version is not None and payload.get('rank_membership_version') != rank_version:
            return False
    return True


def publish_card_projection(database, data_dir, meta, code, now):
    """Publish both top-100 segments from one sealed snapshot, under the batch's slot."""
    from bot import card_flow, card_usage_pie, qq_card_cache
    from bot.query_card_profile import projection_path, projection_header_reason
    from bot.query_evidence import valid_segment_data_11

    built = meta.get('built_at')
    if (type(built) not in (float, int) or not 0 <= now - built <= qq_card_cache.SNAPSHOT_MAX_AGE
            or meta.get('version') != qq_card_cache.VERSION):
        return
    members = meta['roster_members']
    if (len(set(members)) != 100 or sorted(p['player'] for p in meta['people']) != sorted(members)
            or sorted(p['rank'] for p in meta['people']) != list(range(1, 101))
            or not all(isinstance(meta[k], dict) for k in ('canonical_map', 'latest', 'copies'))
            or not all(isinstance(meta['sessions'][k], dict) for k in ('usage', 'flow'))):
        raise ValueError('incompatible population')
    canonical = int(meta['canonical_map'].get(str(code), code))
    if str(canonical) not in meta['code_names']:
        from bot.statistics_card_names import public_index
        if str(canonical) not in public_index(data_dir):
            return  # An arbitrary number cannot establish a known zero.
    path = projection_path(database, canonical)
    import zlib
    try:
        old = qq_card_cache._load_winrate(path)
    except zlib.error:
        old = None
    if (isinstance(old, dict) and projection_header_reason(old, canonical, database, now) is None
            and old['built_at'] >= built and all(valid_segment_data_11(k, old.get(k)) for k in ('usage', 'flow'))):
        return
    inputs = qq_card_cache.inputs_for(database, data_dir, now, code=canonical, _meta=meta)
    usage = card_usage_pie.collect(database, data_dir, now, load_inputs=lambda: inputs)
    flow = card_flow.collect_flow(database, data_dir, now, load_inputs=lambda: inputs)
    # Only publish aggregate fields. Preserve the established denominators and order.
    usage = {k: usage[k] for k in ('current', 'total_players', 'excluded', 'main_total',
                                   'side_total', 'total_total', 'main_dist', 'side_dist', 'total_dist')}
    for name in ('main_dist', 'side_dist', 'total_dist'):
        usage[name] = {str(copies): count for copies, count in usage[name].items()}
    flow = {k: flow[k] for k in ('current', 'total_players', 'main_used', 'side_used',
                                 'total_used', 'items')}
    flow['items_total'] = len(flow['items'])
    for group in flow['items']:
        for key in ('main', 'side', 'total'):
            if not group[key]['known']:
                group[key]['rate'] = None
    # The legacy source does not always record its quality setting or roster version.
    version = meta.get('roster_version')
    packed = dict(version=1, snapshot_version=meta['version'], built_at=built, scope=[1, 100],
                  code=canonical, rank_membership_version=str(version) if version is not None else None,
                  quality_enabled=meta.get('quality_enabled'), usage=usage, flow=flow,
                  as_of=meta.get('as_of'), stale=meta.get('stale'))
    reason = projection_header_reason(packed, canonical, database, now)
    if reason or not all(valid_segment_data_11(k, packed[k]) for k in ('usage', 'flow')):
        raise ValueError(reason or 'format_incompatible')
    qq_card_cache._atomic_gzip(path, packed)


def winrate(args, database, data_dir):
    from bot import card_winrate, precompute_state, qq_card_cache
    import copy as _copy
    from bot import qq_winrate_basis
    if qq_winrate_basis.load(database, time.time(), metadata_only=True) is None:
        precompute_state.write('qq-card-winrate', 'blocked', priority='P1', reason='basis_unavailable')
        emit('winrate_wait', reason='basis_unavailable')
        return 75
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
        try:
            publish_card_projection(database, data_dir, meta, code, now)
        except (OSError, ValueError, TypeError, KeyError, EOFError, sqlite3.Error) as exc:
            emit('projection_error', code=code, error=type(exc).__name__)
        # 档案含 payload20（安卓 limit=20 用）且未过期即跳过；缺 payload20 时补算。
        if not args.force and _fresh_archive(qq_card_cache, database, code, now):
            skipped += 1
            continue
        card_started = time.monotonic()
        try:
            payload20 = card_winrate.collect(database, Path(database).parent / 'replays',
                                             now, code=code, limit=20)
            # QQ 端只展示 Top5：按同一筛选顺序取前缀 5 行（与 collect(limit=5) 行一致，
            # 已离线验证；notes/limit 字段 QQ 输出不使用）。
            payload5 = card_winrate.shrink(payload20, 5)

        except Exception as exc:
            failed += 1
            emit('winrate_error', code=code, error=type(exc).__name__)
            gc.collect()
            continue
        ok = qq_card_cache.winrate_put(database, code, payload5, now, payload20=payload20)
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
        snapshot_rc = snapshot(args, database, data_dir)
        rc |= snapshot_rc
    if args.winrate:
        rc |= winrate(args, database, data_dir)
    return rc


if __name__ == '__main__':
    raise SystemExit(main())


