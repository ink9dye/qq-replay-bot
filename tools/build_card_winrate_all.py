#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""鍗曞崱鑳滅巼鎵归噺鏋勫缓锛氶杞芥瀯绛?+ 鍒嗗潡鎵归噺 facts + 澶嶇敤 card_winrate 鎽樿銆?
鐢?precompute_lock.py 鎸佹湁 batch.lock 鍚庤繍琛岋紱鎸夐绠?瀹堝崼鍒嗗潡锛岄樆濉炴椂閫€鍑?75銆?"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sqlite3
import sys
import time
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


def _fresh(database, code, now):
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


def build_payload(db, replay_root, now, code, info, selected, facts, opponents, decks, baseline, name):
    used = cw._summarize(db, replay_root, now, selected, facts, opponents, decks, 20)
    opening_facts = {key: dict(fact, used=(int(fact['initial_count'] > 0)
                     if fact.get('initial_count') is not None else None))
                     for key, fact in facts.items()}
    opening = cw._summarize(db, replay_root, now, selected, opening_facts, opponents, decks, 20)
    opening['matchups']['unit'] = 'initial_hand_small_game_perspective'
    not_used_facts = cw._arm_facts(facts, selected, lambda r, f: (
        f['used'] == 0 and r.get('usage_complete') == 1)
        if f.get('used') is not None else None)
    opening_not_facts = cw._arm_facts(facts, selected, lambda r, f: (
        int(f['initial_count']) == 0)
        if f.get('initial_count') is not None else None)
    not_used = cw._summarize(db, replay_root, now, selected, not_used_facts, opponents, [], 20)
    opening_not = cw._summarize(db, replay_root, now, selected, opening_not_facts, opponents, [], 20)
    for row in (used['matchups']['rows'] + used['popular_matchups']['rows']):
        row['other'] = cw._deck_bucket(db, selected, not_used_facts, opponents, row['deck_type'])
    for row in (opening['matchups']['rows'] + opening['popular_matchups']['rows']):
        row['other'] = cw._deck_bucket(db, selected, opening_not_facts, opponents, row['deck_type'])
    payload = dict(card=info['canonical_card'], code=code, name=name, generated_at=float(now),
                   schema=2, **used, opening=opening,
                   not_used=dict(base=not_used['matchups']['base'], order=not_used['order']),
                   opening_not=dict(base=opening_not['matchups']['base'], order=opening_not['order']),
                   baseline=baseline,
                   sample=dict(used=cw._known_games(used['matchups']['base']) + cw._known_games(not_used['matchups']['base']),
                               opening=cw._known_games(opening['matchups']['base']) + cw._known_games(opening_not['matchups']['base'])))
    payload5 = copy.deepcopy(payload)
    for section in (payload5, payload5.get('opening') or {}):
        matchups = section.get('matchups')
        if isinstance(matchups, dict):
            rows = matchups.get('rows') or []
            matchups['rows'] = rows[:5]
            matchups['limit'] = 5
    return payload5, payload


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
    snap = qq_winrate_basis.load(args.database, now)
    replay_root = str(Path(args.database).parent / 'replays')
    with sqlite3.connect('file:%s?mode=ro' % args.database, uri=True) as db:
        db.row_factory = sqlite3.Row
        if snap is None:
            basis = cw._basis(db, replay_root, now)
            decks = cw._popular_decks(db, replay_root, now)
        else:
            basis = snap['rows']
            decks = snap.get('popular') or []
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
        cards = [code for code in cards if args.force or not _fresh(args.database, code, now)]
        if not cards:
            precompute_state.write(TASK, 'idle', priority=PRIORITY, total=0, remaining=0)
            emit('batch_done', done=0, skipped=0, failed=0, total=0)
            return 0
        precompute_state.write(TASK, 'running', priority=PRIORITY,
                               total=len(cards), remaining=len(cards))
        emit('batch_start', cards=len(cards), builds=len(build_map))
        db.execute('CREATE TEMP TABLE sel(digest TEXT, player TEXT, PRIMARY KEY(digest,player))')
        db.executemany('INSERT OR IGNORE INTO sel VALUES(?,?)',
                       [(row['digest'], row['player']) for row in basis])
        opponents = _opponent_rows(db, {row['digest'] for row in basis})
        baseline = cw._baseline(basis)
        done = skipped = failed = 0
        for start in range(0, len(cards), max(1, args.chunk)):
            chunk = cards[start:start + max(1, args.chunk)]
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
            infos = {}
            codes = set()
            for code in chunk:
                info = identity(db, code)
                infos[code] = info
                codes.update(info['codes'])
            code_canonical = {member: info['canonical_card']
                              for info in infos.values() for member in info['codes']}
            marks = ','.join('?' for _ in codes)
            facts_by_card = {}
            rows = db.execute(
                f'SELECT f.digest,f.player,f.code,f.drawn,f.used,f.used_after_draw,f.appeared,'
                f'f.draw_count,f.initial_count,f.use_count,f.appearance_count '
                f'FROM stat_card_facts f WHERE f.partition=? AND f.code IN ({marks}) '
                f'AND EXISTS(SELECT 1 FROM sel s WHERE s.digest=f.digest AND s.player=f.player)',
                ['main', *codes]).fetchall()
            for row in rows:
                canonical = code_canonical[row['code']]
                facts_by_card.setdefault(canonical, []).append(
                    dict(row, canonical=canonical))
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
                wanted = set(info['codes'])
                selected = []
                for row in basis:
                    copies = build_map.get(row['build']) or {}
                    total = sum(copies.get(member, 0) for member in wanted)
                    if total > 0:
                        selected.append(dict(row, copies=total))
                if not selected:
                    skipped += 1
                    continue
                merged = merge_rows(facts_by_card.get(info['canonical_card'], []))
                facts = merged.get(info['canonical_card'], {})
                name = resolve_code(Path(args.database).resolve().parent, code, db)[1]
                payload5, payload20 = build_payload(db, replay_root, now, code, info, selected,
                                                    facts, opponents, decks, baseline, name)
                if not args.dry_run:
                    item = dict(version=qq_card_cache.VERSION, built_at=float(now),
                                code=int(code), payload=payload5, payload20=payload20)
                    try:
                        qq_card_cache._atomic_gzip(qq_card_cache.winrate_path(args.database, code), item)
                    except (OSError, TypeError, ValueError):
                        failed += 1
                        continue
                done += 1
                emit('batch_ok', code=code, selected=len(selected),
                     seconds=round(time.monotonic() - started, 1))
        precompute_state.write(TASK, 'idle', priority=PRIORITY, total=len(cards), remaining=0,
                               seconds=time.monotonic() - started)
        emit('batch_done', done=done, skipped=skipped, failed=failed, total=len(cards),
             seconds=round(time.monotonic() - started, 1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())


