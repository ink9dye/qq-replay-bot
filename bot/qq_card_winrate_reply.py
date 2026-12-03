"""QQ 单卡胜率的文本及合并转发排版。"""
from .card_winrate import SCHEMA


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
        pages = [message(payload), message(payload, opening=True)]
    else:
        pages = [_summary_page(payload, False), _decks_page(payload, False),
                 _summary_page(payload, True), _decks_page(payload, True)]
    if footer:
        pages[0] += '\n' + footer
    return pages
