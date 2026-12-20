#!/usr/bin/env python3
"""Bounded fair admission and foreground yield on the original batch.lock."""
import fcntl
import os
import signal
import sqlite3
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot import precompute_state

LOCK = Path('/opt/ygobot/data/cache/batch.lock')
TASK = os.environ.get('PRECOMPUTE_TASK', 'qq-card-winrate')
PRIORITY = os.environ.get('PRECOMPUTE_PRIORITY', 'P1')


def acquire(handle, *, timeout=600, poll=1):
    started = time.monotonic()
    precompute_state.enqueue(TASK, PRIORITY, lease=max(900, timeout+30))
    while True:
        if precompute_state.foreground_busy():
            precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason='foreground_busy')
            return False
        if precompute_state.waiting_higher_priority(PRIORITY, task=TASK):
            reason = 'higher_priority_waiting'
        else:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                if not precompute_state.foreground_busy() and not precompute_state.waiting_higher_priority(PRIORITY, task=TASK):
                    precompute_state.granted(TASK, PRIORITY)
                    return True
                fcntl.flock(handle, fcntl.LOCK_UN)
                reason = 'higher_priority_waiting'
            except BlockingIOError:
                reason = 'batch_lock_busy'
        precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason=reason)
        remaining = timeout-(time.monotonic()-started)
        if remaining <= 0:
            precompute_state.write(TASK,'blocked',priority=PRIORITY,reason='lease_timeout')
            return False
        time.sleep(min(poll, remaining))


def stop(child):
    if child.poll() is None:
        try:
            os.killpg(child.pid, signal.SIGTERM)
            child.wait(timeout=2)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGKILL)
            child.wait()
        except ProcessLookupError:
            child.wait()


def supervise(command, handle, *, budget=300, poll=.5):
    """Safe boundaries yield fairly; a hard budget also bounds monolithic work.

    Never suspend DB lock holders. Interruption retains completed atomic products.
    """
    env = dict(os.environ, PRECOMPUTE_LOCK_FD=str(handle.fileno()),
               PRECOMPUTE_TASK=TASK, PRECOMPUTE_PRIORITY=PRIORITY)
    child = subprocess.Popen(command, env=env, pass_fds=(handle.fileno(),), start_new_session=True)
    until = time.monotonic()+budget
    reason = None
    try:
        while child.poll() is None:
            if precompute_state.foreground_busy():
                reason = 'foreground_busy'
            elif time.monotonic() >= until:
                reason = 'batch_budget'
            if reason:
                stop(child)
                break
            time.sleep(poll)
    finally:
        stop(child)
    own = precompute_state._read(precompute_state.STATE_DIR / (TASK+'.json'))
    code = child.returncode
    if reason or own.get('state') == 'running':
        precompute_state.write(TASK, 'blocked' if reason or code else 'idle', priority=PRIORITY,
                               reason=reason or ('worker_yield' if code == 75 else 'worker_failed' if code else None))
    return 75 if reason else code


def main(argv=None):
    command = sys.argv[1:] if argv is None else argv
    if not command:
        raise SystemExit('usage: precompute_lock.py <command> [args...]')
    from tools.precompute_pc import route
    routed = route(TASK, command)
    if routed is not None:
        return routed
    try:
        if len(command)>1 and Path(command[1]).name=='precompute_qq_profiles.py':
            from tools.precompute_qq_profiles import incremental_command
            selected=incremental_command(command)
            if selected is not None:command=selected
        elif len(command)>1 and Path(command[1]).name=='precompute_deck_pie.py':
            from tools.precompute_deck_pie import unchanged
            if unchanged():command=[]
        if not command:
            precompute_state.write(TASK,'idle',priority=PRIORITY,reason='unchanged')
            return 0
    except (InterruptedError,OSError,ValueError,sqlite3.OperationalError) as exc:
        precompute_state.write(TASK,'blocked',priority=PRIORITY,reason=str(exc))
        return 75
    cancelled = False
    def interrupted(signum, frame):
        nonlocal cancelled
        cancelled = True
        raise SystemExit(75)
    previous = signal.signal(signal.SIGTERM, interrupted)
    try:
        with open(LOCK, 'a+') as handle:
            if not acquire(handle):
                return 75
            return supervise(command, handle)
    finally:
        signal.signal(signal.SIGTERM, previous)
        own = precompute_state._read(precompute_state.STATE_DIR / (TASK+'.json'))
        if own.get('state') == 'running' or (cancelled and own.get('reason') in precompute_state.QUEUE_REASONS):
            precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason='batch_interrupted')


if __name__ == '__main__':
    raise SystemExit(main())
