"""Serve committed WP3 publications. Configure under config.json / replay_api.

research_tokens maps SHA-256(token) to a list of scopes. Use distinct high-entropy
bearers. research_tls_proxies lists trusted proxy peer IPs (the proxy must replace
X-Forwarded-Proto). research_local_tunnel explicitly trusts a loopback tunnel.
A process restart invalidates cursors and clients safely acquire a fresh baseline.
"""
import base64
import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import sqlite3
import stat
import time
from contextlib import closing, contextmanager
from pathlib import Path
from urllib.parse import parse_qs

from . import research_manifest as rm
from .replay_api import RateLimiter

PREFIX = '/replay-api/'
MANIFEST = PREFIX + 'env-manifest'
CHANGES = PREFIX + 'changes'
ARTIFACTS = PREFIX + 'artifacts/'
SENSITIVE = {'daily_backup': 'research:backup', 'code_baseline': 'research:code'}
BLOCK = 65536


class Failure(Exception):
    def __init__(self, status, **fields):
        self.status = status
        self.body = dict(ok=False, error={400: 'bad_request', 401: 'unauthorized',
                         403: 'forbidden', 410: 'gone', 429: 'busy',
                         503: 'unavailable'}[status], **fields)


def expired():
    return Failure(410, resync_required=True, manifest_path=MANIFEST)


class ResearchSync:
    def __init__(self, root, data, replays, settings, *, guard=None, clock=time.monotonic):
        self.root, self.data, self.replays = map(Path, (root, data, replays))
        self.catalog = self.data / 'research-manifest/catalog.sqlite3'
        self.settings = settings
        self.guard = guard or self.resource_busy
        rate = int(settings.get('research_rate_bytes', 62500))
        self.limiter = RateLimiter(rate, rate, clock)
        self.key = secrets.token_bytes(32)

    def resource_busy(self):
        marker = self.settings.get('research_busy_file')
        max_load = self.settings.get('research_max_load')
        return ((marker and Path(marker).exists()) or
                (max_load is not None and hasattr(os, 'getloadavg') and os.getloadavg()[0] > max_load))

    def authorize(self, handler):
        peer = ipaddress.ip_address(handler.client_address[0])
        tunnel = peer.is_loopback and self.settings.get('research_local_tunnel') is True
        proxy = (str(peer) in self.settings.get('research_tls_proxies', ())
                 and handler.headers.get('X-Forwarded-Proto') == 'https')
        if not (tunnel or proxy):
            raise Failure(403)
        auth = handler.headers.get('Authorization', '')
        token = auth[7:] if auth.lower().startswith('bearer ') else ''
        if not token or token.startswith('wt_'):
            raise Failure(401)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        scopes = self.settings.get('research_tokens', {}).get(token_hash)
        if not isinstance(scopes, list):
            raise Failure(401)
        if 'research:read' not in scopes:
            raise Failure(403)
        categories = [c for c in rm.CATEGORIES if c not in SENSITIVE or SENSITIVE[c] in scopes]
        return categories, (token_hash + '/'.join(categories)).encode()

    def cursor(self, audience, mode, gen, position):
        raw = json.dumps([mode, gen, position], separators=(',', ':')).encode()
        mac = hmac.digest(self.key, audience + raw, 'sha256')
        return base64.urlsafe_b64encode(mac + raw).rstrip(b'=').decode()

    def decode(self, audience, cursor):
        if not re.fullmatch('[A-Za-z0-9_-]{48,4096}', cursor):
            raise Failure(400)
        try:
            value = base64.urlsafe_b64decode(cursor + '=' * (-len(cursor) % 4))
        except ValueError:
            raise Failure(400)
        if base64.urlsafe_b64encode(value).rstrip(b'=').decode() != cursor:
            raise Failure(400)
        raw = value[32:]
        if not hmac.compare_digest(value[:32], hmac.digest(self.key, audience + raw, 'sha256')):
            raise expired()
        return json.loads(raw)

    @contextmanager
    def publication(self):
        with closing(rm.readonly(self.catalog)) as db:
            db.execute('BEGIN')
            if db.execute('PRAGMA application_id').fetchone()[0] != rm.APPLICATION_ID:
                raise Failure(503)
            yield db, rm._snapshot(db)

    @staticmethod
    def objects(db, cats, after, limit):
        items = []
        for cat in cats:  # WP3 category order matches the logical-key prefixes.
            if after >= cat + '0':
                continue
            rows = db.execute("""SELECT metadata FROM objects WHERE category=? AND logical_key>?
                ORDER BY logical_key LIMIT ?""", (cat, after, limit-len(items)))
            items.extend(json.loads(r[0]) for r in rows)
            if len(items) == limit:
                break
        return items

    def manifest(self, db, snap, cats, audience):
        env = json.loads(snap['manifest'])
        data = env['data']['manifest']['data']
        if 'daily_backup' not in cats:
            data['latest_backup_at'] = None
        for name in SENSITIVE.keys() - set(cats):
            data['categories'][name] = 0
        watermark = data['coverage']['coverage_watermark']
        if watermark and watermark.split('/')[0] not in cats:
            data['coverage']['coverage_watermark'] = None
        preview = self.objects(db, cats, '', rm.PREVIEW + 1)
        data['artifacts'] = preview[:rm.PREVIEW]
        data['next_key'] = preview[-2]['logical_key'] if len(preview) > rm.PREVIEW else None
        cursor = self.cursor(audience, 'baseline', snap['generation'], '')
        return env, {'X-Research-Cursor': cursor}

    def page(self, db, current, cats, audience, query):
        try:
            params = parse_qs(query, keep_blank_values=True, strict_parsing=True, max_num_fields=2)
        except ValueError:
            raise Failure(400)
        if (set(params) - {'limit', 'cursor'} or 'cursor' not in params
                or any(len(v) != 1 for v in params.values())):
            raise Failure(400)
        size = params.get('limit', ['100'])[0]
        if not re.fullmatch('[1-9][0-9]{0,2}', size) or int(size) > 500:
            raise Failure(400)
        n = int(size)
        mode, generation, pos = self.decode(audience, params['cursor'][0])
        try:
            anchor = rm._snapshot(db, generation)
        except LookupError:
            raise expired()
        snap = current if mode == 'poll' else anchor
        gen, head = snap['generation'], snap['head_seq']
        if mode == 'baseline':
            marks = ','.join('?' for _ in cats)
            if gen == current['generation']:
                items = self.objects(db, cats, pos, n+1)
            else:
                # WP3 retains all changes. After external compaction we can only
                # reconstruct historical keysets when the entire prefix survives.
                count = db.execute('SELECT count(*) FROM changes WHERE seq<=?', (head,)).fetchone()[0]
                if count != head:
                    raise expired()
                rows = db.execute(f'''SELECT c.metadata FROM changes c WHERE c.logical_key>?
                    AND c.seq=(SELECT max(h.seq) FROM changes h WHERE h.logical_key=c.logical_key
                    AND h.seq<=?) AND c.op='upsert' AND json_extract(c.metadata,'$.category')
                    IN ({marks}) ORDER BY c.logical_key LIMIT ?''', (pos, head, *cats, n+1))
                items = [json.loads(r[0]) for r in rows]
            more = len(items) > n
            events = [dict(op='upsert', logical_key=a['logical_key'], artifact=a) for a in items[:n]]
            end = items[n-1]['logical_key'] if more else head
        else:
            if pos > head:
                raise expired()
            rows = list(db.execute('SELECT * FROM changes WHERE seq>? AND seq<=? ORDER BY seq LIMIT ?',
                                   (pos, head, n)))
            if len(rows) != min(n, head-pos) or any(r['seq'] != pos+i for i,r in enumerate(rows, 1)):
                raise expired()
            events = []
            for row in rows:
                a = json.loads(row['metadata'])
                if a['category'] in cats:
                    events.append(dict(seq=row['seq'], op=row['op'], logical_key=row['logical_key'], artifact=a))
            end = pos + len(rows)
            more = end < head
        next_mode = ('baseline' if mode == 'baseline' else 'delta') if more else 'poll'
        return dict(generation=gen, head_seq=head, changes=events, has_more=more,
                    next_cursor=self.cursor(audience, next_mode, gen, end))

    def allowed(self, path, category):
        roots = {
            'code_baseline': (self.root/'bot', self.root/'retention_policy.py'),
            'daily_backup': (self.data/'backup',),
            'game_env': (self.root/'ygopro', self.root/'runtime/ocgcore.so', self.data/'replay-compat/environments'),
            'replay_corpus': (self.replays, self.data/'replay-compat/copies'),
            'stats_artifacts': tuple(self.data/rel for rel in rm.STATS),
        }
        if not path.is_absolute() or '..' in path.parts or path.resolve(strict=True) != path:
            return False
        return any(path.is_relative_to(root) for root in roots[category])

    @staticmethod
    def open_regular(path):
        if os.name != 'posix':
            return path.open('rb')
        # Resolve every component relative to an already opened directory. A
        # concurrent symlink swap must never redirect an open outside the root.
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        parent = os.open(path.anchor, flags)
        try:
            for part in path.parts[1:-1]:
                child = os.open(part, flags, dir_fd=parent)
                os.close(parent)
                parent = child
            fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
            return os.fdopen(fd, 'rb')
        finally:
            os.close(parent)

    def locate(self, db, sha, cats):
        rows = db.execute("SELECT category,path,json_extract(metadata,'$.size_bytes') AS size FROM objects WHERE sha256=?", (sha,))
        authorized = False
        for row in rows:
            cat = row['category']
            if cat not in cats:
                continue
            authorized = True
            path = Path(row['path'])
            try:
                if not self.allowed(path, cat):
                    continue
                before = path.stat()
                if not stat.S_ISREG(before.st_mode) or before.st_size != row['size']:
                    continue
                file = self.open_regular(path)
                try:
                    if (os.path.samestat(before, os.fstat(file.fileno()))
                            and self.allowed(path, cat) and os.path.samestat(before, path.stat())):
                        return file, before.st_size
                except BaseException:
                    file.close()
                    raise
                file.close()
            except (OSError, RuntimeError):
                continue
        if not authorized:
            # Unknown and inaccessible digests have identical responses.
            marks = ','.join('?' for _ in cats)
            prior = db.execute(f"""SELECT 1 FROM changes WHERE json_extract(metadata,'$.sha256')=?
                AND json_extract(metadata,'$.category') IN ({marks}) LIMIT 1""", (sha, *cats)).fetchone()
            if not prior:
                raise Failure(403)
        raise Failure(410)

    @staticmethod
    def headers(h, status, mime, length, extra):
        h.send_response(status)
        for name, val in {'Content-Type': mime, 'Content-Length': str(length),
                          'Cache-Control': 'no-store', **extra}.items():
            h.send_header(name, val)
        h.end_headers()

    def send(self, h, data):
        self.limiter.take(len(data))
        h.app().limiter.take(len(data))
        h.wfile.write(data)

    def file(self, h, src, sha, expected_size):
        digest = hashlib.sha256()
        blocks = []
        size = 0
        while chunk := src.read(BLOCK):
            if size + len(chunk) > expected_size:
                raise Failure(410)
            digest.update(chunk)
            blocks.append(hashlib.sha256(chunk).digest())
            size += len(chunk)
        if size != expected_size or digest.hexdigest() != sha:
            raise Failure(410)
        offset, status, headers = 0, 200, {}
        value = h.headers.get('Range')
        if value is not None:
            match = re.fullmatch(r'bytes=(0|[1-9][0-9]{0,18})-', value)
            if not match or int(match[1]) >= size:
                raise Failure(400)
            offset, status = int(match[1]), 206
            headers['Content-Range'] = f'bytes {offset}-{size-1}/{size}'
        self.headers(h, status, 'application/octet-stream', size-offset, headers)
        src.seek(offset // BLOCK * BLOCK)
        for i in range(offset // BLOCK, len(blocks)):
            chunk = src.read(BLOCK)
            if hashlib.sha256(chunk).digest() != blocks[i]:
                h.close_connection = True
                return
            self.send(h, chunk[offset % BLOCK:] if i == offset // BLOCK else chunk)

    def handle(self, h, path, query):
        try:
            cats, audience = self.authorize(h)
            app = h.app()
            if self.guard() or not app._download_slots.acquire(blocking=False):
                raise Failure(429)
            try:
                with self.publication() as (db, snap):
                    if path != CHANGES and query:
                        raise Failure(400)
                    extra = {}
                    if path == MANIFEST:
                        body, extra = self.manifest(db, snap, cats, audience)
                    elif path == CHANGES:
                        body = self.page(db, snap, cats, audience, query)
                    else:
                        sha = path[len(ARTIFACTS):]
                        if not rm.HEX.fullmatch(sha):
                            raise Failure(400)
                        src, expected_size = self.locate(db, sha, cats)
                if path.startswith(ARTIFACTS):
                    with src:
                        self.file(h, src, sha, expected_size)
                else:
                    raw = json.dumps(body, separators=(',', ':')).encode()
                    self.headers(h, 200, 'application/json', len(raw), extra)
                    self.send(h, raw)
            finally:
                app.release_download()
            return
        except Failure as exc:
            error = exc
        except (sqlite3.Error, LookupError, ValueError):
            error = Failure(503)
        except OSError:
            h.close_connection = True
            return
        raw = json.dumps(error.body).encode()
        self.headers(h, error.status, 'application/json', len(raw),
                     {'Retry-After': '2'} if error.status == 429 else {})
        h.wfile.write(raw)
