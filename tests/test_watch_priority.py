import asyncio
import json
import sqlite3
import sys
import tempfile
import time
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import watch


class WatchPriorityTests(unittest.TestCase):
    def setUp(self):
        for name in ('_official_ranks', '_observed_room_ranks', '_rank_cache'):
            mock = patch.object(watch, name, {})
            mock.start()
            self.addCleanup(mock.stop)

    def room(self, key, ranks):
        players = [f'{key}-{i}' for i in range(len(ranks))]
        watch._official_ranks.update(zip(players, ranks))
        return watch.RoomInfo(key, key, key, players, True)

    def ordered(self, rooms, starts, **kwargs):
        monitor = watch.CaptureMonitor(kwargs.pop('limit', 200))
        result = monitor.candidates(rooms, rooms, kwargs.pop('active', {}),
                                    kwargs.pop('cooldown', {}), 2000,
                                    starts=starts, **kwargs)
        return [r.key for r in result]

    def test_top200_duel_precedes_older_room_with_lower_rank_sum(self):
        other = self.room('other', [1, 201])
        duel = self.room('duel', [199, 200])
        self.assertEqual(self.ordered([other, duel], {'other': 1000, 'duel': 1700}),
                         ['duel', 'other'])

    def test_top200_boundary_requires_both_players(self):
        self.assertTrue(watch.room_is_top200_duel(self.room('yes', [1, 200])))
        for rank in (201, 0, -1, None):
            self.assertFalse(watch.room_is_top200_duel(self.room(str(rank), [1, rank])))
        self.assertFalse(watch.room_is_top200_duel(self.room('single', [1])))
        self.assertFalse(watch.room_is_top200_duel(self.room('empty', [])))

    def test_each_tier_keeps_earlier_batch_first(self):
        for ranks in ([199, 200], [400, 500]):
            with self.subTest(ranks=ranks):
                early = self.room('early', ranks)
                late = self.room('late', [1, ranks[1]])
                self.assertEqual(self.ordered([late, early], {'early': 1000, 'late': 1301}),
                                 ['early', 'late'])

    def test_five_minute_boundary_uses_rank_sum_in_each_tier(self):
        for ranks in ([199, 200], [400, 500]):
            with self.subTest(ranks=ranks):
                early = self.room('early', ranks)
                late = self.room('late', [1, ranks[1]])
                self.assertEqual(self.ordered([early, late], {'early': 1000, 'late': 1300}),
                                 ['late', 'early'])

    def test_batches_anchor_to_first_room_not_previous_room(self):
        a = self.room('a', [199, 200])
        b = self.room('b', [150, 160])
        c = self.room('c', [1, 2])
        self.assertEqual(self.ordered([c, b, a], {'a': 1000, 'b': 1200, 'c': 1400}),
                         ['b', 'a', 'c'])

    def test_equal_sum_uses_start_then_key(self):
        a = self.room('a', [10, 20])
        b = self.room('b', [15, 15])
        self.assertEqual(self.ordered([b, a], {'a': 1000, 'b': 1001}), ['a', 'b'])
        self.assertEqual(self.ordered([b, a], {'a': 1000, 'b': 1000}), ['a', 'b'])

    def test_unknown_rank_keeps_existing_penalty(self):
        room = self.room('unknown', [None, 10])
        self.assertEqual(watch.room_rank_sum(room), 100010)

    def test_cached_rank_sources_and_observed_expiry_without_network(self):
        room = self.room('cached', [None, None])
        a, b = room.players
        watch._observed_room_ranks[a] = (200, 995)
        watch._rank_cache[b] = 100
        with patch.object(watch.time, 'time', return_value=1000), \
                patch.object(watch, 'arena_rank_number', side_effect=AssertionError('network lookup')):
            self.assertTrue(watch.room_is_top200_duel(room))
            watch._official_ranks[a] = 201
            self.assertFalse(watch.room_is_top200_duel(room))
            watch._official_ranks[a] = None
            watch._observed_room_ranks[a] = (200, 880)
            self.assertFalse(watch.room_is_top200_duel(room))

    def test_active_cooldown_and_reserved_rooms_still_excluded(self):
        rooms = [self.room(k, [1, 2]) for k in ('active', 'cool', 'reserved', 'free')]
        self.assertEqual(self.ordered(rooms, {r.key: 1000 for r in rooms},
                                      active={'active': object()}, cooldown={'cool': 2001},
                                      remote_until={'reserved': 2001}), ['free'])

    def test_highest_tier_selected_before_queue_limit(self):
        other = self.room('other', [1, 201])
        duel = self.room('duel', [199, 200])
        self.assertEqual(self.ordered([other, duel], {'other': 1000, 'duel': 1700}, limit=1),
                         ['duel'])

    def named_room(self, key, players, ranks):
        watch._official_ranks.update(zip(players, ranks))
        return watch.RoomInfo(key, key, key, list(players), True)

    def test_priority_players_precede_gap_and_top200_even_when_older_later(self):
        kci = self.named_room('kci', ['KCI', 'p1'], [500, 600])
        rain = self.named_room('rain', ['雨雨雨1', 'p2'], [1, 2])
        gap = self.room('gap', [67, 700])
        duel = self.room('duel', [1, 2])
        other = self.room('other', [400, 500])
        starts = {'kci': 1900, 'rain': 2301, 'gap': 1000, 'duel': 1100, 'other': 1050}
        self.assertEqual(
            self.ordered([other, duel, gap, rain, kci], starts, missing={gap.players[0]}),
            ['kci', 'rain', 'gap', 'duel', 'other'])

    def test_priority_players_match_exact_names_only(self):
        self.assertEqual(watch.priority_players(['KCI', 'KCI2', ' 雨雨雨1 ']), ['KCI', '雨雨雨1'])
        near = self.named_room('near', ['KCI2', 'p'], [10, 20])
        duel = self.room('duel', [1, 2])
        self.assertEqual(self.ordered([near, duel], {'near': 1000, 'duel': 1100}),
                         ['duel', 'near'])

    def test_priority_tier_keeps_five_minute_batches(self):
        early = self.named_room('early', ['KCI', 'p1'], [500, 600])
        late = self.named_room('late', ['雨雨雨1', 'p2'], [1, 2])
        self.assertEqual(self.ordered([late, early], {'early': 1000, 'late': 1301}),
                         ['early', 'late'])
        self.assertEqual(self.ordered([late, early], {'early': 1000, 'late': 1300}),
                         ['late', 'early'])

    def test_plan_join_never_enters_before_five_minutes(self):
        start = 1000
        self.assertEqual(watch.plan_join(start + 299, start, None, 120, 240, 1.0),
                         ('wait', start + 300))
        self.assertEqual(watch.plan_join(start + 300, start, None, 120, 240, 1.0),
                         ('join', start + 300))
        self.assertEqual(watch.plan_join(start, None, None, 120, 240, 0.0), ('join', start))

    def test_dispatch_clock_stops_queue_then_offers_only_first_ready_room(self):
        rooms = [self.room('duel', [1, 2]), self.room('other', [3, 300])]
        clock = watch.DispatchClock()
        gate = watch.join_gate_from_config({'join_min_interval_seconds': 20,
                                            'join_interval_jitter_seconds': 5})
        with patch.object(watch.random, 'random', return_value=0.8) as draw, patch.object(watch, 'log') as log:
            clock.dispatched(100, gate)
            with patch.object(watch.time, 'monotonic', return_value=121):
                self.assertEqual(list(clock.ready(rooms)), [])
                self.assertEqual(list(clock.ready(rooms)), [])
                self.assertEqual(log.call_count, 1)
            with patch.object(watch.time, 'monotonic', return_value=124):
                offered = []
                for room in clock.ready(rooms):
                    offered.append(room.key)
                    clock.dispatched(124, gate)
                self.assertEqual(offered, ['duel'])
            self.assertEqual(draw.call_count, 2)

    def test_night_and_legacy_defaults_do_not_shorten_deadline(self):
        gate = watch.join_gate_from_config({'join_min_interval_seconds': watch.SERVICE_JOIN_INTERVAL_FALLBACK})
        self.assertEqual(gate.min_interval, watch.JOIN_MIN_INTERVAL_DEFAULT)
        clock = watch.DispatchClock()
        with patch.object(watch.random, 'random', return_value=0.5) as draw:
            clock.dispatched(10, gate)
            gate.min_interval, gate.jitter = watch.NIGHT_MIN_INTERVAL, watch.NIGHT_JITTER
            clock.protect_interval(gate)
            night = 10 + watch.NIGHT_MIN_INTERVAL + 0.5 * watch.NIGHT_JITTER
            self.assertEqual(clock.next_dispatch_at, night)
            gate.min_interval = 1
            clock.protect_interval(gate)
            self.assertEqual(clock.next_dispatch_at, night)
            draw.assert_called_once()

    def test_gap_tier_window_and_inflight_exclusions(self):
        regular = self.room('regular', [1, 2])
        gap = self.room('gap', [67, 2087])
        gap_duel = self.room('gapduel', [99, 190])
        rooms = [regular, gap, gap_duel]
        gaps = {gap.players[0], gap_duel.players[0]}
        starts = {'regular': 400, 'gap': 1100, 'gapduel': 1400}
        self.assertEqual(self.ordered(rooms, starts, missing=gaps), ['gapduel', 'gap', 'regular'])
        starts['gapduel'] += 1
        self.assertEqual(self.ordered(rooms, starts, missing=gaps), ['gap', 'gapduel', 'regular'])
        self.assertEqual(self.ordered(rooms, starts, missing=gaps, active={'gap': object()},
                                      remote_until={'gapduel': 2010}), ['regular'])

    def write_roster(self, root, now, gap):
        people = [dict(player=gap if i == 67 else f'p{i}', rank=i, observed=i != 67)
                  for i in range(1, 101)]
        body = dict(people=people, generated_at=now, current_players=100,
                    covered_players=99, missing_players=1, roster=dict(available=True, stale=False))
        path = root / 'cache' / 'roster.json'
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(dict(status=200, body=json.dumps(body))), encoding='utf-8')
        return path, body

    def test_bad_empty_all_missing_or_expired_roster_restores_original_order(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            coverage = watch.CoverageGaps(root, root / 'replays')
            gap, duel = self.room('gap', [67, 300]), self.room('duel', [1, 2])
            now = time.time()
            path, body = self.write_roster(root, now, gap.players[0])
            all_missing = [dict(p, observed=False) for p in body['people']]
            for i, bad in enumerate((None, {}, dict(body, people=[]),
                                     dict(body, people=all_missing, covered_players=0, missing_players=100),
                                     dict(body, generated_at=now-1801))):
                if bad is None:
                    path.unlink()
                else:
                    path.write_text(json.dumps(dict(status=200, body=bad)), encoding='utf-8')
                coverage.missing = {gap.players[0]}
                coverage.refresh(200*(i+1), now)
                self.assertEqual(self.ordered([gap, duel], {}, missing=coverage.missing), ['duel', 'gap'])

    def test_only_committed_valid_first_game_retires_gap_despite_older_snapshot(self):
        from bot.store import Store
        from bot import statistics_quality
        gap = self.room('gap', [67, 2087])
        duel = self.room('duel', [1, 2])
        target = gap.players[0]
        now = time.time()
        async def notify(coverage):
            coverage.on_ingest(gap.players)
            await coverage.task
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_roster(root, now-10, target)
            coverage = watch.CoverageGaps(root, root / 'replays')
            coverage.refresh(10, now)
            database = root / 'bot.sqlite3'
            store = Store(database)
            try:
                store.replace_top100([dict(username=target if i==67 else f'p{i}', pt=1000-i)
                                      for i in range(1,101)], now)
            finally:
                store.close()
            with closing(sqlite3.connect(database)) as db, patch.object(statistics_quality, '_CONFIGURED', True), \
                    patch.object(statistics_quality, '_ENABLED', True):
                db.execute('INSERT INTO stat_games VALUES(?,?,?,?,1)', ('g', now, now, now+3600))
                db.execute("INSERT INTO stat_builds(fingerprint,main_complete,extra_complete) VALUES('b',1,1)")
                db.executemany("INSERT INTO stat_views(digest,player,player_index,build,outcome) VALUES('g',?,?,'b',?)",
                               [(target, 0, 'win'), (gap.players[1], 1, 'loss')])
                db.execute("INSERT INTO stat_match_identity VALUES('g','match',2,1,NULL,1,?)", (now,))
                db.commit()
                asyncio.run(notify(coverage))
                self.assertEqual(coverage.missing, {target})
                self.assertEqual(self.ordered([duel,gap], {}, missing=coverage.missing), ['gap','duel'])
                db.execute("UPDATE stat_match_identity SET game_no=1 WHERE digest='g'")
                db.commit()
                asyncio.run(notify(coverage))
                self.assertIn(target, coverage.verified_at)
                coverage.refresh(131, now+1)
                self.assertEqual(self.ordered([duel,gap], {}, missing=coverage.missing), ['duel','gap'])


if __name__ == '__main__':
    unittest.main()
