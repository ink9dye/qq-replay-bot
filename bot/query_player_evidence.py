"""Build and Side archives, and indexed read-only replay locations."""
from contextlib import closing
from pathlib import Path
import re
import sqlite3

from . import qq_profile_cache as qq
from .query_meta_evidence import Unavailable, json_file, require
from .query_precompute import cache_path


def selected_build(ctx, player, requested):
    path = cache_path(ctx.root, player)
    reason = 'archive_missing'
    for file, key, age in ((path, 'payload', None),
                           (qq._build_json(ctx.root, player), 'result', qq.BUILD_MAX_AGE)):
        try:
            archive = json_file(file)
            require(archive.get('version') == 1 and archive.get('player') == player)
            body = archive.get(key)
            require(isinstance(body, dict), 'section_missing')
            person = body['person']
            require(person['player'] == player, 'membership_incompatible')
            selected = body.get('selected', body.get('source'))
            require(isinstance(selected, dict) and isinstance(selected.get('digest'), str)
                    and re.fullmatch('[0-9a-f]{64}', selected['digest']))
            require(not requested or requested == selected['digest'], 'membership_incompatible')
            require(isinstance(body.get('cards'), list))
            ref = ctx.source(file, archive, body, age)
            # A fallback may succeed after the preferred source failed its freshness check.
            ctx.artifacts = {ref: ctx.artifacts[ref]}
            ctx.entity['selected_digest'] = selected['digest']
            return ref, selected, body
        except FileNotFoundError:
            continue
        except Unavailable as exc:
            reason = str(exc)
    raise Unavailable(reason)


def player_evidence(ctx, replay_root, route, player):
    if route == 'replay':
        replay(ctx, replay_root, player)
        return
    ctx.entity['player'] = player
    ref, selected, build = selected_build(ctx, player, ctx.options.get('digest'))
    inferred = build.get('inferred_side', build.get('side_inferred'))
    if inferred is not None:
        require(isinstance(inferred, dict))
        inferred = dict(inferred, inferred=True)
        if 'cards' in inferred:
            inferred['cards'] = [dict(card, inferred=True) for card in inferred['cards']]
    if route == 'decks':
        data = dict(player=player, selected=selected, person=build['person'],
                    cards=build['cards'], inferred_side=inferred,
                    completeness=build.get('completeness'))
        ctx.section('decks', data, ref, 'selected_build', None,
                    inclusion='selected published player build')
        return
    plan = build.get('side_plan')
    if plan is None:
        path = qq._section_json(ctx.root, player, 'side')
        archive = json_file(path)
        require(archive.get('player') == player and archive.get('version') == qq.VERSION)
        # The QQ reply-pages format is latest-side-only, including older documents
        # that do not encode that flag. It contains no default five-match plan.
        require('reply_pages' not in archive and not archive.get('latest_side_only'), 'section_missing')
        plan = archive.get('side_plan', archive.get('plan', archive))
        require(isinstance(plan, dict))
        ref = ctx.source(path, archive, plan, qq.SECTION_MAX_AGE['side'])
    require(isinstance(plan, dict) and plan.get('latest_side_only', False) is False
            and plan.get('version') == 1 and plan.get('player') == player
            and (plan.get('selected') or {}).get('digest') == selected['digest'],
            'membership_incompatible')
    rank = plan['rank_scope']
    scope = 0 if rank is None else rank['opponent_range']
    for key, actual in (('opponent_range', scope), ('top', plan['top_decks']),
                        ('recent', plan['recent_matches']), ('min_side_games', plan['min_side_games'])):
        require(type(actual) is int and actual == ctx.options[key], 'membership_incompatible')
    options = {k: ctx.options[k] for k in ('opponent_range','top','recent','min_side_games')}
    data = dict(player=player, selected=plan['selected'], filters=options,
                rank_scope=rank, opponents=plan['opponents'], inferred_side=inferred,
                total_matches=plan['total_matches'])
    ctx.section('side_plan', data, ref, 'post_side_game_player_seat', 'published comparable side games',
                opponent=str(scope), basis='snapshot_current' if scope else None,
                inclusion='selected build, actual post-side seat')


def indexed_rows(db, sql, params, *, optional=False):
    """Fail closed on legacy schemas that would turn a point lookup into a scan."""
    try:
        steps = db.execute('EXPLAIN QUERY PLAN ' + sql, params).fetchall()
        if any('SCAN ' in step[3] for step in steps):
            if optional:
                return None
            raise Unavailable('index_missing')
        return db.execute(sql, params).fetchall()
    except sqlite3.OperationalError:
        if optional:
            return None
        raise Unavailable('index_missing') from None


def recorded_file_exists(root, relative):
    if not relative:
        return False
    path = Path(relative)
    if path.anchor or '..' in path.parts:
        return False
    root = Path(root).resolve()
    recorded = (root / path).resolve()
    return recorded.is_relative_to(root) and recorded.is_file()


def replay(ctx, replay_root, digest):
    ctx.entity['replay_digest'] = digest
    require(ctx.database.is_file(), 'archive_missing')
    uri = ctx.database.resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True, timeout=0)) as db:
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        param = (digest,)
        rows = indexed_rows(db, 'SELECT recorded_at, expires_at FROM stat_games WHERE digest=?', param)
        require(len(rows) == 1, 'section_missing')
        row = rows[0]
        identity = indexed_rows(db, 'SELECT session_id, game_no FROM stat_match_identity '
                                'WHERE digest=? AND resolved=1', param, optional=True)
        session, number = identity[0] if identity else (None, None)
        if session and session.startswith('unverified:'):
            session, number = None, None
        number = number if type(number) is int and number > 0 else None
        g1 = None
        if session:
            # Older databases have only a digest index. Never scan a session
            # or substitute the requested game for an unproved first game.
            first = indexed_rows(db, 'SELECT digest FROM stat_match_identity WHERE session_id=? '
                                 'AND game_no=1 AND resolved=1 LIMIT 2', (session,), optional=True)
            if first and len(first) == 1:
                g1 = first[0][0]
        views = indexed_rows(db, 'SELECT player, outcome, first_player FROM stat_views '
                             'WHERE digest=? ORDER BY player_index LIMIT 3', param)
        require(len(views) <= 2)
        perspectives = [dict(v) for v in views]
        winners = [v['player'] for v in views if v['outcome'] == 'win']
        winner = winners[0] if len(winners) == 1 and all(
            v['outcome'] in ('win','loss','unknown') for v in views) else None
        files = indexed_rows(db, 'SELECT r.rel_path FROM stat_files f JOIN replays r '
                             'ON r.id=f.replay_id WHERE f.digest=?', param, optional=True)
        available = None if files is None or replay_root is None else (
            ctx.now < row['expires_at'] and any(recorded_file_exists(replay_root, f[0]) for f in files))
    ctx.entity.update(session=session, game_no=number)
    ref = ctx.source(ctx.database, {}, dict(as_of=row['recorded_at'], stale=ctx.now >= row['expires_at']))
    data = dict(digest=digest, session=session, game_no=number, g1_digest=g1, winner=winner,
                available=available, perspectives=perspectives, recorded_at=row['recorded_at'])
    ctx.section('locator', data, ref, 'small_game', None, inclusion='digest-indexed recorded evidence')
