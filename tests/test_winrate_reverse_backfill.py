import copy
import sqlite3
import unittest
from unittest.mock import patch

from bot import qq_card_cache as cache
from tools import build_card_winrate_all as batch, precompute_qq_card as single


class ArchiveTest(unittest.TestCase):
    def setUp(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.execute('CREATE TABLE stat_card_facts(digest, player, code, partition, drawn, used, '
                   'used_after_draw, appeared, draw_count, initial_count, use_count, appearance_count)')
        rows = [dict(digest=str(i), player='a', build=i, usage_complete=int(i != 2), first_player=i%2,
                     observed_game_no=1+i%2, outcome='win') for i in range(5)]
        # An unobserved usage and an incomplete log must not count as negative.
        db.executemany("INSERT INTO stat_card_facts VALUES(?, 'a', ?, 'main', 0, ?, NULL, 0, 0, ?, 0, 0)",
                       [('0',1,0,0), ('1',1,1,1), ('2',1,0,0), ('3',1,None,None),
                        ('4',1,0,0), ('1',2,1,0)])
        info = dict(canonical_card=1, codes=[1, 2])
        selected, indexed = batch._chunk_facts(db, {1: info}, rows, {i:{1:1} for i in range(4)})
        self.assertEqual(len(selected[1]), 4)
        self.assertEqual(len(indexed[1]), 5)
        opponents = {str(i): [dict(player='b', deck_type='B')] for i in range(5)}
        facts = batch.merge_rows(indexed[1])[1]
        small, long = batch.build_payload(db, None, 1000, 1, info, selected[1], facts,
                                         opponents, [dict(deck_type='B')], {}, 'fixture', 'r')
        self.item = dict(code=1, built_at=1000, version=cache.VERSION, quality_enabled=False,
                         payload=small, payload20=long)

    def test_actual_reverse_seat_and_empty(self):
        p = self.item['payload20']
        self.assertEqual(p['not_used']['base']['games'], 1)
        self.assertEqual(p['opening_not']['base']['games'], 2)
        self.assertEqual(p['sections']['side']['not_used']['base']['games'], 0)
        self.assertTrue(cache._reverse_complete(p))
        self.assertTrue(cache._reverse_complete(self.item['payload']))

    def test_each_projection_and_each_level_is_checked(self):
        for key in ('payload', 'payload20'):
            for case in range(4):
                item = copy.deepcopy(self.item)
                p = item[key]
                if case == 0:
                    del p['not_used']
                elif case == 1:
                    del p['sections']['main']['opening_not']['order']['second']
                elif case == 2:
                    del p['sections']['side']['used']['popular_matchups']['rows'][0]['other']
                else:
                    del p['sections']
                with patch.object(cache, '_load_winrate', return_value=item):
                    self.assertEqual(cache.winrate_archive_status('unused', 1, 1010, 'r'), 'incomplete')
                    self.assertFalse(single._fresh_archive(cache, 'unused', 1, 1010))

    def test_generation_refresh_separate_from_coverage(self):
        with patch.object(cache, '_load_winrate', return_value=self.item), \
                patch('bot.statistics_quality.cache_compatible', return_value=True):
            self.assertEqual(cache.winrate_archive_status('unused', 1, 1001, 'r'), 'complete')
            self.assertEqual(cache.winrate_archive_status('unused', 1, 1001, 'new'), 'rank_refresh')
            self.assertEqual(cache.winrate_archive_status('unused', 1, 99999, 'r'), 'expired_or_incompatible')

    def test_gaps_first_preserve_compatible_archives_with_old_basis(self):
        reasons = ['rank_refresh', 'complete', 'missing', 'incomplete']
        with patch.object(cache, 'winrate_archive_status', side_effect=reasons*2):
            self.assertEqual(batch._plan('unused', [1,2,3,4], 1000, 'r')[0], [3,4,1])
            self.assertEqual(batch._plan('unused', [1,2,3,4], 1000, 'r', stale_basis=True)[0], [3,4])



class FactBudgetTests(unittest.TestCase):
    def test_single_lead_hot_cards_and_alias_estimate(self):
        views = [dict(build='b') for _ in range(4)]
        builds = {'b': {1: 1, 2: 1, 3: 1, 5: 2}}
        aliases = {2: (2, [2, 22]), 22: (2, [2, 22])}
        batches = list(batch._fact_batches([1,2,3,4,5,6], 2, views, builds, aliases, pair_budget=5))
        self.assertEqual(batches, [[1], [2], [3,4], [5,6]])
        self.assertEqual(list(batch._fact_batches([], 20, views, builds, aliases)), [])
        self.assertEqual(list(batch._fact_batches([1,2,3,4], 1, views, builds, aliases)),
                         [[1], [2], [3], [4]])
