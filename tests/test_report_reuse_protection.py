import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from bot import eligible_snapshot
from bot.card_statistics import Filters
from bot.statistics_card_report import _selected_rows
from bot.statistics_refresh import QueryRefresh


class ReportProtectionTests(unittest.TestCase):
    def test_light_request_completes_while_report_is_running(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = QueryRefresh(Path(directory) / 'bot.sqlite3')
            entered, release = threading.Event(), threading.Event()
            calls = []
            def heavy():
                calls.append(1)
                entered.set()
                release.wait(3)
                return 200, 'application/json', b'{"heavy":true}', {}
            try:
                cache.get(('card-report', 'a'), heavy, lambda: 1, 60, wait=0)
                self.assertTrue(entered.wait(1))
                cache.get(('card-report', 'a'), heavy, lambda: 1, 60, wait=0)
                result = cache.get(('deck-detail', 'p'),
                                   lambda: (200, 'application/json', b'{"light":true}', {}),
                                   lambda: 1, 60)
                self.assertEqual(result[0], 200)
                self.assertTrue(json.loads(result[2])['light'])
                self.assertEqual(len(calls), 1)
            finally:
                release.set()
                cache.jobs.join()
                cache.light_jobs.join()
            self.assertTrue(cache._path(('card-report', 'a')).is_file())

    def test_status_preserves_freshness_compatibility_flags(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / 'bot.sqlite3'
            eligible_snapshot.publish(database, dict(meta=dict(built_at=10,
                quality_enabled=True, has_card_sets=True), rows=[], opponents={}, card_sets={}))
            state = eligible_snapshot.status(database)
            self.assertTrue(state['quality_enabled'])
            self.assertTrue(state['has_card_sets'])

    def test_both_no60_filters_use_same_basis_and_opponent_map(self):
        rows = [dict(digest=str(i), player='a', build=str(i), deck_type=deck,
                     series=[], first_player=1, recorded_at=1)
                for i, deck in enumerate(('60测试', '测试', '测试'))]
        opponents = {str(i): [dict(digest=str(i), player='b', deck_type=deck, series=[])]
                     for i, deck in enumerate(('测试', '60测试', '测试'))}
        basis = dict(views=rows, opponents=opponents)
        with patch('bot.statistics_card_report.series_reference', return_value={}), patch(
                'bot.eligible_snapshot.report_basis', return_value=basis), patch(
                'bot.statistics_card_report._report_opponents', return_value=opponents):
            for own, other, expected in [(False, False, 3), (True, False, 2),
                                         (False, True, 2), (True, True, 1)]:
                result, selected, _ = _selected_rows(None, '.', 2,
                    Filters(deck_no60=own, opponent_no60=other))
                self.assertIs(result, basis)
                self.assertEqual(len(selected), expected)


if __name__ == '__main__':
    unittest.main()
