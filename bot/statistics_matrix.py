"""行卡组玩家视角对列卡组；小局胜负与实际先后攻，不使用整场结果。"""
from .top100 import eligible_views
import json
from zipfile import ZipFile, BadZipFile


def filter_snapshot(path, matrix, rows, columns, first_player, include_samples,
                    start_at=None, end_at=None):
    """Filter the samples already published with the default 200/200 matrix."""
    from .statistics_matrix_cell import _key
    try:
        with ZipFile(path.with_suffix('.cells.zip')) as archive:
            meta = json.loads(archive.read('meta.json'))
            if (meta.get('version') != 1 or meta['stamp'] != path.stat().st_mtime_ns
                    or meta['generated_at'] != matrix['generated_at']
                    or meta['rank_scope'] != matrix['rank_scope']):
                return None
            if (not rows and not columns and not include_samples and first_player in (0, 1, '0', '1')
                    and start_at is None and end_at is None):
                games = meta.get('seat_games')
                if isinstance(games, dict) and len(archive.filelist) == len(matrix['cells']) + 1:
                    result = _seat_summary(matrix, first_player, games.get(str(int(first_player))))
                    if result is not None:
                        return result
            cells = []
            for cell in matrix['cells']:
                row, column = cell['row'], cell['column']
                if rows and row not in rows or columns and column not in columns:
                    continue
                samples = json.loads(archive.read(_key(row, column)))
                if include_samples:
                    fields = ('digest','player','deck_type','outcome','first_player','recorded_at')
                    samples = [{key: sample[key] for key in fields} for sample in samples]
                cells.append(dict(cell, samples=samples))
        return filter_result(dict(matrix, cells=cells), rows, columns, first_player,
                             include_samples, start_at, end_at)
    except (OSError, BadZipFile, KeyError, ValueError, TypeError, RuntimeError):
        return None


def filter_result(matrix, rows=(), columns=(), first_player=None, include_samples=True,
                  start_at=None, end_at=None):
    """Derive a response from one complete, already qualified matrix generation."""
    cells = []
    selected = []
    for cell in matrix['cells']:
        row, column = cell['row'], cell['column']
        if rows and row not in rows or columns and column not in columns:
            continue
        samples = [s for s in cell['samples']
                   if (first_player is None or s['first_player'] == int(first_player))
                   and (start_at is None or s['recorded_at'] >= start_at)
                   and (end_at is None or s['recorded_at'] < end_at)]
        if not samples:
            continue
        result = dict(row=row, column=column, metrics=matrix_win_rate(samples),
                      perspectives=len(samples),
                      first=matrix_win_rate([s for s in samples if s['first_player'] == 1]),
                      second=matrix_win_rate([s for s in samples if s['first_player'] == 0]),
                      unknown_first=sum(s['first_player'] is None for s in samples))
        if include_samples:
            result.update(small_games=len({s['digest'] for s in samples}),
                          samples=sorted(samples, key=lambda s:s['recorded_at'], reverse=True))
        cells.append(result)
        selected.extend(samples)
    return _filtered_matrix(matrix, cells, rows, columns, first_player, start_at, end_at,
                            matrix_win_rate(selected), len(selected), len({s['digest'] for s in selected}))


def _seat_summary(matrix, first_player, games):
    """Use only complete seat totals and the distinct digest count from the same publication."""
    if type(games) is not int or games < 0:
        return None
    first = int(first_player) == 1
    cells = []
    wins = losses = draws = unknown = 0
    for cell in matrix['cells']:
        rate = cell.get('first' if first else 'second')
        if not isinstance(rate, dict):
            return None
        counts = [rate.get(name) for name in ('wins', 'losses', 'draws', 'unknown_samples')]
        if any(type(n) is not int or n < 0 for n in counts):
            return None
        n = sum(counts)
        if not n:
            continue
        metrics = _matrix_rate(*counts)
        wins += counts[0]
        losses += counts[1]
        draws += counts[2]
        unknown += counts[3]
        cells.append(dict(row=cell['row'], column=cell['column'], metrics=metrics,
                          perspectives=n, first=dict(metrics) if first else _matrix_rate(0, 0, 0, 0),
                          second=_matrix_rate(0, 0, 0, 0) if first else dict(metrics), unknown_first=0))
    count = wins + losses + draws + unknown
    if games > count or bool(games) != bool(count) or games > matrix['small_games']:
        return None
    return _filtered_matrix(matrix, cells, (), (), first_player, None, None,
                            _matrix_rate(wins, losses, draws, unknown), count, games)


def _filtered_matrix(matrix, cells, rows, columns, first_player, start_at, end_at,
                     total, perspectives, small_games):
    usage = {r['deck_type']:r['players'] for r in matrix['deck_usage']}
    return dict(matrix, cells=cells,
                rows=deck_order({c['row'] for c in cells}, usage),
                columns=deck_order({c['column'] for c in cells}, usage),
                total=total, perspectives=perspectives, small_games=small_games,
                filters=dict(rows=list(rows), columns=list(columns),
                             first_player=first_player,
                             internal_only=matrix['filters']['internal_only'],
                             start_at=start_at, end_at=end_at))


def matrix_win_rate(rows):
    """矩阵胜率：胜/(胜+负)，平局和未知胜负都不进分母。"""
    wins = sum(r['outcome'] == 'win' for r in rows)
    losses = sum(r['outcome'] == 'loss' for r in rows)
    draws = sum(r['outcome'] == 'draw' for r in rows)
    return _matrix_rate(wins, losses, draws, len(rows) - wins - losses - draws)


def _matrix_rate(wins, losses, draws, unknown):
    denominator = wins + losses
    return dict(numerator=wins, denominator=denominator,
                percentage=100 * wins / denominator if denominator else None,
                unknown_samples=unknown,
                wins=wins, losses=losses, draws=draws)


def deck_usage(db,replay_root,now,basis=None):
    """Distinct current-top100 players per deck type from the normalized latest view.

    people 已由 player_statistics 的最新有效视角与 inherit_first_game_types 归一；
    这里必须复用该 deck_type，不能回读 stat_builds 的原始分类覆盖可靠整场身份。
    缺失/未知构筑不进分母，同一玩家只计一次。
    basis 传入同一请求的 eligible_views 结果，避免重复全量查询（口径不变）。
    """
    if basis is None:
        from .player_statistics import query as player_query
        seed=player_query(db,replay_root,1,now)
        counts={}
        for person in seed['people']:
            label=person.get('deck_type')
            if not label:continue
            counts[label]=counts.get(label,0)+1
        return counts
    from .statistics_population import latest_views
    counts={}
    for row in latest_views(basis).values():
        label=row.get('deck_type')
        if not label:continue
        counts[label]=counts.get(label,0)+1
    return counts


def deck_order(labels,usage):
    """Usage desc, then name; unknown deck last (stable for ties)."""
    return sorted(labels,key=lambda label:(label is None,-usage.get(label,0),label or ''))


def matching_views(db, basis, start_at=None, end_at=None):
    from .statistics_card_report import _report_opponents
    from .card_statistics import Filters
    opponents = _report_opponents(db, basis['views'], None, Filters(), basis.get('opponents'))
    for row in basis['views']:
        if start_at is not None and row['recorded_at'] < start_at:
            continue
        if end_at is not None and row['recorded_at'] >= end_at:
            continue
        other = [item for item in opponents.get(row['digest'], ()) if item['player'] != row['player']]
        if len(other) == 1:
            yield row, other[0]['deck_type'], other[0]['player']


def query(db,replay_root,now,rows=(),columns=(),first_player=None,internal_only=False,include_samples=True,cell_groups=None,start_at=None,end_at=None):
    from .eligible_snapshot import report_basis
    from .card_series import reference
    from .card_statistics import Filters
    from .statistics_rank_scope import current
    catalog=reference(db)
    basis=None
    scope=current()
    if (start_at is not None and end_at is not None and not internal_only
            and (scope is None or (scope.get('own'),scope.get('opponent')) == ('200','200'))):
        # 预存矩阵不可用时，按天分片只扫选中日期，避免回退完整 28 天。
        try:
            from .statistics_daily_views import load_range
            database=db.execute('PRAGMA database_list').fetchone()[2]
            if database:
                from pathlib import Path
                basis=load_range(Path(database).parent,db,now,start_at,end_at,catalog)
        except (OSError,ValueError,TypeError,KeyError):
            basis=None
    if basis is None:
        basis=report_basis(db,replay_root,now,Filters(internal_only=internal_only),catalog,
                           build_missing=True,include_card_sets=False)
    if basis is None:
        basis=eligible_views(db,replay_root,now,internal_only,annotate_series=False)
    groups={};selected=[]
    for row,column,opponent in matching_views(db,basis,start_at=start_at,end_at=end_at):
        label=row['deck_type']
        if rows and label not in rows or columns and column not in columns:continue
        if first_player is not None and row['first_player']!=int(first_player):continue
        sample=dict(digest=row['digest'],player=row['player'],deck_type=label,outcome=row['outcome'],first_player=row['first_player'],recorded_at=row['recorded_at'])
        groups.setdefault((label,column),[]).append(sample);selected.append(sample)
        if cell_groups is not None:
            cell_groups.setdefault((label,column),[]).append(
                dict(sample,build=row['build'],opponent=opponent,expires_at=row['expires_at']))
    cells=[]
    for (label,column),samples in groups.items():
        cell=dict(row=label,column=column,metrics=matrix_win_rate(samples),perspectives=len(samples),small_games=len({s['digest'] for s in samples}),
            first=matrix_win_rate([s for s in samples if s['first_player']==1]),second=matrix_win_rate([s for s in samples if s['first_player']==0]),
            unknown_first=sum(s['first_player'] is None for s in samples))
        if include_samples:
            cell['samples']=sorted(samples,key=lambda s:s['recorded_at'],reverse=True)
        else:
            # 缓存保留三组汇总；逐局明细由 matrix-cell 按需返回。
            cell={k:cell[k] for k in ('row','column','metrics','perspectives','first','second','unknown_first')}
        cells.append(cell)
    usage=deck_usage(db,replay_root,now,basis)
    order=lambda label:(label is None,-usage.get(label,0),label or '')
    usage_rows=[dict(deck_type=label,players=count) for label,count in
                sorted(usage.items(),key=lambda item:(-item[1],item[0]))]
    data_at = min(float(now), float((basis.get('snapshot') or {}).get('built_at', now)))
    return dict(generated_at=data_at,roster={k:v for k,v in basis['roster'].items() if k!='members'},
        unit='row_player_small_game_perspective_against_column_deck',draws_in_denominator=False,
        rows=sorted({c['row'] for c in cells},key=order),columns=sorted({c['column'] for c in cells},key=order),cells=cells,
        deck_usage=usage_rows,usage_basis='current_top100_latest_valid_build_distinct_player',
        total=matrix_win_rate(selected),perspectives=len(selected),small_games=len({s['digest'] for s in selected}),
        filters=dict(rows=list(rows),columns=list(columns),first_player=first_player,internal_only=internal_only,
                     start_at=start_at,end_at=end_at),
        data_quality=basis['diagnostics'],classification_revision=basis['classification_revision'])
