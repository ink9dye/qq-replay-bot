# -*- coding: utf-8 -*-
"""QQ「单卡胜率」：总体、先后攻、胜率 Top5 与饼图人数 Top5 对阵胜率。

复用 top100.eligible_views 的资格与 card_statistics 的事实/对阵算法；本模块
只做取卡名、只读连接、30 秒双方前200人口快照与结果小缓存，不新增统计口径。
"""
from __future__ import annotations

import copy
import sqlite3
from collections import Counter
import threading
import time
from contextlib import closing
from pathlib import Path

CACHE_SECONDS = 30.0
CACHE_MAX = 16
_BASIS_SECONDS = 30.0
_CACHE = {}
_BASIS = {}
_LOCK = threading.Lock()
MATCHUP_MIN_GAMES = 10
MATCHUP_FALLBACK_GAMES = 5
MATCHUP_LIMIT = 5
SAMPLE_WARN = 200
# 档案结构版本：3 起带 综合/主卡局/Side局 三段；旧档案按未命中处理，实时补算后写回。
SCHEMA = 4
SPLITS = ('all', 'main', 'side')


def resolve_card(database, query):
    """卡名或卡号 -> (code, name)。卡名沿用「使用量」的本地库匹配。"""
    text = str(query or '').strip()
    if text.isdigit() and 0 < int(text) <= 4294967295:
        code = int(text)
        try:
            from .statistics_card_names import index
            from .card_search import card_name
            info = index(Path(database).resolve().parent).get(str(code))
            name = card_name(info) if info else ('#%d' % code)
        except Exception:
            name = '#%d' % code
        return code, name
    from .card_usage_pie import resolve_card as resolve_name
    path = Path(database).resolve()
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True, timeout=5)) as db:
        return resolve_name(path.parent, text, db)


def _stamp(db, now):
    """名册/分类/有效对局/排除状态变化时让 30 秒人口快照失效。"""
    roster = db.execute('SELECT version,updated_at,last_error FROM stat_roster_state '
                        'WHERE singleton=1').fetchone()
    revision = db.execute('SELECT revision FROM stat_classification_state '
                          'WHERE singleton=1').fetchone()
    games = db.execute('SELECT COUNT(*),MAX(received_at) FROM stat_games WHERE expires_at>?',
                       (float(now),)).fetchone()
    exclusions = db.execute('SELECT COUNT(*) FROM stat_exclusions').fetchone()
    from .statistics_rank_scope import membership_version
    from .statistics_quality import enabled
    return (membership_version(db, now), enabled(db), tuple(roster) if roster else None,
            tuple(revision) if revision else None,
            tuple(games), tuple(exclusions))


def _matched_basis(db, replay_root, now):
    """双方都在当前前200、且对手唯一的玩家视角；只算一次，30 秒内复用。"""
    from .top100 import eligible_views
    from .statistics_rank_scope import population_scope
    with population_scope('200', '200'):
        basis = eligible_views(db, Path(replay_root), float(now), False, 'default',
                               annotate_series=False, with_diagnostics=False)
    return [dict(row) for row in basis['views']]


def _basis(db, replay_root, now):
    key = (str(Path(db.execute('PRAGMA database_list').fetchone()[2]).resolve()),
           _stamp(db, now))
    now_mono = time.monotonic()
    with _LOCK:
        hit = _BASIS.get(key)
        if hit is not None and 0 <= now_mono - hit[0] < _BASIS_SECONDS:
            return hit[1]
    selected = _matched_basis(db, replay_root, now)
    with _LOCK:
        _BASIS[key] = (time.monotonic(), selected)
        for old in [k for k in _BASIS if k[0] == key[0] and k != key]:
            _BASIS.pop(old, None)
        if len(_BASIS) > 4:
            _BASIS.pop(min(_BASIS, key=lambda item: _BASIS[item][0]), None)
    return selected


def _compute(database, replay_root, now, code, limit=MATCHUP_LIMIT):
    from .card_identity import facts as identity_facts
    from .card_statistics import _opponent_rows
    from .qq_diagnostics import phase
    from . import qq_winrate_basis
    snapshot = qq_winrate_basis.load(database, now)
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                 uri=True, timeout=5)) as db:
        db.row_factory = sqlite3.Row
        with phase('winrate_population'):
            from .statistics_rank_scope import membership_version
            rank_version = membership_version(db, now)
            basis = snapshot['rows'] if snapshot is not None else _basis(db, replay_root, now)
        with phase('winrate_card_builds'):
            info, selected = _card_views(db, basis, code)
        with phase('winrate_facts'):
            db.execute('CREATE TEMP TABLE _card_winrate_selected(digest TEXT NOT NULL, '
                       'player TEXT NOT NULL, PRIMARY KEY(digest,player))')
            db.executemany('INSERT OR IGNORE INTO _card_winrate_selected(digest,player) VALUES(?,?)',
                           [(row['digest'], row['player']) for row in selected])
            facts = identity_facts(db, info['codes'], 'main', '_card_winrate_selected')
            opponents = _opponent_rows(db, {row['digest'] for row in selected}, views=selected)
        with phase('winrate_popular_decks'):
            if snapshot is not None and isinstance(snapshot.get('popular'), list):
                decks = snapshot['popular']
            else:
                decks = _popular_decks(db, replay_root, now)
        with phase('winrate_summary'):
            payload = build_payload(db, replay_root, now, code, info, selected, facts,
                                    opponents, decks, _baselines(basis), None, limit,
                                    rank_version=rank_version)
    return payload


def _card_views(db, basis, code):
    """Restrict downstream reads to views eligible for either result."""
    from .card_identity import identity

    info = identity(db, int(code))
    codes = info['codes']
    builds = sorted({row['build'] for row in basis})
    copies = {}
    marks = ','.join('?' for _ in codes)
    for start in range(0, len(builds), 400):
        chunk = builds[start:start + 400]
        slots = ','.join('?' for _ in chunk)
        for row in db.execute(
                f'SELECT build,SUM(copies) copies FROM stat_build_cards '
                f'WHERE code IN ({marks}) AND partition=? AND build IN ({slots}) '
                f'GROUP BY build', [*codes, 'main', *chunk]):
            copies[row['build']] = row['copies']
    return info, [dict(row, copies=copies[row['build']]) for row in basis
                  if int(copies.get(row['build']) or 0) > 0]


def _summarize(db, replay_root, now, selected, facts, opponents, decks, limit):
    from .card_statistics import matchups
    result = matchups(db, selected, facts, 'main', limit,
                      MATCHUP_MIN_GAMES, MATCHUP_FALLBACK_GAMES,
                      opponents=opponents, prefiltered_population=True)
    popular = _popular_matchups(db, replay_root, now, selected, facts, opponents, decks=decks)
    order = {}
    for label, value in (('first', 1), ('second', 0), ('unknown', None)):
        subset = [row for row in selected if row.get('first_player') == value]
        order[label] = matchups(db, subset, facts, 'main', limit=0,
                               opponents=opponents, prefiltered_population=True)['base']
    return dict(matchups=result, order=order, popular_matchups=popular)


def _known_games(bucket):
    bucket = bucket or {}
    return int(bucket.get('wins', 0)) + int(bucket.get('losses', 0)) + int(bucket.get('draws', 0))


def _bucket(rows):
    known = [row for row in rows if row.get('outcome') in ('win', 'loss', 'draw')]
    return dict(wins=sum(row['outcome'] == 'win' for row in known),
                losses=sum(row['outcome'] == 'loss' for row in known),
                draws=sum(row['outcome'] == 'draw' for row in known), games=len(known))


def _baseline(basis):
    return {seat: _bucket([row for row in basis if row.get('first_player') == value])
            for seat, value in (('first', 1), ('second', 0))}


def _split_rows(rows, split):
    """综合=全部；主卡局=该场第 1 局；Side局=该场第 2/3 局。局次未知只进综合。"""
    if split == 'all':
        return rows
    if split == 'main':
        return [row for row in rows if row.get('observed_game_no') == 1]
    return [row for row in rows if (row.get('observed_game_no') or 0) >= 2]


def _baselines(basis):
    """三段各自的全前200基准：只看该段座位明确的视角。"""
    return {split: _baseline(_split_rows(basis, split)) for split in SPLITS}


def build_payload(db, replay_root, now, code, info, selected, facts, opponents, decks,
                  baselines, name=None, limit=MATCHUP_LIMIT, *, rank_version=None):
    """综合 / 主卡局 / Side局 三段共用同一批人口、事实、对手与热门卡组，口径不变。"""
    # initial_count is opening-hand evidence; drawn also includes later draws.
    opening_facts = {key: dict(fact, used=(int(fact['initial_count'] > 0)
                     if fact.get('initial_count') is not None else None))
                     for key, fact in facts.items()}
    # 反向臂：同一批带此卡视角里的没使用 / 起手无；未知不计。
    not_used_facts = _arm_facts(facts, selected, lambda row, fact: (
        fact['used'] == 0 and row.get('usage_complete') == 1)
        if fact.get('used') is not None else None)
    opening_not_facts = _arm_facts(facts, selected, lambda row, fact: (
        int(fact['initial_count']) == 0)
        if fact.get('initial_count') is not None else None)

    def arm(rows, arm_facts, other_facts):
        data = _summarize(db, replay_root, now, rows, arm_facts, opponents, decks, limit)
        other = _summarize(db, replay_root, now, rows, other_facts, opponents, [], limit)
        for row in (data['matchups']['rows'] + data['popular_matchups']['rows']):
            row['other'] = _deck_bucket(db, rows, other_facts, opponents, row['deck_type'])
        return data, dict(base=other['matchups']['base'], order=other['order'])

    payload = dict(card=info['canonical_card'], code=code, name=name,
                   generated_at=float(now), schema=SCHEMA, baseline=baselines,
                   rank_membership_version=rank_version)
    sections = {}
    for split in SPLITS:
        rows = _split_rows(selected, split)
        used, not_used = arm(rows, facts, not_used_facts)
        opening, opening_not = arm(rows, opening_facts, opening_not_facts)
        opening['matchups']['unit'] = 'initial_hand_small_game_perspective'
        sample = dict(
            used=_known_games(used['matchups']['base']) + _known_games(not_used['base']),
            opening=_known_games(opening['matchups']['base']) + _known_games(opening_not['base']))
        block = dict(used=used, opening=opening, not_used=not_used,
                     opening_not=opening_not, sample=sample, games=len(rows),
                     no_game_no=sum(1 for row in rows if not row.get('observed_game_no')))
        if split == 'all':
            payload.update(used, opening=opening, not_used=block['not_used'],
                           opening_not=block['opening_not'], sample=sample,
                           games=block['games'], no_game_no=block['no_game_no'])
        else:
            sections[split] = block
    payload['sections'] = sections
    return payload


def shrink(payload, limit):
    """按入口上限裁对手卡组行；QQ 要 5 行、API/安卓按请求 limit，结构与口径完全相同。"""
    value = copy.deepcopy(payload)
    blocks = [[value, value.get('opening') or {}]]
    for split in ('main', 'side'):
        block = (value.get('sections') or {}).get(split) or {}
        blocks.append([block.get('used') or {}, block.get('opening') or {}])
    for pair in blocks:
        for section in pair:
            matchups = section.get('matchups')
            if isinstance(matchups, dict):
                rows = matchups.get('rows') or []
                matchups['rows'] = rows[:limit]
                matchups['limit'] = limit
    return value


def _arm_facts(facts, selected, predicate):
    """把一条反向臂铺成 used=1/0/None 的事实表，交给原 matchups 口径。"""
    result = {}
    for row in selected:
        fact = facts.get((row['digest'], row['player'])) or {}
        verdict = predicate(row, fact)
        result[(row['digest'], row['player'])] = dict(
            fact, used=(1 if verdict is True else (None if verdict is None else 0)))
    return result


def _deck_bucket(db, selected, facts, opponents, deck_type):
    """单个对手卡组下的反向臂胜率；只为已展示行补数，不参与排序。"""
    from .card_statistics import matchups
    subset = [row for row in selected
              if any(other['player'] != row['player'] and other.get('deck_type') == deck_type
                     for other in opponents.get(row['digest'], ()))]
    if not subset:
        return dict(wins=0, losses=0, draws=0, games=0)
    return matchups(db, subset, facts, 'main', limit=0, opponents=opponents,
                    prefiltered_population=True)['base']


def _popular_decks(db, replay_root, now):
    """与前百饼图同一份人口：每人最新有效首局，按具体卡组人数排序。"""
    from .statistics_dashboard import population
    _, _, people = population(db, Path(replay_root), float(now), resolve_rank=False,
                              include_details=False)
    counts = Counter(person['deck_type'] or '未识别' for person in people
                     if person['observed'])
    total = sum(counts.values())
    # 未识别仍进饼图占比分母，但不是可以查询胜率的具体卡组。
    return [dict(deck_type=name, players=count, share=100 * count / total)
            for name, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
            if name != '未识别'][:MATCHUP_LIMIT]


def _popular_matchups(db, replay_root, now, selected, facts, opponents, decks=None):
    from .card_statistics import matchups
    rows = []
    for deck in (_popular_decks(db, replay_root, now) if decks is None else decks):
        # 复用已有事实与逐局对手，不按当前代表构筑替换历史对手卡组。
        subset = [row for row in selected
                  if any(other['player'] != row['player']
                         and other.get('deck_type') == deck['deck_type']
                         for other in opponents.get(row['digest'], ()))]
        base = matchups(db, subset, facts, 'main', limit=0, opponents=opponents, prefiltered_population=True)['base']
        rows.append(dict(deck, **base, low_sample=0 < base['games'] < MATCHUP_MIN_GAMES))
    return dict(rows=rows, limit=MATCHUP_LIMIT, selection='top100_pie_exact_deck_players')


def collect(database, replay_root, now, card_name=None, *, code=None, limit=MATCHUP_LIMIT):
    if type(limit) is not int or not 1 <= limit <= 20:
        raise ValueError('bad_param')
    if code is None:
        code, name = resolve_card(database, card_name)
    else:
        from .card_usage_pie import resolve_code
        with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                     uri=True, timeout=5)) as db:
            code, name = resolve_code(Path(database).resolve().parent, code, db)
    from .statistics_rank_scope import membership_version
    key = (str(Path(database).resolve()), code, limit, membership_version(database, now))
    current = time.monotonic()
    with _LOCK:
        hit = _CACHE.get(key)
        if hit is not None and 0 <= current - hit[0] < CACHE_SECONDS:
            return dict(hit[1], name=name)
    payload = _compute(database, replay_root, now, code, limit=limit)
    payload['generated_at'] = float(now)
    payload['name'] = name
    payload['code'] = code
    with _LOCK:
        _CACHE[key] = (time.monotonic(), payload)
        if len(_CACHE) > CACHE_MAX:
            for old in sorted(_CACHE, key=lambda item: _CACHE[item][0])[:len(_CACHE) - CACHE_MAX]:
                _CACHE.pop(old, None)
    return payload


def _display_width(text):
    from unicodedata import east_asian_width
    return sum(2 if east_asian_width(char) in ('W', 'F', 'A') else 1 for char in str(text))


def _pad(text, width):
    text = str(text)
    return text + ' ' * max(0, width - _display_width(text))


def _percent(bucket):
    bucket = bucket or {}
    decided = int(bucket.get('wins') or 0) + int(bucket.get('losses') or 0)
    if not decided:
        return '—'
    return '%.1f%%' % (100 * int(bucket['wins']) / decided)


def _difference(left, right):
    left, right = left or {}, right or {}
    decided_left = int(left.get('wins') or 0) + int(left.get('losses') or 0)
    decided_right = int(right.get('wins') or 0) + int(right.get('losses') or 0)
    if not decided_left or not decided_right:
        return '—'
    value = (100 * left['wins'] / decided_left
             - 100 * right['wins'] / decided_right)
    # 方向用 ↑/↓，单位写 %（数值仍是百分点差）；相等时不带箭头。
    arrow = '↑' if value > 0 else ('↓' if value < 0 else '')
    return '%s%.1f%%' % (arrow, abs(value))


def _samples(left, right):
    """差值背后的样本量：胜+负，与胜率同一分母，形如（样本数：11|2）。"""
    def decided(bucket):
        bucket = bucket or {}
        return int(bucket.get('wins') or 0) + int(bucket.get('losses') or 0)
    return '（样本数：%d|%d）' % (decided(left), decided(right))


def _table_lines(rows, left_name, right_name):
    """伪装成列表：按显示宽度补齐；rows 为 (行名, 左臂, 右臂)。"""
    widths = (6, 6, 6, 7)
    lines = [
        _pad('项目', widths[0]) + '｜' + _pad(left_name, widths[1]) + '｜'
        + _pad(right_name, widths[2]) + '｜' + _pad('差值', widths[3]),
    ]
    for label, left, right in rows:
        lines.append(_pad(label, widths[0]) + '｜' + _pad(_percent(left), widths[1]) + '｜'
                     + _pad(_percent(right), widths[2]) + '｜'
                     + _pad(_difference(left, right), widths[3]) + _samples(left, right))
    return lines


def _section_lines(heading, rows, left_name, right_name):
    lines = [f'【{heading}】{left_name} ｜ {right_name} ｜ 差值']
    for row in rows:
        lines.append(f"{row.get('deck_type') or '未识别'} {_percent(row)} ｜ "
                     f"{_percent(row.get('other'))} ｜ "
                     f"{_difference(row, row.get('other'))}"
                     + _samples(row, row.get('other')))
    if not rows:
        lines.append('—')
    return lines


def _legacy_message(payload, *, opening=False):
    from .reply_format import result, section, title
    name = payload.get('name') or f"#{payload['code']}"
    data = (payload.get('opening') or {}) if opening else payload
    label = '起手抽到' if opening else '实际使用'
    matchups = data.get('matchups') or {}
    order = data.get('order') or {}
    lines = [
        title(name, f'前200单卡胜率 · {label}'),
        f"总体 {result(matchups.get('base') or {})}",
        f"先攻 {result(order.get('first') or {})}",
        f"后攻 {result(order.get('second') or {})}",
    ]
    popular = (data.get('popular_matchups') or {}).get('rows') or []
    best = (matchups.get('rows') or [])[:5]
    lines.append(section('对前百饼图前5卡组'))
    lines.extend([f"{row['deck_type']} {result(row)}" for row in popular[:5]] or ['—'])
    lines.append(section('这张卡最好打的卡组'))
    lines.extend([f"{row['deck_type']} {result(row)}" for row in best] or ['暂无'])
    return '\n'.join(line.rstrip() for line in lines)


SMALL_N = 30


def _decided(bucket):
    bucket = bucket or {}
    return int(bucket.get('wins') or 0) + int(bucket.get('losses') or 0)


def _pp(left, right):
    """差值：+6.5pp / -0.7pp / 0.0pp；任一侧没有有效局时写 —。"""
    left_n, right_n = _decided(left), _decided(right)
    if not left_n or not right_n:
        return '—'
    value = 100 * (left or {})['wins'] / left_n - 100 * (right or {})['wins'] / right_n
    return '%+.1fpp' % value


def _n_text(left, right):
    return 'n=%d|%d' % (_decided(left), _decided(right))


def _row_line(label, left, right):
    line = '%s：%s/%s，%s；%s' % (label, _percent(left), _percent(right),
                                 _pp(left, right), _n_text(left, right))
    if min(_decided(left), _decided(right)) < SMALL_N:
        line += '〔小样本〕'
    return line


def _block(payload, opening, split):
    """取一条臂在某个局次段的数据、反向臂与样本量。"""
    if split == 'all':
        data = (payload.get('opening') or {}) if opening else payload
        other = (payload.get('opening_not') if opening else payload.get('not_used')) or {}
        sample = (payload.get('sample') or {}).get('opening' if opening else 'used')
    else:
        block = (payload.get('sections') or {}).get(split) or {}
        data = (block.get('opening') if opening else block.get('used')) or {}
        other = (block.get('opening_not') if opening else block.get('not_used')) or {}
        sample = (block.get('sample') or {}).get('opening' if opening else 'used')
    return data, other, sample


def _splits(payload):
    if isinstance(payload.get('sections'), dict) and payload['sections']:
        return (('all', '综合'), ('main', '主卡局'), ('side', 'Side局'))
    return (('all', '综合'),)


def _baseline_text(payload, splits, opening):
    raw = payload.get('baseline') or {}
    parts = []
    for split, label in splits:
        first = (raw.get(split) or {}).get('first')
        if first is None and split == 'all':
            first = raw.get('first')
        parts.append('%s%s' % (label, _percent(first or {})))
    return '环境先攻基准（仅参照）：' + '｜'.join(parts)


def _head(payload, opening, splits, sample):
    """标题 + 读法 + 差值定义 + 基准；每条消息都自带，单条被点开也能读。"""
    name = payload.get('name') or f"#{payload['code']}"
    label = '起手' if opening else '使用'
    left_name, right_name = ('起手有', '起手无') if opening else ('使用', '没使用')
    return [
        f'{name}｜单卡胜率·{label}｜双方前200',
        f'有效玩家视角{sample}',
        f'读法：每行={left_name}/{right_name}，差值；{_n_text_legend(left_name, right_name)}',
        f'差值={left_name}−{right_name}；pp=百分点，不是相对提升',
        _baseline_text(payload, splits, opening),
    ]


def _n_text_legend(left_name, right_name):
    return 'n=%s/%s的样本数' % (left_name, right_name)


def _summary_page(payload, opening):
    """总表：综合 / 主卡局 / Side局 各三行，纵向连续比较。"""
    splits = _splits(payload)
    _, _, sample = _block(payload, opening, 'all')
    lines = _head(payload, opening, splits, sample)
    for split, heading in splits:
        data, other, _ = _block(payload, opening, split)
        order = data.get('order') or {}
        other_order = other.get('order') or {}
        lines.append('')
        lines.append(f'【{heading}】')
        lines.append(_row_line('总体', (data.get('matchups') or {}).get('base'), other.get('base')))
        lines.append(_row_line('先攻', order.get('first'), other_order.get('first')))
        lines.append(_row_line('后攻', order.get('second'), other_order.get('second')))
    lines.append('')
    if opening:
        lines.append('口径：起手=起始手牌含有；后续抽到不算，也不要求发出事件')
    else:
        lines.append('口径：使用=发出召唤/特殊召唤/翻转召唤/发动事件，含被无效')
    if len(splits) > 1:
        lines.append('局次：主卡局=第1局；Side局=第2/3局；综合还含局次未知')
    lines.append('n=胜+负；平局计入局数，但不进胜率和n')
    return '\n'.join(lines)


def _deck_rows(payload, opening, split):
    data, other, _ = _block(payload, opening, split)
    return (data.get('popular_matchups') or {}).get('rows') or [], (data.get('matchups') or {}).get('rows') or []


def _deck_lines(rows, opening):
    if not rows:
        return ['—']
    lines = []
    for row in rows:
        lines.append('%s：%s/%s，%s；%s%s' % (
            row.get('deck_type') or '未识别', _percent(row), _percent(row.get('other')),
            _pp(row, row.get('other')), _n_text(row, row.get('other')),
            '〔小样本〕' if min(_decided(row), _decided(row.get('other'))) < SMALL_N else ''))
    return lines


def _decks_page(payload, opening):
    """卡组细分：只用综合那一段（分段后多数卡不足 10 局）。"""
    name = payload.get('name') or f"#{payload['code']}"
    label = '起手' if opening else '使用'
    left_name, right_name = ('起手有', '起手无') if opening else ('使用', '没使用')
    popular, best = _deck_rows(payload, opening, 'all')
    lines = [
        f'{name}｜{label}·卡组细分｜仅综合',
        f'读法：{left_name}%/{right_name}%，差值；{_n_text_legend(left_name, right_name)}',
        'pp=百分点；任一侧n<30时标〔小样本〕',
        '',
        '【对前百饼图前5卡组】',
    ]
    lines.extend(_deck_lines(popular, opening))
    lines.append('')
    lines.append('【这张卡好打的卡组】')
    lines.extend(_deck_lines(best, opening))
    return '\n'.join(lines)


def message(payload, *, opening=False, footer=None):
    """总表那一页；旧档案退回原有版式。"""
    if payload.get('schema') not in (2, SCHEMA):
        return _legacy_message(payload, opening=opening)
    return _summary_page(payload, opening)


def messages(payload, *, footer=None):
    """使用·总表 / 使用·卡组 / 起手·总表 / 起手·卡组，合并成一条聊天记录。"""
    if payload.get('schema') not in (2, SCHEMA):
        return [message(payload), message(payload, opening=True)]
    return [_summary_page(payload, False), _decks_page(payload, False),
            _summary_page(payload, True), _decks_page(payload, True)]
