# -*- coding: utf-8 -*-
"""QQ 构筑/胜率/换备的中间数据：按玩家落盘，读取端命中就用，缺失回实时。

历史/当月历史仍走萌卡 API，不在这里缓存。构筑缓存带构筑图与可分享录像 id；
分享链接仍按请求用户实时生成，不落盘。
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path

VERSION = 1
BUILD_MAX_AGE = 3600.0
SECTION_MAX_AGE = {'winrate': 24 * 3600.0, 'side': 24 * 3600.0}


def _dir(data_dir):
    return Path(data_dir) / 'cache' / 'qq-profiles'


def _key(player):
    return hashlib.sha1(str(player).encode('utf-8')).hexdigest()


def _build_json(data_dir, player):
    return _dir(data_dir) / (_key(player) + '.build.json.gz')


def _build_png(data_dir, player):
    return _dir(data_dir) / (_key(player) + '.build.png')


def _section_json(data_dir, player, section):
    return _dir(data_dir) / ('%s.%s.json.gz' % (_key(player), section))


def _atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name('%s.%d.%d.tmp' % (path.name, os.getpid(), time.time_ns()))
    try:
        with open(tmp, 'wb') as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        try:
            tmp.unlink()
        except OSError:
            pass


def _read_json(path):
    try:
        with gzip.open(path, 'rt', encoding='utf-8') as handle:
            return json.load(handle)
    except (OSError, ValueError, EOFError):
        return None


def _write_json(path, payload):
    _atomic(path, gzip.compress(
        json.dumps(payload, ensure_ascii=False, separators=(',', ':')).encode('utf-8'), 6))


def load_build(data_dir, player, now, max_age=BUILD_MAX_AGE):
    item = _read_json(_build_json(data_dir, player))
    if not isinstance(item, dict) or item.get('version') != VERSION:
        return None
    built = item.get('built_at')
    if not isinstance(built, (int, float)) or not 0 <= float(now) - float(built) <= max_age:
        return None
    try:
        item['image'] = _build_png(data_dir, player).read_bytes()
    except OSError:
        return None
    return item


def save_build(data_dir, player, payload, image):
    if not image:
        return False
    _atomic(_build_png(data_dir, player), image)
    item = dict(payload, version=VERSION, player=str(player))
    _write_json(_build_json(data_dir, player), item)
    return True


def load_section(data_dir, player, section, now, max_age=None):
    limit = max_age if max_age is not None else SECTION_MAX_AGE.get(section, 86400.0)
    item = _read_json(_section_json(data_dir, player, section))
    if not isinstance(item, dict) or item.get('version') != VERSION:
        return None
    built = item.get('built_at')
    if not isinstance(built, (int, float)) or not 0 <= float(now) - float(built) <= limit:
        return None
    return item


def save_section(data_dir, player, section, payload, now):
    item = dict(payload, version=VERSION, player=str(player), built_at=float(now))
    _write_json(_section_json(data_dir, player, section), item)
    return True


def load_roster_index(data_dir, now, max_age=1800.0):
    """读 web 的 roster.json（每 10 分钟），给“前百构筑 关键词”做玩家/卡组索引。"""
    path = Path(data_dir) / 'cache' / 'roster.json'
    try:
        item = json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return None
    body = item.get('body') if isinstance(item, dict) else None
    if isinstance(body, str):
        try:
            body = json.loads(body)
        except ValueError:
            return None
    if not isinstance(body, dict):
        return None
    generated = body.get('generated_at') or (item.get('saved') if isinstance(item, dict) else None)
    if not isinstance(generated, (int, float)) or not 0 <= float(now) - float(generated) <= max_age:
        return None
    people = body.get('people')
    if not isinstance(people, list) or len(people) < 100:
        return None
    result = []
    for person in people:
        if not isinstance(person, dict):
            continue
        try:
            rank = int(person.get('rank'))
        except (TypeError, ValueError):
            continue
        if not 1 <= rank <= 100:
            continue
        result.append(dict(player=str(person.get('player') or '').strip(), rank=rank,
                           deck_type=str(person.get('deck_type') or '未识别')))
    return [person for person in result if person['player']]


def latest_record(database, player):
    try:
        with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                     uri=True, timeout=5)) as db:
            row = db.execute(
                'SELECT MAX(recorded_at) FROM replays WHERE focus_player=?',
                (str(player),)).fetchone()
        return float(row[0]) if row and row[0] is not None else 0.0
    except (OSError, sqlite3.Error, TypeError, ValueError):
        return 0.0


def _trim_build(result):
    return {'person': result.get('person'), 'cards': result.get('cards'),
            'inferred_side': result.get('inferred_side'), 'selected': result.get('selected')}


def trim_build(result):
    return _trim_build(result)


def compute_build(database, replay_root, data_dir, now, player):
    """只算构筑取数/图；分享链接和用户可见录像不在工具里生成。"""
    from retention_policy import RETENTION_SECONDS
    from . import deck_image
    from .deck_sort import load_card_data
    from .statistics_build_detail import query as build_query
    from .statistics_local_cards import thumb_picture, wait_for_thumbs
    replay_root = Path(replay_root)
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                 uri=True, timeout=10)) as db:
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        result = build_query(db, replay_root, float(now), str(player))
        if result is None:
            return None
        rows = [dict(row) for row in db.execute(
            'SELECT id, rel_path, recorded_at, saved_at FROM replays WHERE focus_player=? '
            'ORDER BY recorded_at, id',
            (str(player),))]
    deck_ids, latest = [], 0.0
    for row in rows:
        stamp = row.get('saved_at')
        stamp = row.get('recorded_at') if stamp is None else stamp
        latest = max(latest, float(row.get('recorded_at') or 0))
        try:
            target = (replay_root / str(row.get('rel_path') or '')).resolve()
        except (OSError, ValueError):
            continue
        if (target.is_relative_to(replay_root.resolve()) and target.is_file()
                and float(now) - RETENTION_SECONDS < float(stamp or 0) <= float(now)):
            deck_ids.append(int(row['id']))
    trimmed = _trim_build(result)
    cards = list(trimmed.get('cards') or []) + list((trimmed.get('inferred_side') or {}).get('cards') or [])
    image_codes = [int(card.get('code') or 0) for card in cards]
    wait_for_thumbs(data_dir, image_codes, timeout=4)

    def load(code):
        return thumb_picture(data_dir, code)

    try:
        image = deck_image.render_cached(
            trimmed, load, Path(data_dir) / 'cache' / 'qq-build-images',
            stats={}, card_data=load_card_data(data_dir, image_codes))
    except Exception:
        return None
    return dict(built_at=float(now), latest_recorded_at=latest, result=trimmed,
                deck_ids=deck_ids, image_codes=image_codes), image
