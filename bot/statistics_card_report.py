"""多卡同源报告：一次资格快照，多张卡各自的指标与区间。

口径与 card_statistics.query 一致：
- 视角单位是"玩家—小局"，胜率按所选条件下已知胜负平计算，不强制 50%；
- 抽到=初始/通常/效果抽卡，不含检索回收；
- 卡组/系列沿用 Filters 的已核验标签；
- 双方排名范围由 statistics_rank_scope 的上下文提供，本模块只读不判定；
- 门槛按"本次样本小局数 / 本次选源基准小局数"的百分比精确比较，N=0 不出比例。
本模块不写库、不缓存跨请求事实、不新增下载或权限能力。
"""
from __future__ import annotations

import math
import time
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .game_counts import game_digests
from .card_search import card_name
from .card_statistics import Filters, win_rate, deck_matches, fraction
from .card_identity import facts as identity_facts, identity, reference as identity_reference
from .card_series import annotate, reference as series_reference
from .statistics_card_names import index
from .top100 import eligible_views
from .web_perf_metrics import measure, timed

WILSON = 1.959963984540054
METRICS = ('carried', 'drawn', 'opening', 'used')
SORTS = ('people', 'games', 'rate', 'difference', 'low', 'name')
PARTITIONS = ('auto', 'main', 'side', 'extra')
PHASES = ('main_first', 'main_second', 'side_first', 'side_second')
EXTRA_TYPE_BITS = 0x40 | 0x2000 | 0x800000 | 0x4000000
MAX_CARDS = 100
MAX_COMBO_DEFS = 99
MAX_ROWS = 500


def interval(wins, games):
    """Wilson 95% 区间；只描述抽样不确定性，不表述为因果。"""
    if not games:
        return None
    z = WILSON
    z2 = z * z
    p = wins / games
    d = 1 + z2 / games
    mid = (p + z2 / (2 * games)) / d
    radius = z * math.sqrt(p * (1 - p) / games + z2 / (4 * games * games)) / d
    return [max(0.0, mid - radius), min(1.0, mid + radius)]


def threshold_value(raw):
    text = str(raw if raw is not None else '1').strip()
    if not text or len(text) > 10 or 'e' in text.lower():
        raise ValueError('样本占比无效。')
    if len(text.partition('.')[2]) > 6:
        raise ValueError('样本占比最多 6 位小数。')
    try:
        value = Decimal(text)
    except (InvalidOperation, ValueError):
        raise ValueError('样本占比无效。')
    if not value.is_finite() or value < 0 or value > 100:
        raise ValueError('样本占比应在 0 到 100 之间。')
    return value


def parse_codes(values):
    codes = []
    for value in values or ():
        text = str(value).strip()
        if not text.isdigit() or len(text) > 10 or not 0 < int(text) <= 4294967295:
            raise ValueError('卡号无效。')
        codes.append(int(text))
    unique = list(dict.fromkeys(codes))
    if len(unique) > MAX_CARDS:
        raise ValueError('一次最多比较 %d 张卡。' % MAX_CARDS)
    return tuple(unique)


def parse_combos(values):
    combos = []
    for value in values or ():
        parts = [part.strip() for part in str(value).split(',') if part.strip()]
        if len(parts) < 2 or len(parts) > 8:
            raise ValueError('组合需要 2—8 张卡。')
        codes = []
        for part in parts:
            if not part.isdigit() or len(part) > 10 or not 0 < int(part) <= 4294967295:
                raise ValueError('组合卡号无效。')
            codes.append(int(part))
        combos.append(tuple(dict.fromkeys(codes)))
    if len(combos) > MAX_COMBO_DEFS:
        raise ValueError('一次最多设置 %d 个组合。' % MAX_COMBO_DEFS)
    return tuple(combos)


def parse_metric(value):
    text = str(value if value is not None else 'drawn').strip()
    if text not in METRICS:
        raise ValueError('统计范围无效。')
    return text


def parse_sort(value):
    text = str(value if value is not None else 'people').strip()
    if text not in SORTS:
        raise ValueError('排序方式无效。')
    return text


def parse_partition(value):
    text = str(value if value is not None else 'auto').strip()
    if text not in PARTITIONS:
        raise ValueError('卡区无效。')
    return text


def parse_phases(values):
    """局面多选：主卡局/Side局 × 先攻/后攻（另含先后攻未知）。"""
    phases = []
    for value in values or ():
        text = str(value).strip()
        if text not in PHASES:
            raise ValueError('局面条件无效。')
        if text not in phases:
            phases.append(text)
    return tuple(phases)


def phase_matches(row, phases):
    game = row.get('observed_game_no')
    first = row.get('first_player')
    kind = 'main' if game == 1 else ('side' if isinstance(game, int) and game > 1 else None)
    order = 'first' if first == 1 else ('second' if first == 0 else None)
    if order is None:
        return False
    return kind is not None and (kind + '_' + order) in phases


def parse_min_games(value):
    text = str(value if value is not None else '0').strip()
    if not text.isdigit() or len(text) > 7 or int(text) > 1000000:
        raise ValueError('最小小局数应为 0 到 1000000 的整数。')
    return int(text)


def parse_limit(value):
    text = str(value if value is not None else str(MAX_ROWS)).strip()
    if not text.isdigit() or len(text) > 7:
        raise ValueError('显示行数无效。')
    return max(1, min(MAX_ROWS, int(text)))


def _partition_for(code, names, wanted):
    if wanted != 'auto':
        return wanted
    info = names.get(str(code)) or {}
    kind = info.get('card_type')
    return 'extra' if type(kind) is int and kind & EXTRA_TYPE_BITS else 'main'


def _card_label(code, names):
    info = names.get(str(code))
    return card_name(info) if info else '卡名暂缺'


def _build_codes(db, build):
    return [row['code'] for row in db.execute(
        'SELECT code FROM stat_build_cards WHERE build=? AND copies>0', (build,))]


def _report_opponents(db, views, catalog, filters, cached=None, *, with_series=False):
    """Opponent grouping uses the same G1 identities as the eligible own views."""
    from .statistics_match_identity import inherit_first_game_types
    digests = {row['digest'] for row in views}
    want_series = with_series or bool(filters.opponent_series)
    opponents = {}
    if cached is not None:
        for digest in digests:
            items = cached.get(digest)
            if items and (not want_series or all('series' in item for item in items)):
                opponents[digest] = items
    eligible = {(row['digest'], row['player']): row for row in views}
    for row in views:
        digest = row['digest']
        if digest in opponents:
            continue
        pair = row.get('observed_match_players', ())
        items = [eligible.get((digest, player)) for player in pair]
        if (len(items) == 2 and all(item is not None and 'first_game_status' in item
                and (not want_series or 'series' in item) for item in items)):
            opponents[digest] = [dict(item) for item in items]
    missing = digests - opponents.keys()
    if not missing:
        return opponents
    # Anchor digests come only from already eligible, source-present G1 rows.
    anchors = {row.get('classification_source_digest') for row in views
               if row['digest'] in missing and row.get('classification_source_digest')}
    wanted = sorted(missing | anchors)
    others = []
    for start in range(0, len(wanted), 400):
        chunk = wanted[start:start + 400]
        marks = ','.join('?' for _ in chunk)
        others.extend(dict(row) for row in db.execute(
            'SELECT v.digest,v.player,v.build,b.deck_type,b.classification_source,b.series_status,'
            'b.main_complete,b.extra_complete FROM stat_views v JOIN stat_builds b '
            'ON b.fingerprint=v.build WHERE v.digest IN (%s)' % marks, chunk))
    if want_series:
        annotate(db, others, catalog)
    inherit_first_game_types(db, others)
    for row in others:
        if row['digest'] in missing:
            opponents.setdefault(row['digest'], []).append(row)
    return opponents


@timed('card_report_select_ms')
def _selected_rows(db, replay_root, now, filters, basis=None):
    """与 card_statistics.query 相同的资格与筛选顺序，只执行一次。"""
    f = filters or Filters()
    if f.first_player is not None and type(f.first_player) is not bool:
        raise ValueError('invalid_order_filter')
    catalog = series_reference(db)
    # 优先读后台刷新的资格快照（同范围、同 internal 标志才算命中）；未命中一律回原路径，
    # 不做半份结果，也不在请求里触发全量重算。
    if basis is None:
        from .eligible_snapshot import report_basis, resource_state, ResourceBusy
        basis = report_basis(db, replay_root, now, f, catalog, build_missing=True)
        if basis is None:
            # 没有兼容快照才回原路径；先看资源预算，宁可可读的明确状态，也不排几分钟队。
            reason = resource_state('request')
            if reason:
                raise ResourceBusy(reason)
            # 卡报不展示资格诊断：跳过两条全表 COUNT（空闲约 1.6 秒，I/O 紧张时放大数十倍）。
            basis = eligible_views(db, replay_root, now, f.internal_only, f.scope, catalog,
                                   annotate_series=bool(f.series), with_diagnostics=False)
    opponents = {}
    if f.opponent_types or f.opponent_series or f.opponent_no60:
        with measure('card_report_opponents_ms'):
            opponents = _report_opponents(db, basis['views'], catalog, f, basis.get('opponents'))
    selected = []
    exclusions = {key: 0 for key in ('deck_type', 'series', 'opponent_type', 'opponent_series', 'first_player', 'start_at', 'end_at')}
    for row in basis['views']:
        opponent = next((o for o in opponents.get(row['digest'], []) if o['player'] != row['player']), {})
        tests = (('deck_type', not deck_matches(row['deck_type'],f.deck_types,f.deck_contains,f.deck_no60)),
                 ('series', f.series and not set(f.series).intersection(row['series'])),
                 ('opponent_type', not deck_matches(opponent.get('deck_type'),f.opponent_types,f.deck_contains,f.opponent_no60)),
                 ('opponent_series', f.opponent_series and not set(f.opponent_series).intersection(opponent.get('series', []))),
                 ('first_player', f.first_player is not None and row['first_player'] != int(f.first_player)),
                 ('start_at', f.start_at is not None and row['recorded_at'] < f.start_at),
                 ('end_at', f.end_at is not None and row['recorded_at'] >= f.end_at))
        rejected = next((key for key, failed in tests if failed), None)
        if rejected:
            exclusions[rejected] += 1
            continue
        selected.append(row)
    return basis, selected, exclusions


def _merge_fact_rows(rows, partition):
    """把同一 card/partition 的 facts 行按 (digest,player) 合并；与 card_identity.facts 同规则。

    绝大多数 (digest,player) 只有一行事实：直接复制并改写 partition，不再走逐字段合并，
    合并结果与逐字段路径相同（单行时 1/0/None 的判定退化为原值）。
    """
    merged_fields = ('drawn', 'used', 'used_after_draw')
    counted_fields = ('initial_count',)
    result = {}
    duplicated = False
    for row in rows:
        key = (row['digest'], row['player'])
        if key in result:
            duplicated = True
            break
        result[key] = row
    if not duplicated:
        for key, row in list(result.items()):
            if row['partition'] != partition:
                result[key] = dict(row, partition=partition)
        return result
    groups = {}
    for row in rows:
        groups.setdefault((row['digest'], row['player']), []).append(row)
    result = {}
    for key, group in groups.items():
        merged = {k: group[0][k] for k in ('digest', 'player', 'partition')}
        merged['partition'] = partition
        for field in merged_fields:
            values = [r.get(field) for r in group]
            merged[field] = 1 if 1 in values else 0 if all(v == 0 for v in values) else None
        for field in counted_fields:
            values = [r.get(field) for r in group]
            merged[field] = sum(values) if all(v is not None for v in values) else None
        if len(group) > 1 and merged['drawn'] == 1 and merged['used'] == 1 and merged['used_after_draw'] != 1:
            merged['used_after_draw'] = None
        result[key] = merged
    return result


@timed('card_report_query_ms')
def query(db, replay_root, now, codes=(), filters=None, metric='drawn', threshold='1',
          min_games=0, sort='people', partition='auto', limit=MAX_ROWS, exclude=(), phases=(), phase_none=False,
          combos=(), basis=None):
    codes = parse_codes(codes)
    exclude = parse_codes(exclude)
    combos = parse_combos(combos)
    phases = parse_phases(phases)
    metric = parse_metric(metric)
    sort_key = parse_sort(sort)
    wanted_partition = parse_partition(partition)
    threshold = threshold_value(threshold)
    min_games = parse_min_games(min_games)
    limit = None if limit is None else parse_limit(limit)

    basis, selected, exclusions = _selected_rows(db, replay_root, now, filters, basis)
    if phase_none:
        selected = []
    elif phases:
        selected = [row for row in selected if phase_matches(row, phases)]
    # 本次报告只应看这些视角；临时表是连接内临时库，不写主库、不跨请求。
    db.execute('DROP TABLE IF EXISTS temp._report_selected')
    db.execute('CREATE TEMP TABLE _report_selected(digest TEXT NOT NULL, player TEXT NOT NULL, '
               'PRIMARY KEY(digest,player))')
    db.executemany('INSERT OR IGNORE INTO _report_selected(digest,player) VALUES(?,?)',
                   [(row['digest'],row['player']) for row in selected])
    names = index(Path(db.execute('PRAGMA database_list').fetchone()[2]).parent)
    ident_index, ident_version, ident_status = identity_reference(db)

    def identify(code):
        canonical, codes = ident_index.get(code, (code, [code]))
        return dict(requested_card=code, canonical_card=canonical, codes=codes,
                    status=ident_status if code in ident_index or ident_status == 'invalid_reference_exact_only' else 'exact',
                    reference_version=ident_version)
    # 起手不存在：先筛出可确证"共同没有这些牌"的小局，再在筛选后的小局上算各卡分母。
    # 未知/不完整起手不算不存在；没取到事实也按未知处理，不走"整局没抽到"的替代口径。
    opening = {}
    for code in exclude:
        ident = identify(code)
        marks = ','.join('?' for _ in ident['codes'])
        parts = {row[0] for row in db.execute(
            'SELECT DISTINCT partition FROM stat_build_cards WHERE code IN (%s)' % marks, list(ident['codes']))}
        # 额外卡不会出现在起手；用构筑里的分区判断，不依赖卡库元数据是否收录该卡号。
        if parts and not (parts & {'main', 'side'}):
            raise ValueError('起手排除只支持主卡。')
        opening[code] = identity_facts(db, ident['codes'], 'main', '_report_selected')
    excluded_by_opening = 0
    if opening:
        kept = []
        for row in selected:
            proven = row.get('draw_complete') == 1
            if proven:
                for facts in opening.values():
                    fact = facts.get((row['digest'], row['player']))
                    if fact is None or fact.get('initial_count') != 0:
                        proven = False
                        break
            if proven:
                kept.append(row)
        excluded_by_opening = len(selected) - len(kept)
        selected = kept
    base = win_rate(selected)
    roster = {key: value for key, value in basis['roster'].items() if key != 'members'}
    roster['member_count'] = len(basis['roster']['members'])

    # 本次选中构筑先落连接内临时表：卡表、facts 都只查一遍，不再逐构筑/逐卡查询。
    db.execute('DROP TABLE IF EXISTS temp._report_builds')
    db.execute('CREATE TEMP TABLE _report_builds(build TEXT PRIMARY KEY)')
    db.executemany('INSERT OR IGNORE INTO _report_builds(build) VALUES(?)',
                   ((build,) for build in dict.fromkeys(row['build'] for row in selected)))
    if codes or combos:
        targets = codes
    else:
        targets = sorted({row['code'] for row in db.execute(
            'SELECT DISTINCT code FROM stat_build_cards '
            'WHERE build IN (SELECT build FROM _report_builds)')})

    idents = {code: identify(code) for code in targets}
    parts = {code: _partition_for(code, names, wanted_partition) for code in targets}
    # Narrow requests need only their canonical/alternate cards, including combos.
    # Full-table requests keep every code. The projection is part of the raw key.
    needed_codes = None if not (codes or combos) else sorted({
        member for code in (*codes, *(c for combo in combos for c in combo))
        for member in identify(code)['codes']})
    # opening 指标只关心“这张卡在不在起手”，且只有 >0 的行会被使用；组合需要 0 值
    # 参与分母判定，不能过滤。命中部分索引 stat_card_facts_opening 时只需 4 列。
    # Opening reads include explicit zero for the reverse arm; NULL stays unknown.
    narrow_opening = metric == 'opening' and not combos
    needs_facts = metric != 'carried' or bool(combos)
    wanted_codes = set(needed_codes) if needed_codes is not None else None
    # 只带本报告真正消费的列：原先多取 appeared/draw_count/use_count/appearance_count
    # 四列，93 万行要为此多转换一次、缓存也多占三成。
    fact_fields = (('code','digest','player','partition','initial_count') if narrow_opening else
                   ('code','digest','player','partition','drawn','used','used_after_draw',
                    'initial_count'))
    def fact_dict(row):
        return row if isinstance(row, dict) else dict(zip(fact_fields, row))
    view_keys = [(row['digest'], row['player']) for row in selected]
    view_index = {key: position for position, key in enumerate(view_keys)}
    summary_unset = {}
    summary_selected_count = 0
    cached_facts_used = False

    def _chunks(items, size=300):
        for start in range(0, len(items), size):
            yield items[start:start + size]

    def _summary_tables(selected_table, builds_table, cached_only=False):
        """从 BLOB 摘要读；任何覆盖缺口都整体回退原表，避免混用两套口径。"""
        from .statistics_card_summary import decode_build, decode_view, load_builds

        nonlocal summary_selected_count, cached_facts_used
        builds = [r[0] for r in db.execute('SELECT build FROM ' + builds_table)]
        keys = {(r[0], r[1]) for r in db.execute('SELECT digest,player FROM ' + selected_table)}
        cached = basis.get('card_sets') or {}
        cached_builds = cached.get('builds') or {}
        cached_views = cached.get('views') or {}
        from_snapshot = (all(build in cached_builds for build in builds)
                         and (not needs_facts or all(key in cached_views for key in keys)))
        if cached_only and not from_snapshot:
            return None
        copies = []
        seen_builds = set()
        for chunk in _chunks(builds, 400):
            stored = (
                ((build, part, code, count) for build in chunk
                 for part, code, count in decode_build(cached_builds[build]))
                if from_snapshot else load_builds(db, chunk))
            for item in stored:
                copies.append(item)
                seen_builds.add(item[0])
        missing_builds = set(builds) - seen_builds
        for chunk in _chunks(list(missing_builds), 300):
            marks = ','.join('?' for _ in chunk)
            copies.extend(tuple(row) for row in db.execute(
                'SELECT build,partition,code,SUM(copies) copies FROM stat_build_cards '
                'WHERE build IN (%s) GROUP BY build,partition,code' % marks, chunk))
        if not needs_facts:
            cached_facts_used = cached_facts_used or from_snapshot
            return copies, []
        facts = []
        seen_views = set()
        # Drive by the selected primary keys in one pass instead of issuing a
        # composite IN query for every batch of views.
        view_data = (
            ((digest, player, cached_views[digest, player]) for digest, player in keys)
            if from_snapshot else db.execute(
                'SELECT s.digest,s.player,v.data FROM ' + selected_table + ' s '
                'CROSS JOIN stat_view_card_sets v ON v.digest=s.digest AND v.player=s.player'))
        for digest, player, data in view_data:
            key = digest, player
            for part, code, drawn, used, uad, initial in decode_view(data):
                seen_views.add(key)
                if wanted_codes is not None and code not in wanted_codes:
                    continue
                if narrow_opening:
                    if initial is None:
                        position = view_index.get(key)
                        if position is not None:
                            summary_unset.setdefault((code, part), set()).add(position)
                    else:
                        facts.append((code, digest, player, part, initial))
                else:
                    facts.append((code, digest, player, part, drawn, used, uad, initial))
        missing_views = keys - seen_views
        for chunk in _chunks(list(missing_views), 300):
            marks = ','.join('(?,?)' for _ in chunk)
            args = [value for key in chunk for value in key]
            code_filter = ''
            if needed_codes is not None:
                code_filter = ' AND f.code IN (' + ','.join('?' for _ in needed_codes) + ')'
                args += list(needed_codes)
            if narrow_opening:
                fact_sql = ('SELECT f.code,f.digest,f.player,f.partition,f.initial_count '
                            'FROM stat_card_facts f WHERE (f.digest,f.player) IN (' + marks + ') '
                            'AND f.initial_count>=0' + code_filter)
            else:
                fact_sql = ('SELECT ' + ','.join('f.' + field for field in fact_fields) +
                            ' FROM stat_card_facts f WHERE (f.digest,f.player) IN (' + marks + ')' + code_filter)
            facts.extend(tuple(row) for row in db.execute(fact_sql, args))
            if narrow_opening:
                null_args = [value for key in chunk for value in key]
                for code, part, digest, player in db.execute(
                        'SELECT z.code,z.partition,z.digest,z.player FROM stat_card_facts z '
                        'WHERE z.initial_count IS NULL AND (z.digest,z.player) IN (' + marks + ')',
                        null_args):
                    position = view_index.get((digest, player))
                    if position is not None:
                        summary_unset.setdefault((code, part), set()).add(position)
        summary_selected_count += len(keys)
        cached_facts_used = cached_facts_used or from_snapshot
        return copies, facts

    def read_raw_tables(selected_table="_report_selected", builds_table="_report_builds"):
        # 1—2 张卡直接按 code 索引定向读取，只需几千行事实；3 张以上按 code
        # 逐个扫索引反而比解码摘要慢，仍走摘要。未指定卡号也走摘要。
        direct = needed_codes is not None and len(needed_codes) <= 2
        got = None
        if not direct or basis.get('card_sets'):
            try:
                got = _summary_tables(selected_table, builds_table, cached_only=direct)
            except Exception:
                got = None
        if got is not None:
            return dict(copies=got[0], facts=got[1])
        projection = (' AND code IN (' + ','.join('?' for _ in needed_codes) + ')') if needed_codes else ''
        args = needed_codes or ()
        if narrow_opening:
            fact_sql = ('SELECT f.code,f.digest,f.player,f.partition,f.initial_count '
                        'FROM stat_card_facts f WHERE (f.digest,f.player) IN '
                        '(SELECT digest,player FROM ' + selected_table + ') '
                        'AND f.initial_count>=0' + projection)
        else:
            fact_sql = ('SELECT ' + ','.join('f.' + field for field in fact_fields) +
                        ' FROM stat_card_facts f WHERE (f.digest,f.player) IN '
                        '(SELECT digest,player FROM ' + selected_table + ')' + projection)
        return dict(copies=[tuple(row) for row in db.execute(
            'SELECT build,partition,code,SUM(copies) copies FROM stat_build_cards '
            'WHERE build IN (SELECT build FROM ' + builds_table + ')' + projection +
            ' GROUP BY build,partition,code', args)],
            facts=[tuple(row) for row in db.execute(fact_sql, args)] if needs_facts else [])
    from .statistics_report_intermediate import raw_tables
    # fact_fields 里 digest 的位置就是分桶拆分用的列：单次读到的行据此拆回各桶。
    with measure('card_report_raw_ms'):
        raw = raw_tables(db, read_raw_tables, projection=(needed_codes, narrow_opening, needs_facts),
                         chunk_loader=None, fact_digest_index=fact_fields.index('digest'),
                         use_cache=False)
    # 窄读只取 initial_count>0 的行，但旧口径里同一 (digest,player) 只要有一行
    # 是 NULL，合并结果就是“未知”并排除。摘要路径已在解码时顺手收集；回退路径
    # 仍查 NULL 部分索引（27 万行约 1.3 秒）。
    if summary_selected_count == len(view_index):
        unset_by_code_part = summary_unset
    else:
        unset_by_code_part = {}
        if narrow_opening and view_index:
            null_sql = ('SELECT z.code,z.partition,z.digest,z.player FROM stat_card_facts z '
                        'WHERE z.initial_count IS NULL AND (z.digest,z.player) IN '
                        '(SELECT digest,player FROM _report_selected)')
            null_args = ()
            if needed_codes is not None:
                null_sql += ' AND z.code IN (' + ','.join('?' for _ in needed_codes) + ')'
                null_args = list(needed_codes)
            for code, part, digest, player in db.execute(null_sql, null_args):
                position = view_index.get((digest, player))
                if position is not None:
                    unset_by_code_part.setdefault((code, part), set()).add(position)
    copies_lookup = {}
    for build, part, code, count in raw.pop('copies'):
        copies_lookup.setdefault((code, part), {})[build] = count
    rows_by_build = {}
    for row in selected:
        rows_by_build.setdefault(row['build'], []).append(row)
    # 本次 selected 的 facts 一次查回，按 (code,partition) 聚合；不再逐卡调用 card_identity.facts。
    facts_by_code = {}
    for fact in raw['facts']:
        key = (fact['code'], fact['partition']) if isinstance(fact, dict) else (fact[0], fact[3])
        facts_by_code.setdefault(key, []).append(fact)
    del raw
    view_by_key = {(row['digest'], row['player']): row for row in selected}
    rows = []
    for code in targets:
        ident = idents[code]
        part = parts[code]
        card_rows = []
        for canonical in ident['codes']:
            normal = [fact_dict(r) for r in facts_by_code.get((canonical, part), ())]
            card_rows.extend(normal)
            own = {(r['digest'], r['player']) for r in normal}
            for raw_fact in facts_by_code.get((canonical, 'other'), ()):
                r = fact_dict(raw_fact)
                view = view_by_key.get((r['digest'], r['player']))
                if view is None or view['build'] not in copies_lookup.get((canonical, part), {}):
                    continue
                if (r['digest'], r['player']) in own:
                    continue
                card_rows.append(r)
        facts = _merge_fact_rows(card_rows, part)
        if narrow_opening and unset_by_code_part:
            suppress = set()
            for canonical in ident['codes']:
                suppress.update(unset_by_code_part.get((canonical, part), ()))
            for position in suppress:
                facts.pop(view_keys[position], None)
        copies_by_build = {}
        for canonical in ident['codes']:
            for build, copies in copies_lookup.get((canonical, part), {}).items():
                copies_by_build[build] = copies_by_build.get(build, 0) + copies
        carried_rows = [row for build in copies_by_build for row in rows_by_build.get(build, ())]
        # 原来先按指标拼一个 pool 列表，再交给 win_rate 扫四遍；每张卡都重复一次，
        # 全表报告累计约 70 万行 × 4 遍。这里一趟同时算人数与胜负平。
        wins=losses=draws=unknown=0
        people=set()
        other_rows = []
        for row in carried_rows:
            people.add(row['player'])
            if metric != 'carried':
                fact = facts.get((row['digest'], row['player']))
                if not fact:
                    continue
                if ((metric == 'drawn' and fact.get('drawn') == 0 and row.get('draw_complete') == 1)
                        or (metric == 'used' and fact.get('used') == 0 and row.get('usage_complete') == 1)
                        or (metric == 'opening' and fact.get('initial_count') == 0)):
                    other_rows.append(row)
                if metric == 'drawn':
                    if fact.get('drawn') != 1:
                        continue
                elif metric == 'used':
                    if fact.get('used') != 1:
                        continue
                elif (fact.get('initial_count') or 0) <= 0:
                    continue
            outcome = row['outcome']
            if outcome == 'win':
                wins += 1
            elif outcome == 'loss':
                losses += 1
            elif outcome == 'draw':
                draws += 1
            else:
                unknown += 1
        games = wins + losses + draws
        if not games:
            continue
        rate = fraction(wins, games, unknown)
        other = win_rate(other_rows)
        rows.append(dict(
            code=code,
            name=_card_label(code, names),
            partition=part,
            people=len(people),
            games=games,
            wins=wins,
            losses=losses,
            draws=draws,
            unknown=unknown,
            rate=rate['percentage'],
            other=other,
            difference=(rate['percentage'] - other['percentage']
                        if other['percentage'] is not None else None),
            interval=interval(wins, games),
            sample_percentage=100 * games / base['denominator'] if base['denominator'] else None,
        ))

    # 组合行：所有组合卡都在初始手牌中（AND）；组合卡不在卡组按已知 0 处理。
    combo_rows = []
    for combo_index, combo in enumerate(combos, 1):
        groups = []
        seen_groups = set()
        for code in combo:
            canonical, members = ident_index.get(code, (code, [code]))
            if canonical in seen_groups:
                continue
            seen_groups.add(canonical)
            groups.append((canonical, tuple(sorted(set(members)))))
        group_builds = []
        initial_maps = []
        for canonical, members in groups:
            build_copies = {}
            for member in members:
                for build, copies in copies_lookup.get((member, 'main'), {}).items():
                    if copies > 0:
                        build_copies[build] = 1
            group_builds.append(build_copies)
            values = {}
            for member in members:
                for raw_fact in facts_by_code.get((member, 'main'), ()):
                    fact = fact_dict(raw_fact)
                    if fact.get('initial_count') is None:
                        continue
                    key = (fact['digest'], fact['player'])
                    values[key] = max(values.get(key, 0), int(fact['initial_count']))
            initial_maps.append(values)
        hits = []
        misses = []
        denominator = 0
        unknown = 0
        for row in selected:
            key = (row['digest'], row['player'])
            values = []
            known = True
            for position, _ in enumerate(groups):
                if row['build'] not in group_builds[position]:
                    values.append(0)
                    continue
                value = initial_maps[position].get(key)
                if value is None:
                    known = False
                    break
                values.append(value)
            if not known:
                unknown += 1
                continue
            denominator += 1
            if all(value > 0 for value in values):
                hits.append(row)
            else:
                misses.append(row)
        rate = win_rate(hits)
        other = win_rate(misses)
        games = rate['denominator']
        members = [ident_index.get(code, (code, [code]))[0] for code in combo]
        labels = []
        for code in combo:
            info = names.get(str(code))
            labels.append(dict(code=code, name=card_name(info) if info else '卡名暂缺'))
        combo_rows.append(dict(
            code=-combo_index,
            name='组合%d' % combo_index,
            partition='combo',
            is_combo=True,
            combo_members=labels,
            people=len({row['player'] for row in hits}),
            games=games,
            wins=rate['wins'],
            losses=rate['losses'],
            draws=rate['draws'],
            unknown=unknown,
            rate=rate['percentage'],
            other=other,
            difference=(rate['percentage'] - other['percentage']
                        if rate['percentage'] is not None and other['percentage'] is not None else None),
            interval=interval(rate['wins'], games),
            sample_percentage=100 * games / base['denominator'] if base['denominator'] else None,
            opening_hits=len(hits),
            opening_denominator=denominator,
            opening_rate=100 * len(hits) / denominator if denominator else None,
        ))
    rows.extend(combo_rows)

    eligible = len(rows)
    shown = rows
    notes = []
    snapshot = basis.get('snapshot') or {}
    if snapshot.get('stale'):
        age_minutes = max(1, int(round(float(snapshot.get('age') or 0.0) / 60.0)))
        notes.append('资格数据截至 %s（约 %d 分钟前）；后台刷新未完成，先展示最近一次成功结果。'
                     % (time.strftime('%m-%d %H:%M', time.localtime(float(snapshot['built_at']))),
                        age_minutes))
    elif float(snapshot.get('age') or 0.0) >= 300.0:
        # 快照在有效期内但已过一轮刷新：明确给出实际数据时间，不让人以为是刚刚的数据。
        age_minutes = max(1, int(round(float(snapshot.get('age') or 0.0) / 60.0)))
        notes.append('资格数据截至 %s（约 %d 分钟前），此后新增对局尚未计入。'
                     % (time.strftime('%m-%d %H:%M', time.localtime(float(snapshot['built_at']))),
                        age_minutes))
    if (filters and (filters.start_at is not None or filters.end_at is not None)
            and metric in ('opening', 'drawn')):
        complete = sum(1 for row in selected if row.get('draw_complete'))
        if selected and complete * 10 < len(selected):
            notes.append('所选日期范围的抽卡/起手记录不完整，抽到/起手小局会明显偏低；建议改用投入后或使用后。')
    result = dict(
        version=2,
        generated_at=min(float(now), float(snapshot.get('built_at', now))),
        unit='player_small_game_perspective',
        filters=dict(deck=list(filters.deck_types) if filters else [],
                     opponent=list(filters.opponent_types) if filters else [],
                     deck_no60=bool(filters and filters.deck_no60),
                     opponent_no60=bool(filters and filters.opponent_no60),
                     series=list(filters.series) if filters else [],
                     opponent_series=list(filters.opponent_series) if filters else [],
                     seat='all' if not filters or filters.first_player is None else ('first' if filters.first_player else 'second'),
                     start_at=filters.start_at if filters else None,
                     end_at=filters.end_at if filters else None,
                     phase=list(phases),
                     metric=metric, threshold=str(threshold), min_games=min_games,
                     sort=sort_key, partition=wanted_partition, exclude=list(exclude)),
        roster=roster,
        classification_revision=basis['classification_revision'],
        series_reference=basis['series_reference'],
        candidate_samples=len(basis['views']),
        selected_samples=len(selected),
        selected_games=len(game_digests(selected)),
        data_quality=dict(basis['diagnostics'], filter_exclusions=exclusions,
                          filter_exclusion_unit='first_failing_filter_per_perspective',
                          excluded_by_opening=excluded_by_opening,
                          snapshot_at=snapshot.get('built_at'),
                          card_facts_snapshot_at=snapshot.get('built_at') if cached_facts_used else None,
                          snapshot_age_seconds=snapshot.get('age'),
                          snapshot_stale=bool(snapshot.get('stale'))),
        base=dict(denominator=base['denominator'], wins=base['wins'], rate=base['percentage'],
                  unknown=base['unknown_samples']),
        rows=shown,
        total=eligible,
        shown=len(shown),
        truncated=len(shown) < eligible,
        notes=notes,
    )

    return result if limit is None else present(result, threshold, min_games, sort_key, limit, codes)


def present(source, threshold='1', min_games=0, sort='people', limit=MAX_ROWS, codes=()):
    """Presentation only; never change the selected population or denominator."""
    threshold = threshold_value(threshold)
    min_games = parse_min_games(min_games)
    sort_key = parse_sort(sort)
    limit = parse_limit(limit)
    denominator = source['base']['denominator']
    rows = [r for r in source['rows'] if r.get('is_combo') or
            (r['games'] >= min_games and
             (not denominator or Decimal(r['games']) * 100 >= threshold * denominator))]
    # 同名异画只保留卡号最小的那一行；统计已按 identity 合并，直接去重即可。
    by_name = {}
    for row in rows:
        key = row['name']
        previous = by_name.get(key)
        if previous is None or row['code'] < previous['code']:
            by_name[key] = row
    rows = list(by_name.values())

    if sort_key == 'people':
        rows.sort(key=lambda row: (-row['people'], -row['games'], row['code']))
    elif sort_key == 'games':
        rows.sort(key=lambda row: (-row['games'], -row['people'], row['code']))
    elif sort_key == 'rate':
        rows.sort(key=lambda row: (-(row['rate'] if row['rate'] is not None else -1), -row['games'], row['code']))
    elif sort_key == 'difference':
        rows.sort(key=lambda row: (row['difference'] is None,
                                  -(row['difference'] if row['difference'] is not None else 0),
                                  -row['games'], row['code']))
    elif sort_key == 'low':
        rows.sort(key=lambda row: (-(row['interval'][0] if row['interval'] else -1), -row['games'], row['code']))
    else:
        rows.sort(key=lambda row: (row['name'], row['code']))

    eligible = len(rows)
    shown = rows[:limit]
    notes = [n for n in source['notes'] if not n.startswith((
        '所选时间范围内没有达到当前门槛的卡；', '所选条件下没有达到门槛的卡；', '共 '))]
    filters = dict(source['filters'], threshold=str(threshold), min_games=min_games, sort=sort_key)
    if not eligible:
        if filters.get('start_at') is not None or filters.get('end_at') is not None:
            notes.append('所选时间范围内没有达到当前门槛的卡；可降低最少小局或样本占比，或切换统计范围。')
        elif codes:
            notes.append('所选条件下没有达到门槛的卡；可放宽条件或降低样本占比。')
    if eligible > len(shown):
        notes.append('共 %d 行达到门槛，只显示前 %d 行。' % (eligible, len(shown)))
    return dict(source, filters=filters, rows=shown, total=eligible, shown=len(shown),
                truncated=len(shown) < eligible, notes=notes)
