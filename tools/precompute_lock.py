#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""预存任务抢槽包装：抢不到 batch.lock 就写 blocked 并退出 75；抢到后 exec 目标命令。"""
import fcntl
import os
import sys
from pathlib import Path

sys.path.insert(0, '/opt/ygobot')
from bot import precompute_state  # noqa: E402

LOCK = Path('/opt/ygobot/data/cache/batch.lock')
TASK = os.environ.get('PRECOMPUTE_TASK', 'qq-card-winrate')
PRIORITY = os.environ.get('PRECOMPUTE_PRIORITY', 'P1')

if len(sys.argv) < 2:
    raise SystemExit('usage: precompute_lock.py <command> [args...]')

handle = open(LOCK, 'a+')
try:
    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    precompute_state.write(TASK, 'blocked', priority=PRIORITY, reason='batch_lock_busy')
    raise SystemExit(75)

os.set_inheritable(handle.fileno(), True)
os.environ['PRECOMPUTE_LOCK_FD'] = str(handle.fileno())
os.execvp(sys.argv[1], sys.argv[1:])
