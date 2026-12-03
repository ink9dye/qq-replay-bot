"""Versioned envelope for evidence read from published artifacts."""
from dataclasses import asdict, dataclass, field
from functools import lru_cache
import json
import math
from pathlib import Path


@dataclass(frozen=True)
class ArtifactProvenance:
    source: str | None = None
    built_at: float | None = None
    as_of: float | None = None
    stale: bool | None = None
    rank_membership_version: str | None = None
    quality_enabled: bool | None = None
    saved_at: float | None = None


@dataclass(frozen=True)
class MetricScope:
    segment: str
    ranking_basis: str | None = None
    self_rank_range: tuple[int, int] | None = None
    opponent_rank_range: tuple[int, int] | None = None
    sample_unit: str | None = None
    inclusion: str | None = None
    denominator: str | None = None
    missing_count: int | None = None
    excluded_count: int | None = None
    recorded_at: float | None = None


@dataclass(frozen=True)
class CardIdentityMeta:
    requested_code: int | None = None
    canonical_code: int | None = None


@dataclass(frozen=True)
class EvidenceResult:
    data: dict | None = None
    reason: str | None = None
    artifact: ArtifactProvenance = field(default_factory=ArtifactProvenance)
    card: CardIdentityMeta = field(default_factory=CardIdentityMeta)
    metrics: tuple[MetricScope, ...] = ()

    @property
    def http_status(self):
        return 200 if self.reason is None else 503


def to_envelope(result: EvidenceResult):
    ready = result.reason is None
    if ready != isinstance(result.data, dict):
        raise ValueError('evidence result and readiness disagree')
    scopes = []
    for metric in result.metrics:
        scope = asdict(metric)
        for key in ('self_rank_range', 'opponent_rank_range'):
            if scope[key] is not None:
                scope[key] = list(scope[key])
        scopes.append(scope)
    meta = dict(schema_version='1.0', status='ready' if ready else 'not_ready',
                precomputed_only=True, provenance=dict(artifact=asdict(result.artifact),
                metrics=scopes, card=asdict(result.card)))
    envelope = dict(ok=ready, data=result.data, meta=meta)
    if not ready:
        envelope.update(error='evidence_not_ready', reason=result.reason)
    return envelope


@lru_cache(maxsize=1)
def _schema():
    path = Path(__file__).resolve().parents[1] / 'docs/topics/query-evidence.schema.json'
    return json.loads(path.read_text(encoding='utf-8'))


def validate_envelope(envelope):
    """Check the closed subset of JSON Schema used by the v1 contract."""
    schema = _schema()

    def matches(value, rule):
        if '$ref' in rule:
            return matches(value, schema['$defs'][rule['$ref'].split('/')[-1]])
        if 'oneOf' in rule:
            return sum(matches(value, option) for option in rule['oneOf']) == 1
        if 'const' in rule and (type(value) is not type(rule['const']) or value != rule['const']):
            return False
        if 'enum' in rule and value not in rule['enum']:
            return False
        kind = {dict: 'object', list: 'array', str: 'string', bool: 'boolean',
                int: 'integer', float: 'number', type(None): 'null'}.get(type(value))
        allowed = rule.get('type')
        if isinstance(allowed, str):
            allowed = [allowed]
        if allowed and kind not in allowed and not (kind == 'integer' and 'number' in allowed):
            return False
        if kind == 'object':
            props = rule.get('properties', {})
            if set(rule.get('required', ())) - value.keys():
                return False
            if rule.get('additionalProperties') is False and value.keys() - props.keys():
                return False
            return all(matches(value[k], props[k]) for k in props.keys() & value.keys())
        if kind == 'array':
            return (rule.get('minItems', 0) <= len(value) <= rule.get('maxItems', len(value))
                    and all(matches(x, rule['items']) for x in value) if 'items' in rule else True)
        if kind in ('number', 'integer'):
            return (kind != 'number' or math.isfinite(value)) and (
                rule.get('minimum', value) <= value <= rule.get('maximum', value))
        if kind == 'string':
            return len(value) >= rule.get('minLength', 0)
        return kind is not None

    return matches(envelope, schema)


# Independent 1.1 contract. Keep the strict 1.0 serializer above intact.
PROFILE_SECTIONS = ('card_meta', 'usage', 'flow', 'winrate')
KINDS_11 = ('card_profile', 'meta_overview', 'matrix', 'card_report',
            'player_build_side', 'replay_locator', 'research_sync_manifest')
REASONS_11 = frozenset(('archive_missing', 'index_missing', 'section_missing',
                        'stale_not_allowed', 'limit_exceeded_short_archive',
                        'quality_incompatible', 'format_incompatible',
                        'membership_incompatible', 'card_unresolved'))
ERRORS_11 = frozenset(('bad_param', 'bad_code', 'unauthorized', 'forbidden', 'busy',
                       'query_unavailable', 'query_disabled', 'query_auth_disabled',
                       'evidence_disabled', 'evidence_not_ready', 'not_found'))


@dataclass(frozen=True, kw_only=True)
class EvidenceArtifact11(ArtifactProvenance):
    artifact_ref: str
    source_schema_version: str | None = None
    sha256: str | None = None


@dataclass(frozen=True, kw_only=True)
class EvidenceMetric11(MetricScope):
    artifact_ref: str
    source_time: float | None = None


@dataclass(frozen=True)
class EvidenceSection11:
    data: dict | None = None
    reason: str | None = None
    artifact_ref: str | None = None

    def payload(self):
        return dict(status='ready' if self.reason is None else 'not_ready', **asdict(self))


def envelope_11(kind, sections, artifacts, metrics, entity, *, view=None):
    data = {name: section.payload() for name, section in sections.items()}
    ready = sum(section['status'] == 'ready' for section in data.values())
    status = 'not_ready' if not ready else 'ready' if ready == len(data) else 'partial'
    scopes = []
    for metric in metrics:
        scope = asdict(metric)
        for key in ('self_rank_range', 'opponent_rank_range'):
            if scope[key] is not None:
                scope[key] = list(scope[key])
        scopes.append(scope)
    provenance = dict(artifacts=[asdict(a) for a in artifacts], metrics=scopes, entity=entity)
    result = dict(ok=bool(ready), kind=kind, view=view, data=data,
                  meta=dict(schema_version='1.1', precomputed_only=True,
                            status=status, provenance=provenance))
    if not ready:
        result['error'] = 'evidence_not_ready'
    if not validate_envelope_11(result):
        raise ValueError('invalid 1.1 evidence')
    return result


@lru_cache(maxsize=1)
def schema_11():
    file = Path(__file__).resolve().parents[1] / 'docs/topics/query-evidence-1.1.schema.json'
    return json.loads(file.read_text(encoding='utf-8'))


def _matches_11(value, rule, definitions):
    """Evaluate the vocabulary used by this self-contained Draft 2020-12 schema."""
    if '$ref' in rule:
        return _matches_11(value, definitions[rule['$ref'].rsplit('/', 1)[1]], definitions)
    if 'not' in rule and _matches_11(value, rule['not'], definitions):
        return False
    for word in ('allOf', 'oneOf', 'anyOf'):
        if word in rule:
            hits = sum(_matches_11(value, branch, definitions) for branch in rule[word])
            if ((word == 'oneOf' and hits != 1) or (word == 'anyOf' and not hits)
                    or (word == 'allOf' and hits != len(rule[word]))):
                return False
    if 'const' in rule and (type(value) is not type(rule['const']) or value != rule['const']):
        return False
    if 'enum' in rule and not any(type(e) is type(value) and e == value for e in rule['enum']):
        return False
    kind = {dict: 'object', list: 'array', str: 'string', bool: 'boolean', int: 'integer',
            float: 'number', type(None): 'null'}.get(type(value))
    allowed = rule.get('type', [])
    if isinstance(allowed, str):
        allowed = [allowed]
    if not kind or (allowed and kind not in allowed and not (kind == 'integer' and 'number' in allowed)):
        return False
    if kind == 'object':
        props = rule.get('properties', {})
        if len(value) < rule.get('minProperties', 0) or set(rule.get('required', ())) - value.keys():
            return False
        for key, item in value.items():
            sub = props.get(key, rule.get('additionalProperties', True))
            if sub is False or (sub is not True and not _matches_11(item, sub, definitions)):
                return False
    elif kind == 'array':
        return (rule.get('minItems', 0) <= len(value) <= rule.get('maxItems', len(value))
                and all(_matches_11(item, rule.get('items', {}), definitions) for item in value))
    elif kind == 'string':
        import re
        return len(value) >= rule.get('minLength', 0) and (
            'pattern' not in rule or re.search(rule['pattern'], value) is not None)
    elif kind in ('integer', 'number'):
        return ((kind == 'integer' or math.isfinite(value))
                and rule.get('minimum', value) <= value <= rule.get('maximum', value))
    return True


def validate_envelope_11(value):
    schema = schema_11()
    if not _matches_11(value, schema, schema['$defs']):
        return False
    if 'meta' not in value:
        return True
    provenance = value['meta']['provenance']
    entity = provenance['entity']
    if value['ok']:
        if value['kind'] == 'player_build_side':
            data = value['data'][value['view']]['data']
            if (entity.get('selected_digest') != data['selected']['digest']
                    or entity.get('player') != data['player']):
                return False
        if value['kind'] == 'replay_locator':
            data = value['data']['locator']['data']
            if any(entity.get(k) != data[field] for k, field in
                   (('replay_digest','digest'), ('session','session'), ('game_no','game_no'))):
                return False
        if value['kind'] == 'meta_overview':
            for key in ('matrix', 'card_report'):
                section = value['data'][key]
                if section['status'] == 'ready' and section['data']['artifact_ref'] != section['artifact_ref']:
                    return False
    refs = {a['artifact_ref'] for a in provenance['artifacts']}
    sections = value['data'].values()
    states = {s['status'] for s in sections}
    status = next(iter(states)) if len(states) == 1 else 'partial'
    return (status == value['meta']['status'] and value['ok'] == (status != 'not_ready')
            and len(refs) == len(provenance['artifacts'])
            and all(s['artifact_ref'] is None or s['artifact_ref'] in refs for s in sections)
            and all(m['artifact_ref'] in refs for m in provenance['metrics']))


def valid_segment_data_11(segment, data):
    definitions = schema_11()['$defs']
    return _matches_11(data, definitions[segment], definitions)
