import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from bot import statistics_quality as quality, qq_winrate_basis, qq_card_cache, card_winrate


class QualityFlagTests(unittest.TestCase):
    def test_background_defaults_and_explicit_qq_web_configuration(self):
        with tempfile.TemporaryDirectory() as directory:
            base=Path(directory)
            (base/'data').mkdir()
            (base/'config.json').write_text(json.dumps(dict(statistics=dict(quality_filter=dict(enabled=True)))))
            with patch.object(quality,'_CONFIGURED',False),patch.object(quality,'_ENABLED',False):
                self.assertTrue(quality.enabled(base/'data/bot.sqlite3'))
                quality.enable(False)
                self.assertFalse(quality.enabled(base/'data/bot.sqlite3'))

    def test_basis_and_card_archives_reject_different_quality_or_missing_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            database=Path(directory)/'bot.sqlite3'
            target=qq_winrate_basis.path(database)
            target.parent.mkdir(parents=True);target.touch()
            meta=dict(version=qq_winrate_basis.VERSION,scope=['200','200'],built_at=900,quality_enabled=True)
            payload=dict(meta=meta,rows=[dict(expires_at=2000)],popular=[])
            loaded=dict(path=str(target),stamp=target.stat().st_mtime_ns,payload=payload)
            with patch.object(qq_winrate_basis,'_LOADED',loaded),patch.object(quality,'_ENABLED',False), \
                 patch.object(quality,'_CONFIGURED',True),patch('bot.statistics_rank_scope.membership_matches',return_value=True):
                self.assertIsNone(qq_winrate_basis.load(database,1000))
                quality.enable(True)
                self.assertIsNotNone(qq_winrate_basis.load(database,1000))
                item=dict(version=qq_card_cache.VERSION,built_at=900,quality_enabled=True,
                          payload=dict(schema=card_winrate.SCHEMA,sections={}))
                with patch.object(qq_card_cache,'_load_winrate',return_value=item):
                    self.assertIsNotNone(qq_card_cache.winrate_get(database,database.parent,1000,code=1)[0])
                    quality.enable(False)
                    self.assertIsNone(qq_card_cache.winrate_get(database,database.parent,1000,code=1)[0])
                    item.pop('quality_enabled')
                    self.assertIsNone(qq_card_cache.winrate_get(database,database.parent,1000,code=1)[0])
