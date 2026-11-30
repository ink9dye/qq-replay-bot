"""QQ copies of the precomputed front-100 pie and full deck detail images."""
from __future__ import annotations

import hashlib
import io
import json
import os
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw

from . import statistics_pie_image
from .top100_pie import _font, _pct_text, _render_single_payload, _rgb

CACHE_VERSION = 3
MAX_AGE = 3 * 3600
MAX_STALE_AGE = 24 * 3600
WIDTH = 1600
MARGIN = 44
GAP = 32
COLUMN_WIDTH = (WIDTH - 2 * MARGIN - GAP) // 2


def caption(single):
    items = sorted(single.get('slices') or [],
                   key=lambda row: (-float(row['players']), row['name']))
    other = single.get('other') or {}
    if other.get('players'):
        items.append(other)
    return '前100：' + ' · '.join(f"{row['name']} {_pct_text(row['players'])}" for row in items)


def _detail_blocks(record):
    single = record['single']
    pie = record.get('pie') or {}
    outer = pie.get('outer') or []
    slices = sorted(single.get('slices') or [],
                    key=lambda row: (-float(row['players']), row['name']))
    categories = {row['name'] for row in slices if row.get('kind') == 'category'}
    represented = set()
    blocks = []
    for item in slices:
        name = item['name']
        category = item.get('kind') == 'category'
        rows = []
        for deck in outer:
            extras = deck.get('extras') or []
            primary = deck.get('primary')
            if category:
                if name != primary and name not in extras:
                    continue
            elif name != deck['name']:
                continue
            represented.add(deck['name'])
            partners = dict.fromkeys(partner for partner in (primary, *extras)
                                     if partner != name and partner in categories)
            rows.append((deck['name'], deck['players'], tuple(partners)))
        if not rows and not category:
            represented.add(name)
            rows.append((name, item['players'], ()))
        people = sum(row[1] for row in rows) if category and rows else item['players']
        blocks.append((name, people, item.get('color') or '#7A8B99', rows))
    other = single.get('other') or {}
    leftovers = [(row['name'], row['players'], ()) for row in other.get('parts') or []]
    included = represented | {row[0] for row in leftovers}
    # If the display data omits a grouping label, keep that exact deck visible.
    extra = [(row['name'], row['players'], ()) for row in outer if row['name'] not in included]
    if leftovers or extra:
        people = float(other.get('players') or sum(row[1] for row in leftovers)) + sum(row[1] for row in extra)
        blocks.append((other.get('name') or '其他', people, other.get('color') or '#7A8B99', leftovers + extra))
    return blocks


def _wrap(draw, text, font, width):
    lines = ['']
    for char in text:
        if lines[-1] and draw.textlength(lines[-1] + char, font=font) > width:
            lines.append('')
        lines[-1] += char
    return lines


def _layout(blocks, draw, font, badge_font):
    layouts = []
    name_width = COLUMN_WIDTH - 113
    for heading, people, color, entries in blocks:
        rows = []
        for name, players, tags in entries:
            names = _wrap(draw, name, font, name_width)
            badges = ['∩' + tag for tag in tags]
            # Badge rows have the same available width as deck names.
            badges = [[chip for chip in _wrap(draw, badge, badge_font, name_width - 16)]
                      for badge in badges]
            rows.append((names, players, badges))
        height = 66 + sum(36 * len(names) + 34 * sum(map(len, badges)) + 10
                          for names, _, badges in rows) + 16
        overlap_people = sum(players for _, players, tags in entries if tags)
        layouts.append((heading, people, overlap_people, color, rows, height))
    return layouts


def _columns(blocks):
    if len(blocks) < 2:
        return blocks, []
    total = sum(block[-1] for block in blocks)
    height = 0
    scores = []
    for index, block in enumerate(blocks[:-1], 1):
        height += block[-1]
        scores.append((max(height, total - height), index))
    _, cut = min(scores)
    return blocks[:cut], blocks[cut:]


def _pages(blocks):
    remaining = list(blocks)
    while remaining:
        limit = len(remaining)
        while limit > 1:
            cols = _columns(remaining[:limit])
            if max(sum(block[-1] for block in col) for col in cols) <= WIDTH * 3 - 150:
                break
            limit -= 1
        yield _columns(remaining[:limit])
        remaining = remaining[limit:]


def _draw_column(draw, x, y, blocks, font, heading_font, badge_font):
    for name, people, overlap_people, color, rows, _ in blocks:
        draw.rounded_rectangle((x, y, x + COLUMN_WIDTH, y + 54), radius=9, fill='#eaf1eb')
        draw.ellipse((x + 16, y + 21, x + 27, y + 32), fill=_rgb(color))
        draw.text((x + 40, y + 11), name, font=heading_font, fill='#173529')
        count = f'{_pct_text(people)} 人'
        if overlap_people:
            count += f'（含交集 {_pct_text(overlap_people)}）'
        draw.text((x + COLUMN_WIDTH - 16, y + 12), count,
                  font=heading_font, fill='#173529', anchor='rt')
        y += 66
        for names, players, badges in rows:
            draw.text((x + COLUMN_WIDTH - 17, y + 1), _pct_text(players),
                      font=font, fill='#284a3a', anchor='rt')
            for name_line in names:
                draw.text((x + 15, y), name_line, font=font, fill='#22322b')
                y += 36
            for badge in badges:
                for chip in badge:
                    width = int(draw.textlength(chip, font=badge_font)) + 16
                    draw.rounded_rectangle((x + 15, y + 2, x + 15 + width, y + 30),
                                           radius=6, fill='#dce8f2')
                    draw.text((x + 23, y + 4), chip, font=badge_font, fill='#284e67')
                    y += 34
            y += 10
        y += 16


def detail_images(record):
    font, heading_font, badge_font = _font(30), _font(32, bold=True), _font(24)
    measure = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    blocks = _layout(_detail_blocks(record), measure, font, badge_font)
    pages = list(_pages(blocks))
    has_overlap = any(block[2] for block in blocks)
    for index, cols in enumerate(pages, 1):
        bottom = max(sum(block[-1] for block in col) for col in cols)
        footer_height = 36 if has_overlap else 0
        image = Image.new('RGB', (WIDTH, 145 + bottom + footer_height), '#ffffff')
        draw = ImageDraw.Draw(image)
        heading = '前100卡组明细' + (f'（{index}/{len(pages)}）' if len(pages) > 1 else '')
        draw.text((MARGIN, 31), heading, font=_font(40, bold=True), fill='#173529')
        for column, rows in enumerate(cols):
            _draw_column(draw, MARGIN + column * (COLUMN_WIDTH + GAP), 102,
                         rows, font, heading_font, badge_font)
        if has_overlap:
            draw.text((MARGIN, 113 + bottom), '注：带 ∩ 的卡组同时计入两个大类，各大类人数之和大于 100',
                      font=_font(24), fill='#65776b')
        yield image


def _cache_path(database):
    return Path(database).parent / 'cache' / 'deck-pie' / 'qq-parts.zip'


def _cache_key(record):
    raw = json.dumps([CACHE_VERSION, statistics_pie_image._key(record), record.get('pie'), record.get('generated_at')],
                     ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def _read(database, now, *, key=None, max_age=MAX_AGE, annotate=False):
    try:
        path = _cache_path(database)
        with path.open('rb') as source, zipfile.ZipFile(source) as archive:
            age = now - os.fstat(source.fileno()).st_mtime
            if not 0 <= age <= max_age:
                return None
            manifest = json.loads(archive.read('manifest.json'))
            if manifest.get('version') != CACHE_VERSION:
                return None
            if key is not None and manifest.get('key') != key:
                return None
            count = manifest['details']
            if not isinstance(count, int) or count < 1:
                return None
            names = ['pie.jpg', *[f'detail-{index}.jpg' for index in range(1, count + 1)]]
            text = manifest['caption']
            if annotate:
                stamp = manifest.get('data_at', manifest['built_at'])
                label = '数据时间' if 'data_at' in manifest else '成品保存时间'
                text += '\n' + label + '：' + datetime.fromtimestamp(float(stamp)).strftime('%m-%d %H:%M')
                if age > MAX_AGE:
                    text += '（上次结果，后台等待刷新）'
            return text, [archive.read(name) for name in names]
    except (OSError, TypeError, ValueError, OverflowError, KeyError, zipfile.BadZipFile):
        return None


def load(database, now):
    return _read(database, float(now), max_age=MAX_STALE_AGE, annotate=True)


def _jpeg(image, *, quality):
    output = io.BytesIO()
    image.save(output, format='JPEG', quality=quality, optimize=True, progressive=True)
    return output.getvalue()


def refresh(database, record, now):
    key = _cache_key(record)
    path = _cache_path(database)
    if _read(database, now, key=key) is not None:
        os.utime(path, (now, now))
        return
    pie, _ = _render_single_payload(record, qq=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.qq-parts-', delete=False) as handle:
        temporary = Path(handle.name)
    try:
        with zipfile.ZipFile(temporary, 'w') as archive:
            with Image.open(io.BytesIO(pie)) as image:
                archive.writestr('pie.jpg', _jpeg(image, quality=87))
            details = 0
            for details, image in enumerate(detail_images(record), 1):
                archive.writestr(f'detail-{details}.jpg', _jpeg(image, quality=90))
            if not details:
                raise ValueError('No QQ pie detail images generated')
            archive.writestr('manifest.json', json.dumps(dict(
                version=CACHE_VERSION, key=key, built_at=now, data_at=record.get('generated_at', now), details=details,
                caption=caption(record['single'])), ensure_ascii=False))
        os.utime(temporary, (now, now))
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


