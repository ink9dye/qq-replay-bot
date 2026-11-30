#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""低峰期把 WAL 重置回 128MB；失败必须留痕（原来的 backup.sh 用 `|| true` 把失败吞了）。

约束：
- 只在「没有在录」且 WAL > 256MB 时动手，其余直接跳过；
- 10 分钟窗口内反复尝试 `wal_checkpoint(TRUNCATE)`（每次 busy_timeout=3s），
  抢一个没有读者的瞬间——不重启任何服务、不停 collector；
- 每轮结果追加到 data/logs/wal-guard.jsonl，供 healthcheck 的「WAL 一直没缩」
  告警和日报引用；
- 退出码：0 = 成功或无需处理，1 = 窗口内始终 busy / 出错。

只碰 bot.sqlite3 的 WAL 文件，不改任何数据。
"""
from __future__ import annotations

import json
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path('/opt/ygobot')
DB = ROOT / 'data' / 'bot.sqlite3'
WAL = ROOT / 'data' / 'bot.sqlite3-wal'
CAPTURE = ROOT / 'data' / 'capture-status.json'
LOG = ROOT / 'data' / 'logs' / 'wal-guard.jsonl'

LIMIT = 134217728          # journal_size_limit，与 bot/store.py 保持一致
MIN_BYTES = 256 * 1024 ** 2
WINDOW_SECONDS = 600
BUSY_TIMEOUT_MS = 3000
RETRY_INTERVAL = 20


def wal_bytes():
    try:
        return WAL.stat().st_size
    except OSError:
        return 0


def active_observations():
    """没在录才动手；读不到就当未知（跳过，不冒险）。"""
    try:
        return int(json.loads(CAPTURE.read_text(encoding='utf-8')).get('active_observations') or 0)
    except (OSError, ValueError, TypeError):
        return None


def attempt():
    conn = sqlite3.connect(str(DB), timeout=BUSY_TIMEOUT_MS / 1000)
    try:
        conn.execute('PRAGMA busy_timeout=%d' % BUSY_TIMEOUT_MS)
        conn.execute('PRAGMA journal_size_limit=%d' % LIMIT)
        return tuple(conn.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone())
    finally:
        conn.close()


def run(dry=False):
    before = wal_bytes()
    active = active_observations()
    if active is None:
        return 'skip:capture-status-unreadable', before, before
    if active != 0:
        return 'skip:recording=%d' % active, before, before
    if before < MIN_BYTES:
        return 'skip:small', before, before
    if dry:
        return 'dry-run:would-try', before, before
    deadline = time.time() + WINDOW_SECONDS
    attempts = 0
    result = 'busy'
    while time.time() < deadline:
        attempts += 1
        try:
            busy, frames, checkpointed = attempt()
        except sqlite3.Error as exc:
            return 'error:%s' % exc, before, wal_bytes()
        if busy == 0:
            return 'ok:attempt=%d' % attempts, before, wal_bytes()
        result = 'busy:%d|%d|%d:attempt=%d' % (busy, frames, checkpointed, attempts)
        time.sleep(RETRY_INTERVAL)
    return result, before, wal_bytes()


def main(argv):
    dry = '--dry-run' in argv
    result, before, after = run(dry=dry)
    row = dict(ts=round(time.time(), 3),
               before_mb=round(before / 1048576, 1),
               after_mb=round(after / 1048576, 1),
               result=result)
    if not dry:
        try:
            LOG.parent.mkdir(parents=True, exist_ok=True)
            with LOG.open('a', encoding='utf-8') as handle:
                handle.write(json.dumps(row, ensure_ascii=False) + '\n')
        except OSError as exc:
            print('wal-guard: 日志写入失败 %s' % exc)
    print('wal-guard %s before=%.0fMB after=%.0fMB' % (result, row['before_mb'], row['after_mb']))
    return 0 if result.startswith(('ok', 'skip', 'dry-run')) else 1


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
