import asyncio
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from bot import card_usage_pie, help as help_text
from bot.commands import parse_command
from bot.service import BotService


def payload(code, *, used=2, total=4, current=3, side=False):
    records = [dict(main=0 if side else (1 if i < used else 0),
                    side=(1 if i < used else 0) if side else 0) for i in range(current)]
    return dict(code=code, name='测试卡%d' % code, current=current, records=records,
                main_total=0 if side else total, side_total=total if side else 0)


class HotCardFormatTests(unittest.TestCase):
    def test_three_commands_and_help_are_connected(self):
        self.assertEqual(parse_command('前百热卡'), dict(op='top100_hot_cards', mode='main', keyword=''))
        self.assertEqual(parse_command('前百热卡 SIDE'), dict(op='top100_hot_cards', mode='side', keyword=''))
        self.assertEqual(parse_command('前百热卡 龙'), dict(op='top100_hot_cards', mode='main', keyword='龙'))
        self.assertEqual(parse_command('前百热卡 ' + '卡' * 101)['op'], 'error')
        self.assertIn('前百热卡', help_text.HELP)
        self.assertIn('前百热卡 side', help_text.detail('前百'))

    def test_rate_precedes_average_and_result_keeps_usage_structure(self):
        rows = [payload(1, used=2, total=4), payload(2, used=2, total=5), payload(3, used=1, total=3)]
        with patch('bot.card_usage_pie.collect_many', return_value=iter(rows)):
            ranked = card_usage_pie.collect_hot_cards('db', 'data', 1)
        self.assertEqual([row['code'] for row in ranked], [2, 1, 3])
        self.assertIs(ranked[0], rows[1])

    def test_fifty_limit_and_stable_ties_use_unrounded_values(self):
        rows = [payload(code) for code in range(60, 0, -1)]
        with patch('bot.card_usage_pie.collect_many', return_value=iter(rows)):
            ranked = card_usage_pie.collect_hot_cards('db', 'data', 1)
        self.assertEqual([row['code'] for row in ranked], list(range(1, 51)))

    def test_side_ranking_excludes_cards_without_observed_gain(self):
        rows = [payload(1), payload(2, side=True)]
        with patch('bot.card_usage_pie.collect_many', return_value=iter(rows)):
            ranked = card_usage_pie.collect_hot_cards('db', 'data', 1, mode='side')
        self.assertEqual([row['code'] for row in ranked], [2])

    def test_five_nodes_have_continuous_ranks_and_notes_only_at_ends(self):
        pages = card_usage_pie.hot_card_messages([payload(code) for code in range(1, 51)])
        self.assertEqual(len(pages), 5)
        for index, page in enumerate(pages):
            lines = page.splitlines()
            self.assertEqual(lines[0], '前百 · 热卡')
            self.assertTrue(lines[2].startswith(str(index * 10 + 1) + '. '))
            self.assertLessEqual(len(lines), 15)
            self.assertNotIn('\u3000', page)
            self.assertIn('｜66.7% · 平均2.00张', page)
        self.assertIn('有档案3人', pages[0])
        self.assertIn('投入率=携带人数÷3人', pages[0])
        self.assertNotIn('注：', pages[1])
        self.assertIn('前百热卡 side', pages[-1])

    def test_single_side_node_fits_fifteen_lines_and_points_back_to_main(self):
        pages = card_usage_pie.hot_card_messages([payload(code, side=True) for code in range(10)], mode='side')
        self.assertEqual(len(pages), 1)
        self.assertEqual(len(pages[0].splitlines()), 15)
        self.assertIn('净换入，多局取最大值', pages[0])
        self.assertIn('发「前百热卡」看主卡', pages[0])
        self.assertNotIn('发「前百热卡 side」看备牌', pages[0])

    def test_small_deck_still_has_ranking_and_one_warning(self):
        pages = card_usage_pie.hot_card_messages([payload(1, used=1, total=2, current=2)], deck='龙A')
        self.assertEqual(pages[0].splitlines()[0], '龙A · 热卡')
        self.assertIn('该卡组2人', pages[0])
        self.assertIn('1. 测试卡1｜50.0% · 平均2.00张', pages[0])
        self.assertEqual(pages[0].count('注：该卡组样本不足'), 1)


class HotCardServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        service = self.service = BotService.__new__(BotService)
        service.data_dir = Path(self.tmp.name)
        service.store = SimpleNamespace(path=service.data_dir / 'bot.sqlite3')
        service.clock = lambda: 100
        service._top100_deck_candidates = {}
        service.authorized = Mock(return_value=True)
        service._bind_pending_active = Mock(return_value=False)
        service.card_extras = SimpleNamespace(is_guess_answer=Mock(return_value=False))
        service.card_search = SimpleNamespace(has_candidates=Mock(return_value=False))
        service._private_command_handler = None
        service._statistics_command_lock = None
        service.write_log = Mock()
        self.meta = dict(people=[dict(player='p1', rank=1, deck_type='龙A'),
                                 dict(player='p2', rank=2, deck_type='龙B'),
                                 dict(player='p3', rank=3, deck_type='龙B'),
                                 dict(player='missing', rank=4, deck_type=None)],
                         latest={name: dict(build=name) for name in ('p1', 'p2', 'p3')},
                         sessions=dict(usage={}, flow={}), copies={name: {str(code): 1 for code in range(1, 61)}
                                            for name in ('p1', 'p2', 'p3')},
                         code_names={str(code): '卡名%d' % code for code in range(1, 61)})
        self.read = patch('bot.card_usage_pie.load_hot_card_population', return_value=self.meta)
        self.read.start()
        self.addCleanup(self.read.stop)

    def test_normal_handler_uses_one_snapshot_and_five_text_nodes(self):
        with patch('bot.qq_card_cache.load_snapshot', side_effect=AssertionError('do not reread')):
            reply = self.service.handle_text('1', '前百热卡')
        self.assertEqual(len(reply.forward_cards), 5)
        self.assertTrue(all(set(node) == {'text'} for node in reply.forward_cards))
        self.assertIn('有档案3人', reply.forward_cards[0]['text'])

    def test_deck_candidates_are_unique_and_selection_is_scoped_to_user_and_group(self):
        reply = self.service.handle_text('1', '前百热卡 龙', 'group:7')
        self.assertFalse(hasattr(reply, 'forward_cards'))
        self.assertEqual(str(reply).count('龙B（2人）'), 1)
        self.assertTrue(self.service.accept_group_top100_number(dict(user_id='1', group_id='7'), '2'))
        self.assertFalse(self.service.accept_group_top100_number(dict(user_id='2', group_id='7'), '2'))
        self.assertFalse(self.service.accept_group_top100_number(dict(user_id='1', group_id='8'), '2'))
        result = self.service.handle_text('1', '2', 'group:7')
        self.assertIn('龙B · 热卡', result.forward_cards[0]['text'])
        self.assertIn('该卡组2人', result.forward_cards[0]['text'])
        self.assertNotIn('group:7:1', self.service._top100_deck_candidates)

    def test_exact_deck_and_no_match_return_correct_forms(self):
        reply = self.service.handle_text('1', '前百热卡 龙A')
        self.assertIn('该卡组1人', reply.forward_cards[0]['text'])
        self.assertIn('注：该卡组样本不足', reply.forward_cards[0]['text'])
        self.assertIsInstance(self.service.handle_text('1', '前百热卡 没有'), str)
        self.assertFalse(hasattr(self.service.handle_text('1', '前百热卡 没有'), 'forward_cards'))

    def test_no_data_and_no_side_evidence_are_direct_messages(self):
        reply = self.service.handle_text('1', '前百热卡 side')
        self.assertEqual(reply, '暂无可用的备牌净换入记录。')
        self.meta['latest'] = {}
        self.assertIn('暂无有效构筑档案', self.service.handle_text('1', '前百热卡'))

    def test_existing_build_selection_still_uses_build_handler(self):
        self.service._top100_deck_candidates['1'] = dict(players={21: 'player'}, time=100)
        self.service._deck_build_text = Mock(return_value='build')
        self.assertEqual(self.service.handle_text('1', '21'), 'build')
        self.service._deck_build_text.assert_called_once_with('1', 'player')

    def test_unauthorized_request_does_not_read_snapshot(self):
        self.service.authorized.return_value = False
        with patch('bot.card_usage_pie.load_hot_card_population') as read:
            self.assertIn('没有使用权限', self.service.handle_text('1', '前百热卡'))
        read.assert_not_called()

    def test_candidate_numbers_go_to_statistics_job_instead_of_build_job(self):
        self.service._top100_deck_candidates['1'] = dict(players={1: '龙A'}, time=100, purpose='hot_cards')
        self.service.qq = SimpleNamespace(send_private=AsyncMock(), send_private_forward=AsyncMock())
        self.service._slow_tasks = set()
        self.service._deck_tasks = set()
        self.service._start_job_with_feedback = AsyncMock()
        asyncio.run(self.service.on_qq_event(dict(message_type='private', user_id='1', message='1', self_id='2')))
        args = self.service._start_job_with_feedback.call_args.args
        self.assertIs(args[0], self.service._slow_tasks)
        self.assertIn('热卡', args[3])

    def test_slow_job_sends_one_forward_or_falls_back_to_complete_text_nodes(self):
        async def run():
            send, forward = AsyncMock(return_value=True), AsyncMock(return_value=True)
            await self.service._slow_text_job('1', '前百热卡', '', '1', send, forward, '2')
            forward.assert_awaited_once()
            self.assertEqual(len(forward.call_args.args[1]), 5)
            send.assert_not_awaited()
            forward.return_value = False
            await self.service._slow_text_job('1', '前百热卡', '', '1', send, forward, '2')
            self.assertEqual(send.await_count, 5)
            self.assertTrue(str(send.call_args_list[-1].args[1]).splitlines()[2].startswith('41. '))
        asyncio.run(run())


class ExistingSnapshotTests(unittest.TestCase):
    def test_batch_matches_existing_usage_on_unchanged_version_one_snapshot(self):
        from bot import qq_card_cache
        first = dict(build='a1', observed_game_no=1)
        games = [first, dict(build='a2', observed_game_no=2), dict(build='a3', observed_game_no=3)]
        meta = dict(version=1, latest={'p': first}, people=[dict(player='p', rank=1),
                    dict(player='missing', rank=2)], sessions=dict(usage={'p': games},
                    flow={'p': [dict(build='other', observed_game_no=2)]}),
                    copies={'a1': {'10': 2}, 'a2': {'10': 3, '20': 2},
                            'a3': {'10': 3, '20': 1}, 'other': {'99': 3}},
                    code_names={'10': '主卡', '20': '换入', '99': '其他场'})
        bulk = list(card_usage_pie.collect_many('db', 'data', 1, snapshot=meta))
        self.assertEqual([row['code'] for row in bulk], [10, 20])
        with patch('bot.qq_card_cache.load_snapshot', return_value=meta):
            for actual in bulk:
                inputs = qq_card_cache.inputs_for('db', 'data', 1, code=actual['code'])
                expected = card_usage_pie.collect('db', 'data', 1, load_inputs=lambda: inputs)
                self.assertEqual(actual, expected)
        self.assertEqual((bulk[0]['main_total'], bulk[0]['side_total'], bulk[0]['current']), (2, 1, 1))
        self.assertEqual(bulk[1]['side_total'], 2)
        narrowed = list(card_usage_pie.collect_many('db', 'data', 1, players=['p'], snapshot=meta))
        self.assertEqual(narrowed[0]['total_players'], 1)

    def test_cache_miss_reuses_builder_path_format_and_prewarm_limit(self):
        with patch('bot.qq_card_cache.load_snapshot', return_value=None), \
             patch('bot.qq_card_cache.snapshot_meta', return_value={'limit': 321}), \
             patch('bot.qq_card_cache.build_snapshot', return_value={'version': 1}) as build, \
             patch('bot.qq_card_cache.write_snapshot') as write:
            self.assertEqual(card_usage_pie.load_hot_card_population('db', 'data', 1), {'version': 1})
        build.assert_called_once_with('db', 'data', 1, limit=321)
        write.assert_called_once_with('db', {'version': 1})

    def test_failed_build_does_not_publish_and_empty_player_set_does_not_scan(self):
        with patch('bot.qq_card_cache.load_snapshot', return_value=None), \
             patch('bot.qq_card_cache.snapshot_meta', return_value={}), \
             patch('bot.qq_card_cache.build_snapshot', side_effect=RuntimeError('resource_busy')), \
             patch('bot.qq_card_cache.write_snapshot') as write:
            with self.assertRaisesRegex(RuntimeError, 'resource_busy'):
                list(card_usage_pie.collect_many('db', 'data', 1))
            self.assertEqual(list(card_usage_pie.collect_many('db', 'data', 1, players=[])), [])
        write.assert_not_called()


if __name__ == '__main__':
    unittest.main()
