"""Publish a bounded research catalog page or explicitly register a deployed version."""
import argparse
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bot.file_lock import bounded_file_lock
from bot.research_manifest import RESERVE, ResearchManifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('scan', 'register-code', 'register-env'):
        command = commands.add_parser(name)
        command.add_argument('--root', type=Path, default=ROOT)
        command.add_argument('--data-dir', type=Path)
        command.add_argument('--replay-dir', type=Path)
        command.add_argument('--catalog', type=Path)
        command.add_argument('--budget-items', type=int, default=32 if name == 'scan' else 100000)
        command.add_argument('--budget-seconds', type=float, default=5 if name == 'scan' else 300)
        command.add_argument('--min-free-bytes', type=int, default=RESERVE)
        command.add_argument('--max-retained-mutable-bytes', type=int, default=0)
        command.add_argument('--max-load', type=float, default=4.0)
        if name != 'scan':
            command.add_argument('--version', required=True)
        if name == 'register-env':
            command.add_argument('--env-role', choices=('production', 'compat_target'), required=True)
            command.add_argument('--env-dir', type=Path)
    args = parser.parse_args(argv)

    def guard():
        if Path('/run/ygobot-batch-pause').exists():
            return 'batch_pause'
        if hasattr(os, 'getloadavg') and os.getloadavg()[0] > args.max_load:
            return 'load'
        return ''

    try:
        if not math.isfinite(args.max_load) or args.max_load < 0:
            raise ValueError('invalid load threshold')
        publisher = ResearchManifest(args.root, data_dir=args.data_dir, replay_dir=args.replay_dir,
                                     catalog=args.catalog, min_free_bytes=args.min_free_bytes,
                                     max_retained_mutable_bytes=args.max_retained_mutable_bytes,
                                     resource_guard=guard)
        budget = dict(budget_items=args.budget_items, budget_seconds=args.budget_seconds)
        with bounded_file_lock(publisher.data / 'cache/batch.lock'):
            if args.command == 'scan':
                result = publisher.scan(**budget)
            else:
                result = publisher.register_version(args.version, environment=args.command == 'register-env',
                                                    env_role=getattr(args, 'env_role', 'production'),
                                                    env_dir=getattr(args, 'env_dir', None), **budget)
    except BlockingIOError:
        result = dict(status='deferred', reason='batch_lock', changes=0, processed=0)
    except Exception as exc:
        result = dict(status='failed', reason=str(exc))
    print(json.dumps(result))
    return int(result['status'] == 'failed')


if __name__ == '__main__':
    raise SystemExit(main())
