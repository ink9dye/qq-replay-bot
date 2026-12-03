"""Transactional producer and read-only catalog for research synchronization."""
from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
import re
import shutil
import sqlite3
import stat
import time
import zlib
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .query_evidence import EvidenceArtifact11, EvidenceSection11, envelope_11

CATEGORIES = ('code_baseline', 'daily_backup', 'game_env', 'replay_corpus', 'stats_artifacts')
STATS = ('cache/card-report-200-200-min10.json', 'cache/cards.json', 'cache/cards.md5',
         'cache/matrix-200-200.json', 'cache/roster.json', 'card-equivalence.json',
         'rank-scope-index.json', 'statistics-rank-cache.json')
CODE_EXT = {'.py', '.js', '.css', '.html'}
HEX = re.compile(r'[0-9a-f]{64}')
BACKUP = re.compile(r'bot-(\d{4}-\d{2}-\d{2})\.sqlite3\.gz')
RESERVE = 2 * 1024**3
CHUNK = 256 * 1024
PREVIEW = 32
KEPT_GENERATIONS = 32
APPLICATION_ID = 0x5947524D

DDL = """
CREATE TABLE IF NOT EXISTS generations (
 generation INTEGER PRIMARY KEY, committed INTEGER NOT NULL, head_seq INTEGER NOT NULL,
 manifest TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS objects (
 logical_key TEXT PRIMARY KEY, category TEXT NOT NULL, sha256 TEXT NOT NULL,
 path TEXT NOT NULL, signature TEXT NOT NULL, metadata TEXT NOT NULL,
 backup_at TEXT, replay_at REAL);
CREATE INDEX IF NOT EXISTS objects_sha ON objects(sha256);
CREATE INDEX IF NOT EXISTS objects_category ON objects(category, logical_key);
CREATE TABLE IF NOT EXISTS category_counts (category TEXT PRIMARY KEY, count INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS objects_backup ON objects(backup_at);
CREATE INDEX IF NOT EXISTS objects_replay ON objects(replay_at);
CREATE TABLE IF NOT EXISTS changes (
 seq INTEGER PRIMARY KEY AUTOINCREMENT, generation INTEGER NOT NULL,
 logical_key TEXT NOT NULL, op TEXT NOT NULL, metadata TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS changes_key ON changes(logical_key, seq);
CREATE TABLE IF NOT EXISTS checkpoints (
 scope TEXT PRIMARY KEY, cursor TEXT NOT NULL, complete INTEGER NOT NULL,
 watermark TEXT, ceiling INTEGER);
CREATE TABLE IF NOT EXISTS retained (
 sha256 TEXT PRIMARY KEY, content BLOB NOT NULL, last_used INTEGER NOT NULL);
"""


class Deferred(Exception):
    """Retry from the last durable checkpoint."""


class TimeBudget(Exception):
    pass


@dataclass(frozen=True)
class Source:
    path: Path
    kind: str
    version: str | None = None
    env_role: str | None = None
    replay_digest: str | None = None
    replay_class: str | None = None
    replay_at: float | None = None
    backup_at: str | None = None
    original: Path | None = None


def readonly(path):
    db = sqlite3.connect(Path(path).absolute().as_uri() + '?mode=ro', uri=True, timeout=0.25)
    db.row_factory = sqlite3.Row
    return db


def _plain(path):
    # Reject symlinks, junctions and redirected parent directories.
    return path.resolve() == path.absolute() and not path.is_symlink()


def _signature(st):
    return str((st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns))


def _backup_complete(stream, check):
    # backup.sh writes the final filename directly. Gzip EOF validates CRC and ISIZE.
    stream.seek(0)
    try:
        with gzip.GzipFile(fileobj=stream) as payload:
            header = payload.read(100)
            if len(header) != 100 or not header.startswith(b'SQLite format 3\0'):
                return False
            page = int.from_bytes(header[16:18], 'big')
            page = 65536 if page == 1 else page
            if not (512 <= page <= 65536 and page & (page - 1) == 0):
                return False
            size = len(header)
            while block := payload.read(CHUNK):
                check()
                size += len(block)
            pages = int.from_bytes(header[28:32], 'big')
            trusted_size = pages and header[24:28] == header[92:96]
            return size >= page and size % page == 0 and (not trusted_size or size == pages * page)
    except (gzip.BadGzipFile, EOFError, zlib.error):
        return False


def _measure(path, check, *, code=False, backup=False, capture=0):
    if not _plain(path):
        return None
    try:
        st = path.stat()
        if not stat.S_ISREG(st.st_mode) or (not st.st_size and not code):
            return None
        with path.open('rb') as stream:
            identity = _signature(st)
            opened = os.fstat(stream.fileno())
            if (not os.path.samestat(opened, st) or opened.st_size != st.st_size
                    or opened.st_mtime_ns != st.st_mtime_ns):
                raise Deferred('source_changed')
            sha, lf = hashlib.sha256(), hashlib.sha256()
            content = bytearray() if 0 < st.st_size <= capture else None
            tail = b''
            while block := stream.read(CHUNK):
                check()
                sha.update(block)
                if content is not None:
                    content.extend(block)
                if code:
                    block = tail + block
                    tail = b'\r' if block.endswith(b'\r') else b''
                    lf.update(block[:len(block)-len(tail)].replace(b'\r\n', b'\n'))
            lf.update(tail)
            complete = not backup or _backup_complete(stream, check)
            if (_signature(opened) != _signature(os.fstat(stream.fileno())) or not _plain(path)
                    or identity != _signature(path.stat())):
                raise Deferred('source_changed')
            if complete:
                return (sha.hexdigest(), lf.hexdigest() if code else None, st.st_size,
                        identity, content)
    except FileNotFoundError:
        return None


def _json(path, limit=1024 * 1024):
    if not _plain(path):
        return {}
    try:
        with path.open('rb') as f:
            raw = f.read(limit + 1)
        if len(raw) <= limit:
            value = json.loads(raw)
            return value if isinstance(value, dict) else {}
    except (FileNotFoundError, ValueError, UnicodeError):
        pass
    return {}


def _accepted_reports(record):
    acceptance = record.get('acceptance')
    final = record.get('verification')
    if acceptance == 'native_playback':
        reports = [final]
    elif acceptance is None and isinstance(record.get('reference'), dict):
        reports = [record['reference'].get('report'), record.get('translation'), final]
    else:
        return False
    for report in reports:
        if (not isinstance(report, dict) or report.get('playback') not in ('completed', 'responses_exhausted')
                or type(report.get('responses_consumed')) is not int or report['responses_consumed'] < 0
                or type(report.get('responses_total')) is not int
                or report['responses_consumed'] != report['responses_total']
                or not HEX.fullmatch(str(report.get('semantic_sha256')))
                or not HEX.fullmatch(str(report.get('trace_sha256')))):
            return False
    return (all(r['playback'] == final['playback'] and r['semantic_sha256'] == final['semantic_sha256']
                for r in reports) and (len(reports) == 1 or reports[1]['trace_sha256'] == final['trace_sha256']))


def _compat_proof(source, data, native):
    if not native or native['path'] != str(source.original) or not _plain(source.original):
        return None
    try:
        if native['signature'] != _signature(source.original.stat()):
            return None
    except FileNotFoundError:
        return None
    original_sha = native['sha256']
    cache = data / 'replay-compat'
    record = _json(cache / 'results' / (original_sha + '.json'))
    if (record.get('status') != 'repaired' or record.get('digest') != original_sha
            or not _accepted_reports(record)
            or not isinstance(record.get('dependencies'), dict) or not record['dependencies']
            or not HEX.fullmatch(str(record.get('target_version')))
            or not HEX.fullmatch(str(record.get('engine')))
            or not record.get('tool') or not HEX.fullmatch(str(record.get('copy_sha256')))):
        return None
    return cache / 'copies' / (original_sha + '.yrp'), record


def _encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def _snapshot(db, generation=None):
    query = 'SELECT * FROM generations WHERE committed=1'
    if generation is None:
        row = db.execute(query + ' ORDER BY generation DESC LIMIT 1').fetchone()
    else:
        row = db.execute(query + ' AND generation=?', (generation,)).fetchone()
    if row is None:
        raise LookupError('unpublished generation')
    return row


class ManifestReader:
    """Each operation owns a mode=ro read transaction. Pages pin a committed head."""
    def __init__(self, path):
        self.path = Path(path)

    @contextmanager
    def _read(self):
        with closing(readonly(self.path)) as db:
            db.execute('BEGIN')
            yield db

    def get_env_manifest(self, generation=None):
        with self._read() as db:
            return json.loads(_snapshot(db, generation)['manifest'])

    def get_changes(self, cursor=0, limit=100, *, generation=None):
        if type(cursor) is not int or cursor < 0 or type(limit) is not int or not 1 <= limit <= 500:
            raise ValueError('invalid change page')
        with self._read() as db:
            snap = _snapshot(db, generation)
            if cursor > snap['head_seq']:
                raise ValueError('cursor beyond generation')
            rows = db.execute('SELECT * FROM changes WHERE seq>? AND seq<=? ORDER BY seq LIMIT ?',
                              (cursor, snap['head_seq'], limit))
            events = [dict(seq=r['seq'], generation=r['generation'], op=r['op'],
                           logical_key=r['logical_key'], artifact=json.loads(r['metadata'])) for r in rows]
            end = events[-1]['seq'] if events else cursor
            return dict(generation=snap['generation'], head_seq=snap['head_seq'], changes=events,
                        next_cursor=end, has_more=end < snap['head_seq'])

    def get_objects(self, after='', limit=100, *, generation=None):
        if not isinstance(after, str) or type(limit) is not int or not 1 <= limit <= 500:
            raise ValueError('invalid baseline page')
        with self._read() as db:
            snap = _snapshot(db, generation)
            if snap['generation'] == _snapshot(db)['generation']:
                rows = db.execute('SELECT metadata FROM objects WHERE logical_key>? ORDER BY logical_key LIMIT ?',
                                  (after, limit+1))
            else:
                rows = db.execute("""SELECT c.metadata FROM changes c WHERE c.logical_key>?
                    AND c.seq=(SELECT max(h.seq) FROM changes h
                        WHERE h.logical_key=c.logical_key AND h.seq<=?)
                    AND c.op='upsert' ORDER BY c.logical_key LIMIT ?""", (after, snap['head_seq'], limit+1))
            objects = [json.loads(r[0]) for r in rows]
            return dict(generation=snap['generation'], head_seq=snap['head_seq'], artifacts=objects[:limit],
                        next_key=objects[limit-1]['logical_key'] if len(objects)>limit else None)

    def locate(self, sha256):
        """Internal WP4 candidates. The consumer must verify opened bytes before serving."""
        if not HEX.fullmatch(sha256):
            raise ValueError('invalid sha256')
        with self._read() as db:
            _snapshot(db)
            paths = db.execute('SELECT path FROM objects WHERE sha256=?', (sha256,))
            retained = db.execute('SELECT content FROM retained WHERE sha256=?', (sha256,)).fetchone()
            return dict(paths=[row[0] for row in paths], retained=retained[0] if retained else None)

class ResearchManifest:
    def __init__(self, root, *, data_dir=None, replay_dir=None, catalog=None,
                 min_free_bytes=RESERVE, max_retained_mutable_bytes=0,
                 resource_guard=None, free_bytes=None, clock=time.time, monotonic=time.monotonic):
        self.root = Path(root).absolute()
        self.data = Path(data_dir or self.root / 'data').absolute()
        self.replays = Path(replay_dir or self.data / 'replays').absolute()
        self.path = Path(catalog or self.data / 'research-manifest/catalog.sqlite3')
        if min(min_free_bytes, max_retained_mutable_bytes) < 0:
            raise ValueError('negative byte budget')
        self.reserve = min_free_bytes
        self.retain = max_retained_mutable_bytes
        self.guard = resource_guard or (lambda: '')
        self.free = free_bytes or (lambda path: shutil.disk_usage(path).free)
        self.clock, self.monotonic = clock, monotonic

    def _guard(self, extra=0):
        reason = self.guard()
        if reason:
            raise Deferred(str(reason))
        probe = self.path.absolute().parent
        while not probe.exists():
            probe = probe.parent
        if self.free(probe) < self.reserve + extra:
            raise Deferred('disk_space')

    def _connect(self):
        path = self.path.absolute()
        if not _plain(path) or path == self.data / 'bot.sqlite3':
            raise ValueError('catalog must use a dedicated file')
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path, timeout=0.25)
        try:
            db.row_factory = sqlite3.Row
            # The rollback journal permits mode=ro on a read-only directory even
            # when no writer is alive. Reserve the write lock without spilling
            # uncommitted pages (which would take an early EXCLUSIVE lock).
            db.execute('PRAGMA cache_spill=OFF')
            db.execute('BEGIN IMMEDIATE')
            identity = db.execute('PRAGMA application_id').fetchone()[0]
            if identity != APPLICATION_ID:
                if identity or db.execute('SELECT 1 FROM sqlite_schema LIMIT 1').fetchone():
                    raise ValueError('catalog file belongs to another application')
                for statement in DDL.split(';'):
                    if statement.strip():
                        db.execute(statement)
                db.execute(f'PRAGMA application_id={APPLICATION_ID}')
                # A separate committed empty schema is readable during first publication.
                db.commit()
                db.execute('BEGIN IMMEDIATE')
            return db
        except BaseException:
            db.close()
            raise

    def _indexed(self, index, after, ceiling, check):
        prefix = 'replay_corpus/'
        if after >= 'stats_artifacts/':
            return
        start = int(after[len(prefix):].split('/')[0]) if after.startswith(prefix) else 0
        while True:
            check()
            rows = index.execute("""SELECT id,digest,rel_path,recorded_at FROM replays
                WHERE id>=? AND id<=? ORDER BY id LIMIT 32""", (start, ceiling)).fetchall()
            if not rows:
                return
            for row in rows:
                n, digest, rel, recorded = row
                base = f'{prefix}{n:020d}/'
                rel = Path(rel)
                valid = (rel.suffix.lower() == '.yrp' and not rel.is_absolute()
                         and not rel.drive and '..' not in rel.parts and isinstance(digest, str)
                         and bool(digest.strip()) and _plain(self.replays)
                         and not self.replays.is_relative_to(self.data / 'replay-compat'))
                raw = self.replays / rel
                valid = valid and not raw.is_relative_to(self.data / 'replay-compat')
                for suffix, kind in (('.analysis.json', 'analysis_sidecar'),
                                     ('.evidence.json', 'evidence_sidecar'),
                                     ('', 'native_replay'), ('', 'repaired_copy')):
                    key = base + kind
                    if key <= after:
                        continue
                    source = None
                    if valid:
                        repaired = kind == 'repaired_copy'
                        source = Source(Path(str(raw) + suffix), kind, replay_digest=digest,
                                        replay_class='compat_repaired' if repaired else 'native_replay',
                                        replay_at=recorded if kind == 'native_replay' else None,
                                        original=raw if repaired else None)
                    yield key, source
            start = rows[-1]['id'] + 1

    def _automatic(self, index, after, ceiling, check):
        folder = self.data / 'backup'
        if after < 'replay_corpus/' and _plain(folder) and folder.is_dir():
            backups = []
            for path in folder.iterdir():
                check()
                match = BACKUP.fullmatch(path.name)
                if match:
                    try:
                        day = date.fromisoformat(match[1]).isoformat()
                    except ValueError:
                        continue
                    backups.append((path, day))
            for path, day in sorted(backups):
                key = 'daily_backup/' + path.name
                if key > after:
                    yield key, Source(path, 'completed_gzip_backup', backup_at=day)
        yield from self._indexed(index, after, ceiling, check)
        for rel in STATS:
            key = 'stats_artifacts/' + rel
            if key > after:
                yield key, Source(self.data / rel, 'published_statistics')

    def _inspect(self, key, src, old, check, native=None):
        if src is None:
            return None
        category = key.split('/', 1)[0]
        kinds = {'code_baseline': ('deployed_code',), 'game_env': ('registered_environment',),
                 'daily_backup': ('completed_gzip_backup',), 'stats_artifacts': ('published_statistics',),
                 'replay_corpus': ('native_replay', 'analysis_sidecar', 'evidence_sidecar', 'repaired_copy')}
        if src.kind not in kinds.get(category, ()):
            raise ValueError('unrecognized source kind')
        path, proof = src.path, None
        immutable = src.kind in ('completed_gzip_backup', 'native_replay', 'repaired_copy')
        if src.kind == 'repaired_copy':
            result = _compat_proof(src, self.data, native)
            if not result:
                return None
            path, proof = result
        try:
            st = path.stat()
        except FileNotFoundError:
            return None
        if not _plain(path) or not stat.S_ISREG(st.st_mode):
            return None
        capture = min(self.retain, 1024**2) if category in ('stats_artifacts', 'code_baseline') else 0
        signature = _signature(st)
        if (immutable and os.name != 'nt' and old and old['path'] == str(path)
                and old['signature'] == signature):
            previous = json.loads(old['metadata'])
            sha, lf, size, content = previous['sha256'], previous['lf_sha256'], previous['size_bytes'], None
        else:
            measured = _measure(path, check, code=category == 'code_baseline',
                                backup=category == 'daily_backup', capture=capture)
            if measured is None:
                return None
            sha, lf, size, signature, content = measured
        if proof and sha != proof['copy_sha256']:
            return None
        meta = dict(logical_key=key, category=category, source_kind=src.kind, sha256=sha,
                    lf_sha256=lf, size_bytes=size, mutability='immutable' if immutable else 'mutable',
                    version=src.version, env_role=src.env_role, env_fingerprint=proof['target_version'] if proof else None,
                    replay_digest=src.replay_digest, replay_class=src.replay_class,
                    backup_at=src.backup_at, replay_at=src.replay_at)
        meta['env_fingerprint_scheme'] = ('repair_target_version' if proof else
                                          'relative_path_sha256_v1' if category == 'game_env' else None)
        return meta, str(path), signature, content

    def _trim(self, db, budget):
        total = db.execute('SELECT coalesce(sum(length(content)),0) FROM retained').fetchone()[0]
        while total > budget:
            sha, size = db.execute('SELECT sha256,length(content) FROM retained ORDER BY last_used,sha256 LIMIT 1').fetchone()
            db.execute('DELETE FROM retained WHERE sha256=?', (sha,))
            total -= size

    def _apply(self, db, generation, key, old, item):
        delta = 0
        if item is None:
            if old is None:
                return 0
            delta = -1
            encoded, op = old['metadata'], 'delete'
            db.execute('DELETE FROM objects WHERE logical_key=?', (key,))
        else:
            meta, path, signature, content = item
            encoded, op = _encode(meta), 'upsert'
            unchanged = old and encoded == old['metadata']
            delta = int(old is None)
            if not unchanged and content is not None and not db.execute('SELECT 1 FROM retained WHERE sha256=?', (meta['sha256'],)).fetchone():
                self._guard(len(content))
                self._trim(db, self.retain - len(content))
                db.execute('INSERT INTO retained VALUES (?,?,?)', (meta['sha256'], content, generation))
            if unchanged and path == old['path'] and signature == old['signature']:
                return 0
            db.execute('INSERT OR REPLACE INTO objects VALUES (?,?,?,?,?,?,?,?)',
                       (key, meta['category'], meta['sha256'], path, signature, encoded,
                        meta['backup_at'], meta['replay_at']))
            if unchanged:
                return 0
        if delta:
            db.execute('''INSERT INTO category_counts VALUES (?,?) ON CONFLICT(category)
                          DO UPDATE SET count=count+excluded.count''', (key.split('/', 1)[0], delta))
        db.execute('INSERT INTO changes(generation,logical_key,op,metadata) VALUES (?,?,?,?)',
                   (generation, key, op, encoded))
        return 1

    def _publish(self, db, generation, before_commit):
        head = db.execute('SELECT coalesce(max(seq),0) FROM changes').fetchone()[0]
        last_backup = db.execute('SELECT max(backup_at) FROM objects').fetchone()[0]
        replay_at = db.execute('SELECT max(replay_at) FROM objects').fetchone()[0]
        counts = dict.fromkeys(CATEGORIES, 0)
        counts.update(db.execute('SELECT category,count FROM category_counts'))
        state = db.execute("SELECT * FROM checkpoints WHERE scope='scan'").fetchone()
        coverage = dict(scan_categories=['daily_backup', 'replay_corpus', 'stats_artifacts'],
                        coverage_complete=bool(state and state['complete']),
                        coverage_watermark=state['watermark'] if state else None)
        preview = [json.loads(r[0]) for r in db.execute(
            'SELECT metadata FROM objects ORDER BY logical_key LIMIT ?', (PREVIEW,))]
        payload = dict(generation=generation, head_seq=head, latest_backup_at=last_backup,
                       replay_watermark=replay_at, coverage=coverage, categories=counts,
                       artifacts=preview, next_key=preview[-1]['logical_key'] if sum(counts.values()) > PREVIEW else None)
        ref = f'catalog-{generation}'
        env = envelope_11('research_sync_manifest', {'manifest': EvidenceSection11(payload, artifact_ref=ref)},
                          [EvidenceArtifact11(artifact_ref=ref, source='research_manifest',
                                              built_at=self.clock())], [], {'logical_kind': 'research_sync_manifest'})
        db.execute('INSERT INTO generations VALUES (?,1,?,?)', (generation, head, _encode(env)))
        db.execute('DELETE FROM generations WHERE generation<=?', (generation - KEPT_GENERATIONS,))
        if before_commit:
            before_commit()
        self._guard()

    def scan(self, *, budget_items=32, budget_seconds=5, before_commit=None):
        return self._run(None, budget_items, budget_seconds, before_commit)

    def register_version(self, version, *, environment=False, env_role='production', env_dir=None,
                         budget_items=100000, budget_seconds=300, before_commit=None):
        if not isinstance(version, str) or not version.strip():
            raise ValueError('explicit version required')
        if env_role not in ('production', 'compat_target'):
            raise ValueError('unknown environment role')
        request = (version, environment, env_role, env_dir)
        return self._run(request, budget_items, budget_seconds, before_commit)

    def _run(self, request, budget_items, budget_seconds, before_commit):
        if (type(budget_items) is not int or budget_items < 0 or not math.isfinite(budget_seconds)
                or budget_seconds < 0):
            raise ValueError('invalid work budget')
        deadline = self.monotonic() + budget_seconds

        def check():
            self._guard()
            if self.monotonic() >= deadline:
                raise TimeBudget

        try:
            check()
            if not budget_items:
                raise Deferred('item_budget')
            with closing(self._connect()) as db, db:
                check()
                self._trim(db, self.retain)
                previous = db.execute('SELECT coalesce(max(generation),0) FROM generations WHERE committed=1').fetchone()[0]
                generation = previous + 1
                if request:
                    count, events = self._version(db, generation, request, budget_items, check)
                    publish = bool(events)
                else:
                    count, events, publish = self._page(db, generation, budget_items, check)
                if publish or not previous:
                    self._publish(db, generation, before_commit)
                self._guard()
                return dict(status='published' if publish or not previous else 'unchanged',
                            generation=generation if publish or not previous else previous,
                            processed=count, changes=events)
        except (Deferred, TimeBudget) as exc:
            return dict(status='deferred', reason=str(exc) or 'time_budget', processed=0, changes=0)
        except sqlite3.OperationalError as exc:
            if getattr(exc, 'sqlite_errorcode', None) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED, sqlite3.SQLITE_FULL):
                return dict(status='deferred', reason=exc.sqlite_errorname, processed=0, changes=0)
            raise

    def _page(self, db, generation, limit, check):
        state = db.execute("SELECT * FROM checkpoints WHERE scope='scan'").fetchone()
        after = state['cursor'] if state else ''
        complete = bool(state and state['complete'])
        watermark = state['watermark'] if state else None
        ceiling = state['ceiling'] if state else None
        if not (self.data / 'bot.sqlite3').is_file():
            raise Deferred('replay_index_missing')
        done = False
        count = events = 0
        with closing(readonly(self.data / 'bot.sqlite3')) as index:
            if ceiling is None:
                ceiling = index.execute('SELECT coalesce(max(id),0) FROM replays').fetchone()[0]
            sources = self._automatic(index, after, ceiling, check)
            # Seek separately for old keys. A live cursor on a table we modify could skip rows.
            old_key = None
            try:
                candidate = next(sources, None)
                while count < limit:
                    check()
                    if old_key is None:
                        # Three index seeks avoid sorting the entire published replay catalog.
                        for category in ('daily_backup', 'replay_corpus', 'stats_artifacts'):
                            if after >= category + '0':
                                continue
                            old_key = db.execute("""SELECT logical_key FROM objects
                                WHERE category=? AND logical_key>? ORDER BY logical_key LIMIT 1""",
                                (category, after)).fetchone()
                            if old_key:
                                break
                    if old_key is None and candidate is None:
                        done = True
                        break
                    if candidate and (not old_key or candidate[0] <= old_key[0]):
                        key, src = candidate
                    else:
                        key, src = old_key[0], None
                    old = db.execute('SELECT * FROM objects WHERE logical_key=?', (key,)).fetchone()
                    native = None
                    if src and src.kind == 'repaired_copy':
                        native_key = key.rsplit('/', 1)[0] + '/native_replay'
                        native = db.execute('SELECT * FROM objects WHERE logical_key=?', (native_key,)).fetchone()
                    item = self._inspect(key, src, old, check, native)
                    events += self._apply(db, generation, key, old, item)
                    count += 1
                    after = key
                    if not complete:
                        watermark = key
                    if old_key and old_key[0] == key:
                        old_key = None
                    if candidate and candidate[0] == key:
                        candidate = next(sources, None)
            except TimeBudget:
                if not count:
                    raise
        was_complete = complete
        complete |= done
        db.execute("INSERT OR REPLACE INTO checkpoints VALUES ('scan',?,?,?,?)",
                   ('' if done else after, complete, watermark, None if done else ceiling))
        return count, events, bool(events or (not was_complete and (count or done)))

    def _version(self, db, generation, request, limit, check):
        version, environment, role, folder = request
        capture = None
        if environment:
            directory = Path(folder or self.root / 'ygopro').absolute()
            production = self.root / 'ygopro'
            compat = self.data / 'replay-compat/environments'
            if (not _plain(directory) or (role == 'production' and directory != production)
                    or (role == 'compat_target' and directory.parent != compat)):
                raise ValueError('environment path does not match declared role')
            if role == 'compat_target':
                capture = _json(directory / 'manifest.json', limit=32 * 1024**2)
                if (not HEX.fullmatch(version) or capture.get('version') != version
                        or directory.name != 'target-' + version):
                    raise ValueError('compat target does not match its capture manifest')
            prefix = 'game_env/' + role + '/'
            paths = {'cards.cdb': directory / 'cards.cdb',
                     'ocgcore.so': self.root / 'runtime/ocgcore.so' if role == 'production' else directory / 'ocgcore.so'}
            for sub, pattern in (('expansions', '*.cdb'), ('script', '*.lua'), ('expansions/script', '*.lua')):
                for path in (directory / sub).glob(pattern):
                    check()
                    paths[path.relative_to(directory).as_posix()] = path
                    if len(paths) > limit:
                        raise Deferred('version_item_budget')
            if not any(key.endswith('.lua') for key in paths):
                raise ValueError('environment scripts missing')
        else:
            prefix = 'code_baseline/'
            paths = {'retention_policy.py': self.root / 'retention_policy.py'}
            for directory, folders, files in os.walk(self.root / 'bot', onerror=_raise_oserror):
                folders[:] = [d for d in folders if not d.startswith(('.', '__'))]
                for name in files:
                    check()
                    path = Path(directory) / name
                    if path.suffix in CODE_EXT and not name.startswith('.'):
                        paths[path.relative_to(self.root).as_posix()] = path
                        if len(paths) > limit:
                            raise Deferred('version_item_budget')
            if len(paths) == 1:
                raise ValueError('code baseline missing')
        old = {r['logical_key']: r for r in db.execute(
            'SELECT * FROM objects WHERE logical_key>=? AND logical_key<?', (prefix, prefix[:-1]+'0'))}
        keys = sorted(set(old) | {prefix + rel for rel in paths})
        if len(keys) > limit:
            raise Deferred('version_item_budget')
        # No partial environment becomes visible. Hash path/digest pairs in relative-path order.
        fingerprint = hashlib.sha256()
        events = 0
        for key in keys:
            check()
            rel = key[len(prefix):]
            item = None
            if rel in paths:
                source = Source(paths[rel], 'registered_environment' if environment else 'deployed_code',
                                version, role if environment else None)
                item = self._inspect(key, source, old.get(key), check)
                if item is None:
                    raise ValueError('missing or redirected version input: ' + rel)
                if environment:
                    fingerprint.update(_encode([rel, item[0]['sha256']]).encode() + b'\n')
                    # Stage verified metadata only until the combination is known.
                    paths[rel] = item
            if not environment:
                events += self._apply(db, generation, key, old.get(key), item)
        if environment:
            if capture is not None:
                databases = {rel: item[0]['sha256'] for rel, item in paths.items() if rel.endswith('.cdb')}
                scripts = {}
                # The capture producer gives expansion scripts precedence by basename.
                for directory in ('script', 'expansions/script'):
                    for rel, item in paths.items():
                        if rel.rpartition('/')[0] == directory:
                            scripts[rel.rpartition('/')[2]] = item[0]['sha256']
                if (capture.get('engine') != paths['ocgcore.so'][0]['sha256']
                        or capture.get('scripts') != scripts or capture.get('databases') != databases):
                    raise ValueError('compat target bytes disagree with capture manifest')
            for key in keys:
                check()
                item = paths.get(key[len(prefix):])
                if item:
                    # All members must still belong to the same observed publication.
                    if not _plain(Path(item[1])) or _signature(Path(item[1]).stat()) != item[2]:
                        raise Deferred('environment_changed')
                    item[0]['env_fingerprint'] = fingerprint.hexdigest()
                events += self._apply(db, generation, key, old.get(key), item)
        return len(keys), events


def _raise_oserror(error):
    raise error
