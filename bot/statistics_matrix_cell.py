"""P09 矩阵格子展开：该组合我方抽到后胜率较高的卡 + 该组合录像。

口径（与既有统计一致，不新造）：
- 只取"行玩家视角"的小局：行=我方卡组，列=对手卡组，方向固定；
- 抽到只认 stat_card_facts.drawn=1，且该卡必须在当局我方主卡组构筑内；
  未知/不完整抽卡记录不算抽到，也不当 0%；
- 门槛 = 该卡抽到且已知胜负的小局数 / 本格已知胜负视角数，按百分比精确比较（含边界），默认 10%；
- 不在这里重复组合总体/先攻/后攻胜率，也不输出牌手名单；那部分由矩阵格子自身展示。
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from pathlib import Path
import hashlib
import json
import os
import secrets
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

from .statistics_matrix import matching_views
import time

from .card_identity import reference as identity_reference
from .card_search import card_name
from .statistics_card_names import index as card_name_index
from .top100 import eligible_views
from .statistics_rank_scope import current as rank_scope

VERSION = 1
MAX_CARDS = 50
_BASIS_MAX_AGE = 8 * 3600
_LIVE_MAX_AGE = 300
_RESULT_MAX = 128
_ENTRY_MAX_BYTES = 2 * 1024 * 1024


def _key(*parts):
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode('utf8')).hexdigest()


def _publish(path, write):
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        write(temporary)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def publish_cell_basis(matrix_path, matrix, groups, builds_rowid):
    """Write one independently compressed entry per matchup from the existing matrix run."""
    stamp = matrix_path.stat().st_mtime_ns

    def write(path):
        with ZipFile(path, 'w', compression=ZIP_DEFLATED, compresslevel=1) as archive:
            archive.writestr('meta.json', json.dumps(dict(
                version=VERSION, generated_at=matrix['generated_at'], stamp=stamp,
                revision=matrix['classification_revision'], builds_rowid=builds_rowid,
                rank_membership_version=matrix.get('rank_membership_version'),
                rank_scope=matrix['rank_scope'],
                seat_games={str(seat): len({item['digest'] for samples in groups.values()
                                            for item in samples if item['first_player'] == seat})
                            for seat in (0, 1)})))
            for (row, column), samples in groups.items():
                archive.writestr(_key(row, column), json.dumps(samples, ensure_ascii=False))

    _publish(matrix_path.with_suffix('.cells.zip'), write)


def _read_basis(data_dir, now, row, column, revision, builds_rowid):
    matrix_path = data_dir / 'cache' / 'matrix-200-200.json'
    try:
        with ZipFile(matrix_path.with_suffix('.cells.zip')) as archive:
            meta = json.loads(archive.read('meta.json'))
            from .statistics_rank_scope import membership_matches
            if not membership_matches(data_dir / 'bot.sqlite3', meta, now, allow_stale=True):
                return None
            # Same conservative revision allowance as the existing eligibility snapshot.
            if (meta['version'] != VERSION or revision is None
                    or not 0 <= revision - meta['revision'] <= builds_rowid - meta['builds_rowid']
                    or not 0 <= now - meta['generated_at'] <= _BASIS_MAX_AGE
                    or meta['stamp'] != matrix_path.stat().st_mtime_ns):
                return None
            try:
                entry = archive.getinfo(_key(row, column))
            except KeyError:
                # An absent group may be new since the last matrix refresh.
                return None
            if entry.file_size <= _ENTRY_MAX_BYTES:
                return meta, json.loads(archive.read(entry))
    except (OSError, BadZipFile, KeyError, ValueError, TypeError, RuntimeError):
        pass
    return None


def _exclusions_changed(db, samples):
    players = {(s['digest'], s['player']) for s in samples}
    digests = list({d for d, _ in players})
    for offset in range(0, len(digests), 500):
        chunk = digests[offset:offset + 500]
        marks = ','.join('?' for _ in chunk)
        sql = "SELECT digest,player FROM stat_exclusions WHERE scope='default' AND digest IN (%s)" % marks
        if any(not player or (digest, player) in players
               for digest, player in db.execute(sql, chunk)):
            return True
    return False


def _read_result(path, now, ttl):
    try:
        if path.stat().st_size <= _ENTRY_MAX_BYTES:
            item = json.loads(path.read_text(encoding='utf8'))
            if 0 <= now - item['saved'] <= ttl and now < item['expires']:
                return item
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return None


def _write_result(path, now, payload, samples):
    try:
        item = dict(saved=now, expires=min(s['expires_at'] for s in samples),
                    payload=payload, samples=samples)
        encoded = json.dumps(item, ensure_ascii=False).encode('utf8')
        if len(encoded) > _ENTRY_MAX_BYTES:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        _publish(path, lambda tmp: tmp.write_bytes(encoded))
        entries = sorted(path.parent.glob('*.json'), key=lambda f: f.stat().st_mtime_ns,
                         reverse=True)
        for entry in entries[_RESULT_MAX:]:
            entry.unlink(missing_ok=True)
    except OSError:
        pass


MAX_RECORDINGS = 200
OUTCOMES = ('win', 'loss', 'draw')

# 矩阵格刚算出的候选样本只在本进程保留 120 秒，供紧随其后的 Side 按需分析
# 复用同一集合；不是持久缓存，也不写磁盘。token 不可猜，不暴露玩家数据。
_CELL_SAMPLE_TTL = 120.0
_CELL_SAMPLE_MAX = 16
_CELL_SAMPLES = {}
_CELL_SAMPLE_ORDER = []


def _remember_cell_samples(samples):
    now = time.time()
    token = secrets.token_urlsafe(12)[:16]
    _CELL_SAMPLES[token] = (now, list(samples))
    _CELL_SAMPLE_ORDER.append((now, token))
    while _CELL_SAMPLE_ORDER and (len(_CELL_SAMPLES) > _CELL_SAMPLE_MAX
                                  or _CELL_SAMPLE_ORDER[0][0] < now - _CELL_SAMPLE_TTL):
        _, old = _CELL_SAMPLE_ORDER.pop(0)
        _CELL_SAMPLES.pop(old, None)
    return token


def cached_cell_samples(token):
    if not token:
        return None
    entry = _CELL_SAMPLES.get(str(token))
    if not entry or entry[0] < time.time() - _CELL_SAMPLE_TTL:
        return None
    return entry[1]


def threshold_value(raw):
    text = str(raw if raw is not None else '10').strip()
    if not text or len(text) > 10 or 'e' in text.lower():
        raise ValueError('样本占比无效。')
    if len(text.partition('.')[2]) > 6:
        raise ValueError('样本占比最多 6 位小数。')
    try:
        value = Decimal(text)
    except (InvalidOperation, ValueError):
        raise ValueError('样本占比无效。')
    if not value.is_finite() or value < 0 or value > 100:
        raise ValueError('样本占比应在 0 到 100 之间。')
    return value


def parse_limit(raw):
    text = str(raw if raw is not None else MAX_CARDS).strip()
    if not text.isdigit() or len(text) > 4:
        raise ValueError('显示行数无效。')
    return max(1, min(MAX_CARDS, int(text)))


def _names(db, replay_root):
    data_dir = Path(replay_root).parent if Path(replay_root).name == 'replays' else Path(replay_root)
    try:
        cards = card_name_index(data_dir)
    except Exception:
        return {}
    return {int(code): card_name(info) for code, info in cards.items() if str(code).isdigit()}


def query(db, replay_root, now, row, column, first_player=None, internal_only=False,
          threshold='10', limit=MAX_CARDS, *, data_dir=None, ranges=None,
          require_basis=False, start_at=None, end_at=None):
    if not (row is None or isinstance(row, str)) or not (column is None or isinstance(column, str)):
        raise ValueError('卡组条件无效。')
    row = row.strip() if isinstance(row, str) else None
    column = column.strip() if isinstance(column, str) else None
    if (isinstance(row, str) and (not row or len(row) > 128)) or \
            (isinstance(column, str) and (not column or len(column) > 128)):
        raise ValueError('卡组条件无效。')
    if first_player is not None and type(first_player) is not bool:
        raise ValueError('先后攻条件无效。')
    ratio = threshold_value(threshold)
    limit = parse_limit(limit)

    path = None
    snapshot = None
    from .statistics_rank_scope import membership_version
    rank_version = membership_version(db, now) if ranges and '200' in ranges else None
    if rank_version is not None and rank_scope() is not None:
        rank_scope()['rank_membership_version'] = rank_version
    if data_dir is not None and ranges is not None:
        data_dir = Path(data_dir)
        revision_row = db.execute(
            'SELECT revision FROM stat_classification_state WHERE singleton=1').fetchone()
        revision = revision_row[0] if revision_row is not None else None
        if ranges == ('200', '200') and not internal_only:
            builds_rowid = db.execute('SELECT COALESCE(MAX(rowid),0) FROM stat_builds').fetchone()[0]
            snapshot = _read_basis(data_dir, now, row, column, revision, builds_rowid)
            if snapshot is not None and _exclusions_changed(db, snapshot[1]):
                snapshot = None
        if require_basis and snapshot is None:
            return None
        if snapshot is not None:
            rank_version = snapshot[0]['rank_membership_version']
            if rank_scope() is not None:
                rank_scope()['rank_membership_version'] = rank_version
        key = _key(VERSION, ranges, rank_version, row, column, first_player, internal_only,
                   str(ratio.normalize()), limit, start_at, end_at,
                   (snapshot[0]['stamp'],) if snapshot else (None, revision))
        path = data_dir / 'query-cache' / 'matrix-cell' / (key + '.json')
        cached = _read_result(path, now, _BASIS_MAX_AGE if snapshot else _LIVE_MAX_AGE)
        if cached is not None and (snapshot is not None or not _exclusions_changed(db, cached['samples'])):
            payload = cached['payload']
            payload['filters']['threshold'] = str(ratio)
            return dict(payload, side_token=_remember_cell_samples(cached['samples']))

    if snapshot is None:
        basis = None
        if start_at is not None and end_at is not None and ranges == ('200', '200') and data_dir is not None:
            from .statistics_daily_views import load_range
            from .card_series import reference
            try:
                basis = load_range(Path(data_dir), db, now, start_at, end_at, reference(db))
            except (OSError, ValueError, TypeError, KeyError):
                basis = None
            if basis is not None:
                current = rank_scope()
                if current is not None and current.get('rank_membership_version'):
                    rank_version = current['rank_membership_version']
        if basis is None:
            basis = eligible_views(db, replay_root, now, internal_only, annotate_series=False)
        matched = [dict(view, opponent=opponent)
                   for view, other_label, opponent in matching_views(db, basis, start_at=start_at, end_at=end_at)
                   if view['deck_type'] == row and other_label == column]
    else:
        matched = snapshot[1]
    samples = [sample for sample in matched if sample['expires_at'] > now and
               (first_player is None or sample['first_player'] == int(first_player)) and
               (start_at is None or sample['recorded_at'] >= start_at) and
               (end_at is None or sample['recorded_at'] < end_at)]

    known = [s for s in samples if s['outcome'] in OUTCOMES]
    denominator = len(known)

    builds = {s['build'] for s in samples}
    main = {}
    if builds:
        marks = ','.join('?' for _ in builds)
        for item in db.execute("SELECT build,code,SUM(copies) copies FROM stat_build_cards "
                               "WHERE partition='main' AND copies>0 AND build IN (%s) GROUP BY build,code" % marks,
                               list(builds)):
            main.setdefault(item['build'], set()).add(item['code'])

    facts = {}
    digests = {s['digest'] for s in samples}
    if digests:
        marks = ','.join('?' for _ in digests)
        for item in db.execute('SELECT digest,player,code FROM stat_card_facts WHERE drawn=1 AND digest IN (%s)'
                               % marks, list(digests)):
            facts.setdefault((item['digest'], item['player']), set()).add(item['code'])

    mapping, _, _ = identity_reference(db)
    stats = {}
    for sample in known:
        carried = main.get(sample['build'], ())
        for raw in facts.get((sample['digest'], sample['player']), ()):
            if raw not in carried:
                continue
            code = mapping.get(raw, (raw,))[0]
            item = stats.setdefault(code, dict(n=0, wins=0, losses=0))
            item['n'] += 1
            item['wins'] += sample['outcome'] == 'win'
            item['losses'] += sample['outcome'] == 'loss'

    names = _names(db, replay_root)
    cards = []
    for code, item in stats.items():
        games = item['n']
        if not denominator or not games:
            continue
        if Decimal(games) * 100 < ratio * denominator:
            continue
        cards.append(dict(code=code, name=names.get(code) or ('#' + str(code)), n=games,
                          wins=item['wins'], losses=item['losses'], draws=games - item['wins'] - item['losses'],
                          rate=round(100 * item['wins'] / games, 1),
                          sample_percentage=round(100 * games / denominator, 2)))
    cards.sort(key=lambda card: (-card['rate'], -card['n'], card['code']))
    total_cards = len(cards)
    shown = cards[:limit]

    recordings = {}
    for sample in samples:
        if sample['digest'] in recordings:
            continue
        recordings[sample['digest']] = dict(
            digest=sample['digest'], player=sample['player'], opponent=sample['opponent'],
            outcome=sample['outcome'], first_player=sample['first_player'],
            recorded_at=sample['recorded_at'])
    ordered = sorted(recordings.values(), key=lambda item: item['recorded_at'], reverse=True)

    notes = []
    if not denominator:
        notes.append('本组合没有已知胜负的小局，胜率与排行不计算。')
    elif not total_cards:
        notes.append('本组合没有达到门槛的抽到记录；可降低样本占比。')
    if total_cards > len(shown):
        notes.append('共 %d 张达到门槛，只显示前 %d 张。' % (total_cards, len(shown)))
    payload = dict(
        rank_membership_version=rank_version,
        version=VERSION, row=row, column=column,
        filters=dict(first='all' if first_player is None else ('first' if first_player else 'second'),
                     internal=bool(internal_only), threshold=str(ratio),
                     start_at=start_at, end_at=end_at),
        perspectives=len(samples), small_games=len({s['digest'] for s in samples}),
        denominator=denominator, unknown=len(samples) - denominator,
        cards=shown, cards_total=total_cards, truncated=total_cards > len(shown),
        recordings=ordered[:MAX_RECORDINGS], recordings_total=len(ordered),
        notes=notes,
    )
    if snapshot is not None:
        payload['generated_at'] = snapshot[0]['generated_at']
        payload['rank_scope'] = snapshot[0]['rank_scope']
    scope = rank_scope()
    if path is not None and samples and (snapshot is not None or
                                        not scope or not (scope['unknown'] or scope['pending'])):
        _write_result(path, now, payload, samples)
    return dict(payload, side_token=_remember_cell_samples(samples))
