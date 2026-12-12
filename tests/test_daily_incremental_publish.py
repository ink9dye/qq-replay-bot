from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bot import statistics_daily_views as daily


class DailyPublishTests(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        guard = patch('bot.precompute_state.foreground_busy', return_value=False)
        self.busy = guard.start()
        self.addCleanup(guard.stop)
        self.logs = []
        self.blocks = [(str(i), [dict(v=i, name='old')], {'p': i}, {'v': i}) for i in range(12)]
        self.builds = {'one': 1}
        self.extra = {'x': 1}
        self.path = self.write(1)

    def write(self, stamp):
        return daily._write(self.root, dict(version=daily.VERSION, source_built_at=stamp),
                            self.builds, self.blocks, log=self.logs.append, extra=self.extra)

    def read(self):
        with closing(sqlite3.connect(self.path)) as db:
            meta = {k: daily._unblob(v) for k, v in db.execute('SELECT * FROM meta')}
            blocks = {d: tuple(daily._unblob(x) for x in row)
                      for d, *row in db.execute('SELECT * FROM days')}
        return meta, blocks

    def test_unchanged_and_old_day_and_shared_units(self):
        with patch.object(daily, '_blob', wraps=daily._blob) as pack:
            self.write(2)
            self.assertEqual(pack.call_count, 1)
        self.blocks[0][1][0]['name'] = 'new'
        self.extra['y'] = 2
        self.builds['b'] = 4
        self.write(3)
        self.assertIn('mode=delta changed=1 removed=0 shared=2', self.logs[-1])
        meta, chunks = self.read()
        self.assertEqual(meta['meta']['source_built_at'], 3)
        self.assertEqual((meta['builds'], meta['extra']), (self.builds, self.extra))
        self.assertEqual(chunks, {d: tuple(v) for d, *v in self.blocks})

    def test_rollover_does_not_retain_removed_day(self):
        self.blocks = self.blocks[1:] + [('12', [], {}, {})]
        self.write(2)
        self.assertIn('changed=1 removed=1 shared=0', self.logs[-1])
        self.assertEqual(set(self.read()[1]), {d[0] for d in self.blocks})

    def test_reject_older_generation_and_preserve_on_foreground(self):
        before = self.read()
        with self.assertRaises(InterruptedError):
            self.write(0)
        self.blocks[1][1][0]['v'] = 17
        self.busy.side_effect = [False, False, True]
        with self.assertRaises(InterruptedError):
            self.write(2)
        self.assertEqual(before, self.read())

    def test_held_reader_and_writer_never_observe_mixed_generation(self):
        before = self.read()
        self.blocks[2][3]['v'] = 32
        for transaction in ('BEGIN', 'BEGIN IMMEDIATE'):
            with closing(sqlite3.connect(self.path)) as db:
                db.execute(transaction)
                stamp = db.execute("SELECT value FROM meta WHERE key='meta'").fetchone()
                with self.assertRaises(sqlite3.OperationalError):
                    self.write(2)
                self.assertEqual(db.execute("SELECT value FROM meta WHERE key='meta'").fetchone(), stamp)
                db.rollback()
            self.assertEqual(before, self.read())
        self.write(2)
        self.assertEqual(self.read()[1]['2'][2]['v'], 32)

    def test_old_format_and_broad_change_use_atomic_copy(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("DELETE FROM meta WHERE key='unit_hashes_v1'")
            db.commit()
        self.write(2)
        self.assertIn('mode=replace', self.logs[-1])
        for _, rows, _, _ in self.blocks:
            rows[0]['name'] = 'revision'
        self.write(3)
        self.assertIn('mode=replace', self.logs[-1])
        self.assertTrue(all(v[0][0]['name'] == 'revision' for v in self.read()[1].values()))
