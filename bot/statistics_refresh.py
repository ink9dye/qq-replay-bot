"""Bounded single-flight refresh for expensive web queries; no business rules."""
import hashlib
import json
import queue
import threading
import time
from collections import OrderedDict
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4
from contextvars import ContextVar
from weakref import WeakValueDictionary

from .web_perf_metrics import _current, measure, request_metrics

MAX_KEYS = 256
MAX_BYTES = 64 * 1024 * 1024
MAX_AGE = 1800
COOLDOWN = 30
JOB_TIMEOUT_SECONDS = 300
HEAVY_KINDS = frozenset(('card-report', 'cards-extra', 'card-table', 'matrix',
                         'recordings', 'roster', 'group-list', 'card-combo', 'card-metrics'))
QUERY_DEADLINE = ContextVar('statistics_query_deadline', default=None)


class QueryTimeout(RuntimeError):
    code = 'query_timeout'
    retry_after = 60



class QueryRefresh:
    def __init__(self, database):
        self.database = Path(database)
        self.directory=Path(database).parent/'query-cache'/'last-success'
        self.log=Path(database).parent/'logs'/'statistics-query-timings.jsonl'
        self.lock=threading.Lock();self.items=OrderedDict();self.pending={};self.errors=OrderedDict()
        # The state lock protects maps and queue admission only. Same-key
        # loads and publications share a gate for as long as callers need it.
        self._gates = WeakValueDictionary()
        self._file_commit = threading.Lock()
        self.jobs=queue.Queue(maxsize=8)
        self.light_jobs=queue.Queue(maxsize=2)
        self.durations=OrderedDict()
        self.job_states = {}
        threading.Thread(target=self._worker,name='statistics-refresh',daemon=True).start()
        threading.Thread(target=self._worker,args=(self.light_jobs,),
                         name='statistics-refresh-light',daemon=True).start()

    def _path(self,key):
        if key[0] == 'card-report':
            key = ('card-report-v2', *key[1:])
        name=hashlib.sha256(json.dumps(('g1-types-v1', key),ensure_ascii=False).encode()).hexdigest()
        if key[0] in ('card-options','deck-options'):name='labels-'+name
        return self.directory/(name+'.json')

    def _gate(self, key):
        with self.lock:
            gate = self._gates.get(key)
            if gate is None:
                gate = threading.Lock()
                self._gates[key] = gate
            return gate

    def _compatible(self, key, payload):
        from .statistics_rank_scope import ranked_key, membership_matches
        return isinstance(payload, dict) and (
            not ranked_key(key) or membership_matches(self.database, payload, allow_stale=True))

    def _read(self,key):
        try:
            path=self._path(key)
            if path.stat().st_size>MAX_BYTES:return None
            item=json.loads(path.read_text(encoding='utf8'))
            age_limit=7*86400 if key[0] in ('card-options','deck-options') else MAX_AGE
            if not 0<=time.time()-item['saved']<=age_limit:return None
            result=item['result']
            if (not isinstance(result, list) or len(result) != 4 or result[0] != 200
                    or not isinstance(result[1], str) or not isinstance(result[2], str)
                    or not isinstance(result[3], dict) or not self._compatible(key, json.loads(result[2]))):
                return None
            result[2]=result[2].encode('utf8')
            stamp = item.get('stamp') if key[0] in ('card-report', 'matrix') else None
            if isinstance(stamp, list) and all(isinstance(part, list) for part in stamp):
                stamp = tuple(tuple(part) for part in stamp)
            else:
                stamp = None
            return dict(saved=item['saved'],stamp=stamp,result=tuple(result),size=len(result[2]))
        except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,RecursionError):return None

    def _load_locked(self, key):
        """Caller holds only this key's gate. Published items are immutable."""
        with self.lock:
            item = self.items.get(key)
            if item is not None:
                return item
        with measure('refresh_read_ms'):
            item = self._read(key)
        if item is not None:
            with self.lock:
                self._remember(key, item)
        return item

    def _lookup(self, key):
        # A completed result is usable even while its file is being written.
        with self.lock:
            item = self.items.get(key)
            if item is not None:
                return item
        with self._gate(key):
            return self._load_locked(key)

    def _remember(self,key,item):
        self.items[key]=item;self.items.move_to_end(key)
        while len(self.items)>MAX_KEYS or sum(x['size'] for x in self.items.values())>MAX_BYTES:
            self.items.popitem(last=False)

    @staticmethod
    def _present(item,state,refreshing=None,*,payload=None):
        status,kind,body,headers=item['result']
        if payload is None:
            payload=json.loads(body)
        payload['_query_refresh']=dict(state=state,saved_at=item['saved'],refreshing=(state=='refreshing' if refreshing is None else refreshing))
        extra=dict(headers,**{'X-Statistics-State':state,'X-Statistics-Saved-At':str(item['saved'])})
        return status,kind,json.dumps(payload,ensure_ascii=False).encode('utf8'),extra

    @staticmethod
    def _observe(outcome, job_id=None):
        metrics = _current.get()
        if metrics is not None:
            metrics['refresh_outcome'] = outcome
            if job_id is None:
                metrics.pop('refresh_id', None)
            else:
                metrics['refresh_id'] = job_id

    def _pending_reply(self, key, job_id, outcome):
        with self.lock:
            job = dict(self.job_states.get(key) or {})
        now = time.monotonic()
        queued = job.get('enqueued', now)
        started = job.get('started')
        elapsed = max(0, now - queued)
        running = started is not None
        expired = now - (started if running else queued) >= JOB_TIMEOUT_SECONDS
        state = ('running' if running else 'queued') if job else outcome
        code = 'query_timeout' if expired else 'query_busy'
        text = ('本次查询等待已超时；后台任务仍在处理中，完成后结果会保存，请稍后查询。'
                if expired else '正在计算统计结果。' if running else '统计任务正在排队。')
        self._observe(code if expired else outcome, job_id)
        return 503, 'application/json; charset=utf-8', json.dumps(dict(
            error=text, code=code, retry_after=5, task_state=state,
            elapsed_ms=round(elapsed * 1000), job_id=job_id,
        ), ensure_ascii=False).encode(), {'Retry-After':'5'}

    def _admit_locked(self, key, compute, version, *, due, background):
        '''Join existing work or reserve one slot. Never wait under self.lock.'''
        if key in self.pending:
            event, job_id = self.pending[key]
            return event, job_id, 'pending'
        if not due or (background and (self.pending or not self.jobs.empty())):
            return None, None, 'deferred'
        jobs = self.jobs if key[0] in HEAVY_KINDS else self.light_jobs
        event, job_id, queued = threading.Event(), uuid4().hex, time.monotonic()
        try:
            jobs.put_nowait((key, compute, version, event, queued, job_id))
        except queue.Full:
            return None, None, 'queue_full'
        self.pending[key] = (event, job_id)
        self.job_states[key] = dict(enqueued=queued, started=None)
        return event, job_id, 'pending'

    @staticmethod
    def _version(version):
        try:
            return version()
        except OSError:
            return None

    def _fresh(self, key, item, stamp, ttl, candidate):
        # Misses and already-stale hits do not need a live roster lookup.
        if (item is None or not 0 <= time.time() - item['saved'] <= ttl
                or not (candidate or (stamp is not None and item['stamp'] == stamp))):
            return False, None
        from .statistics_rank_scope import ranked_key, membership_matches
        if not ranked_key(key):
            return True, None
        with measure('refresh_membership_ms'):
            payload = json.loads(item['result'][2])
            return membership_matches(self.database, payload), payload

    def get(self,key,compute,version,ttl,wait=1.0,background=False):
        candidate = key[0] in ('deck-candidates','card-table','group-list','card-combo','card-metrics')
        labels = key[0] in ('card-options','deck-options')
        maximum = 7*86400 if labels else (ttl if candidate else MAX_AGE)
        stamp = self._version(version)
        while True:
            item = self._lookup(key)
            fresh, payload = self._fresh(key, item, stamp, ttl, candidate)
            with self.lock:
                # The worker can publish while we read the rank index. Never
                # admit duplicate work or label its new result with our check.
                if self.items.get(key) is not item:
                    continue
                now = time.time()
                age = now - item['saved'] if item else MAX_AGE + 1
                usable = item is not None and 0 <= age <= maximum
                if usable:
                    self.items.move_to_end(key)
                if fresh and usable and age <= ttl:
                    state, refreshing, job_id = 'fresh', False, item.get('job_id')
                    break
                error = self.errors.get(key)
                retry_blocked = error and now - error[0] < COOLDOWN
                duration = self.durations.get(key, 0)
                minimum = max(300 if key[0] == 'roster' else 30, min(300, duration * 2))
                if candidate:
                    minimum = ttl
                if background:
                    minimum = max(minimum, ttl, duration * 3)
                if labels and not usable:
                    background = False
                event, job_id, outcome = self._admit_locked(
                    key, compute, version, due=not retry_blocked and (item is None or age >= minimum),
                    background=background)
                if usable:
                    refreshing = event is not None and job_id != item.get('job_id')
                    state = 'refreshing' if refreshing else 'stale'
                    if not refreshing:
                        job_id = item.get('job_id')
                break

        if usable:
            self._observe('refreshing' if refreshing else 'result', job_id)
            return self._present(item, state, payload=payload)
        if retry_blocked:
            self._observe(error[3], error[2])
            return error[1]
        if event and not background:
            event.wait(wait)
            with self.lock:
                item = self.items.get(key)
                error = self.errors.get(key)
                active = self.pending.get(key)
            if item and 0 <= time.time() - item['saved'] <= maximum:
                refreshing = active is not None and active[1] != item.get('job_id')
                stamp = self._version(version)
                fresh, payload = self._fresh(key, item, stamp, ttl, candidate)
                self._observe('result', item.get('job_id'))
                return self._present(item, 'fresh' if fresh and not refreshing else 'stale',
                                     refreshing=refreshing, payload=payload)
            # An earlier failure may still be recorded while a retry runs.
            if error and error[2] == job_id:
                self._observe(error[3], error[2])
                return error[1]
            if event.is_set():
                outcome = 'no_result'
        return self._pending_reply(key, job_id, outcome)

    def derive(self, key, source, transform):
        '''Serialize one selector only. Never let a late reader roll back its file.'''
        if source[0] != 200:
            item = self._lookup(key)
            if item and 0 <= time.time() - item['saved'] <= MAX_AGE:
                with self.lock:
                    refreshing = key in self.pending
                return self._present(item, 'stale', refreshing=refreshing)
            return source

        saved = float(source[3]['X-Statistics-Saved-At'])
        state = source[3]['X-Statistics-State']
        metadata = json.loads(source[2])
        refreshing = metadata.get('_query_refresh', {}).get('refreshing', False)
        membership = metadata.get('rank_membership_version')
        del metadata
        with self._gate(key):
            item = self._load_locked(key)
            payload = None
            if item is not None and item['saved'] == saved:
                payload = json.loads(item['result'][2])
            # Precomputed timestamps can have only second precision.
            if payload is None or payload.get('rank_membership_version') != membership:
                result = transform(source)
                if result[0] != 200:
                    return result
                payload = json.loads(result[2])
                derived = dict(saved=saved, stamp=None, result=result, size=len(result[2]))
                if ((item is None or item['saved'] < saved) and derived['size'] <= MAX_BYTES // 2
                        and self._compatible(key, payload)):
                    with self.lock:
                        self._remember(key, derived)
                    self._persist(key, derived)
                item = derived
        return self._present(item, state, refreshing=refreshing, payload=payload)

    def _persist(self,key,item):
        # The result is already visible. Disk errors must not convert it into
        # a failed job or hide it from later callers.
        with measure('refresh_persist_ms'):
            try:
                self._write_file(key, item)
            except OSError:
                metrics = _current.get()
                if metrics is not None:
                    metrics['refresh_persist_error'] = True

    def _write_file(self,key,item):
        tmp = None
        try:
            self.directory.mkdir(parents=True,exist_ok=True)
            result=list(item['result']);result[2]=result[2].decode('utf8')
            path=self._path(key)
            document = dict(saved=item['saved'], result=result)
            if key[0] in ('card-report', 'matrix'):
                document['stamp'] = item['stamp']
            # Derived selectors can be published by concurrent request threads.
            with NamedTemporaryFile(mode='w', encoding='utf8', dir=self.directory,
                                    suffix='.tmp', delete=False) as handle:
                tmp = Path(handle.name)
                json.dump(document, handle, ensure_ascii=False)
            tmp.chmod(0o600)
            with self._file_commit:
                tmp.replace(path)
            tmp = None
            files = []
            for path in self.directory.glob('*.json'):
                try:
                    files.append((path, path.stat()))
                except FileNotFoundError:
                    continue
            total, now = 0, time.time()
            files.sort(key=lambda entry: entry[1].st_mtime_ns, reverse=True)
            for i, (path, stat) in enumerate(files):
                total += stat.st_size
                age_limit = 7*86400 if path.name.startswith('labels-') else MAX_AGE
                if i >= MAX_KEYS or total > MAX_BYTES or now - stat.st_mtime > age_limit:
                    try:
                        # A concurrent writer may have replaced this name
                        # since our directory snapshot. Never unlink its file.
                        with self._file_commit:
                            if path.stat() == stat:
                                path.unlink(missing_ok=True)
                    except FileNotFoundError:
                        continue
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)

    def _worker(self, jobs=None):
        jobs = self.jobs if jobs is None else jobs
        while True:
            key, compute, version, event, enqueued, job_id = jobs.get()
            started = time.monotonic()
            status = 500
            outcome = 'failed'
            context=request_metrics('refresh-worker');metrics=context.__enter__()
            metrics['refresh_id'] = job_id
            metrics['queue_wait_ms']=round((started-enqueued)*1000,3)
            deadline_token = QUERY_DEADLINE.set(started + JOB_TIMEOUT_SECONDS)
            with self.lock:
                self.job_states[key] = dict(enqueued=enqueued, started=started)
            try:
                if started - enqueued >= JOB_TIMEOUT_SECONDS:
                    raise QueryTimeout('queued_timeout')
                stamp=version();result=compute();status=result[0]
                payload = json.loads(result[2]) if status == 200 and len(result[2]) <= MAX_BYTES // 2 else None
                if isinstance(payload, dict):
                    if not self._compatible(key, payload):
                        from .eligible_snapshot import ResourceBusy
                        raise ResourceBusy('rank_membership_changed')
                    del payload
                    outcome = 'result'
                    item=dict(saved=time.time(),stamp=stamp,result=result,size=len(result[2]),job_id=job_id)
                    with self._gate(key):
                        with self.lock:
                            self._remember(key, item)
                            self.errors.pop(key, None)
                        event.set()
                        self._persist(key,item)
                elif status!=200:
                    outcome = 'lock_timeout' if metrics.get('lock_timeout') else 'failed'
                    with self.lock:self.errors[key]=(time.time(),result,job_id,outcome)
                else:
                    outcome = 'no_result'
                    status = 503
                    result = (503, 'application/json; charset=utf-8', json.dumps(dict(
                        error='统计结果无法保存，请缩小筛选范围后重试。',
                        code='query_result_unavailable'), ensure_ascii=False).encode(), {})
                    with self.lock:
                        self.errors[key] = (time.time(), result, job_id, outcome)
            except Exception as exc:
                # Record code locations only: exception text may contain query
                # values or credentials and must stay out of shared diagnostics.
                import traceback
                metrics['error_type'] = type(exc).__name__
                metrics['error_frames'] = [
                    '%s:%s:%d' % (Path(frame.filename).name, frame.name, frame.lineno)
                    for frame in traceback.extract_tb(exc.__traceback__)[-6:]]
                status=500
                if isinstance(exc,ValueError):status=400
                code=getattr(exc,'code',None)
                if code:
                    # 兜底计算超出资源预算：给明确状态，而不是让请求排队几分钟。
                    status=503;outcome=code
                    wait=int(getattr(exc,'retry_after',30))
                    message = ('本次统计计算已超时，请缩小筛选范围后重试。'
                               if code == 'query_timeout' else
                               '当前资源紧张，统计结果暂不可用；请稍后重试。')
                    payload=dict(error=message,
                                 code=code,retry_after=wait,
                                 task_state='timed_out' if code == 'query_timeout' else 'resource_busy')
                    headers={'Retry-After':str(wait)}
                else:
                    payload=dict(error=str(exc) if status==400 else '统计计算暂未完成，请稍后重试。')
                    headers={}
                result=(status,'application/json; charset=utf-8',
                        json.dumps(payload,ensure_ascii=False).encode(),headers)
                with self.lock:self.errors[key]=(time.time(),result,job_id,outcome)
            finally:
                metrics['refresh_outcome'] = outcome
                with self.lock:
                    self.pending.pop(key,None)
                    self.job_states.pop(key, None)
                    self.durations[key]=time.monotonic()-started
                    self.durations.move_to_end(key)
                    while len(self.durations)>MAX_KEYS:self.durations.popitem(last=False)
                    if status==200:self.errors.pop(key,None)
                    while len(self.errors)>MAX_KEYS:self.errors.popitem(last=False)
                event.set()
                try:
                    self.log.parent.mkdir(parents=True,exist_ok=True)
                    if self.log.exists() and self.log.stat().st_size>1024*1024:self.log.replace(self.log.with_suffix('.previous'))
                    with self.log.open('a',encoding='utf8') as f:f.write(json.dumps(dict(
                        at=time.time(),kind=key[0],status=status,elapsed_ms=round((time.monotonic()-started)*1000),**metrics))+'\n')
                except OSError:pass
                jobs.task_done()
                QUERY_DEADLINE.reset(deadline_token)
                context.__exit__(None,None,None)
