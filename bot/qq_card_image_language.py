"""Language-aware picture selection for the QQ 查卡 command."""
from __future__ import annotations

import time
from pathlib import Path
from concurrent.futures import TimeoutError
from urllib.error import HTTPError

from . import card_image_cache as cache

BASE_URL = 'https://cdn.233.momobako.com/ygoimg'
WAIT_SECONDS = 25


def _cached(path):
    try:
        if 0 < path.stat().st_size <= cache.MAX_BYTES:
            blob = path.read_bytes()
            return blob if cache._valid_image(blob) else None
    except OSError:
        pass
    return None


def _fetch(lang, image_id, deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return None, False
    try:
        blob = cache._download(f'{BASE_URL}/{lang}/{image_id}.webp', timeout=min(8, remaining))
        return (blob, False) if cache._valid_image(blob) else (None, False)
    except HTTPError as exc:
        return None, exc.code in (404, 410)
    except OSError:
        return None, False


def _choose(data_dir, card_id, sc_path, jp_path, jp_verified_path, simplified_released, purpose):
    deadline = time.monotonic() + WAIT_SECONDS
    ids = dict.fromkeys((card_id, cache.image_id_cached(data_dir, card_id) or card_id))
    japanese = _cached(jp_path)
    unconfirmed_chinese = None
    checked_chinese = True
    for image_id in ids:
        sc, sc_missing = _fetch('sc', image_id, deadline) if simplified_released else (None, True)
        jp, jp_missing = _fetch('jp', image_id, deadline)
        if sc is not None:
            if jp_missing or (jp is not None and sc != jp):
                cache._save_blob(sc_path, sc)
                return sc, 'sc'
            if jp is None:
                unconfirmed_chinese = sc
        if simplified_released and not sc_missing and (sc is None or jp is None):
            checked_chinese = False
        if jp is not None and japanese is None:
            japanese = jp
        if japanese is not None and not simplified_released:
            break
    if unconfirmed_chinese is not None and japanese is None:
        return unconfirmed_chinese, 'sc'
    if japanese is not None:
        cache._save_blob(jp_path, japanese)
        if simplified_released:
            if checked_chinese:
                cache._save_blob(jp_verified_path, japanese)
            else:
                cache.mark_cooling(data_dir, card_id, purpose, 'source_unavailable', 'qq-card')
        return japanese, 'jp'
    cache.mark_cooling(data_dir, card_id, purpose, 'no_source', 'qq-card')
    return None, None


def resolve(data_dir, card_id, *, simplified_released):
    card_id = int(card_id)
    directory = Path(data_dir) / 'cache' / 'qq-card-language'
    sc_path, jp_path, jp_verified_path = (
        directory / lang / f'{card_id}.webp' for lang in ('sc', 'jp', 'jp-after-sc'))
    if simplified_released:
        chinese = _cached(sc_path)
        if chinese is not None:
            return chinese, 'sc'
        japanese = _cached(jp_verified_path)
        if japanese is not None:
            return japanese, 'jp'
    japanese = _cached(jp_path)
    purpose = 'qq-localized-sc' if simplified_released else 'qq-localized-jp'
    if (japanese is not None and not simplified_released) or cache.cooling(data_dir, card_id, purpose):
        return (japanese, 'jp') if japanese is not None else (None, None)

    key = (cache._key(data_dir), card_id, 'qq-localized')
    with cache._lock:
        pending = cache._pending.get(key)
        if pending is None:
            pending = cache._pool.submit(_choose, data_dir, card_id, sc_path, jp_path, jp_verified_path, simplified_released, purpose)
            cache._pending[key] = pending

            def release(_finished):
                with cache._lock:
                    cache._pending.pop(key, None)

            pending.add_done_callback(release)
    try:
        return pending.result(timeout=WAIT_SECONDS)
    except TimeoutError:
        return (japanese, 'jp') if japanese is not None else (None, None)

