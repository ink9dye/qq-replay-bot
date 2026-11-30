#!/usr/bin/env python3
"""Profile one statistics API endpoint in-process (read-only)."""
import cProfile
import pstats
import sys
import time
from pathlib import Path

sys.path.insert(0, '/opt/ygobot')

from bot.statistics_portal import StatisticsPortal, owner_secret  # noqa: E402

DATA = Path('/opt/ygobot/data')
PORTAL = StatisticsPortal(DATA / 'bot.sqlite3', DATA / 'replays', time.time,
                          owner_secret(DATA / 'statistics-owner.key'))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else '/statistics/api/recordings'
    cookie = 'qqstats_owner=' + PORTAL._session(int(time.time()) + 600)
    headers = {'Host': '127.0.0.1:8788', 'Cookie': cookie}
    profiler = cProfile.Profile()
    started = time.time()
    profiler.enable()
    try:
        status, _content_type, body, _extra = PORTAL.route(path, headers, '127.0.0.1')
    finally:
        profiler.disable()
    elapsed = time.time() - started
    size = len(body) if isinstance(body, (bytes, bytearray)) else len(str(body))
    print(f'path={path} status={status} bytes={size} elapsed={elapsed:.2f}s')
    pstats.Stats(profiler).sort_stats('cumtime').print_stats(15)


if __name__ == '__main__':
    main()
