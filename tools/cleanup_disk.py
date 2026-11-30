#!/usr/bin/env python3
"""Remove expired scratch copies and superseded snapshots.

Only known, regenerable artifacts are matched: /tmp scratch files and dirs, and
superseded SQLite snapshots / migration leftovers under data/.  Business data
(bot.sqlite3, -wal/-shm, replays, card images) never matches a rule.

Dry-run unless --apply.  Removal and check errors are printed for the journal.
"""

import argparse
import os
import pwd
import re
import shutil
import stat
import subprocess
import time
from pathlib import Path

DATA = Path(os.environ.get("YGOBOT_DATA_DIR", "/opt/ygobot/data"))
TMP = Path(os.environ.get("YGOBOT_TMP_DIR", "/tmp"))

MATRIX_HOURS = 18
BACKUP_TMP_HOURS = 48
SCRATCH_HOURS = 7 * 24
CONFIG_BACKUP_DAYS = 60
CONFIG_BACKUP_DAYS_PRESSURE = 14
PRESSURE_PERCENT = 80


def age_hours(info: os.stat_result) -> float:
    return (time.time() - max(info.st_mtime, info.st_ctime)) / 3600


def disk_used_percent(path: Path) -> float:
    usage = os.statvfs(path)
    used = (usage.f_blocks - usage.f_bfree) * usage.f_frsize
    room = used + usage.f_bavail * usage.f_frsize
    return used * 100 / room if room else 0.0


def in_use(path: Path) -> bool:
    check = subprocess.run(["/usr/bin/fuser", str(path)], capture_output=True, timeout=5)
    if check.returncode == 0:
        return True
    if check.returncode != 1 or check.stdout or check.stderr:
        raise OSError(f"unable to check open files (fuser rc={check.returncode})")
    return False


def remove(path: Path, uids: set, hours: float, *, directory: bool, apply: bool) -> bool:
    """Delete one whitelisted entry; return False when it was skipped or failed."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if directory:
        if not stat.S_ISDIR(info.st_mode):
            return False
    elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        return False
    if info.st_uid not in uids or info.st_mode & 0o022:
        return False
    if age_hours(info) < hours:
        return False
    if in_use(path):
        return False
    if path.lstat() != info:
        return False
    if directory:
        if apply:
            shutil.rmtree(path)
        print(f"{'removed' if apply else 'would remove'} dir: {path}")
    else:
        if apply:
            path.unlink()
        print(f"{'removed' if apply else 'would remove'}: {path} ({info.st_blocks * 512} bytes)")
    return True


def sweep_tmp(ygo_uid: int, apply: bool) -> bool:
    ok = True
    for entry in TMP.iterdir():
        try:
            if re.fullmatch(r"web-ui-matrix-[a-z0-9_]{8}", entry.name):
                target, uids, hours, directory = entry / "bot.sqlite3", {0}, MATRIX_HOURS, False
            elif re.fullmatch(r"ygobot-backup-[a-zA-Z0-9]{6}\.sqlite3", entry.name):
                target, uids, hours, directory = entry, {0, ygo_uid}, BACKUP_TMP_HOURS, False
            elif entry.name.startswith("ygobot-"):
                target, uids, hours, directory = entry, {0, ygo_uid}, SCRATCH_HOURS, True
            else:
                continue
            remove(target, uids, hours, directory=directory, apply=apply)
        except FileNotFoundError:
            continue
        except (OSError, subprocess.TimeoutExpired) as error:
            print(f"cleanup failed for {entry}: {error}")
            ok = False
    return ok


def sweep_data(data: Path, ygo_uid: int, apply: bool) -> bool:
    ok = True
    uids = {0, ygo_uid}
    config_dir = data / "config-backups"
    config_entries = list(config_dir.iterdir()) if config_dir.is_dir() else []
    config_days = (
        CONFIG_BACKUP_DAYS_PRESSURE
        if disk_used_percent(data) >= PRESSURE_PERCENT
        else CONFIG_BACKUP_DAYS
    )
    jobs = [
        (list(data.glob("bot-before-*.sqlite3")), uids, SCRATCH_HOURS, False),
        (list((data / "cache").glob("*.migrated-*")), uids, SCRATCH_HOURS, False),
        (config_entries, uids, config_days * 24, True),
    ]
    for entries, entry_uids, hours, directory in jobs:
        for entry in entries:
            try:
                remove(entry, entry_uids, hours, directory=directory, apply=apply)
            except FileNotFoundError:
                continue
            except (OSError, subprocess.TimeoutExpired) as error:
                print(f"cleanup failed for {entry}: {error}")
                ok = False
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Remove eligible files")
    args = parser.parse_args()
    ygo_uid = pwd.getpwnam("ygo").pw_uid
    ok = sweep_tmp(ygo_uid, args.apply)
    ok = sweep_data(DATA, ygo_uid, args.apply) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
