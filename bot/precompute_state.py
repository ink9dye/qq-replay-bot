"""Fair batch admission in the existing ledger and kernel-owned foreground activity."""
from __future__ import annotations
import json
import os
import threading
import time
from contextlib import contextmanager
from pathlib import Path

STATE_DIR = Path('/opt/ygobot/data/cache/precompute-state')
ORDER = {'P0': 0, 'P1': 1, 'P2': 2}
QUEUE_REASONS = {'scheduler_wait', 'batch_lock_busy', 'higher_priority_waiting'}
SCHEDULER_FIELDS = ('waiting_since', 'ready_until', 'batch_waiting_since', 'batch_started_at')


def _read(path):
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def write(task, state, *, priority, reason=None, total=None, remaining=None,
          last_code=None, seconds=None, extra=None):
    path = STATE_DIR / (str(task) + '.json')
    previous = _read(path)
    payload = {k: previous[k] for k in SCHEDULER_FIELDS if k in previous}
    payload.update(task=task, state=state, priority=priority, reason=reason,
                   updated_at=time.time(), total=total, remaining=remaining,
                   last_code=last_code, seconds=round(seconds, 1) if seconds is not None else None)
    if state == 'idle':
        payload.update(waiting_since=None, ready_until=0, batch_started_at=None, batch_waiting_since=None)
    elif state == 'blocked' and reason not in QUEUE_REASONS:
        payload['ready_until'] = 0  # Backoff/resources are not READY until another enqueue.
    if isinstance(extra, dict):
        payload.update(extra)
    # Queue eligibility depends on ready_until, not on the frequency of lock polls.
    # Coalesce only identical, live reservations. Never hide progress or renew a lease here.
    if (state == 'blocked' and reason in ('batch_lock_busy', 'higher_priority_waiting')
            and isinstance(previous.get('ready_until'), (int, float))
            and previous['ready_until'] > payload['updated_at']
            and isinstance(previous.get('updated_at'), (int, float))
            and 0 <= payload['updated_at'] - previous['updated_at'] < 15
            and previous == dict(payload, updated_at=previous['updated_at'])):
        return previous
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + f'.{os.getpid()}.{threading.get_ident()}.tmp')
        tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, path)
    except OSError:
        pass
    return payload


def enqueue(task, priority, *, lease=900, now=None):
    now = time.time() if now is None else now
    previous = _read(STATE_DIR / (str(task) + '.json'))
    waiting = previous.get('waiting_since')
    if not isinstance(waiting, (float, int)) or waiting > now:
        waiting = now
    return write(task, 'blocked', priority=priority, reason='scheduler_wait',
                 extra=dict(waiting_since=waiting, ready_until=now+lease,
                            batch_started_at=None, batch_waiting_since=None))


def granted(task, priority, *, now=None):
    now = time.time() if now is None else now
    previous = _read(STATE_DIR / (str(task) + '.json'))
    return write(task, 'running', priority=priority,
                 extra=dict(batch_started_at=now,
                            batch_waiting_since=previous.get('waiting_since') or now,
                            waiting_since=None, ready_until=0))


def _key(priority, waiting, now, task):
    # 后台短批每分钟老化一档；真实前台与资源退让仍由原守卫独立决定。
    return (max(0, ORDER.get(priority, 2)-int(max(0, now-waiting)//60)), waiting, task)


def waiting_higher_priority(priority, *, task=None, now=None, max_age=600):
    """Age READY waiters and use FIFO ties. Preserve historical caller API.

    A grant consumes waiting credit; its dispatch rank lasts for that bounded
    batch. Expired reservations and failure/resource backoff cannot hold a slot.
    """
    now = time.time() if now is None else now
    own = _read(STATE_DIR / (str(task) + '.json')) if task else {}
    started = own.get('batch_started_at')
    if own.get('state') == 'running' and isinstance(started, (float, int)):
        if now-started < 30:
            return False  # Short useful quantum, independent of foreground/resources.
        waiting = own.get('batch_waiting_since') or started
        own_key = _key(priority, waiting, started, task or '')
    else:
        waiting = own.get('waiting_since')
        own_key = _key(priority, waiting if isinstance(waiting, (float, int)) else now, now, task or '')
    for path in STATE_DIR.glob('*.json'):
        item = _read(path)
        if item.get('task') == task or item.get('state') != 'blocked':
            continue
        waiting, lease = item.get('waiting_since'), item.get('ready_until', 0)
        if (item.get('reason') not in QUEUE_REASONS or
                not isinstance(waiting, (float, int)) or not isinstance(lease, (float, int)) or
                waiting > now or lease <= now):
            continue
        if _key(item.get('priority'), waiting, now, str(item.get('task', ''))) < own_key:
            return True
    return False


def foreground_begin():
    if os.name != 'posix':
        return None
    import fcntl
    handle = None
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        handle = (STATE_DIR / 'foreground.lock').open('a+')
        fcntl.flock(handle, fcntl.LOCK_SH)
        return handle
    except OSError:
        if handle is not None:
            handle.close()
        return None  # Never delay/fail a user request for an observation error.


def foreground_end(handle):
    if handle is not None:
        handle.close()


@contextmanager
def foreground_activity(*, enabled=True):
    handle = foreground_begin() if enabled else None
    try:
        yield
    finally:
        foreground_end(handle)


def foreground_busy():
    if os.name != 'posix':
        return False
    import fcntl
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        with (STATE_DIR / 'foreground.lock').open('a+') as handle:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
            return False
    except OSError:
        return True


def background_reason(task=None, priority=None):
    if foreground_busy():
        return 'foreground_busy'
    task = task or os.environ.get('PRECOMPUTE_TASK')
    if task:
        own = _read(STATE_DIR / (task + '.json'))
        started = own.get('batch_started_at')
        if isinstance(started, (float, int)) and time.time()-started >= 300:
            return 'batch_budget'
        if waiting_higher_priority(priority or os.environ.get('PRECOMPUTE_PRIORITY', 'P1'), task=task):
            return 'higher_priority_waiting'
    return None
