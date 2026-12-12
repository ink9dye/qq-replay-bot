# -*- coding: utf-8 -*-
"""前100卡牌使用量：主卡/备牌/总投入三张饼图。"""
from __future__ import annotations

import io
import json
import re
import sqlite3
import time
import unicodedata
from contextlib import closing
from pathlib import Path


def normalize(value):
    text = unicodedata.normalize('NFKC', str(value or '')).lower()
    return re.sub(r'[^0-9a-z\u4e00-\u9fff]', '', text)


def _card_index(data_dir):
    from .statistics_card_names import index
    return index(Path(data_dir))


def _recorded_copies(db, codes):
    """构筑库里这几个卡号各自的记录量；查询失败当作没有记录。"""
    marks = ','.join('?' for _ in codes)
    try:
        # 卡号只来自本地卡库的整数 id，占位符数量由 codes 决定。
        return {int(code): int(total or 0) for code, total in db.execute(
            'SELECT code, SUM(copies) FROM stat_build_cards '
            f'WHERE code IN ({marks}) GROUP BY code', list(codes))}
    except sqlite3.Error:
        return {}


def _prefer_recorded(db, exact, chosen):
    """同名卡号不止一个时，优先选构筑库里真有记录的那个号。

    先行服把卡写成 1013xxxxx，公开库收的是正式号；两边中文名相同，但统计
    数据只落在其中一个号上。旧逻辑永远取最小卡号，会落到空号，导致「使用量」
    「单卡流向」全是 0。只在当前选中的号没有记录时才改用有记录的号，其余情况
    保持原口径不变。
    """
    codes = sorted({item[1] for item in exact})
    if len(codes) < 2:
        return chosen
    counts = _recorded_copies(db, codes)
    if not counts or counts.get(chosen[1], 0) > 0:
        return chosen
    best = max((item for item in exact if counts.get(item[1], 0) > 0),
               key=lambda item: (counts[item[1]], -item[1]), default=None)
    return best or chosen


def resolve_card(data_dir, query, db=None):
    """返回 (code, name)；本地库按中文名/别名匹配。

    传入 db 时，同名多卡号会优先落到统计库里实际有记录的那个号。
    """
    wanted = normalize(query)
    if not wanted:
        raise ValueError('卡名不能为空')
    if wanted.isdigit() and 0 < int(wanted) <= 4294967295:
        code = int(wanted)
        info = _card_index(data_dir).get(str(code)) or {}
        return code, str(info.get('cn_name') or ('#%d' % code))
    exact, loose = [], []
    for info in _card_index(data_dir).values():
        names = [info.get(key) for key in ('cn_name', 'sc_name', 'md_name', 'nwbbs_n', 'cnocg_n')]
        for name in names:
            if not name:
                continue
            if normalize(name) == wanted:
                exact.append((0, int(info['id']), str(info.get('cn_name') or name)))
                break
            if wanted in normalize(name):
                loose.append((1, int(info['id']), str(info.get('cn_name') or name)))
                break
    hits = exact or loose
    if not hits:
        raise ValueError('本地卡库没有找到这张卡')
    hits.sort(key=lambda item: (item[0], len(item[2]), item[1]))
    chosen = hits[0]
    if db is not None and exact:
        chosen = _prefer_recorded(db, exact, chosen)
    return chosen[1], chosen[2]


def identity_codes(db, code):
    """同一张卡的异画/先行卡号；没有身份映射文件时只有它自己。"""
    from .card_identity import identity
    return identity(db, int(code))['codes'] or [int(code)]


def _session_key(row):
    session = row.get('observed_session_id')
    if session:
        return (session, tuple(row.get('observed_match_players') or ()))
    return row.get('digest')


def _latest_sessions(views):
    """每人最近一场的全部局次；分组与排序规则和 latest_views 一致。"""
    grouped = {}
    for row in views:
        grouped.setdefault(str(row['player']).strip(), {}).setdefault(_session_key(row), []).append(row)
    latest = {}
    for player, matches in grouped.items():
        latest[player] = max(
            matches.values(),
            key=lambda rows: max((r['recorded_at'], r.get('received_at', 0), r['digest'])
                                 for r in rows))
    return latest


def _selected_sessions(views, latest):
    """Use exactly the match containing the shared population's selected first game."""
    grouped = {}
    for row in views:
        player = str(row['player']).strip()
        selected = latest.get(player)
        if selected and _session_key(row) == _session_key(selected):
            grouped.setdefault(player, []).append(row)
    return grouped


def is_extra(data_dir, code):
    from .statistics_card_report import _partition_for
    return _partition_for(code, _card_index(data_dir), 'auto') == 'extra'


def _main_copies(db, builds, codes, partition='main'):
    """这些构筑里该卡在主卡分区的张数；换备换入的牌在第 2/3 局也算 main。"""
    builds = sorted({b for b in builds if b})
    if not builds or not codes:
        return {}
    marks = ','.join('?' for _ in codes)
    result = {}
    for start in range(0, len(builds), 400):
        chunk = builds[start:start + 400]
        slots = ','.join('?' for _ in chunk)
        for row in db.execute(
                'SELECT build, SUM(copies) AS copies FROM stat_build_cards '
                f"WHERE partition=? AND code IN ({marks}) AND build IN ({slots}) "
                'GROUP BY build', [partition, *codes, *chunk]):
            result[row['build']] = int(row['copies'] or 0)
    return result


def resolve_code(data_dir, code, db):
    """Exact API lookup; preserve the existing verified identity groups."""
    from .card_identity import identity
    from .card_search import card_name
    if type(code) is not int or not 1 <= code <= 4294967295:
        raise ValueError('bad_code')
    names = _card_index(data_dir)
    if not names:
        raise OSError('card_catalog_unavailable')
    group = identity(db, code)
    canonical = group['canonical_card']
    info = names.get(str(canonical)) or names.get(str(code))
    if info is None:
        info = next((names[str(member)] for member in group['codes']
                     if str(member) in names), None)
    if info is None:
        raise KeyError('card_not_found')
    return canonical, card_name(info)


def load_card_inputs(database, data_dir, now, card_name, *, usage, flow, code=None):
    """Load a card's front-100 inputs in one read transaction."""
    from .statistics_dashboard import population

    replay_root = Path(database).parent / 'replays'
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                 uri=True, timeout=5)) as db:
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        code, name = (resolve_card(data_dir, card_name, db) if code is None
                      else resolve_code(data_dir, code, db))
        codes = identity_codes(db, code)
        basis, latest, people = population(db, replay_root, now)
        sessions = {}
        if usage:
            sessions['usage'] = _selected_sessions(basis['views'], latest)
        if flow:
            sessions['flow'] = _latest_sessions(basis['views'])
        builds = {row.get('build') for group in sessions.values()
                  for rows in group.values() for row in rows}
        builds.update((latest.get(person['player']) or {}).get('build') for person in people)
        if is_extra(data_dir, code):
            sessions['partition'] = 'extra'
            builds = {r.get('build') for r in latest.values() if r and r.get('extra_complete') == 1}
            copies = _main_copies(db, builds, codes, 'extra')
        else:
            copies = _main_copies(db, builds, codes)
    return code, name, latest, people, sessions, copies


def collect(database, data_dir, now, card_name=None, *, code=None, load_inputs=None):
    inputs = (load_inputs() if load_inputs is not None else
              load_card_inputs(database, data_dir, now, card_name, usage=True, flow=False, code=code))
    code, name, latest, people, all_sessions, copies = inputs
    if all_sessions.get('partition') == 'extra':
        records = []
        dist = dict.fromkeys(range(4), 0)
        for person in people:
            row = latest.get(person['player']) or {}
            if row.get('extra_complete') != 1 or not row.get('build'):
                continue
            count = copies.get(row['build'], 0)
            dist[min(count, 3)] += 1
            records.append(dict(player=person['player'], deck=person.get('deck_type') or '未分类', extra=count))
        if not records:
            raise ValueError('暂无完整的首局额外卡组记录')
        return dict(code=code, name=name, partition='extra', current=len(records),
                    total_players=len(people), records=records, extra_dist=dist,
                    extra_used=len(records)-dist[0], extra_total=sum(r['extra'] for r in records))
    sessions = all_sessions['usage']
    records = []
    for person in people:
        player = person['player']
        row = latest.get(player) or {}
        build = row.get('build')
        games = sessions.get(player) or []
        later = [r for r in games if (r.get('observed_game_no') or 0) > 1]
        # population already selected the latest usable confirmed first game.
        # Reuse it, including its duplicate-record resolution, for the denominator.
        main_known = bool(row)
        main = copies.get(build, 0)
        side = side_out = 0
        side_known = False
        # 备牌没有直接记录（录像不含备牌表），只能看第 2/3 局相对第 1 局的净换入。
        if main_known and later:
            later_counts = [copies.get(r.get('build'), 0) for r in later]
            side = max(0, max(later_counts) - main)
            side_out = max(0, main - min(later_counts))
            side_known = True
        records.append(dict(player=player, rank=int(person.get('rank') or 999),
                            main=main, side=side, side_out=side_out,
                            main_known=main_known, known=side_known,
                            total=main + side, build=build, has_build=bool(row)))
    records.sort(key=lambda item: item['rank'])
    # 没有确认首局的录像直接忽略（不进任何分母），只在文案里报人数。
    valid = [row for row in records if row['main_known']]
    excluded = len(records) - len(valid)
    main_dist = {0: 0, 1: 0, 2: 0, 3: 0}
    side_dist = {0: 0, 1: 0, 2: 0, 3: 0}
    total_dist = {0: 0, 1: 0, 2: 0, 3: 0}
    for row in valid:
        main_dist[min(row['main'], 3)] += 1
        total_dist[min(row['total'], 3)] += 1
        side_dist[min(row['side'], 3)] += 1
    return dict(code=code, name=name, records=valid,
                covered=sum(1 for row in valid if row['has_build']),
                current=len(valid), total_players=len(records), excluded=excluded,
                side_available=bool(valid),
                side_known=len(valid), side_unknown=0,
                main_known=len(valid), main_unknown=0,
                side_used=sum(1 for row in valid if row['side'] > 0),
                main_dist=main_dist, side_dist=side_dist, total_dist=total_dist,
                main_total=sum(row['main'] for row in valid),
                side_total=sum(row['side'] for row in valid),
                total_total=sum(row['total'] for row in valid))


def load_hot_card_population(database, data_dir, now):
    """Use the unchanged card snapshot, preserving its existing storage format."""
    from . import qq_card_cache
    return qq_card_cache.ensure_snapshot(database, data_dir, now)


def _iter_hot_card_inputs(database, data_dir, now, *, players=None, snapshot=None, extra=False):
    wanted = None if players is None else {str(player).strip() for player in players}
    if wanted is not None and not wanted:
        return
    meta = snapshot if snapshot is not None else load_hot_card_population(database, data_dir, now)
    people = meta.get('people') or []
    if wanted is not None:
        people = [person for person in people if person['player'] in wanted]
    latest = meta.get('latest') or {}
    sessions = meta.get('sessions') or {}
    usage = sessions.get('usage') or {}
    builds = set()
    for person in people:
        player = person['player']
        selected = latest.get(player)
        if selected:
            builds.add(selected.get('build'))
            builds.update(row.get('build') for row in usage.get(player) or []
                          if (row.get('observed_game_no') or 0) > 1)
    all_copies = meta.get('copies') or {}
    if extra:
        from .qq_card_cache import extra_inputs
        all_copies, _ = extra_inputs(database, meta)
        sessions = dict(sessions, partition='extra')
        builds = {latest[p['player']]['build'] for p in people
                  if (latest.get(p['player']) or {}).get('extra_complete') == 1}
        names = _card_index(data_dir)
    candidates = {int(code) for build in builds
                  for code, count in (all_copies.get(str(build)) or {}).items() if int(count) > 0}
    for canonical in sorted(candidates):
        copies = {str(build): int(counts[str(canonical)]) for build, counts in all_copies.items()
                  if int(counts.get(str(canonical), 0)) > 0}
        name = (meta.get('code_names') or {}).get(str(canonical)) or ('#%d' % canonical)
        if extra and name.startswith('#'):
            name = (names.get(str(canonical)) or {}).get('cn_name') or name
        yield canonical, name, latest, people, sessions, copies


def collect_many(database, data_dir, now, *, players=None, snapshot=None, extra=False):
    """Yield the same usage payload per card from one shared population read."""
    for inputs in _iter_hot_card_inputs(database, data_dir, now, players=players, snapshot=snapshot, extra=extra):
        yield collect(database, data_dir, now, load_inputs=lambda: inputs)


def collect_hot_cards(database, data_dir, now, *, mode='main', players=None, snapshot=None, limit=50):
    """Rank existing usage payloads; do not retain all per-card player records."""
    import heapq

    if mode not in ('main', 'side', 'extra'):
        raise ValueError('invalid_hot_card_mode')

    def key(payload):
        used = sum(row[mode] > 0 for row in payload['records'])
        return (-used / payload['current'], -payload[mode + '_total'] / used, payload['code'])

    payloads = (payload for payload in collect_many(
        database, data_dir, now, players=players, snapshot=snapshot, extra=mode == "extra")
        if any(row[mode] > 0 for row in payload['records']))
    return heapq.nsmallest(limit, payloads, key=key)


def hot_card_messages(payloads, *, mode='main', deck=None):
    """Ten ranks per text node, with notes only at the start and end."""
    if not payloads:
        return []
    title = f'{deck} · 热卡' if deck else '前百 · 热卡'
    label = {'side':'备牌Side', 'main':'主卡', 'extra':'首局额外'}[mode]
    current = payloads[0]['current']
    pages = []
    for start in range(0, len(payloads), 10):
        end = min(start + 10, len(payloads))
        count = f'该卡组{current}人' if deck else f'有档案{current}人'
        subtitle = (f'{label}｜投入率前50｜{count}｜{start + 1}—{end}' if start == 0
                    else f'{label}｜{start + 1}—{end}')
        lines = [title, f'【{subtitle}】']
        for rank, payload in enumerate(payloads[start:end], start + 1):
            used = sum(row[mode] > 0 for row in payload['records'])
            rate = used / payload['current']
            average = payload[mode + '_total'] / used
            lines.append(f"{rank}. {payload['name']}｜{rate:.1%} · 平均{average:.2f}张")
        if start == 0:
            if mode == 'side':
                lines.append('注：Side=第2/3局相对首局的净换入，多局取最大值')
            lines.append(f'注：投入率=净换入人数÷{current}人；平均张数只算净换入者' if mode == 'side'
                         else f'注：投入率=携带人数÷{current}人；平均张数只算携带者')
            if deck and current < 3:
                lines.append('注：该卡组样本不足')
        if end == len(payloads):
            if mode == 'extra':
                lines.append('注：只统计首局额外卡表完整的玩家')
            elif deck:
                lines.append('注：发「前百热卡」看全前百主卡，「前百热卡 side」看全前百备牌')
            elif mode == 'side':
                lines.append('注：发「前百热卡」看主卡，「前百热卡 卡组名」看单个卡组')
            else:
                lines.append('注：发「前百热卡 side」看备牌，「前百热卡 卡组名」看单个卡组')
        pages.append('\n'.join(lines))
    return pages


def _pie(draw, items, title, center, fonts):
    """Same clockwise wedges and percentage threshold, without pyplot."""
    import math
    from .top100_pie import _center_text
    shown = [(label, value, color) for label, value, color in items if value]
    if not shown:
        shown = [('无记录', 1, '#D9DEE7')]
    cx, cy = center
    radius = 196
    box = (cx-radius, cy-radius, cx+radius, cy+radius)
    total = sum(value for _, value, _ in shown)
    angle = -90.0
    for _label, value, color in shown:
        sweep = 360.0 * value / total
        draw.pieslice(box, angle, angle+sweep, fill=color, outline='white', width=2)
        percent = 100.0 * value / total
        if percent >= 4:
            middle = math.radians(angle+sweep/2)
            _center_text(draw, cx+radius*.68*math.cos(middle),
                         cy+radius*.68*math.sin(middle), f'{percent:.0f}%', fonts[2], 'white')
        angle += sweep
    _center_text(draw, cx, 105, title, fonts[0], '#222222')
    detail = ' · '.join(f'{label} {value}人' for label, value, _ in shown)
    _center_text(draw, cx, 142, detail, fonts[1], '#333333')


def render(database, data_dir, now, card_name, *, load_inputs=None):
    from .qq_diagnostics import phase
    with phase('statistics_collect'):
        payload = collect(database, data_dir, now, card_name, load_inputs=load_inputs)
    with phase('image_render'):
        from PIL import Image, ImageDraw
        from .top100_pie import _font, _center_text
        image = Image.new('RGB', (1800, 680), 'white')
        draw = ImageDraw.Draw(image)
        fonts = (_font(24), _font(17), _font(22, bold=True))
        palette = ['#AAB5C4', '#4E79A7', '#59A14F', '#E15759', '#B07AA1']
        unknown_color = '#D9DEE7'
        if payload.get('partition') == 'extra':
            image = image.crop((0, 0, 960, 680))
            draw = ImageDraw.Draw(image)
            items = [(f'{k}张', v, palette[k]) for k,v in payload['extra_dist'].items()]
            _pie(draw, items, '首局额外投入（人数）', (480,370), fonts)
            title = f"前100使用量 · {payload['name']}（{payload['code']:08d}）"
            size = 29
            while size > 12 and draw.textlength(title, font=_font(size, bold=True)) > 920:
                size -= 1
            _center_text(draw, 480, 35, title, _font(size, bold=True), '#222222')
            _center_text(draw, 480, 632, f"携带 {payload['extra_used']}/{payload['current']} 人 · 仅统计完整首局额外卡表", fonts[1], '#52647A')
            output = io.BytesIO()
            image.save(output, format='PNG', compress_level=3)
            return output.getvalue(), payload
        unknown = payload['side_unknown']
        def items(dist):
            return [(f'{key}张', dist[key], palette[key]) for key in (0, 1, 2, 3)]
        main_items = items(payload['main_dist'])
        if payload['main_unknown']:
            main_items += [('未知', payload['main_unknown'], unknown_color)]
        _pie(draw, main_items, '主卡投入（确证首局，人数）', (300, 370), fonts)
        if payload['side_available']:
            side_items = items(payload['side_dist'])
            total_items = items(payload['total_dist'])
            if unknown:
                side_items += [('未知', unknown, unknown_color)]
            if payload['main_unknown']:
                total_items += [('未知', payload['main_unknown'], unknown_color)]
            _pie(draw, side_items, '备牌换入（证据，人数）', (900, 370), fonts)
            _pie(draw, total_items, '总投入（主卡+换入，人数）', (1500, 370), fonts)
        else:
            _pie(draw, [('无换备证据', payload['current'], unknown_color)],
                 '备牌换入（暂无证据）', (900, 370), fonts)
            _pie(draw, [('无换备证据', payload['current'], unknown_color)],
                 '总投入（暂无证据）', (1500, 370), fonts)
        title = (f"前100使用量 · {payload['name']}（{payload['code']:08d}） · "
                 f"有效 {payload['current']}/{payload['total_players']} 人（排除 {payload['excluded']} 人）")
        _center_text(draw, 900, 35, title, _font(29, bold=True), '#222222')
        footer = ('主卡=确证第 1 局；备牌=所选同场第 2/3 局相对第 1 局的净换入（录像无备牌表：未换入≠没带）；'
                  f'主卡未知 {payload["main_unknown"]} 人、备牌未知 {unknown} 人；总投入=主卡+换入（下界）。')
        _center_text(draw, 900, 632, footer, _font(17), '#8A5A00')
        output = io.BytesIO()
        image.save(output, format='PNG', compress_level=3)
        return output.getvalue(), payload
