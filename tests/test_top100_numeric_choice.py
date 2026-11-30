import asyncio
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from bot import help as help_text
from bot.card_usage_pie import hot_card_messages
from bot.commands import parse_command
from bot.service import BotService


class NumericChoiceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        s = self.service = BotService.__new__(BotService)
        s.data_dir = Path(tmp.name)
        s.clock = lambda: 100
        s.authorized = Mock(return_value=True)
        s._bind_pending_active = Mock(return_value=False)
        s._private_command_handler = None
        s._top100_deck_candidates = {}
        s._top100_deck_hits = Mock(return_value=[])
        s._top100_rank_build_text = Mock(side_effect=lambda user, rank: 'rank:%d' % rank)
        s._deck_build_text = Mock(side_effect=lambda user, player: 'build:' + player)
        s.card_search = SimpleNamespace(has_candidates=Mock(return_value=True))
        s.card_extras = SimpleNamespace(is_guess_answer=Mock(return_value=False))
        s._card_query_reply = Mock(return_value='card-selection')
        s._statistics_command_lock = None
        s._deck_tasks, s._slow_tasks = set(), set()
        s.write_log = Mock()
        s.qq = SimpleNamespace(send_private=AsyncMock(return_value=True),
                               send_private_forward=AsyncMock(return_value=True))

    def test_explicit_numeric_deck_suffix_routes_to_the_existing_keyword_query(self):
        self.assertEqual(parse_command('前百构筑 60卡组'), dict(op='top100_deck', keyword='60'))
        s = self.service
        s._top100_deck_hits.return_value = [(21, '甲', '60烙印'), (39, '乙', '60割草烙印')]
        reply = s.handle_text('u', '前百构筑 60卡组')
        s._top100_deck_hits.assert_called_once_with('60')
        s._top100_rank_build_text.assert_not_called()
        self.assertIn('卡组名包含「60」', reply)
        self.assertNotIn('想查哪一种', reply)
        self.assertIn('前百构筑 60卡组', help_text.detail('前百'))

    def test_unmatched_number_keeps_rank_and_outside_range_keeps_parser_error(self):
        self.assertEqual(self.service.handle_text('u', '前百构筑 21'), 'rank:21')
        self.service._top100_rank_build_text.assert_called_once_with('u', 21)
        self.assertEqual(parse_command('前百构筑 101')['message'], '名次要在 1–100 之间。')
        self.assertEqual(parse_command('前百热卡 60'),
                         dict(op='top100_hot_cards', mode='main', keyword='60'))

    def test_both_choices_and_existing_rank_selection_keep_their_meaning(self):
        s = self.service
        s._top100_deck_hits.return_value = [(21, '甲', '60烙印'), (39, '乙', '60割草烙印')]
        prompt = s.handle_text('u', '前百构筑 60')
        self.assertEqual(prompt, '「60」想查哪一种？\n1. 第60名玩家的构筑\n2. 卡组名包含“60”的玩家\n注：5分钟内回复1或2')
        s._top100_rank_build_text.assert_not_called()
        self.assertEqual(s.handle_text('u', '1'), 'rank:60')
        s.handle_text('u', '前百构筑 60')
        listing = s.handle_text('u', '2')
        self.assertIn('#21 甲 · 60烙印', listing)
        self.assertIn('注：回复天梯名次选择玩家', listing)
        self.assertEqual(s.handle_text('u', '21'), 'build:甲')
        s._card_query_reply.assert_not_called()
        s._top100_deck_hits.return_value = [(39, '乙', '60割草烙印')]
        s.handle_text('u', '前百构筑 60')
        self.assertEqual(s.handle_text('u', '2'), 'build:乙')

    def test_scope_expiry_and_async_feedback_do_not_start_generation_before_choice(self):
        s = self.service
        s._top100_deck_hits.return_value = [(21, '甲', '60烙印'), (39, '乙', '60割草烙印')]
        s.handle_text('u', '前百构筑 60', 'group:7')
        self.assertTrue(s.accept_group_top100_number(dict(user_id='u', group_id='7'), '1'))
        self.assertFalse(s.accept_group_top100_number(dict(user_id='other', group_id='7'), '1'))
        self.assertFalse(s.accept_group_top100_number(dict(user_id='u', group_id='8'), '1'))
        self.assertEqual(s.handle_text('u', '1', 'group:7'), 'rank:60')
        s.handle_text('u', '前百构筑 60', 'group:7')
        s.clock = lambda: 401
        self.assertEqual(s.handle_text('u', '2', 'group:7'), 'card-selection')
        s.clock = lambda: 100

        async def deliver(text):
            await s.on_qq_event(dict(message_type='private', user_id='u', self_id='2', message=text))
            pending = list(s._deck_tasks | s._slow_tasks)
            if pending:
                await asyncio.gather(*pending)

        async def run():
            await deliver('前百构筑 60')
            texts = [str(call.args[1]) for call in s.qq.send_private.call_args_list]
            self.assertEqual(len(texts), 1)
            self.assertIn('想查哪一种', texts[0])
            self.assertNotIn('按顺序生成', texts[0])
            s.qq.send_private.reset_mock()
            await deliver('2')
            texts = [str(call.args[1]) for call in s.qq.send_private.call_args_list]
            self.assertIn('前百构筑请求已收到', texts[0])
            self.assertTrue(any('#21 甲' in text for text in texts))
            self.assertFalse(any('按顺序生成' in text for text in texts))
            s.qq.send_private.reset_mock()
            s._top100_deck_hits.return_value = []
            await deliver('前百构筑 21')
            texts = [str(call.args[1]) for call in s.qq.send_private.call_args_list]
            self.assertIn('按顺序生成', texts[0])
            self.assertEqual(texts[-1], 'rank:21')
        asyncio.run(run())

    def test_help_and_side_wording_match_the_requested_presentation(self):
        self.assertIn('前百热卡：直接发看主卡；加 side 看备牌；加卡组名看单个卡组', help_text.HELP)
        self.assertIn('发「帮助 分类名」', help_text.HELP)
        detail = help_text.detail('前百')
        self.assertIn('一条聊天记录，每10名一个节点，最多五节点', detail)
        self.assertIn('起始手牌含有', detail)
        self.assertIn('例「前百构筑 21」「前百构筑 闪刀」', detail)
        self.assertIn('回复1或2选择', detail)
        payload = dict(code=1, name='卡名', current=100,
                       records=[dict(side=2)], side_total=2)
        page = hot_card_messages([payload], mode='side')[0]
        self.assertIn('注：投入率=净换入人数÷100人；平均张数只算净换入者', page)


if __name__ == '__main__':
    unittest.main()
