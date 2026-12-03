"""Read one published card profile. No statistics slots, producer imports or live fallback."""
from contextlib import closing
from dataclasses import asdict
import math
from pathlib import Path
import sqlite3
import zlib

from . import card_identity, card_winrate_query, qq_card_cache
from .query_evidence import (EvidenceArtifact11, EvidenceMetric11, EvidenceSection11,
                             PROFILE_SECTIONS, envelope_11, valid_segment_data_11)
from .statistics_card_names import public_index
from .statistics_quality import cache_compatible


def projection_path(database, code):
    return qq_card_cache.snapshot_path(database).parent / 'qq-card-profile' / f'{int(code)}.json.gz'


def _timestamp(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def projection_header_reason(item, code, database, now):
    if (not isinstance(item, dict) or type(item.get('version')) is not int or item['version'] != 1
            or type(item.get('snapshot_version')) is not int
            or item['snapshot_version'] != qq_card_cache.VERSION
            or type(item.get('code')) is not int or item['code'] != code
            or not _timestamp(item.get('built_at')) or item['built_at'] > now):
        return 'format_incompatible'
    for key in ('stale', 'quality_enabled'):
        if item.get(key) is not None and type(item[key]) is not bool:
            return 'format_incompatible'
    version = item.get('rank_membership_version')
    if version is not None and (not isinstance(version, str) or not version):
        return 'format_incompatible'
    if item.get('as_of') is not None and not _timestamp(item['as_of']):
        return 'format_incompatible'
    if item.get('scope') != [1, 100] or not all(type(v) is int for v in item['scope']):
        return 'membership_incompatible'
    if item.get('quality_enabled') is not None and not cache_compatible(item, database):
        return 'quality_incompatible'
    if now - item['built_at'] > qq_card_cache.SNAPSHOT_MAX_AGE:
        return 'stale_not_allowed'
    return None


def _read_projection(database, code, now, allow_stale):
    try:
        item = qq_card_cache._read_gzip(projection_path(database, code))
    except FileNotFoundError:
        return None, None, 'index_missing'
    except (OSError, ValueError, EOFError, zlib.error):
        return None, None, 'format_incompatible'
    reason = projection_header_reason(item, code, database, now)
    if reason and reason != 'stale_not_allowed':
        return None, None, reason
    built = item['built_at']
    stale = True if now - built > qq_card_cache.SNAPSHOT_FRESH_AGE else item.get('stale')
    artifact = EvidenceArtifact11(artifact_ref='top100', source='qq-card-snapshot',
                                  built_at=built, as_of=item.get('as_of'), stale=stale,
                                  rank_membership_version=item.get('rank_membership_version'),
                                  quality_enabled=item.get('quality_enabled'))
    if not allow_stale and stale is not False:
        reason = 'stale_not_allowed'
    return item, artifact, reason


def _consistent(name, data):
    current = data['current']
    if not 0 <= current <= data['total_players'] == 100:
        return False
    if name == 'usage':
        return (data['excluded'] == 100 - current
                and data['total_total'] == data['main_total'] + data['side_total']
                and all(sum(data[k].values()) == current for k in ('main_dist', 'side_dist', 'total_dist')))
    if data['items_total'] != len(data['items']) or sum(g['players'] for g in data['items']) != current:
        return False
    for group in data['items']:
        for name in ('main', 'side', 'total'):
            bucket = group[name]
            if (not 0 <= bucket['used'] <= bucket['known'] <= group['players']
                    or (bucket['rate'] is None) != (bucket['known'] == 0)):
                return False
    return True


def _top100_sections(database, code, now, allow_stale, requested, limit, artifacts, metrics):
    item, artifact, reason = _read_projection(database, code, now, allow_stale)
    ref = artifact.artifact_ref if artifact else None
    if artifact:
        artifacts.append(artifact)
    sections = {}
    for name in requested:
        problem = reason
        if not problem:
            if name not in item:
                problem = 'section_missing'
            elif not valid_segment_data_11(name, item[name]) or not _consistent(name, item[name]):
                problem = 'format_incompatible'
        if problem:
            sections[name] = EvidenceSection11(reason=problem, artifact_ref=ref)
            continue
        data = item[name]
        if name == 'flow':
            data = dict(data, items=data['items'][:limit])
        sections[name] = EvidenceSection11(data=data, artifact_ref=ref)
        for partition in ('main', 'side', 'total'):
            if name == 'flow' and partition == 'side':
                inclusion = 'confirmed first game and later game; positive net increase'
                denominator = 'players with observed side comparison in group'
            else:
                inclusion = ('selected first game; observed side increase is a lower bound'
                             if partition != 'main' else 'selected first game with main deck')
                denominator = ('players in group with a first-game build'
                               if name == 'flow' else 'players with selected first game')
            metrics.append(EvidenceMetric11(
                artifact_ref=ref, segment=f'{name}.{partition}', ranking_basis='snapshot_current',
                self_rank_range=(1, 100), sample_unit='player', inclusion=inclusion,
                denominator=denominator, excluded_count=data['total_players'] - data['current'],
                source_time=artifact.as_of if artifact.as_of is not None else artifact.built_at))
    return sections


def profile(database, data_dir, now, *, code, sections=None, limit=20, allow_stale=True):
    if type(code) is not int or not 1 <= code <= 4294967295:
        raise ValueError('bad_code')
    requested = PROFILE_SECTIONS if sections is None else (
        sections.split(',') if isinstance(sections, str) else sections)
    if (not isinstance(requested, (list, tuple)) or not requested or
            any(k not in PROFILE_SECTIONS for k in requested) or len(set(requested)) != len(requested)
            or type(allow_stale) is not bool or type(limit) is not int or not 1 <= limit <= 20):
        raise ValueError('bad_param')
    try:
        with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro&immutable=1',
                                     uri=True)) as db:
            identity = card_identity.identity(db, code)
    except (sqlite3.Error, OSError):
        identity = {}
    key = identity.get('canonical_card', code)
    result = {}
    artifacts = []
    metrics = []
    known = bool(key != code)
    if 'card_meta' in requested:
        catalog = public_index(data_dir)
        info = next((catalog[str(n)] for n in dict.fromkeys([key, code, *identity.get('codes', [])])
                     if str(n) in catalog), None)
        if info is None:
            result['card_meta'] = EvidenceSection11(reason='card_unresolved' if catalog else 'archive_missing')
        else:
            known = True
            artifacts.append(EvidenceArtifact11(artifact_ref='catalog', source='cards.json'))
            text = info.get('text') or {}
            data = dict(code=info['id'], name=info.get('cn_name') or text.get('name') or info.get('sc_name') or None,
                        description=info.get('description') or text.get('desc') or None)
            reason = None if valid_segment_data_11('card_meta', data) else 'format_incompatible'
            if not allow_stale and reason is None:
                reason = 'stale_not_allowed'  # cards.json has no publisher freshness assertion.
            result['card_meta'] = EvidenceSection11(None if reason else data, reason, 'catalog')
    top100 = [k for k in requested if k in ('usage', 'flow')]
    if top100:
        result.update(_top100_sections(database, key, now, allow_stale, top100, limit, artifacts, metrics))
        known |= any(result[k].data is not None for k in top100)
    if 'winrate' in requested:
        # The legacy function's miss diagnostic may initialize the merged expansion catalog.
        # Resolve an absent file here using only cards.json and the verified identity.
        if any(qq_card_cache.winrate_path(database, n).is_file() for n in {key, code}):
            win = card_winrate_query.evidence(database, data_dir, now, code=code, limit=limit,
                                              allow_stale=allow_stale)
            artifact = EvidenceArtifact11(artifact_ref='winrate', source_schema_version='1.0',
                                          **asdict(win.artifact))
            artifacts.append(artifact)
            reason = win.reason
            if reason is None:
                # shrink() already bounds ordinary matchup rows. Popular rows are a separate list.
                arms = [win.data, win.data.get('opening')]
                for split in ('main', 'side'):
                    block = win.data['sections'][split]
                    arms.extend([block.get('used'), block.get('opening')])
                for arm in arms:
                    popular = arm.get('popular_matchups') if isinstance(arm, dict) else None
                    if isinstance(popular, dict) and isinstance(popular.get('rows'), list):
                        popular['rows'] = popular['rows'][:limit]
            if reason is None and not valid_segment_data_11('winrate', win.data):
                reason = 'format_incompatible'
            result['winrate'] = EvidenceSection11(None if reason else win.data, reason, 'winrate')
            if win.card.canonical_code is not None:
                known = True
            if reason is None:
                for scope in win.metrics:
                    fields = asdict(scope)
                    fields.update(segment='winrate.' + scope.segment,
                                  source_time=artifact.as_of if artifact.as_of is not None else artifact.built_at)
                    metrics.append(EvidenceMetric11(artifact_ref='winrate', **fields))
        else:
            catalog = public_index(data_dir)
            known |= str(code) in catalog or str(key) in catalog
            reason = 'archive_missing' if known or not catalog else 'card_unresolved'
            result['winrate'] = EvidenceSection11(reason=reason)
    entity = dict(requested_code=code, canonical_code=key if known else None,
                  identity_status=identity.get('status'), identity_version=identity.get('reference_version'))
    return envelope_11('card_profile', result, artifacts, metrics, entity)
