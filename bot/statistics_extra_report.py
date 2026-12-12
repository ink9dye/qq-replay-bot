# -*- coding: utf-8 -*-
"""额外卡组统计：携带率、出场率、出场胜率（观战事实，不混主卡抽到口径）。"""
from __future__ import annotations

from .card_identity import reference
from .card_search import card_name
from .statistics_card_names import index as card_index
from .statistics_card_report import Filters, _selected_rows, phase_matches

MAX_ROWS = 500
SORTS = ('carry', 'players', 'appearance', 'win', 'code')


def _build_groups(db, builds, cached):
    """Use the original build summaries, filling only absent builds from the raw index."""
    import sqlite3
    from .statistics_card_summary import decode_build
    stored = dict(cached.get('builds') or {})
    pending = [b for b in builds if b not in stored]
    for start in range(0, len(pending), 400):
        chunk = pending[start:start + 400]
        marks = ','.join('?' for _ in chunk)
        try:
            stored.update(db.execute('SELECT build,data FROM stat_build_card_sets '
                                     f'WHERE build IN ({marks})', chunk))
        except sqlite3.OperationalError as exc:
            if 'no such table' not in str(exc):
                raise
            break
    groups = {}
    for build in builds:
        blob = stored.get(build)
        if not blob or len(blob) % 6:
            continue
        try:
            groups[build] = {code for part,code,count in decode_build(blob)
                             if part == 'extra' and count > 0}
        except (IndexError, TypeError, ValueError):
            continue
    missing = [b for b in builds if b not in groups]
    for start in range(0, len(missing), 400):
        chunk = missing[start:start + 400]
        marks = ','.join('?' for _ in chunk)
        for build,code in db.execute("SELECT build,code FROM stat_build_cards "
                                    f"WHERE partition='extra' AND build IN ({marks})", chunk):
            groups.setdefault(build, set()).add(int(code))
    return groups


def _events(db, keys):
    from .eligible_snapshot import extra_fact_rows
    yield from extra_fact_rows(db, keys, positive_only=True)


def query(db, replay_root, now, filters=None, phases=(), phase_none=False, limit=MAX_ROWS, sort='carry'):
    from .web_perf_metrics import add_metric, measure
    # A valid old population can be served without rebuilding eligibility for a
    # display request. A real miss still goes through the guarded producer.
    from .eligible_snapshot import report_basis
    from .card_series import reference as series_reference
    from .statistics_rank_scope import current
    scope = current()
    basis = None
    if not (filters and filters.internal_only) and (scope is None or
            (scope['own'], scope['opponent']) == ('100', 'all')):
        with measure('extra_basis_ms'):
            basis = report_basis(db, replay_root, now, filters or Filters(), series_reference(db))
    basis, selected, exclusions = _selected_rows(db, replay_root, now, filters, basis=basis)
    if phase_none:
        selected = []
    elif phases:
        selected = [row for row in selected if phase_matches(row, phases)]
    games = len(selected)
    players = {row['player'] for row in selected}
    cached = basis.get('card_sets') or {}
    keys = {(r['digest'], r['player']) for r in selected}
    stored = cached.get('extra') or {}
    missing = keys.difference(stored)
    from_snapshot = not missing
    covered = keys - missing
    add_metric('extra_missing_views', len(missing))
    fact_at = min((stored[k]['at'] for k in covered), default=now if from_snapshot else None)
    add_metric('extra_reused_views', len(covered))
    add_metric('extra_snapshot_hit', int(from_snapshot))
    add_metric('extra_selected_views', len(keys))
    with measure('extra_builds_ms'):
        groups = _build_groups(db, sorted({r['build'] for r in selected}), cached)

    mapping, _, _ = reference(db)
    canonical = lambda code: mapping.get(code, (code,))[0]
    code_min = {}
    build_codes = {}
    for build, codes in groups.items():
        normalized = set()
        for code in codes:
            key = canonical(code)
            normalized.add(key)
            previous = code_min.get(key)
            if previous is None or code < previous:
                code_min[key] = code
        build_codes[build] = normalized

    carried = {}
    for row in selected:
        key = (row['digest'], row['player'])
        for code in build_codes.get(row['build'], ()):
            carried.setdefault(code, set()).add(key)

    appeared = {}
    used = {}
    with measure('extra_events_ms'):
        def events():
            for key in covered:
                for code, value, was_used in stored[key]['rows']:
                    yield key[0], key[1], code, value, was_used
            if missing:
                yield from _events(db, missing)
        facts = events()
        for digest, player, code, value, was_used in facts:
            if value != 1 and was_used != 1:
                continue
            key = (digest, player)
            group = canonical(int(code))
            if group not in carried or key not in carried[group]:
                continue
            if value == 1:
                appeared.setdefault(group, set()).add(key)
            if was_used == 1:
                used.setdefault(group, set()).add(key)

    rows = []
    names = card_index(replay_root.parent)
    by_key = {(row['digest'], row['player']): row for row in selected}
    for group, carry_keys in carried.items():
        carry_count = len(carry_keys)
        appear_keys = appeared.get(group, set())
        outcomes = {'win': 0, 'loss': 0, 'draw': 0, 'unknown': 0}
        for key in appear_keys:
            result = str((by_key.get(key) or {}).get('outcome') or 'unknown')
            outcomes[result if result in outcomes else 'unknown'] += 1
        known = outcomes['win'] + outcomes['loss']
        code = code_min[group]
        info = names.get(str(code))
        rows.append(dict(
            code=code,
            name=card_name(info) if info else '卡名暂缺',
            carry_players=len({key[1] for key in carry_keys}),
            carry_games=carry_count,
            carry_rate=100 * carry_count / games if games else None,
            appear_games=len(appear_keys),
            appearance_rate=100 * len(appear_keys) / carry_count if carry_count else None,
            used_games=len(used.get(group, set())),
            wins=outcomes['win'], losses=outcomes['loss'], draws=outcomes['draw'], unknown=outcomes['unknown'],
            win_rate=100 * outcomes['win'] / known if known else None,
        ))
    total = len(rows)
    shown = rows
    result = dict(
        version=1, generated_at=min(float(now),float((basis.get('snapshot') or {}).get('built_at',now)),
            fact_at if fact_at is not None else now), unit='extra_deck_presence',
        filters=dict(
            series=list(filters.series) if filters else [],
            opponent_series=list(filters.opponent_series) if filters else [],
            phase=list(phases),
            sort=sort,
        ),
        roster=basis['roster'],
        classification_revision=basis['classification_revision'],
        candidate_samples=basis.get('candidate_samples'),
        selected_samples=games,
        base=dict(games=games, players=len(players)),
        data_quality=dict(basis.get('diagnostics') or {}, filter_exclusions=exclusions,
            card_facts_snapshot_at=fact_at),
        rows=shown,
        total=total, shown=len(shown), truncated=len(shown) < total,
        notes=[] if games else ['当前条件下没有可统计的有效玩家视角。'],
    )

    return result if limit is None else present(result, sort, limit)


def present(source, sort='carry', limit=MAX_ROWS):
    rows = list(source['rows'])
    if sort == 'players':
        rows.sort(key=lambda row: (-row['carry_players'], -(row['carry_rate'] or -1), row['code']))
    elif sort == 'appearance':
        rows.sort(key=lambda row: (-(row['appearance_rate'] if row['appearance_rate'] is not None else -1), -row['carry_games'], row['code']))
    elif sort == 'win':
        rows.sort(key=lambda row: (-(row['win_rate'] if row['win_rate'] is not None else -1), -row['carry_games'], row['code']))
    elif sort == 'code':
        rows.sort(key=lambda row: row['code'])
    else:
        rows.sort(key=lambda row: (-(row['carry_rate'] if row['carry_rate'] is not None else -1), -row['carry_games'], row['code']))
    total = len(rows)
    shown = rows[:limit]
    return dict(source, filters=dict(source['filters'],sort=sort), rows=shown,
                total=total, shown=len(shown), truncated=len(shown) < total)
