import asyncio
from contextlib import contextmanager
from pathlib import Path
import unittest
from unittest.mock import AsyncMock, Mock, patch

from bot.commands import parse_command
from bot.game_winrate import DeckPending
from bot.qq_diagnostics import RequestTiming, request_timing
from bot.service import BotService


class FeedbackTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.service = object.__new__(BotService)
        self.service.write_log = Mock()
        self.service.store = Mock(path=Path('unused'))
        self.service.authorized = Mock(return_value=True)

    async def run_feedback(self, task, send, *, forward=None, window=1):
        jobs = set()
        await self.service._start_job_with_feedback(
            jobs, 'origin', send, 'hint', task, forward=forward,
            quick_until=asyncio.get_running_loop().time() + window)
        await asyncio.gather(*jobs)

    async def test_quick_sends_and_forwards_skip_hint(self):
        send, forward = AsyncMock(), AsyncMock()
        await self.run_feedback(lambda s, f: s('origin', 'text'), send)
        await self.run_feedback(lambda s, f: f('origin', ['card']), send, forward=forward)
        send.assert_awaited_once_with('origin', 'text')
        forward.assert_awaited_once_with('origin', ['card'])

    async def test_hint_in_flight_cannot_be_overtaken(self):
        sent = []
        release = asyncio.Event()

        async def send(target, text):
            if text == 'hint':
                release.set()
                await asyncio.sleep(0)
            sent.append(text)

        async def job(send_result, forward):
            await release.wait()
            await send_result('origin', 'done')

        await self.run_feedback(job, send, window=.01)
        self.assertEqual(sent, ['hint', 'done'])

    async def test_failed_hint_still_releases_result(self):
        send = AsyncMock(side_effect=[RuntimeError(), True])
        await self.run_feedback(lambda s, f: s('origin', 'result'), send, window=-1)
        self.assertEqual([x.args[1] for x in send.await_args_list], ['hint', 'result'])

    async def test_cancel_hint_cancels_job(self):
        jobs = set()
        started = asyncio.Event()
        async def blocked(*args):
            started.set()
            await asyncio.Event().wait()
        task = asyncio.create_task(self.service._start_job_with_feedback(
            jobs, 'origin', blocked, 'hint', blocked))
        await started.wait()
        task.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await task
        await asyncio.sleep(0)
        self.assertFalse(jobs)

    async def test_wait_only_on_generation_change_outside_foreground(self):
        self.assertEqual(parse_command('卡组胜率 光道'), {'op': 'deck_winrate', 'decks': ['光道']})
        self.service._statistics_call = AsyncMock(side_effect=[DeckPending('drift', (1,)), 'candidates'])
        send = AsyncMock()
        markers = []
        @contextmanager
        def marker(*, enabled=True):
            if enabled:
                markers.append(True)
            try:
                yield
            finally:
                if enabled:
                    markers.pop()

        def generation(path):
            self.assertEqual(markers, [])
            return (2,)

        timing = RequestTiming()
        token = request_timing.set(timing)
        try:
            with patch('bot.precompute_state.foreground_activity', marker), \
                    patch('bot.game_winrate.deck_generation', generation):
                await self.service._deck_winrate_job('u', '卡组胜率 光道', 'group:g', 'origin', send)
        finally:
            request_timing.reset(token)
        send.assert_awaited_once_with('origin', 'candidates')
        self.assertEqual((self.service._statistics_call.await_count, timing.jobs, markers), (2, 0, []))

    async def test_wait_expiry_never_recomputes_or_sends_twice(self):
        self.service._statistics_call = AsyncMock(return_value=DeckPending('age', (1,)))
        send = AsyncMock(side_effect=RuntimeError())
        with patch('bot.service.time') as clock:
            clock.monotonic.side_effect = (1, 362)
            await self.service._deck_winrate_job('u', '卡组胜率 光道', 'group:g', 'origin', send)
        self.assertEqual(send.await_count, 1)
        self.assertIn('本次等待已结束', send.await_args.args[1])
        self.assertEqual(self.service._statistics_call.await_count, 1)

    async def test_revoked_and_busy(self):
        self.service._statistics_call = AsyncMock(return_value=DeckPending('db_busy', (1,)))
        send = AsyncMock()
        with patch('bot.service.asyncio.sleep', new_callable=AsyncMock):
            await self.service._deck_winrate_job('u', '卡组胜率 光道', 'group:g', 'origin', send)
            self.service.authorized.return_value = False
            await self.service._deck_winrate_job('u', '卡组胜率 光道', 'group:g', 'origin', send)
        self.assertEqual(self.service._statistics_call.await_count, 3)
        self.assertEqual(send.await_count, 1)

class DeckReplyTests(unittest.TestCase):
    def test_diagnostics_miss_and_ambiguous_fresh_basis(self):
        import tempfile
        import time
        from bot import game_winrate, statistics_pie_image, web_perf_metrics
        from bot.qq_diagnostics import active_diagnostics
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / 'bot.sqlite3'
            db.touch()
            pie = statistics_pie_image._meta_path(db)
            pie.parent.mkdir(parents=True)
            pie.write_text('{"items":[{"name":"ABC","count":1}]}', encoding='utf8')
            sink = Mock()
            token = active_diagnostics.set(sink)
            def read(*args, **kw):
                self.assertFalse(kw['build_missing'])
                self.assertFalse(kw['include_card_sets'])
                web_perf_metrics.add_metric('eligible_snapshot_miss_drift', 1)
                return None
            def query():
                return game_winrate.deck_reply(db, db.parent, time.time()+1, ['光道'])
            try:
                with patch('bot.eligible_snapshot.report_basis', read):
                    reply = query()
                self.assertIsInstance(reply, DeckPending)
                self.assertEqual(reply.reason, 'drift')
                self.assertEqual(sink.record.call_args.kwargs['reason'], 'drift')
                views = [{'deck_type': name} for name in ('甲光道', '乙光道')]
                with patch('bot.eligible_snapshot.report_basis', return_value=dict(views=views)):
                    reply = query()
                self.assertIn('匹配多个详细卡组', reply)
                self.assertIn('甲光道', reply)
                with patch('bot.eligible_snapshot.report_basis', side_effect=KeyError('bad field')):
                    reply = query()
                self.assertNotIsInstance(reply, DeckPending)
                self.assertEqual(sink.record.call_args.kwargs['reason'], 'KeyError')
            finally:
                active_diagnostics.reset(token)


class FeedbackBudgetTests(unittest.IsolatedAsyncioTestCase):
    async def test_receive_deadline_on_real_commands(self):
        service = object.__new__(BotService)
        service.qq = Mock()
        service.authorized = Mock(return_value=True)
        service._confidential_private_context = AsyncMock(return_value='')
        service._top100_deck_candidates = {}
        service._slow_tasks = set()
        service._start_job_with_feedback = AsyncMock()
        for command, seconds in [('单卡胜率 测试', .020), ('卡组胜率 光道', .020),
                                 ('胜率 玩家', .120)]:
            await service.on_qq_event(dict(message=command, message_type='private',
                                           user_id='123', _local_received_mono=123.0))
            self.assertAlmostEqual(service._start_job_with_feedback.call_args.kwargs['quick_until'],
                                   123 + seconds)
        self.assertEqual(service._start_job_with_feedback.await_count, 3)
