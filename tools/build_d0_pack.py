"""Build a reproducible D0 model document and a private, cell-addressable citation index."""
import argparse
from collections import defaultdict
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot.query_evidence import valid_segment_data_11
from tools.evidence_client import EvidenceApiClient, LocalSyncedEvidenceSource, Reply, build_request, decode


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                       allow_nan=False) + '\n').encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


@dataclass
class Material:
    data: dict
    origin: dict
    prefix: str
    cell_sources: dict = field(default_factory=dict)


def from_reply(reply, section):
    # Revalidate bytes even for documents provided by a caller.
    build_request(reply.operation,reply.args)
    doc = decode(reply.operation, reply.args, reply.status, reply.raw).document
    part = (doc.get('data') or {}).get(section) or {}
    if part.get('status') != 'ready':
        raise ValueError(f'missing {section}: ' + str(part.get('reason') or doc.get('error')))
    prov = doc['meta']['provenance']
    ref = part['artifact_ref']
    artifact = next(a for a in prov['artifacts'] if a['artifact_ref'] == ref)
    metrics = [m for m in prov['metrics'] if m['artifact_ref'] == ref and m['segment'] == section]
    if section != 'card_meta' and not metrics:
        raise ValueError('missing metric scope: '+section)
    origin = dict(artifact_ref=ref, source=artifact['source'], artifact_sha256=artifact['sha256'],
                  sha256=sha(reply.raw), hash_subject='http_response_bytes', version=doc['meta']['schema_version'],
                  source_version=artifact['source_schema_version'], generation=artifact['rank_membership_version'],
                  data_time=artifact['as_of'], built_at=artifact['built_at'], metric=metrics or 'card_catalog',
                  request=dict(operation=reply.operation, args=reply.args, status=reply.status))
    if section == 'matrix':
        origin['artifact_coordinates'] = dict(decode_json_at='/body',table='/cells',
            projected_row_keys=[[c['row'],c['column']] for c in part['data']['cells']],keys=['row','column'])
    elif section == 'card_report':
        origin['artifact_coordinates'] = dict(decode_json_at='/body',table='/rows',
            order='published prefix; zero-based row index',keys=['code','partition'])
    else:
        origin['artifact_coordinates'] = dict(catalog_id=part['data']['code'],
            name_fields=['cn_name','text/name','sc_name'],description_fields=['description','text/desc'])
    return Material(part['data'], origin, '/data/'+section+'/data')


def local_material(items, name):
    record, header = items[name]
    origin = dict(artifact_ref=record['logical_key'], artifact_sha256=record['sha256'], sha256=record['sha256'],
                  hash_subject='wp4_object_bytes', version=record.get('version'), generation=None, data_time=None,
                  request=dict(logical_key=record['logical_key']), metric='card_catalog')
    if name == 'card_dictionary':
        return Material(header, origin, '')
    if header.get('status') != 200 or header.get('version') != 2 or (
            header.get('own'),header.get('opponent')) != ('200','200'):
        raise ValueError('incompatible '+name)
    body = json.loads(header['body'])
    scope = body['rank_scope']
    if scope.get('self_range') != '200' or scope.get('opponent_range') != '200':
        raise ValueError('wrong rank scope: '+name)
    filters = body['filters']
    if name == 'matrix':
        valid = (body.get('draws_in_denominator') is False and filters.get('first_player') is None
                 and not any(filters.get(k) for k in ('rows','columns','internal_only','threshold')))
    else:
        valid = (body.get('version') == 2 and filters.get('metric') == 'opening'
                 and filters.get('min_games') == 10 and str(filters.get('threshold')) == '1'
                 and filters.get('partition') == 'auto' and filters.get('seat') == 'all'
                 and filters.get('sort') == 'rate' and set(filters.get('phase',())) ==
                 {'main_first','main_second','side_first','side_second'} and not any(filters.get(k)
                 for k in ('exclude','opponent','series','deck','opponent_series','deck_no60','opponent_no60')))
    if not valid or not body.get('rank_membership_version'):
        raise ValueError('incompatible default '+name)
    origin.update(version=header['version'], generation=body['rank_membership_version'],
                  data_time=body.get('as_of',body.get('built_at',body.get('generated_at'))),
                  metric=dict(segment=name, ranking_basis='snapshot_current', rank_scope=scope,
                              sample_unit='player_small_game_perspective',
                              denominator='wins/(wins+losses)' if name=='matrix' else 'wins/(wins+losses+draws)'),
                  decode_json_at='/body')
    return Material(body, origin, '')


def report_rows(material):
    rows = list(enumerate(material.data['rows']))
    # sample_percentage is opening-hand frequency. Never label it as deck carry rate.
    return sorted(rows, key=lambda item: -item[1]['games'])[:25]


def collect_api(client):
    result = [client.get_meta_matrix(limit=500), client.get_meta_card_report(limit=500)]
    matrix = from_reply(result[0], 'matrix').data
    counts = {(c['row'],c['column']):c['perspectives'] for c in matrix['cells']}
    # The gateway caps a projection at 500 cells. Use only its fixed row/column
    # filters, and stop as soon as published perspectives account for every cell.
    axes = [('row',v) for v in matrix['rows'] if v is not None]
    if None in matrix['rows']:
        axes.extend(('column',v) for v in matrix['columns'] if v is not None)
    for axis,value in axes:
        if sum(counts.values()) >= matrix['perspectives']:
            break
        reply = client.get_meta_matrix(limit=500, **{axis:value})
        result.append(reply)
        for c in from_reply(reply,'matrix').data['cells']:
            counts[(c['row'],c['column'])] = c['perspectives']
    report = from_reply(result[1], 'card_report')
    for code in sorted({row['code'] for _,row in report_rows(report)}):
        result.append(client.get_card_profile(code=code, sections='card_meta'))
    return result


def materials(source):
    if isinstance(source, (str, Path)):
        source = LocalSyncedEvidenceSource(source)
    if isinstance(source, LocalSyncedEvidenceSource):
        with source.snapshot() as items:
            matrix, report, cards = [local_material(items, name) for name in ('matrix','card_report','card_dictionary')]
        catalog = {}
        for key, obj in cards.data.items():
            if not isinstance(obj,dict):
                continue
            code = obj.get('id') if 'id' in obj or 'cid' in obj else key
            if not str(code).isascii() or not str(code).isdigit():
                continue
            prefix = '/'+str(key).replace('~','~0').replace('/','~1')
            catalog[int(code)] = Material(obj, cards.origin, prefix)
        return matrix, report, catalog
    replies = collect_api(source) if isinstance(source,EvidenceApiClient) else source
    matrix = report = None
    slices = []
    catalog = {}
    for reply in replies:
        if not isinstance(reply,Reply):
            raise ValueError('expected evidence client result')
        if reply.operation == 'get_card_profile':
            card = from_reply(reply,'card_meta')
            code = reply.args['code']
            if code in catalog or reply.document['meta']['provenance']['entity'].get('requested_code') != code:
                raise ValueError('invalid card_dictionary request identity')
            catalog[code] = card
        elif reply.operation in ('get_meta_matrix','get_meta_card_report'):
            grouping = {'row','column'} if reply.operation == 'get_meta_matrix' else set()
            if set(reply.args)-{'limit','allow_stale','self_range','opponent_range'}-grouping or any(
                    reply.args.get(k,'200') != '200' for k in ('self_range','opponent_range')):
                raise ValueError('D0 requires default published population')
            if reply.operation == 'get_meta_matrix':
                if grouping.intersection(reply.args):
                    slices.append(from_reply(reply,'matrix'))
                    continue
                if matrix is not None:
                    raise ValueError('duplicate matrix')
                matrix = from_reply(reply,'matrix')
            else:
                if report is not None:
                    raise ValueError('duplicate card_report')
                report = from_reply(reply,'card_report')
        else:
            raise ValueError('unexpected D0 source operation')
    if slices:
        if matrix is None:
            raise ValueError('missing default matrix')
        cells = {}
        for part in (matrix,*slices):
            if (any(matrix.origin[k] != part.origin[k] for k in ('source','artifact_ref','generation','built_at',
                                                                 'artifact_sha256','data_time','metric'))
                    or any(matrix.data[k] != part.data[k] for k in ('total','perspectives','small_games'))):
                raise ValueError('matrix generation changed during collection')
            for i,c in enumerate(part.data['cells']):
                pair = (c['row'],c['column'])
                if pair in cells and cells[pair] != c:
                    raise ValueError('conflicting matrix cell')
                cells[pair] = c
                matrix.cell_sources[pair] = (part.origin,part.prefix+f'/cells/{i}')
        matrix.data = dict(matrix.data,cells=list(cells.values()))
    return matrix, report, catalog


PRIVATE = re.compile(r'(?:https?://|file:|[a-z]:[/\\]|\\\\|(?:^|[\s(=:：])/(?:[^/\s]+/)*[^/\s]+|\.yrp\b|'
                     r'\b(?:bearer\s+|(?:sk|wt|qa)[_-][\w-]+)|(?<![\w-])[A-Za-z0-9_-]{40,}(?![\w-])|(?:token|secret|signature|sig|password|'
                     r'api[_-]?key|account|qq)\s*[:=：]|(?<!\d)\d{7,}(?!\d)|[0-9a-f]{64})', re.I)
IDENTITY_KEY = re.compile(r'^(?:players?|player_?(?:name|id)|username|qq(?:_?(?:number|id))?|account(?:_?(?:id|name))?|'
                          r'access_token|token|secret|password|credential|api_key|sidecar|events?|signed_url|file(?:name)?|path)$', re.I)


def private_values(obj):
    if isinstance(obj,dict):
        for key,value in obj.items():
            if IDENTITY_KEY.fullmatch(key):
                for item in value if isinstance(value,list) else (value,):
                    if type(item) in (str,int) and str(item) and not (key=='players' and type(item) is int):
                        yield str(item)
            yield from private_values(value)
    elif isinstance(obj,list):
        for value in obj:
            yield from private_values(value)


def safe_text(value, forbidden):
    if not isinstance(value,str) or not value.strip():
        raise ValueError('missing dictionary text or deck label')
    if PRIVATE.search(value) or any(x in value for x in forbidden):
        raise ValueError('sensitive content in projected text')
    return value


def model_strings(value):
    if isinstance(value,str):
        yield value
    elif isinstance(value,dict):
        for item in value.values():
            yield from model_strings(item)
    elif isinstance(value,list):
        for item in value:
            yield from model_strings(item)


def attest_synced(matrix,report,catalog,verified_source):
    local_matrix,local_report,local_cards = materials(LocalSyncedEvidenceSource(verified_source))
    pairs = {(c['row'],c['column']):c for c in local_matrix.data['cells']}
    def attest(origin,local):
        if origin['artifact_sha256'] not in (None,local['sha256']):
            raise ValueError('published artifact digest disagrees with verified WP4 object')
        origin.update(verified_wp4_artifact=local['artifact_ref'],artifact_sha256=local['sha256'],
                      artifact_hash_subject='verified_wp4_object_bytes')
    for mat,local in ((matrix,local_matrix),(report,local_report)):
        if (mat.origin['generation']!=local.origin['generation'] or mat.origin['data_time']!=local.origin['data_time']
                or mat.data['total']!=local.data['total']):
            raise ValueError('verified snapshot differs from API publication')
    if any(matrix.data[k]!=local_matrix.data[k] for k in ('small_games','perspectives')):
        raise ValueError('verified matrix population differs')
    for c in matrix.data['cells']:
        pair = c['row'],c['column']
        if pair not in pairs or any(v!=pairs[pair].get(k) for k,v in c.items()):
            raise ValueError('verified matrix cell differs')
    if (report.data['rows']!=local_report.data['rows'][:len(report.data['rows'])]
            or any(report.data[k]!=local_report.data[k] for k in ('base','filters'))):
        raise ValueError('verified card report differs')
    attest(matrix.origin,local_matrix.origin)
    for origin,_ in matrix.cell_sources.values():
        attest(origin,local_matrix.origin)
    attest(report.origin,local_report.origin)
    for mat in catalog.values():
        entry = local_cards.get(mat.data['code'])
        if not entry:
            raise ValueError('missing verified card_dictionary entry')
        c = entry.data
        text = c.get('text') or {}
        if ((c.get('cn_name') or text.get('name') or c.get('sc_name')) != mat.data['name']
                or (c.get('description') or text.get('desc')) != mat.data['description']):
            raise ValueError('verified card dictionary differs')
        attest(mat.origin,entry.origin)


def build_d0_pack(source, *, verified_root=None):
    matrix, report, catalog = materials(source)
    for name,obj in [('matrix',matrix),('card_report',report),('card_dictionary',catalog)]:
        if not obj:
            raise ValueError('missing '+name)
    if verified_root is not None:
        if matrix.origin['hash_subject'] != 'http_response_bytes':
            raise ValueError('verified_root supplements API evidence')
        attest_synced(matrix,report,catalog,verified_root)
    if matrix.origin['generation'] != report.origin['generation']:
        raise ValueError('incompatible ranking generation')
    cells = matrix.data['cells']
    seen = set()
    for c in cells:
        summary = {k:v for k,v in c.items() if k in ('row','column','metrics','first','second',
                                                      'perspectives','unknown_first','small_games')}
        pair = (summary.get('row'),summary.get('column'))
        if not valid_segment_data_11('matrix_cell_summary',summary) or pair in seen:
            raise ValueError('incompatible matrix cell')
        seen.add(pair)
    if sum(c['perspectives'] for c in cells) != matrix.data['perspectives']:
        raise ValueError('incomplete matrix projection: use synchronized matrix')
    if report.data['total'] < len(report.data['rows']):
        raise ValueError('incompatible card_report row count')
    forbidden = set(private_values(matrix.data)) | set(private_values(report.data))
    rows = report_rows(report)
    for _,r in rows:
        if r['code'] not in catalog:
            raise ValueError('missing card_dictionary entry')
        forbidden.update(private_values(catalog[r['code']].data))
    counts = defaultdict(int)
    for cell in cells:
        counts[cell['row']] += cell['perspectives']
    top = sorted(counts, key=lambda d:(-counts[d],d or ''))[:12]
    usage = matrix.data.get('deck_usage',[])
    top += [r['deck_type'] for r in sorted(usage,key=lambda r:-r['players'])[:12]]
    names = sorted(set(top),key=lambda d:(d is None,d or ''))
    referenced = {deck for cell in cells if cell['perspectives']>=20 for deck in (cell['row'],cell['column'])}
    deck_names = sorted(set(names)|referenced,key=lambda d:(d is None,d or ''))
    decks = {name:f'D{i:03}' for i,name in enumerate(deck_names,1)}
    aliases = {code:f'C{i:03}' for i,code in enumerate(sorted({r['code'] for _,r in rows}),1)}
    pack = dict(metadata=dict(schema_version='D0.1', ranking_basis='snapshot_current',
                matrix_scope='双方前200小局视角，平局不入胜率分母',
                report_scope='默认 min10 起手卡报，胜率分母含平局',
                selection='卡组按视角与可用名册各取前十二；矩阵格至少二十视角；卡报按已发布行的起手样本数取前二十五',
                report_coverage='published_prefix' if len(report.data['rows']) < report.data['total'] else 'published_rows',
                roster_usage='available' if usage else 'unavailable', trimmed=[]),
                field_mapping=dict(WR='metrics.numerator / metrics.denominator × 100',
                    WR_F='first.numerator / first.denominator × 100', WR_S='second.numerator / second.denominator × 100',
                    MU='metrics.percentage', rate='opening-hand report rate', games='opening-hand report perspectives'),
                decks={alias:safe_text(name if name is not None else '未识别',forbidden) for name,alias in decks.items()},
                T1=[], T2=[], T3=[], card_dictionary={})
    citations = {}
    sources = {}

    def cite(table, row_id, material, columns):
        src_id = table+'.'+row_id
        ref = sha(encoded(material.origin))
        sources[ref] = material.origin
        citations[src_id] = dict(source=ref, columns=columns)
        return src_id

    def cell_pointer(i, suffix):
        c = cells[i]
        origin, path = matrix.cell_sources.get((c['row'],c['column']), (matrix.origin,matrix.prefix+f'/cells/{i}'))
        if origin == matrix.origin:
            return path+suffix
        ref = sha(encoded(origin))
        sources[ref] = origin
        return dict(source=ref,pointer=path+suffix)

    for name in names:
        indices = [i for i,c in enumerate(cells) if c['row']==name]
        if not indices:
            continue
        alias = decks[name]
        columns = {'perspectives':dict(formula='sum', inputs=[cell_pointer(i,'/perspectives') for i in indices])}
        row = dict(deck=alias,perspectives=counts[name])
        for field,block in [('WR','metrics'),('WR_F','first'),('WR_S','second')]:
            denominator = sum(cells[i][block]['denominator'] for i in indices)
            numerator = sum(cells[i][block]['numerator'] for i in indices)
            row[field] = 100*numerator/denominator if denominator else None
            columns[field] = dict(formula='100*sum(numerator)/sum(denominator); null if zero',
                                  numerator=[cell_pointer(i,'/'+block+'/numerator') for i in indices],
                                  denominator=[cell_pointer(i,'/'+block+'/denominator') for i in indices])
        row['src_id'] = cite('T1',alias,matrix,columns)
        pack['T1'].append(row)
    for i,c in enumerate(cells):
        if c['perspectives'] < 20:
            continue
        a,b = decks[c['row']],decks[c['column']]
        fields = {'perspectives':'perspectives','MU':'metrics/percentage','WR_F':'first/percentage','WR_S':'second/percentage'}
        data = dict(row=a,column=b,perspectives=c['perspectives'],MU=c['metrics']['percentage'],
                    WR_F=c['first']['percentage'],WR_S=c['second']['percentage'])
        data['src_id'] = cite('T2',a+'.'+b,matrix,{k:cell_pointer(i,'/'+v) for k,v in fields.items()})
        pack['T2'].append(data)
    for i,r in rows:
        if not valid_segment_data_11('wp2_card_report', dict(rows=[r], base=report.data['base'],
                total=report.data['total'], shown=1, filters=report.data['filters'])):
            raise ValueError('incompatible card_report')
        alias = aliases[r['code']]
        fields = ('games','wins','losses','draws','rate')
        row = {k:r[k] for k in fields}
        row.update(card=alias, src_id=cite('T3',str(i),report,{k:report.prefix+f'/rows/{i}/{k}' for k in fields}))
        pack['T3'].append(row)
        if alias in pack['card_dictionary']:
            continue
        mat = catalog[r['code']]
        card = mat.data
        text = card.get('text') or {}
        entry, ptr = {}, {}
        for dest,keys in [('name',('cn_name','name','text/name','sc_name')),('effect',('description','text/desc'))]:
            for key in keys:
                value = text.get(key[5:]) if key.startswith('text/') else card.get(key)
                if value:
                    entry[dest] = safe_text(value, forbidden)
                    ptr[dest] = mat.prefix+'/'+key
                    break
            else:
                raise ValueError('missing card_dictionary '+dest)
        entry['src_id'] = cite('dictionary',alias,mat,ptr)
        pack['card_dictionary'][alias] = entry
    if not pack['T1'] or not pack['T3']:
        raise ValueError('insufficient matrix or card_report rows')

    # UTF-8 byte length bounds byte-fallback tokenization without a remote tokenizer.
    # Solve the self-referential size field before checking the budget.
    pack['estimated_tokens'] = 0
    while True:
        size = len(encoded(pack))
        if pack['estimated_tokens'] != size:
            pack['estimated_tokens'] = size
            continue
        if size <= 30000:
            break
        if len(pack['T3']) > 1:
            table = 'T3'
        elif pack['T2']:
            table = 'T2'
        else:
            raise ValueError('D0 token budget exceeded')
        removed = pack[table].pop()
        del citations[removed['src_id']]
        if table=='T3' and not any(r['card']==removed['card'] for r in pack['T3']):
            del citations[pack['card_dictionary'].pop(removed['card'])['src_id']]
        if table not in pack['metadata']['trimmed']:
            pack['metadata']['trimmed'].append(table)
    if any(PRIVATE.search(text) for section in ('decks','card_dictionary') for text in model_strings(pack[section])):
        raise ValueError('sensitive content in model package')
    def references(value):
        if isinstance(value,dict):
            if 'source' in value:
                yield value['source']
            for v in value.values():
                yield from references(v)
        elif isinstance(value,list):
            for v in value:
                yield from references(v)
    used = set(references(citations))
    return pack, dict(pack_sha256=sha(encoded(pack)), sources={k:sources[k] for k in sorted(used)},
                      citations=citations)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--synced-root',type=Path)
    group.add_argument('--api',action='store_true')
    parser.add_argument('--verified-root',type=Path,help='match API fields to SHA-verified WP4 objects')
    parser.add_argument('--output',type=Path,required=True,help='new private local output directory')
    args = parser.parse_args()
    source = args.synced_root or EvidenceApiClient(origin=os.environ.get('YGO_QUERY_ORIGIN','http://127.0.0.1:8791'))
    pack, manifest = build_d0_pack(source,verified_root=args.verified_root)
    parent = args.output.absolute().parent
    parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        staged = Path(tmp)/'pack'
        staged.mkdir(mode=0o700)
        (staged/'citation_manifest.json').write_bytes(encoded(manifest))
        (staged/'d0_pack.json').write_bytes(encoded(pack))
        if args.output.exists():
            raise FileExistsError(args.output)
        staged.rename(args.output)


if __name__ == '__main__':
    main()
