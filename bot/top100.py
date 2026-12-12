"""官方当前竞技前100；成功全量替换，失败保留最后一次完整名单。"""
from __future__ import annotations

import argparse
import json
import math
import time
import socket
import ssl
from urllib.error import HTTPError, URLError
from pathlib import Path
from urllib.request import Request, urlopen

from . import statistics_quality
from .web_perf_metrics import measure,add_metric
import threading

_ALIVE_CACHE = {}
_ALIVE_FILES = {'at': 0.0, 'paths': None}
_ALIVE_TTL = 60.0
# 存活判定是文件还在不在：文件在就信任久一点；判定为不在只信任 60 秒，
# 否则录像文件比库行晚到时会被人为排除半小时。
_ALIVE_VERDICT_TTL = 1800.0
_ALIVE_LOCK = threading.Lock()


def _alive_verdict_ttl(ok):
    return _ALIVE_VERDICT_TTL if ok else _ALIVE_TTL

SOURCE='https://sapi.moecube.com:444/ygopro/arena/users?o=pt'
REFRESH_SECONDS=120
STALE_SECONDS=600
SCHEMA='''
CREATE TABLE IF NOT EXISTS stat_roster_state (
 singleton INTEGER PRIMARY KEY CHECK(singleton=1), version INTEGER NOT NULL DEFAULT 0,
 updated_at REAL, last_attempt REAL, last_error TEXT, source TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS stat_current_top100 (
 player TEXT PRIMARY KEY, rank INTEGER NOT NULL UNIQUE CHECK(rank BETWEEN 1 AND 100),
 points REAL NOT NULL, official_id TEXT
);
'''


def initialize(db):
    db.executescript(SCHEMA)
    columns={r[1] for r in db.execute('PRAGMA table_info(stat_roster_state)')}
    if 'consecutive_failures' not in columns:
        db.execute('ALTER TABLE stat_roster_state ADD COLUMN consecutive_failures INTEGER NOT NULL DEFAULT 0')
    db.execute('INSERT OR IGNORE INTO stat_roster_state(singleton,source) VALUES(1,?)',(SOURCE,))
    db.commit()


def parse(payload):
    if not isinstance(payload,list) or len(payload)!=100:
        raise ValueError('incomplete_roster')
    result=[];names=set();previous=math.inf
    for rank,row in enumerate(payload,1):
        if not isinstance(row,dict):raise ValueError('invalid_roster_row')
        name=row.get('username');score=row.get('pt')
        if (not isinstance(name,str) or not name.strip() or len(name)>128
                or any(c in name for c in '\0\r\n') or name in names or isinstance(score,bool)):
            raise ValueError('invalid_roster_identity')
        try:score=float(score)
        except (TypeError,ValueError):raise ValueError('invalid_roster_score') from None
        if not math.isfinite(score) or not 0<=score<=1e9 or score>previous:
            raise ValueError('invalid_roster_order')
        previous=score;names.add(name)
        official_id=row.get('id')
        result.append(dict(player=name,rank=rank,points=score,
                           official_id=str(official_id) if type(official_id) is int and official_id>0 else None))
    return result


def error_category(error):
    """固定类别，不把可能包含代理认证信息的异常原文写入日志。"""
    if isinstance(error, HTTPError):return 'http_'+str(error.code)
    if isinstance(error, URLError):return error_category(error.reason)
    if isinstance(error, (TimeoutError, socket.timeout)):return 'timeout'
    if isinstance(error, socket.gaierror):return 'dns'
    if isinstance(error, ssl.SSLError):return 'tls'
    if isinstance(error, OSError):return 'connection'
    if isinstance(error, (ValueError,TypeError)):return 'invalid_response'
    return 'network_error'


def fetch():
    request=Request(SOURCE,headers={'User-Agent':'qq-replay-bot/current-top100'})
    for attempt in range(2):
        try:
            with urlopen(request,timeout=8) as response:
                body=response.read(2*1024*1024+1)
                if len(body)>2*1024*1024:raise ValueError('roster_too_large')
                payload=json.loads(body)
                parse(payload)
                return payload
        except OSError as error:
            if attempt or (isinstance(error,HTTPError) and error.code not in (408,429) and error.code<500):raise
            time.sleep(0.5)


def replace(db,payload,now):
    members=parse(payload)  # 必须先验证100名完整且有序，失败不能清空原名单。
    db.execute('DELETE FROM stat_current_top100')
    db.executemany('INSERT INTO stat_current_top100 VALUES(?,?,?,?)',
                   [(m['player'],m['rank'],m['points'],m['official_id']) for m in members])
    db.execute('UPDATE stat_roster_state SET version=version+1,updated_at=?,last_attempt=?,last_error=NULL,consecutive_failures=0 WHERE singleton=1',
               (float(now),float(now)))
    return snapshot(db,now)


def failed(db,now,error):
    db.execute('UPDATE stat_roster_state SET last_attempt=?,last_error=?,consecutive_failures=consecutive_failures+1 WHERE singleton=1',
               (float(now),str(error)[:80]))


def snapshot(db,now):
    state=dict(db.execute('SELECT * FROM stat_roster_state WHERE singleton=1').fetchone())
    state['members']=[dict(r) for r in db.execute('SELECT * FROM stat_current_top100 ORDER BY rank')]
    state['available']=len(state['members'])==100 and state['updated_at'] is not None
    state['stale']=not state['available'] or bool(state['last_error']) or float(now)-state['updated_at']>STALE_SECONDS
    state['age_seconds']=max(0,float(now)-state['updated_at']) if state['updated_at'] is not None else None
    return state


def _player_pairs(db, digests):
    """Keep restricted player requests on view_pairs' indexed lookup path."""
    from .statistics_match_identity import view_pairs
    keys = list(digests)
    pairs = {}
    for start in range(0, len(keys), 400):
        pairs.update(view_pairs(db, set(keys[start:start + 400])))
    return pairs


def eligible_views(db,replay_root,now,internal_only=False,scope='default',series_catalog=None,player=None,check_files=True,annotate_series=True,with_diagnostics=True,*,reuse_context=False,scoped_quality=False,players=None,digests=None):
    """不聚合的动态有效视角：掉榜立即无效，重回恢复未到期事实。

    digests 只用于增量快照：把同一套 SQL/配对/名次过滤限制在给定 digest 集合，
    仍是原来的一次真实输出，不改变口径。
    """
    from .share import safe_replay_file
    from .card_series import reference,annotate,SEMANTICS
    series_catalog=series_catalog or reference(db)
    series_reference=dict(status=series_catalog['status'],revision=series_catalog['revision'],semantics=SEMANTICS)
    with measure('eligible_sql_ms'):
        state=snapshot(db,now)
        from .statistics_rank_scope import current,filter_rows
        population_scope=current()
        wide_population=population_scope is not None and population_scope['own']!='100'
        revision=db.execute('SELECT revision FROM stat_classification_state WHERE singleton=1').fetchone()[0]
        if with_diagnostics:
            # Read each view and its game once for all four counters. Only
            # current, unexpired views can contribute to the exclusion count.
            counts=db.execute(
                'SELECT COALESCE(SUM(g.expires_at>:now AND m.player IS NOT NULL),0), '
                'COALESCE(SUM(CASE WHEN g.expires_at>:now AND m.player IS NOT NULL '
                'THEN EXISTS(SELECT 1 FROM stat_exclusions e '
                "WHERE e.digest=v.digest AND (e.player='' OR e.player=v.player) AND e.scope=:scope) "
                'ELSE 0 END),0), COALESCE(SUM(g.expires_at<=:now),0), '
                'COALESCE(SUM(g.expires_at>:now AND m.player IS NULL),0) '
                'FROM stat_views v JOIN stat_games g ON g.digest=v.digest '
                'LEFT JOIN stat_current_top100 m ON m.player=v.player',
                {'now':float(now),'scope':scope}).fetchone()
            diagnostics=dict(
                population='current_roster_before_optional_internal_filter',
                current_unexpired_views=counts[0],
                excluded_current_views=counts[1],
                expired_views=counts[2],
                unexpired_outside_roster_views=counts[3])
        else:
            diagnostics = {}
        if not state['available'] and player is None and players is None and not wide_population:return dict(roster=state,classification_revision=revision,views=[],diagnostics=diagnostics,series_reference=series_reference)
        sql=('SELECT v.*,g.recorded_at,g.received_at,g.expires_at,m.rank,b.deck_type,b.classification_status,b.classification_source,b.series_status,b.main_complete,b.extra_complete,b.side_complete FROM stat_views v '
             'JOIN stat_games g ON g.digest=v.digest JOIN stat_current_top100 m ON m.player=v.player '
             'JOIN stat_builds b ON b.fingerprint=v.build '
             'WHERE g.expires_at>? AND NOT EXISTS(SELECT 1 FROM stat_exclusions e WHERE e.digest=v.digest '
             'AND (e.player=\'\' OR e.player=v.player) AND e.scope=?) ')
        if internal_only:
            sql+=('AND EXISTS(SELECT 1 FROM stat_views opponent JOIN stat_current_top100 other '
                  'ON other.player=opponent.player WHERE opponent.digest=v.digest AND opponent.player!=v.player) ')
        params=(float(now),scope)
        if player is not None:
            sql=sql.replace('JOIN stat_current_top100 m ON m.player=v.player','LEFT JOIN stat_current_top100 m ON m.player=v.player')
            sql+='AND v.player=? '
            params+=(player,)
        elif players is not None:
            sql=sql.replace('JOIN stat_current_top100 m ON m.player=v.player','LEFT JOIN stat_current_top100 m ON m.player=v.player')
            sql+='AND v.player IN ('+','.join('?' for _ in players)+') '
            params+=tuple(players)
        if wide_population:sql=sql.replace('JOIN stat_current_top100 m ON m.player=v.player','LEFT JOIN stat_current_top100 m ON m.player=v.player')
        if digests is not None:
            values=[str(digest) for digest in digests]
            if not values:
                return dict(roster=state,classification_revision=revision,views=[],diagnostics=diagnostics,series_reference=series_reference)
            sql+='AND v.digest IN ('+','.join('?' for _ in values)+') '
            params+=tuple(values)
        rows=[dict(r) for r in db.execute(sql+'ORDER BY g.recorded_at,v.digest,v.player_index',params)]
    if statistics_quality.enabled(db):
        excluded=(statistics_quality.excluded_for_views(db, rows)
                  if scoped_quality else statistics_quality.excluded_digests(db))
        before_quality=len(rows)
        if excluded:rows=[row for row in rows if row['digest'] not in excluded]
        diagnostics['quality_filter']=dict(enabled=True,excluded_digests=len(excluded),
            excluded_views=before_quality-len(rows))
    with measure('eligible_source_ms'):
        if check_files:
            source_hits=0;source_misses=0
            now_mono=time.monotonic()
            with _ALIVE_LOCK:
                cached_paths=_ALIVE_FILES['paths'] if now_mono-_ALIVE_FILES['at']<=_ALIVE_TTL else None
                cached_alive=dict(_ALIVE_CACHE)
            file_paths = cached_paths
            alive={}
            from .replay_alive import new_state as _alive_state,path_alive as _path_alive
            root_resolved=replay_root.resolve();dir_cache={}
            _alive=_alive_state(replay_root)
            fresh={}
            for row in rows:
                digest=row['digest']
                if digest in alive:continue
                hit=cached_alive.get(digest)
                if hit is not None and 0.0<=now_mono-hit[0]<=_alive_verdict_ttl(hit[1]):
                    source_hits+=1;alive[digest]=hit[1];continue
                source_misses+=1
                if source_misses == 1:
                    add_metric('source_index_cache_hits', int(file_paths is not None))
                    add_metric('source_index_cache_misses', int(file_paths is None))
                    if file_paths is None:
                        with measure('eligible_source_index_ms'):
                            file_paths = {}
                            for file_row in db.execute(
                                    'SELECT f.digest,r.rel_path FROM stat_files f JOIN replays r ON r.id=f.replay_id'):
                                file_paths.setdefault(file_row['digest'], []).append(file_row['rel_path'])
                            with _ALIVE_LOCK:
                                _ALIVE_FILES.update(at=now_mono, paths=file_paths)
                ok=any(_path_alive(replay_root,rel_path,_alive)
                       for rel_path in file_paths.get(digest,()))
                alive[digest]=ok;fresh[digest]=(now_mono,ok)
            add_metric('source_index_skipped', int(source_misses == 0))
            if fresh:
                with _ALIVE_LOCK:
                    _ALIVE_CACHE.update(fresh)
                    if len(_ALIVE_CACHE)>40000:
                        _ALIVE_CACHE.clear();_ALIVE_CACHE.update(fresh)
            add_metric('source_cache_hits',source_hits)
            add_metric('source_cache_misses',source_misses)
        else:
            alive={row['digest']: True for row in rows}
    if annotate_series:
        # Scoped quality callers are short-lived/light builds: compute the same
        # selected rows without loading or rewriting the whole persistent cache.
        annotate(db,rows,series_catalog,persist=not scoped_quality)
    from .statistics_match_identity import identity_context, inherit_first_game_types, view_pairs
    # Rank filtering and match identity use the same actual opponent pairs.
    pairs = None
    if scoped_quality and (player is not None or players is not None):
        # A busy player's history can cross the wide-population scan threshold.
        # Fetch both participants, even when the opponent was not selected.
        with measure('eligible_pairs_ms'):
            pairs = _player_pairs(db, {row['digest'] for row in rows})
    elif population_scope is not None:
        with measure('eligible_pairs_ms'):
            pairs = view_pairs(db, {row['digest'] for row in rows}) if rows else {}
    # Only eligible, source-present first games may supply a later game's identity.
    available = [row for row in rows if alive[row['digest']]]
    with measure('eligible_identity_ms'):
        context = identity_context(db, {row['digest'] for row in available}, pairs=pairs)
        inherit_first_game_types(db, available, context=context)
    revision=db.execute('SELECT revision FROM stat_classification_state WHERE singleton=1').fetchone()[0]
    if population_scope is not None:
        before_range=len(rows)
        with measure('eligible_rank_ms'):
            rows=filter_rows(db,rows,state,now,pairs=pairs)
        diagnostics.update(population='selected_self_and_opponent_rank_ranges',before_rank_range_views=before_range,rank_range_excluded_views=before_range-len(rows))
    diagnostics.update(after_scope_and_internal_views=len(rows),missing_source_views=sum(not alive[r['digest']] for r in rows))
    # 没有局次信息的录像不进入任何统计：无法判断是第几局，就不能当主卡/换备基准。
    before_game_no=len(rows)
    rows=[r for r in rows if isinstance(r.get('observed_game_no'),int) and r['observed_game_no']>0]
    diagnostics.update(views_without_game_no=before_game_no-len(rows),after_game_no_filter_views=len(rows))
    result=dict(roster=state,classification_revision=revision,views=[r for r in rows if alive[r['digest']]],diagnostics=diagnostics,series_reference=series_reference)
    if reuse_context:
        result.update(identity=context,source_alive=alive)
    return result


def main():
    from .store import Store
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--refresh',action='store_true',help='立即刷新一次官方完整榜单')
    parser.add_argument('--members',action='store_true',help='输出100名玩家及排名')
    parser.add_argument('--capture',action='store_true',help='同时显示当前进程最近的采集状态；updated_at标注新鲜度')
    args=parser.parse_args();root=args.root.resolve()
    cfg=json.loads((root/'config.json').read_text(encoding='utf-8-sig'))
    data=Path(cfg.get('data_dir') or root/'data')
    store=Store(data/'bot.sqlite3')
    try:
        if args.refresh:
            try:store.replace_top100(fetch(),time.time())
            except (OSError,ValueError,TypeError):store.top100_failed(time.time(),'refresh_failed')
        state=store.top100_snapshot(time.time())
        if not args.members:state['member_count']=len(state.pop('members'))
        if args.capture:
            try:state['capture']=json.loads((data/'capture-status.json').read_text(encoding='utf-8'))
            except (OSError,ValueError):state['capture']=None
        print(json.dumps(state,ensure_ascii=False))
        return 0 if state['available'] else 1
    finally:store.close()


if __name__=='__main__':raise SystemExit(main())
