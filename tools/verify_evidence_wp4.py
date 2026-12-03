"""Offline WP4 acceptance plus a real HTTP lifecycle on 127.0.0.1:8792."""
import argparse
import io
import json
from pathlib import Path
import py_compile
import sys
import tempfile
import traceback
import unittest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parents[1]/'workflow-results/research-evidence/wp4'
SCOPE = {'bot/replay_api.py','bot/research_sync_api.py','tools/sync_research.py',
         'tests/test_research_sync.py','tools/verify_evidence_wp4.py'}


def write(name, value):
    (OUT/name).write_text(value, encoding='utf8')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--non-socket',action='store_true')
    args = p.parse_args()
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(ROOT),str(ROOT/'tests')]
    from tools.verify_evidence_wp3 import changes, Result
    OUT.mkdir(parents=True,exist_ok=True)
    log = io.StringIO()
    counts = dict(py_compile_count=0,tests_passed=0,tests_failed=0,tests_skipped=0,
                  zero_retransfer_verified=False,zero_scan_pack_verified=False,auth_isolation_verified=False)
    loopback = 'pending'
    try:
        baseline = json.loads((ROOT/'_post_wp3_sha256.json').read_bytes())
        files = changes(baseline)
        write('manifest.json',json.dumps(dict(wp='wp4',baseline='_post_wp3_sha256.json',files=files),indent=2)+'\n')
        if set(files) != SCOPE:
            raise ValueError('unexpected source delta: '+str(sorted(set(files)^SCOPE)))
        print('LF hashes verified against WP3 for all frozen sources',file=log)
        tmp = ROOT/'.tmp'
        tmp.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=tmp) as directory:
            for f in sorted(files):
                py_compile.compile(str(ROOT/f),cfile=str(Path(directory)/(Path(f).name+'c')),doraise=True)
                counts['py_compile_count'] += 1
        import test_research_sync as tests
        def run(group):
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(group)
            result = unittest.TextTestRunner(stream=log,verbosity=2,resultclass=Result).run(suite)
            counts['tests_passed'] += len(result.passed)
            counts['tests_failed'] += len(result.errors)+len(result.failures)
            counts['tests_skipped'] += len(result.skipped)
            return result
        result = run(tests.Offline)
        for field, case in [('zero_retransfer_verified','test_zero_retransfer'),
                            ('zero_scan_pack_verified','test_zero_scan_pack'),
                            ('auth_isolation_verified','test_auth_isolation')]:
            counts[field] = case in result.passed
        write('verify.non-socket.log',log.getvalue()+'WP4_RESULT '+json.dumps(counts)+'\n')
        if not args.non_socket and result.wasSuccessful() and not result.skipped:
            result = run(tests.Loopback)
            loopback = 'winerror_10013' if result.skipped else ('passed' if result.wasSuccessful() else 'failed')
    except Exception:
        counts['tests_failed'] += 1
        traceback.print_exc(file=log)
    status = 'failed' if counts['tests_failed'] else ('passed' if loopback=='passed' else 'pending_host_loopback')
    summary = dict(wp='wp4',status=status,loopback=loopback,**counts)
    write('summary.json',json.dumps(summary,indent=2)+'\n')
    print('WP4_RESULT '+json.dumps(counts),file=log)
    content = log.getvalue()
    if args.non_socket:
        write('verify.non-socket.log',content)
    else:
        write('verify.log',content)
    print(content,end='')
    return int(status=='failed' or (not args.non_socket and status!='passed'))


if __name__ == '__main__':
    sys.exit(main())
