import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bot import qq_profile_cache
from bot.service import BotService
from bot.share import ShareApp
from bot.store import Store


class DeckShareLockTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.store = Store(self.root / 'bot.sqlite3')
        self.addCleanup(self.store.close)
        self.other = sqlite3.connect(self.store.path)
        self.addCleanup(self.other.close)
        self.now = 1_800_000_000
        self.result = {'person': {'deck_type': '测试卡组'}, 'cards': [],
                       'selected': {'recorded_at': self.now, 'observation_kind': 'confirmed_first_game'}}
        with self.other:
            self.other.execute("INSERT INTO stat_current_top100(player,rank,points) VALUES ('甲',2,10)")
        service = self.service = object.__new__(BotService)
        service.data_dir = self.root
        service.store = self.store
        service.clock = lambda: self.now
        service.replay_root = self.root / 'replays'
        service.link_hours = 5
        service.share = ShareApp(self.store, service.replay_root, service.clock,
                                 public_base_url='https://example.invalid')
        service._deck_cache = {}
        service._top100_deck_candidates = {}
        service._bind_pending = {}
        service.authorized = lambda user: True
        service._top100_deck_hits = lambda keyword: []
        self.log = []
        service.write_log = self.log.append
        (service.replay_root / 'game.yrp').touch()
        replay, _ = self.store.add_replay('sample', '甲', 'game.yrp', ['甲', '乙'], {'甲': 2}, self.now)
        self.replay_id = replay['id']
        service.visible_replays = lambda user, player: [replay]

    def save_profile(self):
        qq_profile_cache.save_build(self.root, '甲', {
            'built_at': self.now, 'result': self.result, 'deck_ids': [self.replay_id, 8]}, b'image')

    def test_locked_rank_command_keeps_image_and_recovers_after_release(self):
        self.save_profile()
        self.other.execute("UPDATE stat_current_top100 SET points=11 WHERE rank=2")
        reply = self.service.handle_text('requester', '前百构筑 2')
        self.assertIn('排名：#2', reply)
        self.assertIn('下载链接暂时生成失败', reply)
        self.assertNotIn('https://', reply)
        self.assertEqual(reply.image_url, 'base64://aW1hZ2U=')
        self.assertFalse(self.store._db.in_transaction)
        self.assertEqual(self.store._db.execute('PRAGMA busy_timeout').fetchone()[0], 30000)
        self.assertEqual(self.log, ['构筑链接生成异常 stage=deck_share_link errors=ShareLinkUnavailable/OperationalError:5'])
        self.other.commit()
        recovered = self.service.handle_text('requester', '前百构筑 2')
        self.assertIn('/build-ydk', recovered)
        self.assertEqual(recovered.image_url, reply.image_url)
        row = self.other.execute('SELECT token FROM share_links').fetchone()
        link = self.store.get_link(row[0])
        self.assertEqual((link['user_id'], link['player']), ('requester', '甲'))
        self.assertEqual((link['replay_ids'], link['deck_replay_ids']), ([self.replay_id], [self.replay_id, 8]))
        self.assertEqual(link['expires_at'] - link['created_at'], 5 * 3600)

    def test_retry_releases_stale_wal_snapshot(self):
        self.store._db.execute('BEGIN')
        self.store._db.execute('SELECT rank FROM stat_current_top100').fetchall()
        with self.other:
            self.other.execute("UPDATE stat_current_top100 SET points=12 WHERE rank=2")
        link = self.service.share.create_link('reader', '甲', [], self.now, deck_replay_ids=[self.replay_id])
        self.assertTrue(link['public'])
        self.assertFalse(self.store._db.in_transaction)
        self.assertEqual(self.other.execute('SELECT count(*) FROM share_links').fetchone()[0], 1)

    def test_atomic_caller_owns_commit_and_rollback(self):
        def write():
            self.store.insert_link('local-fixture', 'reader', '甲', self.now, self.now + 10, [], self.now)
        with self.assertRaises(sqlite3.IntegrityError), self.store.atomic():
            write()
            write()
        self.assertEqual(self.other.execute('SELECT count(*) FROM share_links').fetchone()[0], 0)
        with self.store.atomic():
            write()
            self.assertEqual(self.other.execute('SELECT count(*) FROM share_links').fetchone()[0], 0)
        self.assertEqual(self.other.execute('SELECT count(*) FROM share_links').fetchone()[0], 1)

    def test_fresh_build_saves_image_without_caching_failed_reply(self):
        self.service.index_player_replays = lambda player: None
        with (
            patch('bot.match_history.recover_sessions_from_prefix'),
            patch('bot.statistics_build_detail.query', return_value=self.result),
            patch('bot.statistics_local_cards.wait_for_thumbs'),
            patch('bot.deck_sort.load_card_data', return_value={}),
            patch('bot.deck_image.render_cached', return_value=b'image'),
            patch.object(self.service.share, 'create_link', side_effect=ValueError('private message')),
        ):
            reply = self.service._deck_build_text('requester', '甲')
        self.assertEqual(reply.image_url, 'base64://aW1hZ2U=')
        self.assertIn('下载链接暂时生成失败', reply)
        self.assertFalse(self.service._deck_cache)
        self.assertEqual(qq_profile_cache.load_build(self.root, '甲', self.now)['image'], b'image')
        self.assertNotIn('private message', str(self.log))

    def test_ydk_preserves_side_selection_and_public_visibility(self):
        public = {'public': True, 'url': 'https://example.invalid/s/fixture'}
        line = self.service._deck_ydk_line
        self.assertTrue(line(public, {}).endswith('/build-ydk'))
        self.assertIn('/build-ydk?inferred=1', line(public, {'cards': [1]}))
        self.assertNotIn('?inferred', line(public, {'cards': [1], 'conflict': True}))
        self.assertNotIn('https://', line(dict(public, public=False), {}))
