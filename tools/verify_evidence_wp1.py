"""Run WP1 offline acceptance from the candidate root with Python 3.12."""
import hashlib
import json
import os
from pathlib import Path
import py_compile
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PY_FILES = (
    'bot/query_api.py', 'bot/query_core.py', 'bot/statistics_portal.py',
    'bot/query_evidence.py', 'bot/query_card_profile.py', 'tools/precompute_qq_card.py',
    'tests/test_query_card_profile.py', 'tools/verify_evidence_wp1.py',
)
LEGACY = ('test_query_evidence', 'test_query_evidence_route')
FROZEN = ('docs/topics/query-evidence.schema.json', 'bot/card_winrate.py', 'bot/service.py',
          'tests/test_query_evidence.py', 'tests/test_query_evidence_route.py')


def main():
    os.chdir(ROOT)
    sys.path[:0] = [str(ROOT), str(ROOT / 'tests')]
    sys.dont_write_bytecode = True
    workspace_temp = ROOT / '.tmp'
    workspace_temp.mkdir(exist_ok=True)
    # The scoped candidate omits the repository-root retention_policy.py.
    # Only import-time constants are needed by these handlers (tests/test_retention_policy.py).
    if not (ROOT / 'retention_policy.py').exists():
        from types import ModuleType
        retention = ModuleType('retention_policy')
        retention.RETENTION_DAYS = 28
        retention.RETENTION_SECONDS = 28 * 86400
        sys.modules[retention.__name__] = retention
        print('Fixture: omitted root retention_policy import, using frozen 28-day constants.')
    try:
        import ssl
    except ImportError:
        # The restricted Windows runtime cannot initialize OpenSSL. Store initializes
        # top100's real SQLite schema; that module uses ssl only to classify TLS errors.
        import urllib.request
        from types import SimpleNamespace
        sys.modules['ssl'] = SimpleNamespace(SSLError=type('UnavailableTLSError', (OSError,), {}))
        try:
            from bot import top100
        finally:
            del sys.modules['ssl']
        print('Fixture: top100 TLS exception type only; loopback uses real plain HTTP.')
    baseline = json.loads((ROOT / '_baseline_sha256.json').read_bytes())
    for path in FROZEN:
        digest = hashlib.sha256((ROOT / path).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
        if digest != baseline[path]:
            raise ValueError(f'Frozen baseline mismatch: {path}')
    print(f'Python {sys.version.split()[0]} | frozen LF SHA256 matched ({len(FROZEN)} files)', flush=True)
    with tempfile.TemporaryDirectory(dir=workspace_temp) as scratch:
        tempfile.tempdir = scratch
        for i, path in enumerate(PY_FILES):
            py_compile.compile(str(ROOT / path), cfile=str(Path(scratch) / f'{i}.pyc'), doraise=True)
        print(f'py_compile: {len(PY_FILES)} files', flush=True)
        loader = unittest.defaultTestLoader
        runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout)
        legacy = runner.run(loader.loadTestsFromNames(LEGACY))
        modern = runner.run(loader.loadTestsFromName('test_query_card_profile'))
        tempfile.tempdir = None
    failed = sum(len(r.failures) + len(r.errors) for r in (legacy, modern))
    skipped = len(legacy.skipped) + len(modern.skipped)
    legacy_ok = legacy.wasSuccessful() and not legacy.skipped and legacy.testsRun > 0
    modern_ok = modern.wasSuccessful() and not modern.skipped and modern.testsRun > 0
    stats = dict(py_compile_count=len(PY_FILES), tests_passed=legacy.testsRun + modern.testsRun - failed - skipped,
                 tests_failed=failed, tests_skipped=skipped, legacy_1_0_passed=legacy_ok,
                 zero_recompute_verified=modern_ok, schema_1_1_validated=modern_ok)
    print('WP1_RESULT ' + json.dumps(stats), flush=True)
    return 0 if legacy_ok and modern_ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
