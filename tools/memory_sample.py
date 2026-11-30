"""每分钟留一行内存/PSI/cgroup 采样，供事故复盘；不写数据库、不发网络请求。"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import time
from pathlib import Path

UNITS = ('ygo-web', 'ygo-collector', 'ygo-qq')
VM_COUNTERS = ('pswpin', 'pswpout', 'pgscan_direct', 'pgsteal_direct')
CGROUP_COUNTERS = ('pgscan_direct', 'pgsteal_direct', 'pgmajfault')


def parse_pressure(text: str) -> dict:
    """把 /proc/pressure/memory 的两行解析成 some_avg10/full_avg300 之类的平铺键。"""
    result: dict[str, str] = {}
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        kind = parts[0]
        for token in parts[1:]:
            if '=' in token:
                key, value = token.split('=', 1)
                result['%s_%s' % (kind, key)] = value
    return result


def read_meminfo(path: Path = Path('/proc/meminfo')) -> dict:
    values: dict[str, int] = {}
    try:
        for line in Path(path).read_text(encoding='utf-8').splitlines():
            key, _, rest = line.partition(':')
            parts = rest.split()
            if parts:
                try:
                    values[key] = int(parts[0])
                except ValueError:
                    continue
    except OSError:
        return {}
    return values


def read_counters(path: Path, keys) -> dict:
    try:
        lines = path.read_text(encoding='utf-8').splitlines()
    except OSError:
        return {}
    values = {}
    for line in lines:
        key, _, value = line.partition(' ')
        if key in keys and value.strip().isdigit():
            values[key] = int(value)
    return values


def napcat_cgroup(root: Path) -> Path | None:
    """Resolve only the running NapCat container, with bounded Docker access."""
    try:
        info = subprocess.run(['docker', 'inspect', '--type', 'container',
                               '--format', '{{.Id}} {{.State.Running}}', 'napcat'],
                              capture_output=True, text=True, timeout=1, check=True)
    except (OSError, subprocess.SubprocessError):
        return None
    match = re.fullmatch(r'([0-9a-f]{64}) true\s*', info.stdout)
    if match:
        container = match[1]
        for path in (root / 'system.slice' / ('docker-' + container + '.scope'),
                     root / 'docker' / container):
            if path.is_dir():
                return path
    return None


def cgroup_sample(path: Path | None) -> dict:
    if path is None:
        return {}
    try:
        generation = path.stat().st_ino
        current = int((path / 'memory.current').read_text(encoding='utf-8').strip())
        counters = read_counters(path / 'memory.stat', CGROUP_COUNTERS)
        if path.stat().st_ino == generation:
            return {'current': current, 'generation': generation, **counters}
    except (OSError, ValueError):
        pass
    return {}


def build_sample(now: float, meminfo_path: Path = Path('/proc/meminfo'),
                 pressure_path: Path = Path('/proc/pressure/memory'),
                 cgroup_root: Path | str = '/sys/fs/cgroup', *,
                 vmstat_path: Path = Path('/proc/vmstat'),
                 io_pressure_path: Path = Path('/proc/pressure/io'),
                 napcat_path: Path | None = None) -> dict:
    meminfo = read_meminfo(meminfo_path)
    try:
        pressure = parse_pressure(Path(pressure_path).read_text(encoding='utf-8'))
    except OSError:
        pressure = {}
    try:
        io_pressure = parse_pressure(io_pressure_path.read_text(encoding='utf-8'))
    except OSError:
        io_pressure = {}
    slice_path = Path(cgroup_root) / 'system.slice'
    groups = {unit: (cgroup_sample(slice_path / (unit + '.service'))
                     or cgroup_sample(slice_path / unit)) for unit in UNITS}
    groups['napcat'] = cgroup_sample(napcat_path)
    available = meminfo.get('MemAvailable')
    swap_total = meminfo.get('SwapTotal') or 0
    swap_free = meminfo.get('SwapFree') or 0
    sample = {
        'ts': float(now),
        'iso': dt.datetime.fromtimestamp(now).astimezone().isoformat(timespec='seconds'),
        'available_mb': None if available is None else available // 1024,
        'swap_used_mb': max(0, swap_total - swap_free) // 1024,
        'psi_some_avg10': pressure.get('some_avg10'),
        'psi_some_avg60': pressure.get('some_avg60'),
        'psi_some_avg300': pressure.get('some_avg300'),
        'psi_full_avg10': pressure.get('full_avg10'),
        'psi_full_avg60': pressure.get('full_avg60'),
        'psi_full_avg300': pressure.get('full_avg300'),
        'io_psi_full_avg10': io_pressure.get('full_avg10'),
        'vmstat': read_counters(vmstat_path, VM_COUNTERS),
        'monotonic': time.monotonic(),
        'cgroup': {unit: group.get('current') for unit, group in groups.items()},
        'cgroup_reclaim': {unit: {key: group[key] for key in ('generation', *CGROUP_COUNTERS)
                                 if key in group} for unit, group in groups.items()},
    }
    return sample


def sample_path(directory: Path, now: float) -> Path:
    day = dt.datetime.fromtimestamp(now).strftime('%Y%m%d')
    return Path(directory) / ('memory-samples-%s.jsonl' % day)


def append_sample(directory: Path, sample: dict, now: float, keep_days: int = 7) -> Path:
    target = sample_path(directory, now)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(sample, ensure_ascii=False, sort_keys=True) + '\n')
    if keep_days > 0:
        cutoff = dt.datetime.fromtimestamp(now) - dt.timedelta(days=keep_days)
        for old in target.parent.glob('memory-samples-*.jsonl'):
            try:
                day = dt.datetime.strptime(old.stem.split('-')[-1], '%Y%m%d')
            except ValueError:
                continue
            if day < cutoff:
                try:
                    old.unlink()
                except OSError:
                    pass
    return target


def main(argv: list[str] | None = None) -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description='内存/PSI 采样（systemd timer 调用）')
    parser.add_argument('--dir', type=Path, default=root / 'data' / 'logs' / 'memory-samples')
    parser.add_argument('--meminfo', type=Path, default=Path('/proc/meminfo'))
    parser.add_argument('--pressure', type=Path, default=Path('/proc/pressure/memory'))
    parser.add_argument('--cgroup-root', type=Path, default=Path('/sys/fs/cgroup'))
    parser.add_argument('--keep-days', type=int, default=7)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)

    now = time.time()
    sample = build_sample(now, args.meminfo, args.pressure, args.cgroup_root,
                          napcat_path=napcat_cgroup(args.cgroup_root))
    if args.dry_run:
        print(json.dumps(sample, ensure_ascii=False, sort_keys=True))
        return 0
    try:
        append_sample(args.dir, sample, now, args.keep_days)
    except OSError as exc:
        print('memory_sample: %s' % exc, file=os.sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
