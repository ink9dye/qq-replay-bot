# -*- coding: utf-8 -*-
"""QQ 卡片快照：前百人口 + 构筑卡量，任意卡毫秒级算使用量/流向。

只读业务库，只写 data/cache 下的快照与胜率档案；读取端命中就用，
保留期内复用快照自己的成员，名册变化由后台刷新；缺失/过期回原有实时路径。
"""
from __future__ import annotations

import gzip
import json
import os
import sqlite3
import time
import threading
from contextlib import closing
from pathlib import Path

VERSION = 1
SNAPSHOT_NAME = 'qq-card-snapshot.json.gz'
WINRATE_DIR = 'qq-card-winrate'
SNAPSHOT_MAX_AGE = 2 * 3600.0
SNAPSHOT_FRESH_AGE = 3600.0
WINRATE_MAX_AGE = 24 * 3600.0

_LOADED = {'path': None, 'stamp': None, 'meta': None}
_BUILD_LOCK = threading.Lock()


def _cache_dir(database):
    return Path(database).resolve().parent / 'cache'


def snapshot_path(database):
    return _cache_dir(database) / SNAPSHOT_NAME


def winrate_path(database, code):
    return _cache_dir(database) / WINRATE_DIR / ('%d.json.gz' % int(code))


def _atomic_gzip(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name('%s.%d.%d.tmp' % (path.name, os.getpid(), time.time_ns()))
    try:
        with gzip.open(tmp, 'wt', encoding='utf-8', compresslevel=6) as handle:
            json.dump(payload, handle, ensure_ascii=False, separators=(',', ':'))
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def _read_gzip(path):
    with gzip.open(path, 'rt', encoding='utf-8') as handle:
        return json.load(handle)


def _roster_members(db):
    rows = db.execute('SELECT player FROM stat_current_top100 ORDER BY rank').fetchall()
    return tuple(sorted(str(row[0]).strip() for row in rows))


def current_roster_members(database):
    try:
        with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                     uri=True, timeout=5)) as db:
            return _roster_members(db)
    except (OSError, sqlite3.Error):
        return ()


def load_snapshot(database, now, *, allow_stale=False):
    """读取保留原成员的快照；后台默认仍核验当前成员。"""
    path = snapshot_path(database)
    if not path.is_file():
        return None
    try:
        stamp = path.stat().st_mtime_ns
    except OSError:
        return None
    meta = None
    if _LOADED['path'] == str(path) and _LOADED['stamp'] == stamp:
        meta = _LOADED['meta']
    else:
        try:
            meta = _read_gzip(path)
        except (OSError, ValueError, EOFError):
            return None
        _LOADED.update(path=str(path), stamp=stamp, meta=meta)
    if not isinstance(meta, dict) or meta.get('version') != VERSION:
        return None
    built = meta.get('built_at')
    if not isinstance(built, (int, float)):
        return None
    age = float(now) - float(built)
    if not 0 <= age <= SNAPSHOT_MAX_AGE:
        return None
    if allow_stale:
        return meta if meta.get('roster_members') else None
    try:
        with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                     uri=True, timeout=5)) as db:
            members = _roster_members(db)
    except (OSError, sqlite3.Error):
        return None
    if len(members) != 100 or members != tuple(meta.get('roster_members') or ()):
        return None
    return meta


def snapshot_meta(database):
    """读原始 meta（不做年龄/名册校验），供预计算工具取 top_codes。"""
    path = snapshot_path(database)
    if not path.is_file():
        return None
    try:
        meta = _read_gzip(path)
    except (OSError, ValueError, EOFError):
        return None
    return meta if isinstance(meta, dict) else None


def snapshot_status(database):
    path = snapshot_path(database)
    if not path.is_file():
        return None
    try:
        meta = _read_gzip(path)
    except (OSError, ValueError, EOFError):
        return None
    if not isinstance(meta, dict):
        return None
    return dict(version=meta.get('version'), built_at=meta.get('built_at'),
                views=meta.get('views'), people=len(meta.get('people') or ()),
                builds=len(meta.get('copies') or ()),
                top_codes=len(meta.get('top_codes') or ()),
                bytes=path.stat().st_size,
                age=round(time.time() - float(meta.get('built_at') or 0), 1))


def _copies_by_build(db, builds, partition='main'):
    result = {}
    builds = sorted({str(build) for build in builds if build})
    for start in range(0, len(builds), 400):
        chunk = builds[start:start + 400]
        slots = ','.join('?' for _ in chunk)
        for row in db.execute(
                'SELECT build, code, SUM(copies) AS copies FROM stat_build_cards '
                'WHERE partition=? AND build IN (%s) GROUP BY build, code' % slots,
                [partition, *chunk]):
            result.setdefault(str(row['build']), {})[str(int(row['code']))] = int(row['copies'] or 0)
    return result


def _canonicalize(db, copies):
    """把原始卡号合并到 canonical 卡号；返回 (canonical_copies, code→canonical)。"""
    from .card_identity import identity
    result = {}
    mapping = {}
    for build, counts in copies.items():
        bucket = result.setdefault(build, {})
        for raw, count in counts.items():
            code = int(raw)
            info = identity(db, code)
            canonical = int(info['canonical_card'])
            for member in info.get('codes') or [code]:
                mapping.setdefault(str(member), str(canonical))
            mapping[str(code)] = str(canonical)
            bucket[str(canonical)] = bucket.get(str(canonical), 0) + int(count)
    return result, mapping


def _name_maps(card_index, copies, mapping):
    """canonical 卡号 → 展示名；卡名/别名 → canonical。只用本地卡库，不查库。"""
    from .card_usage_pie import normalize
    names = {}
    code_names = {}
    for raw, canonical in mapping.items():
        info = card_index.get(str(raw)) or card_index.get(str(canonical)) or {}
        display = str(info.get('cn_name') or ('#%s' % canonical))
        code_names.setdefault(str(canonical), display)
        for key in ('cn_name', 'sc_name', 'md_name', 'nwbbs_n', 'cnocg_n'):
            value = info.get(key)
            if value:
                names.setdefault(normalize(value), int(canonical))
    for build_counts in copies.values():
        for canonical in build_counts:
            info = card_index.get(str(canonical)) or {}
            code_names.setdefault(str(canonical), str(info.get('cn_name') or ('#%s' % canonical)))
    return names, code_names


def _top_codes(people, latest, copies, limit=50):
    """按“前百每人当前构筑的主卡张数”排序；copies 已按 canonical 合并。"""
    totals = {}
    for person in people:
        row = latest.get(str(person.get('player') or '').strip())
        build = (row or {}).get('build')
        for code, count in (copies.get(str(build)) or {}).items():
            totals[str(code)] = totals.get(str(code), 0) + int(count)
    ordered = sorted(totals.items(), key=lambda item: (-item[1], int(item[0])))
    return [int(code) for code, _total in ordered[:limit]]


def _extra_counts(db, latest):
    builds = [r.get('build') for r in latest.values() if r and r.get('extra_complete') == 1]
    return _canonicalize(db, _copies_by_build(db, builds, 'extra'))


def extra_inputs(database, meta):
    """Older snapshots carry the selected build IDs. Read only those, never today's roster."""
    if 'extra_copies' in meta:
        return meta['extra_copies'], meta.get('canonical_map') or {}
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro', uri=True, timeout=2)) as db:
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        return _extra_counts(db, meta['latest'])


def build_snapshot(database, data_dir, now, *, limit=50):
    """构建快照；返回 meta。由 tools/precompute_qq_card.py 调用。"""
    from .card_usage_pie import _latest_sessions, _selected_sessions
    from .statistics_dashboard import population
    replay_root = Path(database).parent / 'replays'
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                 uri=True, timeout=10)) as db:
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        basis, latest_rows, people = population(db, replay_root, float(now))
        usage = _selected_sessions(basis['views'], latest_rows)
        flow = _latest_sessions(basis['views'])
        latest = {str(name).strip(): dict(row) for name, row in latest_rows.items()}
        builds = {row.get('build') for group in (usage, flow)
                  for rows in group.values() for row in rows}
        builds.update((latest.get(str(person.get('player') or '').strip()) or {}).get('build')
                      for person in people)
        raw_copies = _copies_by_build(db, builds)
        copies, mapping = _canonicalize(db, raw_copies)
        extra_copies, extra_map = _extra_counts(db, latest)
        mapping.update(extra_map)
        from .statistics_card_names import index as card_index
        names, code_names = _name_maps(card_index(Path(data_dir)), copies, mapping)
        top_codes = _top_codes(people, latest, copies, limit=limit)
        revision = int(db.execute('SELECT revision FROM stat_classification_state '
                                  'WHERE singleton=1').fetchone()[0] or 0)
        builds_rowid = int(db.execute('SELECT COALESCE(MAX(rowid),0) FROM stat_builds').fetchone()[0] or 0)
        exclusions = int(db.execute('SELECT COUNT(*) FROM stat_exclusions').fetchone()[0] or 0)
        members = _roster_members(db)
    if len(members) != 100:
        raise RuntimeError('roster_unavailable')
    roster = basis.get('roster') or {}
    source_max = max((float(row.get('recorded_at') or 0) for row in latest.values()), default=0.0)
    meta = dict(version=VERSION, built_at=float(now), people=people, latest=latest,
                sessions=dict(usage=usage, flow=flow), copies=copies, extra_copies=extra_copies,
                canonical_map=mapping, names=names, code_names=code_names,
                top_codes=top_codes,
                roster_members=list(members), roster_version=roster.get('version'),
                roster_updated_at=roster.get('updated_at'),
                revision=revision, builds_rowid=builds_rowid, exclusions=exclusions,
                source_max_recorded=source_max, views=len(basis.get('views') or ()),
                limit=int(limit))
    return meta


def write_snapshot(database, meta):
    if tuple(meta.get('roster_members') or ()) != current_roster_members(database):
        raise ValueError('roster_changed_during_build')
    path = snapshot_path(database)
    _atomic_gzip(path, meta)
    return path


def ensure_snapshot(database, data_dir, now):
    """Serve an in-age snapshot first; guard only genuinely missing snapshot builds."""
    meta = load_snapshot(database, now, allow_stale=True)
    if meta is not None:
        return meta
    with _BUILD_LOCK:
        now = max(float(now), time.time())
        meta = load_snapshot(database, now, allow_stale=True)
        if meta is not None:
            return meta
        from .eligible_snapshot import resource_state
        if resource_state('request'):
            raise ValueError('统计数据暂时忙碌，请稍后再试。')
        lock_path = _cache_dir(database) / 'batch.lock'
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open('a+') as handle:
            try:
                import fcntl
            except ImportError:
                fcntl = None  # Non-Linux local fixtures; production always uses flock.
            if fcntl is not None:
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    raise ValueError('统计数据正在后台更新，请稍后再试。') from None
            # A different process may have published before this slot was acquired.
            now = max(float(now), time.time())
            meta = load_snapshot(database, now, allow_stale=True)
            if meta is not None:
                return meta
            previous = snapshot_meta(database) or {}
            meta = build_snapshot(database, data_dir, now, limit=int(previous.get('limit') or 500))
            write_snapshot(database, meta)
            return meta


def inputs_for(database, data_dir, now, card_name=None, *, code=None, _meta=None):
    """返回 collect/collect_flow 可直接使用的 inputs；快照不可用返回 None。

    卡名/别名直接查快照里的映射，不再走 resolve_card 的 stat_build_cards 扫描，
    因此任意常见卡都是毫秒级；不在快照里的卡按 0 处理。
    """
    meta = _meta if _meta is not None else load_snapshot(database, now, allow_stale=True)
    if meta is None:
        return None
    from .card_usage_pie import normalize, resolve_card
    canonical = None
    name = None
    if code is not None:
        raw = str(int(code))
        canonical = int((meta.get('canonical_map') or {}).get(raw, raw))
        name = (meta.get('code_names') or {}).get(str(canonical))
        if name is None:
            from .statistics_card_names import index as card_index
            info = card_index(Path(data_dir)).get(raw) or {}
            name = str(info.get('cn_name') or ('#%d' % int(code)))
    else:
        wanted = normalize(card_name)
        hit = (meta.get('names') or {}).get(wanted)
        if hit is not None:
            canonical = int(hit)
            name = (meta.get('code_names') or {}).get(str(canonical)) or ('#%d' % canonical)
        else:
            # 本地卡库按最小卡号兜底；不查 stat_build_cards，避免逐次全表扫描。
            canonical, name = resolve_card(data_dir, card_name)
    from .card_usage_pie import is_extra
    sessions = meta.get('sessions') or {}
    source = meta.get('copies') or {}
    canonical = int((meta.get('canonical_map') or {}).get(str(canonical), canonical))
    if is_extra(data_dir, canonical) or any(str(canonical) in c for c in meta.get('extra_copies', {}).values()):
        source, mapping = extra_inputs(database, meta)
        canonical = int(mapping.get(str(canonical), canonical))
        sessions = dict(sessions, partition='extra')
    copies = {}
    for build, counts in source.items():
        total = int(counts.get(str(canonical), 0))
        if total:
            copies[str(build)] = total
    return (int(canonical), name, meta.get('latest') or {}, meta.get('people') or [],
            sessions, copies)


def _load_winrate(path):
    try:
        item = _read_gzip(path)
    except (OSError, ValueError, EOFError):
        return None
    return item if isinstance(item, dict) else None


def winrate_get(database, data_dir, now, card_name=None, *, code=None, limit=None,
                payload_key='payload', _item=None, allow_stale=False):
    """返回 (payload, code)；未命中/过期/损坏返回 (None, code)。

    QQ 与网页/查询 API 共用这一份读取：同一个 schema 闸门、同一个 `shrink` 裁剪；
    `payload_key` 只决定读 QQ 的 Top5 档（payload）还是 20 行档（payload20）。
    """
    from .card_usage_pie import normalize, resolve_card
    if code is None:
        meta = snapshot_meta(database)
        wanted = normalize(card_name)
        hit = (meta or {}).get('names', {}).get(wanted)
        if hit is not None:
            code = int(hit)
        else:
            try:
                code, _name = resolve_card(data_dir, card_name)
            except (ValueError, OSError):
                return None, None
    item = _item if _item is not None else _load_winrate(winrate_path(database, code))
    if not item or item.get('version') != VERSION:
        return None, int(code)
    built = item.get('built_at')
    if not isinstance(built, (int, float)) or not 0 <= float(now) - float(built) <= WINRATE_MAX_AGE:
        return None, int(code)
    payload = item.get(payload_key) or item.get('payload')
    from .statistics_quality import cache_compatible
    if not cache_compatible(item, database):
        return None, int(code)
    # 只有 schema 3 带 综合/主卡局/Side局 三段。旧档案按未命中处理，现场算一次并写回
    # （维护者 2026-11-30 确认：预存没命中也应该现场补算去查）。
    from .card_winrate import SCHEMA
    if not isinstance(payload, dict) or payload.get('schema') != SCHEMA:
        return None, int(code)
    if not isinstance(payload.get('sections'), dict):
        # 早期 schema 3 档案的 payload20 被裁掉了 sections；退回带三段的那一份。
        other = item.get('payload') if payload_key == 'payload20' else item.get('payload20')
        if (isinstance(other, dict) and other.get('schema') == SCHEMA
                and isinstance(other.get('sections'), dict)):
            payload = other
        else:
            return None, int(code)
    from .statistics_rank_scope import membership_matches
    if not membership_matches(database, payload, now, allow_stale=allow_stale):
        return None, int(code)
    if limit is not None:
        from .card_winrate import MATCHUP_LIMIT, shrink
        if limit > MATCHUP_LIMIT:
            # Earlier profiles may contain only the short, five-row projection.
            fallback = MATCHUP_LIMIT if payload is item.get('payload') else 20
            matchups = payload.get('matchups')
            if not isinstance(matchups, dict):
                return None, int(code)
            capacity = matchups.get('limit', fallback)
            if type(capacity) is not int or capacity < limit:
                return None, int(code)
        payload = shrink(payload, limit)
    return payload, int(code)


def _reverse_complete(payload):
    """Background coverage, not a gate on serving a compatible older result."""
    def counted(bucket):
        return (isinstance(bucket, dict)
                and all(type(bucket.get(k)) is int and bucket[k] >= 0
                        for k in ('games', 'wins', 'losses', 'draws'))
                and bucket['wins'] + bucket['losses'] + bucket['draws'] == bucket['games']
                and (not bucket['games'] or type(bucket.get('rate')) in (int, float)))
    try:
        for block in (payload, payload['sections']['main'], payload['sections']['side']):
            for key in ('not_used', 'opening_not'):
                reverse = block[key]
                if not counted(reverse['base']) or not all(
                        counted(reverse['order'][seat]) for seat in ('first', 'second', 'unknown')):
                    return False
            primary = payload if block is payload else block['used']
            for arm in (primary, block['opening']):
                for table in ('matchups', 'popular_matchups'):
                    rows = arm[table]['rows']
                    if not isinstance(rows, list) or any(not counted(row['other']) for row in rows):
                        return False
    except (KeyError, TypeError):
        return False
    return True


def winrate_archive_status(database, code, now, rank_version=None):
    """Both actual projections must be complete. Never count a reader fallback as backfill."""
    from .card_winrate import SCHEMA
    item = _load_winrate(winrate_path(database, code))
    if not item:
        return 'missing'
    if item.get('version') != VERSION or item.get('code') != code:
        return 'invalid'
    for key in ('payload', 'payload20'):
        payload = item.get(key)
        if not isinstance(payload, dict) or payload.get('schema') != SCHEMA or not _reverse_complete(payload):
            return 'incomplete'
    capacity = (item['payload20'].get('matchups') or {}).get('limit', 20)
    if type(capacity) is not int or capacity < 20:
        return 'incomplete'
    if item['payload'].get('rank_membership_version') != item['payload20'].get('rank_membership_version'):
        return 'invalid'
    payload, _ = winrate_get(database, Path(database).parent, now, code=code, _item=item,
                             allow_stale=rank_version is not None)
    if payload is None:
        return 'expired_or_incompatible'
    if rank_version is not None and payload.get('rank_membership_version') != rank_version:
        return 'rank_refresh'
    return 'complete'


def winrate_put(database, code, payload, now, payload20=None, *, allow_stale=False):
    """写入胜率档案；payload 不能 JSON 序列化时静默跳过。"""
    from .statistics_rank_scope import membership_matches
    if not membership_matches(database, payload, now, allow_stale=allow_stale):
        _write_result(code, 'rejected', 'rank_membership')
        return False
    if payload20 is not None and (not membership_matches(
            database, payload20, now, allow_stale=allow_stale) or
            payload20.get('rank_membership_version') != payload.get('rank_membership_version')):
        _write_result(code, 'rejected', 'rank_membership')
        return False
    generated = payload.get('generated_at')
    built = min(float(now), float(generated)) if isinstance(generated, (int, float)) else float(now)
    item = dict(version=VERSION, built_at=built, code=int(code), payload=payload)
    from .statistics_quality import enabled
    item['quality_enabled'] = enabled(database)
    if payload20 is not None:
        item['payload20'] = payload20
    from .file_lock import bounded_file_lock
    path = winrate_path(database, code)
    try:
        with bounded_file_lock(path.parent / '.publish.lock'):
            previous = _load_winrate(path)
            previous_at = (previous or {}).get('built_at')
            if (isinstance(previous_at, (int, float))
                    and built < previous_at <= max(now, time.time())):
                # Another process may have finished after this request's start time.
                usable, _ = winrate_get(database, Path(database).parent, max(now, previous_at), code=code,
                                        limit=20, payload_key='payload20', _item=previous,
                                        allow_stale=allow_stale)
                if usable is not None:
                    _write_result(code, 'ok', 'kept_newer')
                    return True
            _atomic_gzip(path, item)
    except (OSError, TypeError, ValueError) as exc:
        _write_result(code, 'error', type(exc).__name__)
        return False
    _write_result(code, 'ok', 'published')
    return True


def _write_result(code, outcome, reason):
    from .qq_diagnostics import active_diagnostics
    diagnostics = active_diagnostics.get()
    if diagnostics is not None:
        diagnostics.record('cache_write', cache='card_winrate', code=int(code),
                           outcome=outcome, reason=reason)
