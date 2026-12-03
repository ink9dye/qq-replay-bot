"""Offline WP1 contract, producer and real 8791 -> 8788 handler tests."""
from contextlib import contextmanager, ExitStack
from functools import lru_cache
import copy
import gzip
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import Mock, patch

import test_query_extensions as http_fixture
from test_query_evidence import fixture
from bot import qq_card_cache
from bot.query_card_profile import profile, projection_path
from bot.query_evidence import (ERRORS_11, KINDS_11, PROFILE_SECTIONS, REASONS_11,
                                schema_11, validate_envelope_11)
from tools import precompute_qq_card as producer


@lru_cache(maxsize=1)
def draft_validator():
    # Optional independently installed validator. The service itself only uses the stdlib.
    import sys
    library = os.environ.get('EVIDENCE_SCHEMA_LIB')
    if library and library not in sys.path:
        sys.path.append(library)
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        if library:
            raise
        return None
    Draft202012Validator.check_schema(schema_11())
    return Draft202012Validator(schema_11())


def check_sample(doc):
    validator = draft_validator()
    if validator:
        validator.validate(doc)
    return validate_envelope_11(doc)


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, 'wt', encoding='utf-8') as out:
        json.dump(value, out)


def seed(db, at):
    directory = db.parent
    cache = directory / 'cache'
    cache.mkdir(exist_ok=True)
    catalog = {'123': {'id': 42, 'cn_name': '样卡', 'text': {'desc': '样例卡效'}},
               '124': {'id': 43, 'cn_name': '零投入'}}
    (cache / 'cards.json').write_text(json.dumps(catalog))
    (directory / 'card-equivalence.json').write_text(json.dumps(
        {'version': 1, 'groups': [{'canonical': 42, 'codes': [99, 42]}]}))
    people = [dict(player=str(rank), rank=rank, deck_type=str(rank)) for rank in range(1, 101)]
    first = dict(build='a', observed_game_no=1, observed_identity_confirmed=True)
    later = dict(build='b', observed_game_no=2)
    sessions = {'1': [first, later], '2': [first]}
    snapshot = dict(version=1, built_at=at, people=people, latest={'1': first, '2': first},
                    sessions=dict(usage=sessions, flow=sessions), copies={'a': {'42': 1}, 'b': {'42': 2}},
                    canonical_map={'99': '42'}, code_names={'42': '样卡'}, top_codes=[42],
                    roster_members=[p['player'] for p in people], roster_version='old-roster',
                    quality_enabled=False)
    producer.publish_card_projection(db, directory, snapshot, 42, at)
    save(qq_card_cache.winrate_path(db, 42), fixture(at=at))
    return snapshot


@contextmanager
def forbid_online_work(core=None, gateway=None):
    names = ('bot.card_winrate.collect', 'bot.card_winrate._compute', 'bot.card_winrate_query.query',
             'bot.card_usage_pie.load_card_inputs', 'bot.card_usage_pie.collect',
             'bot.card_flow.collect_flow', 'bot.qq_card_cache.inputs_for',
             'bot.qq_card_cache.load_snapshot', 'bot.qq_card_cache.snapshot_meta',
             'bot.qq_card_cache.ensure_snapshot', 'bot.qq_card_cache.build_snapshot',
             'bot.qq_card_cache.write_snapshot', 'bot.qq_card_cache.winrate_put',
             'bot.qq_card_cache._atomic_gzip', 'bot.eligible_snapshot.publish',
             'bot.statistics_refresh.QueryRefresh.get', 'bot.statistics_refresh.QueryRefresh._persist',
             'bot.statistics_portal.StatisticsPortal._cached_query_reply',
             'bot.web_perf_metrics.acquire_query_lock', 'bot.file_lock.bounded_file_lock',
             'bot.card_search.CardSearch._request', 'bot.card_search.CardSearch._fetch',
             'bot.card_search.CardSearch._fetch_release', 'bot.statistics_card_names.index',
             'tools.precompute_qq_card.publish_card_projection')
    with ExitStack() as stack:
        mocks = [stack.enter_context(patch(n, side_effect=AssertionError(n))) for n in names]
        if core:
            mocks.append(stack.enter_context(patch.object(core, '_cached', side_effect=AssertionError('cache'))))
        if gateway:
            mocks.append(stack.enter_context(patch.object(gateway.query_heavy_gate, 'acquire',
                                                         side_effect=AssertionError('heavy gate'))))
        try:
            yield
        finally:
            for mock in mocks:
                mock.assert_not_called()


class ProfileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.db = self.directory / 'bot.sqlite3'
        sqlite3.connect(self.db).close()
        self.snap = seed(self.db, 100)
        self.path = projection_path(self.db, 42)

    def read(self, code=42, now=110, **options):
        with forbid_online_work():
            value = profile(self.db, self.directory, now, code=code, **options)
        self.assertTrue(check_sample(value))
        return value

    def test_ready_alias_scope_source_and_bounded_projection(self):
        result = self.read(99, limit=1)
        self.assertEqual(result['meta']['status'], 'ready')
        data = result['data']
        self.assertEqual(set(data), set(PROFILE_SECTIONS))
        self.assertEqual(data['card_meta']['data']['description'], '样例卡效')
        self.assertEqual(data['usage']['data']['main_total'], 2)
        self.assertEqual(data['usage']['data']['side_total'], 1)
        flow = data['flow']['data']
        self.assertEqual((flow['items_total'], len(flow['items']), flow['side_used']), (2, 1, 1))
        p = result['meta']['provenance']
        self.assertEqual((p['entity']['requested_code'], p['entity']['canonical_code']), (99, 42))
        artifacts = {a['artifact_ref']: a for a in p['artifacts']}
        self.assertEqual(artifacts['winrate']['source_schema_version'], '1.0')
        self.assertEqual(artifacts['top100']['rank_membership_version'], 'old-roster')
        self.assertIsNone(artifacts['top100']['stale'])
        scopes = {m['segment']: m for m in p['metrics']}
        self.assertEqual(scopes['usage.main']['excluded_count'], 98)
        self.assertEqual(scopes['usage.main']['source_time'], 100)
        self.assertEqual(scopes['flow.side']['self_rank_range'], [1, 100])
        self.assertEqual(scopes['winrate.all.used']['opponent_rank_range'], [1, 200])
        self.assertIsNone(scopes['winrate.all.used']['recorded_at'])

    def test_known_zero_and_missing_index(self):
        missing = self.read(43, sections='usage')
        self.assertEqual(missing['data']['usage']['reason'], 'index_missing')
        producer.publish_card_projection(self.db, self.directory, self.snap, 43, 110)
        zero = self.read(43, sections='usage,flow')
        self.assertTrue(zero['ok'])
        self.assertEqual(zero['data']['usage']['data']['main_total'], 0)
        self.assertEqual(zero['data']['usage']['data']['main_dist']['0'], 2)
        self.assertEqual(zero['data']['flow']['data']['total_used'], 0)
        self.assertIsNone(zero['data']['flow']['data']['items'][1]['side']['rate'])

    def test_refuse_bad_scope_quality_format_age_and_unknown_freshness(self):
        original = qq_card_cache._read_gzip(self.path)
        for bad, reason in [({'scope': [1, 200]}, 'membership_incompatible'),
                            ({'quality_enabled': True}, 'quality_incompatible'),
                            ({'version': True}, 'format_incompatible'),
                            ({'usage': {}}, 'format_incompatible')]:
            with self.subTest(bad=bad):
                save(self.path, dict(original, **bad))
                value = self.read(sections='usage')
                self.assertEqual(value['data']['usage']['reason'], reason)
        save(self.path, original)
        for age, stale in [(1, None), (qq_card_cache.SNAPSHOT_FRESH_AGE + 1, True)]:
            value = self.read(now=100 + age, sections='flow', allow_stale=False)
            self.assertFalse(value['ok'])
            self.assertIs(value['meta']['provenance']['artifacts'][0]['stale'], stale)
            self.assertTrue(self.read(now=100 + age, sections='flow')['ok'])
        self.assertFalse(self.read(now=101 + qq_card_cache.SNAPSHOT_MAX_AGE, sections='flow')['ok'])
        self.path.write_bytes(b'damaged')
        self.assertEqual(self.read(sections='flow')['data']['flow']['reason'], 'format_incompatible')

    def test_partial_short_archive_and_explicit_zero_games(self):
        row = qq_card_cache._read_gzip(self.path)
        del row['flow']
        save(self.path, row)
        winrate = fixture(at=100)
        del winrate['payload20']
        save(qq_card_cache.winrate_path(self.db, 42), winrate)
        value = self.read()
        self.assertEqual(value['meta']['status'], 'partial')
        self.assertEqual(value['data']['flow']['reason'], 'section_missing')
        self.assertEqual(value['data']['winrate']['reason'], 'limit_exceeded_short_archive')
        zero = self.read(limit=5, sections='winrate')
        self.assertEqual(zero['meta']['status'], 'ready')
        self.assertEqual(zero['data']['winrate']['data']['matchups']['rows'], [])
        self.assertEqual(zero['data']['winrate']['data']['matchups']['base']['wins'], 0)

    def test_incremental_atomic_publish_preserves_sealed_generation(self):
        before = self.path.read_bytes()
        with patch('bot.qq_card_cache._atomic_gzip', side_effect=AssertionError('duplicate write')):
            producer.publish_card_projection(self.db, self.directory, self.snap, 99, 110)
        newer = dict(self.snap, built_at=110, roster_version='next')
        with patch('bot.qq_card_cache.os.replace', side_effect=OSError('interrupted')), self.assertRaises(OSError):
            producer.publish_card_projection(self.db, self.directory, newer, 42, 110)
        self.assertEqual(self.path.read_bytes(), before)
        producer.publish_card_projection(self.db, self.directory, newer, 42, 110)
        producer.publish_card_projection(self.db, self.directory, self.snap, 42, 110)
        self.assertEqual(self.read(sections='usage')['meta']['provenance']['artifacts'][0]['built_at'], 110)

    def test_schema_and_semantic_negatives(self):
        schema = schema_11()
        self.assertEqual(schema['$schema'], 'https://json-schema.org/draft/2020-12/schema')
        self.assertNotEqual(schema['$id'], json.loads(Path('docs/topics/query-evidence.schema.json').read_bytes())['$id'])
        d = schema['$defs']
        self.assertEqual(set(d['evidence']['properties']['kind']['enum']), set(KINDS_11))
        self.assertEqual(set(d['unavailable']['properties']['reason']['enum']), REASONS_11)
        self.assertEqual(set(d['error']['properties']['error']['enum']) | {'evidence_not_ready'}, ERRORS_11)
        value = self.read()
        for path, replacement in [(('kind',), 'unknown'), (('meta','schema_version'), '1.0'),
                (('meta','status'), 'partial'), (('data','flow','data'), None),
                (('data','usage','artifact_ref'), 'unpublished'), (('meta','provenance','metrics',0,'ranking_basis'), 'live'),
                (('meta','provenance','artifacts',0,'stale'), 0)]:
            bad = copy.deepcopy(value)
            node = bad
            for key in path[:-1]:
                node = node[key]
            node[path[-1]] = replacement
            self.assertFalse(validate_envelope_11(bad), path)


class ProfileHttpTests(unittest.TestCase):
    call = http_fixture.ExtensionHTTPTests.call

    def setUp(self):
        # Reuse Patch B's real authentication and handlers. Pin both ephemeral fixture ports.
        server = http_fixture.ThreadingHTTPServer
        api = http_fixture.WatchApiServer
        def gateway(*args, **kwargs):
            kwargs['bind'] = ('127.0.0.1', 8791)
            return api(*args, **kwargs)
        with patch.object(http_fixture, 'ThreadingHTTPServer', lambda addr, h: server(('127.0.0.1', 8788), h)), \
                patch.object(http_fixture, 'WatchApiServer', gateway):
            http_fixture.ExtensionHTTPTests.setUp(self)
        self.assertEqual(self.port, 8791)
        self.assertEqual(self.core.portal.base, 'http://127.0.0.1:8788')
        self.snap = seed(self.store.path, 80)

    def test_authenticated_gateway_8791_portal_8788_zero_recompute(self):
        root = '/query-api/evidence/card/99/profile'
        api = self.api._httpd
        def expect(status, path=root, *, authorized=True):
            actual, doc, headers = (self.call(path) if authorized else http_fixture.request(self.port, path))
            self.assertEqual(actual, status, doc)
            self.assertTrue(check_sample(doc), doc)
            return doc, headers

        light = Mock(wraps=api.query_light_gate)
        with forbid_online_work(self.core, api), patch.object(api, 'query_light_gate', light):
            expect(401, authorized=False)
            doc, _ = expect(200)
            self.assertEqual(doc['meta']['status'], 'ready')
            self.assertEqual(doc['data']['winrate']['data']['matchups']['base']['wins'], 0)
            self.assertEqual(doc['meta']['provenance']['entity']['canonical_code'], 42)
            doc, _ = expect(503, root + '?allow_stale=0')
            self.assertEqual(doc['error'], 'evidence_not_ready')
            for suffix in ('?limit=0', '?limit=21', '?limit=1&limit=1', '?sections=usage,usage',
                           '?sections=', '?sections=unknown', '?allow_stale=2', '?precomputed_only=0'):
                expect(400, root + suffix)
            expect(400, root.replace('99', '4294967296'))
            expect(404, root.replace('card/99/profile','player/x/unknown'))
            with patch.dict(os.environ, YGO_QUERY_EVIDENCE='0'):
                doc, _ = expect(503)
                self.assertEqual(doc['error'], 'evidence_disabled')
            projection_path(self.store.path, 42).unlink()
            doc, _ = expect(200)
            self.assertEqual(doc['meta']['status'], 'partial')
            self.assertEqual(doc['data']['flow']['reason'], 'index_missing')
            doc, _ = expect(503, root.replace('99','123456'))
            self.assertEqual((doc['meta']['status'], doc['error']), ('not_ready', 'evidence_not_ready'))
            self.assertTrue(all(s['reason'] and s['data'] is None for s in doc['data'].values()))
            gate = api.query_light_gate
            count = self.api.query_light_gate
            for _ in range(count):
                self.assertTrue(gate.acquire(blocking=False))
            try:
                expect(401, authorized=False)
                doc, headers = expect(429)
                self.assertEqual((doc['error'], headers['Retry-After']), ('busy', '1'))
            finally:
                for _ in range(count):
                    gate.release()
            admissions = [call for call in light.acquire.call_args_list if 'timeout' in call.kwargs]
            self.assertTrue(admissions and all(call.kwargs == {'timeout': 0} for call in admissions))
