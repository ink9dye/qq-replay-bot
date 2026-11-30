"""QQ presentation and fixed-opponent selection for recent Side games."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path

from .card_search import card_name
from .card_winrate import _popular_decks
from .reply_format import BEIJING, section, title
from .statistics_card_names import index
from .statistics_side_recent import query

CACHE_FORMAT = 4
EMPTY = '【换备】最近没有可用的换边局'
SERIES_PREFIXES = ('欢聚友伴·',)
SEATS = (('first', '先攻'), ('second', '后攻'))
DIRECTIONS = (('added', '换入'), ('removed', '换出'))


def opponent_labels(db, replay_root, now):
    return [item['deck_type'] for item in _popular_decks(db, replay_root, now)[:5]]


def collect(db, replay_root, now, player, *, labels=None):
    if labels is None:
        labels = opponent_labels(db, replay_root, now)
    return query(db, replay_root, now, player, latest_side_only=True, fixed_labels=labels)


def card_labels(data_dir):
    names = index(data_dir)
    aliases = {'灰': '灰流丽', '泡影': '无限泡影', 'g': '增殖的G'}
    path = Path(data_dir) / 'card_aliases.json'
    try:
        custom = json.loads(path.read_text(encoding='utf-8-sig'))
        if isinstance(custom, dict):
            aliases.update(custom)
    except (OSError, ValueError):
        pass
    short_names = {}
    for alias, full in aliases.items():
        if isinstance(full, str) and len(alias) < len(full):
            if full not in short_names or len(alias) < len(short_names[full]):
                short_names[full] = alias

    def label(code):
        name = card_name(names[str(code)]) if str(code) in names else f'#{code}'
        if name in short_names:
            return short_names[name]
        for prefix in SERIES_PREFIXES:
            if name.startswith(prefix):
                return name.removeprefix(prefix)
        return name

    return label


def _copies(bucket, direction):
    return {(card['partition'], card['code']): card['max_copies']
            for card in bucket.get(direction, ())}


def _common(buckets, direction, played):
    counts = Counter()
    quantities = {}
    for bucket in buckets:
        for key, copies in _copies(bucket, direction).items():
            counts[key] += 1
            quantities.setdefault(key, Counter())[copies] += 1
    return {key: min(quantities[key], key=lambda copies: (-quantities[key][copies], copies))
            for key, count in sorted(counts.items()) if 2 * count >= played}


def _cards(items, label):
    return [label(code) + (f'×{copies}' if copies > 1 else '')
            for (_, code), copies in sorted(items.items())]


def _card_lines(heading, cards):
    rows = [' '.join(cards[index:index + 3]) for index in range(0, len(cards), 3)]
    return [f'{heading} {rows[0]}', *[f'  {row}' for row in rows[1:]]] if rows else []


def _difference(bucket, common, label, seat_name):
    lines = []
    words = {'added': ('多带', '少带'), 'removed': ('多拆', '少拆')}

    def prefix():
        return '     ' if lines else seat_name + ' '
    for direction, _ in DIRECTIONS:
        actual = _copies(bucket, direction)
        standard = common[direction]
        delta = {key: actual.get(key, 0) - standard.get(key, 0)
                 for key in actual.keys() | standard.keys()}
        more = _cards({key: count for key, count in delta.items() if count > 0}, label)
        less = _cards({key: -count for key, count in delta.items() if count < 0}, label)
        more_label, less_label = words[direction]
        if more and less and len(more) + len(less) <= 3:
            lines.append(f"{prefix()}{more_label} {' '.join(more)} · {less_label} {' '.join(less)}")
        else:
            lines.extend(_card_lines(prefix() + more_label, more))
            lines.extend(_card_lines(prefix() + less_label, less))
    return lines or [f'{seat_name} 同通用']


def messages(plan, label):
    opponents = plan['opponents']
    if not any(opponent[seat].get('evidence') for opponent in opponents for seat, _ in SEATS):
        return [EMPTY]

    deck = plan.get('deck') or '卡组待识别'
    headline = title(plan['player'], '换备')
    blocks = [[headline, f'{deck} · 对前百饼图前5卡组 · 各取最近一局']]
    standards = {}
    played = sum(bool(opponent['matches']) for opponent in opponents)
    for seat, seat_name in SEATS:
        buckets = [opponent[seat] for opponent in opponents if opponent[seat].get('evidence')]
        common = {direction: _common(buckets, direction, played) for direction, _ in DIRECTIONS}
        standards[seat] = common
        lines = [section(seat_name + '通用')]
        if buckets:
            for direction, heading in DIRECTIONS:
                lines.extend(_card_lines(heading, _cards(common[direction], label) or ['—']))
        else:
            lines.append('暂无')
        blocks.append(lines)

    for opponent in opponents:
        heading = section(opponent['deck'])
        if not opponent['matches']:
            blocks.append([heading + '暂无对局'])
            continue
        dates = {}
        lines = []
        for seat, seat_name in SEATS:
            bucket = opponent[seat]
            evidence = bucket.get('evidence')
            if evidence:
                dates[seat_name] = datetime.fromtimestamp(evidence['recorded_at'], BEIJING).strftime('%m-%d')
                lines.extend(_difference(bucket, standards[seat], label, seat_name))
            else:
                lines.append(f'{seat_name} 暂无')
        days = set(dates.values())
        date_text = next(iter(days)) if len(days) == 1 else ' · '.join(
            f'{seat_name} {day}' for seat_name, day in dates.items())
        blocks.append([heading + date_text, *lines])

    lines = []
    boundaries = []
    for block in blocks:
        lines.extend(block)
        boundaries.append(len(lines))
    pages = []
    start = 0
    while start < len(lines):
        header = [] if start == 0 else [headline + '（续）']
        limit = min(start + 15 - len(header), len(lines))
        remaining_pages = (len(lines) - limit + 13) // 14
        minimum = len(lines) - 14 * remaining_pages
        end = max((boundary for boundary in boundaries if minimum <= boundary <= limit),
                  default=limit)
        pages.append('\n'.join([*header, *lines[start:end]]))
        start = end
    return pages
