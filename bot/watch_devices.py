"""QQ text view of worker capacity, queues and the latest received small games."""
import json
import sqlite3
import time
from contextlib import closing
from datetime import datetime,timezone,timedelta
from pathlib import Path
from .device_dashboard import DeviceDashboard
from .watch_receipts import read_receipts

TZ=timezone(timedelta(hours=8))


def clean(value,limit=100):
    return ' '.join(str(value).split()).replace('[','［').replace(']','］')[:limit]


def stamp(value):
    try:return datetime.fromtimestamp(float(value),TZ).strftime('%m-%d %H:%M:%S')
    except (TypeError,ValueError,OverflowError,OSError):return '时间未记录'


def recent_games(data_dir, recordings, stored=None):
    rows=sorted(read_receipts(Path(data_dir)/'watch-receipts.json'),key=lambda r:r.get('received_at',0),reverse=True)
    seen=set();result=[]
    for row in rows:
        if row['digest'] not in seen:
            seen.add(row['digest']);result.append(row)
        if len(result)==9:return result
    for row in recordings:
        if row['digest'] in seen:continue
        seen.add(row['digest'])
        result.append(dict(digest=row['digest'],players=row['players'],worker='',received_at=None,
                           saved_at=row.get('saved_at')))
        if len(result)==9:break
    # 来源记录是后加的：没有 receipt 时回退到数据库尾部有界查询，避免明明入库却显示 0。
    for row in (stored or []):
        if len(result)==9:break
        digest=row.get('digest')
        if not digest or digest in seen:continue
        seen.add(digest)
        result.append(dict(digest=digest,players=row.get('players') or [],
                           worker='数据库入库（来源未记录）',received_at=None,saved_at=row.get('saved_at'),
                           recorded_at=row.get('recorded_at')))
    return result


def _gap(value):
    value=max(0,int(value))
    if value<60:return '%d 秒'%value
    minutes=value//60
    if minutes<60:return '%d 分钟'%minutes
    hours,rest=divmod(minutes,60)
    return ('%d 小时 %d 分钟'%(hours,rest)) if rest else ('%d 小时'%hours)


def game_details(database, games, limit=9):
    """Enrich only the nine displayed digests; no replay parsing or fact writes."""
    result=[dict(game) for game in games[:max(1,min(60,int(limit)))]]
    digests=list(dict.fromkeys(g['digest'] for g in result if g.get('digest')))
    if not digests:return result
    outcomes={};identities={}
    try:
        with closing(sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro',uri=True,timeout=1)) as db:
            db.row_factory=sqlite3.Row
            db.execute('BEGIN')
            marks=','.join('?' for _ in digests)
            for row in db.execute('SELECT digest,player,outcome FROM stat_views WHERE digest IN ('+marks+')',digests):
                outcomes.setdefault(row['digest'],{})[row['player']]=row['outcome']
            from .statistics_match_identity import identity_metadata
            try:identities=identity_metadata(db,digests)
            except (sqlite3.Error,OSError,ValueError,TypeError):pass
    except (sqlite3.Error,OSError):pass
    for game in result:
        proof=identities.get(game.get('digest'))
        game['game_no']=proof[1] if proof and type(proof[1]) is int and proof[1]>0 and proof[2] is True else None
        game['outcomes']=outcomes.get(game.get('digest'),{})
    return result


def recording_counts(service):
    """Reuse the existing counter; device status must never build ranked facts."""
    from .game_counts import GameCounter
    counter=getattr(service,'_game_counter',None)
    if counter is None:
        counter=GameCounter(service.store.path,service.data_dir,service.clock)
        service._game_counter=counter
    results=[]
    for options in ({},dict(limit=200,internal=True,snapshot_only=True)):
        try:results.append(counter.query(**options))
        except (sqlite3.Error,OSError,ValueError):results.append(None)
    return results


def format_status(snapshot, games, capture, now, activity=None, counts=None):
    fresh=snapshot.get('remote_ok',False)
    workers=[w for w in snapshot.get('workers',[]) if w.get('online')]
    offline=len([w for w in snapshot.get('workers',[]) if not w.get('online')])
    capture_fresh=0<=now-float(capture.get('updated_at') or 0)<=90
    local=int(capture.get('active_observations') or 0) if capture_fresh else None
    waiting=str(max(0,int(capture.get('waiting_rooms') or 0))) if capture_fresh else '未知（采集状态过期）'
    summary=snapshot.get('summary') or {}
    total=str(summary.get('active',0)+local) if fresh and local is not None else '未知'
    lines=['观战设备｜'+stamp(now)+' 北京时间',f'正在观战：{total} 个房间',
           f'等待观战：{waiting} 个房间','']
    if counts is not None:
        saved,ranked=counts
        lines.append(f"已存录像：{saved['count']} 局" if saved is not None else '已存录像：暂不可用')
        lines.append(f"其中前200内战：{ranked['count']} 局（已核验）" if ranked is not None
                     else '其中前200内战：暂不可用（资格预存待刷新）')
        lines.append('按录像指纹去重，一局只计一次；仅当前保留28天，非累计。')
        lines.append('前200内战要求双方当前名次均为1–200；未知/待定不计。')
        if saved is not None:lines.append('总数核验：'+stamp(saved['at']))
        if ranked is not None:lines.append('内战预存：'+stamp(ranked['at'])+'（刷新前新录像尚未计入）')
        lines.append('')
    if fresh:
        lines.append(f'在线设备：{len(workers)} 台（使用 / 客户端容量）'+(f'，另有 {offline} 台离线' if offline else ''))
        groups={row['ip']:row for row in snapshot.get('ips',[])}
        for w in workers[:30]:
            group=groups.get(w.get('ip'),{})
            free=max(0,min(w['capacity']-w['active'],group.get('limit',w['capacity'])-group.get('active',w['active'])))
            lines.append(f"• {clean(w['name'],64)}：{w['active']}/{w['capacity']}，当前最多再接 {free}")
        if not workers:lines.append('暂无在线设备。')
        lines.append('同一出口的设备共享 IP 余量，“再接”数量不可直接相加。')
    else:lines.append('设备心跳暂时无法读取，未把旧状态当作当前在线。')
    ingest=(activity or {}).get('ingest') or {}
    if activity is not None:
        last=ingest.get('last_saved_at')
        if last:
            lines.append(f"最近入库：{stamp(last)}（{_gap(now-last)}前）· 近 1 小时 {ingest.get('count_1h',0)} 场"
                         f" · 近 24 小时 {ingest.get('count_24h',0)} 场")
            if fresh and summary.get('active',0)>0 and now-last>1800:
                lines.append(f"⚠ 观战端仍在进房，但已 {_gap(now-last)}没有新录像入库；可能平台未下发回放"
                             "（同账号多房间会被限制），或上传失败。")
        else:lines.append('最近入库：暂无记录')
    attributed=all(g.get('received_at') is not None for g in games)
    if games and attributed:
        header=f'最近收到的小局（{len(games)}/9，按录像去重）：'
    elif games:
        header=f'最近收到 / 入库的小局（{len(games)}/9，按录像去重；来源优先取接收记录）：'
    else:
        header='最近收到的小局（0/9，按录像去重）：'
    lines+=['',header]
    for i,g in enumerate(games,1):
        names=' vs '.join(clean(p,70) for p in g.get('players',[])[:4]) or '玩家未记录'
        worker=clean(g.get('worker') or ('历史未记录来源' if g.get('received_at') is None else '来源未确认'),64)
        parts=['来源：'+worker]
        parts.append('第%d局'%g['game_no'] if g.get('game_no') else '局次未确认')
        labels={'win':'胜','loss':'负','draw':'平'}
        outcomes=g.get('outcomes') or {}
        parts.append('；'.join(clean(p,70)+'：'+labels.get(outcomes.get(p),'胜负未知')
                              for p in g.get('players',[])[:4]) or '胜负未知')
        if g.get('received_at') is not None:parts.append('接收 '+stamp(g['received_at']))
        else:parts.append('入库 '+stamp(g.get('saved_at'))+'（接收时间未记录）')
        if g.get('recorded_at'):parts.append('录制 '+stamp(g['recorded_at']))
        lines.append(f'{i}. {names}\n   '+'｜'.join(parts))
    if not games:lines.append('来源记录启用后尚未收到小局录像；不回扫旧录像。')
    lines.append('等待包含未到入场时间和待设备接单；已认领不等于录像已收到。')
    return '\n'.join(lines)


def device_message(service):
    dashboard=getattr(service,'_device_dashboard',None)
    if dashboard is None:
        cfg=service.config
        remote=cfg.get('remote') or (cfg.get('watch') or {}).get('remote') or {}
        dashboard=DeviceDashboard(service.store.path,service.replay_root,str(remote.get('token') or ''),clock=service.clock,include_recordings=False)
        service._device_dashboard=dashboard
    snapshot=dashboard.snapshot()
    try:activity=dashboard.activity(9)
    except Exception:activity=None
    try:capture=json.loads((service.data_dir/'capture-status.json').read_text(encoding='utf-8'))
    except (OSError,ValueError):capture={}
    stored=(activity or {}).get('games') or []
    games=recent_games(service.data_dir,snapshot.get('recordings',[]),stored)
    return format_status(snapshot,game_details(service.store.path,games),capture,float(service.clock()),
                         activity,recording_counts(service))
