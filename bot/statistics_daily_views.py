"""按北京时间自然日分片的 200/200 资格视角缓存。

只从已发布的资格快照派生，不写业务库、不改统计口径。网页按日期范围读取
对应日片并交给现有卡报/矩阵查询，因此日期、卡组、卡片、局面等条件仍走同一套
计算，不需要为每个筛选组合各存一份成品。

分片只在后台资格快照发布后由 precompute_eligible 调用 build_from_snapshot()
刷新；读取端发现缺片、过期或成员资格不一致时返回 None，由调用方回退现有全量
查询。
"""
from __future__ import annotations

import hashlib
import json
import marshal
import os
import sqlite3
import tempfile
import time
import zlib
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

FILE_NAME = 'eligible-views-daily.sqlite3'
VERSION = 1
BEIJING = timezone(timedelta(hours=8))
# 资格快照每 15 分钟刷新；日片允许到 30 分钟，超过则由请求端回退现场查询。
MAX_AGE = 1800.0
WINDOW_DAYS = 29


def day_key(stamp):
    """把 epoch 秒归到北京时间自然日（YYYY-MM-DD）。"""
    return datetime.fromtimestamp(float(stamp), BEIJING).strftime('%Y-%m-%d')


def _day_start(day):
    return datetime.strptime(day, '%Y-%m-%d').replace(tzinfo=BEIJING).timestamp()


def _whole_day(stamp):
    """仅接受北京时间 00:00:00 的边界；自定义非整日边界由现有查询精确处理。"""
    value = datetime.fromtimestamp(float(stamp), BEIJING)
    if (value.hour, value.minute, value.second, value.microsecond) != (0, 0, 0, 0):
        return None
    return value.strftime('%Y-%m-%d')


def range_days(start_at, end_at):
    """把 [start, end) 转成北京时间整日列表；任一边界不是 0 点返回 None。"""
    first = _whole_day(start_at)
    last = _whole_day(end_at)
    if first is None or last is None:
        return None
    days = []
    cursor = datetime.strptime(first, '%Y-%m-%d').replace(tzinfo=BEIJING)
    stop = datetime.strptime(last, '%Y-%m-%d').replace(tzinfo=BEIJING)
    while cursor < stop:
        days.append(cursor.strftime('%Y-%m-%d'))
        cursor += timedelta(days=1)
    return days


def _window(now):
    today = datetime.fromtimestamp(float(now), BEIJING).replace(
        hour=0, minute=0, second=0, microsecond=0)
    return [(today - timedelta(days=offset)).strftime('%Y-%m-%d')
            for offset in range(WINDOW_DAYS - 1, -1, -1)]


def _blob(value):
    return zlib.compress(marshal.dumps(value), 6)


def _unblob(value):
    return marshal.loads(zlib.decompress(value))


def _signatures(builds, extra, days):
    # Version 2 serializes values without transient Python object reference counts.
    def digest(value):
        return hashlib.sha256(marshal.dumps(value, 2)).digest()
    result = {'builds': digest(builds), 'extra': digest(extra)}
    result.update((day, digest((rows, opponents, views)))
                  for day, rows, opponents, views in days)
    return result


def _daily_guard():
    from .precompute_state import foreground_busy
    if foreground_busy():
        raise InterruptedError('foreground_busy')


def _update_days(target, meta, builds, extra, days, hashes):
    """Return changed unit counts, or None to replace an old format or broad revision."""
    if not target.is_file():
        return None
    with closing(sqlite3.connect(target.resolve().as_uri() + '?mode=rw', uri=True,
                                 timeout=0)) as db:
        # The existing daily lock serializes publishers. Never replace a live WAL database.
        if db.execute('PRAGMA journal_mode').fetchone()[0] != 'delete':
            raise InterruptedError('unexpected_journal_mode')
        version = db.execute('PRAGMA data_version').fetchone()[0]
        if db.execute('PRAGMA user_version').fetchone()[0] != VERSION:
            return None
        headers = dict(db.execute("SELECT key,value FROM meta WHERE key IN ('meta','unit_hashes_v1')"))
        if 'meta' not in headers or 'unit_hashes_v1' not in headers:
            return None
        try:
            old_meta = _unblob(headers['meta'])
            old = _unblob(headers['unit_hashes_v1'])
        except (ValueError, TypeError, EOFError, zlib.error):
            return None
        if not isinstance(old_meta, dict) or old_meta.get('version') != VERSION or not isinstance(old, dict):
            return None
        if (old_meta.get('source_built_at') or 0) > (meta.get('source_built_at') or 0):
            raise InterruptedError('older_source')
        sizes = dict(db.execute('SELECT day,length(rows)+length(opponents)+length(card_views) FROM days'))
        stored = set(sizes)
        shared = {'builds': builds, 'extra': extra}
        sizes.update(db.execute("SELECT key,length(value) FROM meta WHERE key IN ('builds','extra')"))
        removed = stored - {item[0] for item in days}
        changed = {key for key in hashes if key not in sizes or hashes[key] != old.get(key)}
        # Rollback journals write old pages as well as new ones. Prefer a fresh
        # copy when a broad change would journal at least half the old payload.
        if sum(sizes.get(k, 0) for k in changed | removed) * 2 >= sum(sizes.values()):
            return None
        packed = [(day, _blob(rows), _blob(opponents), _blob(views))
                  for day, rows, opponents, views in days if day in changed]
        headers = [(key, _blob(value)) for key, value in shared.items() if key in changed]
        if old != hashes:
            headers.append(('unit_hashes_v1', _blob(hashes)))
        headers.append(('meta', _blob(meta)))
        _daily_guard()
        with db:
            db.execute('BEGIN IMMEDIATE')
            if version != db.execute('PRAGMA data_version').fetchone()[0]:
                raise InterruptedError('generation_changed')
            db.executemany('DELETE FROM days WHERE day=?', ((day,) for day in removed))
            db.executemany('INSERT INTO days VALUES(?,?,?,?) ON CONFLICT(day) DO UPDATE SET '
                           'rows=excluded.rows, opponents=excluded.opponents, card_views=excluded.card_views',
                           packed)
            db.executemany('INSERT INTO meta VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',
                           headers)
            _daily_guard()
        return len(packed), len(removed), len(changed.intersection(shared))


def _write(data_dir, meta, builds, days, log=None, extra=None):
    cache = Path(data_dir) / 'cache'
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / FILE_NAME
    _daily_guard()
    extra = extra or {}
    hashes = _signatures(builds, extra, days)
    counts = _update_days(target, meta, builds, extra, days, hashes)
    if counts is None:
        _replace_days(cache, target, meta, builds, extra, days, hashes)
        counts = (len(days), 0, 2)
        mode = 'replace'
    else:
        mode = 'delta'
    if log is not None:
        try:
            log('daily_ok days=%d views=%d bytes=%d mode=%s changed=%d removed=%d shared=%d' % (
                len(days), sum(len(item[1]) for item in days), target.stat().st_size, mode, *counts))
        except OSError:
            pass
    return target


def _replace_days(cache, target, meta, builds, extra, days, hashes):
    handle, name = tempfile.mkstemp(dir=cache, prefix='.eligible-views-daily-', suffix='.tmp')
    os.close(handle)
    temporary = Path(name)
    try:
        with closing(sqlite3.connect(str(temporary))) as db:
            db.execute('PRAGMA journal_mode=OFF')
            db.execute('PRAGMA synchronous=OFF')
            db.execute('CREATE TABLE meta(key TEXT PRIMARY KEY, value BLOB NOT NULL)')
            db.execute('CREATE TABLE days(day TEXT PRIMARY KEY, rows BLOB NOT NULL, '
                       'opponents BLOB NOT NULL, card_views BLOB NOT NULL)')
            db.executemany('INSERT INTO meta VALUES(?,?)', (
                ('meta', _blob(meta)),
                ('builds', _blob(builds)),
                ('extra', _blob(extra)),
                ('unit_hashes_v1', _blob(hashes)),
            ))
            db.executemany('INSERT INTO days VALUES(?,?,?,?)', (
                (day, _blob(rows), _blob(opponents), _blob(views))
                for day, rows, opponents, views in days))
            db.execute('PRAGMA user_version=%d' % VERSION)
            db.commit()
        os.chmod(temporary, 0o600)
        _daily_guard()
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


def build_from_snapshot(data_dir, now, log=None, snapshot_name=None):
    """从已发布的 200/200 资格快照重建日片；失败返回 None，不影响快照发布。"""
    from . import eligible_snapshot
    from .card_series import reference
    from .card_statistics import Filters
    from .statistics_rank_scope import population_scope

    name = snapshot_name or eligible_snapshot.RANK200_FILE_NAME
    database = Path(data_dir) / 'bot.sqlite3'
    try:
        with closing(sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True,
                                     timeout=2)) as db:
            db.row_factory = sqlite3.Row
            db.execute('BEGIN')
            with population_scope('200', '200'):
                loaded = eligible_snapshot._load_from(
                    db, float(now), Filters(), reference(db), name, allow_stale=True)
            db.rollback()
    except (sqlite3.Error, OSError, ValueError, TypeError):
        return None
    if loaded is None:
        return None
    meta = loaded.get('meta') or {}
    if list(meta.get('scope') or ()) != ['200', '200'] or meta.get('internal_only'):
        return None
    rows = loaded.get('rows') or []
    card_sets = loaded.get('card_sets') or {}
    if not isinstance(card_sets, dict) or not meta.get('has_card_sets'):
        return None

    window = _window(now)
    allowed = set(window)
    by_day = {day: [] for day in window}
    digest_day = {}
    view_day = {}
    for row in rows:
        day = day_key(row.get('recorded_at') or 0)
        if day not in allowed:
            continue
        by_day[day].append(row)
        digest_day.setdefault(row['digest'], day)
        view_day[(row['digest'], row['player'])] = day

    opponents_by_day = {day: {} for day in window}
    for digest, items in (loaded.get('opponents') or {}).items():
        day = digest_day.get(digest)
        if day is not None:
            opponents_by_day[day][digest] = items

    views_by_day = {day: {} for day in window}
    for key, value in (card_sets.get('views') or {}).items():
        day = view_day.get(key)
        if day is not None:
            views_by_day[day][key] = value

    source = {key: meta.get(key) for key in (
        'scope', 'internal_only', 'quality_enabled', 'rank_membership_version',
        'rank_unknown', 'rank_pending',
        'roster_members', 'roster_available', 'roster_updated_at', 'revision',
        'views', 'has_card_sets', 'incremental_version')}
    daily_meta = dict(
        version=VERSION,
        built_at=float(now),
        source_built_at=loaded.get('built_at'),
        source_stale=bool(loaded.get('stale')),
        source=source,
        roster=loaded.get('roster'),
        diagnostics=loaded.get('diagnostics') or {},
        window_start=window[0],
        window_end=window[-1],
    )
    builds = card_sets.get('builds') or {}
    payload = [(day, by_day[day], opponents_by_day[day], views_by_day[day]) for day in window]
    lock = None
    try:
        cache = Path(data_dir) / 'cache'
        cache.mkdir(parents=True, exist_ok=True)
        lock = open(cache / 'eligible-views-daily.lock', 'w', encoding='utf-8')
        try:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except ImportError:
            pass
        except OSError:
            return None
        return _write(data_dir, daily_meta, builds, payload, log, extra=card_sets.get('extra'))
    except (OSError, sqlite3.Error):
        return None
    finally:
        if lock is not None:
            try:
                lock.close()
            except OSError:
                pass


def load_range(data_dir, db, now, start_at, end_at, catalog):
    """读取整日范围的日片，返回与 report_basis 同构的 basis；不可用时返回 None。"""
    days = range_days(start_at, end_at)
    if not days:
        return None
    path = Path(data_dir) / 'cache' / FILE_NAME
    if not path.is_file():
        return None
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True,
                                     timeout=0.2)) as cache:
            cache.execute('BEGIN')
            meta_row = cache.execute("SELECT value FROM meta WHERE key='meta'").fetchone()
            builds_row = cache.execute("SELECT value FROM meta WHERE key='builds'").fetchone()
            if meta_row is None or builds_row is None:
                return None
            meta = _unblob(meta_row[0])
            builds = _unblob(builds_row[0])
            extra_row = cache.execute("SELECT value FROM meta WHERE key='extra'").fetchone()
            extra = _unblob(extra_row[0]) if extra_row else {}
            if meta.get('version') != VERSION:
                return None
            if not 0 <= float(now) - float(meta.get('built_at') or 0) <= MAX_AGE:
                return None
            source = meta.get('source') or {}
            if list(source.get('scope') or ()) != ['200', '200'] or source.get('internal_only'):
                return None
            if not source.get('has_card_sets'):
                return None
            from .statistics_quality import enabled as quality_enabled
            if bool(source.get('quality_enabled')) != bool(quality_enabled(Path(data_dir) / 'bot.sqlite3')):
                return None
            version = source.get('rank_membership_version')
            if not isinstance(version, str) or not version:
                return None
            stored = {row[0] for row in cache.execute('SELECT day FROM days')}
            if any(day not in stored for day in days):
                return None
            rows = []
            opponents = {}
            views = {}
            for day in days:
                item = cache.execute('SELECT rows,opponents,card_views FROM days WHERE day=?',
                                     (day,)).fetchone()
                if item is None:
                    return None
                rows.extend(_unblob(item[0]))
                opponents.update(_unblob(item[1]))
                views.update(_unblob(item[2]))
            cache.rollback()
    except (sqlite3.Error, OSError, ValueError, TypeError, zlib.error, EOFError):
        return None

    kept = [row for row in rows if float(row.get('expires_at') or 0.0) > float(now)]
    keys = {(row['digest'], row['player']) for row in kept}
    if len(kept) != len(rows):
        digests = {row['digest'] for row in kept}
        opponents = {digest: items for digest, items in opponents.items() if digest in digests}
        views = {key: value for key, value in views.items() if key in keys}
        rows = kept
    from .card_series import SEMANTICS
    built_at = float(meta.get('source_built_at') or meta.get('built_at') or now)
    age = max(0.0, float(now) - built_at)
    # 与 report_basis 一致：沿用日片自己的成员资格身份，不冒充当前版本。
    from .statistics_rank_scope import current
    scope = current()
    if scope is not None:
        scope['rank_membership_version'] = version
        scope['unknown'].update(source.get('rank_unknown') or ())
        scope['pending'].update(source.get('rank_pending') or ())
    basis = dict(
        roster=meta.get('roster') or {},
        classification_revision=int(source.get('revision') or 0),
        views=rows,
        diagnostics=dict(meta.get('diagnostics') or {}),
        series_reference=dict(status=catalog.get('status'), revision=catalog.get('revision'),
                              semantics=SEMANTICS),
        snapshot=dict(built_at=built_at, age=round(age, 1),
                      stale=bool(meta.get('source_stale')),
                      derived=False, revision_delta=0, new_builds=0),
    )
    if opponents:
        basis['opponents'] = opponents
    basis['card_sets'] = dict(views=views, builds=builds,
                              extra={k:v for k,v in extra.items() if k in keys})
    return basis
