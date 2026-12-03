#!/usr/bin/env python3
"""Remove expired scratch copies and superseded snapshots.

Only known, regenerable artifacts are matched: /tmp scratch files and dirs, and
superseded SQLite snapshots / migration leftovers under data/.  Business data
(bot.sqlite3, -wal/-shm, replays, card images) never matches a rule.

Dry-run unless --apply.  Removal and check errors are printed for the journal.
"""

import argparse
import atexit
import fcntl
import json
import os
import pwd
import re
import shutil
import sqlite3
import stat
import struct
import subprocess
import sys
import time
from pathlib import Path

DATA = Path(os.environ.get("YGOBOT_DATA_DIR", "/opt/ygobot/data"))
TMP = Path(os.environ.get("YGOBOT_TMP_DIR", "/tmp"))
APT_ARCHIVES = Path("/var/cache/apt/archives")

MATRIX_HOURS = 18
BACKUP_TMP_HOURS = 48
SCRATCH_HOURS = 7 * 24
CONFIG_BACKUP_DAYS = 60
CONFIG_BACKUP_DAYS_PRESSURE = 14
PRESSURE_PERCENT = 80
REPLAY_HOURS = 24
REPLAY_PRESSURE_HOURS = 0.25
REPLAY_BUDGET_SECONDS = 20
REPLAY_MAX_ARCHIVES = 16
TEST_COPY_NAMES = ("winrate-test", "qqprofile-test", "qqdeck-test", "qqobs-test")
TEST_COPY_FILES_PER_ROOT = 128
SMALL_FILES_PER_RULE = 128


def process_uses_tree(root: Path, deadline: float) -> bool:
    """Keep old test code if any process still references its test directory."""
    needle = os.fsencode(str(root))
    for process in Path("/proc").iterdir():
        if not process.name.isdecimal():
            continue
        if time.monotonic() >= deadline:
            return True
        try:
            cwd = os.readlink(process / "cwd")
            if cwd == str(root) or cwd.startswith(str(root) + "/"):
                return True
            # Arguments/PYTHONPATH may reference modules whose import FDs are
            # already closed. Never print or persist process arguments/env.
            for name in ("cmdline", "environ"):
                if needle in (process / name).read_bytes():
                    return True
        except (FileNotFoundError, ProcessLookupError):
            continue
        except PermissionError:
            return True
    return False


def sweep_test_code(uids: set, apply: bool, guard, deadline: float) -> None:
    """Remove only old top-level source copies in four known test sandboxes."""
    for name in TEST_COPY_NAMES:
        root = TMP / name
        code = root / "bot"
        if root.is_symlink() or code.is_symlink() or not code.is_dir():
            continue
        if time.monotonic() >= deadline or guard():
            return
        if process_uses_tree(root, deadline):
            print(f"kept test code: {name} (process_reference_or_budget)")
            continue
        count = 0
        bytecode = code / "__pycache__"
        paths = list(code.iterdir())
        if bytecode.is_dir() and not bytecode.is_symlink():
            paths.extend(bytecode.iterdir())
        for path in sorted(paths):
            source = path.parent == code and re.fullmatch(
                r"[A-Za-z0-9_]+\.py(?:\.bak-[A-Za-z0-9_.-]+)?", path.name)
            compiled = path.parent == bytecode and re.fullmatch(
                r"[A-Za-z0-9_]+\.cpython-\d+(?:\.opt-\d+)?\.pyc", path.name)
            if not (source or compiled):
                continue
            if count >= TEST_COPY_FILES_PER_ROOT or time.monotonic() >= deadline or guard():
                break
            try:
                if remove(path, uids, SCRATCH_HOURS, directory=False, apply=apply):
                    guard.advanced = apply or guard.advanced
                    count += 1
            except (OSError, subprocess.TimeoutExpired) as error:
                print(f"cleanup failed for {path}: {error}")


def sweep_module_backups(uids: set, apply: bool, guard, deadline: float) -> None:
    """Keep the newest inline backup of every live module, even when old."""
    code = DATA.parent / "bot"
    if code.is_symlink() or not code.is_dir():
        return
    hours = (CONFIG_BACKUP_DAYS_PRESSURE if disk_used_percent(DATA) >= PRESSURE_PERCENT
             else CONFIG_BACKUP_DAYS) * 24
    groups = {}
    for path in code.glob("*.py.bak-*"):
        module = path.name.split(".bak-", 1)[0]
        if not re.fullmatch(r"[A-Za-z0-9_]+\.py", module):
            continue
        if (code / module).is_symlink() or not (code / module).is_file():
            continue
        info = path.lstat()
        if (stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                and info.st_uid in uids and not info.st_mode & 0o022):
            groups.setdefault(module, []).append((max(info.st_mtime, info.st_ctime), path))
    count = 0
    for rows in groups.values():
        # Preserve the most recent rollback file independently of age/pressure.
        for _, path in sorted(rows, reverse=True)[1:]:
            if count >= SMALL_FILES_PER_RULE or time.monotonic() >= deadline or guard():
                return
            try:
                if remove(path, uids, hours, directory=False, apply=apply):
                    guard.advanced = apply or guard.advanced
                    count += 1
            except (OSError, subprocess.TimeoutExpired) as error:
                print(f"cleanup failed for {path}: {error}")


def sweep_apt_downloads(apply: bool, guard, deadline: float) -> None:
    """Delete old downloaded .deb files while holding APT's POSIX lock.

    Installed packages, APT indexes, partial downloads and all package-manager
    configuration remain untouched. Never create or unlink APT's lock file.
    """
    if APT_ARCHIVES.is_symlink() or not APT_ARCHIVES.is_dir():
        return
    try:
        fd = os.open(APT_ARCHIVES / "lock", os.O_RDWR | os.O_NOFOLLOW)
        with os.fdopen(fd, "r+b") as lock:
            fcntl.lockf(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            count = 0
            for path in sorted(APT_ARCHIVES.glob("*.deb")):
                if count >= SMALL_FILES_PER_RULE or time.monotonic() >= deadline or guard():
                    return
                if remove(path, {0}, SCRATCH_HOURS, directory=False, apply=apply):
                    guard.advanced = apply or guard.advanced
                    count += 1
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"APT download cleanup deferred: {error}")


def read_json(path: Path, uids: set):
    """Only read bounded, trusted metadata without following symlink components."""
    for part in (path, *path.parents):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode):
            raise ValueError("symlink_metadata")
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or info.st_uid not in uids or info.st_mode & 0o022
            or info.st_size > 4 * 1024 * 1024):
        raise ValueError("untrusted_metadata")
    value = json.loads(path.read_text())
    if not isinstance(value, dict):
        raise ValueError("invalid_metadata")
    return value


def replay_archive_ready(archive: Path, data: Path, uids: set, deadline: float) -> str:
    """Prove that this exact transport file is fully received and settled.

    Keep the unpacked per-replay evidence, originals, copies and all batch
    metadata. Legacy/incomplete receipts fail closed; no whole archive hashing
    or library traversal is needed.
    """
    name = archive.name.removesuffix("-output.tar")
    cache = data / "replay-compat"
    lease = read_json(cache / "pc-lease.json", uids)
    if lease.get("batch") == name and lease.get("expires_at", 0) > time.time():
        return "active_lease"
    dest = cache / "pc-batches" / name
    received = read_json(dest / "returned/receive-state.json", uids)
    index = read_json(dest / "returned/receive-index.json", uids)
    receipt = read_json(dest / "returned/verified.json", uids)
    run = read_json(dest / "returned/run.json", uids)
    report = read_json(dest / "import.json", uids)
    progress = read_json(cache / "progress.json", uids)
    book = progress.get("pc_imported", {}).get(name, {})
    count = run.get("selected")
    if (type(count) is not int or not 0 < count <= 100000
            or run.get("examined") != count or run.get("errors") != 0
            or run.get("stopped") or report.get("settled") != count
            or book.get("format") != 2
            or int(book.get("bits", "0"), 16) != (1 << count) - 1):
        return "not_settled"
    identity = receipt.get("identity")
    digest = received.get("archive_sha256")
    if (not isinstance(identity, str) or not re.fullmatch(r"[0-9a-f]{64}", identity)
            or identity != book.get("identity")
            or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
            or digest != book.get("return_sha") or digest != index.get("archive_sha256")):
        return "receipt_mismatch"
    members = index.get("members")
    if (received.get("format") != 2 or not isinstance(members, list) or len(members) < 2
            or len(members) > 200002
            or int(received.get("bits", "0"), 16) != (1 << len(members)) - 1):
        return "receive_incomplete"
    info = archive.lstat()
    stamp = [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns]
    if received.get("archive_stamp") != stamp or index.get("archive_stamp") != stamp:
        return "archive_changed"
    hours = REPLAY_PRESSURE_HOURS if disk_used_percent(data) >= PRESSURE_PERCENT else REPLAY_HOURS
    if (age_hours(info) < hours or not isinstance(report.get("at"), (int, float))
            or time.time() - report["at"] < hours * 3600):
        return "retained"
    # A receipt alone cannot prove the unpacked evidence still exists today.
    # Only stat the indexed files, with an absolute time budget; never hash or
    # replay the library. Incomplete evidence keeps its transport archive.
    output = dest / "returned/output"
    if output.is_symlink() or not output.is_dir():
        return "unpacked_missing"
    seen = set()
    for member in members:
        if time.monotonic() >= deadline:
            return "budget"
        name = member["name"]
        if (name in seen or not (name in ("run.json", "verified.json")
                or re.fullmatch(r"output/[0-9a-f]{64}\.(json|yrp)", name))):
            return "unexpected_member"
        seen.add(name)
        file = dest / "returned" / name
        try:
            item = file.lstat()
        except FileNotFoundError:
            if not re.fullmatch(r"output/[0-9a-f]{64}\.json", name):raise
            file = file.with_name(file.name + '.gz')
            item = file.lstat()
            if not stat.S_ISREG(item.st_mode) or item.st_size < 18:return 'unpacked_changed'
            with file.open('rb') as stream:
                magic=stream.read(2);stream.seek(-4,2)
                original_size=struct.unpack('<I',stream.read(4))[0]
            if magic!=b'\x1f\x8b' or original_size!=member['size']:return 'unpacked_changed'
            expected_size=item.st_size
        else:
            expected_size=member['size']
        if (not stat.S_ISREG(item.st_mode) or item.st_nlink != 1
                or item.st_uid not in uids or item.st_mode & 0o022
                or item.st_size != expected_size):
            return "unpacked_changed"
    if not {"run.json", "verified.json"}.issubset(seen):
        return "unpacked_missing"
    return ""


def replay_slot():
    # Reuse the existing foreground/resource guard and fair P2 batch scheduler.
    sys.path.insert(0, str(DATA.parent))
    from tools.replay_pc_batch import slot
    return slot("disk-cleanup")


def original_relative(record):
    """Only accept the already recorded original path inside this replay root."""
    raw=record.get('production_source_path') or record.get('source_path')
    if not isinstance(raw,str):return None
    path=Path(raw)
    try:
        relative=path.relative_to(DATA.parent) if path.is_absolute() else path
        if '..' in relative.parts or not relative.is_relative_to('data/replays'):return None
        if not (DATA.parent/relative).resolve().is_relative_to((DATA/'replays').resolve()):return None
        return relative.as_posix()
    except (OSError,ValueError):return None


_source_index=None


def close_source_index():
    global _source_index
    if _source_index:
        _source_index[-1].close();_source_index=None


atexit.register(close_source_index)


def indexed_source(digest):
    """A missing file is not expired while the live indexed replay still exists."""
    global _source_index
    path=DATA/'bot.sqlite3'
    try:
        if not path.is_file() or path.is_symlink():return True
        info=path.stat();identity=(str(path),info.st_dev,info.st_ino)
        if _source_index is None or _source_index[:-1]!=identity:
            close_source_index()
            con=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True,isolation_level=None,timeout=.1)
            # The existing UNIQUE(digest,focus_player) is the lookup index.
            # An unexpected missing index must not turn this into a full scan.
            con.set_progress_handler(lambda:1,10000)
            _source_index=(*identity,con)
        return _source_index[-1].execute('SELECT 1 FROM replays WHERE digest=? LIMIT 1',(digest,)).fetchone() is not None
    except (OSError,sqlite3.Error):return True


def source_absent(item):
    from tools.replay_pc_batch import production_source
    relative=original_relative(dict(production_source_path=item.get('path')))
    if not relative or not re.fullmatch(r'[0-9a-f]{64}',item.get('digest','')):return False
    originals=DATA/'replays'
    if not originals.is_dir() or originals.is_symlink():return False
    item=dict(item,path=relative)
    path=DATA.parent/relative
    if path.exists() or path.is_symlink():return False
    if indexed_source(item['digest']):return False
    _,reason=production_source(item)
    return reason=='production_source_missing'


def retire_batch_files(name, uids, apply, guard, deadline):
    """Incrementally remove an expired, settled batch; retain proof until marked."""
    from tools import replay_pc_batch as pc
    progress=pc.read(DATA/'replay-compat/progress.json',{})
    book=progress.get('pc_imported',{}).get(name,{})
    if not book.get('retired_at'):return
    dest=pc.batch(name)
    root_names={'input.tar','output.tar','origin-batch.json','migration-state.json','plan.json',
                'available.json','export.json','rejected.json','batch.json','import.json'}
    returned_names={'receive-state.json','receive-index.json','run.json','verified.json'}
    for directory,dirs,files in os.walk(dest,topdown=True,followlinks=False):
        here=Path(directory);relative=here.relative_to(dest)
        if here.is_symlink():continue
        dirs[:]=[name for name in dirs if (relative==Path('.') and name in ('returned','before-import')
                    or relative==Path('returned') and name=='output') and not (here/name).is_symlink()]
        for file in files:
            if time.monotonic()>=deadline or guard():return
            lease=pc.read(DATA/'replay-compat/pc-lease.json',{})
            if lease.get('batch')==name and pc.lease_active(lease):return
            allowed=(relative==Path('.') and file in root_names
                     or relative==Path('returned') and file in returned_names
                     or relative in (Path('returned/output'),Path('before-import'))
                     and re.fullmatch(r'[0-9a-f]{64}\.(json(?:\.gz)?|yrp)',file))
            if allowed and remove(here/file,uids,0,directory=False,apply=apply):
                guard.advanced=apply or guard.advanced
    if apply:
        for relative in ('returned/output','returned','before-import'):
            try:(dest/relative).rmdir()
            except OSError:pass
        try:dest.rmdir()
        except OSError:pass  # Unknown files stay; never rmtree a replay batch.


def sweep_replay_storage(uids, apply, guard, deadline):
    """Lossless compaction now; expiry follows original existence after first coverage."""
    from tools import replay_pc_batch as pc
    cache=DATA/'replay-compat'
    progress=pc.read(cache/'progress.json',{})
    books=progress.get('pc_imported',{})
    if not isinstance(books,dict):return
    newest=next(reversed(books),None)
    names=list(books)
    if names:
        start=int(time.time()//3600)%len(names)
        names=names[start:]+names[:start]
    total=0
    for name in names:
        if time.monotonic()>=deadline or guard():return
        try:
            if books[name].get('retired_at'):
                retire_batch_files(name,uids,apply,guard,deadline);continue
            dest=pc.batch(name);output=dest/'returned/output'
            plain=output.is_dir() and not output.is_symlink() and next(output.glob('*.json'),None) is not None
            needs_first=not progress.get('first_sweep_finished_at')
            report=pc.read(dest/'import.json',{})
            # Finished compressed batches need only one daily expiry opportunity.
            # Original deletion itself is daily; metadata need not be rehashed
            # every ten minutes while all those originals are still retained.
            expiry_tick=int(time.time()//600)%144==int(pc.hashlib.sha256(name.encode()).hexdigest()[:4],16)%144
            needs_expiry=(name!=newest and time.time()-report.get('at',time.time())>=48*3600 and expiry_tick)
            if not plain and not needs_first and not needs_expiry:continue
            closed=pc.settled_batch(name)
            if not closed:continue
            info,book,report,_=closed
            if not progress.get('first_sweep_finished_at') and info.get('scan_finished'):
                progress.setdefault('first_sweep_finished_at',report['at'])
                if apply:pc.write(cache/'progress.json',progress)
            # A last batch remains the existing PC client's restart/reuse anchor.
            if (progress.get('first_sweep_finished_at') and name!=newest
                    and time.time()-report['at']>=48*3600):
                expired=True
                for item in info['items']:
                    if time.monotonic()>=deadline or guard():return
                    if not source_absent(item):expired=False;break
                if expired:
                    if apply:
                        lease=pc.read(cache/'pc-lease.json',{})
                        if (lease.get('batch')==name and pc.lease_active(lease)) or guard():return
                        progress=pc.read(cache/'progress.json',{})
                        progress['pc_imported'][name]['retired_at']=time.time()
                        pc.write(cache/'progress.json',progress)
                        retire_batch_files(name,uids,apply,guard,deadline)
                    else:print(f'would retire expired replay batch: {name}')
                    continue
            summary=pc.compact_batch_evidence(name,deadline,guard,apply=apply,limit=8192-total,settled=closed)
            total+=summary['compressed']
            if summary['compressed']:print('replay evidence '+name+': '+json.dumps(summary))
            if total>=8192:break
        except (OSError,ValueError,KeyError,TypeError,EOFError) as error:
            print(f'replay storage kept: {name} ({type(error).__name__})')
    if not progress.get('first_sweep_finished_at'):return
    # Rotate a small, complete hash range each hour; no original-library scan.
    bucket=f'{int(time.time()//3600)%256:02x}'
    results=cache/'results'
    if not results.is_dir() or results.is_symlink():return
    for path in results.glob(bucket+'*.json'):
        if time.monotonic()>=deadline or guard():return
        try:
            if not re.fullmatch(r'[0-9a-f]{64}\.json',path.name):continue
            item=path.lstat()
            if age_hours(item)<48:continue
            record=read_json(path,uids)
            if record.get('digest')!=path.stem:continue
            relative=original_relative(record)
            if not relative or not source_absent(dict(path=relative,digest=path.stem)):continue
            copy=cache/'copies'/(path.stem+'.yrp')
            if copy.exists() and not remove(copy,uids,48,directory=False,apply=apply):continue
            if guard():return
            if remove(path,uids,48,directory=False,apply=apply):guard.advanced=apply or guard.advanced
        except (OSError,ValueError,KeyError,TypeError,subprocess.TimeoutExpired):continue


def sweep_replay(ygo_uid: int, apply: bool) -> bool:
    candidates = sorted(p for p in TMP.iterdir()
                        if re.fullmatch(r"pc-[A-Za-z0-9_-]+-output\.tar", p.name))
    small = (any((TMP / name / "bot").is_dir() for name in TEST_COPY_NAMES)
             or any((DATA.parent / "bot").glob("*.py.bak-*"))
             or APT_ARCHIVES.is_dir() and any(APT_ARCHIVES.glob("*.deb")))
    storage=(DATA/'replay-compat/pc-batches').is_dir()
    if not candidates and not small and not storage:
        return True
    uids = {0, ygo_uid}
    try:
        with replay_slot() as guard:
            # Waiting fairly for the shared lock must not consume execution time.
            deadline = time.monotonic() + REPLAY_BUDGET_SECONDS
            # Give storage a bounded share; neither legacy cleanup nor evidence
            # maintenance can consume every turn indefinitely.
            storage_first=int(time.time()//3600)%2==0
            if storage_first and storage:
                sweep_replay_storage(uids,apply,guard,min(deadline,time.monotonic()+10))
            for archive in candidates[:REPLAY_MAX_ARCHIVES]:
                if time.monotonic() >= deadline or guard():
                    break
                try:
                    reason = replay_archive_ready(archive, DATA, uids, deadline)
                    if reason:
                        print(f"kept replay archive: {archive.name} ({reason})")
                        continue
                    # claim() may update a PC lease without the batch lock.
                    lease = read_json(DATA / "replay-compat/pc-lease.json", uids)
                    if (lease.get("batch") == archive.name.removesuffix("-output.tar")
                            and lease.get("expires_at", 0) > time.time()) or guard():
                        continue
                    if remove(archive, uids, 0, directory=False, apply=apply):
                        guard.advanced = apply or guard.advanced
                except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as error:
                    print(f"kept replay archive: {archive.name} ({type(error).__name__})")
            # Small host artifacts are cheap to unlink and share this same slot.
            sweep_apt_downloads(apply, guard, deadline)
            sweep_module_backups(uids, apply, guard, deadline)
            sweep_test_code(uids, apply, guard, deadline)
            if not storage_first and storage and time.monotonic()<deadline:
                sweep_replay_storage(uids,apply,guard,deadline)
    except (ImportError, OSError, RuntimeError) as error:
        print(f"replay cleanup deferred: {error}")
    return True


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
                target, uids, hours, directory = entry, {0, ygo_uid}, SCRATCH_HOURS, entry.is_dir()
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
    ok = sweep_replay(ygo_uid, args.apply) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
