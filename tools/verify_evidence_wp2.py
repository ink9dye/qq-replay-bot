"""Run the socket tests by default. Use --skip-socket only in the offline sandbox."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import py_compile
import sys
import tempfile
import traceback
import unittest

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT.parents[1] / 'workflow-results/research-evidence/wp2'
SCHEMA = 'docs/topics/query-evidence-1.1.schema.json'
sys.path.insert(0, str(ROOT / 'tools'))
sys.dont_write_bytecode = True
from verify_evidence_wp1 import FROZEN


def lf_hash(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def changed_files():
    baseline = json.loads((ROOT / '_post_wp1_sha256.json').read_bytes())
    paths = set(baseline)
    for directory in ('bot','tests','tools','docs'):
        paths.update(f.relative_to(ROOT).as_posix() for f in (ROOT / directory).rglob('*')
                     if f.is_file() and '__pycache__' not in f.parts)
    changes = {}
    for name in sorted(paths):
        path = ROOT / name
        after = lf_hash(path) if path.is_file() else None
        if baseline.get(name) != after:
            changes[name] = dict(before=baseline.get(name), after=after)
    return changes


def scoped_imports():
    if not (ROOT / 'retention_policy.py').exists():
        from types import ModuleType
        retention = ModuleType('retention_policy')
        retention.RETENTION_DAYS = 28
        retention.RETENTION_SECONDS = 28 * 86400
        sys.modules[retention.__name__] = retention
    try:
        import ssl
    except ImportError:
        import urllib.request
        from types import SimpleNamespace
        sys.modules['ssl'] = SimpleNamespace(SSLError=type('UnavailableTLSError', (OSError,), {}))
        try:
            from bot import top100
        finally:
            del sys.modules['ssl']


class MeasuredResult(unittest.TextTestResult):
    def startTestRun(self):
        self.passed = set()
        super().startTestRun()

    def addSuccess(self, test):
        self.passed.add(test.id().rsplit('.', 1)[-1])
        super().addSuccess(test)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skip-socket', action='store_true')
    if parser.parse_args().skip_socket:
        os.environ['WP2_SKIP_SOCKET'] = '1'
    offline = os.environ.get('WP2_SKIP_SOCKET') == '1'
    os.chdir(ROOT)
    sys.path[:0] = [str(ROOT), str(ROOT / 'tests')]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    log = io.StringIO()
    stats = dict(py_compile_count=0, tests_passed=0, tests_failed=0, tests_skipped=0,
                 zero_recompute_verified=False, schema_1_1_validated=False)
    try:
        baseline = json.loads((ROOT / '_baseline_sha256.json').read_bytes())
        for name in FROZEN:
            if lf_hash(ROOT / name) != baseline[name]:
                raise ValueError('Frozen file mismatch: ' + name)
        print(f'Python {sys.version.split()[0]} | frozen LF SHA256 matched ({len(FROZEN)} files)', file=log)
        changes = changed_files()
        if lf_hash(ROOT / SCHEMA) != lf_hash(ROOT.parents[1] / SCHEMA):
            raise ValueError('Main repository schema 1.1 differs from candidate')
        manifest = dict(wp='wp2', baseline='_post_wp1_sha256.json', files=changes)
        (OUTPUT / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
        workspace_temp = ROOT / '.tmp'
        workspace_temp.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=workspace_temp) as tmp:
            old_temp = tempfile.tempdir
            tempfile.tempdir = tmp
            try:
                for name, hashes in changes.items():
                    if name.endswith('.py') and hashes['after']:
                        py_compile.compile(str(ROOT / name), cfile=str(Path(tmp) / f"{stats['py_compile_count']}.pyc"),
                                           doraise=True)
                        stats['py_compile_count'] += 1
                print('py_compile:', stats['py_compile_count'], file=log)
                scoped_imports()
                suite = unittest.defaultTestLoader.loadTestsFromName('test_query_meta_player_replay')
                out = unittest.TextTestRunner(stream=log,verbosity=2,resultclass=MeasuredResult).run(suite)
            finally:
                tempfile.tempdir = old_temp
        stats.update(tests_failed=len(out.errors)+len(out.failures), tests_skipped=len(out.skipped),
                     tests_passed=len(out.passed),
                     zero_recompute_verified='test_zero_recompute_and_indexed_read_only_sql' in out.passed,
                     schema_1_1_validated='test_schema_all_routes_ready_and_missing' in out.passed)
        if not stats['tests_failed'] and (not all((stats['schema_1_1_validated'],stats['zero_recompute_verified']))
                or not offline and 'test_8791_to_8788' not in out.passed):
            raise RuntimeError('Required acceptance checks missing')
    except Exception:
        traceback.print_exc(file=log)
        stats['tests_failed'] += 1
    print('WP2_RESULT ' + json.dumps(stats), file=log)
    content = log.getvalue()
    if offline:
        (OUTPUT / 'verify.non-socket.log').write_text(content, encoding='utf-8')
    (OUTPUT / 'verify.log').write_text(content, encoding='utf-8')
    status = 'failed' if stats['tests_failed'] else 'host_loopback_pending' if offline else 'passed'
    (OUTPUT / 'summary.json').write_text(json.dumps(dict(wp='wp2', status=status, **stats), indent=2)+'\n',
                                         encoding='utf-8')
    print(content, end='')
    return int(bool(stats['tests_failed']))


if __name__ == '__main__':
    raise SystemExit(main())
