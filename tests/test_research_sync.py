"""WP4 acceptance using the real WP3 producer and the replay HTTP dispatcher."""
import gzip
import hashlib
import io
import json
import os
import secrets
import sqlite3
import threading
import unittest
from contextlib import ExitStack, closing, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit

from bot import replay_api as replay, research_manifest as rm
from bot import research_sync_api as api
from bot.query_evidence import validate_envelope_11
from tools import sync_research as client


ROOT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


class Fixture(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(dir=ROOT/'.tmp')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.local = self.root/'wsl'
        self.data = self.root/'data'
        self.raw = put(self.data/'replays/a.yrp', b'native')
        self.db = self.data/'bot.sqlite3'
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute('CREATE TABLE replays(id INTEGER PRIMARY KEY, digest TEXT, rel_path TEXT, recorded_at REAL)')
            db.execute("INSERT INTO replays VALUES(1,'business','a.yrp',100)")
            db.execute('CREATE TABLE watch_tokens(id,worker,owner,expires_at,token_hash,revoked_at)')
            self.watch = 'wt_' + secrets.token_hex()
            db.execute("INSERT INTO watch_tokens VALUES(1,'worker','u',9999999999,?,NULL)",
                       (sha(self.watch.encode()),))
        self.pub = rm.ResearchManifest(self.root, min_free_bytes=0)
        self.basic, self.full, self.backup, self.code = (secrets.token_hex() for _ in range(4))
        self.settings = dict(research_tokens={sha(t.encode()): ['research:read', *scopes]
                             for t, scopes in [(self.basic, []), (self.full, ['research:backup','research:code']),
                             (self.backup, ['research:backup']), (self.code, ['research:code'])]},
                             research_local_tunnel=True)
        self.app = replay.ReplayApp(replay.ReplayStore(self.db, self.raw.parent))
        self.api = api.ResearchSync(self.root, self.data, self.raw.parent, self.settings)
        self.app.research = self.api
        self.remote = client.Remote('https://test', self.basic, opener=self)
        self.requests = []

    def publish(self):
        self.assertIn(self.pub.scan(budget_items=500, budget_seconds=30)['status'], ('published', 'unchanged'))

    def sql(self, query, args=()):
        with closing(sqlite3.connect(self.pub.path)) as db, db:
            return db.execute(query,args).fetchall()

    def state(self):
        with closing(sqlite3.connect(self.local/'.sync/state.sqlite3')) as db:
            return db.execute('SELECT cursor FROM state').fetchone()[0]

    def request(self, path, token=None, headers=None, peer='127.0.0.1'):
        h = object.__new__(replay._Handler)
        h.path = api.PREFIX + path
        h.headers = {'Authorization': 'Bearer ' + (token if token is not None else self.basic), **(headers or {})}
        h.client_address = (peer, 100)
        h.server = SimpleNamespace(app=self.app)
        h.wfile = io.BytesIO()
        h.wfile.headers = {}
        h.send_response = lambda status: setattr(h.wfile, 'status', status)
        h.send_header = h.wfile.headers.__setitem__
        h.end_headers = lambda: None
        h.do_GET()
        h.wfile.seek(0)
        return h.wfile

    def open(self, req, timeout):
        url = req.full_url.partition(api.PREFIX)[2]
        self.requests.append(url)
        response = self.request(url, headers=dict(req.header_items()))
        if response.status >= 400:
            raise HTTPError(req.full_url, response.status, '', response.headers, response)
        return response

    def sync(self, **kwargs):
        return client.Sync(self.local, self.remote, **kwargs).run()['downloaded_bytes']

    def sensitive(self):
        backup = put(self.data/'backup/bot-2026-12-01.sqlite3.gz', gzip.compress(self.db.read_bytes()))
        code = put(self.root/'bot/sample.py', b'print(1)')
        put(self.root/'retention_policy.py', b'# test')
        self.publish()
        self.pub.register_version('unit')
        return backup, code


class Offline(Fixture):
    def test_auth_isolation(self):
        backup, code = self.sensitive()
        for token in [self.watch, 'query-access', 'admin', '']:
            unknown = self.request('artifacts/'+'0'*64, token)
            for target in ['env-manifest','changes','artifacts/'+sha(self.raw.read_bytes())]:
                actual = self.request(target, token)
                self.assertEqual((actual.status,actual.read()), (401,unknown.getvalue()))
        for token, hidden, visible in [(self.basic, [backup, code], []),
                                       (self.code, [backup], [code]), (self.backup, [code], [backup])]:
            anon = self.request('artifacts/'+'0'*64, token)
            self.assertEqual(anon.status,403)
            manifest = self.request('env-manifest',token)
            env = json.load(manifest)
            self.assertTrue(validate_envelope_11(env))
            page = self.request('changes?cursor='+manifest.headers['X-Research-Cursor'],token).read()
            for path in hidden:
                digest = sha(path.read_bytes())
                result = self.request('artifacts/'+digest,token)
                self.assertEqual((result.status,result.read()), (403,anon.getvalue()))
                self.assertNotIn(digest,json.dumps(env))
                self.assertNotIn(digest.encode(),page)
            for path in visible:
                self.assertEqual(self.request('artifacts/'+sha(path.read_bytes()),token).read(),path.read_bytes())
        self.settings['research_local_tunnel'] = False
        self.assertEqual(self.request('env-manifest').status,403)
        self.settings['research_tls_proxies'] = ['127.0.0.1']
        self.assertEqual(self.request('env-manifest',headers={'X-Forwarded-Proto':'https'},peer='192.0.2.1').status,403)
        self.assertEqual(self.request('env-manifest',headers={'X-Forwarded-Proto':'https'}).status,200)

    def test_unpublished_and_strict_parameters(self):
        self.assertEqual(self.request('env-manifest').status,503)
        self.assertEqual(self.request('artifacts/'+'0'*64).status,503)
        self.publish()
        cursor = self.remote.baseline()[0]
        for value in ['', 'cursor=1','cursor='+cursor+'&limit=501','cursor='+cursor+'&limit=00',
                      'cursor='+cursor+'&cursor='+cursor,'cursor='+cursor+'&file=x']:
            self.assertEqual(self.request('changes?'+value).status,400)
        for suffix in ['A'*64,'../bot.sqlite3','%2e%2e%2f','0'*65,'']:
            self.assertEqual(self.request('artifacts/'+suffix).status,400)

    def test_realpath_and_changed_bytes(self):
        self.publish()
        raw = self.raw.read_bytes()
        target = 'artifacts/'+sha(raw)
        put(self.raw,b'change')
        result = self.request(target)
        self.assertEqual(result.status,410)
        self.assertNotIn(b'change',result.read())
        other = put(self.root/'external/a.yrp',raw)
        link = self.raw.parent/'link'
        try:
            link.symlink_to(other.parent, target_is_directory=True)
        except OSError:
            if os.name != 'nt':
                raise
            import _winapi
            try:
                _winapi.CreateJunction(str(other.parent),str(link))
            except PermissionError:
                # Managed Windows workspaces already expose the same tree through a
                # junction. Exercise its real OS resolution without creating one.
                alias = Path.cwd()
                if alias.resolve() == alias:
                    alias = Path.home()/'Documents/ChatGPT'/ROOT.parents[1].name/'.tmp-ops'/ROOT.name
                self.assertEqual(alias.resolve(),ROOT)
                self.assertNotEqual(alias,ROOT)
                self.api.replays = alias/self.raw.parent.relative_to(ROOT)
                mapped = self.api.replays/self.raw.name
                put(self.raw,raw)
                self.sql('UPDATE objects SET path=?',(str(mapped),))
                self.assertNotEqual(mapped.resolve(strict=True),mapped)
                self.assertEqual(self.request(target).status,410)
                self.api.replays = self.raw.parent
        for path in [other,link/'a.yrp',self.raw.parent/'..'/'replays/a.yrp',Path('a.yrp')]:
            self.sql('UPDATE objects SET path=?',(str(path),))
            self.assertEqual(self.request(target).status,410)
        self.raw.unlink()
        self.publish()
        self.assertEqual(self.request(target).status,410)

    def test_in_place_edit_during_stream(self):
        put(self.raw,b'a'*(api.BLOCK+11))
        self.publish()
        original = self.api.send
        def mutate(h,data):
            with self.raw.open('r+b', buffering=0) as f:
                f.seek(api.BLOCK)
                f.write(b'x'*11)
            original(h,data)
        with patch.object(self.api,'send',mutate):
            response = self.request('artifacts/'+sha(self.raw.read_bytes()))
        self.assertEqual(response.read(),b'a'*api.BLOCK)
        self.assertGreater(int(response.headers['Content-Length']),api.BLOCK)

    def test_zero_scan_pack(self):
        self.publish()
        connect = sqlite3.connect
        fail = Mock(side_effect=AssertionError('request-time bulk operation'))
        class NoCopy(sqlite3.Connection):
            backup = fail
            serialize = fail
        def readonly(database, **kwargs):
            self.assertTrue(database.endswith('/catalog.sqlite3?mode=ro'))
            return connect(database, factory=NoCopy, **kwargs)
        with ExitStack() as stack:
            for name in ('os.walk','os.scandir','os.listdir','pathlib.Path.rglob','pathlib.Path.glob',
                         'tarfile.open','zipfile.ZipFile','shutil.copyfile','shutil.copyfileobj','shutil.make_archive'):
                stack.enter_context(patch(name,fail))
            stack.enter_context(patch('sqlite3.connect', readonly))
            cursor, gen = self.remote.baseline()
            page = self.remote.page(cursor,1)
            self.assertEqual(page['generation'],gen)
            self.assertEqual(self.remote.page(page['next_cursor'],1)['changes'],[])
            self.assertEqual(self.request('artifacts/'+sha(self.raw.read_bytes())).read(),b'native')
            fail.assert_not_called()

    def test_rate_and_backoff(self):
        self.publish()
        now = [0.]
        limiter = api.ResearchSync(self.root,self.data,self.raw.parent,{},clock=lambda:now[0]).limiter
        def sleep(seconds):
            now[0] += seconds
        with patch('time.sleep',sleep):
            limiter.take(62500)
            self.assertEqual(now[0],0)
            limiter.take(31250)
            self.assertAlmostEqual(now[0],0.5,delta=0.02)
        self.api.guard = lambda: True
        busy = self.request('env-manifest')
        self.assertEqual((busy.status,busy.headers['Retry-After']),(429,'2'))
        self.api.guard = lambda: False
        for _ in range(replay.DOWNLOAD_CONCURRENCY):
            self.app._download_slots.acquire()
        self.assertEqual(self.request('artifacts/'+sha(b'native')).status,429)
        for _ in range(replay.DOWNLOAD_CONCURRENCY):
            self.app.release_download()
        delay = Mock()
        opener = Mock()
        error = HTTPError('',429,'busy',{'Retry-After':'900'},None)
        opener.open.side_effect = [error]*5
        with self.assertRaises(HTTPError):
            client.Remote('https://test','test',sleep=delay,opener=opener).get('changes')
        self.assertEqual([c.args for c in delay.call_args_list],[(30,)]*4)
        with patch.object(self.app.limiter,'take',wraps=self.app.limiter.take) as global_take:
            self.assertEqual(self.request('artifacts/'+sha(b'native')).read(),b'native')
            global_take.assert_called_once_with(6)

    def test_zero_retransfer(self):
        self.publish()
        pc = put(self.root/'pc/archive.yrp',b'native')
        for attempt in range(2):
            self.requests.clear()
            self.assertEqual(self.sync(reuse=[pc.parent],limit=1),0)
            self.assertFalse(any(r.startswith('artifacts/') for r in self.requests))
        self.assertEqual(next((self.local/'replays').rglob('*.yrp')).read_bytes(),b'native')

    def test_paging_pins_and_expiry(self):
        self.publish()
        cursor = self.remote.page(self.remote.baseline()[0],1)['next_cursor']
        for suffix in ('.analysis.json','.evidence.json'):
            put(Path(str(self.raw)+suffix),suffix.encode())
        self.publish()
        first = self.remote.page(cursor,1)
        self.assertTrue(first['has_more'])
        put(self.data/'cache/cards.json',b'later')
        self.publish()
        second = self.remote.page(first['next_cursor'],1)
        self.assertFalse(second['has_more'])
        self.assertEqual(first['head_seq'],second['head_seq'])
        later = self.remote.page(second['next_cursor'],1)
        self.assertEqual(later['changes'][0]['artifact']['sha256'],sha(b'later'))
        self.sql('DELETE FROM changes WHERE seq=?',(second['changes'][0]['seq'],))
        gone = self.request('changes?cursor='+first['next_cursor'])
        self.assertEqual(gone.status,410)
        self.assertEqual(json.load(gone),dict(ok=False,error='gone',resync_required=True,manifest_path=api.MANIFEST))

    def test_baseline_exceeds_preview_and_rebuild(self):
        with closing(sqlite3.connect(self.db)) as db, db:
            for i in range(2,37):
                path = put(self.raw.parent/f'{i}.yrp',str(i).encode())
                db.execute('INSERT INTO replays VALUES (?,?,?,?)',(i,str(i),path.name,i))
        self.publish()
        self.sync(limit=7)
        self.assertEqual(len(list((self.local/'replays').rglob('*.yrp'))),36)
        previous = self.sql('SELECT max(generation) FROM generations')[0][0]
        self.raw.unlink()
        self.publish()
        self.sql('DELETE FROM generations WHERE generation=?',(previous,))
        self.requests.clear()
        self.assertEqual(self.sync(limit=7),0)
        self.assertIn('env-manifest',self.requests)
        with closing(sqlite3.connect(self.local/'.sync/state.sqlite3')) as db:
            self.assertEqual(db.execute('SELECT sum(server_available) FROM archive').fetchone()[0],35)

    def test_partial_resume_and_corruption(self):
        self.publish()
        self.sync()
        cursor = self.state()
        data = b'published analysis'
        put(Path(str(self.raw)+'.analysis.json'),data)
        self.publish()
        get = self.remote.get
        def short(path,offset=0):
            res = get(path,offset)
            if path.startswith('artifacts/'):
                res.truncate(4)
            return res
        with patch.object(self.remote,'get',short), self.assertRaisesRegex(ValueError,'incomplete'):
            self.sync()
        self.assertEqual(self.state(),cursor)
        self.assertFalse(list((self.local/'replays').rglob('*.json')))
        def corrupt(path,offset=0):
            res = get(path,offset)
            if path.startswith('artifacts/'):
                self.assertEqual(offset,4)
                self.assertEqual(res.status,206)
                res.write(b'x')
                res.seek(0)
            return res
        with patch.object(self.remote,'get',corrupt), self.assertRaisesRegex(ValueError,'SHA-256'):
            self.sync()
        self.assertEqual(self.state(),cursor)
        self.assertFalse(list((self.local/'replays').rglob('*.json')))
        self.assertEqual(self.sync(),len(data))

    def test_backup_checks_and_preflight(self):
        backup, _ = self.sensitive()
        self.remote.token = self.backup
        with self.assertRaisesRegex(RuntimeError,'preflight'):
            self.sync(preflight=lambda:False)
        self.assertFalse(self.requests)
        self.assertFalse(self.local.exists())
        self.sync()
        with closing(sqlite3.connect(self.local/'.sync/state.sqlite3')) as db:
            meta, checks = db.execute("SELECT artifact,checks FROM archive WHERE logical_key LIKE 'daily_backup/%'").fetchone()
        a, info = json.loads(meta),json.loads(checks)
        self.assertEqual((info['row_counts']['replays'],info['latest_replay_at'],info['backup_at'],info['quick_check']),
                         (1,100,'2026-12-01','ok'))
        target = self.local/'snapshot'/backup.name
        for bad in (backup.read_bytes()[:-6],gzip.compress(b'invalid sqlite')):
            candidate = put(self.root/'bad',bad)
            with self.assertRaises((EOFError,sqlite3.DatabaseError)):
                client.verify_format(candidate,a,target)
        self.assertEqual(target.with_suffix('').read_bytes(),self.db.read_bytes())

    def test_delete_keeps_history(self):
        self.publish()
        self.sync()
        self.raw.unlink()
        self.publish()
        self.assertEqual(self.sync(),0)
        with closing(sqlite3.connect(self.local/'.sync/state.sqlite3')) as db:
            self.assertEqual(db.execute('SELECT server_available FROM archive').fetchone()[0],0)
        self.assertEqual(next((self.local/'replays').rglob('*.yrp')).read_bytes(),b'native')

    def test_legacy_dispatch(self):
        with patch.object(self.app,'search',return_value={'items':[]}) as search:
            self.assertEqual(json.load(self.request('matches?page=1',self.watch)),{'ok':True,'items':[]})
            search.assert_called_once_with({'page':['1']})
        self.assertEqual(self.request('matches',self.basic).status,401)
        self.assertEqual(self.request('download?id=x',self.watch).status,400)
        # The WP3 candidate omits the legacy compatibility selector dependency.
        import sys
        selector = SimpleNamespace(select_download=lambda path, cache: path)
        with patch.dict(sys.modules, {'bot.replay_runtime': selector}):
            self.assertEqual(self.request('download?id=1',self.watch).read(),b'native')


class Loopback(Fixture):
    def test_http_8792_lifecycle(self):
        self.publish()
        try:
            self.exercise_http()
        except (URLError, OSError) as error:
            cause = getattr(error,'reason',error)
            if getattr(cause,'winerror',None) == 10013:
                self.skipTest('WinError 10013 on real loopback TCP')
            raise

    def exercise_http(self):
        server = replay.ReplayApiServer(self.root, host='127.0.0.1', port=8792,
                                        research_settings=self.settings)
        thread = threading.Thread(target=server.httpd.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join,5)
        self.addCleanup(server.stop)
        url = 'http://127.0.0.1:8792'
        pc = put(self.root/'pc/native.yrp',self.raw.read_bytes())
        def cli():
            out = io.StringIO()
            with patch.dict(os.environ,RESEARCH_TOKEN=self.basic), redirect_stdout(out):
                client.main(['--url',url,'--local-tunnel','--root',str(self.local),
                             '--reuse-dir',str(pc.parent),'--limit','1'])
            return json.loads(out.getvalue())['downloaded_bytes']
        self.assertEqual(cli(),0)
        remote = client.Remote(url,self.basic,local_tunnel=True)
        self.assertEqual(cli(),0)
        side = put(Path(str(self.raw)+'.analysis.json'),b'first analysis')
        self.publish()
        self.assertEqual(cli(),len(side.read_bytes()))
        cursor = self.state()
        original = side.read_bytes()
        update = b'second complete analysis'
        put(side,update)
        self.publish()
        research = server.app.research
        send = research.send
        def interrupt(h, data):
            if h.path.startswith(api.ARTIFACTS):
                h.wfile.write(data[:5])
                h.close_connection = True
            else:
                send(h,data)
        with patch.object(research,'send',interrupt), self.assertRaisesRegex(ValueError,'incomplete'):
            cli()
        self.assertEqual(self.state(),cursor)
        target = next((self.local/'replays').rglob('*.analysis.json'))
        self.assertEqual(target.read_bytes(),original)
        def tamper(h, data):
            if h.path.startswith(api.ARTIFACTS):
                self.assertEqual(h.headers['Range'],'bytes=5-')
                data = b'x'*len(data)
            send(h,data)
        with patch.object(research,'send',tamper), self.assertRaisesRegex(ValueError,'SHA-256'):
            cli()
        self.assertEqual(self.state(),cursor)
        self.assertEqual(target.read_bytes(),original)
        self.assertEqual(cli(),len(update))
        self.assertEqual(target.read_bytes(),update)
        previous = self.sql('SELECT max(generation) FROM generations')[0][0]
        side.unlink()
        self.publish()
        self.sql('DELETE FROM generations WHERE generation=?',(previous,))
        with self.assertRaises(HTTPError) as gone:
            remote.page(self.state(),1)
        self.assertEqual(gone.exception.code,410)
        self.assertEqual(cli(),0)
        self.assertEqual(target.read_bytes(),update)
        with closing(sqlite3.connect(self.local/'.sync/state.sqlite3')) as db:
            self.assertEqual(db.execute('SELECT server_available FROM archive WHERE sha256=?',
                                       (sha(update),)).fetchone()[0],0)
        remote.token = self.watch
        with remote.get('ping') as res:
            self.assertEqual(json.load(res)['worker'],'worker')
        with self.assertRaises(HTTPError) as denied:
            remote.baseline()
        self.assertEqual(denied.exception.code,401)


if __name__ == '__main__':
    unittest.main()
