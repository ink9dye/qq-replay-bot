"""S0.1 baseline and C5 incremental sync (Python 3.12).

Set RESEARCH_TOKEN and run python tools/sync_research.py --url https://host
[--reuse-dir /mnt/c/path/to/replays]. For a protected local tunnel use
--url http://127.0.0.1:8792 --local-tunnel. --preflight PROGRAM runs a local
resource/business health check before inventory or HTTP (exit 0 permits sync).
.sync/state.sqlite3 commits the index, snapshot checks and cursor together.
"""
import argparse
import gzip
import hashlib
import ipaddress
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import uuid
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

API = '/replay-api/'
BLOCK = 256 * 1024
SHA = re.compile('[0-9a-f]{64}')
LAYOUT = {'code_baseline': 'baseline', 'game_env': 'game', 'daily_backup': 'snapshot',
          'replay_corpus': 'replays', 'stats_artifacts': 'stats'}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Remote:
    def __init__(self, url, token, *, local_tunnel=False, sleep=time.sleep, opener=None):
        u = urlsplit(url)
        if u.scheme == 'http' and local_tunnel:
            local = u.hostname == 'localhost' or ipaddress.ip_address(u.hostname).is_loopback
        else:
            local = False
        if (not token or not u.hostname or u.username is not None or u.path not in ('', '/')
                or u.query or u.fragment or not (u.scheme == 'https' or local)):
            raise ValueError('a protected origin and research token are required')
        self.url, self.token, self.sleep = url.rstrip('/'), token, sleep
        self.opener = opener or build_opener(ProxyHandler({}), NoRedirect())

    def get(self, path, offset=0):
        headers = {'Authorization': 'Bearer ' + self.token}
        if offset:
            headers['Range'] = f'bytes={offset}-'
        for attempt in range(5):
            try:
                return self.opener.open(Request(self.url + API + path, headers=headers), timeout=60)
            except HTTPError as error:
                error.close()
                if error.code != 429 or attempt == 4:
                    raise
                retry = error.headers.get('Retry-After', '')
                if re.fullmatch('[0-9]{1,9}', retry):
                    delay = int(retry)
                else:
                    try:
                        delay = parsedate_to_datetime(retry).timestamp() - time.time()
                    except (TypeError, ValueError, OverflowError):
                        delay = 2 ** attempt
                self.sleep(max(1, min(30, delay)))

    def baseline(self):
        with self.get('env-manifest') as response:
            env = json.load(response)
            if env.get('kind') != 'research_sync_manifest' or not env.get('ok'):
                raise ValueError('invalid manifest')
            return response.headers['X-Research-Cursor'], env['data']['manifest']['data']['generation']

    def page(self, cursor, limit):
        with self.get('changes?' + urlencode(dict(cursor=cursor, limit=limit))) as response:
            return json.load(response)


def sync_directory(folder):
    if os.name == 'posix':
        fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def inventory(folders):
    found = {}
    for folder in folders:
        for directory, dirs, names in os.walk(folder):
            dirs[:] = [d for d in dirs if d != '.sync' and not (Path(directory)/d).is_symlink()]
            for name in names:
                p = Path(directory)/name
                if not name.endswith('.part') and not p.is_symlink() and p.is_file():
                    with p.open('rb') as src:
                        found[hashlib.file_digest(src, 'sha256').hexdigest()] = p
    return found


def safe_relative(value):
    parts = value.split('/')
    if any(not p or p in ('.', '..') or p.endswith((' ', '.')) or Path(p).is_reserved()
           or re.search(r'[\\:<>|"?*\x00-\x1f]', p) for p in parts):
        raise ValueError('invalid logical key')
    return Path(*parts)


def destination(root, a):
    cat, rel = a['logical_key'].split('/', 1)
    if cat != a['category']:
        raise ValueError('inconsistent category')
    rel = safe_relative(rel)
    if cat == 'game_env':
        fingerprint = a['env_fingerprint']
        if not SHA.fullmatch(fingerprint):
            raise ValueError('invalid environment fingerprint')
        rel = Path(fingerprint)/rel
    elif cat == 'replay_corpus':
        suffix = {'native_replay': '.yrp', 'repaired_copy': '.compat.yrp',
                  'analysis_sidecar': '.yrp.analysis.json', 'evidence_sidecar': '.yrp.evidence.json'}
        rel = rel.parent/(rel.parent.name + suffix[a['source_kind']])
    target = root/LAYOUT[cat]/rel
    if target.resolve() != target or not target.is_relative_to(root):
        raise ValueError('redirected local destination')
    return target


def snapshot_info(path):
    with path.open('rb') as src:
        if src.read(16) != b'SQLite format 3\x00':
            raise sqlite3.DatabaseError('invalid SQLite file header')
    with closing(sqlite3.connect(path.absolute().as_uri() + '?mode=ro&immutable=1', uri=True)) as db:
        db.execute('PRAGMA trusted_schema=OFF')
        if db.execute('PRAGMA quick_check').fetchall() != [('ok',)]:
            raise ValueError('SQLite quick_check failed')
        names = db.execute("SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        counts = {}
        for (name,) in names:
            quoted = '"' + name.replace('"', '""') + '"'
            counts[name] = db.execute('SELECT count(*) FROM ' + quoted).fetchone()[0]
        timestamp = None
        if 'replays' in counts:
            timestamp = db.execute('SELECT max(recorded_at) FROM replays').fetchone()[0]
            if counts['replays'] and (not isinstance(timestamp, (int, float))
                                      or not math.isfinite(timestamp) or timestamp < 0):
                raise ValueError('invalid replay data time')
        return dict(row_counts=counts, latest_replay_at=timestamp, quick_check='ok')


def verify_format(path, a, target):
    if a['category'] == 'daily_backup':
        day = date.fromisoformat(a['backup_at'])
        if target.name != f'bot-{day}.sqlite3.gz':
            raise ValueError('backup date disagrees with publication')
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, suffix='.part', delete=False) as tmp:
            copy = Path(tmp.name)
        try:
            with gzip.open(path, 'rb') as src, copy.open('wb') as dst:
                shutil.copyfileobj(src, dst, BLOCK)
                dst.flush()
                os.fsync(dst.fileno())
            info = snapshot_info(copy)
            # WP3 publishes the archive's civil date, not an exact UTC timestamp.
            latest = info['latest_replay_at']
            end = datetime.combine(day + timedelta(days=1), datetime.min.time(), timezone.utc)
            if latest is not None and latest > (end + timedelta(hours=12)).timestamp():
                raise ValueError('snapshot contains replay data after backup day')
            os.replace(copy, target.with_suffix(''))
            sync_directory(target.parent)
            return dict(backup_at=str(day), **info)
        finally:
            copy.unlink(missing_ok=True)
    if target.suffix in ('.sqlite', '.sqlite3', '.db', '.cdb'):
        return snapshot_info(path)
    return {}


def expose(blob, target):
    target.parent.mkdir(exist_ok=True, parents=True)
    if target.exists() and os.path.samefile(blob, target):
        return
    with tempfile.NamedTemporaryFile(dir=target.parent, suffix='.part', delete=False) as tmp:
        staging = Path(tmp.name)
    try:
        staging.unlink()
        try:
            os.link(blob, staging)
        except OSError:
            with blob.open('rb') as src, staging.open('xb') as dest:
                shutil.copyfileobj(src, dest, BLOCK)
                dest.flush()
                os.fsync(dest.fileno())
        os.replace(staging, target)
        sync_directory(target.parent)
    finally:
        staging.unlink(missing_ok=True)


class Sync:
    def __init__(self, root, remote, *, reuse=(), limit=100, preflight=None):
        self.root = Path(root).expanduser().resolve()
        self.remote, self.reuse, self.limit = remote, reuse, limit
        self.preflight = preflight or (lambda: True)
        self.control = self.root/'.sync'

    def fetch(self, part, a):
        size = a['size_bytes']
        offset = part.stat().st_size if part.exists() else 0
        if offset > size:
            part.unlink()
            offset = 0
        if offset == size and part.exists():
            return
        with self.remote.get('artifacts/' + a['sha256'], offset) as src:
            if src.status == 206:
                expected = f'bytes {offset}-{size-1}/{size}'
                if src.headers.get('Content-Range') != expected:
                    raise ValueError('invalid resumed range')
            elif src.status == 200:
                offset = 0
            else:
                raise ValueError('unexpected artifact response')
            if int(src.headers['Content-Length']) != size-offset:
                raise ValueError('unexpected artifact length')
            with part.open('ab' if offset else 'wb') as dest:
                while chunk := src.read(BLOCK):
                    self.bytes_received += len(chunk)
                    dest.write(chunk)
                dest.flush()
                os.fsync(dest.fileno())

    def materialize(self, a):
        sha, size = a['sha256'], a['size_bytes']
        if not SHA.fullmatch(sha) or type(size) != int or size < 0:
            raise ValueError('invalid object descriptor')
        target = destination(self.root, a)
        blob = self.root/'objects'/sha[:2]/sha
        blob.parent.mkdir(parents=True, exist_ok=True)
        part = blob.with_suffix('.part')
        source = self.index.get(sha)
        if source != blob:
            if source:
                with source.open('rb') as src, part.open('wb') as dst:
                    shutil.copyfileobj(src, dst, BLOCK)
                    dst.flush()
                    os.fsync(dst.fileno())
            else:
                self.fetch(part, a)
            candidate = part
        else:
            candidate = blob
        if candidate.stat().st_size != size:
            raise ValueError('incomplete artifact')
        with candidate.open('rb') as src:
            valid = hashlib.file_digest(src, 'sha256').hexdigest() == sha
        if not valid:
            if candidate == part:
                part.unlink()
            raise ValueError('artifact SHA-256 mismatch')
        info = verify_format(candidate, a, target)
        if candidate == part:
            os.replace(part, blob)
            sync_directory(blob.parent)
        self.index[sha] = blob
        expose(blob, target)
        return info

    def run(self):
        if not self.preflight():
            raise RuntimeError('preflight declined synchronization')
        self.bytes_received = 0
        self.control.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.control/'lock.sqlite3', timeout=0)) as lock:
            lock.execute('BEGIN EXCLUSIVE')
            self.index = inventory([self.root, *self.reuse])
            with closing(sqlite3.connect(self.control/'state.sqlite3')) as db:
                db.executescript("""
                    CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY CHECK(id=1),cursor TEXT,
                        baseline TEXT, generation INTEGER);
                    CREATE TABLE IF NOT EXISTS recovery(id INTEGER PRIMARY KEY CHECK(id=1));
                    CREATE TABLE IF NOT EXISTS archive(logical_key TEXT, sha256 TEXT, artifact TEXT,
                        checks TEXT, server_available INTEGER, seen TEXT, PRIMARY KEY(logical_key,sha256));
                    """)
                try:
                    self.pages(db)
                except HTTPError as error:
                    # A superseded object may no longer exist while its delta is
                    # still retained. Keep this page uncommitted and use the live
                    # baseline on the next run instead of retrying it forever.
                    if error.code == 410:
                        with db:
                            db.execute('INSERT OR IGNORE INTO recovery VALUES (1)')
                    raise
        return dict(downloaded_bytes=self.bytes_received)

    def pages(self, db):
        row = db.execute('SELECT cursor,baseline,generation FROM state WHERE id=1').fetchone()
        cursor, epoch, pin = row or (None, None, None)
        if db.execute('SELECT 1 FROM recovery').fetchone():
            cursor = None
        restarts = 0
        while True:
            if cursor is None:
                cursor, pin = self.remote.baseline()
                epoch = uuid.uuid4().hex
            try:
                page = self.remote.page(cursor, self.limit)
            except HTTPError as exc:
                if exc.code != 410 or restarts >= 3:
                    raise
                cursor = None
                restarts += 1
                continue
            gen = page['generation']
            if pin is not None and gen != pin:
                raise ValueError('generation changed within page sequence')
            more = page['has_more']
            next_cursor = page['next_cursor']
            if not isinstance(next_cursor, str) or not next_cursor or (more and next_cursor == cursor):
                raise ValueError('invalid next cursor')
            with db:
                for event in page['changes']:
                    a, key = event['artifact'], event['logical_key']
                    if a['logical_key'] != key:
                        raise ValueError('inconsistent logical key')
                    if event['op'] == 'upsert':
                        checks = self.materialize(a)
                        db.execute('UPDATE archive SET server_available=0 WHERE logical_key=?', (key,))
                        db.execute('INSERT OR REPLACE INTO archive VALUES (?,?,?,?,1,?)',
                                   (key, a['sha256'], json.dumps(a), json.dumps(checks), epoch))
                    elif event['op'] == 'delete':
                        db.execute('UPDATE archive SET server_available=0 WHERE logical_key=? AND sha256=?',
                                   (key, a['sha256']))
                    else:
                        raise ValueError('unknown operation')
                db.execute('DELETE FROM recovery')
                if epoch and not more:
                    db.execute('UPDATE archive SET server_available=0 WHERE seen IS NOT ?', (epoch,))
                db.execute('INSERT OR REPLACE INTO state VALUES (1,?,?,?)',
                           (next_cursor, epoch if more else None, gen if more else None))
            if not more:
                return
            cursor, pin = next_cursor, gen


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url', required=True)
    p.add_argument('--root', type=Path, default=Path('~/ygo-research'))
    p.add_argument('--reuse-dir', type=Path, action='append', default=[])
    p.add_argument('--local-tunnel', action='store_true')
    p.add_argument('--preflight', metavar='PROGRAM')
    p.add_argument('--limit', type=int, choices=range(1,501), metavar='1..500', default=100)
    args = p.parse_args(argv)
    remote = Remote(args.url, os.environ.get('RESEARCH_TOKEN'), local_tunnel=args.local_tunnel)
    check = (lambda: subprocess.run([args.preflight], timeout=60).returncode == 0) if args.preflight else None
    print(json.dumps(Sync(args.root, remote, reuse=args.reuse_dir, limit=args.limit, preflight=check).run()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
