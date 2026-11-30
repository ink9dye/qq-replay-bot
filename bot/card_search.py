"""百鸽查卡：保留搜索歧义，按用户隔离候选，纯标准库。"""
from __future__ import annotations

import base64
import io
import json
import re
import sqlite3
import threading
import time
import unicodedata
from contextlib import closing, contextmanager
from collections import OrderedDict
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen, build_opener, ProxyHandler
from html import unescape
from datetime import date, datetime


def release_lines(page):
    """Read the region/pack/date pairs actually displayed by the source."""
    result = []
    pattern = r'<i\b[^>]*>\s*(OCG|TCG)\s*</i>\s*<span\b[^>]*class=[\"\x27]pack[\"\x27][^>]*>(.*?)</span>'
    for region, body in re.findall(pattern, page, re.S | re.I):
        text = unescape(re.sub(r'<[^>]*>', '', body))
        match = re.fullmatch(r'\s*([A-Z0-9][A-Z0-9-]{1,40})\s*\((\d{4}-\d{2}-\d{2})\)\s*', text)
        if not match:
            continue
        code, stamp = match.groups()
        try:
            date.fromisoformat(stamp)
        except ValueError:
            continue
        line = f'{region.upper()} {code} ({stamp})'
        if line not in result:
            result.append(line)
    return result


_IMAGE_CACHE = {}
_IMAGE_LOCK = None


def _numeric_code(code):
    """先行/异画卡在回放里可能写成 <101307061>，取图前去掉尖括号。"""
    text = str(code).strip()
    if text.startswith('<') and text.endswith('>'):
        text = text[1:-1].strip()
    return int(text)


def card_image_url(code):
    """旧卡在 momobako、先行卡在 cdntx super-pre；先探快的源再回退。"""
    import threading
    code = _numeric_code(code)
    global _IMAGE_LOCK
    if _IMAGE_LOCK is None:
        _IMAGE_LOCK = threading.Lock()
    with _IMAGE_LOCK:
        cached = _IMAGE_CACHE.get(int(code))
        if cached:
            return cached
        candidates = [
            f"https://cdn.233.momobako.com/ygopro/pics/{int(code)}.jpg",
            # 新卡老路径 404，ygoimg 全量兜底（即时转 jpeg）。
            f"https://cdn.233.momobako.com/ygoimg/ygopro/{int(code)}.webp!/format/jpg",
            f"https://cdntx.moecube.com/ygopro-super-pre/data/pics/{int(code)}.jpg",
        ]
        import urllib.request
        for url in candidates:
            try:
                request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(request, timeout=8) as response:
                    if response.status == 200:
                        _IMAGE_CACHE[int(code)] = url
                        return url
            except Exception:
                continue
        _IMAGE_CACHE[int(code)] = candidates[0]
        return candidates[0]


_IMAGE_BYTES = {}
_IMAGE_BYTES_LOCK = threading.RLock()
_IMAGE_REQUESTS = {}
IMAGE_CACHE_MAX_BYTES = 8 * 1024 * 1024
IMAGE_MAX_BYTES = 2 * 1024 * 1024
IMAGE_WAIT_SECONDS = 25
QQ_PREVIEW_SIZE = (400, 550)
_SUPERPRE_PREVIEW_PENDING = set()
_SUPERPRE_PREVIEW_RETRY = OrderedDict()


def _qq_preview_bytes(original):
    """Keep card art readable in QQ while retaining the original in the image cache."""
    try:
        from PIL import Image
    except ImportError:
        return original

    try:
        with Image.open(io.BytesIO(original)) as picture:
            picture.thumbnail(QQ_PREVIEW_SIZE, Image.Resampling.LANCZOS)
            output = io.BytesIO()
            picture.convert("RGB").save(output, format="JPEG", quality=85)
            preview = output.getvalue()
    except (OSError, ValueError, Image.DecompressionBombError):
        return original
    return preview if len(preview) < len(original) else original


def _superpre_preview(data_dir, code, source):
    """Read a version-matched preview or prepare one off the QQ reply path."""
    from . import card_image_cache

    if "?version=" not in source:
        return None
    path = Path(data_dir) / "cache" / "qq-superpre-previews" / f"{code}.json"
    try:
        cached = json.loads(path.read_text(encoding="utf-8"))
        if (isinstance(cached, dict) and cached.get("source") == source
                and isinstance(cached.get("image"), str) and cached["image"]):
            return "base64://" + cached["image"]
    except (OSError, ValueError):
        pass

    key = (path, source)
    with _IMAGE_BYTES_LOCK:
        if (path in _SUPERPRE_PREVIEW_PENDING or len(_SUPERPRE_PREVIEW_PENDING) >= 2
                or _SUPERPRE_PREVIEW_RETRY.get(key, 0) > time.monotonic()):
            return None
        _SUPERPRE_PREVIEW_PENDING.add(path)

    def work():
        ready = False
        try:
            original = card_image_cache._download(source, timeout=8)
            if card_image_cache._valid_image(original):
                preview = _qq_preview_bytes(original)
                payload = json.dumps({
                    "source": source, "image": base64.b64encode(preview).decode("ascii"),
                }).encode("utf-8")
                ready = card_image_cache._save_blob(path, payload)
        except (OSError, ValueError):
            pass
        finally:
            with _IMAGE_BYTES_LOCK:
                _SUPERPRE_PREVIEW_PENDING.discard(path)
                if not ready:
                    _SUPERPRE_PREVIEW_RETRY[key] = time.monotonic() + card_image_cache.COOLING_SECONDS
                    while len(_SUPERPRE_PREVIEW_RETRY) > 32:
                        _SUPERPRE_PREVIEW_RETRY.popitem(last=False)

    try:
        card_image_cache._pool.submit(work)
    except RuntimeError:
        with _IMAGE_BYTES_LOCK:
            _SUPERPRE_PREVIEW_PENDING.discard(path)
    return None


def _card_image_blob(code, data_dir):
    """本地优先；卡密和卡图文件名可能不同，由百鸽卡页补映射。"""
    from . import card_image_cache
    path = card_image_cache.local_full(data_dir, code)
    if path is not None:
        return path.read_bytes()
    try:
        from .statistics_local_cards import library_root, _existing_picture
    except ImportError:
        library_root = None
    if library_root is not None:
        root = library_root(data_dir)
        if root is not None:
            pics = (root / 'pics').resolve()
            found = _existing_picture(pics, int(code))
            if found and found[0].stat().st_size <= IMAGE_MAX_BYTES:
                return found[0].read_bytes()
    path = card_image_cache.ensure_full(data_dir, code, timeout=12)
    if path is not None:
        return path.read_bytes()
    # 彻底取不到时发占位卡面，而不是让用户点一个慢链、最后看到裂图。
    card_image_cache.log_miss(data_dir, code, 'full', 'card_query', 'qq-card')
    return card_image_cache.placeholder_bytes(data_dir)


def card_image_payload(code, data_dir):
    """Small byte-bounded cache; same-card single flight; no network under the cache lock."""
    from concurrent.futures import Future, TimeoutError
    from . import card_image_cache
    code = _numeric_code(code)
    with _IMAGE_BYTES_LOCK:
        cached = _IMAGE_BYTES.get(code)
        if cached:
            return 'base64://' + cached
        pending = _IMAGE_REQUESTS.get(code)
        leader = pending is None
        if leader:
            pending = _IMAGE_REQUESTS[code] = Future()
    if not leader:
        try:
            return pending.result(timeout=IMAGE_WAIT_SECONDS)
        except TimeoutError:
            return card_image_cache.full_url(data_dir, code)
    # The shared blob loader already tries both sources. Do not probe a URL
    # before reading a local image or while another card waits on the HEAD lock.
    reply = card_image_cache.full_url(data_dir, code)
    try:
        blob = _card_image_blob(code, data_dir)
        if blob:
            encoded = base64.b64encode(_qq_preview_bytes(blob)).decode('ascii')
            reply = 'base64://' + encoded
            with _IMAGE_BYTES_LOCK:
                if len(encoded) <= IMAGE_CACHE_MAX_BYTES:
                    _IMAGE_BYTES[code] = encoded
                while len(_IMAGE_BYTES) > 32 or sum(map(len, _IMAGE_BYTES.values())) > IMAGE_CACHE_MAX_BYTES:
                    _IMAGE_BYTES.pop(next(iter(_IMAGE_BYTES)))
    except (OSError, ValueError):
        pass
    finally:
        with _IMAGE_BYTES_LOCK:
            pending.set_result(reply)
            _IMAGE_REQUESTS.pop(code, None)
    return reply


class CardReply(str):
    def __new__(cls, text, image_url=None, image_urls=None):
        result = super().__new__(cls, text)
        result.image_url = image_url
        result.image_urls = list(image_urls) if image_urls else ([image_url] if image_url else [])
        return result


class CardCandidates(str):
    def __new__(cls, text, cards, *, offset=0):
        result = super().__new__(cls, text)
        result.candidates = cards
        result.offset = offset
        return result


def compact_lookup_reply(reply, select_limit_table):
    """QQ 查卡格式，复用已经选择的卡及发行日期。"""
    from .reply_format import note

    if isinstance(reply, CardCandidates):
        names = [f'{index}. {card_name(card)}'
                 for index, card in enumerate(reply.candidates[:5], reply.offset + 1)]
        return '\n'.join([*names, note('回复编号选卡，或输入完整卡名')])
    selected = getattr(reply, 'selected_card', None)
    if not selected:
        return reply

    dates = {}
    for line in getattr(reply, 'release_lines', ()):
        match = re.fullmatch(r'(OCG|TCG) .+ \((\d{4}-\d{2}-\d{2})\)', line)
        if match:
            region, published = match.groups()
            dates[region] = min(published, dates.get(region, published))
    published = dates.get('OCG') or dates.get('TCG') or '暂无'
    release = f'发布时间：{published}'
    fallback = '\n'.join([
        card_name(selected),
        f'类型：{reply.card_type or "暂无"}',
        f'效果：{reply.card_effect or "暂无"}',
        release,
        note('暂无卡图'),
    ])
    if not reply.image_url:
        return fallback

    if reply.card_cid:
        try:
            table, _ = select_limit_table()
            for field, status in (('forbidden', '禁止'), ('limited', '限制1'), ('semi_limited', '准限制2')):
                if table and str(reply.card_cid) in table[field]:
                    release += ' · ' + status
                    break
        except (OSError, ValueError, KeyError, TypeError):
            pass
    if getattr(reply, 'image_language', None) in ('jp', 'unknown'):
        name = getattr(reply, 'chinese_card_name', '')
        effect = re.sub(r'[ \t]*\n+[ \t]*(?=[，。！？；：、…）】」』》〉])', '', reply.card_effect)
        effect = re.sub(r'(?<=\S)([，。！？；：、…）】」』》〉])', lambda match: '\u2060' + match[1], effect)
        translation = [part for part in (f'【{name}】' if name else '', effect) if part]
        if translation:
            release = '\n'.join([release, *translation])
        elif reply.image_language == 'jp':
            release = note('暂无中文卡图与译文')
    result = CardReply(release, reply.image_url)
    result.image_first = True
    result.text_fallback = fallback
    return result


def normalize(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", str(value))).casefold()


def _substring_distance(needle, text):
    """Edit distance to a substring; used only after another token anchors a card."""
    previous = [0] * (len(text) + 1)
    for index, char in enumerate(needle, 1):
        current = [index]
        for column, other in enumerate(text, 1):
            current.append(min(current[-1] + 1, previous[column] + 1,
                               previous[column - 1] + (char != other)))
        previous = current
    return min(previous)


def card_name(card):
    text = card.get("text") or {}
    return card.get("cn_name") or text.get("name") or card.get("sc_name") or str(card.get("id", "未知"))


class CardSearch:
    def __init__(self, data_dir: Path, fetch=None, clock=None, release_fetch=None, wall_clock=None):
        self.data_dir = Path(data_dir)
        self.alias_path = Path(data_dir) / "card_aliases.json"
        self.fetch = fetch or self._fetch
        self.clock = clock or time.monotonic
        self.sessions = OrderedDict()
        self.cache = OrderedDict()
        self.lock = threading.RLock()
        self._operation_locks = {}
        self.release_fetch = release_fetch or (self._fetch_release if fetch is None else lambda _: '')
        self.release_cache = OrderedDict()
        self._public_names = None
        self.wall_clock = wall_clock or time.time
        self.release_path = Path(data_dir) / 'cache/card-releases.json'
        self.release_known = OrderedDict()
        try:
            if self.release_path.stat().st_size > 512*1024:
                raise ValueError('release cache too large')
            document = json.loads(self.release_path.read_text(encoding='utf8'))
            if document.get('version') != 1 or not isinstance(document.get('cards'), dict):
                raise ValueError('invalid release cache')
            for key, record in list(document['cards'].items())[-128:]:
                lines, checked = record.get('lines'), record.get('checked_at')
                if not str(key).isdigit() or not 0 < int(key) <= 0xffffffff:
                    continue
                if not isinstance(lines, list) or not lines or len(lines)>64:
                    continue
                if type(checked) not in (int,float) or not 0 <= checked <= 1e12:
                    continue
                valid = True
                for line in lines:
                    match = re.fullmatch(r'(?:OCG|TCG) [A-Z0-9][A-Z0-9-]{1,40} \((\d{4}-\d{2}-\d{2})\)', line) if isinstance(line,str) else None
                    if not match:
                        valid = False; break
                    try: date.fromisoformat(match.group(1))
                    except ValueError: valid = False; break
                if valid:self.release_known[int(key)] = dict(lines=lines,checked_at=checked)
        except (OSError,ValueError,AttributeError,TypeError):
            self.release_known.clear()

    def _save_release_known(self):
        # Public card metadata only; this is not player/game fact storage.
        try:
            self.release_path.parent.mkdir(parents=True,exist_ok=True)
            payload=dict(version=1,cards={str(k):v for k,v in self.release_known.items()})
            temporary=self.release_path.with_suffix('.json.tmp')
            temporary.write_text(json.dumps(payload,ensure_ascii=False),encoding='utf8')
            temporary.replace(self.release_path)
        except OSError:
            pass

    @staticmethod
    def _fetch_release(card_id):
        request = Request(f'https://ygocdb.com/card/{int(card_id)}',
                          headers={'User-Agent':'qq-replay-bot/card-search'})
        with build_opener(ProxyHandler({})).open(request, timeout=1.5) as response:
            body = response.read(2*1024*1024+1)
        if len(body)>2*1024*1024:
            raise ValueError('release page too large')
        return body.decode('utf8')

    @contextmanager
    def _operation_lock(self, kind, key):
        # Count holders and waiters; remove idle entries without splitting a lock.
        identity = (kind, key)
        with self.lock:
            entry = self._operation_locks.setdefault(identity, [threading.RLock(), 0])
            entry[1] += 1
        try:
            with entry[0]:
                yield
        finally:
            with self.lock:
                entry[1] -= 1
                if not entry[1]:
                    del self._operation_locks[identity]

    def _public_card(self, card_id):
        from .statistics_card_names import public_index
        return public_index(self.data_dir).get(str(int(card_id)))

    def _local_release_lines(self, card_id):
        """本地 card-release-dates.json 的首发日期；按文件指纹懒加载。"""
        path = self.data_dir / 'cache' / 'card-release-dates.json'
        try:
            stamp = (path.stat().st_mtime_ns, path.stat().st_size)
        except OSError:
            return []
        cache = getattr(self, '_release_dates_cache', None)
        if cache is None or cache[0] != stamp:
            mapping = {}
            try:
                rows = json.loads(path.read_text(encoding='utf-8-sig'))
            except (OSError, ValueError):
                rows = []
            if isinstance(rows, list):
                for row in rows:
                    if not isinstance(row, dict):
                        continue
                    key = row.get('id')
                    if str(key).isdigit():
                        mapping[str(int(key))] = row.get('release') or {}
            cache = self._release_dates_cache = (stamp, mapping)
        release = cache[1].get(str(int(card_id))) or {}
        result = []
        for key, label in (('jp', 'OCG'), ('en', 'TCG'), ('sc', '简中')):
            item = release.get(key) if isinstance(release, dict) else None
            if not isinstance(item, dict):
                continue
            stamp_value, pack = item.get('date'), item.get('pack')
            if not isinstance(stamp_value, str) or not isinstance(pack, str) or not pack.strip():
                continue
            try:
                date.fromisoformat(stamp_value)
            except ValueError:
                continue
            line = f'{label} {pack.strip()[:80]} ({stamp_value})'
            if line not in result:
                result.append(line)
        return result[:6]

    def _page_release(self, card_id):
        with self._operation_lock('release', card_id):
            with self.lock:
                cached = self.release_cache.get(card_id)
                known = self.release_known.get(card_id)
            note = ''
            if cached and self.clock() < cached[0]:
                lines, note = cached[1], cached[2]
            elif known and not cached and 0 <= self.wall_clock()-known['checked_at'] < 86400:
                lines = known['lines']
                remaining = 86400-(self.wall_clock()-known['checked_at'])
                with self.lock:
                    self.release_cache[card_id] = (self.clock()+remaining, lines, note)
            else:
                try:
                    page = self.release_fetch(card_id)
                    from . import card_image_cache
                    card_image_cache.remember_page(self.data_dir, card_id, page)
                    lines = release_lines(page)
                    if not lines:
                        raise ValueError('release data not parsed')
                    with self.lock:
                        self.release_known[card_id] = dict(lines=lines, checked_at=self.wall_clock())
                        self.release_known.move_to_end(card_id)
                        while len(self.release_known) > 128:
                            self.release_known.popitem(last=False)
                        self._save_release_known()
                    ttl = 86400
                except (OSError, ValueError, TypeError):
                    lines = known['lines'] if known else []
                    note = '卡包及发售日期：使用已缓存记录（本次刷新失败）' if lines else '卡包及发售日期：本次读取失败，请稍后重试'
                    ttl = 30
                with self.lock:
                    self.release_cache[card_id] = (self.clock()+ttl, lines, note)
            with self.lock:
                if card_id in self.release_cache:
                    self.release_cache.move_to_end(card_id)
                while len(self.release_cache) > 128:
                    self.release_cache.popitem(last=False)
        return lines, note

    def _release_for(self, card_id):
        local = self._local_release_lines(card_id)
        if local:
            return local, ''
        return self._page_release(card_id)

    def _reply_detail(self, card, *, localized=False):
        if card.get("superpre"):
            return self._detail(card, localized=localized)
        # Random-card commands also call this directly. Merge same-card refreshes.
        card_id = int(card['id'])
        lines, note = self._release_for(card_id)
        # Image retrieval can wait on the network too; keep session/cache locks free.
        simplified_released = False
        if localized:
            from .reply_format import BEIJING
            today = datetime.fromtimestamp(self.wall_clock(), BEIJING).date().isoformat()
            simplified_released = any(line.startswith('简中 ') and line[-11:-1] <= today for line in lines)
        reply = self._detail(card, localized=localized, simplified_released=simplified_released)
        extra = '\n'.join(lines)
        if note:
            extra += ('\n' if extra else '')+note
        result = CardReply(str(reply)+'\n\n'+extra, reply.image_url)
        result.__dict__.update(reply.__dict__)
        result.selected_card = card
        result.release_lines = lines
        return result

    @staticmethod
    def _fetch(path):
        request = Request("https://ygocdb.com/api/v0/" + path,
                          headers={"User-Agent": "qq-replay-bot/card-search"})
        with urlopen(request, timeout=8) as response:
            body = response.read(4 * 1024 * 1024 + 1)
        if len(body) > 4 * 1024 * 1024:
            raise ValueError("response too large")
        result = json.loads(body.decode("utf-8"))
        if not isinstance(result, dict):
            raise ValueError("invalid response")
        return result

    def _request(self, path):
        with self._operation_lock('request', path):
            with self.lock:
                cached = self.cache.get(path)
            if cached and self.clock() - cached[0] < 3600:
                return cached[1]
            try:
                result = self.fetch(path)
            except (OSError, ValueError, TimeoutError):
                time.sleep(1)
                result = self.fetch(path)
            with self.lock:
                self.cache[path] = (self.clock(), result)
                self.cache.move_to_end(path)
                while len(self.cache) > 128:
                    self.cache.popitem(last=False)
            return result

    def _superpre_cards(self, query):
        from .statistics_card_names import matching_cards

        snapshot = self.data_dir / "cache" / "superpre-cards.json"
        try:
            cards = json.loads(snapshot.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        if not isinstance(cards, dict):
            return []

        key = normalize(query)
        exact = cards.get(key)
        if key.isascii() and key.isdigit():
            matches = [exact] if exact else []
        else:
            terms = tuple(normalize(term) for term in query.split())
            matches = list(matching_cards(cards.values(), terms, lambda card: (card["name"],)))
            matches.sort(key=lambda card: (
                normalize(card["name"]) != key,
                not normalize(card["name"]).startswith(key),
                len(card["name"]),
                card["id"],
            ))
        return [
            dict(id=card["id"], cn_name=card["name"],
                 text={"desc": card["desc"], "types": re.sub(r"\s{2,}(?=\[)", "\n", card.get("types") or "", count=1)},
                 superpre=True, picture=card["picUrl"])
            for card in matches[:20]
        ]

    def _public_exact_cards(self, key):
        from .statistics_card_names import _search_names, public_index

        cards = public_index(self.data_dir)
        if not cards:
            return ()
        if key.isascii() and key.isdigit():
            code = int(key)
            card = cards.get(str(code))
            if card is not None:
                return (card,)
            if code >= 100_000_000:
                return ()
        with self._operation_lock("public-names", None):
            cache = self._public_names
            if cache is None or cache[0] is not cards:
                names = {}
                for card in cards.values():
                    aliases = {normalize(name) for name in _search_names(card) if name}
                    if card.get("cid"):
                        aliases.add(str(card["cid"]))
                    for name in aliases:
                        names.setdefault(name, []).append(card)
                cache = self._public_names = (cards, names)
        return cache[1].get(key, ())

    def _unique_cards(self, rows):
        """Collapse verified identities, preferring matched public card records."""
        if len(rows) < 2:
            return rows
        from .card_identity import reference

        groups = {}
        try:
            database = (self.data_dir / 'bot.sqlite3').resolve().as_uri() + '?mode=ro'
            with closing(sqlite3.connect(database, uri=True)) as db:
                groups, _, _ = reference(db)
        except sqlite3.Error:
            pass
        unique = OrderedDict()
        for card in rows:
            code = int(card['id'])
            canonical = groups.get(code, (code,))[0]
            previous = unique.get(canonical)
            priority = (bool(card.get('superpre')), code != canonical)
            if previous is None or priority < (bool(previous.get('superpre')),
                                               int(previous['id']) != canonical):
                unique[canonical] = card
        return list(unique.values())

    def _local_lookup(self, query):
        """One catalog and matching policy for public aliases and super-pre names."""
        from .statistics_card_names import public_index, _search_names

        public = public_index(self.data_dir)
        path = self.data_dir / 'cache' / 'superpre-cards.json'
        try:
            stat = path.stat()
            stamp = (stat.st_mtime_ns, stat.st_size)
        except OSError:
            stamp = None
        with self._operation_lock('lookup-index', None):
            previous = getattr(self, '_lookup_index', None)
            if previous is None or previous[0] is not public or previous[1] != stamp:
                cards = dict(public)
                try:
                    raw = json.loads(path.read_text(encoding='utf-8')) if stamp else {}
                except (OSError, ValueError):
                    raw = {}
                if isinstance(raw, dict):
                    for row in raw.values():
                        if not isinstance(row, dict) or not str(row.get('id', '')).isdigit() or not row.get('name'):
                            continue
                        code = int(row['id'])
                        cards.setdefault(str(code), dict(
                            id=code, cn_name=row['name'], superpre=True,
                            picture=row.get('picUrl') or '',
                            text={'desc': row.get('desc') or '',
                                  'types': re.sub(r'\s{2,}(?=\[)', '\n', row.get('types') or '', count=1)}))
                entries = [(card, tuple(dict.fromkeys(normalize(name) for name in
                            _search_names(card) if name))) for card in cards.values()]
                previous = self._lookup_index = (public, stamp, cards, entries)
        key = normalize(query)
        if key.isascii() and key.isdigit():
            card = previous[2].get(str(int(key)))
            rows = [card] if card else [card for card, _ in previous[3]
                                      if str(card.get('cid') or '') == key]
            return rows, False
        terms = tuple(dict.fromkeys(normalize(term) for term in query.split() if normalize(term)))
        if not terms:
            return [], False
        matches = []
        for card, names in previous[3]:
            if key in names:
                matches.append((0, 0, card))
            elif any(all(term in name for term in terms) for name in names):
                matches.append((1, 0, card))
            elif len(terms) > 1:
                best = None
                for name in names:
                    exact = [term in name for term in terms]
                    if not any(hit and len(term) >= 2 for term, hit in zip(terms, exact)):
                        continue
                    missing = [term for term, hit in zip(terms, exact) if not hit]
                    if not missing or any(len(term) < 4 or len(term) > 32 for term in missing):
                        continue
                    distances = [_substring_distance(term, name) for term in missing]
                    if all(distance <= 2 for distance in distances):
                        score = sum(distances)
                        best = score if best is None else min(best, score)
                if best is not None:
                    matches.append((2, best, card))
        matches.sort(key=lambda item: (item[0], item[1], len(normalize(card_name(item[2]))), int(item[2]['id'])))
        exact = self._unique_cards([card for kind, _, card in matches if kind == 0])
        if len(exact) == 1:
            return exact, False
        # Keep the existing per-session 100-card bound and five-card paging.
        return self._unique_cards([card for _, _, card in matches])[:100], bool(matches and matches[0][0] == 2)

    def _library_types(self, card_id):
        from .statistics_local_cards import library_root

        root = library_root(self.data_dir)
        if root is None:
            return ""
        for path in (root / "cards.cdb", *sorted((root / "expansions").glob("*.cdb"))):
            if not path.is_file() or not path.resolve().is_relative_to(root):
                continue
            try:
                with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
                    row = db.execute(
                        "SELECT type, atk, def, level, race, attribute FROM datas WHERE id=?", (card_id,),
                    ).fetchone()
            except sqlite3.Error:
                continue
            if row is not None:
                break
        else:
            return ""

        kind, atk, defense, level, race, attr = row
        labels = (
            (1, "怪兽"), (2, "魔法"), (4, "陷阱"), (16, "通常"), (32, "效果"),
            (64, "融合"), (128, "仪式"), (512, "灵魂"), (1024, "同盟"),
            (2048, "二重"), (4096, "调整"), (8192, "同调"), (16384, "衍生物"),
            (65536, "速攻"), (131072, "永续"), (262144, "装备"), (524288, "场地"),
            (1048576, "反击"), (2097152, "反转"), (4194304, "卡通"),
            (8388608, "超量"), (16777216, "灵摆"), (33554432, "特殊召唤"), (67108864, "连接"),
        )
        result = "[" + "|".join(label for flag, label in labels if kind & flag) + "]"
        if not kind & 1:
            return result

        races = ("战士", "魔法师", "天使", "恶魔", "不死", "机械", "水", "炎", "岩石", "鸟兽", "植物",
                 "昆虫", "雷", "龙", "兽", "兽战士", "恐龙", "鱼", "海龙", "爬虫类", "念动力", "幻神兽",
                 "创造神", "幻龙", "电子界", "幻想魔")
        attributes = ("地", "水", "炎", "风", "光", "暗", "神")
        identity = [name for value, names in ((race, races), (attr, attributes))
                    for index, name in enumerate(names) if value == 1 << index]
        if identity:
            result += " " + "/".join(identity)
        rank = level & 0xff
        attack = str(atk) if atk >= 0 else "?"
        if kind & 67108864:
            markers = "".join(f"[{arrow}]" for bit, arrow in (
                (1, "↙"), (2, "↓"), (4, "↘"), (8, "←"), (32, "→"), (64, "↖"), (128, "↑"), (256, "↗")
            ) if defense & bit)
            return f"{result}\n[LINK-{rank}] {attack}/- {markers}".rstrip()
        star = "☆" if kind & 8388608 else "★"
        return f"{result}\n[{star}{rank}] {attack}/{defense if defense >= 0 else '?'}"

    def _local_search(self, query, user, *, remote_unavailable=True, localized=False):
        """百鸽缺少结果时，用本地 YGOPro 卡库兜底。"""
        from .statistics_card_names import matching_cards
        from .statistics_local_cards import local_index
        value = self._alias((query or "").strip()) if remote_unavailable else query
        key = normalize(value)
        public_exact = self._public_exact_cards(key) if key else ()
        if len(public_exact) == 1:
            return self._reply_detail(public_exact[0], localized=localized)
        if remote_unavailable:
            superpre = self._superpre_cards(value)
            if superpre:
                return self._show_search_results(user, value, superpre, 0, self.clock(), localized=localized)
        tokens = [normalize(part) for part in re.split(r"\s+", value) if normalize(part)]
        if not tokens:
            return "请输入要查的卡名。"
        local = local_index(self.data_dir)
        if key.isascii() and key.isdigit():
            row = local.get(str(int(key)))
            rows = [row] if row else []
        else:
            rows = list(matching_cards(local.values(), tokens, lambda info: (info.get("cn_name") or "",)))
        if not rows:
            if not remote_unavailable:
                return "没有找到卡片，请换卡名片段、多关键词或卡密。"
            return "百鸽查卡接口暂时连不上，本地卡库也没有找到这张卡。"
        rows.sort(key=lambda item: (normalize(item.get("cn_name") or "") != normalize(value),
                                    len(str(item.get("cn_name") or "")),
                                    int(item.get("id") or 0)))
        cards = [dict(id=int(item["id"]), cn_name=item.get("cn_name") or "", local_ygopro=True,
                      text={"desc": item.get("description") or ""}) for item in rows[:20]]
        if len(cards) == 1:
            return self._reply_detail(cards[0], localized=localized)
        lines = [f"本地卡库找到 {len(cards)} 张" + ("（百鸽暂时连不上）" if remote_unavailable else "") + "："]
        lines += [f"{i + 1}. {card_name(card)}（{int(card['id']):08d}）"
                  for i, card in enumerate(cards[:10])]
        lines.append("请直接发送数字选择；候选只保存在当前会话。")
        with self.lock:
            self.sessions[str(user)] = {"query": value, "rows": cards, "offset": 0, "next": 0, "time": self.clock()}
        return CardCandidates("\n".join(lines), cards[:5])

    def api_has_exact_name(self, query):
        """百鸽 API 中是否存在与 query 归一化后完全同名的卡。"""
        wanted = normalize(query)
        if not wanted:
            return False
        try:
            result = self._request("?" + urlencode({"search": query, "start": 0}))
        except (OSError, ValueError, TypeError, TimeoutError):
            return False
        rows = result.get("result") if isinstance(result, dict) else None
        if not isinstance(rows, list):
            return False
        keys = ("id", "cid", "cn_name", "sc_name", "md_name", "nwbbs_n", "cnocg_n", "jp_name", "en_name")
        for row in rows:
            if not isinstance(row, dict):
                continue
            if any(normalize(str(row.get(key) or "")) == wanted for key in keys):
                return True
        return False

    def _alias(self, query):
        aliases = {"灰": "灰流丽", "泡影": "无限泡影", "g": "增殖的G"}
        if self.alias_path.exists():
            custom = json.loads(self.alias_path.read_text(encoding="utf-8-sig"))
            if not isinstance(custom, dict) or any(not isinstance(v, (str, int)) or isinstance(v, bool) for v in custom.values()):
                raise ValueError("invalid aliases")
            aliases.update({normalize(k): str(v) for k, v in custom.items()})
        return aliases.get(normalize(query), query)

    def _detail(self, card, *, localized=False, simplified_released=False):
        card_id = int(card["id"])
        local = self._public_card(card_id)
        if local:
            card = dict(card)
            for key in ('cn_name', 'sc_name', 'md_name', 'nwbbs_n', 'cnocg_n', 'jp_name', 'en_name', 'text', 'data'):
                value = local.get(key)
                if value not in (None, '', {}, []):
                    card[key] = value
        text = card.get("text") or {}
        lines = [card_name(card), f"卡密：{card_id:08d}"]
        for name in (card.get("sc_name") or text.get("sc_name"), card.get("md_name") or text.get("md_name")):
            if name and name not in lines:
                lines.append(name)
        block = []
        types = text.get("types") or (self._library_types(card_id) if card.get("local_ygopro") else "")
        if types:
            block.append(str(types)[:7000])
        pdesc, description = text.get("pdesc"), text.get("desc")
        scale = None
        if card.get("superpre") or card.get("local_ygopro"):
            pendulum = re.match(
                r"\A←\s*(\d+)\s*【灵摆】\s*(\d+)\s*→\s*(.*?)\s*【怪兽效果】\s*(.*)\Z",
                description or "", re.S,
            )
            if pendulum:
                left, right, pdesc, description = pendulum.groups()
                scale = (left, right)
        if pdesc:
            scale = scale or self._pendulum_scale(card_id)
            if scale:
                block.append(f"灵摆刻度：{scale[0]} / {scale[1]}")
            block.append("【灵摆效果】")
            block.append(str(pdesc)[:7000])
            if description:
                block.append("【怪兽效果】")
                block.append(str(description)[:7000])
        elif description:
            block.append(str(description)[:7000])
        if block:
            lines.append("\n".join(block))
        picture = None
        image_language = None
        if localized:
            from .qq_card_image_language import resolve

            blob, image_language = resolve(self.data_dir, card_id, simplified_released=simplified_released)
            if blob:
                picture = 'base64://' + base64.b64encode(_qq_preview_bytes(blob)).decode('ascii')
        if card.get("superpre"):
            lines.append("萌卡超先行：https://mycard.world/ygopro/arena/#/superpre")
            lines.append("卡包及发售日期：萌卡超先行资料未提供")
            source = card.get("picture") or ""
            if re.fullmatch(
                rf"https://cdntx\.moecube\.com/ygopro-super-pre/data/pics/{card_id}\.jpg(?:\?version=[\w.-]+)?",
                source,
            ):
                lines.append(f"原图：{source}")
                if not picture:
                    picture = _superpre_preview(self.data_dir, card_id, source)
                    if picture and localized:
                        image_language = 'unknown'
            elif not localized:
                picture = card_image_payload(card_id, self.data_dir)
        elif card.get("local_ygopro"):
            lines.append("资料来源：本地 YGOPro 卡库")
            if not localized:
                picture = card_image_payload(card_id, self.data_dir)
        else:
            lines.append(f"百鸽：https://ygocdb.com/card/{card_id}")
            if not localized:
                picture = card_image_payload(card_id, self.data_dir)
        reply = CardReply("\n\n".join(lines), picture)
        reply.selected_card = card
        reply.card_cid = card.get('cid') or (local or {}).get('cid')
        reply.image_language = image_language
        reply.chinese_card_name = card.get('sc_name') or card.get('cn_name') or text.get('name') or ''
        reply.card_type = str(types or '')
        reply.card_effect = '\n'.join(str(part) for part in (pdesc, description) if part)
        return reply

    def _pendulum_scale(self, card_id):
        """从本地 YGOPro 文本里取灵摆刻度；没有本地库时返回 None。"""
        try:
            from .statistics_local_cards import card_details
            description = card_details(Path(self.data_dir), card_id).get('description') or ''
            match = re.search(r'←\s*(\d+).*?(\d+)\s*→', description)
            return (int(match.group(1)), int(match.group(2))) if match else None
        except (OSError, ValueError, TypeError, KeyError):
            return None

    def has_candidates(self, user, max_age=300, now=None):
        """当前会话是否有查卡候选；max_age 控制"裸数字/next"的快捷接话窗口。"""
        user = str(user)
        with self.lock:
            session = self.sessions.get(user)
            if not session:
                return False
            moment = self.clock() if now is None else now
            return moment - session["time"] < max_age

    def handle(self, user, action, value="", purpose=None, *, localized_image=False):
        # Serialize this user only; other users can inspect candidates during fetch.
        user = str(user)
        with self._operation_lock("user", user):
            with self.lock:
                if action == "search":
                    self.sessions.pop(user, None)
                else:
                    purpose = (self.sessions.get(user) or {}).get("purpose")
            localized = localized_image and not purpose
            try:
                reply = self._handle(user, action, value, localized=localized)
            except OSError:
                if action == "search":
                    reply = self._local_search(value, user, localized=localized)
                else:
                    return "查卡接口暂时连不上，请稍后重试。"
            except (ValueError, KeyError, TypeError):
                return "查卡暂时失败：数据不是合法 JSON 或格式异常，请稍后重试。"
            with self.lock:
                if user in self.sessions:
                    self.sessions[user]["purpose"] = purpose
            if isinstance(reply, CardCandidates) or getattr(reply, "selected_card", None):
                reply.purpose = purpose
            return reply

    def _handle(self, user, action, value, *, localized=False):
        now = self.clock()
        with self.lock:
            for key in list(self.sessions):
                if now - self.sessions[key]["time"] >= 300:
                    del self.sessions[key]
            session = self.sessions.get(user)
        if action == "select":
            if not session:
                return "查卡候选已过期或不存在，请先发送“查卡 关键词”。"
            index = int(value) - 1
            if index < 0 or index >= len(session["rows"]):
                return "序号不在当前候选范围内，请使用列表中的序号。"
            return self._reply_detail(session["rows"][index], localized=localized)
        if action == "next":
            if not session:
                return "查卡候选已过期或不存在，请先发送“查卡 关键词”。"
            if session["offset"] < len(session["rows"]):
                session["offset"] += 5
                if session["offset"] < len(session["rows"]):
                    return self._list(session)
            if not session["next"]:
                session["offset"] = max(0, ((len(session["rows"]) - 1) // 5) * 5)
                reply = self._list(session)
                return CardCandidates("已经是最后一页。\n" + reply, reply.candidates, offset=reply.offset)
            query, start = session["query"], session["next"]
        else:
            if not value.strip() or len(value) > 100:
                return "格式：查卡 关键词（最多100字），例如：查卡 闪刀。"
            query, start = self._alias(value.strip()), 0
            local_rows, approximate = self._local_lookup(query)
            if local_rows:
                if approximate:
                    return self._save_search_candidates(user, query, local_rows, 0, now)
                return self._show_search_results(user, query, local_rows, 0, now, localized=localized)
            key = normalize(query)
            public_exact = self._public_exact_cards(key)
            if len(public_exact) == 1:
                card = public_exact[0]
                with self.lock:
                    release = self.release_known.get(int(card["id"]))
                if release and 0 <= self.wall_clock() - release["checked_at"] < 86400:
                    return self._reply_detail(card, localized=localized)
            superpre = self._superpre_cards(query)
            exact = [card for card in superpre if key in (str(card["id"]), normalize(card["cn_name"]))]
            if not public_exact and len(exact) == 1:
                return self._reply_detail(exact[0], localized=localized)
        result = self._request("?" + urlencode({"search": query, "start": start}))
        rows = result.get("result")
        if not isinstance(rows, list):
            raise ValueError("missing results")
        rows = [r for r in rows if isinstance(r, dict) and str(r.get("id", "")).isdigit()]
        next_start = int(result.get("next") or 0)
        if action != "next":
            key = normalize(query)
            matches = [r for r in rows if key in {
                normalize(r.get(k, "")) for k in ("id", "cid", "cn_name", "sc_name", "md_name", "nwbbs_n", "cnocg_n", "jp_name", "en_name")
            }]
            if len(matches) == 1:
                with self.lock:
                    self.sessions.pop(user, None)
                return self._reply_detail(matches[0], localized=localized)
            ids = {int(row["id"]) for row in rows}
            superpre = [card for card in superpre if card["id"] not in ids]
            exact = [card for card in superpre if key in (str(card["id"]), normalize(card["cn_name"]))]
            if not matches and len(exact) == 1:
                return self._reply_detail(exact[0], localized=localized)
            rows = rows + superpre
            if not rows:
                return self._local_search(query, user, remote_unavailable=False, localized=localized)
            return self._show_search_results(user, query, rows, next_start, now, localized=localized)
        if not rows:
            return "没有找到卡片，请换卡名片段、多关键词或卡密。"
        return self._save_search_candidates(user, query, rows, next_start, now)

    def _show_search_results(self, user, query, rows, next_start, now, *, localized=False):
        rows = self._unique_cards(rows)
        if not rows:
            return "没有找到卡片，请换卡名片段、多关键词或卡密。"
        if len(rows) == 1:
            return self._reply_detail(rows[0], localized=localized)
        return self._save_search_candidates(user, query, rows, next_start, now)

    def _save_search_candidates(self, user, query, rows, next_start, now):
        session = {"query": query, "rows": rows[:100], "offset": 0,
                   "next": next_start, "time": now}
        with self.lock:
            self.sessions[user] = session
            self.sessions.move_to_end(user)
            while len(self.sessions) > 1000:
                self.sessions.popitem(last=False)
        return self._list(session)

    @staticmethod
    def _list(session):
        offset = session["offset"]
        lines = [f"“{session['query']}”的候选："]
        lines += [f"{i + 1}. {card_name(card)}（{int(card['id']):08d}）"
                  + ("［超先行］" if card.get("superpre") else "")
                  for i, card in enumerate(session["rows"]) if offset <= i < offset + 5]
        lines.append("2分钟内直接发数字查看，发 next 翻页。序号对应你在当前会话中的列表；群里有候选时同样无需@。")
        return CardCandidates("\n".join(lines), session["rows"][offset:offset + 5], offset=offset)
