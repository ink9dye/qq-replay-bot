"""Bounded single-flight refresh for expensive web queries; no business rules."""
import hashlib
import json
import queue
import threading
import time
from collections import OrderedDict
from pathlib import Path
from uuid import uuid4
from contextvars import ContextVar

from .web_perf_metrics import _current, request_metrics

MAX_KEYS = 256
MAX_BYTES = 64 * 1024 * 1024
MAX_AGE = 1800
COOLDOWN = 30
JOB_TIMEOUT_SECONDS = 300
HEAVY_KINDS = frozenset(('card-report', 'cards-extra', 'card-table', 'matrix',
                         'recordings', 'roster', 'group-list'))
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

    def _read(self,key):
        try:
            path=self._path(key)
            if path.stat().st_size>MAX_BYTES:return None
            item=json.loads(path.read_text(encoding='utf8'))
            age_limit=7*86400 if key[0] in ('card-options','deck-options') else MAX_AGE
            if not 0<=time.time()-item['saved']<=age_limit:return None
            result=item['result'];result[2]=result[2].encode('utf8')
            if result[0]!=200 or not isinstance(result[3],dict) or not isinstance(json.loads(result[2]),dict):return None
            stamp = item.get('stamp') if key[0] in ('card-report', 'matrix') else None
            if isinstance(stamp, list) and all(isinstance(part, list) for part in stamp):
                stamp = tuple(tuple(part) for part in stamp)
            else:
                stamp = None
            return dict(saved=item['saved'],stamp=stamp,result=tuple(result),size=len(result[2]))
        except (OSError,ValueError,TypeError,KeyError,IndexError):return None

    def _remember(self,key,item):
        self.items[key]=item;self.items.move_to_end(key)
        while len(self.items)>MAX_KEYS or sum(x['size'] for x in self.items.values())>MAX_BYTES:
            self.items.popitem(last=False)

    @staticmethod
    def _present(item,state,refreshing=None):
        status,kind,body,headers=item['result']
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

    def get(self,key,compute,version,ttl,wait=1.0,background=False):
        candidate=key[0] in ('deck-candidates','card-table','group-list')
        labels=key[0] in ('card-options','deck-options')
        maximum=7*86400 if labels else (ttl if candidate else MAX_AGE)
        try:stamp=version()
        except OSError:stamp=None
        now=time.time()
        with self.lock:
            item=self.items.get(key)
            if item is None:
                item=self._read(key)
                if item:self._remember(key,item)
            if item:
                from .statistics_rank_scope import ranked_key, membership_matches
                ranked = ranked_key(key)
                payload = json.loads(item['result'][2])
                if ranked and not membership_matches(self.database, payload, allow_stale=True):
                    self.items.pop(key, None)
                    item = None
            rank_current = (not item or not ranked or membership_matches(self.database, payload))
            age=now-item['saved'] if item else MAX_AGE+1
            if item and rank_current and 0<=age<=ttl and (candidate or (stamp is not None and item['stamp']==stamp)):
                self.items.move_to_end(key)
                self._observe('result', item.get('job_id'))
                return self._present(item,'fresh')
            event, job_id = self.pending.get(key, (None, None))
            outcome = 'pending' if event is not None else 'deferred'
            error=self.errors.get(key)
            # A WAL heartbeat must not trigger a full recompute every few seconds.
            # A result outside its exact version is always explicitly stale.
            duration=self.durations.get(key,0)
            minimum=max(300 if key[0]=='roster' else 30,min(300,duration*2))
            if candidate:minimum=ttl
            if background:minimum=max(minimum,ttl,duration*3)
            retry_blocked=error and now-error[0]<COOLDOWN
            usable=item is not None and 0<=age<=maximum
            # A cold label request must enter the regular bounded queue. Warm
            # labels can still return their last result and refresh in spare time.
            if labels and not usable:
                background=False
            spare=not background or (not self.pending and self.jobs.empty())
            if event is None and (item is None or age>=minimum) and not retry_blocked and spare:
                event = threading.Event()
                job_id = uuid4().hex
                try:
                    jobs = self.jobs if key[0] in HEAVY_KINDS else self.light_jobs
                    jobs.put_nowait((key, compute, version, event, time.monotonic(), job_id))
                    self.pending[key] = (event, job_id)
                    self.job_states[key] = dict(enqueued=time.monotonic(), started=None)
                    outcome = 'pending'
                except queue.Full:
                    event, job_id = None, None
                    outcome = 'queue_full'
            if usable:
                self.items.move_to_end(key)
                result_id = item.get('job_id')
                # A worker publishes the payload before persisting it and waking waiters.
                refreshing = event is not None and job_id != result_id
                self._observe('refreshing' if refreshing else 'result',
                              job_id if refreshing else result_id)
                return self._present(item, 'refreshing' if refreshing else 'stale')
            if retry_blocked:
                self._observe(error[3], error[2])
                return error[1]
        if event and not background:
            event.wait(wait)
            try:stamp=version()
            except OSError:stamp=None
            with self.lock:
                item=self.items.get(key)
                if item and 0<=time.time()-item['saved']<=maximum:
                    state='fresh' if key not in self.pending and stamp is not None and item['stamp']==stamp else 'stale'
                    self._observe('result', item.get('job_id'))
                    return self._present(item,state,refreshing=key in self.pending)
                error=self.errors.get(key)
                if error:
                    self._observe(error[3], error[2])
                    return error[1]
                if event.is_set():
                    outcome = 'no_result'
        return self._pending_reply(key, job_id, outcome)

    def _persist(self,key,item):
        try:
            self.directory.mkdir(parents=True,exist_ok=True)
            result=list(item['result']);result[2]=result[2].decode('utf8')
            path=self._path(key);tmp=path.with_suffix('.tmp')
            document = dict(saved=item['saved'], result=result)
            if key[0] in ('card-report', 'matrix'):
                document['stamp'] = item['stamp']
            tmp.write_text(json.dumps(document,ensure_ascii=False),encoding='utf8')
            tmp.chmod(0o600)
            tmp.replace(path)
            paths=sorted(self.directory.glob('*.json'),key=lambda p:p.stat().st_mtime,reverse=True)
            total=0
            for i,p in enumerate(paths):
                total+=p.stat().st_size
                age_limit=7*86400 if p.name.startswith('labels-') else MAX_AGE
                if i>=MAX_KEYS or total>MAX_BYTES or time.time()-p.stat().st_mtime>age_limit:p.unlink(missing_ok=True)
        except OSError:pass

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
                if status == 200:
                    from .statistics_rank_scope import ranked_key, membership_matches
                    if ranked_key(key) and not membership_matches(self.database, json.loads(result[2]), allow_stale=True):
                        from .eligible_snapshot import ResourceBusy
                        raise ResourceBusy('rank_membership_changed')
                if status==200 and len(result[2])<=MAX_BYTES//2 and isinstance(json.loads(result[2]),dict):
                    outcome = 'result'
                    item=dict(saved=time.time(),stamp=stamp,result=result,size=len(result[2]),job_id=job_id)
                    with self.lock:self._remember(key,item)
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
