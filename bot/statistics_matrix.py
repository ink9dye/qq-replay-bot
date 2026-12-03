"""行卡组玩家视角对列卡组；小局胜负与实际先后攻，不使用整场结果。"""
from .top100 import eligible_views
import json
from zipfile import ZipFile, BadZipFile


def filter_snapshot(path, matrix, rows, columns, first_player, include_samples):
    """Filter the samples already published with the default 200/200 matrix."""
    from .statistics_matrix_cell import _key
    try:
        with ZipFile(path.with_suffix('.cells.zip')) as archive:
            meta = json.loads(archive.read('meta.json'))
            if (meta.get('version') != 1 or meta['stamp'] != path.stat().st_mtime_ns
                    or meta['generated_at'] != matrix['generated_at']
                    or meta['rank_scope'] != matrix['rank_scope']):
                return None
            cells = []
            selected = []
            for cell in matrix['cells']:
                row, column = cell['row'], cell['column']
                if rows and row not in rows or columns and column not in columns:
                    continue
                fields = ('digest', 'player', 'deck_type', 'outcome', 'first_player', 'recorded_at')
                samples = [{key: sample[key] for key in fields}
                           for sample in json.loads(archive.read(_key(row, column)))]
                if first_player is not None:
                    samples = [s for s in samples if s['first_player'] == int(first_player)]
                if not samples:
                    continue
                result = dict(
                    row=row, column=column, metrics=matrix_win_rate(samples),
                    perspectives=len(samples),
                    first=matrix_win_rate([s for s in samples if s['first_player'] == 1]),
                    second=matrix_win_rate([s for s in samples if s['first_player'] == 0]),
                    unknown_first=sum(s['first_player'] is None for s in samples))
                if include_samples:
                    result.update(small_games=len({s['digest'] for s in samples}),
                                  samples=sorted(samples, key=lambda s:s['recorded_at'], reverse=True))
                cells.append(result)
                selected.extend(samples)
        usage = {r['deck_type']:r['players'] for r in matrix['deck_usage']}
        return dict(matrix, cells=cells,
                    rows=deck_order({c['row'] for c in cells}, usage),
                    columns=deck_order({c['column'] for c in cells}, usage),
                    total=matrix_win_rate(selected), perspectives=len(selected),
                    small_games=len({s['digest'] for s in selected}),
                    filters=dict(rows=list(rows), columns=list(columns),
                                 first_player=first_player, internal_only=False))
    except (OSError, BadZipFile, KeyError, ValueError, TypeError, RuntimeError):
        return None


def matrix_win_rate(rows):
    """矩阵胜率：胜/(胜+负)，平局和未知胜负都不进分母。"""
    wins = sum(r['outcome'] == 'win' for r in rows)
    losses = sum(r['outcome'] == 'loss' for r in rows)
    draws = sum(r['outcome'] == 'draw' for r in rows)
    denominator = wins + losses
    return dict(numerator=wins, denominator=denominator,
                percentage=100 * wins / denominator if denominator else None,
                unknown_samples=len(rows) - denominator - draws,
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


def matching_views(db, basis):
    from .statistics_card_report import _report_opponents
    from .card_statistics import Filters
    opponents = _report_opponents(db, basis['views'], None, Filters())
    for row in basis['views']:
        other = [item for item in opponents.get(row['digest'], ()) if item['player'] != row['player']]
        if len(other) == 1:
            yield row, other[0]['deck_type'], other[0]['player']


def query(db,replay_root,now,rows=(),columns=(),first_player=None,internal_only=False,include_samples=True,cell_groups=None):
    from .eligible_snapshot import report_basis
    from .card_series import reference
    from .card_statistics import Filters
    basis=report_basis(db,replay_root,now,Filters(internal_only=internal_only),reference(db))
    if basis is None:
        basis=eligible_views(db,replay_root,now,internal_only,annotate_series=False)
    groups={};selected=[]
    for row,column,opponent in matching_views(db,basis):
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
        filters=dict(rows=list(rows),columns=list(columns),first_player=first_player,internal_only=internal_only),
        data_quality=basis['diagnostics'],classification_revision=basis['classification_revision'])
