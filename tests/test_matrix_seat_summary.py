import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from bot.statistics_matrix import filter_result, filter_snapshot, matrix_win_rate
from bot.statistics_matrix_cell import publish_cell_basis, _key


class MatrixSummaryTests(unittest.TestCase):
    def test_paired_digests_unknown_draws_and_fallback(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'matrix.json'
            samples = [dict(digest=d, player=str(i), deck_type='A', first_player=seat,
                            outcome=outcome, recorded_at=10+i)
                       for i, (d, seat, outcome) in enumerate([
                           ('shared', 1, 'win'), ('shared', 1, 'loss'), ('draw', 0, 'draw'),
                           ('unk', 0, None), ('unset', None, 'win')])]
            cell = dict(row='A', column='A',
                        first=matrix_win_rate(samples[:2]), second=matrix_win_rate(samples[2:4]))
            matrix = dict(cells=[cell], deck_usage=[], rank_scope={}, generated_at=1,
                          classification_revision=1, filters={'internal_only': False}, small_games=4)
            full = dict(matrix, cells=[dict(cell, samples=samples)])
            path.write_text(json.dumps(matrix))
            publish_cell_basis(path, matrix, {('A', 'A'): samples}, 2)
            read = ZipFile.read
            reads = []
            def traced(z, name):
                reads.append(name)
                return read(z, name)
            with patch.object(ZipFile, 'read', traced):
                for seat in (True, False):
                    self.assertEqual(filter_snapshot(path, matrix, [], [], seat, False),
                                     filter_result(full, [], [], seat, False))
                self.assertEqual(reads, ['meta.json'] * 2)
            for params in [(['A'], [], True, True), ([], [], False, False, 13, 17)]:
                self.assertEqual(filter_snapshot(path, matrix, *params), filter_result(full, *params))
            with ZipFile(path.with_suffix('.cells.zip'), 'w') as z:
                z.writestr('meta.json', json.dumps(dict(version=1, stamp=path.stat().st_mtime_ns,
                                                        rank_scope={}, generated_at=1)))
                z.writestr(_key('A', 'A'), json.dumps(samples))
            self.assertEqual(filter_snapshot(path, matrix, [], [], True, False),
                             filter_result(full, [], [], True, False))
            self.assertIsNone(filter_snapshot(path, dict(matrix, generated_at=2), [], [], True, False))
