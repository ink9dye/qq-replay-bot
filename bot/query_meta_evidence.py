"""Read published roster, matrix and card-report documents through their native paths."""
import gzip
import hashlib
import json
import math
import re
import sqlite3
import zlib
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlencode
from zipfile import BadZipFile, ZipFile

from .query_core import EVIDENCE_VIEWS
from .query_evidence import (EvidenceArtifact11, EvidenceMetric11, EvidenceSection11,
                             envelope_11, valid_segment_data_11)
from .statistics_quality import cache_compatible


class Unavailable(Exception):
    pass


def require(condition, reason='format_incompatible'):
    if not condition:
        raise Unavailable(reason)


def json_file(path, maximum=16 << 20):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rb') as stream:
        content = stream.read(maximum + 1)
        require(len(content) <= maximum)
    doc = json.loads(content)
    require(isinstance(doc, dict))
    return doc


def timestamp(value):
    require(value is None or type(value) in (int, float) and math.isfinite(value) and value >= 0)
    return value


class ReadEvidence:
    """Track only the files actually read and their original freshness statements."""

    def __init__(self, database, now, options):
        self.database = Path(database)
        self.root = self.database.parent
        self.now = now
        self.options = options
        self.artifacts = {}
        self.metrics = []
        self.sections = {}
        self.entity = {}

    def source(self, path, header, body, max_age=None):
        ref = path.relative_to(self.root).as_posix()
        built = timestamp(body.get('built_at', body.get('generated_at', header.get('built_at'))))
        saved = timestamp(header.get('saved', header.get('fetched_at')))
        as_of = timestamp(body.get('as_of', built))
        stale = body.get('stale', header.get('stale'))
        require(stale is None or type(stale) is bool)
        if (header.get('stale') is True or body.get('stale') is True
                or (body.get('data_quality') or {}).get('snapshot_stale') is True):
            stale = True
        expires = timestamp(header.get('expires_at'))
        stamp = saved if saved is not None else built
        if ((expires is not None and self.now >= expires) or
                (stamp is not None and max_age is not None and not 0 <= self.now - stamp <= max_age)):
            stale = True
        version = body.get('rank_membership_version')
        require(version is None or isinstance(version, str) and version)
        quality = header.get('quality_enabled')
        require(quality is None or type(quality) is bool)
        self.artifacts[ref] = EvidenceArtifact11(
            artifact_ref=ref, source=ref, built_at=built, as_of=as_of, saved_at=saved,
            stale=stale, rank_membership_version=version, quality_enabled=quality,
            source_schema_version=str(header['version']) if 'version' in header else None)
        require(self.options['allow_stale'] or stale is False, 'stale_not_allowed')
        return ref

    def section(self, name, data, ref, unit, denominator, *, own=None, opponent=None,
                basis=None, inclusion=None):
        require(valid_segment_data_11('wp2_' + name, data))
        self.sections[name] = EvidenceSection11(data=data, artifact_ref=ref)
        self.metrics.append(EvidenceMetric11(
            segment=name, artifact_ref=ref, source_time=self.artifacts[ref].as_of,
            sample_unit=unit, denominator=denominator, ranking_basis=basis,
            inclusion=inclusion, self_rank_range=rank_interval(own),
            opponent_rank_range=rank_interval(opponent)))


def rank_interval(value):
    return (1, int(value)) if value in ('100', '200') else None


def deck_report(ctx, deck):
    """Use the statistics portal's last-success key for an exact deck selection."""
    opts = ctx.options
    args = dict(deck=json.dumps(deck, ensure_ascii=False), deck_match='exact', seat='all',
                phase=['main_first', 'main_second', 'side_first', 'side_second'],
                metric='opening', threshold=str(opts.get('threshold', 1)), min=str(opts['min']),
                sort='rate', self_range=opts['self_range'], opponent_range=opts['opponent_range'])
    query = urlencode(sorted(args.items()), doseq=True)
    key = ('g1-types-v1', ('card-report-v2', query))
    filename = hashlib.sha256(json.dumps(key, ensure_ascii=False).encode()).hexdigest() + '.json'
    path = ctx.root / 'query-cache/last-success' / filename
    doc = json_file(path)
    status, _, raw, _ = doc['result']
    require(status == 200)
    body = json.loads(raw)
    require(body['filters'].get('deck') == [deck] and body.get('version') == 2)
    return path, doc, body


def published_report(ctx, name):
    opts = ctx.options
    own, opp = opts.get('self_range', '200'), opts.get('opponent_range', '200')
    minimum = opts.get('min', 10)
    suffix = ('-min%d' % minimum) if name == 'card-report' and minimum else ''
    default_threshold = '1' if name == 'card-report' else None
    threshold = opts.get('threshold', default_threshold)
    if name == 'matrix' and ctx.cell_route:
        threshold = None  # A cell's percentage threshold selects its published card detail.
    if threshold != default_threshold:
        suffix += '-threshold' + str(threshold)
    path = ctx.root / 'cache' / f'{name}-{own}-{opp}{suffix}.json'
    scoped = None
    if name == 'card-report' and opts.get('deck'):
        try:
            scoped = deck_report(ctx, opts['deck'])
        except FileNotFoundError:
            pass
    if scoped:
        path, header, body = scoped
        stamp = None
    else:
        stamp = path.stat().st_mtime_ns
        header = json_file(path)
        require(path.stat().st_mtime_ns == stamp, 'membership_incompatible')
        require(header.get('status') == 200 and header.get('version') == 2)
        require((header.get('own'), header.get('opponent')) == (own, opp), 'membership_incompatible')
        require(cache_compatible(header, ctx.database, version=2), 'quality_incompatible')
        body = json.loads(header['body'])
    scope = body['rank_scope']
    require((scope['self_range'], scope['opponent_range']) == (own, opp), 'membership_incompatible')
    if '200' in (own, opp):
        require(body.get('rank_membership_version'), 'membership_incompatible')
    filters = body['filters']
    if name == 'card-report':
        require(body.get('version') == 2 and filters.get('min_games') == minimum
                and str(filters.get('threshold')) == str(threshold), 'membership_incompatible')
        require(filters.get('metric') == 'opening' and filters.get('partition') == 'auto'
                and filters.get('sort') == 'rate' and filters.get('seat') == 'all'
                and set(filters['phase']) == {'main_first','main_second','side_first','side_second'}
                and not any(filters.get(k) for k in ('exclude','opponent','series','opponent_series',
                                                       'deck_no60','opponent_no60')))
        require(not filters.get('deck') or filters['deck'] == [opts.get('deck')], 'membership_incompatible')
    else:
        require((str(filters['threshold']) if 'threshold' in filters else None) == threshold
                and not any(filters.get(k) for k in
                ('rows','columns','internal_only')) and filters.get('first_player') is None)
        require(body.get('draws_in_denominator') is False)
    ref = ctx.source(path, header, body, 28800)
    return path, stamp, ref, body


def report_section(ctx, name, data, ref):
    matrix = name in ('cell', 'matrix')
    ctx.section(name, data, ref, 'player_small_game_perspective',
                'wins/(wins+losses)' if matrix else 'wins/(wins+losses+draws)',
                basis='snapshot_current', own=ctx.options.get('self_range', '200'),
                opponent=ctx.options.get('opponent_range', '200'),
                inclusion='published row-player perspectives' if matrix else 'published opening-hand report')


def overview(ctx):
    path = ctx.root / 'cache/roster.json'
    header = json_file(path)
    require(header.get('status') == 200)
    body = json.loads(header['body'])
    ref = ctx.source(path, header, body, 900)
    coverage = {k: body[k + '_players'] for k in ('covered', 'current', 'unidentified')}
    for section, data, denom in (
            ('deck_distribution', dict(items=body['deck_distribution']), 'covered roster players'),
            ('coverage', coverage, 'current roster players')):
        ctx.section(section, data, ref, 'distinct_roster_player', denom,
                    own='100', basis='snapshot_current', inclusion='latest observed build per roster player')
    for filename, section in (('matrix', 'matrix_header'), ('card-report', 'card_report_header')):
        _, _, ref, _ = published_report(ctx, filename)
        ctx.section(section, dict(artifact_ref=ref), ref, 'artifact', None)


def matrix(ctx, cell):
    path, stamp, ref, body = published_report(ctx, 'matrix')
    opts = ctx.options
    limit = opts['limit']
    rows = [r for r in body['rows'] if 'row' not in opts or r == opts['row']][:limit]
    columns = [c for c in body['columns'] if 'column' not in opts or c == opts['column']][:limit]
    selected = [c for c in body['cells'] if c['row'] in rows and c['column'] in columns]
    fields = ('row','column','metrics','perspectives','first','second','unknown_first','small_games')
    def summary(item):
        return {key: item[key] for key in fields if key in item}
    if not cell:
        report_section(ctx, 'matrix', dict(rows=rows, columns=columns,
                       cells=[summary(c) for c in selected[:limit]], total=body['total'],
                       perspectives=body['perspectives'], small_games=body['small_games']), ref)
        return
    require(len(selected) == 1, 'section_missing')
    item = selected[0]
    samples = item.get('samples')
    archive = path.with_suffix('.cells.zip')
    try:
        zip_file = ZipFile(archive)
    except FileNotFoundError:
        zip_file = None
    if zip_file:
        from .statistics_matrix_cell import _key
        with zip_file:
            require(zip_file.getinfo('meta.json').file_size <= 65536)
            meta = json.loads(zip_file.read('meta.json'))
            require(meta['version'] == 1 and meta['stamp'] == stamp
                    and all(meta.get(key) == body.get(key) for key in
                            ('rank_membership_version', 'built_at', 'generation', 'generated_at','rank_scope'))
                    and meta['revision'] == body['classification_revision'], 'membership_incompatible')
            key = _key(item['row'], item['column'])
            if key in zip_file.NameToInfo:
                require(zip_file.getinfo(key).file_size <= 2 << 20)
                samples = json.loads(zip_file.read(key))
                parent = ctx.artifacts[ref]
                ref = ctx.source(archive, {'version': 1, 'stale': parent.stale,
                    'quality_enabled': parent.quality_enabled}, meta)
    threshold = Decimal(opts.get('threshold', '10'))
    if samples is None or threshold != 10:
        from .statistics_matrix_cell import _key, VERSION, MAX_CARDS
        population = (opts['self_range'], opts['opponent_range'])
        key = _key(VERSION, population, body.get('rank_membership_version'),
                   item['row'], item['column'], None, False, str(Decimal(threshold).normalize()),
                   MAX_CARDS, (stamp,))
        cached = ctx.root / 'query-cache/matrix-cell' / (key + '.json')
        try:
            saved = json_file(cached, 2 << 20)
        except FileNotFoundError:
            require(threshold == 10, 'archive_missing')
        else:
            detail = saved['payload']
            require((detail['row'], detail['column']) == (item['row'], item['column'])
                    and all(detail.get(k) == body.get(k) for k in
                            ('rank_membership_version','generated_at','rank_scope','built_at','generation'))
                    and Decimal(detail['filters']['threshold']) == threshold, 'membership_incompatible')
            samples = saved['samples']
            ref = ctx.source(cached, dict(saved, expires_at=saved.get('expires'),
                             stale=ctx.artifacts[ref].stale), detail, 28800)
    refs = None
    if samples is not None:
        require(isinstance(samples, list) and len(samples) <= item['perspectives'])
        if item['perspectives'] == 0 or any(s.get('digest') for s in samples):
            refs = []
            for sample in samples:
                if sample.get('digest') is None:
                    continue
                require(re.fullmatch('[0-9a-f]{64}', sample['digest']))
                refs.append({k: sample.get(k) for k in ('digest','player','outcome','first_player','recorded_at')})
                if len(refs) == limit:
                    break
    elif item['perspectives'] == 0:
        refs = []
    report_section(ctx, 'cell', dict(summary(item), sample_refs=refs), ref)


def card_report(ctx):
    _, _, ref, body = published_report(ctx, 'card-report')
    rows = body['rows']
    require(isinstance(rows, list) and body['total'] >= len(rows))
    opts = ctx.options
    deck = opts.get('deck')
    if 'code' in opts or deck:
        require(body['total'] == len(rows) and not body.get('truncated'), 'limit_exceeded_short_archive')
    if deck and body['filters'].get('deck') != [deck]:
        # Old aggregate-only rows cannot establish deck-specific rates or a known empty result.
        require(all('deck' in r or 'deck_type' in r for r in rows), 'section_missing')
        rows = [r for r in rows if r.get('deck', r.get('deck_type')) == deck]
    if 'code' in opts:
        rows = [r for r in rows if r['code'] == opts['code']]
    report_section(ctx, 'card_report', dict(rows=rows[:opts['limit']], base=body['base'],
                   total=body['total'], shown=min(len(rows), opts['limit']),
                   filters=body['filters']), ref)


SECTIONS = {'overview': ('deck_distribution', 'coverage', 'matrix_header', 'card_report_header'),
            'matrix': ('matrix',), 'matrix-cell': ('cell',), 'card-report': ('card_report',),
            'decks': ('decks',), 'side-plan': ('side_plan',), 'replay': ('locator',)}


def published_evidence(database, replay_root, now, route, entity, options):
    ctx = ReadEvidence(database, now, options)
    ctx.cell_route = route == 'matrix-cell'
    try:
        if route == 'overview':
            overview(ctx)
        elif route in ('matrix', 'matrix-cell'):
            matrix(ctx, route == 'matrix-cell')
        elif route == 'card-report':
            card_report(ctx)
        else:
            from .query_player_evidence import player_evidence
            player_evidence(ctx, replay_root, route, entity)
    except (Unavailable, OSError, ValueError, KeyError, TypeError, AttributeError,
            sqlite3.Error, BadZipFile, EOFError, zlib.error, InvalidOperation, IndexError) as exc:
        reason = (str(exc) if isinstance(exc, Unavailable) else 'archive_missing'
                  if isinstance(exc, FileNotFoundError) else 'format_incompatible')
        ctx.sections = {name: EvidenceSection11(reason=reason) for name in SECTIONS[route]}
        ctx.metrics = []
    # Retain the overview section names from the public 1.1 schema.
    if route == 'overview':
        for src, dst in (('matrix_header','matrix'), ('card_report_header','card_report')):
            ctx.sections[dst] = ctx.sections.pop(src)
    kind, view = EVIDENCE_VIEWS[route]
    return envelope_11(kind, ctx.sections, ctx.artifacts.values(), ctx.metrics, ctx.entity, view=view)
