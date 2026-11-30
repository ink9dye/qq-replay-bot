#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每日检查百鸽卡库/发布日期，变化才落盘到本地。

- cards.zip.md5 不变：跳过 2.5 MB 卡库下载；
- 变化时下载 cards.zip（内含 cards.json），校验后原子替换 data/cache/cards.json；
- releaseDates.json（约 3 MB，各语种首发日期/卡包）每日校验后原子替换；
- 任何下载/解析失败保留旧文件，退出非零供 timer 记录。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'data' / 'cache'
CARDS_FILE = CACHE / 'cards.json'
CARDS_MD5 = CACHE / 'cards.md5'
CARDS_PREVIOUS = CACHE / 'cards.previous.json'
RELEASE_FILE = CACHE / 'card-release-dates.json'
RELEASE_PREVIOUS = CACHE / 'card-release-dates.previous.json'
UA = {'User-Agent': 'qq-replay-bot/card-library-refresh'}
MD5_URL = 'https://ygocdb.com/api/v0/cards.zip.md5'
ZIP_URL = 'https://ygocdb.com/api/v0/cards.zip'
RELEASE_URL = 'https://ygocdb.com/api/v0/releaseDates.json'
LIMITS_URL = 'https://ygocdb.com/api/v0/limits.json?show=all'
ZIP_MAX = 8 * 1024 * 1024
CARDS_MAX = 24 * 1024 * 1024
RELEASE_MAX = 8 * 1024 * 1024


def emit(event, **fields):
    print(json.dumps(dict(event=event, at=round(time.time(), 3), **fields),
                     ensure_ascii=False), flush=True)


def _get(url, limit, timeout=60):
    request = Request(url, headers=UA)
    with urlopen(request, timeout=timeout) as response:
        body = response.read(limit + 1)
    if len(body) > limit:
        raise ValueError('response_too_large')
    return body


def remote_md5():
    body = _get(MD5_URL, 1024, timeout=20).decode('ascii', 'ignore')
    match = re.search(r'[0-9a-fA-F]{32}', body)
    if not match:
        raise ValueError('invalid_md5')
    return match.group(0).lower()


def local_md5():
    try:
        return CARDS_MD5.read_text(encoding='ascii').strip().lower()
    except OSError:
        return ''


def validate_cards(cards):
    if not isinstance(cards, dict) or len(cards) < 10000:
        raise ValueError('cards_not_dict_or_too_small')
    valid = 0
    for key, entry in cards.items():
        if not isinstance(entry, dict):
            continue
        code = entry.get('id')
        if type(code) is int and 0 < code <= 4294967295:
            valid += 1
        elif str(code).isdigit() and 0 < int(code) <= 4294967295:
            valid += 1
    if valid < len(cards) * 0.9:
        raise ValueError('too_many_invalid_cards')
    return len(cards)


def validate_releases(rows):
    if not isinstance(rows, list) or len(rows) < 10000:
        raise ValueError('releases_not_list_or_too_small')
    valid = 0
    for row in rows:
        if not isinstance(row, dict):
            continue
        if not str(row.get('id', '')).isdigit():
            continue
        release = row.get('release')
        if isinstance(release, dict) and any(
                isinstance(item, dict) and item.get('date') for item in release.values()):
            valid += 1
    if valid < len(rows) * 0.8:
        raise ValueError('too_many_invalid_releases')
    return len(rows)


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + '.', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
        os.chmod(path, 0o644)
    finally:
        try:
            os.unlink(name)
        except OSError:
            pass


def copy_previous(path, previous):
    if path.is_file():
        atomic_write(previous, path.read_bytes())


def refresh_cards(force=False, dry_run=False):
    want = remote_md5()
    have = local_md5()
    if not force and want and want == have and CARDS_FILE.is_file():
        emit('cards_unchanged', md5=want, bytes=CARDS_FILE.stat().st_size)
        return 0
    body = _get(ZIP_URL, ZIP_MAX)
    with zipfile.ZipFile(__import__('io').BytesIO(body)) as archive:
        try:
            raw = archive.read('cards.json')
        except KeyError as exc:
            raise ValueError('cards_json_missing') from exc
    if len(raw) > CARDS_MAX:
        raise ValueError('cards_json_too_large')
    # cards.zip.md5 是压缩包内 cards.json 的摘要，不是 zip 本身的摘要。
    actual = hashlib.md5(raw).hexdigest()
    if actual != want:
        raise ValueError('cards_md5_mismatch')
    cards = json.loads(raw.decode('utf-8-sig'))
    count = validate_cards(cards)
    if dry_run:
        target = Path('/tmp/cards-refresh-preview.json')
        atomic_write(target, raw)
        emit('cards_preview', count=count, bytes=len(raw), md5=actual, target=str(target))
        return 0
    copy_previous(CARDS_FILE, CARDS_PREVIOUS)
    atomic_write(CARDS_FILE, raw)
    atomic_write(CARDS_MD5, (actual + '\n').encode('ascii'))
    emit('cards_updated', count=count, bytes=len(raw), md5=actual)
    return 0


def refresh_releases(dry_run=False):
    body = _get(RELEASE_URL, RELEASE_MAX)
    rows = json.loads(body.decode('utf-8-sig'))
    count = validate_releases(rows)
    if dry_run:
        target = Path('/tmp/card-release-dates-preview.json')
        atomic_write(target, body)
        emit('releases_preview', count=count, bytes=len(body), target=str(target))
        return 0
    copy_previous(RELEASE_FILE, RELEASE_PREVIOUS)
    atomic_write(RELEASE_FILE, body)
    emit('releases_updated', count=count, bytes=len(body))
    return 0


def refresh_limits(dry_run=False):
    sys.path.insert(0, str(ROOT))
    from bot.card_extras import validate_limits, save_limits_snapshot

    body = _get(LIMITS_URL, 8 * 1024 * 1024, timeout=20)
    data = validate_limits(json.loads(body.decode('utf-8-sig')))
    if dry_run:
        emit('limits_preview', bytes=len(body), effective_date=data['ja']['date'])
        return 0
    save_limits_snapshot(ROOT / 'data', data)
    emit('limits_updated', bytes=len(body), effective_date=data['ja']['date'])
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cards-only', action='store_true')
    parser.add_argument('--releases-only', action='store_true')
    parser.add_argument('--limits-only', action='store_true')
    parser.add_argument('--force', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    do_cards = not (args.releases_only or args.limits_only)
    do_releases = not (args.cards_only or args.limits_only)
    do_limits = not (args.cards_only or args.releases_only)
    started = time.monotonic()
    failed = False
    # Independent sources must not prevent each other's daily refresh.
    for enabled, name, refresh in (
            (do_cards, 'cards', lambda: refresh_cards(force=args.force, dry_run=args.dry_run)),
            (do_releases, 'releases', lambda: refresh_releases(dry_run=args.dry_run)),
            (do_limits, 'limits', lambda: refresh_limits(dry_run=args.dry_run))):
        if enabled:
            try:
                refresh()
            except Exception as exc:
                failed = True
                emit('refresh_failed', resource=name, error=type(exc).__name__,
                     detail=str(exc)[:120], seconds=round(time.monotonic() - started, 2))
    emit('refresh_done', seconds=round(time.monotonic() - started, 2))
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
