"""Validate the WP5 candidate, previous package hash chain and release inventory."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import py_compile
import re
import sys
import tempfile
import traceback
import unittest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parents[1]/'workflow-results/research-evidence'
sys.path[:0] = [str(ROOT), str(ROOT/'tests'), str(ROOT/'tools')]
sys.dont_write_bytecode = True
from tools.verify_evidence_wp1 import FROZEN
from tools.verify_evidence_wp2 import scoped_imports

PY_FILES = ('tools/evidence_client.py','tools/build_d0_pack.py','tools/verify_evidence_wp5.py',
            'tests/test_evidence_wp5.py')
DOCS = tuple('docs/topics/'+p for p in ('QUERY_API.md','REPLAY_RESEARCH_ROADMAP_20261126.md',
                                        'evidence-openapi-1.1.json','evidence-tools-1.1.json'))
NATIVE_FIELDS = ('playback','result','winner','win_reason','first_player','turns','responses_consumed',
                 'events','players','environment_fingerprint')


def read(path):
    return json.loads(path.read_bytes())


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
        except BaseException:
            f.close()
            tmp.unlink()
            raise
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def save(path, value):
    atomic(path,(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())


def compare_native_replay_record(expected, actual):
    """Return mismatch paths. Preserve list order and JSON types; two absent fields never match."""
    differences = []
    def compare(a,b,path):
        if type(a) is not type(b):
            differences.append(path)
        elif isinstance(a,dict):
            for k in sorted(a.keys()|b.keys()):
                if k == 'analyzed_at':
                    continue
                if k not in a or k not in b:
                    differences.append(path+'/'+k)
                else:
                    compare(a[k],b[k],path+'/'+k)
        elif isinstance(a,list):
            if len(a)!=len(b):
                differences.append(path+'/length')
            for i,(left,right) in enumerate(zip(a,b)):
                compare(left,right,path+'/'+str(i))
        elif a!=b:
            differences.append(path)
    for k in NATIVE_FIELDS:
        if k not in expected or k not in actual:
            differences.append('/'+k)
        else:
            compare(expected[k],actual[k],'/'+k)
    for doc in (expected,actual):
        players = doc.get('players')
        if not isinstance(players,list) or len(players)!=2 or not all(isinstance(p,dict)
                and isinstance(p.get('main'),list) and isinstance(p.get('used_cards'),list) for p in players):
            differences.append('/players')
        if not isinstance(doc.get('events'),list):
            differences.append('/events')
        fp = doc.get('environment_fingerprint')
        for role in ('engine','database','script'):
            if not isinstance(fp,dict) or not re.fullmatch('[0-9a-f]{64}',str(fp.get(role,''))):
                differences.append('/environment_fingerprint/'+role)
    return sorted(set(differences))


def native_check(folder):
    if folder is None:
        return 'pending_authorized_sample'
    expected, actual = [read(folder/name) for name in ('expected.json','actual.json')]
    if expected.get('environment_fingerprint') != actual.get('environment_fingerprint'):
        return 'pending_authorized_sample'
    if (not re.fullmatch('[0-9a-f]{64}',str(expected.get('digest','')))
            or actual.get('digest')!=expected['digest'] or any(
                d.get('result_source')!='native_replay' or d.get('playback')!='completed' for d in (expected,actual))):
        raise ValueError('sample lacks matching completed native replay identity')
    diff = compare_native_replay_record(expected, actual)
    if diff:
        raise ValueError('native replay differences: '+', '.join(diff))
    return 'passed'


def tracked(path):
    return '__pycache__' not in Path(path).parts and not path.endswith('.pyc')


def snapshot(path):
    return {k:v for k,v in read(path).items() if tracked(k)}


def delta(before,after):
    return {k:dict(before=before.get(k),after=after.get(k)) for k in sorted(before.keys()|after.keys())
            if before.get(k)!=after.get(k)}


def verify_chain():
    baseline = snapshot(ROOT/'_baseline_sha256.json')
    previous = baseline
    for n in range(1,5):
        folder = OUT/f'wp{n}'
        summary, manifest = read(folder/'summary.json'),read(folder/'manifest.json')
        if (summary['wp'],summary['status'],summary['exit_code']) != (f'wp{n}','passed',0):
            raise ValueError(f'unaccepted WP{n}')
        after = snapshot(ROOT/f'_post_wp{n}_sha256.json')
        if (manifest['wp']!=f'wp{n}' or manifest['files']!=delta(previous,after)
                or {k for k in summary['files_changed'] if tracked(k)}!=set(manifest['files'])):
            raise ValueError(f'WP{n} manifest hash chain mismatch')
        previous = after
    current = {}
    for directory in ('bot','docs','tests','tools'):
        for path in (ROOT/directory).rglob('*'):
            name = path.relative_to(ROOT).as_posix()
            if tracked(name) and path.is_file():
                current[name] = hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    changes = delta(previous,current)
    if set(changes)!=set(PY_FILES+DOCS):
        raise ValueError('unexpected WP5 file set: '+str(set(changes)^set(PY_FILES+DOCS)))
    for name in FROZEN:
        if current[name]!=baseline[name]:
            raise ValueError('frozen baseline mismatch: '+name)
    for name in DOCS:
        if (ROOT/name).read_bytes() != (ROOT.parents[1]/name).read_bytes():
            raise ValueError('main documentation mismatch: '+name)
    files = delta(baseline,current)
    # WP2's host snapshot also recorded five generated bytecode files. Account
    # for the archived hashes separately from its deployable manifest.
    original = read(ROOT/'_baseline_sha256.json')
    for name,expected in read(ROOT/'_post_wp4_sha256.json').items():
        if not tracked(name):
            actual = hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
            if actual != expected:
                raise ValueError('archived host bytecode changed: '+name)
            if original.get(name) != actual:
                files[name] = dict(before=original.get(name),after=actual)
    return changes,files


def runbook(files):
    groups = {name:dict(action=action,files={}) for name,action in (
        ('channel_a_web_collector','获准低峰窗口重启 ygo-web 和 ygo-collector，验 8791→8788 双跳及正常录制。'),
        ('channel_b_producer','research_manifest.enabled 默认关闭；生产者按批次启动，无主进程重启。'),
        ('channel_b_replay_api','获准窗口重启 ygo-replay-api，核对独立 research:read 与发布水位。'),
        ('local_wsl_ai_tools','本机工具、测试与契约；在 WSL 或候选根目录运行。'))}
    producer = {'bot/research_manifest.py','tools/precompute_query_cache.py','tools/publish_research_manifest.py'}
    for name,change in files.items():
        if not tracked(name):
            group = 'local_wsl_ai_tools'
        elif name in producer:
            group = 'channel_b_producer'
        elif name in ('bot/replay_api.py','bot/research_sync_api.py'):
            group = 'channel_b_replay_api'
        elif (name.startswith('bot/') or name=='tools/precompute_qq_card.py'
              or name=='docs/topics/query-evidence-1.1.schema.json'):
            group = 'channel_a_web_collector'
        else:
            group = 'local_wsl_ai_tools'
        groups[group]['files'][name] = change
    return dict(baseline='_baseline_sha256.json',hash='SHA-256 after CRLF to LF',
                local_archive_only=['__pycache__/*.pyc (recorded by WP2; omit from deployment)'],production_load_status='pending_window',
                groups=groups,dependencies=['B API imports bot/research_manifest.py and bot/query_evidence.py; stage shared schema and modules before loading.'],
                qq_deferred='QQ/NapCat 观察期至 2026-12-06；QQ 进程加载另立窗口，日期届满不自动发布。',
                rollback=['窗口前核对线上 LF SHA，备份已有文件、权限、配置、开关及服务版本；有漂移先对账。',
                          '停用 research_manifest.enabled，暂停同步；保留游标、已归档材料与生产数据。',
                          '按本清单逆序恢复被替换的文件与权限；仅对 before=null 且摘要匹配的新发布文件撤回。',
                          '恢复原开关，在授权窗口重载受影响的 ygo-replay-api、ygo-web 和 ygo-collector。',
                          '核对备份 SHA、旧 1.0 只读链、网页与录制健康；本机还原工具版本，QQ 继续单独签收。'])


class Counted(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.passed = set()

    def addSuccess(self,test):
        self.passed.add(test.id().split('.')[-1])
        super().addSuccess(test)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--native-sample-dir',type=Path)
    args = p.parse_args()
    log = io.StringIO()
    stats = dict(py_compile_count=0,tests_passed=0,tests_failed=0,tests_skipped=0,openapi_tools_aligned=False,
                 d0_deterministic_and_sanitized=False,wp1_to_wp4_verified=False,
                 native_replay_sample_check='pending_authorized_sample')
    folder = OUT/'wp5'
    ok = False
    try:
        changes,release = verify_chain()
        stats['wp1_to_wp4_verified'] = True
        print('WP1–WP4 manifest chain, frozen baseline and both documentation copies verified.',file=log)
        scoped_imports()
        (ROOT/'.tmp').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as tmp:
            old = tempfile.tempdir
            tempfile.tempdir = tmp
            try:
                for i,name in enumerate(PY_FILES):
                    py_compile.compile(str(ROOT/name),cfile=str(Path(tmp)/f'{i}.pyc'),doraise=True)
                    stats['py_compile_count'] += 1
                suite = unittest.defaultTestLoader.loadTestsFromName('test_evidence_wp5')
                run = unittest.TextTestRunner(stream=log,verbosity=2,resultclass=Counted).run(suite)
            finally:
                tempfile.tempdir = old
        stats.update(tests_passed=len(run.passed),tests_failed=len(run.errors)+len(run.failures),
                     tests_skipped=len(run.skipped),
                     openapi_tools_aligned='test_contracts' in run.passed,
                     d0_deterministic_and_sanitized={'test_citations_and_determinism','test_privacy',
                           'test_budget','test_missing_material'}<=run.passed)
        if any(t.id().split('.')[-1] != 'test_real_8791_8788_d0' or '10013' not in why for t,why in run.skipped):
            raise ValueError('unexpected skipped test')
        if run.wasSuccessful() and stats['openapi_tools_aligned'] and stats['d0_deterministic_and_sanitized']:
            stats['native_replay_sample_check'] = native_check(args.native_sample_dir)
            save(OUT/'RELEASE_RUNBOOK.json',runbook(release))
            save(folder/'manifest.json',dict(wp='wp5',baseline='_post_wp4_sha256.json',files=changes))
            ok = True
    except Exception:
        traceback.print_exc(file=log)
    exit_code = 0 if ok else 1
    status = 'passed' if ok and not stats['tests_skipped'] else 'pending_host_loopback' if ok else 'failed'
    summary = dict(wp='wp5',status=status,exit_code=exit_code,command='python tools/verify_evidence_wp5.py',
                   **stats,production_load_status='pending_window')
    save(folder/'summary.json',summary)
    result = 'WP5_RESULT '+json.dumps(summary,ensure_ascii=False,separators=(',',':'))
    transcript = log.getvalue()+result+'\n'
    atomic(folder/('verify.non-socket.log' if stats['tests_skipped'] or not ok else 'verify.log'),transcript.encode())
    print(transcript,end='')
    return exit_code


if __name__=='__main__':
    raise SystemExit(main())
