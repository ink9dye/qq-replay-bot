#!/usr/bin/env python3
"""PC draw backfill transport and worker; reuse the production analyzer and import path."""
from __future__ import annotations
import argparse
import contextlib
from collections import Counter
import fcntl
import hashlib
import json
import multiprocessing
import os
from pathlib import Path
import re
import sqlite3
import sys
import tarfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def read(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False))
    temporary.replace(path)


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def folder(batch):
    if not re.fullmatch(r'draw-pc-[0-9-]+', batch):
        raise ValueError('invalid_batch')
    return ROOT / 'data/draw-facts-backfill/pc' / batch


def sync_allowed():
    """Bounded transport only: resource safety floors and actual foreground activity."""
    from bot import precompute_state
    from bot.eligible_snapshot import _available_mb, _io_pressure, _load_average
    if precompute_state.foreground_busy():
        return 'foreground_busy'
    free, pressure, load = _available_mb(), _io_pressure(), _load_average()
    if free is None or free < 200:
        return 'memory_low %sMB' % free
    if pressure is not None and pressure >= 80:
        return 'io_pressure %.0f' % pressure
    if load is None or load > 8:
        return 'load_high %s' % load
    return None


@contextlib.contextmanager
def read_slot():
    """只读取批有自身时间/资源边界，不预约数据库批锁。"""
    from bot import precompute_state as state
    task = 'draw-facts-pc'
    reason = sync_allowed()
    if reason:
        state.write(task, 'blocked', priority='P2', reason=reason)
        raise RuntimeError(reason)
    # 清除旧版只读阶段留下的批锁预约；实际导入仍由 slot() 重新公平排队。
    state.write(task, 'idle', priority='P2')
    checked = time.monotonic()
    cached = None
    def guard():
        nonlocal checked, cached
        now = time.monotonic()
        if now - checked >= .25:
            cached = sync_allowed()
            checked = now
        return cached
    guard.advanced = False
    yield guard


@contextlib.contextmanager
def slot(task='draw-facts-pc', timeout=10):
    from bot import precompute_state as state
    from tools import precompute_lock as lock
    lock.TASK, lock.PRIORITY = task, 'P2'
    state.enqueue(task, 'P2', lease=300)
    reason = sync_allowed()
    if reason:
        state.write(task, 'blocked', priority='P2', reason=reason)
        raise RuntimeError(reason)
    with (ROOT / 'data/cache/batch.lock').open('a+') as handle:
        if not lock.acquire(handle, timeout=timeout):
            raise RuntimeError('batch_lock_busy')
        def guard():
            return sync_allowed()
        guard.advanced = False
        try:
            reason = guard()
            if reason:
                state.write(task, 'blocked', priority='P2', reason=reason)
                raise RuntimeError(reason)
            yield guard
        finally:
            own = state._read(state.STATE_DIR / (task + '.json'))
            extra = None if guard.advanced else dict(
                waiting_since=own.get('batch_waiting_since') or own.get('waiting_since'),
                ready_until=0, batch_started_at=None, batch_waiting_since=None)
            state.write(task, 'idle' if guard.advanced else 'blocked', priority='P2',
                        reason=None if guard.advanced else own.get('reason') or 'pc_batch_no_progress',
                        extra=extra)


def prepare_local(cache):
    """Reference verified PC snapshots directly; no server environment transport."""
    cache = Path(cache).resolve()
    current = read(cache / 'current.json', {})
    paths = [current.get('target')] + list(current.get('sources') or [])
    if not paths[0]:
        raise ValueError('local_environment_missing')
    roots = []
    engine = None
    engine_path = None
    for number, relative in enumerate(paths):
        root = (cache / relative).resolve()
        if not root.is_relative_to(cache):
            raise ValueError('local_environment_outside_cache')
        manifest = read(root / 'manifest.json', {})
        if not manifest.get('version') or not (root / 'cards.cdb').is_file() or not (root / 'script').is_dir():
            raise ValueError('local_environment_incomplete: ' + str(root))
        if number == 0:
            engine_path = root / 'ocgcore.so'
            engine = sha(engine_path)
        if manifest.get('engine') != engine:
            raise ValueError('local_engine_identity_mismatch')
        roots.append(dict(root=str(root), version=manifest['version'],
                          manifest=dict(cards=dict.fromkeys(manifest.get('cards', {}), True)),
                          source=number > 0, dll=str(engine_path)))
    write(ROOT / 'roots.json', roots)
    identity = hashlib.sha256(json.dumps([engine]+[r['version'] for r in roots]).encode()).hexdigest()
    return dict(state='ok', roots=[dict(root=r['root'], version=r['version']) for r in roots],
                engine=engine, identity=identity, mode='existing_local_snapshots')


def repair_item(digest, path, saved, cache, env):
    """Only retry unchanged-environment failures when verified material changed."""
    from tools.draw_facts_backfill import repair_revision, repair_state
    revision = repair_revision(cache, digest)
    if saved and saved.get('repair_revision') == revision:
        return None
    ready, _ = repair_state(cache, digest, env)
    if ready is None:
        return None
    record, copy = ready
    item = dict(digest=digest, path=str(path), repair_revision=revision)
    if copy is not None:
        item['material'] = dict(revision=revision, copy_sha256=record['copy_sha256'],
                                target=env['version'], tool=record['tool'])
    return item


def stock_policy():
    from tools.precompute_pc import active
    return active()


def export(batch, limit, environment=None):
    from tools.draw_facts_backfill import DEFAULT_SINCE, candidate_page, game_complete
    home = folder(batch)
    with read_slot() as guard:
        policy = stock_policy()
        scope_complete = (policy.get('active') is False
                          and policy.get('restored_reason') == 'verified_stock_complete')
        if scope_complete:
            return dict(state='ok', archive=None, items=0, remaining=0, scope_complete=True)
        since = policy.get('since', DEFAULT_SINCE)
        watermark = policy.get('watermark')
        previous = read(home / 'manifest.json')
        if previous:
            guard.advanced = True
            return dict(state='ok', archive=str(home / 'input.tar'), items=len(previous['items']))
        done = read(home.parent / 'attempted.json', {})
        scan = done.get('_export_scan', {})
        cursor = scan.get('after_id', 0) if scan.get('environment') == environment else 0
        scan_phase = scan.get('phase', 'flags') if scan.get('environment') == environment else 'flags'
        previous_cursor = cursor
        items = []
        seen = set()
        exhausted = False
        repair_end = False
        deadline = time.monotonic() + min(30, max(10, limit * .25))
        cache = ROOT / 'data/replay-compat'
        from bot.replay_environment import current
        env = current(ROOT)
        with sqlite3.connect(ROOT / 'data/bot.sqlite3', timeout=5) as db:
            db.row_factory = sqlite3.Row
            db.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
            try:
                # Revisit the existing attempt ledger, not a second full database scan.
                # Its bounded cursor survives empty batches and environment-stable repairs.
                keys = [d for d in done if not d.startswith('_')]
                offset = int(scan.get('repair_offset', 0))
                offset = offset if offset < len(keys) else 0
                for digest in keys[offset:offset + 512]:
                    if time.monotonic() >= deadline or guard() or len(items) >= limit:
                        break
                    offset += 1
                    saved = done[digest]
                    if saved.get('state') not in ('repair_requested_pc', 'repair_requested', 'imported_pc_partial'):
                        continue
                    row = db.execute('SELECT r.*,EXISTS(SELECT 1 FROM stat_games g WHERE '
                                     'g.digest=r.digest AND g.expires_at>?) AND EXISTS(SELECT 1 FROM '
                                     'stat_views v WHERE v.digest=r.digest) fact_scope FROM replays r '
                                     'WHERE r.digest=? ORDER BY r.saved_at LIMIT 1',
                                     (time.time(), digest)).fetchone()
                    if (row is None or row['saved_at'] < since or not row['fact_scope']
                            or (watermark is not None and row['id'] > watermark) or game_complete(db, digest)):
                        continue
                    path = ROOT / 'data/replays' / row['rel_path']
                    item = repair_item(digest, path, saved, cache, env) if env else None
                    if item and path.is_file() and sha(path) == digest:
                        items.append(item)
                        seen.add(digest)
                repair_end = offset >= len(keys)
                if scan_phase == 'repair':
                    exhausted = repair_end
                for _ in range(64):
                    if scan_phase == 'repair' or len(items) >= limit or time.monotonic() >= deadline or guard():
                        break
                    rows = candidate_page(db, time.time(), since, cursor)
                    if not rows:
                        if scan_phase == 'flags':
                            scan_phase, cursor = 'fields', 0
                        else:
                            exhausted = repair_end
                            scan_phase = 'repair'
                        break
                    for row in rows:
                        if time.monotonic() >= deadline or guard():
                            break
                        digest = row['digest']
                        if watermark is not None and row['id'] > watermark:
                            if scan_phase == 'flags':
                                scan_phase, cursor = 'fields', 0
                            else:
                                scan_phase = 'repair'
                                exhausted = repair_end
                            break
                        saved = done.get(digest)
                        if (row['fact_scope'] and digest not in seen
                                and not (saved and (not environment or saved.get('environment') == environment))
                                and (scan_phase == 'fields' or row['flags_gap'])
                                and (row['flags_gap'] or not game_complete(db, digest))):
                            p = ROOT / 'data/replays' / row['rel_path']
                            if p.is_file() and sha(p) == digest:
                                item = repair_item(digest, p, None, cache, env) if env else None
                                if item is None:
                                    from tools.draw_facts_backfill import repair_revision
                                    item = dict(digest=digest, path=str(p), repair_revision=repair_revision(cache, digest))
                                items.append(item)
                        seen.add(digest)
                        cursor = row['id']
                        if len(items) >= limit:
                            break
                    if scan_phase == 'repair' or len(items) >= limit or time.monotonic() >= deadline or guard():
                        break
            except sqlite3.OperationalError as exc:
                if str(exc) != 'interrupted':
                    raise
            finally:
                db.set_progress_handler(None, 0)
        done['_export_scan'] = dict(after_id=cursor, phase=scan_phase,
                                   environment=environment, repair_offset=0 if repair_end else offset,
                                   updated_at=time.time())
        if not items:
            write(home.parent / 'attempted.json', done)
            guard.advanced = cursor != previous_cursor or exhausted
            return dict(state='ok' if exhausted else 'scanning', archive=None, items=0,
                        remaining=None, after_id=cursor, scan_phase=scan_phase,
                        scope_complete=False)
        home.mkdir(parents=True, exist_ok=True)
        manifest = dict(batch=batch, items=items, created_at=time.time(), environment=environment)
        temporary = home / 'input.tmp'
        with tarfile.open(temporary, 'w') as archive:
            for item in items:
                reason = guard()
                if reason:
                    raise RuntimeError(reason)
                p = Path(item['path'])
                archive.add(p, arcname='replays/' + item['digest'] + '.yrp')
                if item.get('material'):
                    copy = cache / 'copies' / (item['digest'] + '.yrp')
                    if sha(copy) != item['material']['copy_sha256']:
                        raise RuntimeError('repair_copy_changed_during_export')
                    archive.add(copy, arcname='copies/' + item['digest'] + '.yrp')
                # Live evidence carries known outcomes and is kept with its original replay.
                evidence = Path(str(p) + '.evidence.json')
                if evidence.is_file():
                    archive.add(evidence, arcname='replays/' + item['digest'] + '.yrp.evidence.json')
            write(home / 'manifest.tmp.json', manifest)
            archive.add(home / 'manifest.tmp.json', arcname='manifest.json')
        temporary.replace(home / 'input.tar')
        write(home / 'manifest.json', manifest)
        write(home.parent / 'attempted.json', done)
        guard.advanced = True
        return dict(state='ok', archive=str(home / 'input.tar'), items=len(items), remaining=None)


def material_task(home, item, timeout):
    from bot import draw_batch
    from tools.draw_facts_backfill import prepare_copy_report
    path = Path(home) / 'replays' / (item['digest'] + '.yrp')
    material = item.get('material')
    if not material:
        return draw_batch._task(str(path), timeout)
    copy = Path(home) / 'copies' / (item['digest'] + '.yrp')
    target = draw_batch._ENVS[0]
    if (sha(path) != item['digest'] or sha(copy) != material['copy_sha256']
            or material['target'] != target['version']):
        raise ValueError('pc_material_identity_mismatch')
    report, error = prepare_copy_report(path, copy, target, timeout)
    if report is None:
        raise RuntimeError('pc_copy_analysis_failed: ' + str(error))
    report['pc_material'] = material
    return report


def work(home, workers):
    from bot.draw_batch import _init_roots, _task, complete_players
    home = Path(home).resolve()
    specs = read(ROOT / 'roots.json')
    for spec in specs:
        spec['root'] = str(ROOT / spec['root'])
        spec['dll'] = str(ROOT / spec['dll'])
    manifest = read(home / 'manifest.json')
    identity = hashlib.sha256(json.dumps([sha(specs[0]['dll'])] + [r['version'] for r in specs]).encode()).hexdigest()
    if manifest.get('environment') and manifest['environment'] != identity:
        raise ValueError('pc_environment_identity_mismatch')
    if any(i.get('material') for i in manifest['items']):
        runtime = ROOT / 'runtime/ocgcore.so'
        if not runtime.is_file() or sha(runtime) != sha(specs[0]['dll']):
            raise RuntimeError('batch_worker_error: copy_runtime_engine_unavailable')
    started = time.time()
    completed = read(home / 'progress.json', {}).get('completed', {})
    def worker_error(report):
        return next((str(w) for w in (report or {}).get('warnings', [])
                     if str(w).startswith('batch_worker_error:')), None)
    # A setup failure is not a completed replay analysis checkpoint.
    completed = {digest:complete_players(read(home / 'reports' / (digest + '.json')))
                 for digest in completed
                 if not worker_error(read(home / 'reports' / (digest + '.json')))}
    with ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('fork'),
                             initializer=_init_roots, initargs=(specs,)) as pool:
        pending = {pool.submit(material_task, str(home), i, 25): i['digest']
                   for i in manifest['items'] if i['digest'] not in completed}
        for future in as_completed(pending):
            digest = pending[future]
            report = future.result()
            write(home / 'reports' / (digest + '.json'), report)
            failure = worker_error(report)
            if failure:
                raise RuntimeError(failure)
            completed[digest] = complete_players(report)
            write(home / 'progress.json', dict(completed=completed, elapsed=time.time()-started,
                                               updated_at=time.time(), total=len(manifest['items'])))
    result = dict(completed=completed, elapsed=time.time()-started, total=len(manifest['items']))
    write(home / 'progress.json', result)
    with tarfile.open(home / 'output.tar', 'w') as archive:
        archive.add(home / 'progress.json', arcname='progress.json')
        for digest in completed:
            archive.add(home / 'reports' / (digest + '.json'), arcname=digest + '.json')
    return result


def status(batch):
    home = folder(batch)
    manifest = read(home / 'manifest.json')
    if not manifest:
        raise ValueError('unknown_batch')
    settled = read(home / 'settled.json', {})
    counts = Counter(settled.values())
    final = sum(value != 'queued_pc' for value in settled.values())
    return dict(state='ok', settled=final, submitted=len(settled), total=len(manifest['items']),
                counts=dict(counts), complete=final == len(manifest['items']),
                queued_complete=len(settled) == len(manifest['items']))


def deliver(batch, archive_path, budget):
    from tools.draw_facts_backfill import (atomic_json, complete_players, game_complete,
                                         log, replay_row, request_repair, valid)
    home = folder(batch)
    manifest = read(home / 'manifest.json')
    if not manifest:
        raise ValueError('unknown_batch')
    outbox = ROOT / 'data/draw-facts-backfill/pending'
    outbox.mkdir(parents=True, exist_ok=True)
    staged_dir = home / 'staged'
    staged_dir.mkdir(exist_ok=True)
    updates = {}
    with read_slot() as guard:
        started = time.monotonic()
        settled = read(home / 'settled.json', {})
        try:
            with tarfile.open(archive_path, 'r:') as archive:
                members = {m.name:m for m in archive.getmembers() if m.isfile()}
                with contextlib.closing(sqlite3.connect(ROOT / 'data/bot.sqlite3', timeout=2)) as db:
                    db.row_factory = sqlite3.Row
                    for item in manifest['items']:
                        if guard() or time.monotonic() - started >= min(30, max(10, len(manifest['items']) * .25)):
                            break
                        digest = item['digest']
                        if digest in settled:
                            updates[digest] = dict(at=time.time(), state=settled[digest], environment=manifest.get('environment'), repair_revision=item.get('repair_revision'))
                            continue
                        member = members.get(digest + '.json')
                        if member is None or member.size > 8*1024*1024:
                            raise ValueError('missing_or_oversized_report')
                        report = json.load(archive.extractfile(member))
                        if item.get('material') and (not report or report.get('pc_material') != item['material']
                                or report.get('analysis_env_version') != item['material']['target']):
                            raise ValueError('pc_report_material_identity_mismatch')
                        if any(str(w).startswith('batch_worker_error:') for w in (report or {}).get('warnings', [])):
                            raise ValueError('worker_setup_failure_not_replay_failure')
                        row = replay_row(db, digest)
                        path = ROOT / 'data/replays' / row['rel_path'] if row else None
                        staged = staged_dir / (digest + '.json')
                        if path is None or not path.is_file():
                            outcome = 'expired'
                        elif game_complete(db, digest):
                            outcome = 'already_complete'
                        elif report and valid(report, path) and complete_players(report) == 2:
                            atomic_json(staged, dict(digest=digest, path=str(path), context='verified_pc',
                                needs_analysis=False, report=report, kind='copy' if item.get('material') else 'native', from_pc=True, pc_batch=batch))
                            outcome = 'queued_pc'
                        else:
                            request_repair(ROOT / 'data/replay-compat', digest, path)
                            outcome = 'repair_requested_pc'
                        with (ROOT / 'data/draw-facts-backfill.lock').open('a+') as lock:
                            try:
                                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                            except BlockingIOError:
                                break
                            settled = read(home / 'settled.json', {})
                            if digest not in settled:
                                if outcome == 'queued_pc':
                                    os.replace(staged, outbox / (digest + '.pc-' + batch + '.json'))
                                settled[digest] = outcome
                                write(home / 'settled.json', settled)
                                log(ROOT, dict(at=time.time(), digest=digest, state=outcome, batch=batch))
                            updates[digest] = dict(at=time.time(), state=settled[digest], environment=manifest.get('environment'), repair_revision=item.get('repair_revision'))
                            guard.advanced = True
                        staged.unlink(missing_ok=True)
        finally:
            if updates:
                until = time.monotonic() + 5
                with (ROOT / 'data/draw-facts-backfill.lock').open('a+') as lock:
                    while True:
                        try:
                            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                            break
                        except BlockingIOError:
                            if time.monotonic() >= until:
                                raise RuntimeError('batch_lock_busy')
                            time.sleep(.05)
                    attempted_path = home.parent / 'attempted.json'
                    attempted = read(attempted_path, {})
                    attempted.update(updates)
                    write(attempted_path, attempted)
    return status(batch)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare-local', 'export', 'work', 'deliver', 'status'])
    parser.add_argument('--env-cache', type=Path, default=Path('/opt/ygobot/data/replay-compat'))
    parser.add_argument('--environment')
    parser.add_argument('--batch')
    parser.add_argument('--home', type=Path)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--limit', type=int, default=128)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--budget', type=float, default=30)
    args = parser.parse_args()
    if args.action == 'prepare-local':
        result = prepare_local(args.env_cache)
    elif args.action == 'export':
        result = export(args.batch, min(256, max(1, args.limit)), args.environment)
    elif args.action == 'work':
        result = work(args.home, min(4, max(1, args.workers)))
    elif args.action == 'status':
        result = status(args.batch)
    else:
        result = deliver(args.batch, args.archive, args.budget)
    print(json.dumps(result, ensure_ascii=True))


if __name__ == '__main__':
    main()
