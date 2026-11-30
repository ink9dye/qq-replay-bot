#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把本地卡库的卡图全量补到 data/card-images（QQ/网页共用的本地缓存）。

- 可断点续跑：已有 local_full 直接跳过；
- 限速、限时、低优先级，磁盘/内存/PSI 不足自动停；
- 默认只补原图（缩略图由网页首次访问时派生），--thumbs 可一并生成；
- 失败/无图不阻塞，下一轮再试；不写业务库。
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

PAUSE_FILE = Path('/run/ygobot-batch-pause')
MIN_FREE_MB = 3000
MIN_AVAILABLE_MB = 220
PSI_MAX = 80.0


def available_mb():
    try:
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) / 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def free_mb(path):
    try:
        return shutil.disk_usage(str(path)).free / (1024 * 1024)
    except OSError:
        return None


def io_pressure():
    try:
        for line in Path('/proc/pressure/io').read_text().splitlines():
            if line.startswith('some'):
                return float(line.split('avg10=')[1].split()[0])
    except (OSError, ValueError, IndexError):
        return 0.0
    return 0.0


def guard(data_dir, force=False):
    if force:
        return None
    if PAUSE_FILE.exists():
        return 'batch_pause'
    free = free_mb(data_dir)
    if free is not None and free < MIN_FREE_MB:
        return 'disk_low %.0fMB' % free
    available = available_mb()
    if available is not None and available < MIN_AVAILABLE_MB:
        return 'memory_low %.0fMB' % available
    pressure = io_pressure()
    if pressure >= PSI_MAX:
        return 'io_pressure %.0f' % pressure
    return None


def card_codes(data_dir):
    from bot.statistics_card_names import index
    result = set()
    for key in index(Path(data_dir)):
        text = str(key).strip()
        if text.isdigit() and 0 < int(text) <= 0xFFFFFFFF:
            result.add(int(text))
    return sorted(result)


def emit(event, **fields):
    print(json.dumps(dict(event=event, at=round(time.time(), 3), **fields),
                     ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', default=str(ROOT / 'data'))
    parser.add_argument('--max-seconds', type=float, default=900.0)
    parser.add_argument('--rate', type=float, default=4.0, help='每秒最多处理的卡数')
    parser.add_argument('--limit', type=int, default=0, help='0 = 全部缺失')
    parser.add_argument('--thumbs', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    from bot import card_image_cache as cache

    codes = card_codes(data_dir)
    missing = [code for code in codes if cache.local_full(data_dir, code) is None]
    total_bytes = sum(cache.local_full(data_dir, code).stat().st_size
                      for code in codes if cache.local_full(data_dir, code) is not None)
    existing = len(codes) - len(missing)
    avg = (total_bytes / existing) if existing else 110 * 1024
    if args.limit:
        missing = missing[:args.limit]
    emit('prefetch_start', cards=len(codes), existing=existing, missing=len(missing),
         target=len(missing), avg_bytes=round(avg), estimated_mb=round(len(missing) * avg / 1048576, 1),
         free_mb=round(free_mb(data_dir) or 0), rate=args.rate)
    if args.dry_run:
        emit('prefetch_done', dry_run=True, done=0, failed=0, skipped=existing,
             seconds=0, reason='dry_run')
        return 0
    reason = guard(data_dir, args.force)
    if reason:
        emit('prefetch_skip', reason=reason)
        return 1

    started = time.monotonic()
    next_at = started
    done = failed = 0
    stop_reason = 'finished'
    for code in missing:
        if time.monotonic() - started >= args.max_seconds:
            stop_reason = 'max_seconds'
            break
        if done % 50 == 0:
            reason = guard(data_dir)
            if reason:
                stop_reason = reason
                break
        path = cache.ensure_full(data_dir, code, timeout=12)
        if path is not None:
            done += 1
            if args.thumbs and cache.local_thumb(data_dir, code) is None:
                cache.ensure_thumb(data_dir, code, timeout=8)
        else:
            failed += 1
        if (done + failed) % 50 == 0:
            emit('prefetch_progress', done=done, failed=failed, total=len(missing),
                 seconds=round(time.monotonic() - started, 1),
                 free_mb=round(free_mb(data_dir) or 0))
        next_at += 1.0 / max(0.5, args.rate)
        delay = next_at - time.monotonic()
        if delay > 0:
            time.sleep(delay)
    emit('prefetch_done', done=done, failed=failed, skipped=existing,
         target=len(missing), seconds=round(time.monotonic() - started, 1),
         reason=stop_reason, free_mb=round(free_mb(data_dir) or 0),
         available_mb=round(available_mb() or 0), psi=round(io_pressure(), 1))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
