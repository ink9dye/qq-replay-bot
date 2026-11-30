"""Incrementally mirror locale-specific BaiGe card images for the QQ SC cache."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bot import card_image_cache as cache
from tools.prefetch_card_images import guard

BASE = 'https://cdn.233.momobako.com/ygoimg'
INTERVAL = 5
BUDGET_SECONDS = 12 * 60
ENTRY = re.compile(r'([0-9]+)\.webp:([0-9]+),[0-9]+,([0-9a-f]{32})')
DATA = ROOT / 'data'
DIRECTORY = DATA / 'cache' / 'qq-card-language'


def atomic(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.' + path.name, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(body)
            handle.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def load(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def save(path, data):
    atomic(path, json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))


def entries(body):
    rows = {}
    for line in body.decode('utf-8').splitlines():
        hit = ENTRY.fullmatch(line)
        if hit:
            number, size, digest = hit.groups()
            rows[number] = (int(size), digest)
    return rows


def targets(sc, jp):
    return {code: (size, digest) for code, (size, digest) in sc.items()
            if 0 < size <= cache.MAX_BYTES and jp.get(code, (None, None))[1] != digest}


def metadata(lang, validators):
    path = DIRECTORY / f'{lang}.metadata'
    headers = dict(cache.UA)
    if path.is_file():
        tags = validators.get(lang, {})
        headers.update(tags)
    try:
        with cache._opener.open(Request(f'{BASE}/{lang}/metadata', headers=headers), timeout=10) as response:
            body = response.read(4 * 1024 * 1024 + 1)
            updated = {
                field: response.headers[header]
                for header, field in (('ETag', 'If-None-Match'), ('Last-Modified', 'If-Modified-Since'))
                if response.headers.get(header)
            }
    except HTTPError as exc:
        if exc.code != 304:
            raise
        body = path.read_bytes()
    else:
        if len(body) > 4 * 1024 * 1024 or len(entries(body)) < 1000:
            raise ValueError('invalid CDN metadata')
        atomic(path, body)
        validators[lang] = updated
    return entries(body)


def main():
    state_path = DIRECTORY / 'sync.json'
    state = load(state_path)
    done = state.setdefault('completed', {})
    errors = state.setdefault('retry', {})
    validators = state.setdefault('validators', {})
    downloaded = 0
    pending = None
    reason = guard(DATA)
    if reason:
        print(f'skip {reason}', flush=True)
        return 0
    if time.time() < state.get('resume_after', 0):
        print('skip CDN cooldown', flush=True)
        return 0

    until = time.monotonic() + BUDGET_SECONDS
    try:
        sc, jp = metadata('sc', validators), metadata('jp', validators)
        desired = targets(sc, jp)
        if not desired:
            raise ValueError('empty SC source list')
        pending = [(code, size, digest) for code, (size, digest) in desired.items()
                   if done.get(code) != digest]
        print(f'start total={len(desired)} pending={len(pending)} interval={INTERVAL}s', flush=True)
        next_request = time.monotonic()
        for code, size, digest in pending:
            if time.monotonic() >= until:
                break
            reason = guard(DATA)
            if reason:
                print(f'pause {reason}', flush=True)
                break
            if errors.get(code, [None, 0])[0] == digest and errors[code][1] > time.time():
                continue
            path = DIRECTORY / 'sc' / f'{code}.webp'
            if path.is_file() and path.stat().st_size == size and hashlib.md5(path.read_bytes()).hexdigest() == digest:
                done[code] = digest
                continue
            time.sleep(max(0, next_request - time.monotonic()))
            if time.monotonic() >= until:
                break
            next_request = time.monotonic() + INTERVAL
            try:
                blob = cache._download(f'{BASE}/sc/{code}.webp', timeout=8)
            except HTTPError as exc:
                if exc.code not in (404, 410):
                    raise
                errors[code] = [digest, time.time() + 3600]
                continue
            if len(blob) != size or hashlib.md5(blob).hexdigest() != digest or not cache._valid_image(blob):
                errors[code] = [digest, time.time() + 3600]
                continue
            atomic(path, blob)
            done[code] = digest
            errors.pop(code, None)
            downloaded += 1
            if downloaded == 1 or downloaded % 25 == 0:
                save(state_path, state)
                print(f'progress downloaded={downloaded} completed={len(done)}', flush=True)
    except HTTPError as exc:
        wait = exc.headers.get('Retry-After', '') if exc.headers else ''
        state['resume_after'] = time.time() + max(900, int(wait) if wait.isdecimal() else 0)
        print(f'pause CDN HTTP {exc.code}', flush=True)
    except (OSError, ValueError) as exc:
        print(f'pause {type(exc).__name__}', flush=True)
    finally:
        save(state_path, state)
    print(f'finished downloaded={downloaded} completed={len(done)}', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

