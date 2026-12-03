"""单卡胜率的前台查询。调用方负责排队、鉴权和展示。"""
import sqlite3
from contextlib import closing
from pathlib import Path

from . import card_winrate, qq_card_cache
from .card_identity import canonical


PROFILE_LIMIT = 20


def cached(database, data_dir, now, card_name=None, *, code=None,
           limit=card_winrate.MATCHUP_LIMIT):
    """锁外只读取可用档案，返回 (结果或 None, 已知卡号或 None)。"""
    if type(limit) is not int or not 1 <= limit <= PROFILE_LIMIT:
        raise ValueError('bad_param')
    key = 'payload' if limit <= card_winrate.MATCHUP_LIMIT else 'payload20'
    def read(name=None, card_code=None):
        return qq_card_cache.winrate_get(database, data_dir, now, name, code=card_code,
                                         limit=limit, payload_key=key, allow_stale=True)

    result, known_code = read(card_name, code)
    if result is not None or known_code is None:
        return result, known_code
    # Look up the verified identity before the caller queues a cache miss.
    uri = Path(database).resolve().as_uri() + '?mode=ro'
    try:
        with closing(sqlite3.connect(uri, uri=True, timeout=5)) as db:
            canonical_code = canonical(db, known_code)
    except (sqlite3.Error, OSError):
        return None, known_code
    if canonical_code != known_code:
        return read(card_code=canonical_code)
    return None, known_code


def query(database, data_dir, replay_root, now, card_name=None, *, code=None,
          limit=card_winrate.MATCHUP_LIMIT, on_publish_failure=None):
    """在调用方取得原有计算槽后复读。一次补齐共用档案，再按 limit 返回。"""
    result, known_code = cached(database, data_dir, now, card_name, code=code, limit=limit)
    if result is not None:
        return result

    if known_code is None:
        lookup_code, _ = card_winrate.resolve_card(database, card_name)
        result, known_code = cached(database, data_dir, now, code=lookup_code, limit=limit)
        if result is not None:
            return result

    full = card_winrate.collect(database, replay_root, now, code=known_code, limit=PROFILE_LIMIT)
    short = card_winrate.shrink(full, card_winrate.MATCHUP_LIMIT)
    stored = qq_card_cache.winrate_put(database, full['card'], short, now, payload20=full,
                                       allow_stale=True)
    if not stored and on_publish_failure is not None:
        on_publish_failure('单卡胜率档案未发布，具体原因见cache_write，后台按原预算续批。')
    if limit == PROFILE_LIMIT:
        return full
    if limit == card_winrate.MATCHUP_LIMIT:
        return short
    return card_winrate.shrink(full, limit)


def _timestamp(value):
    import math
    if type(value) in (int, float) and value >= 0 and (type(value) is int or math.isfinite(value)):
        return value
    return None


def _published_membership(database, now, quality):
    """Read only the header of the atomically published two-sided ranking snapshot."""
    from . import eligible_snapshot
    target = eligible_snapshot.path(database, eligible_snapshot.RANK200_FILE_NAME)
    uri = target.resolve().as_uri() + '?mode=ro&immutable=1'
    try:
        with closing(sqlite3.connect(uri, uri=True)) as db:
            meta = eligible_snapshot._meta(db) or {}
    except (OSError, sqlite3.Error, ValueError):
        return None
    built = _timestamp(meta.get('built_at'))
    if (meta.get('version') == eligible_snapshot.VERSION and meta.get('scope') == ['200', '200']
            and meta.get('quality_enabled') is quality and built is not None
            and 0 <= now - built <= eligible_snapshot.FRESH_AGE):
        version = meta.get('rank_membership_version')
        if isinstance(version, str) and version:
            return version, built
    return None


def _metric_scopes(data):
    from .query_evidence import MetricScope
    criteria = {
        'used': 'main-deck copies > 0; observed use',
        'not_used': 'main-deck copies > 0; complete usage process and no use',
        'opening': 'main-deck copies > 0; card in starting hand',
        'opening_not': 'main-deck copies > 0; known starting hand without card',
    }
    qualifiers = {'all': 'all games including unknown game number', 'main': 'game 1',
                  'side': 'known game number >= 2'}
    for split, qualification in qualifiers.items():
        section = data if split == 'all' else data['sections'].get(split, {})
        for arm, criterion in criteria.items():
            group = section if split == 'all' and arm == 'used' else section.get(arm, {})
            if not group:
                continue
            base = group.get('matchups', {}).get('base') if arm in ('used', 'opening') else group.get('base')
            if not isinstance(base, dict):
                continue
            missing = base.get('unknown_outcome')
            yield MetricScope(segment=f'{split}.{arm}', ranking_basis='snapshot_current',
                              self_rank_range=(1, 200), opponent_rank_range=(1, 200),
                              sample_unit='player_game_perspective',
                              inclusion=f'{qualification}; {criterion}; uniquely matched opponent',
                              denominator='wins+losses+draws',
                              missing_count=missing if type(missing) is int and missing >= 0 else None)


def evidence(database, data_dir, now, card_name=None, *, code=None,
             limit=card_winrate.MATCHUP_LIMIT, allow_stale=True):
    """Read published win-rate evidence. No query slot, compute, refresh or publication."""
    import zlib
    from dataclasses import replace
    from .card_usage_pie import resolve_card
    from .query_evidence import ArtifactProvenance, CardIdentityMeta, EvidenceResult
    from .statistics_quality import cache_compatible

    if type(limit) is not int or not 1 <= limit <= PROFILE_LIMIT or type(allow_stale) is not bool:
        raise ValueError('bad_param')
    if code is None:
        try:
            code, _ = resolve_card(data_dir, card_name)
        except (ValueError, OSError, sqlite3.Error):
            return EvidenceResult(reason='card_unresolved')
    if type(code) is not int or not 1 <= code <= 4294967295:
        return EvidenceResult(reason='card_unresolved')
    card = CardIdentityMeta(requested_code=code)
    artifact = ArtifactProvenance()

    def reject(reason):
        return EvidenceResult(reason=reason, artifact=artifact, card=card)

    # The equivalence helper uses only PRAGMA database_list to locate its published JSON.
    try:
        uri = Path(database).resolve().as_uri() + '?mode=ro&immutable=1'
        with closing(sqlite3.connect(uri, uri=True)) as conn:
            canonical_code = canonical(conn, code)
    except (OSError, sqlite3.Error):
        canonical_code = None
    keys = dict.fromkeys(k for k in (canonical_code, code) if k is not None)
    for key in keys:
        try:
            item = qq_card_cache._read_gzip(qq_card_cache.winrate_path(database, key))
            break
        except FileNotFoundError:
            continue
        except (OSError, ValueError, EOFError, zlib.error):
            return reject('format_incompatible')
    else:
        from .card_usage_pie import _card_index
        known = _card_index(data_dir)
        if (canonical_code is not None and canonical_code != code) or str(code) in known:
            card = CardIdentityMeta(code, canonical_code)
            return reject('archive_missing')
        return reject('card_unresolved' if known or canonical_code is None else 'archive_missing')

    if not isinstance(item, dict):
        return reject('format_incompatible')
    built = _timestamp(item.get('built_at'))
    quality = item.get('quality_enabled')
    artifact = ArtifactProvenance(source='qq-card-winrate', built_at=built,
                                  quality_enabled=quality if type(quality) is bool else None,
                                  saved_at=_timestamp(item.get('saved_at')))
    if (type(item.get('version')) is not int or item['version'] != qq_card_cache.VERSION
            or type(item.get('code')) is not int or item['code'] != key or built is None or built > now):
        return reject('format_incompatible')
    if type(quality) is not bool or not cache_compatible(item, database):
        return reject('quality_incompatible')
    short = item.get('payload')
    full = item.get('payload20')
    candidates = (short, full) if limit <= card_winrate.MATCHUP_LIMIT else (full, short)
    too_short = False
    for payload in candidates:
        if not isinstance(payload, dict) or payload.get('schema') != card_winrate.SCHEMA:
            continue
        sections = payload.get('sections')
        matchups = payload.get('matchups')
        if not isinstance(sections, dict) or not isinstance(matchups, dict):
            continue
        capacity = matchups.get('limit', card_winrate.MATCHUP_LIMIT if payload is short else PROFILE_LIMIT)
        if type(capacity) is not int or not 1 <= capacity <= PROFILE_LIMIT:
            continue
        if capacity < limit:
            too_short = True
            continue
        break
    else:
        return reject('limit_exceeded_short_archive' if too_short else 'format_incompatible')

    archived_code = payload.get('card')
    if (type(archived_code) is not int or (canonical_code is not None and archived_code != canonical_code)
            or (canonical_code is None and archived_code != code) or payload.get('code') not in (key, archived_code)):
        return reject('card_unresolved')
    card = CardIdentityMeta(code, archived_code)
    version = payload.get('rank_membership_version')
    as_of = _timestamp(item.get('as_of', payload.get('generated_at')))
    artifact = replace(artifact, as_of=as_of,
                       rank_membership_version=version if isinstance(version, str) and version else None)
    if not artifact.rank_membership_version or item.get('rank_membership_version', version) != version:
        return reject('membership_incompatible')
    for declared in (item.get('scope'), payload.get('scope')):
        if declared is not None and declared not in (['200', '200'], [200, 200]):
            return reject('membership_incompatible')
    if 'quality_enabled' in payload and payload['quality_enabled'] is not quality:
        return reject('quality_incompatible')
    if now - built > qq_card_cache.WINRATE_MAX_AGE:
        artifact = replace(artifact, stale=True)
        return reject('stale_not_allowed')
    reference = _published_membership(database, now, quality)
    stale = True if item.get('stale') is True else None
    if reference is not None and stale is None:
        ref_version, ref_at = reference
        if ref_version == version:
            stale = False
        elif ref_at >= built:
            stale = True
    artifact = replace(artifact, stale=stale)
    if not allow_stale and stale is not False:
        return reject('stale_not_allowed' if stale else 'membership_incompatible')
    try:
        data = card_winrate.shrink(payload, limit)
        if not {'main', 'side'} <= data['sections'].keys():
            return reject('format_incompatible')
        arms = [data, data.get('opening', {})]
        for section in data['sections'].values():
            arms.extend([section.get('used', {}), section.get('opening', {})])
        for arm in arms:
            population = arm.get('matchups', {}).get('population')
            if population is not None and population != 'self_and_opponent_current_top200':
                return reject('membership_incompatible')
        base = data['matchups'].get('base')
        if (not isinstance(base, dict) or
                any(type(base.get(k)) is not int or base[k] < 0 for k in ('wins', 'losses', 'draws'))):
            return reject('format_incompatible')
        metrics = tuple(_metric_scopes(data))
    except (TypeError, ValueError, AttributeError, KeyError, IndexError):
        return reject('format_incompatible')
    return EvidenceResult(data=data, artifact=artifact, card=card, metrics=metrics)

