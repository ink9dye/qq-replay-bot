#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""query-card 复用改造的离线对齐验证（同一库副本上对比，不改业务库）。

对比项：
  1. usage：快照底座（inputs_for → collect load_inputs） vs 实时 collect；
  2. flow：同样两条路径的 collect_flow；
  3. winrate：limit=20 档案切片到 L（模拟 portal._winrate_from_profile）
     vs 实时 collect(limit=L)，L ∈ 1..20。

流程：sqlite backup API 把业务库复制到临时目录（replays 软链真实目录），
在副本上重建快照后逐项对比。自带资源守卫（内存/PSI/load），适合生产机
低峰期小样本验证；不改业务库、不写生产 cache、不动线上服务。
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

PAUSE_FILE = Path('/run/ygobot-batch-pause')
AVAILABLE_MIN_MB = 220
PSI_MAX = 85.0
LOAD_MAX = 5.0


def available_mb():
    try:
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) / 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def io_pressure():
    try:
        for line in Path('/proc/pressure/io').read_text().splitlines():
            if line.startswith('some'):
                return float(line.split('avg10=')[1].split()[0])
    except (OSError, ValueError, IndexError):
        return 0.0
    return 0.0


def load_average():
    try:
        return os.getloadavg()[0]
    except (AttributeError, OSError):
        return None


def guard():
    if PAUSE_FILE.exists():
        return 'batch_pause'
    free = available_mb()
    if free is not None and free < AVAILABLE_MIN_MB:
        return 'memory_low %.0fMB' % free
    pressure = io_pressure()
    if pressure >= PSI_MAX:
        return 'io_pressure %.0f' % pressure
    load = load_average()
    if load is not None and load > LOAD_MAX:
        return 'load_high %.2f' % load
    return None


def emit(event, **fields):
    print(json.dumps(dict(event=event, at=round(time.time(), 3), **fields),
                     ensure_ascii=False), flush=True)


def json_eq(a, b):
    return json.dumps(a, ensure_ascii=False, sort_keys=True) == \
           json.dumps(b, ensure_ascii=False, sort_keys=True)


def diff_report(label, expected, actual):
    """返回差异摘要：None 表示完全一致。"""
    if json_eq(expected, actual):
        return None
    problems = []
    for key in sorted(set(expected) | set(actual)):
        if key not in expected or key not in actual:
            problems.append('%s: missing-in-%s' % (key, 'expected' if key not in expected else 'actual'))
            continue
        if isinstance(expected[key], (dict, list)):
            if not json_eq(expected[key], actual[key]):
                problems.append('%s: nested-diff' % key)
        elif expected[key] != actual[key]:
            problems.append('%s: %r != %r' % (key, expected[key], actual[key]))
    return '; '.join(problems) or 'diff'


def slice_profile(payload, limit):
    """模拟 statistics_portal._winrate_from_profile。"""
    import copy
    result = copy.deepcopy(payload)
    for section in (result, result.get('opening') or {}):
        matchups = section.get('matchups')
        if not isinstance(matchups, dict):
            continue
        rows = matchups.get('rows') or []
        matchups['rows'] = rows[:limit]
        matchups['limit'] = limit
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--database', default=str(ROOT / 'data' / 'bot.sqlite3'))
    parser.add_argument('--data-dir', default=str(ROOT / 'data'))
    parser.add_argument('--codes', default=None,
                        help='usage/flow 对比卡号，逗号分隔；缺省自动从快照取样')
    parser.add_argument('--winrate-codes', default=None,
                        help='winrate 对比卡号，逗号分隔；缺省取快照前 3 张')
    parser.add_argument('--limits', default='1,3,5,7,20')
    parser.add_argument('--stage', default=None, help='库副本目录；缺省临时目录')
    parser.add_argument('--keep', action='store_true', help='保留库副本目录')
    args = parser.parse_args()

    try:
        os.nice(15)
    except AttributeError:
        pass

    reason = guard()
    if reason:
        emit('abort', reason=reason)
        return 3

    database = Path(args.database)
    data_dir = Path(args.data_dir)
    replay_root = data_dir / 'replays'
    if not replay_root.is_dir():
        emit('abort', reason='replays_missing')
        return 3

    stage = Path(args.stage) if args.stage else Path(tempfile.mkdtemp(prefix='query-card-verify-', dir='/tmp'))
    stage.mkdir(parents=True, exist_ok=True)
    staged_db = stage / 'bot.sqlite3'
    emit('stage', path=str(stage))

    # 1) 复制业务库（sqlite backup API，热备份一致快照）
    src = sqlite3.connect(str(database))
    try:
        dst = sqlite3.connect(str(staged_db))
        try:
            src.backup(dst)
        finally:
            dst.close()
    finally:
        src.close()
    (stage / 'replays').symlink_to(replay_root.resolve(), target_is_directory=True)
    (stage / 'cache').mkdir(exist_ok=True)
    emit('copied', db=str(staged_db))

    from bot import qq_card_cache
    from bot.card_usage_pie import collect as usage_collect
    from bot.card_flow import collect_flow
    from bot.card_winrate import collect as winrate_collect

    now = time.time()

    # 2) 在副本上重建快照（写入 stage cache，不动生产）
    meta = qq_card_cache.build_snapshot(staged_db, data_dir, now, limit=500)
    qq_card_cache.write_snapshot(staged_db, meta)
    emit('snapshot_built', built_at=meta['built_at'], views=meta['views'],
         top_codes=len(meta['top_codes']))

    codes = ([int(item) for item in args.codes.split(',') if item.strip()]
             if args.codes else
             [int(meta['top_codes'][i]) for i in (0, 49, 99, 149, 199, 299, 399)
              if i < len(meta['top_codes'])] + [14558127])
    limits = [int(item) for item in args.limits.split(',') if item.strip()]

    failures = []
    # 3) usage / flow
    for code in codes:
        reason = guard()
        if reason:
            emit('abort', reason=reason, phase='usage_flow')
            return 3
        inputs = qq_card_cache.inputs_for(staged_db, data_dir, now, code=code)
        if inputs is None:
            emit('skip', phase='usage_flow', code=code, reason='inputs_none')
            continue
        snap_usage = usage_collect(staged_db, data_dir, now, code=code,
                                   load_inputs=lambda value=inputs: value)
        rt_usage = usage_collect(staged_db, data_dir, now, code=code)
        usage_diff = diff_report('usage', rt_usage, snap_usage)
        emit('cmp_usage', code=code, same=usage_diff is None,
             diff=usage_diff or '')
        if usage_diff:
            failures.append(('usage', code, usage_diff))

        snap_flow = collect_flow(staged_db, data_dir, now, code=code,
                                 load_inputs=lambda value=inputs: value)
        rt_flow = collect_flow(staged_db, data_dir, now, code=code)
        flow_diff = diff_report('flow', rt_flow, snap_flow)
        emit('cmp_flow', code=code, same=flow_diff is None, diff=flow_diff or '')
        if flow_diff:
            failures.append(('flow', code, flow_diff))

    # 4) winrate：rt20 模拟档案，切片 vs 各 limit 实时
    win_codes = ([int(item) for item in args.winrate_codes.split(',') if item.strip()]
                 if args.winrate_codes else
                 [int(meta['top_codes'][i]) for i in (0, 49, 99) if i < len(meta['top_codes'])])
    for code in win_codes:
        reason = guard()
        if reason:
            emit('abort', reason=reason, phase='winrate', code=code)
            return 3
        started = time.monotonic()
        rt20 = winrate_collect(staged_db, stage / 'replays', now, code=code, limit=20)
        emit('winrate_rt20', code=code, seconds=round(time.monotonic() - started, 2))
        for limit in limits:
            sliced = slice_profile(rt20, limit)
            rt_l = winrate_collect(staged_db, stage / 'replays', now, code=code, limit=limit)
            win_diff = diff_report('winrate', rt_l, sliced)
            emit('cmp_winrate', code=code, limit=limit, same=win_diff is None,
                 diff=win_diff or '')
            if win_diff:
                failures.append(('winrate', code, limit, win_diff))

    if not args.keep:
        shutil.rmtree(stage, ignore_errors=True)
        emit('stage_removed', path=str(stage))

    if failures:
        emit('result', status='FAIL', failures=len(failures))
        for failure in failures:
            print('FAIL %s' % (failure,))
        return 1
    emit('result', status='PASS')
    print('PASS：usage/flow 快照底座与实时一致；winrate 档案切片与各 limit 实时一致。')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
