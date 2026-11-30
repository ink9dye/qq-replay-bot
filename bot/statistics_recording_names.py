"""Display/download names from original observations; no stored replay is renamed."""
import hashlib
import re
from datetime import datetime, timedelta, timezone
from .statistics_match_identity import identity_metadata

CST=timezone(timedelta(hours=8))


def catalog(db,player):
    rows=[dict(r)for r in db.execute('SELECT v.digest,g.received_at FROM stat_views v JOIN stat_games g ON g.digest=v.digest WHERE v.player=?',(player,))]
    digests={r['digest']for r in rows};meta=identity_metadata(db,digests)
    pairs={}
    for r in db.execute('SELECT digest,player FROM stat_views'):
        if r['digest']in digests:pairs.setdefault(r['digest'],[]).append(r['player'])
    groups={}
    for row in rows:
        m=meta.get(row['digest']);pair=tuple(sorted(pairs.get(row['digest'],[])))
        key=(m[0],pair)if m and m[0]and len(pair)==2 else ('single:'+row['digest'],pair)
        groups.setdefault(key,[]).append(row)
    days={}
    for key,group in groups.items():
        stamp=min(r['received_at']for r in group);day=datetime.fromtimestamp(stamp,CST).date()
        days.setdefault(day,[]).append((stamp,repr(key),group))
    result={}
    for day,groups_in_day in days.items():
        for number,(_,key,group)in enumerate(sorted(groups_in_day,key=lambda g:(g[0],g[1])),1):
            first=[r['digest']for r in group if meta.get(r['digest'],(None,None,None))[1:]==(1,True)]
            for row in group:
                m=meta.get(row['digest'])
                result[row['digest']]=dict(observed_date=day.isoformat(),observed_day=f'{day.month:02}/{day.day:02}',
                    observed_match_no=number,observed_game_no=m[1]if m and m[1]>0 else None,
                    identity_first_digest=first[0]if len(first)==1 else None,
                    observed_match_id=hashlib.sha256((player+'\0'+key).encode()).hexdigest()[:20])
    return result



def catalog_many(db, players, identity=None):
    """一次算多个玩家的录像编号；逻辑与 catalog 相同，只是共享全表查询。

    identity（可选）来自同一次查询的 eligible_views/identity_context：命中时不再
    重复读证据表，缺失的 digest 才补算，结果与独立计算完全相同。
    """
    players = sorted({p for p in players if p})
    if not players:
        return {}
    marks = ','.join('?' for _ in players)
    rows_by_player = {}
    digests = set()
    for r in db.execute(
            f'SELECT v.player,v.digest,g.received_at FROM stat_views v JOIN stat_games g '
            f'ON g.digest=v.digest WHERE v.player IN ({marks})', players):
        rows_by_player.setdefault(r['player'], []).append(dict(r))
        digests.add(r['digest'])
    known = identity['metadata'] if identity else {}
    meta = {digest: known[digest] for digest in digests if digest in known}
    missing = [digest for digest in digests if digest not in meta]
    if missing:
        meta.update(identity_metadata(db, missing))
    pairs = {}
    for r in db.execute('SELECT digest,player FROM stat_views'):
        if r['digest'] in digests:
            pairs.setdefault(r['digest'], []).append(r['player'])
    result = {}
    for player in players:
        rows = rows_by_player.get(player, [])
        player_meta = meta
        groups = {}
        for row in rows:
            m = player_meta.get(row['digest'])
            pair = tuple(sorted(pairs.get(row['digest'], [])))
            key = (m[0], pair) if m and m[0] and len(pair) == 2 else ('single:' + row['digest'], pair)
            groups.setdefault(key, []).append(row)
        days = {}
        for key, group in groups.items():
            stamp = min(r['received_at'] for r in group)
            day = datetime.fromtimestamp(stamp, CST).date()
            days.setdefault(day, []).append((stamp, repr(key), group))
        player_result = {}
        for day, groups_in_day in days.items():
            for number, (_, key, group) in enumerate(
                    sorted(groups_in_day, key=lambda g: (g[0], g[1])), 1):
                first = [r['digest'] for r in group
                         if player_meta.get(r['digest'], (None, None, None))[1:] == (1, True)]
                for row in group:
                    m = player_meta.get(row['digest'])
                    player_result[row['digest']] = dict(
                        observed_date=day.isoformat(), observed_day=f'{day.month:02}/{day.day:02}',
                        observed_match_no=number, observed_game_no=m[1] if m and m[1]>0 else None,
                        identity_first_digest=first[0] if len(first) == 1 else None,
                        observed_match_id=hashlib.sha256((player + '\0' + key).encode()).hexdigest()[:20])
        result[player] = player_result
    return result


def title(row):
    rank=lambda n:'当前#'+str(n)if n else'当前排名暂缺'
    return (f"{row['observed_day']} {row['observed_match_no']} {row['observed_game_no'] or '未知'} "
        f"{rank(row.get('current_rank',row.get('rank')))} {row['player']} · {row.get('deck_type')or'卡组未识别'} vs "
        f"{rank(row.get('opponent_current_rank'))} {row.get('opponent')or'对手未知'} · {row.get('opponent_deck_type')or'卡组未识别'}")


def safe_filename(value,extension='.yrp'):
    value=re.sub(r'[<>:"/\\|?*\x00-\x1f]','-',value).rstrip(' .')
    # Keep names comfortably below Windows component limits, including Unicode.
    while len(value.encode('utf-16-le'))>360:value=value[:-1]
    return (value or 'replay')+extension




def decorate(db, rows, replay_root=None, now=None, identity=None, alive=None):
    """Add numbering and filenames to the already shared G1 classification."""
    if any('first_game_status' not in row for row in rows):
        from .statistics_match_identity import inherit_first_game_types
        inherit_first_game_types(db, rows, context=identity)
    catalogs = catalog_many(db, {row['player'] for row in rows}, identity=identity)
    ranks = {r['player']: r['rank'] for r in db.execute('SELECT player,rank FROM stat_current_top100')}
    for row in rows:
        info = catalogs.get(row['player'], {}).get(row['digest'])
        if not info:
            continue
        row.update(info)
        row.setdefault('current_rank', ranks.get(row['player']))
        row.setdefault('opponent_current_rank', ranks.get(row.get('opponent')))
        row['match_deck_type'] = row.get('deck_type')
        row['opponent_match_deck_type'] = row.get('opponent_deck_type')
        row['recording_title'] = title(row)
        row['download_filename'] = safe_filename(row['recording_title'])
