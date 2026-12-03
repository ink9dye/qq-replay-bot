"""WP5 acceptance, including one real fixed-port gateway → portal round trip."""
from contextlib import closing
import copy
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit

from tools import evidence_client as ec
from tools.build_d0_pack import build_d0_pack, encoded, sha
from tools.verify_evidence_wp5 import compare_native_replay_record, ROOT, scoped_imports

scoped_imports()
import test_query_meta_player_replay as prior
from bot import query_evidence as envelopes, research_sync_api
from bot.query_api import QueryHandlerMixin
from bot.query_card_profile import profile
from bot.query_core import evidence_request, query_options
from bot.query_meta_evidence import published_evidence
from tools.sync_research import Sync


SECRETS = ['秘密玩家甲','812345678','secret-KEY-fixture','https://local.invalid/?sig=abcdef',
           r'C:\private\recording.yrp','a.yrp.analysis.json','PRIVATE_EVENT']


def seeded(root, db, *, existing=False):
    if not existing:
        prior.seed(root,db)
    path = root/'cache/matrix-200-200.json'
    header = json.loads(path.read_bytes())
    matrix = json.loads(header['body'])
    cell = matrix['cells'][0]
    matrix['perspectives'] = cell['perspectives'] = 24
    cell['samples'] = [dict(player=SECRETS[0],qq=SECRETS[1],token=SECRETS[2],
                            url=SECRETS[3],file=SECRETS[4],sidecar=SECRETS[5],events=SECRETS[6])]
    cell['metrics'].update(numerator=12, denominator=20, percentage=60.0,wins=12,losses=8,draws=4)
    for group in ('first','second'):
        cell[group].update(numerator=6,denominator=10,percentage=60.0,wins=6,losses=4,draws=2)
    cell['unknown_first'] = 0
    matrix['total'] = cell['metrics']
    prior.report(path,matrix)
    # This fixture embeds its cell samples in the newly published matrix generation.
    path.with_suffix('.cells.zip').unlink(missing_ok=True)
    rp = root/'cache/card-report-200-200-min10.json'
    report = json.loads(json.loads(rp.read_bytes())['body'])
    report['rows'][0]['player'] = SECRETS[0]
    report['rows'][0]['account'] = SECRETS[1]
    prior.report(rp,report)
    prior.write(root/'cache/cards.json',{'k'+str(c):{'id':c,'cn_name':label,'text':{'desc':'抽一张卡。'}}
                                         for c,label in [(42,'样卡甲'),(92,'样卡乙')]})


def sync_fixture(source,target,omit=None):
    events = []
    for name,rel in ec.MATERIALS.items():
        if name==omit:
            continue
        raw = (source/rel).read_bytes()
        key = 'stats_artifacts/'+rel
        a = dict(category='stats_artifacts',logical_key=key,sha256=sha(raw),size_bytes=len(raw),
                 version=None,source_kind='published_statistics')
        events.append(dict(op='upsert',logical_key=key,artifact=a))
    remote = Mock()
    remote.baseline.return_value = ('initial-cursor',1)
    remote.page.return_value = dict(generation=1,has_more=False,next_cursor='poll-cursor',changes=events)
    Sync(target,remote,reuse=[source/'cache']).run()
    remote.get.assert_not_called()
    return ec.LocalSyncedEvidenceSource(target)


def pointer(doc,path):
    for part in path.split('/')[1:]:
        key = part.replace('~1','/').replace('~0','~')
        doc = doc[int(key) if isinstance(doc,list) else key]
    return doc


class Offline(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.db = self.root/'stats.db'
        seeded(self.root,self.db)

    def reply(self,name,/,**args):
        path = urlsplit(ec.build_request(name,args))
        if name=='get_card_profile':
            doc = profile(self.db,self.root,100,**args)
        elif name=='get_card_winrate':
            doc = envelopes.to_envelope(envelopes.EvidenceResult(reason='archive_missing'))
        else:
            route,entity,opts = evidence_request(path.path.removeprefix(ec.PREFIX),path.query)
            doc = published_evidence(self.db,self.root/'replays',100,route,entity,opts)
        status = 200 if doc['ok'] else 503
        return ec.decode(name,args,status,encoded(doc))

    def api_materials(self):
        return [self.reply('get_meta_matrix',limit=500),self.reply('get_meta_card_report',limit=500),
                self.reply('get_card_profile',code=42,sections='card_meta'),
                self.reply('get_card_profile',code=92,sections='card_meta')]

    def test_contracts(self):
        topic = ROOT/'docs/topics'
        api = json.loads((topic/'evidence-openapi-1.1.json').read_bytes())
        tools = json.loads((topic/'evidence-tools-1.1.json').read_bytes())['tools']
        fixture = {'get_card_winrate':dict(code=42),'get_card_profile':dict(code=42),
                   'get_meta_overview':{},'get_meta_matrix':{},'get_meta_matrix_cell':dict(row='A',column='A'),
                   'get_meta_card_report':{},'get_player_decks':dict(name=prior.PLAYER),
                   'get_player_side_plan':dict(name=prior.PLAYER),'get_replay_locator':dict(digest=prior.D)}
        self.assertEqual(api['openapi'],'3.1.0')
        self.assertEqual({t['name'] for t in tools},fixture.keys())
        self.assertEqual(len(tools),len(fixture))
        sync = {research_sync_api.MANIFEST,research_sync_api.CHANGES,research_sync_api.ARTIFACTS+'{sha256}'}
        self.assertEqual(set(api['paths']),sync|{op.path for op in ec.OPS.values()})
        for t in tools:
            name = t['name']
            op = ec.OPS[name]
            self.assertEqual(t['inputSchema'],op.schema())
            self.assertFalse(op.schema()['additionalProperties'])
            self.assertTrue(t['annotations']['readOnlyHint'])
            spec = api['paths'][op.path]
            self.assertEqual(set(spec),{'get'})
            get = spec['get']
            self.assertEqual((get['operationId'],get['security']),(name,[{'QueryAccess':[]}]))
            params = {p['name']:p for p in get['parameters']}
            self.assertEqual(set(params)-{'min_games','col','precomputed_only'},set(op.schema()['properties']))
            for key,schema in op.schema()['properties'].items():
                wire = params[key]['schema']
                # Wire labels support more characters than an AI tool may submit.
                self.assertEqual({k:v for k,v in schema.items() if k!='pattern'},
                                 {k:v for k,v in wire.items() if k!='pattern'})
                if key not in ('name','row','column','deck'):
                    self.assertEqual(schema,wire)
            args = fixture[name]
            path = urlsplit(ec.build_request(name,args))
            self.assertTrue(QueryHandlerMixin._is_query_extension(path.path))
            if name in ('get_card_profile','get_card_winrate'):
                parsed = query_options(path.query,'profile' if name=='get_card_profile' else 'winrate')
                if name=='get_card_winrate':
                    self.assertEqual(parsed['precomputed_only'],1)
                    self.assertTrue(params['precomputed_only']['required'])
            reply = self.reply(name,**args)
            doc = reply.document
            self.assertEqual(reply.status,503 if name=='get_card_winrate' else 200, (name,doc))
            rule = get['responses'][str(reply.status)]['content']['application/json']['schema']
            envelope = rule.get('anyOf',[rule])[0]['allOf']
            reference = envelope[0]['$ref']
            schema = json.loads((topic/reference.split('#')[0]).read_bytes())
            if '#' in reference:
                self.assertTrue(envelopes._matches_11(doc,pointer(schema,reference.split('#')[1]),schema['$defs']))
            else:
                self.assertTrue(envelopes.validate_envelope(doc))
            self.assertTrue(envelopes._matches_11(doc,envelope[1],{}))
        for path in sync:
            spec = api['paths'][path]
            self.assertEqual(set(spec),{'get'})
            self.assertEqual(spec['get']['security'],[{'ResearchAccess':[]}])
            self.assertTrue({'200','400','401','403','410','429','503'}<=spec['get']['responses'].keys())
        self.assertTrue({'206'}<=api['paths'][research_sync_api.ARTIFACTS+'{sha256}']['get']['responses'].keys())

    def test_client_boundary(self):
        client = ec.EvidenceApiClient('fixture')
        client._opener = Mock()
        bad = [('get_artifact',{}),('https://other',{}),('get_meta_matrix',{'url':'evil'}),
               ('get_card_profile',{'code':True}),('get_card_profile',{'code':1,'sections':'usage,usage'}),
               ('get_card_winrate',{'code':1,'precomputed_only':0}),('get_meta_matrix_cell',{'row':'A'}),
               ('get_meta_matrix',{'row':'/etc/passwd'}),('get_meta_card_report',{'deck':'SELECT * FROM x'}),
               ('get_meta_matrix',{'threshold':'101'}),('get_meta_overview',{'headers':{}}),
               ('get_player_decks',{'name':r'C:\test'}),('get_replay_locator',{'digest':'x'*64})]
        for name,args in bad:
            with self.subTest(name=name,args=args), self.assertRaises(ValueError):
                client.dispatch_tool_call(name,args)
        client._opener.open.assert_not_called()
        for name in ('http://example.com','https://host/evil','https://user@host','file:///tmp/path'):
            with self.assertRaises(ValueError):
                ec.EvidenceApiClient('fixture',origin=name)
        with self.assertRaises(TypeError):
            ec.EvidenceApiClient('fixture',headers={'Header':'x'})

    def test_strict_versions_and_states(self):
        client = ec.EvidenceApiClient('fixture')
        for name,args in [('get_card_winrate',dict(code=42)),('get_card_profile',dict(code=42,sections='card_meta,usage')),
                          ('get_card_profile',dict(code=100000,sections='card_meta'))]:
            reply = self.reply(name,**args)
            if reply.status==503:
                resource = HTTPError('http://127.0.0.1:8791',503,'unavailable',{},io.BytesIO(reply.raw))
                client._opener = Mock()
                client._opener.open.side_effect = resource
            else:
                resource = io.BytesIO(reply.raw)
                resource.status = 200
                client._opener = Mock()
                client._opener.open.return_value = resource
                self.assertEqual(reply.document['meta']['status'],'partial')
            self.assertEqual(client.dispatch_tool_call(name,args),reply)
            client._opener.open.assert_called_once()
            req = client._opener.open.call_args.args[0]
            self.assertEqual(req.full_url,'http://127.0.0.1:8791'+ec.build_request(name,args))
            doc = reply.document
            doc['meta']['schema_version']='1.2'
            with self.assertRaises(ValueError):
                ec.decode(name,args,reply.status,encoded(doc))
        doc = envelopes.to_envelope(envelopes.EvidenceResult(data={'games':2}))
        self.assertEqual(ec.decode('get_card_winrate',{'code':1},200,encoded(doc)).document,doc)
        with self.assertRaises(ValueError):
            ec.decode('get_card_profile',{'code':1},200,encoded(doc))
        with self.assertRaises(ValueError):
            ec.decode('get_meta_matrix',{},200,b'{"ok":true,"data":{}}')

    def test_citations_and_determinism(self):
        local = sync_fixture(self.root,self.root/'synced')
        replies = self.api_materials()
        for source in (local,replies):
            pack, manifest = build_d0_pack(source)
            self.assertEqual((pack,manifest),build_d0_pack(source))
            self.assertEqual(sha(encoded(pack)),manifest['pack_sha256'])
            self.assertEqual(pack['estimated_tokens'],len(encoded(pack)))
            self.assertLessEqual(pack['estimated_tokens'],30000)
            self.assertTrue(all(pack[k] for k in ('T1','T2','T3','card_dictionary')))
            for row in [*pack['T1'],*pack['T2'],*pack['T3'],*pack['card_dictionary'].values()]:
                cite = manifest['citations'][row['src_id']]
                origin = manifest['sources'][cite['source']]
                if source is local:
                    raw = (self.root/origin['artifact_ref'].removeprefix('stats_artifacts/')).read_bytes()
                    self.assertEqual(origin['artifact_sha256'],sha(raw))
                else:
                    raw = next(r.raw for r in replies if r.operation==origin['request']['operation']
                               and r.args==origin['request']['args'])
                self.assertEqual(sha(raw),origin['sha256'])
                self.assertTrue(origin['metric'])
                self.assertIn('data_time',origin)
                doc = json.loads(raw)
                if 'decode_json_at' in origin:
                    doc = json.loads(pointer(doc,origin['decode_json_at']))
                self.assertEqual(set(cite['columns']),{k for k in row if k not in ('row','column','deck','src_id','card')})
                for col,lookup in cite['columns'].items():
                    if isinstance(lookup,str):
                        value = pointer(doc,lookup)
                    elif 'inputs' in lookup:
                        value = sum(pointer(doc,p) for p in lookup['inputs'])
                    else:
                        den = sum(pointer(doc,p) for p in lookup['denominator'])
                        value = 100*sum(pointer(doc,p) for p in lookup['numerator'])/den if den else None
                    self.assertEqual(value,row[col])
        self.assertEqual(build_d0_pack(local)[0],build_d0_pack(replies)[0])

    def test_api_snapshot_attestation(self):
        local = sync_fixture(self.root,self.root/'verified')
        replies = self.api_materials()
        _,manifest = build_d0_pack(replies,verified_root=local.root)
        for origin in manifest['sources'].values():
            path = self.root/origin['verified_wp4_artifact'].removeprefix('stats_artifacts/')
            self.assertEqual(origin['artifact_sha256'],sha(path.read_bytes()))
            self.assertEqual(origin['hash_subject'],'http_response_bytes')
        good = replies[1]
        wrong = good.document
        wrong['data']['card_report']['data']['rows'][0]['wins'] += 1
        replies[1] = ec.decode(good.operation,good.args,200,encoded(wrong))
        with self.assertRaisesRegex(ValueError,'verified card report differs'):
            build_d0_pack(replies,verified_root=local.root)

    def test_matrix_slices(self):
        replies = self.api_materials()
        full = replies[0]
        doc = full.document
        doc['data']['matrix']['data']['cells'] = []
        replies[0] = ec.decode(full.operation,full.args,200,encoded(doc))
        filtered = self.reply('get_meta_matrix',row='A',limit=500)
        with self.assertRaisesRegex(ValueError,'incomplete matrix'):
            build_d0_pack(replies)
        pack,manifest = build_d0_pack([*replies,filtered])
        self.assertEqual(pack['T1'][0]['perspectives'],24)
        loc = manifest['citations'][pack['T1'][0]['src_id']]['columns']['perspectives']['inputs'][0]
        self.assertEqual(manifest['sources'][loc['source']]['sha256'],sha(filtered.raw))
        self.assertEqual(pointer(filtered.document,loc['pointer']),24)
        moved = filtered.document
        moved['meta']['provenance']['artifacts'][0]['built_at'] = 77
        with self.assertRaisesRegex(ValueError,'generation changed'):
            build_d0_pack([*replies,ec.decode(filtered.operation,filtered.args,200,encoded(moved))])

    def test_privacy(self):
        source = sync_fixture(self.root,self.root/'synced')
        pack,_ = build_d0_pack(source)
        for secret in SECRETS:
            self.assertNotIn(secret,encoded(pack).decode())
        for sentinel in SECRETS:
            cards = self.root/'cache/cards.json'
            obj = json.loads(cards.read_bytes())
            obj['k42']['text']['desc']='效果 '+sentinel
            prior.write(cards,obj)
            bad = sync_fixture(self.root,self.root/('bad'+str(SECRETS.index(sentinel))))
            with self.assertRaisesRegex(ValueError,'sensitive'):
                build_d0_pack(bad)

    def test_budget(self):
        path = self.root/'cache/cards.json'
        cards = json.loads(path.read_bytes())
        for card in cards.values():
            card['text']['desc'] = '长'*5300
        prior.write(path,cards)
        pack,manifest = build_d0_pack(sync_fixture(self.root,self.root/'budget'))
        self.assertEqual((pack['metadata']['trimmed'],len(pack['card_dictionary'])),(['T3'],1))
        self.assertLessEqual(len(encoded(pack)),30000)
        self.assertEqual(len(manifest['citations']),len(pack['T1'])+len(pack['T2'])+2)

    def test_missing_material(self):
        for name in ec.MATERIALS:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError,name):
                build_d0_pack(sync_fixture(self.root,self.root/name,omit=name))
        replies = self.api_materials()
        for idx in (0,1,2):
            with self.assertRaisesRegex(ValueError,'missing'):
                build_d0_pack(replies[:idx]+replies[idx+1:])

    def test_local_integrity(self):
        source = sync_fixture(self.root,self.root/'sync')
        with closing(sqlite3.connect(source.root/'.sync/state.sqlite3')) as db,db:
            db.execute('UPDATE state SET generation=9')
        with self.assertRaisesRegex(ValueError,'incomplete'):
            build_d0_pack(source)
        with closing(sqlite3.connect(source.root/'.sync/state.sqlite3')) as db,db:
            db.execute('UPDATE state SET generation=NULL')
        (source.root/'stats/cache/cards.json').write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError,'invalid verified card_dictionary'):
            build_d0_pack(source)

    def test_native_comparison(self):
        doc = dict(playback='completed',result='win',winner=0,win_reason=1,first_player=0,turns=2,
                   responses_consumed=5,events=[{'kind':'draw'}],players=[dict(main=[c],used_cards=[]) for c in (3,4)],
                   environment_fingerprint={r:sha(r.encode()) for r in ('engine','database','script')},analyzed_at=1)
        actual = dict(doc,analyzed_at=2)
        self.assertEqual(compare_native_replay_record(doc,actual),[])
        for key in doc.keys()-{'analyzed_at'}:
            bad = copy.deepcopy(actual)
            if key=='players':
                bad[key][1]['main'].append(6)
            elif key=='environment_fingerprint':
                bad[key]['engine']='f'*64
            else:
                del bad[key]
            self.assertTrue(compare_native_replay_record(doc,bad))


class Loopback(unittest.TestCase):
    def test_real_8791_8788_d0(self):
        harness = prior.GatewayTests('test_8791_to_8788')
        self.addCleanup(harness.doCleanups)
        try:
            harness.setUp()
            seeded(harness.directory,harness.store.path,existing=True)
            client = ec.EvidenceApiClient(harness.tokens[0])
            pack,manifest = build_d0_pack(client)
        except (OSError,URLError) as error:
            reason = getattr(error,'reason',error)
            if getattr(reason,'winerror',None)==10013 or getattr(reason,'errno',None)==10013:
                self.skipTest('WinError 10013; host 8791→8788 acceptance pending')
            raise
        self.assertTrue(all(pack[k] for k in ('T1','T2','T3','card_dictionary')))
        self.assertEqual(sha(encoded(pack)),manifest['pack_sha256'])
        for sentinel in SECRETS:
            self.assertNotIn(sentinel,encoded(pack).decode())
