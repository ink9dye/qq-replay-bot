# -*- coding: utf-8 -*-
"""单卡胜率的 200:200 人口底座 + Top5 卡组列表。

只读业务库，只写 data/cache/qq-winrate-basis.sqlite3；读取端命中就用，
过期/名册变化/不兼容一律回原有实时路径。口径与 card_winrate._matched_basis
完全一致（population_scope 200:200、check_files=False、annotate_series=False）。
"""
from __future__ import annotations

import json
import time
import marshal
import os
import sqlite3
import sys
import zlib
from contextlib import closing
from pathlib import Path

VERSION = 2
FILE_NAME = 'qq-winrate-basis.sqlite3'
MAX_AGE = 60 * 60.0
_LOADED = {'path': None, 'stamp': None, 'payload': None}


def path(database):
    return Path(database).resolve().parent / 'cache' / FILE_NAME


def _readonly(target):
    return sqlite3.connect(target.resolve().as_uri() + '?mode=ro', uri=True, timeout=2.0)


def _blob(conn, name):
    row = conn.execute('SELECT payload FROM blobs WHERE name=?', (name,)).fetchone()
    if row is None:
        return None
    raw = row[0]
    try:
        raw = zlib.decompress(raw)
    except zlib.error:
        pass
    if raw[:1] in (b'[', b'{'):
        return json.loads(raw.decode('utf-8'))
    return marshal.loads(raw)


def publish(database, payload, *, target=None):
    target = Path(target) if target else path(database)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name('%s.%d.%d.tmp' % (target.name, os.getpid(), os.getpid()))
    conn = sqlite3.connect(str(tmp), timeout=10.0)
    try:
        conn.execute('PRAGMA journal_mode=DELETE')
        conn.execute('CREATE TABLE blobs(name TEXT PRIMARY KEY, payload BLOB NOT NULL)')
        meta = dict(payload['meta'])
        meta['version'] = VERSION
        meta['python'] = list(sys.version_info[:2])
        conn.execute('INSERT INTO blobs VALUES(?,?)',
                     ('meta', json.dumps(meta, ensure_ascii=False).encode('utf-8')))
        conn.execute('INSERT INTO blobs VALUES(?,?)',
                     ('rows', zlib.compress(marshal.dumps(payload['rows']), 6)))
        conn.execute('INSERT INTO blobs VALUES(?,?)',
                     ('popular', zlib.compress(marshal.dumps(payload['popular']), 6)))
        conn.commit()
    finally:
        conn.close()
    os.chmod(tmp, 0o600)
    from .statistics_rank_scope import membership_matches
    if not membership_matches(database, meta, allow_stale=True):
        tmp.unlink(missing_ok=True)
        raise ValueError('rank_membership_changed_before_publish')
    for attempt in (0, 1, 2):
        try:
            os.replace(tmp, target)
            break
        except PermissionError:
            if attempt == 2:
                raise
            import time as _time
            _time.sleep(0.1)
    return target


def _members(db):
    return tuple(sorted(str(row[0]).strip() for row in
                        db.execute('SELECT player FROM stat_current_top100 ORDER BY rank')))


def build(database, replay_root, now):
    from .card_winrate import _popular_decks
    from .statistics_rank_scope import population_scope, membership_version
    from .top100 import eligible_views

    replay_root = Path(replay_root)
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                 uri=True, timeout=10)) as db:
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        with population_scope('200', '200') as scope:
            from .eligible_snapshot import report_basis
            from .card_statistics import Filters
            from .card_series import reference
            basis = report_basis(db, replay_root, float(now), Filters(), reference(db),
                                 allow_stale=False)
            if (basis is not None and
                    float(now) - float(basis.get('snapshot', {}).get('built_at', 0)) > MAX_AGE):
                basis = None
            if basis is None:
                basis = eligible_views(db, replay_root, float(now), False, 'default',
                                       annotate_series=False, with_diagnostics=False)
            rows = [dict(row) for row in basis['views']]
            rank_version = scope.get('rank_membership_version') or membership_version(db, now)
        popular = _popular_decks(db, replay_root, float(now))
        members = _members(db)
        revision = int(db.execute('SELECT revision FROM stat_classification_state '
                                  'WHERE singleton=1').fetchone()[0] or 0)
        builds_rowid = int(db.execute('SELECT COALESCE(MAX(rowid),0) FROM stat_builds').fetchone()[0] or 0)
        exclusions = int(db.execute('SELECT COUNT(*) FROM stat_exclusions').fetchone()[0] or 0)
    rows = [row for row in rows if float(row.get('expires_at') or 0) > float(now)]
    from .statistics_quality import enabled
    data_time = min(float(now), float(basis.get('snapshot', {}).get('built_at', now)))
    meta = dict(built_at=data_time, scope=['200', '200'], check_files=False,
                quality_enabled=enabled(database),
                rank_membership_version=rank_version,
                members=list(members), revision=revision, builds_rowid=builds_rowid,
                exclusions=exclusions, views=len(rows), popular=len(popular),
                source_max_recorded=max((float(row.get('recorded_at') or 0) for row in rows), default=0.0))
    return dict(meta=meta, rows=rows, popular=popular)


def load(database, now, *, metadata_only=False, allow_stale=False):
    target = path(database)
    try:
        stamp = target.stat().st_mtime_ns
    except OSError:
        return None
    payload = None
    if _LOADED['path'] == str(target) and _LOADED['stamp'] == stamp:
        payload = _LOADED['payload']
    else:
        try:
            with closing(_readonly(target)) as conn:
                meta = _blob(conn, 'meta')
                if not isinstance(meta, dict):
                    return None
        except (OSError, sqlite3.Error, ValueError, EOFError, zlib.error):
            return None
        payload = dict(meta=meta)
        _LOADED.update(path=str(target), stamp=stamp, payload=payload)
    meta = payload.get('meta') or {}
    if meta.get('version') != VERSION or meta.get('scope') != ['200', '200']:
        return None
    from .statistics_quality import cache_compatible
    if not cache_compatible(meta, database):
        return None
    built = meta.get('built_at')
    if not isinstance(built, (int, float)) or not 0 <= float(now) - float(built) <= MAX_AGE:
        return None
    from .statistics_rank_scope import membership_matches
    if not membership_matches(database, meta, now, allow_stale=allow_stale):
        return None
    if metadata_only:
        return dict(meta=meta) if meta.get('views', 0) else None
    if 'rows' not in payload:
        try:
            with closing(_readonly(target)) as conn:
                if _blob(conn, 'meta') != meta:
                    return None
                rows = _blob(conn, 'rows')
                popular = _blob(conn, 'popular')
        except (OSError, sqlite3.Error, ValueError, EOFError, zlib.error):
            return None
        payload.update(rows=rows, popular=popular)
    # Keep the original population identity and data time when serving an older basis.
    rows = [row for row in (payload.get('rows') or [])
            if isinstance(row, dict) and float(row.get('expires_at') or 0) > float(now)]
    if not rows:
        return None
    return dict(rows=rows, popular=payload.get('popular') or [],
                built_at=float(built), age=float(now) - float(built), meta=meta)


def status(database, now=None):
    import time
    target = path(database)
    if not target.is_file():
        return None
    try:
        with closing(_readonly(target)) as conn:
            meta = _blob(conn, 'meta')
    except (OSError, sqlite3.Error, ValueError, EOFError, zlib.error):
        return None
    if not isinstance(meta, dict):
        return None
    built = float(meta.get('built_at') or 0)
    return dict(built_at=built, age=round((float(now or time.time()) - built), 1),
                views=meta.get('views'), popular=meta.get('popular'),
                bytes=target.stat().st_size, revision=meta.get('revision'))
