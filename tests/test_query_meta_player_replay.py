"""WP2 contract tests against native artifact wrappers and both real HTTP handlers."""
from contextlib import ExitStack, closing, contextmanager
import builtins
import copy
import io
import gzip
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.parse import quote, urlencode, urlsplit
from zipfile import ZipFile

import test_query_extensions as http
from bot import qq_profile_cache as qq
from bot.query_core import QueryRequestError, evidence_request
from bot.query_evidence import validate_envelope_11
from bot.query_meta_evidence import published_evidence
from bot.query_precompute import cache_path
from bot.statistics_matrix_cell import _key, publish_cell_basis
from bot.statistics_quality import enable

PLAYER = '甲 A'
NAME = quote(PLAYER)
D = 'a' * 64
G1 = 'b' * 64
OTHER = 'c' * 64
ROUTES = ('meta/overview', 'meta/matrix', 'meta/matrix-cell?row=A&column=A',
          'meta/card-report', f'player/{NAME}/decks', f'player/{NAME}/side-plan', f'replay/{D}')
PREFIX = '/query-api/evidence/'
RATE = dict(numerator=1, denominator=2, percentage=50.0, unknown_samples=0, wins=1, losses=1, draws=1)
SCOPE = dict(self_range='200', opponent_range='200')
FILTERS = dict(metric='opening', threshold='1', min_games=10, partition='auto', sort='rate', seat='all',
               phase=['main_first','main_second','side_first','side_second'], deck=[])
SEATS = dict(side_games=1, added=[dict(code=42, max_copies=1)], removed=[])
OPPONENT = dict(deck='Z', matches=2, recent_matches=2, first=SEATS, second=dict(side_games=0, added=[], removed=[]),
                sessions=[dict(id='s', digest=G1, first_player=0, side_seats=['first'])],
                sample_low=True, seat_unknown_games=1)


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(obj, ensure_ascii=False).encode()
    path.write_bytes(gzip.compress(data) if path.suffix == '.gz' else data)


def report(path, body, **meta):
    write(path, dict(dict(version=2, saved=80, status=200, body=json.dumps(body),
                          own='200', opponent='200', quality_enabled=False), **meta))


def seed(root, db_path):
    enable(False)
    cache = root / 'cache'
    roster = dict(generated_at=75, covered_players=3, current_players=5, unidentified_players=1,
                  deck_distribution=[dict(name='Z', players=2), dict(name='未识别', players=1)])
    report(cache / 'roster.json', roster)
    common = dict(rank_scope=SCOPE, rank_membership_version='pop1', generated_at=75)
    samples = [dict(digest=D, player=PLAYER, outcome='win', first_player=1, recorded_at=71),
               dict(digest=D, player='B', outcome='loss', first_player=0, recorded_at=71),
               dict(digest=G1, player='B', outcome='draw', first_player=None, recorded_at=70)]
    cell = dict(row='A', column='A', perspectives=3, first=RATE, second=RATE,
                unknown_first=1, metrics=RATE)
    matrix = dict(common, classification_revision=9, draws_in_denominator=False,
                  total=RATE, perspectives=3, small_games=2, rows=['Z','A'], columns=['A','Z'],
                  cells=[cell], filters=dict(rows=[], columns=[], first_player=None, internal_only=False))
    mp = cache / 'matrix-200-200.json'
    report(mp, matrix)
    publish_cell_basis(mp, matrix, {('A','A'): samples}, 100)
    card_rows = [dict(code=n, name=str(n), deck=deck, wins=4, losses=4, draws=4,
                      games=12, rate=100/3) for n, deck in [(92, 'Z'), (42, 'A')]]
    cards = dict(common, version=2, base=dict(denominator=20, wins=8, rate=40, unknown=1),
                 rows=card_rows, total=2, shown=2, truncated=False, filters=FILTERS)
    report(cache / 'card-report-200-200-min10.json', cards)
    picked = dict(digest=D, recorded_at=75)
    plan = dict(version=1, player=PLAYER, selected=picked, top_decks=6, recent_matches=5,
                min_side_games=3, rank_scope=dict(opponent_range=200), opponents=[OPPONENT],
                total_matches=2)
    build = dict(person=dict(player=PLAYER), selected=picked, cards=[dict(code=42, partition='main')],
                 inferred_side=dict(conflict=True, cards=[dict(code=13, copies=2)]))
    write(qq._build_json(root, PLAYER), dict(version=1, player=PLAYER, result=build, built_at=80))
    write(qq._section_json(root, PLAYER, 'side'), dict(version=1, player=PLAYER, side_plan=plan, built_at=81))
    # HTTP fixture owns its Store and replaces stat_views for legacy binding tests.
    # Restore the relevant production columns and indexes in this temporary database.
    with closing(sqlite3.connect(db_path)) as db, db:
        db.executescript('''
            CREATE TABLE IF NOT EXISTS stat_games(digest TEXT PRIMARY KEY, recorded_at REAL,
              received_at REAL, expires_at REAL);
            DROP TABLE IF EXISTS stat_views;
            CREATE TABLE stat_views(digest TEXT, player TEXT, player_index INTEGER, outcome TEXT,
              first_player INTEGER, PRIMARY KEY(digest,player), UNIQUE(digest,player_index));
            CREATE TABLE IF NOT EXISTS stat_match_identity(digest TEXT PRIMARY KEY, session_id TEXT,
              game_no INTEGER, resolved INTEGER, computed_at REAL);
            CREATE INDEX fixture_identity_session ON stat_match_identity(session_id,game_no);
            CREATE TABLE IF NOT EXISTS replays(id INTEGER PRIMARY KEY,rel_path TEXT);
            CREATE TABLE IF NOT EXISTS stat_files(replay_id INTEGER PRIMARY KEY,digest TEXT);
            CREATE INDEX IF NOT EXISTS stat_files_digest ON stat_files(digest);
        ''')
        db.executemany('INSERT INTO stat_games(digest,recorded_at,received_at,expires_at) VALUES (?,70,71,900)',
                       [(D,), (G1,)])
        db.executemany('INSERT INTO stat_match_identity(digest,session_id,game_no,resolved,computed_at) '
                       "VALUES (?,'session',?,1,80)", [(D,2),(G1,1)])
        db.executemany('INSERT INTO stat_views VALUES (?,?,?,?,?)', [(D,PLAYER,0,'win',1),(D,'B',1,'loss',0)])
    return matrix, cards, build, plan


@contextmanager
def guarded(network=True):
    targets = ['bot.statistics_matrix.query','bot.statistics_matrix.filter_snapshot',
               'bot.statistics_matrix_cell.query','bot.statistics_card_report.query',
               'bot.statistics_build_detail.query','bot.statistics_side_recent.query',
               'bot.statistics_match_index.initialize','bot.statistics_match_index.refresh',
               'bot.statistics_match_index.rebuild','bot.replay_api.ReplayStore._build_index',
               'bot.replay_api.ReplayStore._build_index_steps','bot.statistics_rank_scope.membership_version',
               'bot.web_perf_metrics.acquire_query_lock','bot.statistics_portal.StatisticsPortal._cached_query_reply_sync',
               'bot.statistics_refresh.QueryRefresh.get','bot.statistics_refresh.QueryRefresh._persist',
               'bot.query_precompute.write_precomputed','bot.qq_profile_cache._atomic',
               'bot.store.Store.all_replays','bot.store.Store.replays_for_player','bot.store.Store.insert_link',
               'bot.statistics_rank_scope.fetch_profile','bot.query_core.QueryCore._cached',
               'bot.query_core.QueryCore.replay_file','bot.query_core.QueryCore._replay_items',
               'bot.statistics_recording_names.catalog_many','pathlib.Path.write_bytes',
               'pathlib.Path.write_text','os.replace','queue.Queue.put']
    if network:
        targets.extend(['socket.socket.connect','urllib.request.urlopen'])
    write_attempt = Mock(side_effect=AssertionError('opened a file for writing'))
    def read_opener(original):
        def guarded_open(path, mode='r', *args, **kwargs):
            if any(flag in mode for flag in 'wax+'):
                write_attempt(path)
            return original(path, mode, *args, **kwargs)
        return guarded_open

    with ExitStack() as stack:
        mocks = [stack.enter_context(patch(k, side_effect=AssertionError(k))) for k in targets]
        stack.enter_context(patch('builtins.open', read_opener(builtins.open)))
        stack.enter_context(patch('io.open', read_opener(io.open)))
        yield
        for mock in (*mocks, write_attempt):
            mock.assert_not_called()


class ReadTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / 'stats.db'
        self.matrix, self.cards, self.build, self.plan = seed(self.root, self.db)
        self.mp = self.root / 'cache/matrix-200-200.json'
        self.zp = self.mp.with_suffix('.cells.zip')
        self.cp = self.root / 'cache/card-report-200-200-min10.json'

    def read(self, path, status=200, now=100):
        parts = urlsplit(path)
        route, entity, options = evidence_request(parts.path, parts.query)
        result = published_evidence(self.db, self.root / 'replays', now, route, entity, options)
        self.assertTrue(validate_envelope_11(result), result)
        self.assertEqual(200 if result['ok'] else 503, status, result)
        return result

    def side(self, plan):
        write(qq._section_json(self.root, PLAYER, 'side'), dict(version=1, player=PLAYER, side_plan=plan))

    def test_schema_all_routes_ready_and_missing(self):
        for path in ROUTES:
            with self.subTest(path=path):
                result = self.read(path)
                bad = copy.deepcopy(result)
                section = next(iter(bad['data'].values()))
                section['data'].clear()
                self.assertFalse(validate_envelope_11(bad))
                if result['kind'] in ('replay_locator', 'player_build_side'):
                    bad = copy.deepcopy(result)
                    bad['meta']['provenance']['entity'].clear()
                    self.assertFalse(validate_envelope_11(bad))
        self.db = self.root / 'absent/stats.db'
        for path in ROUTES:
            with self.subTest(path=path):
                value = self.read(path, 503)
                self.assertEqual(value['error'], 'evidence_not_ready')
                self.assertTrue(all(s['reason'] and s['data'] is None for s in value['data'].values()))
        self.assertFalse(self.db.exists())

    def test_portal_dispatch_and_gateway_roundtrip_parameters(self):
        from bot.query_core import QueryCore
        from bot.statistics_portal import StatisticsPortal
        portal = StatisticsPortal(self.db, self.root / 'replays', lambda: 100, 'x' * 43)
        def internal(path, params):
            status, _, raw, _ = portal._query_extension_reply(urlsplit(path + '?' + urlencode(params)))
            self.assertEqual(status, 200, raw)
            return json.loads(raw)
        client = Mock()
        client.get_json.side_effect = internal
        core = QueryCore(client)
        with guarded():
            for path in ROUTES:
                parts = urlsplit(path)
                self.assertEqual(core.published_evidence(parts.path, parts.query), self.read(path))
        with patch.dict(os.environ, YGO_QUERY_EVIDENCE='0'):
            reply = portal._query_extension_reply(urlsplit('/statistics/api/query-evidence/meta/matrix'))
            self.assertEqual((reply[0], json.loads(reply[2])['error']), (503,'evidence_disabled'))

    def test_zero_recompute_and_indexed_read_only_sql(self):
        connect = sqlite3.connect
        trace = []
        def ro(database, **kwargs):
            self.assertTrue(database.endswith('?mode=ro') and kwargs['uri'])
            db = connect(database, **kwargs)
            db.set_trace_callback(trace.append)
            return db
        with guarded(), patch('sqlite3.connect', side_effect=ro) as opened:
            for path in ROUTES:
                self.read(path)
            self.read('replay/' + OTHER, 503)
            self.db = self.root / 'absent/stats.db'
            for path in ROUTES:
                self.read(path,503)
        self.assertEqual(opened.call_count, 2)
        for sql in trace:
            if sql != 'BEGIN':
                self.assertIn('WHERE', sql)
                self.assertTrue(sql.startswith('SELECT'))
        self.assertTrue(any('stat_games WHERE digest=' in s for s in trace))

    def test_frozen_scope_rates_and_order(self):
        overview = self.read(ROUTES[0])
        self.assertEqual(overview['data']['coverage']['data'], dict(current=5, covered=3, unidentified=1))
        self.assertEqual(overview['data']['deck_distribution']['data']['items'][-1]['name'], '未识别')
        scopes = overview['meta']['provenance']['metrics']
        self.assertEqual((scopes[0]['ranking_basis'], scopes[0]['sample_unit'], scopes[0]['self_rank_range']),
                         ('snapshot_current','distinct_roster_player',[1,100]))
        for name in ('matrix','card_report'):
            self.assertEqual(overview['data'][name]['data']['artifact_ref'], overview['data'][name]['artifact_ref'])
        value = self.read(ROUTES[1])
        self.assertEqual(value['view'], 'table')
        self.assertEqual(value['data']['matrix']['data']['rows'], ['Z','A'])
        clipped = self.read('meta/matrix?row=A&col=A&limit=1')['data']['matrix']['data']
        self.assertEqual(clipped['cells'][0]['metrics'], RATE)
        self.assertEqual(value['meta']['provenance']['metrics'][0]['denominator'], 'wins/(wins+losses)')
        cell = self.read(ROUTES[2])['data']['cell']['data']
        self.assertEqual([(s['digest'],s['player']) for s in cell['sample_refs'][:2]], [(D,PLAYER),(D,'B')])
        card = self.read(ROUTES[3])
        self.assertEqual(card['meta']['provenance']['metrics'][0]['denominator'], 'wins/(wins+losses+draws)')
        self.assertEqual(card['data']['card_report']['data']['rows'], self.cards['rows'])
        got = self.read('meta/card-report?code=42&deck=A&limit=1')['data']['card_report']['data']
        self.assertEqual(got['rows'], self.cards['rows'][1:])
        self.assertEqual(got['base'], self.cards['base'])

    def test_generation_and_missing_vs_zero_sample(self):
        with ZipFile(self.zp) as z:
            meta = json.loads(z.read('meta.json'))
        for change in (dict(rank_membership_version='other'),dict(stamp=0),dict(generated_at=1),dict(built_at=1)):
            with self.subTest(change=change), ZipFile(self.zp, 'w') as z:
                z.writestr('meta.json', json.dumps(dict(meta, **change)))
            self.read(ROUTES[2], 503)
        publish_cell_basis(self.mp, self.matrix, {('A','A'): []}, 100)
        self.assertIsNone(self.read(ROUTES[2])['data']['cell']['data']['sample_refs'])
        self.zp.unlink()
        self.assertIsNone(self.read(ROUTES[2])['data']['cell']['data']['sample_refs'])
        self.matrix['cells'][0]['perspectives'] = 0
        report(self.mp, self.matrix)
        self.assertEqual(self.read(ROUTES[2])['data']['cell']['data']['sample_refs'], [])
        self.read('meta/matrix-cell?row=X&column=A', 503)

    def test_population_threshold_and_short_archive(self):
        for path in ('meta/matrix?self_range=100','meta/matrix?threshold=2','meta/card-report?min=5',
                     'meta/card-report?opponent_range=all','meta/card-report?threshold=5',
                     'meta/card-report?threshold=0.25'):
            self.read(path, 503)
        alt = self.root / 'cache/card-report-100-200-min5.json'
        report(alt, self.cards, own='100')
        self.read('meta/card-report?self_range=100&min=5', 503)
        exact = dict(self.cards, rank_scope=dict(SCOPE,self_range='100'), filters=dict(FILTERS,min_games=5))
        report(alt, exact, own='100')
        self.read('meta/card-report?self_range=100&min=5')
        report(self.cp, dict(self.cards, truncated=True,total=501))
        self.read('meta/card-report?code=42', 503)

    def test_exact_web_deck_report_and_unlabelled_aggregate(self):
        from types import SimpleNamespace
        from bot.statistics_refresh import QueryRefresh
        rows = [{k:v for k,v in row.items() if k!='deck'} for row in self.cards['rows']]
        report(self.cp, dict(self.cards, rows=rows))
        self.read('meta/card-report?deck=A',503)
        args = dict(deck='"A"', deck_match='exact', seat='all', phase=FILTERS['phase'],
                    metric='opening',threshold='1',min='10',sort='rate',self_range='200',opponent_range='200')
        key = ('card-report',urlencode(sorted(args.items()),doseq=True))
        path = QueryRefresh._path(SimpleNamespace(directory=self.root / 'query-cache/last-success'),key)
        scoped = dict(self.cards, rows=[rows[1]], total=1, shown=1, filters=dict(FILTERS,deck=['A']))
        write(path, dict(saved=80,result=[200,'application/json',json.dumps(scoped),{}]))
        selected = self.read('meta/card-report?deck=A&code=42')['data']['card_report']
        self.assertEqual(selected['data']['rows'],[rows[1]])
        self.assertEqual(selected['artifact_ref'],path.relative_to(self.root).as_posix())

    def test_side_checks_and_real_empty(self):
        for change in (dict(selected=dict(digest=OTHER)),dict(player='B'),dict(top_decks=2),
                       dict(recent_matches=1),dict(min_side_games=1),dict(rank_scope=None),
                       dict(latest_side_only=True)):
            self.side(dict(self.plan, **change))
            self.read(ROUTES[5], 503)
        write(qq._section_json(self.root, PLAYER, 'side'),
              dict(player=PLAYER, version=1, format=4, reply_pages=['QQ']))
        self.read(ROUTES[5], 503)
        self.side(dict(self.plan, opponents=[], total_matches=0))
        self.assertEqual(self.read(ROUTES[5])['data']['side_plan']['data']['opponents'], [])
        self.read(ROUTES[5] + '?digest=' + OTHER, 503)
        self.side(self.plan)
        side = self.read(ROUTES[5])['data']['side_plan']['data']
        self.assertEqual(side['opponents'], [OPPONENT])
        self.assertTrue(side['inferred_side']['inferred'] and side['inferred_side']['conflict'])
        self.assertIs(side['inferred_side']['cards'][0]['inferred'],True)
        self.assertEqual(side['selected']['digest'], D)
        qq._build_json(self.root, PLAYER).unlink()
        self.read(ROUTES[5], 503)
        build = dict(self.build, source=self.build['selected'])
        del build['selected']
        write(cache_path(self.root,PLAYER),dict(version=1,player=PLAYER,payload=build))
        self.assertEqual(self.read(ROUTES[4])['data']['decks']['data']['selected']['digest'], D)

    def test_locator_ambiguous_or_missing_evidence(self):
        data = self.read(ROUTES[6])['data']['locator']['data']
        self.assertEqual((data['digest'],data['session'],data['game_no'],data['g1_digest'],
                          data['winner'],data['available']), (D,'session',2,G1,PLAYER,False))
        self.assertEqual(len(data['perspectives']),2)
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("INSERT INTO stat_match_identity VALUES (?,'session',1,1,80)", (OTHER,))
            db.execute("UPDATE stat_views SET outcome='unknown' WHERE digest=?", (D,))
        data = self.read(ROUTES[6])['data']['locator']['data']
        self.assertIsNone(data['g1_digest'])
        self.assertIsNone(data['winner'])
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute('UPDATE stat_match_identity SET resolved=0 WHERE digest=?',(D,))
        data = self.read(ROUTES[6])['data']['locator']['data']
        self.assertIsNone(data['game_no'])
        self.assertIsNone(data['session'])
        self.assertFalse(any('url' in key or 'link' in key for key in data))

    def test_locator_availability_and_legacy_unindexed_database(self):
        file = self.root / 'replays/game.yrp'
        file.parent.mkdir()
        file.write_bytes(b'replay')
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("INSERT INTO replays VALUES (1,'game.yrp')")
            db.execute("INSERT INTO stat_files VALUES (1,?)",(D,))
            db.execute('DROP INDEX fixture_identity_session')
        result = self.read(ROUTES[6])['data']['locator']['data']
        self.assertIs(result['available'],True)
        self.assertIsNone(result['g1_digest'])
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute('ALTER TABLE stat_games RENAME TO indexed_games')
            db.execute('CREATE TABLE stat_games AS SELECT * FROM indexed_games')
        refused = self.read(ROUTES[6],503)
        self.assertEqual(refused['data']['locator']['reason'],'index_missing')

    def test_allow_stale_and_invalid_options(self):
        for path in ROUTES[:-1]:
            self.read(path + ('&' if '?' in path else '?') + 'allow_stale=0', 503)
        self.read(ROUTES[6]+'?allow_stale=0',503,now=901)
        for opts in ('?limit=0','?limit=2&limit=1','?allow_stale=','?self_range=3','?oops=1'):
            with self.assertRaises(QueryRequestError):
                evidence_request('meta/matrix',opts[1:])
        for path in ('replay/x','player/x%2Fy/decks','meta/matrix-cell'):
            with self.assertRaises(QueryRequestError):
                evidence_request(path,'')


@unittest.skipIf(os.environ.get('WP2_SKIP_SOCKET') == '1', 'host loopback pending (WP2_SKIP_SOCKET)')
class GatewayTests(unittest.TestCase):
    call = http.ExtensionHTTPTests.call

    def setUp(self):
        server, gateway = http.ThreadingHTTPServer, http.WatchApiServer
        def bind_gateway(*args, **kwargs):
            kwargs['bind'] = ('127.0.0.1',8791)
            return gateway(*args, **kwargs)
        with patch.object(http,'WatchApiServer',bind_gateway), patch.object(
                http,'ThreadingHTTPServer',lambda addr,h:server(('127.0.0.1',8788),h)):
            http.ExtensionHTTPTests.setUp(self)
        self.assertEqual((self.port,self.core.portal.base),(8791,'http://127.0.0.1:8788'))
        seed(self.directory, self.store.path)

    def test_8791_to_8788(self):
        def expect(code,path):
            status, doc, headers = self.call(PREFIX + path)
            self.assertEqual(status,code,doc)
            self.assertTrue(validate_envelope_11(doc),doc)
            return doc,headers
        api = self.api._httpd
        light = Mock(wraps=api.query_light_gate)
        with patch.object(api,'query_light_gate',light), patch.object(
                api.query_heavy_gate,'acquire',side_effect=AssertionError('heavy gate')):
            self.assertEqual(http.request(self.port,PREFIX+ROUTES[0])[0],401)
            expect(400,'meta/matrix?limit=0')
            with patch.dict(os.environ,YGO_QUERY_EVIDENCE='0'):
                expect(503,ROUTES[0])
            for path in ROUTES:
                expect(200,path)
            slots = self.api.query_light_gate
            for _ in range(slots):
                self.assertTrue(light.acquire(blocking=False))
            try:
                doc,headers = expect(429,ROUTES[0])
                self.assertEqual((doc['error'],headers['Retry-After']),('busy','1'))
            finally:
                for _ in range(slots):
                    light.release()
            self.assertTrue(all(c.kwargs['timeout']==0 for c in light.acquire.call_args_list if 'timeout' in c.kwargs))
            # Switch only the initialized portal's database path to an empty directory.
            with patch.object(self.portal,'database',self.directory / 'missing/stats.db'):
                for path in ROUTES:
                    self.assertEqual(expect(503,path)[0]['error'],'evidence_not_ready')
