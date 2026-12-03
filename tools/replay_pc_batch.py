#!/usr/bin/env python3
"""One bounded PC replay batch using the existing immutable native worker."""
from __future__ import annotations
import argparse
import contextlib
import collections
import fcntl
import gzip
import hashlib
import io
import json
import multiprocessing as mp
import os
from pathlib import Path
import resource
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import time

ROOT = Path('/opt/ygobot')
sys.path.insert(0, str(ROOT))
SOURCES = ('bot/__init__.py', 'bot/replay_compat.py', 'bot/replay_native.py',
           'bot/replay_analysis.py', 'bot/precompute_state.py',
           'tools/repair_replays.py', 'tools/refresh_replay_environment.py')


def verifier_source(relative):
    """Operational worker changes must not replace a frozen verifier's inputs."""
    from bot import replay_compat
    if relative=='bot/replay_compat.py':return Path(replay_compat.__file__)
    if relative=='bot/replay_native.py':return Path(replay_compat.N.__file__)
    if relative in ('bot/replay_analysis.py','tools/repair_replays.py','tools/refresh_replay_environment.py'):
        frozen=Path(replay_compat.__file__).resolve().parents[1]/relative
        if frozen.is_file():return frozen
    return ROOT/relative


def read(p, default=None):
    try:
        p=Path(p)
        if p.is_file():return json.loads(p.read_text())
        # Settled PC evidence is stored losslessly; keep one logical report path.
        packed=p.with_name(p.name+'.gz')
        if p.parent.name=='output' and re.fullmatch(r'[0-9a-f]{64}\.json',p.name) and not packed.is_symlink():
            with gzip.open(packed,'rb') as stream:
                value=stream.read(8*1024*1024+1)
            if len(value)>8*1024*1024:raise ValueError('oversized_packed_report')
            return json.loads(value)
        return default
    except (OSError, ValueError, EOFError): return default


def write(p, v):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name+'.tmp')
    tmp.write_text(json.dumps(v, ensure_ascii=False)); os.replace(tmp, p)


def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


def cache(): return ROOT/'data/replay-compat'

def select_verifier(name=None,expected=None):
    from bot import replay_compat
    if not Path('/var/lib/ygobot-replay-pc-tools/replay-active.json').is_file():return replay_compat
    from bot.replay_runtime import bind
    header=read(batch(name)/'batch.json',{}) if name else {}
    return bind(expected or header.get('tool'))
def batch(name):
    if not name or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for c in name):
        raise ValueError('invalid_batch_name')
    return cache()/'pc-batches'/name


def lease_active(v, now=None):
    now = time.time() if now is None else now
    return bool(isinstance(v, dict) and v.get('created_at', 0) <= now < v.get('expires_at', 0)
                <= v.get('created_at', 0)+3600)


def condition():
    return 1 if lease_active(read(cache()/'pc-lease.json')) else 0


@contextlib.contextmanager
def slot(task):
    from tools import precompute_lock as lock
    from bot import precompute_state as state
    from tools.repair_replays import allowed
    lock.TASK, lock.PRIORITY = task, 'P2'
    state.enqueue(task, 'P2', lease=300)
    reason=allowed(cache(),in_worker=True)
    if reason:
        state.write(task,'blocked',priority='P2',reason=reason)
        raise RuntimeError(reason)
    with (ROOT/'data/cache/batch.lock').open('a+') as f:
        if not lock.acquire(f, timeout=30): raise RuntimeError('batch_lock_busy')
        grant=state._read(state.STATE_DIR/(task+'.json'))
        waited=grant.get('batch_waiting_since')
        reason = allowed(cache(), in_worker=True)
        if reason:
            state.write(task,'blocked',priority='P2',reason=reason,extra={'waiting_since':waited})
            raise RuntimeError(reason)
        def guard(): return allowed(cache(),in_worker=True)
        guard.advanced=False
        try: yield guard
        finally:
            state.write(task,'idle' if guard.advanced else 'blocked',priority='P2',
                        reason=None if guard.advanced else 'pc_batch_no_progress',
                        extra=None if guard.advanced else {'waiting_since':waited})


def reverse_files(root, before=None, base=None):
    base=root if base is None else base
    # Reverse directory traversal stops after the selected prefix, without a whole-library walk.
    for entry in sorted(root.iterdir(), key=lambda p:p.name, reverse=True):
        if entry.is_symlink(): continue
        rel=entry.relative_to(base).as_posix()
        if entry.is_dir():
            if before and rel>before and not before.startswith(rel+'/'): continue
            yield from reverse_files(entry,before,base)
        elif entry.suffix.lower() == '.yrp' and (not before or rel<before): yield entry


def export_sources(tool):
    """Package the exact verifier bytes whose normalized digests identify this batch."""
    from bot.replay_compat import json_hash
    signed = ('bot/replay_compat.py', 'bot/replay_native.py', 'bot/replay_analysis.py',
              'tools/repair_replays.py', 'tools/refresh_replay_environment.py')
    sources = {}
    for rel in SOURCES:
        path = verifier_source(rel)
        if path.is_symlink():
            if rel not in signed or path.resolve(strict=True) != ROOT / rel:
                raise ValueError('unexpected_verifier_source_link: ' + rel)
            path = ROOT / rel
        if not path.is_file():
            raise ValueError('missing_verifier_source: ' + rel)
        with path.open('rb') as stream:
            sources[rel] = (stream.read(), os.fstat(stream.fileno()))
    identity = {Path(rel).name: hashlib.sha256(sources[rel][0].replace(b'\r\n', b'\n')).hexdigest()
                for rel in signed}
    if json_hash(identity) != tool:
        raise ValueError('export_verifier_source_identity_changed')
    return sources


def add_export_member(tar, rel, stream, st):
    member = tarfile.TarInfo(rel)
    member.size = st.st_size
    member.mode = stat.S_IMODE(st.st_mode)
    member.mtime = st.st_mtime
    tar.addfile(member, stream)


def build_input(dest, info, candidates, inherited, available, end, guard):
    """Only committed tar offsets and their matching file digests survive a retry."""
    from bot.replay_compat import json_hash
    sources = export_sources(info['tool'])
    originals = {i['path']: i['digest'] for i in info['items']}
    selection = json_hash([info['batch'], info['tool'], info['current'], originals,
                           info.get('reuse_batch'), sorted(available)])
    stage = dest/'input.tar.part'
    checkpoint = dest/'export-work.json'
    saved = read(checkpoint, {})
    with stage.open('r+b' if stage.exists() else 'w+b') as stream:
        st = os.fstat(stream.fileno())
        inode = [st.st_dev, st.st_ino]
        offset = saved.get('offset', -1)
        resume = (saved.get('selection') == selection and saved.get('inode') == inode
                  and isinstance(offset, int) and 0 <= offset <= st.st_size and offset % 512 == 0
                  and isinstance(saved.get('files'), dict))
        done = saved['files'] if resume else {}
        stream.seek(offset if resume else 0)
        stream.truncate()
        with tarfile.open(fileobj=stream, mode='w') as tar:
            def commit():
                stream.flush()
                os.fsync(stream.fileno())
                write(checkpoint, dict(selection=selection, inode=inode, offset=stream.tell(), files=done))

            last_commit = time.monotonic()
            added = 0
            for path in candidates:
                rel = path.relative_to(ROOT).as_posix()
                if rel in done:
                    continue
                if added % 32 == 0:
                    now = time.monotonic()
                    if now >= end or guard():
                        commit()
                        return dict(state='partial', selected=len(originals), files=len(inherited)+len(done))
                    if now-last_commit >= 10:
                        commit()
                        last_commit = now
                if rel in sources:
                    data, st = sources[rel]
                    digest = hashlib.sha256(data).hexdigest()
                    add_export_member(tar, rel, io.BytesIO(data), st)
                else:
                    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as source:
                        st = os.fstat(source.fileno())
                        if not stat.S_ISREG(st.st_mode):
                            raise ValueError('non_regular_export_member: ' + rel)
                        digest = hashlib.file_digest(source, 'sha256').hexdigest()
                        if rel in originals and originals[rel] != digest:
                            raise ValueError('selected_replay_changed: ' + rel)
                        if digest not in available:
                            source.seek(0)
                            add_export_member(tar, rel, source, st)
                            after = os.fstat(source.fileno())
                            if (after.st_size, after.st_ctime_ns) != (st.st_size, st.st_ctime_ns):
                                raise ValueError('source_changed_during_export: ' + rel)
                done[rel] = digest
                added += 1
                guard.advanced = True
            info['files'] = {**inherited, **done}
            write(dest/'batch.json', info)
            header = dest/'batch.json'
            with header.open('rb') as stream_header:
                add_export_member(tar, header.relative_to(ROOT).as_posix(), stream_header, os.fstat(stream_header.fileno()))
        stream.flush()
        os.fsync(stream.fileno())
    archive = dest/'input.tar'
    result = dict(state='ready', selected=len(originals), files=len(info['files']),
                  bytes=stage.stat().st_size, archive_sha256=sha(stage), identity=json_hash(info), at=time.time())
    os.replace(stage, archive)
    write(dest/'export.json', result)
    checkpoint.unlink(missing_ok=True)
    guard.advanced = True
    return result


def export(name, limit, budget, reuse=None):
    from bot.replay_compat import tool_version, json_hash
    from tools.repair_replays import reusable
    dest = batch(name); dest.mkdir(parents=True, exist_ok=True)
    end = time.monotonic()+budget
    with slot('replay-pc-export') as guard:
        info = read(dest/'batch.json')
        current = read(cache()/'current.json')
        ready = read(dest/'export.json')
        if ready:
            archive = dest/'input.tar'
            if (not info or ready['identity'] != json_hash(info) or ready['bytes'] != archive.stat().st_size
                    or ready['archive_sha256'] != sha(archive)):
                raise ValueError('issued_export_changed')
            return ready
        previous = read(batch(reuse)/'batch.json') if reuse else {}
        if reuse:
            receipt = read(batch(reuse)/'returned/verified.json')
            if not receipt or receipt['identity'] != json_hash(previous):
                raise ValueError('reuse_not_verified')
        prefixes = tuple('data/replay-compat/'+p+'/' for p in [current['target'], *current['sources']])
        inherited = {rel: digest for rel,digest in previous.get('files', {}).items() if rel.startswith(prefixes)}
        if info is None:
            info = dict(batch=name, current=current, tool=tool_version(), items=[], files={})
            if reuse:
                info['reuse_batch']=reuse
                info['next_cursor']=previous.get('next_cursor') or previous['items'][-1]['path'].removeprefix('data/replays/')
        if info['current'] != current or info['tool'] != tool_version() or info.get('reuse_batch') != reuse:
            raise ValueError('export_identity_changed')
        target=read(cache()/current['target']/'manifest.json')
        target.update(mapping_version=current['mapping_version'],mapping_entries=current['mapping_entries'])
        attempt_key=json_hash([target['version'],current['mapping_version'],info['tool'],current['sources']])
        selected = {i['digest'] for i in info['items']}
        plan=read(dest/'plan.json',{})
        planned=[ROOT/item['path'] for item in plan.get('items',[])]
        complete_plan=bool(planned) and {i['digest'] for i in plan['items']}<=selected
        packing = any((dest/file).exists() for file in ('input.tar', 'input.tar.part', 'export-work.json'))
        entries=iter(()) if packing or complete_plan else iter(planned) if planned else reverse_files(ROOT/'data/replays',info.get('next_cursor'))
        for p in entries:
            if len(info['items']) >= limit: break
            if time.monotonic() >= end or guard(): break
            if not planned:
                info['next_cursor']=p.relative_to(ROOT/'data/replays').as_posix();guard.advanced=True
            if p.stat().st_size > 2*1024*1024: continue
            digest = sha(p)
            prior_result=read(cache()/'results'/(digest+'.json'),{})
            if digest in selected or (not planned and prior_result and prior_result.get('reason') not in ('worker_memory_budget','worker_crash')
                                      and reusable(prior_result,target,attempt_key,time.time())): continue
            selected.add(digest)
            info['items'].append(dict(path=p.relative_to(ROOT).as_posix(), digest=digest))
            guard.advanced=True
        else:
            if not packing: info['scan_finished']=not bool(planned)
        write(dest/'batch.json', info)
        if (planned and len(selected)<len({i['digest'] for i in plan['items']})) or (not info['items'] and not info.get('scan_finished')):
            return dict(state='partial',selected=len(info['items']),reason='selection_budget')
        candidates = [ROOT/p for p in SOURCES]
        candidates += [cache()/p for p in ('current.json','mappings.json','identity-history.json')
                       if (cache()/p).is_file()]
        for relative in [current['target'], *current['sources']]:
            envroot = cache()/relative
            # Environment directories contain only immutable cards/scripts/core and manifest.
            prefix=envroot.relative_to(ROOT).as_posix()+'/'
            pinned={rel:digest for rel,digest in inherited.items() if rel.startswith(prefix)}
            if pinned:
                env=read(envroot/'manifest.json')
                if sha(envroot/'manifest.json')!=pinned[prefix+'manifest.json'] or sha(env['engine_path'])!=env['engine']:
                    raise ValueError('immutable_environment_changed')
            else: candidates += sorted(p for p in envroot.rglob('*') if p.is_file())
        candidates += [ROOT/i['path'] for i in info['items']]
        available=set(read(dest/'available.json',[]))
        if reuse:
            available.update(digest for rel,digest in previous['files'].items() if '/environments/' in rel)
        return build_input(dest, info, candidates, inherited, available, end, guard)


def verify_input(name, reuse=None):
    from bot.replay_compat import json_hash, tool_version
    info = read(batch(name)/'batch.json')
    pinned={}
    if reuse:
        previous=read(batch(reuse)/'batch.json'); receipt=read(batch(reuse)/'verified.json')
        if not receipt or receipt['identity']!=json_hash(previous): raise ValueError('local_reuse_not_verified')
        pinned=previous['files']
    if tool_version() != info['tool']: raise ValueError('actual_tool_mismatch')
    for rel, digest in info['files'].items():
        if pinned.get(rel)==digest and rel.startswith(('data/replay-compat/environments/','data/replays/')): continue
        # The PC can load a frozen side-by-side replay core while shared data stays in ROOT.
        # Verify the file actually imported by this process, whose hash also determines tool_version().
        if rel=='bot/replay_compat.py':
            from bot import replay_compat
            actual=Path(replay_compat.__file__)
        else:actual=ROOT/rel
        if sha(actual) != digest: raise ValueError('actual_file_mismatch:'+rel)
    for rel in [info['current']['target'], *info['current']['sources']]:
        env = read(cache()/rel/'manifest.json')
        if Path(env['root']) != cache()/rel: raise ValueError('environment_root_mismatch')
        if sha(env['engine_path']) != env['engine']: raise ValueError('actual_engine_mismatch')
        body = {k:env[k] for k in ('cards','scripts','engine','databases')}
        if json_hash(body) != env['version']: raise ValueError('environment_version_mismatch')
        for p, digest in env['databases'].items():
            rel=(Path(env['root'])/p).relative_to(ROOT).as_posix()
            if pinned.get(rel)!=digest and sha(Path(env['root'])/p) != digest: raise ValueError('actual_database_mismatch')
        scripts={}
        for directory in ('script','expansions/script'):
            for script in (Path(env['root'])/directory).glob('*.lua'):
                scripts[script.name]=info['files'][script.relative_to(ROOT).as_posix()]
        if scripts!=env['scripts']: raise ValueError('actual_scripts_mismatch')
    mappings = read(cache()/'mappings.json')
    if mappings['version'] != info['current']['mapping_version']:
        raise ValueError('actual_mapping_mismatch')
    receipt = dict(identity=json_hash(info), tool=tool_version(), verified_files=len(info['files']),
                   engine=read(cache()/info['current']['target']/'manifest.json')['engine'], at=time.time())
    write(batch(name)/'verified.json', receipt)
    return receipt


def checked_record(record, info, target, item, copy):
    from bot.replay_compat import compatible, GOOD
    if record.get('digest') != item['digest'] or record.get('tool') != info['tool']:
        raise ValueError('record_identity_mismatch')
    if record.get('engine') != target['engine'] or record.get('target_version') != target['version']:
        raise ValueError('record_environment_mismatch')
    if record.get('mapping_version') != info['current']['mapping_version']:
        raise ValueError('record_mapping_mismatch')
    if record.get('status') not in ('passed','repaired','pending','failed'):
        raise ValueError('invalid_record_status')
    dependencies=record.get('dependencies')
    if (dependencies and (not isinstance(dependencies,dict) or not compatible(record,target))) or (
            not dependencies and record['status']!='pending'):
        raise ValueError('record_dependencies_mismatch')
    if record['status'] == 'passed' and record.get('original',{}).get('playback') not in GOOD:
        raise ValueError('passed_without_native_success')
    if record['status'] == 'repaired':
        playback_only=record.get('acceptance')=='native_playback'
        reports = ([record.get('verification',{})] if playback_only else
                   [record.get('reference',{}).get('report',{}),record.get('translation',{}),record.get('verification',{})])
        if any(r.get('playback') not in GOOD for r in reports): raise ValueError('native_recheck_missing')
        if len({r['playback'] for r in reports})!=1 or any(
                r.get('responses_consumed')!=r.get('responses_total') for r in reports):
            raise ValueError('native_completion_mismatch')
        if len({r.get('semantic_sha256') for r in reports}) != 1 or not reports[0].get('semantic_sha256'):
            raise ValueError('semantic_recheck_mismatch')
        if not playback_only and reports[1].get('trace_sha256') != reports[2].get('trace_sha256'):
            raise ValueError('response_recheck_mismatch')
        if playback_only and not reports[0].get('trace_sha256'):raise ValueError('native_trace_missing')
        if not copy.is_file() or sha(copy) != record.get('copy_sha256'):
            raise ValueError('copy_hash_mismatch')
        if record.get('mapping_scope')=='per_replay_semantic_proof':
            from tools.repair_replays import identity_candidates, identity_key
            evidence=record.get('identity_candidates',{})
            if '_identity_history' not in target:target['_identity_history']=read(cache()/'identity-history.json',{})
            history=target['_identity_history']
            index=target.get('_identity_index')
            if index is None:
                index=collections.defaultdict(dict)
                for key,value in target.get('identities',{}).items():
                    if int(key)<100000000:index[(identity_key(value['identity']),tuple(value['face'][1:]))][key]=value
                target['_identity_index']=index
            relevant={}
            for value in evidence.values():relevant.update(index.get((value['identity'],tuple(value['face'][1:])),{}))
            proposed,expected=identity_candidates({int(k) for k in evidence},history,dict(identities=relevant),{})
            if not proposed or expected!=evidence or any(record.get('mapping',{}).get(str(k),record.get('mapping',{}).get(k))!=v for k,v in proposed.items()):
                raise ValueError('identity_evidence_mismatch')
            if playback_only:return
            checks=record.get('source_checks',[])
            if sorted(c.get('environment') for c in checks)!=sorted(info['current']['sources'][-3:]):
                raise ValueError('historical_source_proof_missing')
            good=[c['report'] for c in checks if c.get('report',{}).get('playback') in GOOD]
            reference=record.get('reference',{}).get('report',{})
            if not good or any(any(c.get(k)!=reference.get(k) for k in ('playback','semantic_sha256','trace_sha256','responses_consumed','responses_total')) for c in good):
                raise ValueError('historical_sources_disagree')


def child(job):
    # Each fork has a new Core/duel, bounded memory and a process-level CPU deadline.
    resource.setrlimit(resource.RLIMIT_AS, (1024**3,1024**3))
    resource.setrlimit(resource.RLIMIT_CPU, (105,106))
    os.nice(10)
    from tools.repair_replays import worker
    worker(job)


def run(name, workers, budget, limit, deadline=None):
    with (cache()/'pc-run.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        return _run(name,workers,budget,limit,deadline)


def _run(name, workers, budget, limit, deadline=None):
    from bot.replay_compat import atomic_json, json_hash, _card_database
    dest=batch(name); info=read(dest/'batch.json')
    receipt=read(dest/'verified.json')
    if not receipt or receipt['identity'] != json_hash(info): raise ValueError('verify_input_first')
    current=info['current']; target=read(cache()/current['target']/'manifest.json')
    target.update(mapping_version=current['mapping_version'],mapping_entries=current['mapping_entries'])
    _card_database(target['root'],target['version'])
    key=json_hash([target['version'],current['mapping_version'],info['tool'],current['sources']])
    out=dest/'output'; out.mkdir(exist_ok=True); (cache()/'build').mkdir(exist_ok=True)
    todo=[i for i in info['items'] if not (out/(i['digest']+'.json')).exists()]
    if deadline is not None: budget=min(budget,deadline-time.time()-10)
    if budget<=0: raise ValueError('pc_lease_expired')
    end=time.monotonic()+budget; active={}; started=completed=0; reported=0
    try:
        while active or (todo and started < limit and time.monotonic()<end):
            if (cache()/'pc-stop').exists():end=min(end,time.monotonic())
            while todo and len(active)<workers and started<limit and time.monotonic()<end:
                item=todo.pop(0); digest=item['digest']; job=cache()/'build'/(digest+'.json')
                Path(str(job)+'.result').unlink(missing_ok=True)
                (cache()/'build'/(digest+'.yrp')).unlink(missing_ok=True)
                atomic_json(job,dict(cache=str(cache()),path=str(ROOT/item['path']),digest=digest,
                                    current=current,timeout=12,attempt_key=key))
                process=mp.get_context('fork').Process(target=child,args=(job,)); process.start()
                active[digest]=(process,time.monotonic(),job,item); started+=1
            for digest,(process,at,job,item) in list(active.items()):
                if process.is_alive() and time.monotonic()-at<105 and time.monotonic()<end: continue
                if process.is_alive(): process.terminate(); process.join(2)
                if process.is_alive(): process.kill()
                process.join(); exit_code=process.exitcode; process.close()
                record=read(str(job)+'.result')
                if not record and time.monotonic()<end:
                    record=dict(digest=digest,tool=info['tool'],engine=target['engine'],target_version=target['version'],
                                mapping_version=current['mapping_version'],attempt_key=key,status='pending',
                                dependencies={},reason='worker_timeout' if time.monotonic()-at>=105 else 'worker_crash',
                                exit_code=exit_code,checked_at=time.time(),retry_after=time.time()+86400)
                if record:
                    try:
                        copy=cache()/'build'/(digest+'.yrp')
                        checked_record(record,info,target,item,copy)
                        if record['status']=='repaired': os.replace(copy,out/(digest+'.yrp'))
                        write(out/(digest+'.json'),record); completed+=1
                        (dest/'errors'/(digest+'.json')).unlink(missing_ok=True)
                    except ValueError as exc:
                        write(dest/'errors'/(digest+'.json'),dict(error=str(exc),at=time.time()))
                else: write(dest/'errors'/(digest+'.json'),dict(error='worker_crash_or_timeout',at=time.time()))
                del active[digest]
            if active: time.sleep(.05)
            if completed>=reported+50:
                write(dest/'run.json',dict(examined=len(list(out.glob('*.json'))),at=time.time()))
                reported=completed
    finally:
        for process,_,_,_ in active.values():
            if process.is_alive(): process.terminate()
            process.join(2)
            if process.is_alive(): process.kill(); process.join()
    counts={}
    reasons=collections.Counter()
    for p in out.glob('*.json'):
        row=read(p);status=row['status']; counts[status]=counts.get(status,0)+1
        if status in ('pending','failed'):reasons[row.get('reason','native_failed')]+=1
    summary=dict(examined=sum(counts.values()),selected=len(info['items']),counts=counts,
                 errors=len(list((dest/'errors').glob('*.json'))),budget_exhausted=time.monotonic()>=end,
                 stopped=(cache()/'pc-stop').exists(),unresolved_reasons=dict(reasons),at=time.time())
    write(dest/'run.json',summary)
    return summary


def pack(name):
    dest=batch(name)
    with tarfile.open(dest/'output.tar','w') as tar:
        for p in [dest/'verified.json',dest/'run.json',*sorted((dest/'output').iterdir())]:
            tar.add(p,arcname=p.relative_to(dest),recursive=False)
    return dict(bytes=(dest/'output.tar').stat().st_size,sha256=sha(dest/'output.tar'))


def compact_import_books(state):
    from bot.replay_compat import json_hash
    books=state.setdefault('pc_imported',{})
    for name,old in list(books.items()):
        if not isinstance(old,dict) or old.get('format')==2 or not all(isinstance(v,str) for v in old.values()):continue
        info=read(batch(name)/'batch.json')
        if not info:continue
        mask=0
        for index,item in enumerate(info['items']):
            if item['digest'] in old:mask|=1<<index
        books[name]=dict(format=2,bits=hex(mask),published=len(old),identity=json_hash(info),
                         return_sha=read(batch(name)/'returned/receive-state.json',{}).get('archive_sha256'))
    return books


def production_source(item):
    """Bind the digest to a live original; bounded same-minute rename recovery only."""
    declared=ROOT/item['path'];digest=item['digest']
    if declared.is_file():return (declared,None) if sha(declared)==digest else (None,'production_source_digest_changed')
    prefix=re.match(r'^\S+ \d{2}-\d{2} ',declared.name)
    if prefix and declared.parent.is_dir():
        checked=0
        for index,path in enumerate(declared.parent.iterdir()):
            if index>=1024 or checked>=8:break
            if path.is_symlink() or not path.name.startswith(prefix.group()) or path.suffix.lower()!='.yrp':continue
            try:
                if not path.is_file() or path.stat().st_size>2*1024*1024:continue
                checked+=1
                if sha(path)==digest:return path,None
            except FileNotFoundError:continue
    return None,'production_source_missing'


def import_results(name, budget, active_guard=None, priority_digests=()):
    from bot.replay_compat import tool_version,json_hash,compatible
    dest=batch(name);returned=dest/'returned'
    end=time.monotonic()+budget; imported=skipped=0
    with (slot('replay-pc-import') if active_guard is None else contextlib.nullcontext(active_guard)) as guard:
        if read(cache()/'progress.json',{}).get('pc_imported',{}).get(name,{}).get('retired_at'):
            raise ValueError('batch_source_window_expired')
        info=read(dest/'batch.json');receipt=read(returned/'verified.json')
        if not receipt or receipt['identity']!=json_hash(info) or receipt['tool']!=tool_version():
            raise ValueError('return_attestation_mismatch')
        current=read(cache()/'current.json'); target=read(cache()/current['target']/'manifest.json')
        target.update(mapping_version=current['mapping_version'],mapping_entries=current['mapping_entries'])
        # No result is relabelled when the actual environment changed.
        if any(current.get(k)!=info['current'].get(k) for k in ('target','sources','mapping_version','mapping_entries')) or sha(target['engine_path'])!=receipt['engine']:
            raise ValueError('production_identity_changed')
        state=read(cache()/'progress.json')
        legacy=state.get('pc_imported',{}).get(name,{})
        if legacy and legacy.get('format')!=2:
            for digest,signature in legacy.items():
                if json_hash(read(returned/'output'/(digest+'.json')))!=signature:raise ValueError('return_changed_on_retry')
        books=compact_import_books(state)
        book=books.setdefault(name,dict(format=2,bits='0x0',published=0,identity=json_hash(info),return_sha=None))
        if book['identity']!=json_hash(info):raise ValueError('input_changed_on_retry')
        archive=read(returned/'receive-state.json',{}).get('archive_sha256')
        if book['return_sha'] and archive and book['return_sha']!=archive:raise ValueError('return_changed_on_retry')
        if archive:book['return_sha']=archive
        mask=int(book['bits'],16)
        rejected=int(book.get('rejected_bits','0x0'),16)
        rejected_rows=read(dest/'rejected.json',{})
        positions={item['digest']:index for index,item in enumerate(info['items'])}
        if len(positions)!=len(info['items']):raise ValueError('duplicate_input_digest')
        write(cache()/'progress.json',state)
        def reject(item,reason):
            nonlocal mask,rejected
            bit=1<<positions[item['digest']]
            rejected_rows[item['digest']]=dict(path=item['path'],reason=reason,at=time.time())
            write(dest/'rejected.json',rejected_rows)
            mask|=bit;rejected|=bit
            book.update(bits=hex(mask),rejected_bits=hex(rejected))
            write(cache()/'progress.json',state)
            guard.advanced=True
        items=sorted(info['items'],key=lambda item:item['digest'] not in priority_digests) if priority_digests else info['items']
        for item in items:
            if time.monotonic()>=end or guard(): break
            digest=item['digest'];bit=1<<positions[digest]
            if rejected&bit:skipped+=1;continue
            record=read(returned/'output'/(digest+'.json'))
            if not record:
                reject(item,'returned_result_missing');continue
            accounted=bool(mask&bit)
            resultpath=cache()/'results'/(digest+'.json'); previous=read(resultpath,{})
            if accounted:
                if previous.get('pc_batch')==name:
                    if not archive and {k:v for k,v in previous.items() if k not in ('pc_batch','production_source_path')}!=record:raise ValueError('return_changed_on_retry')
                    skipped+=1;continue
                # Accounted before manifest publication: finish the interrupted publish below.
                if previous.get('checked_at',0)>record['checked_at']: skipped+=1; continue
            if not accounted and (previous.get('checked_at',0)>record['checked_at'] or
                    previous.get('status') in ('passed','repaired') and compatible(previous,target)):
                mask|=bit;book['bits']=hex(mask);write(cache()/'progress.json',state)
                skipped+=1;continue
            copy=returned/'output'/(digest+'.yrp')
            try:checked_record(record,info,target,item,copy)
            except (ValueError,KeyError,TypeError) as error:
                reject(item,'returned_record_rejected: '+str(error)[:200]);continue
            try:
                source,error=production_source(item)
                if error:reject(item,error);continue
            except FileNotFoundError:
                reject(item,'production_source_missing');continue
            if record['status']=='repaired':
                copies=cache()/'copies'; copies.mkdir(exist_ok=True)
                temporary=copies/(digest+'.pc.tmp'); shutil.copyfile(copy,temporary)
                os.replace(temporary,copies/(digest+'.yrp'))
            if not accounted:
                counts=state['counts']; old=previous.get('status')
                if old in counts: counts[old]-=1
                counts[record['status']]=counts.get(record['status'],0)+1
                state['processed']+=1;mask|=bit;book['bits']=hex(mask);book['published']+=1;state['updated_at']=time.time()
                if source!=ROOT/item['path']:book['renamed']=book.get('renamed',0)+1
                write(cache()/'progress.json',state)
            record=dict(record,pc_batch=name)
            if source!=ROOT/item['path']:record['production_source_path']=source.relative_to(ROOT).as_posix()
            write(resultpath,record); imported+=1
            guard.advanced=True
        else:
            guard.advanced=True  # Fully examined duplicate returns are a completed batch.
            if info.get('scan_finished'):
                state.setdefault('first_sweep_finished_at',time.time())
                write(cache()/'progress.json',state)
        report=dict(imported=imported,skipped=skipped,accounted=book['published'],settled=mask.bit_count(),
                    rejected=rejected.bit_count(),renamed_sources=book.get('renamed',0),at=time.time(),counts=state['counts'])
        write(dest/'import.json',report)
        return report


def settled_batch(name, now=None):
    """Storage maintenance shares the importer's actual settlement contract."""
    from bot.replay_compat import json_hash
    now=time.time() if now is None else now
    dest=batch(name)
    if dest.is_symlink() or not dest.is_dir():return None
    lease=read(cache()/'pc-lease.json',{})
    if lease.get('batch')==name and lease_active(lease,now):return None
    progress=read(cache()/'progress.json',{})
    book=progress.get('pc_imported',{}).get(name,{})
    info=read(dest/'batch.json',{})
    report=read(dest/'import.json',{})
    receipt=read(dest/'returned/verified.json',{})
    run=read(dest/'returned/run.json',{})
    items=info.get('items',[]);count=len(items)
    if (not count or book.get('format')!=2 or int(book.get('bits','0x0'),16)!=(1<<count)-1
            or report.get('settled')!=count or run.get('selected')!=count
            or run.get('examined')!=count or run.get('errors')!=0 or run.get('stopped')
            or receipt.get('identity')!=book.get('identity')
            or receipt.get('identity')!=json_hash(info)):
        return None
    usage=shutil.disk_usage(ROOT/'data')
    hours=.25 if usage.used*100/usage.total>=80 else 24
    if now-report.get('at',now)<hours*3600:return None
    return info,book,report,progress


def compact_batch_evidence(name, deadline, guard, *, apply=True, limit=8192, settled=None):
    """Gzip settled reports without changing a byte of their logical evidence."""
    result=dict(compressed=0,reclaimed_bytes=0)
    if time.monotonic()>=deadline or guard():return result
    if settled is None:settled=settled_batch(name)
    if not settled:return result
    output=batch(name)/'returned/output'
    if output.is_symlink() or not output.is_dir():return result
    uids={0,(ROOT/'data').stat().st_uid}
    def stamp(value):
        return (value.st_dev,value.st_ino,value.st_size,value.st_mtime_ns,value.st_ctime_ns,
                value.st_mode,value.st_uid,value.st_nlink)
    for path in sorted(output.glob('*.json')):
        if result['compressed']>=limit or time.monotonic()>=deadline or guard():break
        if not re.fullmatch(r'[0-9a-f]{64}\.json',path.name):continue
        temporary=path.with_name(path.name+'.gz.'+str(os.getpid())+'.tmp')
        try:
            before=path.lstat()
            if (not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or before.st_uid not in uids
                    or before.st_mode&0o022 or not 0<before.st_size<=8*1024*1024):continue
            with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),'rb') as source:
                if stamp(os.fstat(source.fileno()))!=stamp(before):continue
                data=source.read(8*1024*1024+1)
            if len(data)!=before.st_size:continue
            packed=gzip.compress(data,compresslevel=1,mtime=0)
            if len(packed)>=len(data):continue
            # Check the exact bytes once before removing the only plain copy.
            if gzip.decompress(packed)!=data:raise ValueError('evidence_compression_mismatch')
            if not apply:
                result['compressed']+=1;continue
            with temporary.open('xb') as stream:stream.write(packed)
            os.chmod(temporary,before.st_mode&0o777)
            os.chown(temporary,before.st_uid,before.st_gid)
            compressed=path.with_name(path.name+'.gz')
            os.replace(temporary,compressed)
            lease=read(cache()/'pc-lease.json',{})
            if ((lease.get('batch')==name and lease_active(lease)) or guard()
                    or stamp(path.lstat())!=stamp(before)):continue
            path.unlink()
            result['compressed']+=1
            result['reclaimed_bytes']+=max(0,before.st_blocks*512-compressed.stat().st_blocks*512)
            guard.advanced=True
        except (OSError,ValueError,EOFError):
            continue
        finally:
            temporary.unlink(missing_ok=True)
    return result


def claim(name):
    from bot import precompute_state
    if read(cache()/'progress.json',{}).get('pc_imported',{}).get(name,{}).get('retired_at'):
        raise ValueError('batch_source_window_expired')
    value=read(cache()/'pc-lease.json',{})
    if lease_active(value) and value.get('batch')!=name: raise ValueError('another_pc_batch_owns_lease')
    now=time.time(); value=dict(batch=name,created_at=now,expires_at=now+3600)
    write(cache()/'pc-lease.json',value)
    subprocess.run(['chown','ygo:ygo',str(cache()/'pc-lease.json')],check=True)
    subprocess.run(['systemctl','stop','ygobot-replay-compat.service'],check=True,capture_output=True)
    precompute_state.write('replay-compat','idle',priority='P2',reason='pc_lease')
    return value


def install_input(name, archive, metadata, reuse):
    with (cache()/'pc-run.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        return _install_input(name,archive,metadata,reuse)


def _install_input(name, archive, metadata, reuse):
    from bot.replay_compat import json_hash
    meta=read(metadata)
    if sha(archive)!=meta['archive_sha256']: raise ValueError('input_transport_hash_mismatch')
    with tarfile.open(archive) as tar:
        info_name='data/replay-compat/pc-batches/'+name+'/batch.json'
        info=json.load(tar.extractfile(info_name))
        if json_hash(info)!=meta['identity']: raise ValueError('input_manifest_identity_mismatch')
        allowed=set(info['files'])|{info_name}
        for member in tar.getmembers():
            if not member.isfile() or member.name not in allowed or not (ROOT/member.name).resolve().is_relative_to(ROOT):
                raise ValueError('unexpected_input_member')
        tar.extractall(ROOT,filter='data')
    previous=read(batch(reuse)/'batch.json') if reuse else {}
    inventory={digest:ROOT/rel for rel,digest in previous.get('files',{}).items() if '/environments/' in rel}
    for rel,digest in info['files'].items():
        p=ROOT/rel
        if not p.exists():
            p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(inventory[digest],p)
    return verify_input(name,reuse)


def receive(name, archive, budget=90, active_guard=None):
    dest=batch(name)/'returned';dest.mkdir(exist_ok=True,parents=True)
    until=time.monotonic()+budget
    with (slot('replay-pc-import') if active_guard is None else contextlib.nullcontext(active_guard)) as guard:
        archive=Path(archive)
        def stamp():
            s=archive.stat();return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]
        before=stamp();state=read(dest/'receive-state.json',{});index=read(dest/'receive-index.json',{})
        cached=(state.get('archive_stamp')==before and index.get('archive_stamp')==before
                and state.get('archive_sha256') and state['archive_sha256']==index.get('archive_sha256'))
        if cached:
            digest=state['archive_sha256'];members=index['members']
        else:
            digest=sha(archive)
            if stamp()!=before:raise ValueError('archive_changed_during_receive')
            members=[]
            with tarfile.open(archive) as tar:
                for member in tar.getmembers():
                    if not member.isfile() or not (dest/member.name).resolve().is_relative_to(dest) or not (
                        member.name in ('verified.json','run.json') or member.name.startswith('output/')):
                        raise ValueError('unexpected_return_member')
                    members.append(dict(name=member.name,size=member.size,offset=member.offset_data))
            write(dest/'receive-index.json',dict(archive_sha256=digest,archive_stamp=before,members=members))
        if state.get('archive_sha256')!=digest:mask=0
        elif state.get('format')==2:mask=int(state.get('bits','0x0'),16)
        else:
            old=set(state.get('members',[]));mask=sum(1<<i for i,m in enumerate(members) if m['name'] in old)
        mask&=(1<<len(members))-1
        def checkpoint():write(dest/'receive-state.json',dict(format=2,archive_sha256=digest,archive_stamp=before,bits=hex(mask)))
        with archive.open('rb') as source:
            for i,member in enumerate(members):
                if mask&(1<<i):continue
                if time.monotonic()>=until or guard():break
                path=dest/member['name'];size=member['size'];offset=member['offset']
                if not path.resolve().is_relative_to(dest) or not (member['name'] in ('verified.json','run.json') or member['name'].startswith('output/')) or min(size,offset)<0 or size+offset>before[2]:
                    raise ValueError('unexpected_return_member')
                path.parent.mkdir(exist_ok=True,parents=True);temporary=path.with_name(path.name+'.receiving')
                source.seek(offset);remaining=size
                with temporary.open('wb') as output:
                    while remaining:
                        block=source.read(min(1024*1024,remaining))
                        if not block:raise ValueError('truncated_return_member')
                        output.write(block);remaining-=len(block)
                os.replace(temporary,path);mask|=1<<i;guard.advanced=True
                if mask.bit_count()%32==0:checkpoint()
        if stamp()!=before:raise ValueError('archive_changed_during_receive')
        checkpoint()
        return dict(received=mask.bit_count()==len(members),members=mask.bit_count())


def deliver(name,archive,budget):
    end=time.monotonic()+budget
    with slot('replay-pc-import') as guard:
        result=receive(name,archive,max(0,end-time.monotonic()),guard)
        if result['received']:
            result.update(import_results(name,max(0,end-time.monotonic()),guard))
        return result


def migration_plan(name, reuse, budget):
    from bot.replay_compat import compatible
    from tools.repair_replays import files_after
    dest=batch(name);dest.mkdir(parents=True,exist_ok=True);end=time.monotonic()+budget
    with slot('replay-pc-export') as guard:
        plan=read(dest/'plan.json')
        current=read(cache()/'current.json'); target=read(cache()/current['target']/'manifest.json')
        target.update(mapping_version=current['mapping_version'],mapping_entries=current['mapping_entries'])
        if plan is None:
            previous=read(batch(reuse)/'batch.json')
            wanted=[]
            for p in (cache()/'results').glob('*.json'):
                row=read(p,{})
                if row.get('status') in ('passed','repaired'):wanted.append(p.stem)
            plan=dict(items=previous['items'][:],wanted=wanted,scan_cursor=None,
                      ceiling=read(cache()/'progress.json')['cursor'],next_cursor=previous.get('next_cursor') or previous['items'][-1]['path'].removeprefix('data/replays/'))
        found={i['digest'] for i in plan['items']};needed=set(plan['wanted'])-found
        for p,cursor in files_after(ROOT/'data/replays',plan['scan_cursor']):
            if cursor>plan['ceiling'] or not needed:break
            if time.monotonic()>=end or guard():break
            digest=sha(p);plan['scan_cursor']=cursor
            if digest in needed:
                plan['items'].append(dict(path=p.relative_to(ROOT).as_posix(),digest=digest));needed.remove(digest)
            guard.advanced=True
        plan['missing_good']=sorted(needed);plan['ready']=not needed
        write(dest/'plan.json',plan)
        return dict(ready=plan['ready'],selected=len(plan['items']),missing_good=len(needed))


def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=('condition','export','verify','run','pack','import','lease','release','claim','install','receive','deliver','plan'))
    p.add_argument('--batch',default='pc-20261201-01'); p.add_argument('--budget',type=float,default=120)
    p.add_argument('--limit',type=int,default=1000); p.add_argument('--workers',type=int,default=4)
    p.add_argument('--reuse-batch');p.add_argument('--archive');p.add_argument('--metadata');p.add_argument('--deadline',type=float)
    args=p.parse_args()
    if args.action not in ('claim','release','condition','status'):
        select_verifier(getattr(args,'batch',None))
    if args.action=='condition': sys.exit(condition())
    if args.action=='lease':
        now=time.time(); write(cache()/'pc-lease.json',dict(batch=args.batch,created_at=now,expires_at=now+3600))
        result=dict(lease='active',expires_at=now+3600)
    elif args.action=='release':
        value=read(cache()/'pc-lease.json',{})
        if value.get('batch')!=args.batch: raise ValueError('not_lease_owner')
        value['expires_at']=0; write(cache()/'pc-lease.json',value); result=dict(lease='released')
    elif args.action=='claim': result=claim(args.batch)
    elif args.action=='plan': result=migration_plan(args.batch,args.reuse_batch,args.budget)
    elif args.action=='install':result=install_input(args.batch,args.archive,args.metadata,args.reuse_batch)
    elif args.action=='receive':result=receive(args.batch,args.archive,args.budget)
    elif args.action=='deliver':result=deliver(args.batch,args.archive,args.budget)
    elif args.action=='export': result=export(args.batch,args.limit,args.budget,args.reuse_batch)
    elif args.action=='verify': result=verify_input(args.batch,args.reuse_batch)
    elif args.action=='run': result=run(args.batch,max(1,min(args.workers,4)),args.budget,args.limit,args.deadline)
    elif args.action=='pack': result=pack(args.batch)
    else: result=import_results(args.batch,args.budget)
    print(json.dumps(result),flush=True)


if __name__=='__main__': main()
