#!/usr/bin/env python3
"""Bulk-download card images from the MyCard super-pre CDN.

Reuses bot.statistics_local_cards image-code rules and REMOTE template, so the
files land exactly where the portal expects them.
"""
import json
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0, '/opt/ygobot')

from bot.statistics_local_cards import REMOTE, _image_codes  # noqa: E402

DATA = Path('/opt/ygobot/data')
ROOT = Path('/opt/ygobot/ygopro')
PICS = ROOT / 'pics'
WORKERS = 8


def collect_codes():
    db = sqlite3.connect(str(DATA / 'bot.sqlite3'))
    codes = set()
    for table in ('stat_build_cards', 'stat_card_facts', 'stat_cards'):
        try:
            for (value,) in db.execute(f'SELECT DISTINCT code FROM {table}'):
                text = str(value).strip().strip('<>').strip()
                if text.isdigit():
                    number = int(text)
                    if 0 < number <= 4294967295:
                        codes.add(number)
        except sqlite3.Error:
            continue
    db.close()
    return codes


def fetch(code):
    for candidate in _image_codes(code):
        for suffix in ('.jpg', '.png', '.webp'):
            if (PICS / (str(candidate) + suffix)).is_file():
                return 0
    for candidate in _image_codes(code):
        try:
            request = Request(REMOTE % candidate, headers={'User-Agent': 'Mozilla/5.0'})
            with urlopen(request, timeout=20) as response:
                blob = response.read(8 * 1024 * 1024 + 1)
        except OSError:
            continue
        if blob and len(blob) <= 8 * 1024 * 1024:
            temporary = PICS / (str(candidate) + '.jpg.tmp')
            temporary.write_bytes(blob)
            temporary.replace(PICS / (str(candidate) + '.jpg'))
            return 1
    return 0


def main():
    PICS.mkdir(parents=True, exist_ok=True)
    library = DATA / 'card-library.json'
    if not library.is_file():
        library.write_text(json.dumps({'ygopro_root': str(ROOT)}, ensure_ascii=False), encoding='utf-8')
        print('wrote', library, flush=True)
    codes = collect_codes()
    print('codes:', len(codes), flush=True)
    done = 0
    added = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for result in pool.map(fetch, sorted(codes)):
            done += 1
            added += result
            if done % 200 == 0:
                print(f'progress {done}/{len(codes)} new={added}', flush=True)
    print('finished, new images:', added, flush=True)


if __name__ == '__main__':
    main()
