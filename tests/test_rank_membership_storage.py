import json
import sqlite3
import tempfile
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from bot import statistics_rank_scope as ranks, statistics_rank_cache as cache
from bot import eligible_snapshot, qq_winrate_basis, qq_card_cache
from bot.statistics_refresh import QueryRefresh
from bot.statistics_portal import StatisticsPortal
from tools.backfill_rank_cache import run_batch, pending


class RankStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.database = self.root/'bot.sqlite3'
        self.now = time.time()
        with sqlite3.connect(self.database) as db:
            db.execute('CREATE TABLE stat_current_top100(player TEXT, rank INTEGER)')
            db.executemany('INSERT INTO stat_current_top100 VALUES(?,?)',
                           [('p%d' % i, i) for i in range(1, 101)])
        cache.update(self.root, {'edge': 199, 'outside': 300}, self.now)

    def version(self):
        return ranks.membership_version(self.database, self.now)

    def test_renewal_and_within_range_move_preserve_identity(self):
        before = self.version()
        cache.update(self.root, {'edge': 160, 'outside': 900}, self.now+1)
        self.assertEqual(before, self.version())

    def test_entry_exit_and_top100_changes_invalidate(self):
        before = self.version()
        cache.update(self.root, {'edge': 201}, self.now)
        self.assertNotEqual(before, self.version())
        before = self.version()
        cache.update(self.root, {'outside': 200}, self.now)
        self.assertNotEqual(before, self.version())
        before = self.version()
        with sqlite3.connect(self.database) as db:
            db.execute("UPDATE stat_current_top100 SET player='new' WHERE player='p1'")
        self.assertNotEqual(before, self.version())

    def test_unranked_zero_does_not_resurrect_legacy_index(self):
        (self.root/'rank-scope-index.json').write_text(json.dumps(
            dict(saved_at=self.now, players={'edge':199})))
        cache.update(self.root, {'edge':0}, self.now)
        self.assertEqual(ranks._stored_ranks(self.root, self.now)['edge'][0], 0)

    def test_expired_membership_is_not_current(self):
        self.assertNotEqual(self.version(), ranks.membership_version(
            self.database, self.now+ranks.RANK_MAX_AGE+1))

    def test_ranked_query_parser_does_not_parse_player_or_card_id(self):
        self.assertTrue(ranks.ranked_key(('card-report','self_range=200&opponent_range=200')))
        self.assertFalse(ranks.ranked_key(('deck-detail','self_range=200')))
        self.assertFalse(ranks.ranked_key(('query-card',14558127)))

    def test_filter_replaces_warm_199_with_new_201_and_zero(self):
        state={'members':[dict(player='p%d'%i,rank=i) for i in range(1,101)]}
        with sqlite3.connect(self.database) as db, ranks.population_scope('200','200'):
            row=dict(player='edge',digest='d')
            self.assertEqual(len(ranks.filter_rows(db,[row],state,self.now,pairs={'d':{'edge','p1'}})),1)
            for value in (201, 0):
                cache.update(self.root, {'edge':value}, self.now)
                self.assertEqual(ranks.filter_rows(db,[row],state,self.now,pairs={'d':{'edge','p1'}}),[])

    def test_eligible_drift_rejects_boundary_change(self):
        meta=dict(revision=1,builds_rowid=1,exclusions=0,roster_members=['p'],
                  scope=['200','200'],catalog_revision=1,catalog_status='ok',rank_membership_version='a')
        anchors=dict(revision=1,builds_rowid=1,exclusions=0,roster_members=('p',),rank_membership_version='a')
        self.assertIsNotNone(eligible_snapshot._drift(meta,anchors,dict(revision=1,status='ok')))
        anchors['rank_membership_version']='b'
        self.assertIsNone(eligible_snapshot._drift(meta,anchors,dict(revision=1,status='ok')))

    def test_qq_basis_and_archive_reject_stale_membership(self):
        version=self.version()
        qq_winrate_basis.publish(self.database,dict(meta=dict(built_at=self.now,scope=['200','200'],
            rank_membership_version=version),rows=[dict(expires_at=self.now+1000)],popular=[]))
        self.assertIsNotNone(qq_winrate_basis.load(self.database,self.now))
        payload=dict(schema=3,sections={},rank_membership_version=version)
        self.assertTrue(qq_card_cache.winrate_put(self.database,1,payload,self.now,payload20=payload))
        self.assertIsNotNone(qq_card_cache.winrate_get(self.database,self.root,self.now,code=1)[0])
        cache.update(self.root,{'edge':201},self.now)
        self.assertIsNone(qq_winrate_basis.load(self.database,self.now))
        self.assertIsNone(qq_card_cache.winrate_get(self.database,self.root,self.now,code=1)[0])
        self.assertFalse(qq_card_cache.winrate_put(self.database,1,payload,self.now))

    def test_refresh_never_serves_old_population_as_stale_result(self):
        refresh=QueryRefresh(self.database)
        self.addCleanup(refresh.light_jobs.join);self.addCleanup(refresh.jobs.join)
        key=('card-report','self_range=200&opponent_range=200')
        old=self.version()
        def compute():
            return 200,'application/json',json.dumps(dict(rank_membership_version=self.version())).encode(),{}
        self.assertEqual(refresh.get(key,compute,lambda:1,60)[0],200)
        cache.update(self.root,{'edge':201},self.now)
        result=refresh.get(key,compute,lambda:1,60)
        self.assertNotEqual(json.loads(result[2]).get('rank_membership_version'),old)

    def test_report_and_matrix_precomputed_gate_use_shared_version(self):
        folder=self.root/'cache';folder.mkdir()
        payload=dict(version=2,rank_membership_version=self.version())
        item=dict(saved=self.now,status=200,body=json.dumps(payload))
        (folder/'card-report-200-200.json').write_text(json.dumps(item))
        (folder/'matrix-200-200.json').write_text(json.dumps(item))
        portal=SimpleNamespace(database=self.database,clock=lambda:self.now,_reply=lambda *args:args)
        with patch('bot.statistics_portal.card_report_precomputed_scope',return_value=('200','200')),patch(
                'bot.statistics_portal.matrix_precomputed_scope',return_value=('200','200')):
            self.assertEqual(StatisticsPortal._precomputed_card_report(portal,{})[0],200)
            self.assertEqual(StatisticsPortal._precomputed_matrix(portal,{})[0],200)
            cache.update(self.root,{'edge':201},self.now)
            self.assertIsNone(StatisticsPortal._precomputed_card_report(portal,{}))
            self.assertIsNone(StatisticsPortal._precomputed_matrix(portal,{}))

    def test_incremental_batch_saves_before_pressure_pause(self):
        checks=iter([None,'load_high'])
        result=run_batch(self.root,['a','b','c'],lambda name:150,max_seconds=10,
                         pressure=lambda:next(checks))
        self.assertEqual(result['done'],2)
        self.assertEqual(result['remaining'],1)
        self.assertEqual(result['reason'],'load_high')
        self.assertIn('a',cache.load(self.root,time.time()))

    def test_zero_budget_and_failures_do_not_renew_old_ranks(self):
        before=cache.load(self.root,self.now)['edge']
        result=run_batch(self.root,['edge'],lambda name:199,max_seconds=0,pressure=lambda:None)
        self.assertEqual(result['attempted'],0)
        run_batch(self.root,['edge'],lambda name:None,pressure=lambda:None)
        self.assertEqual(cache.load(self.root,self.now)['edge'],before)

    def test_priority_and_limit_keep_backlog_for_next_batch(self):
        self.assertEqual(pending(['edge','outside','missing'],
            {'edge':(199,1),'outside':(300,0)},10000,3600)[0],'edge')
        result=run_batch(self.root,['a','b','c'],lambda name:0,limit=1,pressure=lambda:None)
        self.assertEqual((result['done'],result['remaining']),(1,2))

    def test_precompute_does_not_skip_fresh_but_incompatible_artifact(self):
        from tools.precompute_card_report import artifact_age, write_atomic
        folder=self.root/'cache';folder.mkdir()
        path=folder/'card-report-200-200.json'
        body=json.dumps(dict(rank_membership_version=self.version()))
        write_atomic(path,'200','200',body,self.now)
        self.assertIsNotNone(artifact_age(path))
        cache.update(self.root,{'edge':201},self.now)
        self.assertIsNone(artifact_age(path))
        with self.assertRaises(OSError):
            write_atomic(path,'200','200',body,self.now)
        self.assertTrue(path.is_file())

    def test_matrix_cell_zip_rejects_changed_membership(self):
        from bot.statistics_matrix_cell import publish_cell_basis, _read_basis
        folder=self.root/'cache';folder.mkdir()
        path=folder/'matrix-200-200.json';path.write_text('{}')
        matrix=dict(generated_at=self.now,classification_revision=1,rank_scope={},
                    rank_membership_version=self.version())
        publish_cell_basis(path,matrix,{('A','B'):[dict(digest='d',player='p1')]},1)
        self.assertIsNotNone(_read_basis(self.root,self.now,'A','B',1,1))
        cache.update(self.root,{'edge':201},self.now)
        self.assertIsNone(_read_basis(self.root,self.now,'A','B',1,1))

    def test_disk_seed_preserves_actual_checked_time_in_memory(self):
        with ranks._LOCK:
            ranks._CACHE['old-seed']=(199,self.now-ranks.RANK_MAX_AGE-1)
            ranks._RETRY['old-seed']=self.now+60
        self.assertEqual(ranks.ranks_for({'old-seed'},self.now,max_age=ranks.RANK_MAX_AGE),{})


if __name__=='__main__':
    unittest.main()
