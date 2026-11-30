"""Reliable match evidence; post-side observations inherit only their own first game."""
import json
import sqlite3
from .web_perf_metrics import timed


@timed('identity_read_ms')
def _read_capture_metadata(db, digests):
    """只读这些 digest 的证据行；避免为了几条证据扫描整张 stat_evidence。

    不做跨调用缓存：证据行随导入变化，缓存会让同一进程里先后变化的库读到旧值。
    优先用 SQLite JSON1 一次提取小 capture 对象；payload 很大，逐行 json.loads
    在 2C2G 上要 10 秒以上。JSON1 不可用或 payload 损坏时回退旧路径。
    """
    captures = {}
    explicit = set()
    proofs = {}
    values = list(dict.fromkeys(digests))
    for start in range(0, len(values), 400):
        chunk = values[start:start + 400]
        marks = ','.join('?' for _ in chunk)
        try:
            evidence = [(r['digest'], r['capture']) for r in db.execute(
                "SELECT digest,json_extract(payload_json,'$.capture') capture "
                'FROM stat_evidence WHERE digest IN (%s)' % marks, chunk)]
        except sqlite3.DatabaseError:
            evidence = []
            for row in db.execute('SELECT digest,payload_json FROM stat_evidence '
                                  'WHERE digest IN (%s)' % marks, chunk):
                try:
                    payload = json.loads(row['payload_json'])
                    capture = payload.get('capture') if isinstance(payload, dict) else None
                    evidence.append((row['digest'], json.dumps(capture)))
                except (ValueError, TypeError):
                    continue
        parsed = []
        for digest, capture in evidence:
            try:
                info = json.loads(capture) if isinstance(capture, str) else None
            except ValueError:
                continue
            if not isinstance(info, dict):
                continue
            proofs.setdefault(digest, []).append(info)
            parsed.append((digest, info.get('game_no'), info.get('session_id'),
                           info.get('captured_from_start'), 'game_no' in info or 'session_id' in info))
        for digest, game_no, session_id, captured_from_start, is_explicit in parsed:
            if is_explicit:
                explicit.add(digest)
            if type(game_no) is int and game_no > 0 and (
                    session_id is None or isinstance(session_id, str)):
                captures.setdefault(digest, set()).add(
                    (session_id, game_no, captured_from_start is True))
    result = {digest: next(iter(found)) for digest, found in captures.items() if len(found) == 1}
    from .watch_upload_sessions import metadata as upload_metadata
    try:
        uploaded = upload_metadata(db, [d for d in values if d not in explicit])
    except (sqlite3.Error, OSError):
        uploaded = {}
    result.update(uploaded)
    # Uploaded/legacy replays can have no capture payload but already have a
    # recorded session association. Use only unique associations, never timestamps.
    for start in range(0, len(values), 400):
        chunk = [d for d in values[start:start + 400] if d not in result and d not in explicit]
        if not chunk:
            continue
        marks = ','.join('?' for _ in chunk)
        legacy = {}
        for row in db.execute('SELECT f.digest,s.session_id,s.game_no FROM stat_files f '
                              'JOIN replay_sessions s ON s.replay_id=f.replay_id '
                              'WHERE f.digest IN (%s)' % marks, chunk):
            if isinstance(row['session_id'], str) and row['session_id'] and type(row['game_no']) is int and row['game_no'] > 0:
                # A filename counter is not globally unique, nor start evidence.
                item = (('unverified:'+row['digest'], 0, False)
                        if row['session_id'].startswith('prefix:') else
                        (row['session_id'], row['game_no'], False))
                legacy.setdefault(row['digest'], set()).add(item)
        result.update({d: next(iter(found)) for d, found in legacy.items() if len(found) == 1})
    return _reconcile_capture_sessions(db, result, proofs)


def _reconcile_capture_sessions(db, result, proofs):
    """Unify duplicate observers only by identical replay bytes or explicit links.

    A recorder's random session ID is not a globally unique match identity.
    Conflicting game numbers, incomplete capture and different opponents remain
    unresolved; timestamps and filenames never establish an association.
    """
    if not any(len({i.get('session_id') for i in items
                    if isinstance(i.get('session_id'), str)}) > 1
               or any(i.get('previous_game') is not None for i in items)
               for items in proofs.values()):
        return result
    requested = set(proofs)
    # Pull only explicitly named predecessors, with the protocol's 20-game bound.
    for _ in range(20):
        missing = {p.get('digest') for items in proofs.values() for info in items
                   if isinstance((p := info.get('previous_game')), dict)
                   and isinstance(p.get('digest'), str) and len(p['digest']) == 64
                   and p['digest'] not in proofs}
        if not missing:
            break
        values = sorted(missing)
        for start in range(0, len(values), 400):
            chunk = values[start:start + 400]
            for digest in chunk:
                proofs[digest] = []
            marks = ','.join('?' for _ in chunk)
            try:
                rows = db.execute("SELECT digest,json_extract(payload_json,'$.capture') capture "
                                  'FROM stat_evidence WHERE digest IN (%s)' % marks, chunk)
                for row in rows:
                    info = json.loads(row['capture']) if row['capture'] else None
                    if isinstance(info, dict):
                        proofs[row['digest']].append(info)
            except (sqlite3.DatabaseError, ValueError, TypeError):
                # No additional proof means no cross-session reconciliation.
                return result
    pairs = {}
    values = sorted(proofs)
    for start in range(0, len(values), 400):
        chunk = values[start:start + 400]
        marks = ','.join('?' for _ in chunk)
        for row in db.execute('SELECT digest,player FROM stat_views WHERE digest IN (%s)' % marks, chunk):
            pairs.setdefault(row['digest'], set()).add(row['player'])
    resolved = {}

    def resolve(digest, active):
        if digest in resolved:
            return resolved[digest]
        if digest in active or len(active) >= 20:
            return None
        items = proofs.get(digest, [])
        if not items or len(pairs.get(digest, ())) != 2:
            return None
        numbers = {info.get('game_no') for info in items
                   if type(info.get('game_no')) is int}
        if (len(numbers) != 1
                or any(type(info.get('game_no')) is not int
                       or not 1 <= info['game_no'] <= 20
                       or info.get('captured_from_start') is not True
                       or not isinstance(info.get('session_id'), str)
                       or not info['session_id'] for info in items)):
            return None
        number = next(iter(numbers))
        session = min(info['session_id'] for info in items)
        previous = [info.get('previous_game') for info in items
                    if info.get('previous_game') is not None]
        if previous:
            if (number == 1 or any(not isinstance(p, dict)
                    or type(p.get('game_no')) is not int or p['game_no'] != number - 1
                    or not isinstance(p.get('digest'), str) for p in previous)):
                return None
            parents = {p['digest'] for p in previous}
            if len(parents) != 1:
                return None
            parent = next(iter(parents))
            anchor = resolve(parent, active | {digest})
            if (not anchor or anchor[1] != number - 1
                    or pairs.get(parent) != pairs[digest]):
                return None
            session = anchor[0]
        resolved[digest] = (session, number, True)
        return resolved[digest]

    for digest in requested:
        proof = resolve(digest, set())
        if proof:
            result[digest] = proof
    return result


def capture_metadata(db, digests):
    """优先读入库时算好的身份索引；只有未建索引的 digest 才回退证据表。"""
    wanted = {digest for digest in digests if digest}
    if not wanted:
        return {}
    from .statistics_match_index import lookup
    from .web_perf_metrics import add_metric
    found, indexed = lookup(db, wanted)
    missing = wanted - indexed
    add_metric('identity_index_hits', len(wanted & indexed))
    if not missing:
        return found
    add_metric('identity_index_misses', len(missing))
    found.update(_read_capture_metadata(db, missing))
    return found


def identity_metadata(db, digests, captures=None):
    """Tuple flag means reliable match identity, never complete draw capture.

    Keep capture_metadata unchanged for consumers that need capture completeness.
    Audited server notifications independently establish game numbers and matches.
    """
    wanted = {digest for digest in digests if digest}
    result = dict(captures) if captures is not None else capture_metadata(db, wanted)
    from .statistics_identity_confirmations import metadata
    try:
        confirmed = metadata(db, wanted)
    except (sqlite3.Error, OSError, ValueError, TypeError):
        confirmed = {}
    for digest, proof in confirmed.items():
        current = result.get(digest)
        # Preserve native full-start identity. Positive conflicting numbers
        # remain uncertain instead of silently replacing explicit evidence.
        if current and (current[2] or (current[1] > 0 and current[1] != proof[1])):
            continue
        result[digest] = proof
    return result


def view_pairs(db, digests=None):
    """Read actual players, including views filtered out of the current population."""
    pairs = {}
    # Single-player views use the existing (digest, player) index. Wide
    # populations use a scan to avoid thousands of random index probes.
    if digests is not None and len(digests) <= 400:
        if not digests:
            return pairs
        marks = ','.join('?' for _ in digests)
        rows = db.execute('SELECT digest,player FROM stat_views WHERE digest IN (%s)' % marks,
                          tuple(digests))
    else:
        rows = db.execute('SELECT digest,player FROM stat_views')
    for row in rows:
        if digests is None or row['digest'] in digests:
            pairs.setdefault(row['digest'], set()).add(row['player'])
    return pairs


def identity_context(db, digests, *, pairs=None):
    """一次请求内可复用的身份上下文：captures/metadata/pairs 都只按给定 digest 计算。"""
    wanted = {digest for digest in digests if digest}
    captures = capture_metadata(db, wanted) if wanted else {}
    metadata = identity_metadata(db, wanted, captures) if wanted else {}
    if pairs is None:
        pairs = view_pairs(db, wanted) if wanted else {}
    else:
        pairs = {digest: pairs[digest] for digest in wanted if digest in pairs}
    return dict(captures=captures, metadata=metadata, pairs=pairs, digests=wanted)


def first_game_rows(rows, context):
    """Select unique G1 anchors by player, explicit session and actual player pair."""
    metadata, pairs = context['metadata'], context['pairs']
    first = {}
    for row in rows:
        meta = metadata.get(row['digest'])
        pair = tuple(sorted(pairs.get(row['digest'], ())))
        if (meta and meta[0] and meta[1:] == (1, True) and len(pair) == 2
                and row['player'] in pair):
            key = (row['player'], meta[0], pair)
            first[key] = row if key not in first else None
    return first


def inherit_first_game_types(db, rows, digests=None, context=None):
    """注解 rows 的首局身份；context 可复用同一请求内已算好的身份/配对信息。

    rows 决定“哪些行需要注解”，digests 决定“身份信息算到哪些 digest 为止”
    （调用方常用全部候选视角，让后续录像命名/首局卡组复用同一份结果）。
    """
    wanted = {row['digest'] for row in rows} if digests is None else {
        digest for digest in digests if digest}
    if context is None:
        context = identity_context(db, wanted)
    captures = context['captures']
    metadata = context['metadata']
    pairs = context['pairs']
    for row in rows:
        meta=metadata.get(row['digest'])
        row['observed_session_id']=meta[0] if meta else None
        row['observed_game_no']=meta[1] if meta and meta[1] > 0 else None
        capture=captures.get(row['digest'])
        row['observed_captured_from_start']=bool(capture[2]) if capture else None
        row['observed_identity_confirmed']=bool(meta and meta[2])
        row['first_game_status']='confirmed' if meta and meta[1:]==(1,True) else 'unconfirmed'
        row.setdefault('observed_deck_type', row.get('deck_type'))
    # 配对玩家来自 context（作用域覆盖本次注解的行），不再每次重扫整张 stat_views。
    for row in rows:
        row['observed_match_players'] = tuple(sorted(pairs.get(row['digest'], ())))
    def key(row):
        meta=metadata.get(row['digest']);pair=tuple(sorted(pairs.get(row['digest'],())))
        return (row['player'],meta[0],pair)if meta and meta[0]and len(pair)==2 else None
    first = first_game_rows(rows, context)
    # Copy labels before annotating rows: an unknown/ambiguous first row must
    # not mutate the anchor that a later row would otherwise read.
    labels = {group: dict(anchor) if anchor is not None else None
              for group, anchor in first.items()}
    for row in rows:
        meta=metadata.get(row['digest'])
        anchor = labels.get(key(row)) if meta and meta[2] else None
        row['first_game_status'] = ('confirmed' if meta[1] == 1 else 'available') if anchor else 'unconfirmed'
        row['deck_type']=(anchor.get('deck_type') or None) if anchor else None
        row['classification_status']='recognized'if row['deck_type']else'unknown'
        row['classification_source']='same_match_first_game'if anchor else'post_side_first_game_missing'
        row['classification_source_digest']=anchor['digest']if anchor else None
        row['classification_reason']='same_match_g1_only' if anchor else 'first_game_unconfirmed'
        for field, empty in (('series', []), ('series_status', 'unknown'),
                             ('series_origin', None), ('series_membership', {})):
            if anchor is not None and field not in anchor:
                row.pop(field, None)
            else:
                row[field] = anchor[field] if anchor is not None else empty
    return context


def classification_builds(db):
    rows=list(db.execute('SELECT digest,build FROM stat_views'));metadata=identity_metadata(db,{r['digest']for r in rows})
    # Legacy sources without reliable game numbers cannot be labelled "post-side".
    return {row['build']for row in rows if not metadata.get(row['digest'])
            or not metadata[row['digest']][2] or metadata[row['digest']][1]==1}
