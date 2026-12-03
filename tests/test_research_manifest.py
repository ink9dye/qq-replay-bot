"""Offline acceptance through the publisher, committed reader and batch entry points."""
import copy
import gzip
import hashlib
import importlib.util
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock, patch

from bot import research_manifest as rm
from bot.query_evidence import validate_envelope_11
from tools import publish_research_manifest as cli

ROOT = Path(__file__).resolve().parents[1]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return path


class ManifestTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT / '.tmp')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / 'data'
        self.data.mkdir()
        self.index = self.data / 'bot.sqlite3'
        with closing(sqlite3.connect(self.index)) as db:
            db.execute('CREATE TABLE replays(id INTEGER PRIMARY KEY, digest TEXT, rel_path TEXT, recorded_at REAL)')
        self.pub = rm.ResearchManifest(self.root, min_free_bytes=0, clock=lambda: 100)
        self.reader = rm.ManifestReader(self.pub.path)

    def replay(self, i=1, raw=b'replay'):
        path = put(self.data / 'replays' / f'duel-{i}.yrp', raw)
        with closing(sqlite3.connect(self.index)) as db, db:
            db.execute('INSERT INTO replays VALUES (?,?,?,?)', (i, f'business-{i}', path.name, 30+i))
        return path

    def run_scan(self, **kwargs):
        return self.pub.scan(**(dict(budget_items=100, budget_seconds=30) | kwargs))

    def manifest(self):
        return self.reader.get_env_manifest()['data']['manifest']['data']

    def artifacts(self):
        return self.reader.get_objects(limit=500)['artifacts']

    def test_bounded_resume_watermark_and_repeat(self):
        for i in range(4):
            self.replay(i+1)
        watermarks = []
        for _ in range(30):
            result = self.run_scan(budget_items=2)
            self.assertLessEqual(result['processed'], 2)
            cov = self.manifest()['coverage']
            if cov['coverage_complete']:
                break
            watermarks.append(cov['coverage_watermark'])
            self.pub = rm.ResearchManifest(self.root, min_free_bytes=0)
        else:
            self.fail('baseline did not finish')
        self.assertGreater(len(watermarks), 1)
        self.assertEqual(sorted(set(watermarks)), watermarks)
        head = self.manifest()['head_seq']
        self.assertEqual(head, 4)
        self.assertEqual(self.run_scan()['changes'], 0)
        self.assertEqual(self.manifest()['head_seq'], head)

    def test_time_budget_commits_only_finished_keys(self):
        for i in (1, 2):
            self.replay(i)
        # Spend the allowance between two completed candidates.
        counter = iter(range(1000))
        self.pub.monotonic = lambda: next(counter) / 10
        result = self.run_scan(budget_seconds=1.05)
        self.assertGreater(result['processed'], 0)
        self.assertLess(result['processed'], 16)
        self.assertFalse(self.manifest()['coverage']['coverage_complete'])
        self.pub.monotonic = rm.time.monotonic
        self.run_scan()
        self.assertTrue(self.manifest()['coverage']['coverage_complete'])
        self.assertEqual(self.manifest()['categories']['replay_corpus'], 2)

    def test_late_sidecars_same_second_and_cursor_pages(self):
        raw = self.replay()
        self.run_scan()
        first = self.manifest()
        for suffix in ('.analysis.json', '.evidence.json'):
            put(Path(str(raw)+suffix), b'{}')
        self.assertEqual(self.run_scan()['changes'], 2)
        head = self.manifest()['head_seq']
        page = self.reader.get_changes(first['head_seq'], 1)
        self.assertTrue(page['has_more'])
        page2 = self.reader.get_changes(page['next_cursor'], 1, generation=page['generation'])
        self.assertEqual([page['next_cursor'], page2['next_cursor']], [head-1, head])
        self.assertFalse(page2['has_more'])
        self.assertEqual({p['changes'][0]['artifact']['source_kind'] for p in (page, page2)},
                         {'analysis_sidecar', 'evidence_sidecar'})
        self.assertEqual(self.reader.get_changes(1, generation=first['generation'])['changes'], [])
        self.assertEqual(self.run_scan()['changes'], 0)

    def test_replacement_delete_index_removal_and_pinned_baseline(self):
        self.replay()
        small = put(self.data/'cache/cards.json', b'old')
        self.run_scan()
        old = self.manifest()
        first = self.reader.get_objects(limit=1, generation=old['generation'])
        self.assertIsNotNone(first['next_key'])
        put(small, b'new')
        with closing(sqlite3.connect(self.index)) as db, db:
            db.execute('DELETE FROM replays')
        self.assertEqual(self.run_scan()['changes'], 2)
        changes = self.reader.get_changes(old['head_seq'])['changes']
        self.assertEqual([c['op'] for c in changes], ['delete', 'upsert'])
        pinned = self.reader.get_objects(first['next_key'], generation=old['generation'])
        self.assertEqual(pinned['artifacts'][0]['sha256'], digest(b'old'))
        self.assertEqual(self.artifacts()[0]['sha256'], digest(b'new'))
        small.unlink()
        self.assertEqual(self.run_scan()['changes'], 1)
        self.assertEqual(self.artifacts(), [])

    def test_rollback_and_readonly_sqlite(self):
        path = put(self.data/'cache/cards.json', b'1')
        self.run_scan()
        old = self.reader.get_env_manifest()
        put(path, b'2')
        with closing(rm.readonly(self.pub.path)) as ro:
            with self.assertRaisesRegex(sqlite3.OperationalError, 'readonly'):
                ro.execute('DELETE FROM objects')
        missing = self.root/'missing.db'
        with self.assertRaises(sqlite3.OperationalError):
            rm.ManifestReader(missing).get_env_manifest()
        self.assertFalse(missing.exists())

        def during_publish():
            self.assertEqual(old, self.reader.get_env_manifest())
            self.assertEqual(self.reader.get_changes()['head_seq'], 1)
            self.assertEqual(self.artifacts()[0]['sha256'], digest(b'1'))
            raise RuntimeError('interrupted')

        with self.assertRaisesRegex(RuntimeError, 'interrupted'):
            self.run_scan(before_commit=during_publish)
        self.assertEqual(old, self.reader.get_env_manifest())
        self.assertEqual(self.run_scan()['changes'], 1)
        self.assertEqual(self.reader.get_changes(1)['changes'][0]['seq'], 2)

    def test_resource_disk_guards_and_no_bulk_copy(self):
        raw = self.replay(raw=b'raw replay sentinel'*1000)
        backup = put(self.data/'backup/bot-2026-12-02.sqlite3.gz', gzip.compress(self.index.read_bytes()))
        self.pub.retain = 65536
        self.run_scan(budget_items=3)
        old = self.reader.get_env_manifest()
        with closing(rm.readonly(self.pub.path)) as db:
            before = tuple(db.execute('SELECT * FROM checkpoints').fetchone())
        for guard, free in [(lambda: 'io_psi', lambda p: 1000), (lambda: '', lambda p: 9)]:
            self.pub.guard, self.pub.free, self.pub.reserve = guard, free, 10
            with patch.object(rm, '_measure', side_effect=AssertionError('hashed while deferred')):
                self.assertEqual(self.run_scan()['status'], 'deferred')
            self.assertEqual(old, self.reader.get_env_manifest())
            with closing(rm.readonly(self.pub.path)) as db:
                self.assertEqual(before, tuple(db.execute('SELECT * FROM checkpoints').fetchone()))
        self.pub.free, self.pub.guard = lambda p: 1000, lambda: ''
        with patch.object(rm.shutil, 'copyfile', side_effect=AssertionError('bulk copy')):
            self.run_scan()
        for path in (raw, backup):
            found = self.reader.locate(digest(path.read_bytes()))
            self.assertEqual(found['paths'], [str(path)])
            self.assertIsNone(found['retained'])
        catalog_files = {self.pub.path.name + suffix for suffix in ('', '-shm', '-wal')}
        self.assertLessEqual({p.name for p in self.pub.path.parent.iterdir()}, catalog_files)

    def test_daily_backup_completion_and_independent_watermarks(self):
        self.replay()
        folder = self.data / 'backup'
        valid = gzip.compress(self.index.read_bytes())
        for name, raw in [('bot-2026-12-01.sqlite3.gz', valid), ('bot-2026-12-02.sqlite3.gz', valid[:-4]),
                          ('bot-2026-12-03.sqlite3.gz.tmp', valid), ('bot-2026-12-04.sqlite3.gz', b''),
                          ('bot-2026-12-05.sqlite3.gz', gzip.compress(b'wrong')),
                          ('bot-2026-02-30.sqlite3.gz', valid), ('bot.sqlite3', self.index.read_bytes())]:
            put(folder/name, raw)
        self.run_scan()
        m = self.manifest()
        self.assertEqual((m['latest_backup_at'], m['replay_watermark']), ('2026-12-01', 31))
        self.assertEqual(m['categories']['daily_backup'], 1)
        (folder/'bot-2026-12-01.sqlite3.gz').unlink()
        self.run_scan()
        self.assertIsNone(self.manifest()['latest_backup_at'])
        self.assertEqual(self.manifest()['replay_watermark'], 31)

    def test_code_hashes_and_explicit_environment_roles(self):
        put(self.root/'bot/example.py', b'x'*(rm.CHUNK-1)+b'\r\n')
        put(self.root/'retention_policy.py', b'')
        self.pub.register_version('deployed-1')
        obj = self.artifacts()[0]
        self.assertEqual(obj['lf_sha256'], digest(b'x'*(rm.CHUNK-1)+b'\n'))
        self.assertNotEqual(obj['sha256'], obj['lf_sha256'])
        self.assertEqual(self.pub.register_version('deployed-1')['changes'], 0)
        prod = self.root/'ygopro'
        version = digest(b'captured target')
        target = self.data/'replay-compat/environments'/('target-'+version)
        for base in (target, prod):
            for name in ('cards.cdb', 'expansions/cards.cdb', 'script/y.lua', 'script/a.lua'):
                put(base/name, name.encode())
        put(self.root/'runtime/ocgcore.so', b'engine')
        put(target/'ocgcore.so', b'other')
        self.run_scan()
        self.assertEqual(self.manifest()['categories']['game_env'], 0)
        with self.assertRaises(ValueError):
            self.pub.register_version('v1', environment=True, env_dir=target)
        self.pub.register_version('v1', environment=True)
        objects = [o for o in self.artifacts() if o['env_role']=='production']
        body = b''.join((json.dumps([o['logical_key'].removeprefix('game_env/production/'), o['sha256']],
                                   separators=(',', ':'))+'\n').encode() for o in objects)
        self.assertEqual({o['env_fingerprint'] for o in objects}, {digest(body)})
        self.assertEqual(len(objects), 5)
        self.assertEqual(self.pub.register_version('v1', environment=True)['changes'], 0)
        with self.assertRaisesRegex(ValueError, 'capture manifest'):
            self.pub.register_version(version, environment=True, env_dir=target, env_role='compat_target')
        capture = dict(version=version, engine=digest(b'other'), scripts={p.name:digest(p.read_bytes())
                       for p in (target/'script').glob('*.lua')},
                       databases={p.relative_to(target).as_posix():digest(p.read_bytes())
                                  for p in target.rglob('*.cdb')})
        put(target/'manifest.json', json.dumps(capture).encode())
        self.pub.register_version(version, environment=True, env_dir=target, env_role='compat_target')
        self.assertEqual(len({o['env_fingerprint'] for o in self.artifacts() if o['env_role']}), 2)
        (prod/'cards.cdb').unlink()
        before = self.reader.get_env_manifest()
        with self.assertRaises(ValueError):
            self.pub.register_version('v2', environment=True)
        self.assertEqual(before, self.reader.get_env_manifest())

    def test_compat_requires_native_proof_and_matching_bytes(self):
        raw = self.replay()
        sha = digest(raw.read_bytes())
        cache = self.data/'replay-compat'
        repaired = put(cache/'copies'/(sha+'.yrp'), b'copy')
        self.run_scan()
        self.assertEqual(len(self.artifacts()), 1)
        record = dict(status='repaired', digest=sha, acceptance='native_playback', dependencies={'cards':{}},
                      target_version='a'*64, engine='e'*64, tool='verified-v1', copy_sha256=digest(b'copy'),
                      verification=dict(playback='completed', responses_consumed=2, responses_total=1,
                                        semantic_sha256='1'*64, trace_sha256='2'*64))
        path = cache/'results'/(sha+'.json')
        put(path, json.dumps(record).encode())
        self.assertEqual(self.run_scan()['changes'], 0)
        record['verification']['responses_total'] = 2
        put(path, json.dumps(record).encode())
        self.assertEqual(self.run_scan()['changes'], 1)
        obj = next(o for o in self.artifacts() if o['source_kind']=='repaired_copy')
        self.assertEqual((obj['replay_class'],obj['replay_digest'],obj['sha256']),
                         ('compat_repaired','business-1',digest(b'copy')))
        put(repaired, b'replaced')
        self.assertEqual(self.run_scan()['changes'], 1)
        self.assertEqual(len(self.artifacts()), 1)

    def test_source_admission_and_mutable_byte_cap(self):
        put(self.data/'unknown.json', b'unknown')
        a = put(self.data/'cache/cards.json', b'abc')
        put(self.data/'statistics-rank-cache.json', b'1234')
        self.pub.retain = 5
        self.run_scan()
        with self.assertRaisesRegex(ValueError, 'source kind'):
            self.pub._inspect('stats_artifacts/unknown', rm.Source(a, 'unknown'), None, lambda: None)
        self.assertEqual(len(self.artifacts()), 2)
        self.assertIsNone(self.reader.locate(digest(b'abc'))['retained'])
        self.assertEqual(self.reader.locate(digest(b'1234'))['retained'], b'1234')
        put(a, b'longer than the cap')
        self.run_scan()
        self.pub.retain = 0
        self.run_scan()
        with closing(rm.readonly(self.pub.path)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM retained').fetchone()[0], 0)

    def test_historical_mutable_bytes_and_cli_registration(self):
        a = put(self.root/'bot/mod.py', b'a')
        put(self.root/'retention_policy.py', b'')
        args = ['register-code', '--root', str(self.root), '--version', 'deployed',
                '--max-retained-mutable-bytes', '2', '--min-free-bytes', '0', '--max-load', '100000']
        for content in (b'a', b'b'):
            put(a, content)
            with redirect_stdout(io.StringIO()) as log:
                self.assertEqual(cli.main(args), 0)
                self.assertEqual(json.loads(log.getvalue())['status'], 'published')
        self.assertEqual(self.reader.locate(digest(b'a')), dict(paths=[], retained=b'a'))
        put(a, b'c')
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(args), 0)
        self.assertEqual(self.reader.locate(digest(b'a')), dict(paths=[], retained=None))
        self.assertEqual(self.reader.locate(digest(b'b'))['retained'], b'b')

    def test_foreign_database_rejected_and_midpage_deferral(self):
        before = self.index.read_bytes()
        for path in (self.index, put(self.root/'foreign.sqlite3', before)):
            foreign = rm.ResearchManifest(self.root, catalog=path, min_free_bytes=0)
            with self.assertRaises(ValueError):
                foreign.scan()
            self.assertEqual(before, path.read_bytes())
        for i in range(1, 5):
            self.replay(i)
        self.run_scan(budget_items=2)
        old = self.reader.get_env_manifest()
        with closing(rm.readonly(self.pub.path)) as db:
            checkpoint = tuple(db.execute('SELECT * FROM checkpoints').fetchone())
        original = self.pub._apply
        def trip_after_update(*args):
            changed = original(*args)
            if changed:
                self.pub.guard = lambda: 'foreground'
            return changed
        with patch.object(self.pub, '_apply', side_effect=trip_after_update):
            self.assertEqual(self.run_scan()['reason'], 'foreground')
        self.assertEqual(old, self.reader.get_env_manifest())
        with closing(rm.readonly(self.pub.path)) as db:
            self.assertEqual(checkpoint, tuple(db.execute('SELECT * FROM checkpoints').fetchone()))
        self.pub.guard = lambda: ''
        self.assertEqual(self.run_scan()['changes'], 4)
        self.assertTrue(self.manifest()['coverage']['coverage_complete'])

    def test_schema_positive_and_negative(self):
        self.replay()
        self.run_scan()
        good = self.reader.get_env_manifest()
        self.assertTrue(validate_envelope_11(good))
        for mutate in (lambda d: d.pop('coverage'), lambda d: d.update(head_seq=True),
                       lambda d: d['artifacts'][0].update(sha256='abcd'),
                       lambda d: d['artifacts'][0].update(source_kind='uploaded'),
                       lambda d: d['artifacts'][0].update(lf_sha256='a'*64),
                       lambda d: d['categories'].pop('daily_backup')):
            bad = copy.deepcopy(good)
            mutate(bad['data']['manifest']['data'])
            self.assertFalse(validate_envelope_11(bad))

    def test_cli_and_bounded_preview(self):
        for i in range(36):
            self.replay(i+1)
        with redirect_stdout(io.StringIO()) as log:
            rc = cli.main(['scan', '--root', str(self.root), '--budget-items', '200', '--max-load', '100000',
                           '--min-free-bytes', '0', '--budget-seconds', '60'])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(log.getvalue())['changes'], 36)
        m = self.manifest()
        self.assertEqual(len(m['artifacts']), 32)
        rest = self.reader.get_objects(m['next_key'], generation=m['generation'])
        self.assertEqual(len(rest['artifacts']), 4)
        self.assertIsNone(rest['next_key'])

    def test_batch_hook_budget_guards_lock_and_failure_isolation(self):
        from contextlib import ExitStack, nullcontext
        deps = {}
        for name, exports in {
            'fcntl': ('flock', 'LOCK_EX', 'LOCK_NB'),
            'bot.query_precompute': ('MISS', 'cache_path', 'cleanup', 'collect_build', 'latest_replay_at',
                                     'read_build', 'write_precomputed'),
            'bot.statistics_portal': ('open_readonly',),
            'bot.statistics_quality': ('enable',),
            'bot.web_perf_metrics': ('measure', 'request_metrics'),
        }.items():
            mod = ModuleType(name)
            for attr in exports:
                setattr(mod, attr, Mock())
            deps[name] = mod
        locks = []
        deps['fcntl'].LOCK_EX, deps['fcntl'].LOCK_NB = 1, 2
        deps['fcntl'].flock = lambda file, mode: locks.append(file)
        deps['bot.statistics_portal'].open_readonly = lambda path, timeout: sqlite3.connect(path)
        deps['bot.query_precompute'].cache_path.return_value = self.root/'no_cache'
        metrics = deps['bot.web_perf_metrics']
        metrics.measure.side_effect = lambda *_: nullcontext()
        metrics.request_metrics.side_effect = lambda *_: nullcontext({})
        spec = importlib.util.spec_from_file_location('wp3_precompute', ROOT/'tools/precompute_query_cache.py')
        batch = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, deps):
            spec.loader.exec_module(batch)
        log = self.data/'batch.log'
        with patch.object(rm.ResearchManifest, 'scan') as scan, patch.object(batch, '_guards_tripped', return_value='') as guard:
            for opts in ({}, {'enabled':False}, {'enabled':True, 'budget_items':0}, {'enabled':True, 'budget_seconds':0}):
                batch._register_research({'research_manifest':opts}, self.data, self.data/'replays', 1, log)
            guard.return_value = 'busy'
            opts = {'enabled':True, 'budget_items':3, 'budget_seconds':12}
            batch._register_research({'research_manifest':opts}, self.data, self.data/'replays', 20, log)
            scan.assert_not_called()
            guard.return_value = ''
            scan.return_value = {'changes':0}
            with redirect_stdout(io.StringIO()):
                batch._register_research({'research_manifest':opts}, self.data, self.data/'replays', 2, log)
            scan.assert_called_once_with(budget_items=3, budget_seconds=2)
        cfg = put(self.root/'config.json', json.dumps({'research_manifest':opts, 'data_dir':str(self.data)}).encode())
        with closing(sqlite3.connect(self.index)) as db, db:
            db.execute('CREATE TABLE subscriptions(player TEXT)')
            db.execute("INSERT INTO subscriptions VALUES ('fixture')")
        def fail_scan(**budget):
            self.assertEqual(len(locks), 2)
            self.assertTrue(all(not f.closed for f in locks))
            self.assertEqual(Path(locks[0].name), self.data/'cache/batch.lock')
            raise RuntimeError('injected')
        with ExitStack() as stack:
            for attr in ('SIGALRM', 'ITIMER_REAL', 'signal', 'setitimer'):
                stack.enter_context(patch.object(batch.signal, attr, Mock(), create=True))
            stack.enter_context(patch.object(os, 'nice', Mock(), create=True))
            stack.enter_context(patch.object(batch, '_guards_tripped', return_value=''))
            stack.enter_context(patch.object(sys, 'argv', ['precompute', '--config', str(cfg)]))
            call = stack.enter_context(patch.object(rm.ResearchManifest, 'scan', side_effect=fail_scan))
            messages = stack.enter_context(redirect_stdout(io.StringIO()))
            self.assertEqual(batch.main(), 0)
            call.assert_called_once()
            self.assertIn('research_manifest_failed RuntimeError', messages.getvalue())
        self.assertTrue(all(f.closed for f in locks))


if __name__ == '__main__':
    unittest.main()
