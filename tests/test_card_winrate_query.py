"""Offline contracts for the shared card win-rate query and its two adapters."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from bot import card_winrate, card_winrate_query, qq_card_cache
from bot.service import BotService
from bot.statistics_portal import StatisticsPortal


def example(at=80):
    rows = [dict(deck_type=str(i), wins=10, losses=2, games=12) for i in range(20)]
    return dict(schema=card_winrate.SCHEMA, code=42, card=42, name='样卡', generated_at=at,
                rank_membership_version='saved-roster', sections={'main': {}, 'side': {}},
                sample={'used': 7, 'opening': 3}, matchups={'limit': 20, 'rows': rows})


class CardQueryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = Path(temp.name) / 'data'
        self.data.mkdir()
        self.db = self.data / 'bot.sqlite3'
        sqlite3.connect(self.db).close()
        self.replays = self.data / 'replays'
        self.qq = BotService.__new__(BotService)
        self.qq.store = Mock(path=self.db)
        self.qq.data_dir = self.data
        self.qq.replay_root = self.replays
        self.qq.clock = lambda: 100
        self.qq.write_log = Mock()

    def query(self, code=42, limit=5):
        return card_winrate_query.query(self.db, self.data, self.replays, 100,
                                       code=code, limit=limit)

    def test_cold_api_populates_one_profile_then_qq_fast_path_reads_it(self):
        from bot.store import Store
        store = Store(self.db)
        self.addCleanup(store.close)
        portal = StatisticsPortal(self.db, self.replays, self.qq.clock, 'x' * 43)
        headers = {'Host': '127.0.0.1', 'Cookie': 'qqstats_owner=' + portal._session(200),
                   'X-Query-Internal': '1'}
        path = '/statistics/api/query-card/winrate?code=42&limit=8'
        with patch.object(card_winrate, 'collect', return_value=example()) as compute:
            status, _, body, _ = portal.route(path, headers, '127.0.0.1')
            self.assertEqual(status, 200, body)
            api = json.loads(body)
            self.assertEqual((api.pop('requested_code'), len(api['matchups']['rows'])), (42, 8))
            self.assertEqual(api, card_winrate.shrink(example(), 8))
            reply = self.qq._card_fast_reply({'op': 'card_winrate', 'name': '42'})
            short = card_winrate.shrink(example(), 5)
            self.assertEqual([part['text'] for part in reply.forward_cards],
                             card_winrate.messages(short, footer='数据时间 01-01 08:01'))
            self.assertIn('数据时间 01-01 08:01', reply.forward_cards[0]['text'])
            self.assertEqual(self.query(limit=20), example())
            compute.assert_called_once_with(self.db, self.replays, 100, code=42, limit=20)

    def test_short_archive_only_covers_short_queries(self):
        short = card_winrate.shrink(example(), 5)
        self.assertTrue(qq_card_cache.winrate_put(self.db, 42, short, 100, allow_stale=True))
        self.assertEqual(self.query(limit=3), card_winrate.shrink(short, 3))
        hit, _ = card_winrate_query.cached(self.db, self.data, 100, code=42, limit=12)
        self.assertIsNone(hit)
        with patch.object(card_winrate, 'collect', return_value=example()) as compute:
            self.assertEqual(len(self.query(limit=12)['matchups']['rows']), 12)
            self.assertEqual(self.query(limit=20), example())
            compute.assert_called_once()

    def test_projected_notes_follow_requested_limit(self):
        from bot.card_statistics import matchup_limit_notes
        full = example()
        group = full['matchups']
        group.update(rows=group['rows'][:9], qualified_decks=7, min_games=10, fallback_games=5,
                     notes=matchup_limit_notes(7, 9, 20, 10, 5) + ['其他范围说明'])
        self.assertEqual(card_winrate.shrink(full, 5)['matchups']['notes'], ['其他范围说明'])
        self.assertEqual(card_winrate.shrink(full, 12)['matchups']['notes'],
                         matchup_limit_notes(7, 9, 12, 10, 5) + ['其他范围说明'])

    def test_cold_alias_reuses_canonical_archive(self):
        with patch('bot.card_winrate_query.canonical', return_value=42), \
                patch.object(card_winrate, 'collect', return_value=example()) as compute:
            self.query(code=99)
            self.assertEqual(card_winrate_query.cached(self.db, self.data, 100, code=99, limit=20),
                             (example(), 42))
            self.assertFalse(qq_card_cache.winrate_path(self.db, 99).exists())
            compute.assert_called_once_with(self.db, self.replays, 100, code=42, limit=20)

    def test_late_older_result_preserves_newer_valid_profile(self):
        for built, started in [(90, 95), (70, 75)]:
            full = example(built)
            self.assertTrue(qq_card_cache.winrate_put(self.db, 42, card_winrate.shrink(full, 5),
                                                      started, payload20=full, allow_stale=True))
        self.assertEqual(self.query(limit=20)['generated_at'], 90)

    def test_busy_publisher_preserves_existing_file(self):
        from bot.file_lock import bounded_file_lock
        full = example()
        short = card_winrate.shrink(full, 5)
        self.assertTrue(qq_card_cache.winrate_put(self.db, 42, short, 100, full, allow_stale=True))
        path = qq_card_cache.winrate_path(self.db, 42)
        before = path.read_bytes()
        with bounded_file_lock(path.parent / '.publish.lock'):
            self.assertFalse(qq_card_cache.winrate_put(self.db, 42, short, 100, full, allow_stale=True))
        self.assertEqual(path.read_bytes(), before)

    def test_failed_publication_returns_computed_result_and_qq_logs_it(self):
        with patch.object(card_winrate, 'collect', return_value=example()), \
                patch('bot.qq_card_cache.os.replace', side_effect=OSError('disk full')):
            self.assertEqual(len(self.qq._card_winrate_reply('42').forward_cards), 4)
        self.qq.write_log.assert_called_once()
        path = qq_card_cache.winrate_path(self.db, 42)
        self.assertFalse(path.exists())
        self.assertEqual(list(path.parent.glob('*.tmp')), [])

    def test_bad_input_keeps_qq_and_api_errors(self):
        with self.assertRaisesRegex(ValueError, 'bad_param'):
            self.query(limit=0)
        with patch.object(card_winrate, 'collect', side_effect=KeyError('card_not_found')):
            with self.assertRaisesRegex(KeyError, 'card_not_found'):
                self.query()
        with patch.object(card_winrate, 'resolve_card', side_effect=ValueError('未知卡名')):
            self.assertEqual(self.qq._card_winrate_reply('未知卡名'), '单卡胜率查询失败：未知卡名')
