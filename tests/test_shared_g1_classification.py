import copy
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from bot import statistics_match_identity as identity
from bot import statistics_card_report as report, eligible_snapshot
from bot.card_statistics import Filters
from bot.statistics_quality import enabled as quality_enabled

NOW = 1000.0


class SharedG1Tests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript('''
        CREATE TABLE stat_views(digest TEXT,player TEXT,build TEXT,player_index INTEGER,
          outcome TEXT,first_player INTEGER,draw_complete INTEGER DEFAULT 1,usage_complete INTEGER DEFAULT 1);
        CREATE TABLE stat_games(digest TEXT,recorded_at REAL,received_at REAL,expires_at REAL);
        CREATE TABLE stat_builds(fingerprint TEXT,deck_type TEXT,classification_source TEXT DEFAULT 'auto_series',
          series_status TEXT DEFAULT 'known',main_complete INTEGER DEFAULT 1,extra_complete INTEGER DEFAULT 1,
          side_complete INTEGER DEFAULT 0);
        CREATE TABLE stat_build_cards(build TEXT,partition TEXT,code INTEGER,copies INTEGER);
        CREATE TABLE stat_current_top100(player TEXT,rank INTEGER);
        CREATE TABLE stat_exclusions(digest TEXT,player TEXT,scope TEXT);
        CREATE TABLE stat_match_identity(digest TEXT,session_id TEXT,game_no INTEGER,
          captured_from_start INTEGER,parent TEXT,resolved INTEGER,computed_at REAL);
        ''')
        self.series = {}
        for number in (1,2,3):
            digest = f'g{number}'
            self.db.execute('INSERT INTO stat_games VALUES(?,?,?,2000)',(digest,900+number,910+number))
            self.db.execute('INSERT INTO stat_match_identity VALUES(?,?,?,1,NULL,1,1000)',(digest,'match',number))
            for index,player in enumerate(('甲','乙')):
                label = ('A' if player=='甲' else 'B') if number==1 else f'Side-{player}-{number}'
                build = f'{player}-{number}'
                self.series[build] = 'S-'+label
                self.db.execute('INSERT INTO stat_builds(fingerprint,deck_type) VALUES(?,?)',(build,label))
                self.db.execute('INSERT INTO stat_views(digest,player,build,player_index,outcome,first_player) '
                  'VALUES(?,?,?,?,?,?)',(digest,player,build,index,'win' if index==number%2 else 'loss',index))
                if player=='甲' and number>1:
                    self.db.execute("INSERT INTO stat_build_cards VALUES(?,'main',1,?)",(build,number))
        self.catalog = dict(status='ready',revision='fixture')
        self.enterContext(patch.object(report,'annotate',side_effect=self.annotate))

    def annotate(self,db,rows,catalog):
        for row in rows:
            row.update(series=[self.series[row['build']]],series_status='known',
                       series_origin='fixture',series_membership={})

    def raw(self):
        rows=[dict(row) for row in self.db.execute('SELECT v.*,b.deck_type,b.classification_source,'
          'b.series_status,b.main_complete,b.extra_complete,b.side_complete,g.recorded_at,g.received_at,g.expires_at '
          'FROM stat_views v JOIN stat_builds b ON b.fingerprint=v.build JOIN stat_games g ON g.digest=v.digest')]
        self.annotate(self.db,rows,self.catalog)
        return rows

    def basis(self,series=True):
        rows=self.raw()
        if not series:
            for row in rows:
                for key in ('series','series_origin','series_membership'):row.pop(key)
        context=identity.inherit_first_game_types(self.db,rows)
        return dict(views=rows,identity=context,source_alive={'g1':True,'g2':True,'g3':True},
                    roster=dict(members=[],available=True),classification_revision=1,
                    series_reference=self.catalog,diagnostics={})

    def test_names_series_and_repeat_annotation_preserve_actual_builds(self):
        rows=self.raw();before=copy.deepcopy(rows)
        context=identity.inherit_first_game_types(self.db,rows)
        identity.inherit_first_game_types(self.db,rows,context=context)
        for row,raw in zip(rows,before):
            label='A' if row['player']=='甲' else 'B'
            self.assertEqual((row['deck_type'],row['series']),(label,['S-'+label]))
            self.assertEqual(row['classification_source_digest'],'g1')
            self.assertEqual(row['observed_deck_type'],raw['deck_type'])
            for field in ('build','outcome','first_player','player_index'):
                self.assertEqual(row[field],raw[field])

    def test_missing_conflicting_wrong_pair_unconfirmed_and_blank_g1(self):
        for case in ('missing','conflicting','pair','unconfirmed','blank'):
            with self.subTest(case=case):
                rows=self.raw();context=identity.identity_context(self.db,{'g1','g2','g3'})
                if case=='missing':rows=[r for r in rows if r['digest']!='g1']
                elif case=='conflicting':
                    rows.extend([dict(row,digest='duplicate') for row in rows if row['digest']=='g1'])
                    context['metadata']['duplicate']=('match',1,True)
                    context['pairs']['duplicate']={'甲','乙'}
                elif case=='pair':context['pairs']['g2']={'甲','丙'}
                elif case=='unconfirmed':context['metadata']['g1']=('match',1,False)
                else:
                    for row in rows:
                        if row['digest']=='g1':row.update(deck_type=None,series=[])
                identity.inherit_first_game_types(self.db,rows,context=context)
                for row in rows:
                    if row['digest']=='g2':
                        self.assertIsNone(row['deck_type'])
                        self.assertEqual(row['series'],[])

    def test_opponent_fast_and_one_side_fallback_share_g1(self):
        fast=report._report_opponents(self.db,self.basis()['views'],self.catalog,Filters(),with_series=True)
        rows=[row for row in self.basis(False)['views'] if row['digest']=='g2' and row['player']=='甲']
        fallback=report._report_opponents(self.db,rows,self.catalog,Filters(opponent_series=('S-B',)))
        labels=lambda values:{row['player']:(row['deck_type'],row['series']) for row in values}
        self.assertEqual(labels(fast['g2']),labels(fallback['g2']))
        rows[0]['classification_source_digest']=None
        self.assertTrue(all(row['deck_type'] is None for row in report._report_opponents(
          self.db,rows,self.catalog,Filters())['g2']))

    def test_report_filters_and_matrix_use_same_opponent_label(self):
        from bot.statistics_matrix import matching_views
        basis=self.basis()
        with patch.object(eligible_snapshot,'report_basis',return_value=basis), \
             patch.object(report,'series_reference',return_value=self.catalog):
            self.assertEqual(len(report._selected_rows(self.db,Path('.'),NOW,Filters())[1]),6)
            selected=report._selected_rows(self.db,Path('.'),NOW,Filters(deck_types=('A',),
              opponent_types=('B',),series=('S-A',),opponent_series=('S-B',)))[1]
        self.assertEqual({row['digest'] for row in selected},{'g1','g2','g3'})
        self.assertEqual(len(selected),3)
        self.assertEqual({other for row,other,player in matching_views(self.db,basis) if row['player']=='甲'},{'B'})

    def test_card_entry_preserves_side_game_copies_and_denominators(self):
        from bot import top100,card_identity,card_statistics,card_series
        facts={(f'g{n}',p):dict(drawn=1,used=1,used_after_draw=1) for n in (1,2,3) for p in ('甲','乙')}
        with patch.object(top100,'eligible_views',return_value=self.basis()), \
             patch.object(card_series,'reference',return_value=self.catalog), \
             patch.object(card_identity,'identity',return_value=dict(codes=[1],canonical_card=dict(code=1))), \
             patch.object(card_identity,'facts',return_value=facts):
            result=card_statistics.query(self.db,Path('.'),1,'main',NOW,
              Filters(deck_types=('A',),opponent_types=('B',),opponent_series=('S-B',)))
        self.assertEqual(result['metrics']['player_samples'],3)
        self.assertEqual(result['metrics']['small_games'],3)
        self.assertEqual(result['metrics']['evidence']['carried_samples'],2)
        self.assertEqual({row['build'] for row in result['samples']},{'甲-1','甲-2','甲-3'})

    def test_recording_default_and_both_filters_and_names(self):
        from bot import statistics_recording_filters as recordings,card_series
        with patch.object(recordings,'eligible_views',side_effect=lambda *a,**k:self.basis()), \
             patch.object(card_series,'reference',return_value=self.catalog):
            default=recordings._query(self.db,Path('.'),NOW,{})
            selected=recordings._query(self.db,Path('.'),NOW,dict(deck=['A'],opponent=['B'],
              series=['S-A'],opponent_series=['S-B']))
        self.assertEqual((default['total'],selected['total']),(6,3))
        for row in selected['samples']:
            self.assertEqual((row['deck_type'],row['opponent_deck_type']),('A','B'))
            self.assertNotIn('Side-',row['download_filename'])

    def test_snapshot_annotation_reapplies_g1_after_actual_build_series(self):
        from bot import top100,card_series,statistics_rank_scope
        anchors=dict(builds_rowid=6,exclusions=0,roster_members=[],rank_membership_version='members')
        with patch.object(top100,'eligible_views',return_value=self.basis(False)), \
             patch.object(card_series,'reference',return_value=self.catalog), \
             patch.object(card_series,'annotate',side_effect=self.annotate), \
             patch.object(statistics_rank_scope,'membership_version',return_value='members'), \
             patch.object(eligible_snapshot,'_live_state',return_value=(dict(updated_at=NOW,available=True),1)), \
             patch.object(eligible_snapshot,'_anchors',return_value=anchors):
            result=eligible_snapshot.build(self.db,Path('.'),NOW)
        for row in result['rows']:
            self.assertEqual(row['series'],['S-A' if row['player']=='甲' else 'S-B'])
            self.assertTrue(row['build'].endswith(row['digest'][1:]))

    def test_old_qualification_and_winrate_products_cannot_mix(self):
        from bot import qq_card_cache,card_winrate
        with tempfile.TemporaryDirectory() as directory:
            database=Path(directory)/'bot.sqlite3';target=eligible_snapshot.path(database)
            target.parent.mkdir(parents=True);target.touch()
            with patch.object(eligible_snapshot,'_database_file',return_value=database), \
                 patch.object(eligible_snapshot,'_readonly',return_value=sqlite3.connect(':memory:')), \
                 patch.object(eligible_snapshot,'_meta',return_value=dict(version=3)), \
                 patch.object(eligible_snapshot,'_blob',side_effect=AssertionError('old rows must not load')):
                self.assertIsNone(eligible_snapshot._load_from(self.db,NOW,Filters(),self.catalog))
        for schema,expected in ((3,False),(card_winrate.SCHEMA,True)):
            with patch.object(qq_card_cache,'_load_winrate',return_value=dict(version=qq_card_cache.VERSION,
              built_at=NOW,quality_enabled=quality_enabled(),payload=dict(schema=schema,sections={}))), \
                 patch('bot.statistics_rank_scope.membership_matches',return_value=True):
                result=qq_card_cache.winrate_get(Path('unused'),Path('.'),NOW,code=1)[0]
                self.assertEqual(result is not None,expected)

    def test_api_and_statistics_use_the_same_selector(self):
        from bot.replay_api import ReplayStore
        rows=self.raw()
        games=[dict(digest=f'g{n}',game_no=n,views=[dict(player=r['player'],deck=r['deck_type'],series=r['series'])
          for r in rows if r['digest']==f'g{n}']) for n in (1,2,3)]
        api=ReplayStore._first_game_views(games)
        expected={row['player']:row['deck_type'] for row in self.basis()['views'] if row['digest']=='g2'}
        self.assertEqual({player:row['deck'] for player,row in api.items()},expected)
