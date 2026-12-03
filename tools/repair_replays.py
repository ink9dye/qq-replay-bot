#!/usr/bin/env python3
"""Single-slot bounded replay sweeps. A crashed or blocked replay never loses earlier results."""
from __future__ import annotations

import argparse
import gc
import json
import multiprocessing
from functools import lru_cache
import os
import resource
import subprocess
import struct
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot import precompute_state
from bot.replay_compat import (GOOD, N, atomic_json, compatible, equivalent, json_hash,
                               native_replay as _native_replay, patch_replay, read_json, sha, tool_version, _card_database)

TASK = 'replay-compat'


def compact(report):
    return {k: v for k, v in report.items() if k not in ('events', 'draws', 'signals', 'trace', 'final_field','description_texts')} | {
        'semantic_sha256': json_hash({k: report.get(k) for k in
            ('events', 'draws', 'signals', 'winner', 'win_reason', 'first_player', 'final_field')}),
        'trace_sha256': json_hash(report.get('trace', [])), 'last_prompts': report.get('trace', [])[-2:]}


@lru_cache(maxsize=1)
def _environment(path):
    return read_json(Path(path))


def native_replay(*args, **kwargs):
    # A Core owns ctypes callbacks bound to itself. Collect those cycles between
    # duels, and keep card databases only for the duel actually being played.
    # The frozen verifier, its fingerprints and its report stay unchanged.
    _card_database.cache_clear()
    gc.collect()
    try:
        return _native_replay(*args, **kwargs)
    finally:
        _card_database.cache_clear()
        gc.collect()


def identity_key(value):
    # Fullwidth ASCII is a spelling variation; retain all other identity characters.
    return value.translate({code: code-0xfee0 for code in range(0xff01,0xff5f)}) if value else value


def identity_candidates(codes, history, target, mapping):
    """Propose identities only; effect-version differences still require whole-replay proof."""
    proposed, evidence = dict(mapping), {}
    for code in sorted(codes):
        if code < 100000000 or code in proposed: continue
        variants = history.get(str(code), [])
        if not variants:return None, {'code': code, 'reason': 'historical_identity_missing'}
        # face[0] is the engine's set/archetype identifier, not a printed card attribute.
        identities = {(identity_key(v.get('identity')), tuple(v.get('face', [])[1:])) for v in variants}
        if len(identities) != 1: return None, {'code': code, 'reason': 'historical_identity_ambiguous'}
        identity, face = next(iter(identities))
        if not identity: return None, {'code': code, 'reason': 'historical_identity_missing'}
        choices = [int(k) for k, v in target.get('identities', {}).items()
                   if int(k) < 100000000 and identity_key(v['identity']) == identity and tuple(v['face'][1:]) == face]
        if len(choices) != 1: return None, {'code': code, 'reason': 'formal_identity_missing' if not choices else 'formal_identity_not_unique'}
        proposed[code] = choices[0]
        evidence[str(code)] = dict(identity=identity, face=variants[0]['face'],formal_face=target['identities'][str(choices[0])]['face'],formal=choices[0],
                                   history_sha256=json_hash(variants))
    return proposed, evidence


def sources_agree(references):
    if not references: return False
    first = references[0][1]
    return all(equivalent(first, row) and first['trace'] == row['trace'] for _, row in references)


def worker(job_path):
    job=read_json(job_path)
    previous_limit=resource.getrlimit(resource.RLIMIT_AS)
    try:
        if job.get('memory_limit_bytes'):
            limit=job['memory_limit_bytes']
            if previous_limit[1]!=resource.RLIM_INFINITY:limit=min(limit,previous_limit[1])
            resource.setrlimit(resource.RLIMIT_AS,(limit,previous_limit[1]))
        return _worker(job_path)
    except MemoryError as error:
        resource.setrlimit(resource.RLIMIT_AS,previous_limit)
        # Drop the failing frame before writing a small, truthful deferral.
        error.__traceback__=None
        _card_database.cache_clear();_environment.cache_clear();gc.collect()
        atomic_json(str(job_path)+'.result',dict(digest=job['digest'],tool=tool_version(),
            engine=job['engine'],target_version=job['target_version'],
            mapping_version=job['current']['mapping_version'],attempt_key=job['attempt_key'],
            checked_at=time.time(),source_path=job['path'],status='pending',
            reason='worker_memory_budget',retry_after=0,memory_limit_bytes=job.get('memory_limit_bytes')))


def _worker(job_path):
    job = read_json(job_path)
    cache, source = Path(job['cache']), Path(job['path'])
    digest, current = job['digest'], job['current']
    target = dict(_environment(str(cache / current['target'] / 'manifest.json')))
    target['mapping_version'] = current['mapping_version']
    target['mapping_entries'] = current.get('mapping_entries', {})
    record = dict(digest=digest, tool=tool_version(), engine=target['engine'],
                  mapping_version=current['mapping_version'], target_version=target['version'],
                  attempt_key=job['attempt_key'], checked_at=time.time(), status='pending',
                  retry_after=time.time()+86400, source_path=str(source),acceptance='native_playback')
    pending_copy = cache / 'build' / (digest + '.yrp')
    try:
        if sha(source.read_bytes()) != digest: raise ValueError('source_changed_before_replay')
        prior=job.get('preserve_copy')
        if prior:
            preserved=Path(prior['path'])
            if sha(preserved.read_bytes())!=prior['sha256']:raise ValueError('preserved_copy_changed')
            final=native_replay(preserved,target,timeout=job['timeout'],capture_trace=True)
            record.update(verification=compact(final),dependencies=final['dependencies'],mapping_dependencies={})
            if final['playback'] in GOOD:
                pending_copy.write_bytes(preserved.read_bytes())
                record.update(status='repaired',copy_sha256=sha(pending_copy.read_bytes()),preserved_copy=True)
            else:record['reason']='preserved_copy_no_longer_playable'
            if sha(source.read_bytes())!=digest:record.update(status='pending',reason='source_changed_after_replay')
            atomic_json(str(job_path)+'.result',record);return
        raw = native_replay(source, target, timeout=job['timeout'])
        record['original'] = compact(raw)
        record['dependencies'] = raw['dependencies']
        original_cards = set(raw['dependencies'].get('cards', {}))
        try:
            parsed = N.parse_replay(source)
            original_cards.update(str(c) for deck in parsed.main+parsed.extra for c in deck)
        except (OSError, ValueError, N.ReplayError, struct.error):
            pass
        record['mapping_dependencies'] = {code: current.get('mapping_entries', {}).get(code)
                                          for code in original_cards if int(code) >= 100000000}
        if raw['playback'] in GOOD:
            record['status'] = 'passed'
        elif raw['playback'] == 'failed':
            replay = N.parse_replay(source)
            codes = {c for deck in replay.main + replay.extra for c in deck}
            mappings = read_json(cache / 'mappings.json', {})
            mapping = {int(k): v for k, v in mappings.get('mappings', {}).items() if int(k) in codes}
            record['mapping'] = mapping
            record['conflicts'] = {k: v for k, v in mappings.get('conflicts', {}).items() if int(k) in codes}
            fallback = any(c>=100000000 and c not in mapping for c in codes) or bool(record['conflicts'])
            references = []
            if fallback:
                candidate, evidence = identity_candidates(codes, read_json(cache/'identity-history.json', {}), target, mapping)
                record['identity_candidates'] = evidence
                if candidate and candidate != mapping:
                    mapping = candidate
                    record['mapping'] = mapping
                    record['mapping_scope'] = 'per_replay_semantic_proof'
                    record['source_checks'] = []
            if not fallback or candidate is not None:
                record['replacements']=patch_replay(source,pending_copy,mapping)
                direct=native_replay(pending_copy,target,timeout=job['timeout'],capture_trace=True)
                record['direct_playback']=compact(direct)
                if direct['playback'] in GOOD:
                    record.update(status='repaired',dependencies=direct['dependencies'],verification=compact(direct),copy_sha256=sha(pending_copy.read_bytes()))
                    record.pop('reason',None)
                    if sha(source.read_bytes())!=digest:record.update(status='pending',reason='source_changed_after_replay')
                    atomic_json(str(job_path)+'.result',record);return
            if fallback and record.get('mapping_scope')=='per_replay_semantic_proof':
                for relative in reversed(current['sources'][-3:]):
                    old_env=_environment(str(cache/relative/'manifest.json'))
                    old=native_replay(source,old_env,mapping=mapping,timeout=job['timeout'],capture_trace=True)
                    del old_env
                    record['source_checks'].append(dict(environment=relative,report=compact(old)))
                    if old['playback'] in GOOD:references.append((relative,old))
                if not sources_agree(references):
                    record['reason']='historical_sources_disagree' if references else 'no_playable_historical_source';references=[]
            if fallback and not references:
                record.setdefault('reason','no_unambiguous_verified_mapping')
                unsupported=any('缺少' in w for w in raw.get('warnings',[]))
                record['status']='failed' if record['reason']=='no_unambiguous_verified_mapping' and not record['conflicts'] and not unsupported else 'pending'
            else:
                if not fallback:
                    record['source_checks'] = []
                    for relative in reversed(current['sources'][-3:]):
                        old_env = _environment(str(cache / relative / 'manifest.json'))
                        old = native_replay(source, old_env, mapping=mapping,
                                            timeout=job['timeout'], capture_trace=True)
                        del old_env
                        record['source_checks'].append(dict(environment=relative,report=compact(old)))
                        if old['playback'] in GOOD:
                            references.append((relative, old)); break
                    if not references:record['reason']='no_playable_historical_source'
                for relative, old in references[:1]:
                    record['reference'] = dict(environment=relative, report=compact(old))
                    record['replacements'] = patch_replay(source, pending_copy, mapping)
                    translated = native_replay(pending_copy, target, mapping=mapping, reference=old,
                                               timeout=job['timeout'], capture_trace=True)
                    record['translation'] = compact(translated)
                    if not equivalent(old, translated):
                        record['reason'] = 'translation_semantics_not_proven'
                        break
                    responses = [bytes.fromhex(t['response']) for t in translated['trace']]
                    record['changed_responses'] = [dict(operation=i+1, old=a.hex(), new=b.hex())
                        for i, (a, b) in enumerate(zip(replay.responses, responses)) if a != b]
                    patch_replay(source, pending_copy, mapping, responses)
                    final = native_replay(pending_copy, target, timeout=job['timeout'], capture_trace=True)
                    record['verification'] = compact(final)
                    if equivalent(old, final) and final['trace'] == translated['trace']:
                        record.update(status='repaired', dependencies=final['dependencies'],
                                      copy_sha256=sha(pending_copy.read_bytes()))
                    else:
                        record['reason'] = 'written_copy_failed_semantic_recheck'
                    break
        else:
            record['reason'] = 'unsupported_or_inconclusive'
        if sha(source.read_bytes()) != digest:
            record.update(status='pending', reason='source_changed_after_replay')
    except MemoryError:
        raise
    except Exception as exc:
        record.update(status='pending', reason=type(exc).__name__+': '+str(exc)[:350])
    atomic_json(str(job_path)+'.result', record)


def allowed(cache, *, in_worker=False):
    if (Path(cache) / 'disabled').exists(): return 'disabled'
    if precompute_state.foreground_busy(): return 'foreground_busy'
    if not in_worker and precompute_state.waiting_higher_priority('P2', task=TASK): return 'higher_priority_waiting'
    from bot.eligible_snapshot import resource_state
    return resource_state('refresh')


def files_after(root, cursor):
    """Walk only the remaining subtrees, in a stable directory/file order."""
    cursor_dir, cursor_file = cursor if cursor else ('', '')
    for directory, dirs, files in os.walk(root):
        relative = Path(directory).relative_to(root).as_posix()
        relative = '' if relative == '.' else relative
        dirs[:] = sorted(d for d in dirs if not (Path(directory)/d).is_symlink()
                         and (not cursor_dir or (relative+'/'+d).strip('/') >= cursor_dir
                              or cursor_dir.startswith((relative+'/'+d).strip('/')+'/')))
        if relative < cursor_dir: continue
        for name in sorted(files):
            if relative == cursor_dir and name <= cursor_file: continue
            path = Path(directory) / name
            if path.suffix.lower() == '.yrp' and not path.is_symlink():
                yield path, [relative, name]


def reusable(record, target, attempt_key, now):
    if record.get('status') in ('passed', 'repaired'):
        return compatible(record, target)
    if record.get('reason')=='worker_memory_budget' or (record.get('reason')=='worker_crash' and record.get('memory_limit_bytes')):
        return record.get('attempt_key')==attempt_key
    return record.get('attempt_key') == attempt_key and now < record.get('retry_after', 0)


def worker_memory_limit():
    """Derive a child address-space ceiling from this unit's remaining memory."""
    try:
        relative=next(row.split(':',2)[2].strip() for row in Path('/proc/self/cgroup').read_text().splitlines()
                      if row.startswith('0::'))
        group=Path('/sys/fs/cgroup')/relative.lstrip('/')
        maximum=(group/'memory.max').read_text().strip()
        if maximum=='max':return None  # PC workers keep their existing limits.
        remaining=int(maximum)-int((group/'memory.current').read_text())-16*1024*1024
        return max(1,remaining)
    except (OSError,ValueError,StopIteration):return None


def run_batch(root, *, budget=120, limit=100, scan_limit=1000, timeout=12):
    root = Path(root)
    cache = root / 'data/replay-compat'
    cache.mkdir(parents=True, exist_ok=True)
    until = time.monotonic()+budget
    precompute_state.enqueue(TASK, 'P2', lease=900)
    # Admission owns fairness; keep waiting live instead of exiting before it.
    reason = allowed(cache, in_worker=True)
    if reason:
        precompute_state.write(TASK, 'blocked', priority='P2', reason=reason)
        return dict(state='blocked', reason=reason)
    from tools import precompute_lock
    precompute_lock.TASK, precompute_lock.PRIORITY = TASK, 'P2'
    with (root/'data/cache/batch.lock').open('a+') as lock:
        if not precompute_lock.acquire(lock, timeout=min(60, max(0, until-time.monotonic()))):
            item = precompute_state._read(precompute_state.STATE_DIR / (TASK+'.json'))
            return dict(state='blocked', reason=item.get('reason', 'batch_lock_busy'))
        grant = precompute_state._read(precompute_state.STATE_DIR / (TASK+'.json'))
        waited_since = grant.get('batch_waiting_since')
        reason = allowed(cache, in_worker=True)
        if reason:
            precompute_state.write(TASK, 'blocked', priority='P2', reason=reason,
                                   extra={'waiting_since': waited_since})
            return dict(state='blocked', reason=reason)
        current = read_json(cache/'current.json')
        # Initialization/refresh are guarded by the same slot and batch budget as replays.
        if not current or time.time()-current.get('refresh_attempt_at', current.get('refreshed_at', 0)) > 86400:
            if current:
                current['refresh_attempt_at'] = time.time()
                atomic_json(cache/'current.json', current)
            command = [sys.executable, str(Path(__file__).with_name('refresh_replay_environment.py')),
                       '--root', str(root)]
            if not current and (cache/'seed/target').is_dir():
                command += ['--target-seed',str(cache/'seed/target'),'--extra-source',str(cache/'seed/legacy')]
            else:
                command += ['--refresh']
            with (cache/'environment-refresh.log').open('w') as log:
                refresh = subprocess.Popen(command, stdout=log, stderr=log)
                interrupted = None
                while refresh.poll() is None:
                    interrupted = allowed(cache, in_worker=True)
                    if time.monotonic() >= until or interrupted:
                        interrupted = interrupted or 'batch_budget'
                        refresh.terminate()
                        try: refresh.wait(timeout=2)
                        except subprocess.TimeoutExpired: refresh.kill(); refresh.wait()
                        break
                    time.sleep(.5)
                atomic_json(cache/'environment-attempt.json',dict(
                    at=time.time(), exit_code=refresh.returncode, interrupted=interrupted,
                    ready=(cache/'current.json').is_file()))
            current = read_json(cache/'current.json')
            if not current:
                precompute_state.write(TASK, 'blocked', priority='P2', reason='environment_initialization_pending')
                return dict(state='blocked', reason='environment_initialization_pending')
        target = dict(_environment(str(cache/current['target']/'manifest.json')))
        # Admission/reuse needs dependency hashes, not the full identity catalog.
        # A child loads its own complete target only when it needs to replay.
        target.pop('identities', None)
        _environment.cache_clear()
        gc.collect()
        target['mapping_version'] = current['mapping_version']
        target['mapping_entries'] = current.get('mapping_entries', {})
        attempt_key = json_hash([target['version'], current['mapping_version'], tool_version(), current['sources']])
        state = read_json(cache/'progress.json', {'cursor': None, 'sweeps': 0, 'processed': 0, 'counts': {}})
        start_cursor, start_sweeps = state['cursor'], state['sweeps']
        if not state['processed']: limit = min(limit, 3)
        processed = scanned = sampled = 0
        reason = None
        def entries():
            for hint in sorted((cache/'requested').glob('*.json'))[:10]:
                info = read_json(hint, {})
                p = Path(info.get('path', ''))
                if p.is_file() and p.resolve().is_relative_to((root/'data/replays').resolve()):
                    yield p, None, hint
                else: hint.unlink(missing_ok=True)
            for p, cursor in files_after(root/'data/replays', state['cursor']):
                yield p, cursor, None
        precompute_state.write(TASK, 'running', priority='P2')
        for path, cursor, hint in entries():
            reason = allowed(cache)
            if reason or time.monotonic() >= until or processed >= limit or scanned >= scan_limit:
                reason = reason or 'batch_budget'
                break
            scanned += 1
            try:
                if path.stat().st_size > 2*1024*1024: raise ValueError('oversized_replay')
                digest = sha(path.read_bytes())
                previous = read_json(cache/'results'/(digest+'.json'), {})
                sample = (sampled == 0 and previous.get('status') in ('passed', 'repaired')
                          and time.time()-previous.get('checked_at', time.time()) > 7*86400
                          and int(digest[:8], 16) % 1000 == int(time.time()//86400) % 1000)
                if reusable(previous, target, attempt_key, time.time()) and not sample:
                    seen=previous.get('production_source_path') or previous.get('source_path')
                    relative=path.relative_to(root).as_posix()
                    if seen not in (str(path),relative):
                        previous['production_source_path']=relative
                        atomic_json(cache/'results'/(digest+'.json'),previous)
                    if cursor: state['cursor'] = cursor
                    if hint: hint.unlink(missing_ok=True)
                    continue
                job = cache/'build'/(digest+'.json')
                atomic_json(job, dict(cache=str(cache), path=str(path), digest=digest, current=current,
                                      timeout=timeout, attempt_key=attempt_key,
                                      memory_limit_bytes=worker_memory_limit(),
                                      engine=target['engine'],target_version=target['version']))
                # Leave full card/identity data in the short-lived child; warming
                # the parent duplicates its heap once the child touches it.
                Path(str(job)+'.result').unlink(missing_ok=True)
                (cache/'build'/(digest+'.yrp')).unlink(missing_ok=True)
                child = multiprocessing.get_context('fork').Process(target=worker, args=(job,))
                child.start()
                worker_end = time.monotonic()+timeout*8+5
                hard_end = min(until, worker_end)
                interrupted = None
                while child.is_alive():
                    interrupted = allowed(cache, in_worker=True)
                    if interrupted or time.monotonic() >= hard_end:
                        child.terminate()
                        child.join(timeout=2)
                        if child.is_alive(): child.kill(); child.join()
                        interrupted = interrupted or ('batch_budget' if until <= worker_end else 'worker_timeout')
                        break
                    child.join(timeout=min(.5, max(0, hard_end-time.monotonic())))
                child.join()
                worker_exit=child.exitcode
                child.close()
                if interrupted and interrupted != 'worker_timeout':
                    reason = interrupted
                    break  # Do not advance the cursor: resume this original next time.
                record = read_json(str(job)+'.result')
                if not record or interrupted == 'worker_timeout':
                    record = dict(digest=digest, status='pending', reason=interrupted or 'worker_crash',
                                  attempt_key=attempt_key, retry_after=0 if not interrupted else time.time()+86400,
                                  checked_at=time.time(),source_path=str(path),tool=tool_version(),
                                  engine=target['engine'],target_version=target['version'],
                                  mapping_version=current['mapping_version'],worker_exit=worker_exit,
                                  memory_limit_bytes=read_json(job,{}).get('memory_limit_bytes'))
                if record['status'] == 'repaired':
                    copy = cache/'build'/(digest+'.yrp')
                    if (record.get('digest') != digest or record.get('tool') != tool_version()
                            or not compatible(record, target) or not copy.is_file()
                            or sha(copy.read_bytes()) != record.get('copy_sha256')):
                        record.update(status='pending', reason='publication_manifest_mismatch')
                if record['status'] == 'repaired':
                    copies = cache/'copies'
                    copies.mkdir(exist_ok=True)
                    os.replace(cache/'build'/(digest+'.yrp'), copies/(digest+'.yrp'))
                # Copies are published before the manifest; no half-built repair is downloadable.
                atomic_json(cache/'results'/(digest+'.json'), record)
                with (cache/'attempts.jsonl').open('a', encoding='utf-8') as audit:
                    audit.write(json.dumps({k: record.get(k) for k in
                        ('digest', 'checked_at', 'status', 'reason', 'target_version', 'copy_sha256')})+'\n')
                processed += 1
                if sample: sampled += 1
                state['processed'] += 1
                counts = state['counts']
                if previous.get('status') in counts: counts[previous['status']] -= 1
                counts[record['status']] = counts.get(record['status'], 0)+1
                if cursor: state['cursor'] = cursor
                if hint: hint.unlink(missing_ok=True)
                for artifact in (job, Path(str(job)+'.result'), cache/'build'/(digest+'.yrp')):
                    artifact.unlink(missing_ok=True)
            except (OSError, ValueError) as exc:
                # File-local failures are recorded and do not abort unrelated replays.
                with (cache/'file-errors.jsonl').open('a', encoding='utf-8') as log:
                    log.write(json.dumps({'path': str(path), 'error': str(exc)[:200], 'at': time.time()})+'\n')
                if cursor: state['cursor'] = cursor
            state['updated_at'] = time.time()
            atomic_json(cache/'progress.json', state)
        else:
            state['sweeps'] += 1
            state.setdefault('first_sweep_finished_at', time.time())
            state['cursor'] = None
        state.update(updated_at=time.time(), last_batch=dict(processed=processed, scanned=scanned, reason=reason))
        atomic_json(cache/'progress.json', state)
        precompute_state.write(TASK, 'blocked' if reason and reason!='batch_budget' else 'idle',
                               priority='P2', reason=reason, extra={'processed': processed, 'counts': state['counts'],
                                   # A slot without progress must not reset starvation protection.
                                   'waiting_since': waited_since if not processed and reason
                                   and state['cursor'] == start_cursor and state['sweeps'] == start_sweeps else None})
        return state


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--root', default='/opt/ygobot')
    p.add_argument('--budget', type=float, default=120)
    p.add_argument('--limit', type=int, default=100)
    p.add_argument('--scan-limit', type=int, default=1000)
    p.add_argument('--timeout', type=float, default=12)
    p.add_argument('--worker')
    args = p.parse_args()
    if args.worker: worker(Path(args.worker))
    else: print(json.dumps(run_batch(args.root, budget=args.budget, limit=args.limit,
                                    scan_limit=args.scan_limit, timeout=args.timeout)))


if __name__ == '__main__': main()
