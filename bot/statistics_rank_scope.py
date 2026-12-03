"""Request-local side populations; official rank cache contains no game facts."""
from contextlib import contextmanager
from contextvars import ContextVar
from concurrent.futures import ThreadPoolExecutor, wait
from threading import Lock
from pathlib import Path
import json
import time
import hashlib
import sqlite3
from contextlib import closing
from .arena_profile import fetch_profile,parse_profile
from .statistics_rank_cache import load as rank_cache_load,update as rank_cache_update

_CURRENT=ContextVar('card_side_population',default=None)
_POOL=ThreadPoolExecutor(max_workers=4,thread_name_prefix='statistics-rank')
_LOCK=Lock();_CACHE={};_PENDING={};_RETRY={}
RANK_MAX_AGE = 6 * 3600


def membership_version(database, now=None, *, ranks=None):
    """One shared eligibility identity; timestamps and within-range moves do not change it."""
    now = time.time() if now is None else float(now)
    if isinstance(database, sqlite3.Connection):
        db = database
        data_dir = _data_dir(db)
        members = sorted(str(r[0]).strip() for r in db.execute('SELECT player FROM stat_current_top100'))
    else:
        database = Path(database)
        with closing(sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True, timeout=1)) as db:
            members = sorted(str(r[0]).strip() for r in db.execute('SELECT player FROM stat_current_top100'))
        data_dir = database.parent
    if ranks is None:
        ranks = _stored_ranks(data_dir, now, max_age=RANK_MAX_AGE)
    top200 = sorted(set(members) | {name for name, (rank, _) in ranks.items() if 0 < rank <= 200})
    return hashlib.sha256(json.dumps([members, top200], ensure_ascii=False).encode()).hexdigest()


def membership_matches(database, payload, now=None, *, allow_stale=False):
    """Readers may reuse an identified snapshot; refresh/publication stays strict."""
    try:
        version = payload.get('rank_membership_version') if isinstance(payload, dict) else None
        if not isinstance(version, str) or not version:
            return False
        return allow_stale or version == membership_version(database, now)
    except (OSError, sqlite3.Error, ValueError, TypeError):
        return False


def ranked_key(key):
    from urllib.parse import parse_qs
    if not key or len(key) < 2 or key[0] == 'deck-detail' or not isinstance(key[1], str):
        return False
    args = parse_qs(key[1])
    return any(args.get(field) == ['200'] for field in ('self_range', 'opponent_range'))


def parse_ranges(args):
    if 'internal' in args and args['internal'] not in (['0'],['1']):
        raise ValueError('internal 只支持 0 或 1。')
    result=[]
    for key,default in [('self_range','100'),('opponent_range','all')]:
        values=args.get(key,[default])
        if len(values)!=1 or values[0] not in ('100','200','all'):raise ValueError('双方范围只支持前100、前200或全部，且不可重复。')
        result.append(values[0])
    if args.get('internal',['0'])==['1']:
        if any(key in args and value!='100' for key,value in zip(('self_range','opponent_range'),result)):
            raise ValueError('前100内战要求双方范围均为前100。')
        result=['100','100']
    return tuple(result)


def current():return _CURRENT.get()


def _data_dir(db):
    database=db.execute('PRAGMA database_list').fetchone()[2]
    return Path(database).parent if database else None


def _stored_ranks(data_dir,now,max_age=14*86400):
    """两处名次快照，只读：
    1) statistics-rank-cache.json（dashboard/命名/采集都在写，可能被迟到的请求整份改写）；
    2) rank-scope-index.json（旧版索引，仅在有效年龄内兼容读取；新刷新任务不再重复写它）。
    max_age 默认 14 天（与对局保留/统计窗口一致）；超期快照不认。
    """
    if data_dir is None:return {}
    try:result=dict(rank_cache_load(data_dir,now,ttl=max_age))
    except (OSError,ValueError,TypeError):result={}
    try:payload=json.loads((Path(data_dir)/'rank-scope-index.json').read_text(encoding='utf-8'))
    except (OSError,ValueError,TypeError):payload=None
    if isinstance(payload,dict) and isinstance(payload.get('players'),dict):
        saved=payload.get('saved_at')
        saved=float(saved) if isinstance(saved,(int,float)) else 0.0
        # 快照超过 max_age 就当没有：定时器停摆时宁可回到“只认共享缓存”，也不用旧名次冒充。
        if 0<=now-saved<=max_age:
            for name,rank in payload['players'].items():
                if isinstance(rank,int) and rank>0:result.setdefault(str(name).strip(),(rank,saved))
    return result


def stored_ranks(db,now,max_age=14*86400):
    """只读两份名次快照（dashboard 缓存 + rank-scope 索引），超过 max_age 的快照按没有算。"""
    return _stored_ranks(_data_dir(db),now,max_age=max_age)


@contextmanager
def population_scope(own='100',opponent='all',*,track_unresolved_games=False):
    if own not in ('100','200','all') or opponent not in ('100','200','all'):raise ValueError('invalid_side_range')
    scope=dict(own=own,opponent=opponent,unknown=set(),pending=set())
    if track_unresolved_games:
        scope['unresolved_games']=set()
    token=_CURRENT.set(scope)
    try:yield _CURRENT.get()
    finally:_CURRENT.reset(token)


@contextmanager
def investment_scope():
    scope=current()
    if scope is None:yield;return
    # Latest build per person must not be replaced by an older matching opponent.
    token=_CURRENT.set(dict(scope,opponent='all'))
    try:yield
    finally:_CURRENT.reset(token)


def scoped_query(ranges,call):
    with population_scope(*ranges) as scope:
        result=call()
        if '200' in ranges:
            result['rank_membership_version'] = scope.get('rank_membership_version')
        result['range_filter_version']=1
        result['rank_scope']=dict(self_range=scope['own'],opponent_range=scope['opponent'],
            unknown_rank_players=len(scope['unknown']),pending_rank_players=len(scope['pending']),
            complete=not scope['unknown'],rank_source='official_top100_and_per_player',rank_max_age_seconds=RANK_MAX_AGE)
        return result


def ranks_for(players,now,*,max_age=120):
    """Bounded queued lookups, at most one second waiting; fail closed, no disk."""
    now=time.time()  # Profile freshness uses the actual clock, not replay timestamps.
    with _LOCK:
        for name,(future,started) in list(_PENDING.items()):
            if not future.done():continue
            del _PENDING[name]
            try:
                payload=future.result()
                if isinstance(payload,list):payload=payload[0] if len(payload)==1 else None
                if not isinstance(payload,dict):raise ValueError()
                rank = parse_profile(payload,name,started)['rank']
                if _CACHE.get(name, (None, 0))[1] <= started:
                    _CACHE[name]=(rank,started)
                _RETRY[name]=now+120
            except Exception:_CACHE.pop(name,None);_RETRY[name]=now+60
        for name in list(_CACHE):
            if not 0<=now-_CACHE[name][1]<max_age:del _CACHE[name]
        for name in list(_RETRY):
            if now-_RETRY[name]>600:del _RETRY[name]
        futures=[]
        for name in sorted(players,key=lambda n:(_RETRY.get(n,0),n)):
            if name in _CACHE:continue
            if name not in _PENDING and now>=_RETRY.get(name,0) and len(_PENDING)<32:
                _PENDING[name]=(_POOL.submit(fetch_profile,name),now);_RETRY[name]=now+120
            if name in _PENDING:futures.append(_PENDING[name][0])
        if len(_CACHE)>10000:
            for name in sorted(_CACHE,key=lambda n:_CACHE[n][1])[:len(_CACHE)-10000]:del _CACHE[name]
        result={n:_CACHE[n][0] for n in players if n in _CACHE}
    if futures:
        wait(futures,timeout=1)
        # Harvest finished results without scheduling more requests this time.
        with _LOCK:
            for name in players:
                item=_PENDING.get(name)
                if not item or not item[0].done():continue
                future,started=item;del _PENDING[name]
                try:
                    payload=future.result()
                    if isinstance(payload,list):payload=payload[0] if len(payload)==1 else None
                    if not isinstance(payload,dict):raise ValueError()
                    rank=parse_profile(payload,name,started)['rank']
                    if 0<=time.time()-started<max_age:
                        if _CACHE.get(name,(None,0))[1] <= started:
                            _CACHE[name]=(rank,started)
                        result[name]=_CACHE[name][0]
                except Exception:_RETRY[name]=now+60
    return result


def persist_ranks(data_dir, values):
    """Persist only original official check times, including explicit rank zero."""
    with _LOCK:
        checked = {name: _CACHE[name][1] for name, rank in values.items()
                   if name in _CACHE and _CACHE[name][0] == rank}
    for stamp in sorted(set(checked.values())):
        rank_cache_update(data_dir, {name:values[name] for name, at in checked.items() if at==stamp}, stamp)


def filter_rows(db,rows,state,now,*,pairs=None):
    scope=current()
    if scope is None:return rows
    known={r['player']:r['rank'] for r in state['members']}
    if pairs is None:
        from .statistics_match_identity import view_pairs
        pairs = view_pairs(db)
    candidates=set()
    for row in rows:
        if scope['own']=='200':candidates.add(row['player'])
        if scope['opponent']=='200':candidates.update(pairs.get(row['digest'],set())-{row['player']})
    candidates-=known.keys()
    data_dir=_data_dir(db)
    # 磁盘缓存的新鲜度按实际时钟算：查询的 now 可能是排队前的旧时刻。
    wall=time.time()
    stored=(_stored_ranks(data_dir,wall,max_age=RANK_MAX_AGE)
            if '200' in (scope['own'], scope['opponent']) else {})
    if stored:
        # 已有名次先喂内存缓存，只有真正缺的才排进官方接口队列。
        # 已存在但已过期的条目必须刷新时间戳，否则会被 ranks_for 清掉后整轮变成未知。
        with _LOCK:
            for name in candidates:
                hit=stored.get(name.strip())
                if hit is None:continue
                cached=_CACHE.get(name)
                if cached is None or cached[1] < hit[1]:_CACHE[name]=(hit[0],hit[1])
    extra=ranks_for(candidates,now,max_age=RANK_MAX_AGE) if candidates else {}
    if extra and data_dir is not None:
        # 新查到的名次写回磁盘，下一次请求就不必再查。
        try:persist_ranks(data_dir, extra)
        except (OSError,TypeError):pass
        # Qualify and stamp the same persisted snapshot. A failed bounded write
        # must not label memory-only ranks as a published shared population.
        stored = _stored_ranks(data_dir, wall, max_age=RANK_MAX_AGE)
        extra = {name:stored[name.strip()][0] for name in candidates if name.strip() in stored}
    scope['unknown'].update(candidates-extra.keys())
    scope['rank_membership_version'] = membership_version(db, wall, ranks=stored)
    with _LOCK:scope['pending'].update(candidates&_PENDING.keys())
    def accept(name,choice):
        if choice=='all':return True
        if choice=='100':return name in known
        value=known.get(name,extra.get(name))
        return None if value is None else 0<value<=200
    result=[]
    unresolved=scope.get('unresolved_games')
    for row in rows:
        other=pairs.get(row['digest'],set())-{row['player']}
        own_ok=accept(row['player'],scope['own'])
        if scope['opponent']=='all':
            opponent_ok=True
        else:
            opponent_ok=len(other)==1 and accept(next(iter(other)),scope['opponent'])
        if own_ok is not True or opponent_ok is not True:
            if (unresolved is not None and own_ok is not False and opponent_ok is not False
                    and (row.get('observed_game_no') or 0)>0):
                unresolved.add(row['digest'])
            continue
        row['rank']=known.get(row['player'],extra.get(row['player']))
        result.append(row)
    return result
