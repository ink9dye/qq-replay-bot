"""Read-only evidence fixtures use real compressed artifacts and published membership metadata."""
from contextlib import ExitStack, closing
import copy
import gzip
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from bot import card_winrate_query as query, eligible_snapshot, qq_card_cache
from bot.query_evidence import to_envelope, validate_envelope


def fixture(at=900):
    base = {'wins': 0, 'losses': 0, 'draws': 0, 'rate': None}
    payload = dict(card=42, code=42, schema=4, generated_at=at, rank_membership_version='A',
                   matchups={'base': base, 'limit': 20, 'rows': []},
                   sections={'main': {}, 'side': {}})
    return dict(version=1, code=42, built_at=at, quality_enabled=False,
                payload=query.card_winrate.shrink(payload, 5), payload20=payload)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = Path(temp.name) / 'data'
        self.data.mkdir()
        self.db = self.data / 'bot.sqlite3'
        sqlite3.connect(self.db).close()
        self.path = qq_card_cache.winrate_path(self.db, 42)
        self.path.parent.mkdir(parents=True)
        (self.data / 'cache/cards.json').write_text(json.dumps({'42': {'id': 42, 'cn_name': '样卡'}}))
        aliases = {'version': 1, 'groups': [{'canonical': 42, 'codes': [42, 99]}]}
        (self.data / 'card-equivalence.json').write_text(json.dumps(aliases))
        ref = eligible_snapshot.path(self.db, eligible_snapshot.RANK200_FILE_NAME)
        with closing(sqlite3.connect(ref)) as db, db:
            db.execute('CREATE TABLE blobs(name TEXT PRIMARY KEY,payload)')
            meta = dict(built_at=980, version=eligible_snapshot.VERSION, scope=['200', '200'],
                        quality_enabled=False, rank_membership_version='A')
            db.execute('INSERT INTO blobs VALUES (?,?)', ('meta', json.dumps(meta)))
        self.guards = ExitStack()
        self.addCleanup(self.guards.close)
        self.calls = [self.guards.enter_context(patch(name, side_effect=AssertionError(name)))
                      for name in ('bot.card_winrate.collect', 'bot.card_winrate._compute',
                                   'bot.qq_card_cache.winrate_put', 'bot.qq_card_cache._atomic_gzip',
                                   'bot.card_winrate_query.query', 'bot.web_perf_metrics.acquire_query_lock',
                                   'bot.eligible_snapshot.publish')]
        self.calls.append(self.guards.enter_context(patch('bot.file_lock.bounded_file_lock',
                                                         side_effect=AssertionError('publish lock'))))

    def tearDown(self):
        for call in self.calls:
            call.assert_not_called()

    def save(self, item):
        with gzip.open(self.path, 'wt', encoding='utf-8') as f:
            json.dump(item, f)

    def read(self, code=42, **options):
        result = query.evidence(self.db, self.data, 1000, code=code, **options)
        envelope = to_envelope(result)
        self.assertTrue(validate_envelope(envelope), envelope)
        self.assertEqual(result.http_status, 200 if envelope['ok'] else 503)
        return envelope

    def test_fresh_alias_zero_and_unknown_metadata(self):
        self.save(fixture())
        e = self.read(99, allow_stale=False)
        self.assertTrue(e['ok'])
        self.assertEqual(e['data']['matchups']['base']['wins'], 0)
        p = e['meta']['provenance']
        self.assertEqual(p['card'], {'requested_code': 99, 'canonical_code': 42})
        self.assertEqual((p['artifact']['built_at'], p['artifact']['as_of']), (900, 900))
        self.assertIs(p['artifact']['stale'], False)
        self.assertIsNone(p['artifact']['saved_at'])
        self.assertEqual(p['metrics'][0]['denominator'], 'wins+losses+draws')
        for name in ('missing_count', 'excluded_count', 'recorded_at'):
            self.assertIsNone(p['metrics'][0][name])
        data, _ = query.cached(self.db, self.data, 1000, code=42)
        self.assertEqual(data, e['data'])

    def test_eligible_old_and_missing_reference(self):
        a = fixture()
        for name in ('payload', 'payload20'):
            a[name]['rank_membership_version'] = 'older'
        self.save(a)
        self.assertIs(self.read()['meta']['provenance']['artifact']['stale'], True)
        self.assertEqual(self.read(allow_stale=False)['reason'], 'stale_not_allowed')
        eligible_snapshot.path(self.db, eligible_snapshot.RANK200_FILE_NAME).unlink()
        self.assertIsNone(self.read()['meta']['provenance']['artifact']['stale'])
        self.assertEqual(self.read(allow_stale=False)['reason'], 'membership_incompatible')

    def test_missing_unresolved_and_truncated(self):
        self.assertEqual(self.read()['reason'], 'archive_missing')
        self.assertEqual(self.read(1234)['reason'], 'card_unresolved')
        a = fixture()
        del a['payload20']
        self.save(a)
        self.assertTrue(self.read(limit=5)['ok'])
        self.assertEqual(self.read(limit=20)['reason'], 'limit_exceeded_short_archive')
        self.path.write_bytes(b'incomplete')
        self.assertEqual(self.read()['reason'], 'format_incompatible')

    def test_incompatibilities_and_expiry(self):
        for key, bad, reason in [('quality_enabled', True, 'quality_incompatible'),
                                 ('built_at', '900', 'format_incompatible'),
                                 ('rank_membership_version', 'wrong', 'membership_incompatible')]:
            a = fixture()
            a[key] = bad
            self.save(a)
            self.assertEqual(self.read()['reason'], reason)
        a = fixture()
        del a['quality_enabled']
        self.save(a)
        rejected = self.read()
        self.assertIsNone(rejected['meta']['provenance']['artifact']['quality_enabled'])
        self.save(fixture())
        result = query.evidence(self.db, self.data, 1000 + qq_card_cache.WINRATE_MAX_AGE, code=42)
        self.assertEqual(result.reason, 'stale_not_allowed')

    def test_schema_positive_and_negative(self):
        missing = self.read()
        self.save(fixture())
        ready = self.read()
        invalid = copy.deepcopy(missing)
        invalid['reason'] = 'other'
        invalid_ready = copy.deepcopy(ready)
        invalid_ready['meta']['provenance']['artifact']['stale'] = 0
        cases = [(ready, True), (missing, True), ({'ok': False, 'error': 'bad_param'}, True),
                 (invalid, False), (invalid_ready, False), (dict(ready, data=None), False)]
        for value, expected in cases:
            self.assertEqual(validate_envelope(value), expected)
        if interpreter := os.environ.get('EVIDENCE_SCHEMA_PYTHON'):
            code = ('import json,sys; from jsonschema import Draft202012Validator as V; '
                    's,examples=json.load(sys.stdin); V.check_schema(s); '
                    'assert all(V(s).is_valid(v)==expected for v,expected in examples)')
            schema = Path(__file__).resolve().parents[1] / 'docs/topics/query-evidence.schema.json'
            subprocess.run([interpreter, '-c', code], input=json.dumps([json.loads(schema.read_text()), cases]),
                           text=True, check=True)

    def test_explicit_wrong_statistical_scope_is_never_relabeled(self):
        item = fixture()
        item['payload']['matchups']['population'] = 'self_top100_opponent_all'
        self.save(item)
        self.assertEqual(self.read(limit=5)['reason'], 'membership_incompatible')
        item['payload']['matchups'].pop('population')
        item['payload']['sections'].pop('side')
        self.save(item)
        self.assertEqual(self.read(limit=5)['reason'], 'format_incompatible')
