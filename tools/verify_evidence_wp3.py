"""Verify WP3 offline and write reproducible evidence relative to the accepted WP2 tree."""
import hashlib
import io
import json
from pathlib import Path
import py_compile
import sys
import tempfile
import traceback
import unittest

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT.parents[1] / 'workflow-results/research-evidence/wp3'
SCHEMA = 'docs/topics/query-evidence-1.1.schema.json'
FROZEN = ('docs/topics/query-evidence.schema.json', 'bot/card_winrate.py', 'bot/service.py',
          'bot/replay_analysis.py', 'tools/repair_replays.py')
SCOPE = {SCHEMA, 'bot/query_evidence.py', 'bot/research_manifest.py', 'tools/publish_research_manifest.py',
         'tools/precompute_query_cache.py', 'tests/test_research_manifest.py', 'tools/verify_evidence_wp3.py'}


def lf(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def write_json(name, value):
    (OUTPUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


def changes(baseline):
    names = {s for s in baseline if '__pycache__' not in Path(s).parts}
    for folder in ('bot', 'tools', 'tests', 'docs'):
        names.update(p.relative_to(ROOT).as_posix() for p in (ROOT/folder).rglob('*')
                     if '__pycache__' not in p.parts and p.is_file())
    result = {}
    for name in sorted(names):
        path = ROOT/name
        current = lf(path) if path.is_file() else None
        if baseline.get(name) != current:
            result[name] = dict(before=baseline.get(name), after=current)
    return result


class Result(unittest.TextTestResult):
    def startTestRun(self):
        super().startTestRun()
        self.passed = set()

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.add(test.id().rsplit('.', 1)[-1])


def main():
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(ROOT), str(ROOT/'tests')]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    tmp = ROOT/'.tmp'
    tmp.mkdir(exist_ok=True)
    log = io.StringIO()
    files = {}
    counters = dict(py_compile_count=0, tests_passed=0, tests_failed=0, tests_skipped=0,
                    schema_1_1_validated=False, readonly_sqlite_verified=False)
    try:
        baseline = json.loads((ROOT/'_post_wp2_sha256.json').read_bytes())
        for name in FROZEN:
            actual = lf(ROOT/name)
            if actual != baseline[name]:
                raise ValueError('frozen baseline mismatch: '+name)
            print(f'frozen {name} {actual}', file=log)
        files = changes(baseline)
        write_json('manifest.json', dict(wp='wp3', baseline='_post_wp2_sha256.json', files=files))
        if files.keys() - SCOPE:
            raise ValueError('unexpected source changes: '+str(sorted(files.keys()-SCOPE)))
        if (ROOT/SCHEMA).read_bytes() != (ROOT.parents[1]/SCHEMA).read_bytes():
            raise ValueError('main repository schema differs from candidate')
        with tempfile.TemporaryDirectory(dir=tmp) as scratch:
            for name in files:
                if name.endswith('.py'):
                    py_compile.compile(str(ROOT/name), cfile=str(Path(scratch)/(str(counters['py_compile_count'])+'.pyc')),
                                       doraise=True)
                    counters['py_compile_count'] += 1
                    print('py_compile '+name, file=log)
        suite = unittest.defaultTestLoader.loadTestsFromName('test_research_manifest')
        out = unittest.TextTestRunner(stream=log, verbosity=2, resultclass=Result).run(suite)
        counters.update(tests_passed=len(out.passed), tests_failed=len(out.errors)+len(out.failures),
                        tests_skipped=len(out.skipped),
                        schema_1_1_validated='test_schema_positive_and_negative' in out.passed,
                        readonly_sqlite_verified='test_rollback_and_readonly_sqlite' in out.passed)
    except Exception:
        traceback.print_exc(file=log)
        counters['tests_failed'] += 1
    passed = (counters['schema_1_1_validated'] and counters['readonly_sqlite_verified']
              and not counters['tests_failed'] and not counters['tests_skipped'])
    exit_code = int(not passed)
    summary = dict(wp='wp3', status='passed' if passed else 'failed', command='python tools/verify_evidence_wp3.py',
                   exit_code=exit_code, **counters, files_changed=list(files), production_load_status='pending_window',
                   notes=['Offline fixtures. Backup date comes from the completed producer archive.',
                          'Baseline paging covers the replay index, backups and published statistics. Code and environments require explicit version registration.'])
    write_json('summary.json', summary)
    print('WP3_RESULT '+json.dumps(counters), file=log)
    content = log.getvalue()
    (OUTPUT/'verify.log').write_text(content, encoding='utf-8')
    print(content, end='')
    return exit_code


if __name__ == '__main__':
    raise SystemExit(main())
