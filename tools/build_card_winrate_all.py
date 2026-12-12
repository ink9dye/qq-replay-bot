#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""鍗曞崱鑳滅巼鎵归噺鏋勫缓锛氶杞芥瀯绛?+ 鍒嗗潡鎵归噺 facts + 澶嶇敤 card_winrate 鎽樿銆?
鐢?precompute_lock.py 鎸佹湁 batch.lock 鍚庤繍琛岋紱鎸夐绠?瀹堝崼鍒嗗潡锛岄樆濉炴椂閫€鍑?75銆?"""
from __future__ import annotations

import argparse
from collections import Counter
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

from bot import card_winrate as cw  # noqa: E402
from bot import precompute_state, qq_card_cache, qq_winrate_basis  # noqa: E402
from bot.card_identity import identity, reference
from bot.card_usage_pie import resolve_code  # noqa: E402
from bot.card_statistics import _opponent_rows  # noqa: E402

TASK = 'qq-card-winrate'
PRIORITY = 'P1'
PAUSE_FILE = Path('/run/ygobot-batch-pause')
AVAILABLE_MIN_MB = 220
PSI_MAX = 85.0
LOAD_MAX = 5.0


def emit(event, **fields):
    print(json.dumps(dict(event=event, at=round(time.time(), 3), **fields), ensure_ascii=False), flush=True)


def _mem_mb():
    try:
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) / 1024
    except OSError:
        return None
    return None


def _psi():
    try:
        for line in Path('/proc/pressure/io').read_text().splitlines():
            if line.startswith('some'):
                return float(line.split('avg10=')[1].split()[0])
    except (OSError, ValueError, IndexError):
        return 0.0
    return 0.0


def guard():
    from bot import precompute_state
    reason = precompute_state.background_reason()
    if reason:
        return reason
    if PAUSE_FILE.exists():
        return 'batch_pause'
    mem = _mem_mb()
    if mem is not None and mem < AVAILABLE_MIN_MB:
        return 'memory_low'
    if _psi() > PSI_MAX:
        return 'io_pressure'
    try:
        if os.getloadavg()[0] > LOAD_MAX:
            return 'load_high'
    except (AttributeError, OSError):
        pass
    return None


def _plan(database, cards, now, current, *, stale_basis=False):
    needs, refresh, counts = [], [], Counter()
    for code in cards:
        status = qq_card_cache.winrate_archive_status(database, code, now, current)
        counts[status] += 1
        if status == 'rank_refresh':
            if not stale_basis:
                refresh.append(code)
        elif status != 'complete':
            needs.append(code)
    return needs + refresh, counts


def _fact_batches(cards, limit, basis, build_map, index, *, pair_budget=512):
    """Bound each read by estimated raw keys as well as the existing card cap."""
    if not cards:
        return
    yield cards[:1]  # Publish one result before preparing the rest of the hot list.
    if len(cards) == 1:
        return
    populations = Counter(row['build'] for row in basis)
    costs = Counter()
    for build, count in populations.items():
        for member, copies in build_map.get(build, {}).items():
            if copies > 0:
                info = index.get(member)
                key, width = (info[0], len(info[1])) if info else (member, 1)
                costs[key] += count * width
    part, n = [], 0
    for code in cards[1:]:
        info = index.get(code)
        cost = max(1, costs[info[0] if info else code])
        if part and (len(part) >= max(1, limit) or n + cost > pair_budget):
            yield part
            part, n = [], 0
        part.append(code)
        n += cost
    if part:
        yield part


def _chunk_facts(db, codes, basis, build_map):
    """Probe exact carried keys, including all aliases of a carried identity."""
    members = {alias: info['canonical_card'] for info in codes.values() for alias in info['codes']}
    aliases = {info['canonical_card']: info['codes'] for info in codes.values()}
    selected = {code: [] for code in aliases}
    def keys():
        for row in basis:
            totals = {}
            for code, copies in build_map.get(row['build'], {}).items():
                if code in members:
                    canonical = members[code]
                    totals[canonical] = totals.get(canonical, 0) + copies
            for canonical, n in totals.items():
                if n > 0:
                    selected[canonical].append(dict(row, copies=n))
                    for member in aliases[canonical]:
                        yield row['digest'], row['player'], member
    db.execute('CREATE TEMP TABLE IF NOT EXISTS winrate_keys('
               'digest TEXT, player TEXT, code INTEGER, PRIMARY KEY(digest,player,code)) WITHOUT ROWID')
    db.execute('DELETE FROM winrate_keys')
    db.executemany('INSERT OR IGNORE INTO winrate_keys VALUES (?,?,?)', keys())
    by_card = {}
    for row in db.execute(
            'SELECT f.digest,f.player,f.code,f.drawn,f.used,f.used_after_draw,f.appeared,'
            'f.draw_count,f.initial_count,f.use_count,f.appearance_count '
            'FROM winrate_keys k CROSS JOIN stat_card_facts f '
            "WHERE f.digest=k.digest AND f.player=k.player AND f.code=k.code AND f.partition='main'"):
        canonical = members[row['code']]
        by_card.setdefault(canonical, []).append(dict(row, canonical=canonical))
    return selected, by_card


def merge_rows(rows):
    groups = {}
    for row in rows:
        groups.setdefault((row['canonical'], row['digest'], row['player']), []).append(row)
    out = {}
    for (canonical, digest, player), items in groups.items():
        merged = {'digest': digest, 'player': player, 'partition': 'main'}
        for field in ('drawn', 'used', 'used_after_draw', 'appeared'):
            values = [item[field] for item in items]
            merged[field] = 1 if 1 in values else (0 if all(value == 0 for value in values) else None)
        for field in ('draw_count', 'initial_count', 'use_count', 'appearance_count'):
            values = [item[field] for item in items]
            merged[field] = sum(values) if all(value is not None for value in values) else None
        if len(items) > 1 and merged['drawn'] == 1 and merged['used'] == 1 and merged['used_after_draw'] != 1:
            merged['used_after_draw'] = None
        out.setdefault(canonical, {})[(digest, player)] = merged
    return out


def card_order(database, index):
    meta = qq_card_cache.snapshot_meta(database) or {}
    top = [int(code) for code in (meta.get('top_codes') or [])]
    seen, order = set(), []
    for code in top:
        canonical = index.get(code, (code, [code]))[0]
        if canonical not in seen:
            seen.add(canonical)
            order.append(canonical)
    # 鍏朵綑鍗″彿鎸夊嚭鐜版瀯绛戞暟鎺掑簭锛堢敱璋冪敤鏂瑰湪 build_map 涓婅ˉ鍏咃級
    return order


def rank_rest(build_map, index, seen):
    counts = {}
    for cards in build_map.values():
        for code in cards:
            canonical = index.get(code, (code, [code]))[0]
            if canonical in seen:
                continue
            counts[canonical] = counts.get(canonical, 0) + 1
    return [code for code, _ in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]


def build_payload(db, replay_root, now, code, info, selected, facts, opponents, decks, baselines, name, rank_version=None):
    """复用 card_winrate 的同一份汇总：综合 / 主卡局 / Side局 三段一次算完。"""
    payload = cw.build_payload(db, replay_root, now, code, info, selected, facts,
                               opponents, decks, baselines, name, 20, rank_version=rank_version)
    return cw.shrink(payload, 5), payload


def card_name(database, code, db):
    try:
        return resolve_code(Path(database).resolve().parent, code, db)[1]
    except KeyError as exc:
        if exc.args != ('card_not_found',):
            raise
        emit('card_name_missing', code=code)
        return '#%d' % code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--chunk', type=int, default=20)
    parser.add_argument('--max-seconds', type=float, default=900)
    parser.add_argument('--only-code', type=int, action='append')
    parser.add_argument('--database', default='/opt/ygobot/data/bot.sqlite3')
    parser.add_argument('--data-dir', default='/opt/ygobot/data')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()

    now = time.time()
    started = time.monotonic()
    reason = None if args.force else guard()
    if args.max_seconds <= 0 or reason:
        precompute_state.write(TASK, 'blocked', priority=PRIORITY,
                               reason=reason or 'max_seconds')
        return 75
    snap = qq_winrate_basis.load(args.database, now, allow_stale=not args.force)
    if snap is None:
        precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason='basis_unavailable')
        return 75
    replay_root = str(Path(args.database).parent / 'replays')
    with closing(sqlite3.connect('file:%s?mode=ro' % args.database, uri=True)) as db:
        db.row_factory = sqlite3.Row
        from bot.statistics_rank_scope import membership_version
        rank_version = snap['meta']['rank_membership_version']
        current_rank = membership_version(db)
        if not current_rank:
            precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason='rank_unavailable')
            return 75
        stale_basis = current_rank != rank_version
        basis = snap['rows']
        decks = snap.get('popular') or []
        data_time = min(now, snap['built_at'])
        index, version, status = reference(db)
        builds = sorted({row['build'] for row in basis})
        build_map = {}
        for start in range(0, len(builds), 400):
            part = builds[start:start + 400]
            marks = ','.join('?' for _ in part)
            for row in db.execute('SELECT build,code,copies FROM stat_build_cards '
                                  'WHERE partition=? AND build IN (%s)' % marks, ['main', *part]):
                build_map.setdefault(row['build'], {})[row['code']] = int(row['copies'])
        if args.only_code:
            cards = [int(code) for code in args.only_code]
        else:
            order = card_order(args.database, index)
            order.extend(rank_rest(build_map, index, set(order)))
            cards = order[:args.limit] if args.limit else order
        coverage = Counter()
        if not args.force:
            applicable = {index.get(code, (code,))[0] for builds in build_map.values()
                          for code, copies in builds.items() if copies > 0}
            cards = [code for code in cards if code in applicable]
            cards, coverage = _plan(args.database, cards, now, current_rank, stale_basis=stale_basis)
            emit('archive_coverage', **coverage, eligible=sum(coverage.values()),
                 stale_basis=stale_basis, scheduled=len(cards))
            if not cards and stale_basis and coverage['rank_refresh']:
                precompute_state.write(TASK, 'blocked', priority=PRIORITY,
                                       reason='rank_membership_changed', remaining=coverage['rank_refresh'])
                return 75
        if not cards:
            precompute_state.write(TASK, 'idle', priority=PRIORITY, total=0, remaining=0)
            emit('batch_done', done=0, skipped=0, failed=0, total=0)
            return 0
        precompute_state.write(TASK, 'running', priority=PRIORITY,
                               total=len(cards), remaining=len(cards))
        emit('batch_start', cards=len(cards), builds=len(build_map))
        opponents = _opponent_rows(db, {row['digest'] for row in basis}, views=basis)
        baselines = cw._baselines(basis)
        done = skipped = failed = 0
        batches = _fact_batches(cards, args.chunk, basis, build_map, index)
        for start, chunk in enumerate(batches):
            if time.monotonic() - started > args.max_seconds:
                precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason='max_seconds',
                                       total=len(cards), remaining=len(cards) - done,
                                       seconds=time.monotonic() - started)
                emit('batch_wait', reason='max_seconds', done=done, total=len(cards))
                return 75
            reason = None if args.force else guard()
            if start and precompute_state.waiting_higher_priority(PRIORITY, task=TASK):
                reason = 'higher_priority_waiting'
            if membership_version(db) != current_rank:
                reason = 'rank_membership_changed'
            if reason:
                precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason=reason,
                                       total=len(cards), remaining=len(cards) - done,
                                       seconds=time.monotonic() - started)
                emit('batch_wait', reason=reason, done=done, total=len(cards))
                return 75
            if time.time() - data_time > qq_winrate_basis.MAX_AGE:
                precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason='basis_expired',
                                       total=len(cards), remaining=len(cards) - done)
                return 75
            infos = {code: identity(db, code) for code in chunk}
            selected_by_card, facts_by_card = _chunk_facts(db, infos, basis, build_map)
            for code in chunk:
                if time.monotonic() - started > args.max_seconds:
                    precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason='max_seconds',
                                           total=len(cards), remaining=len(cards) - done,
                                           seconds=time.monotonic() - started)
                    emit('batch_wait', reason='max_seconds', done=done, total=len(cards))
                    return 75
                reason = None if args.force else guard()
                if reason:
                    precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason=reason,
                                           total=len(cards), remaining=len(cards) - done,
                                           seconds=time.monotonic() - started)
                    emit('batch_wait', reason=reason, done=done, total=len(cards))
                    return 75
                info = infos[code]
                selected = selected_by_card[info['canonical_card']]
                if not selected:
                    skipped += 1
                    continue
                merged = merge_rows(facts_by_card.get(info['canonical_card'], []))
                facts = merged.get(info['canonical_card'], {})
                name = card_name(args.database, code, db)
                payload5, payload20 = build_payload(db, replay_root, now, code, info, selected,
                                                    facts, opponents, decks, baselines, name, rank_version)
                payload5['generated_at'] = payload20['generated_at'] = data_time
                if not (qq_card_cache._reverse_complete(payload5) and qq_card_cache._reverse_complete(payload20)):
                    failed += 1
                    emit('archive_incomplete', code=code)
                    continue
                if not args.dry_run:
                    if not qq_card_cache.winrate_put(args.database, code, payload5, now,
                                                     payload20=payload20, allow_stale=True):
                        failed += 1
                        continue
                done += 1
                emit('batch_ok', code=code, selected=len(selected),
                     seconds=round(time.monotonic() - started, 1))
        deferred = coverage['rank_refresh'] if stale_basis and not args.force else 0
        if failed or deferred:
            reason = 'archive_failed' if failed else 'rank_membership_changed'
            precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason=reason,
                                   total=len(cards)+deferred, remaining=failed+deferred)
            emit('batch_wait', reason=reason, done=done, failed=failed, deferred=deferred)
            return 75
        precompute_state.write(TASK, 'idle', priority=PRIORITY, total=len(cards), remaining=0,
                               seconds=time.monotonic() - started)
        emit('batch_done', done=done, skipped=skipped, failed=failed, total=len(cards),
             seconds=round(time.monotonic() - started, 1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())


