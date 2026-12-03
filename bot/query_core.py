# -*- coding: utf-8 -*-
"""查询平台数据层（T7，交接文档 v5）。

架构决策：/query-api/* 的统计数据不复制统计门户的查询与缓存体系，而是经
回环调用统计门户（127.0.0.1:8788）的 JSON API——roster 预热、300s 缓存、
重放分析批次复用等机制全部复用，数据与网页端天然一致；门户不可用时统一
按 PortalUnavailable 处理（外层转 503）。

门户鉴权：用 data/statistics-owner.key 的 owner secret 走
/statistics/access/<secret> 换 owner cookie（与 statistics_proxy 同一模式），
cookie 约 5 小时有效，过期自动重取一次再重试。门户 _route() 拒绝
Forwarded 类头与非常见 Host，因此这里不发任何转发头。
"""
from __future__ import annotations

from retention_policy import RETENTION_SECONDS

import json
import re
import unicodedata
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict
from pathlib import Path


class PortalUnavailable(Exception):
    """统计门户不可达/拒绝/响应异常。"""


class QueryRequestError(Exception):
    def __init__(self, error, status=400, retry_after=None):
        super().__init__(error)
        self.error, self.status, self.retry_after = error, status, retry_after


def query_player(value, required=False):
    if not isinstance(value, str):
        raise QueryRequestError('bad_player')
    text = value.strip()
    if not text:
        raise QueryRequestError('player_required' if required else 'bad_player')
    if (len(text) > 100 or '/' in text or '\\' in text
            or any(unicodedata.category(c) == 'Cc' for c in value)):
        raise QueryRequestError('bad_player')
    return text


def query_options(query, kind):
    """Strict parsing for new endpoints; leave legacy query semantics alone."""
    args = urllib.parse.parse_qs(query, keep_blank_values=True)
    evidence_options = {}
    if kind == 'profile':
        from .query_evidence import PROFILE_SECTIONS
        stale = args.pop('allow_stale', ['1'])
        sections = args.pop('sections', [','.join(PROFILE_SECTIONS)])
        if len(sections) != 1 or stale not in (['0'], ['1']):
            raise QueryRequestError('bad_param')
        names = sections[0].split(',')
        if any(name not in PROFILE_SECTIONS for name in names) or len(set(names)) != len(names):
            raise QueryRequestError('bad_param')
        evidence_options = dict(allow_stale=int(stale[0]), sections=sections[0])
    if kind == 'winrate':
        mode = args.pop('precomputed_only', ['0'])
        if mode not in (['0'], ['1']):
            raise QueryRequestError('bad_param')
        if mode == ['1']:
            stale = args.pop('allow_stale', ['1'])
            if stale not in (['0'], ['1']):
                raise QueryRequestError('bad_param')
            evidence_options = dict(precomputed_only=1, allow_stale=int(stale[0]))
    specs = {'usage': {'limit': (20, 1, 100)},
             'profile': {'limit': (20, 1, 20)}, 'flow': {}, 'winrate': {'limit': (20, 1, 20)},
             'side-plan': {'top': (6, 1, 12), 'recent': (5, 1, 10),
                           'min_side_games': (3, 1, 100),
                           'opponent_range': (200, 0, 200)}}[kind]
    allowed = set(specs) | ({'digest'} if kind == 'side-plan' else set())
    if set(args) - allowed or any(len(v) != 1 for v in args.values()):
        raise QueryRequestError('bad_param')
    result = evidence_options
    for key, (default, low, high) in specs.items():
        text = args.get(key, [str(default)])[0]
        if not re.fullmatch(r'[0-9]{1,10}', text):
            raise QueryRequestError('bad_param')
        value = int(text)
        if not low <= value <= high or key == 'opponent_range' and value not in (0, 200):
            raise QueryRequestError('bad_param')
        result[key] = value
    if kind == 'side-plan':
        digest = args.get('digest', [''])[0]
        if digest and not re.fullmatch('[0-9a-f]{64}', digest):
            raise QueryRequestError('bad_param')
        result['digest'] = digest
    return result


# (kind, view) is also checked when accepting a reply from the internal portal.
EVIDENCE_VIEWS = {
    'overview': ('meta_overview', None), 'matrix': ('matrix', 'table'),
    'matrix-cell': ('matrix', 'cell'), 'card-report': ('card_report', None),
    'decks': ('player_build_side', 'decks'), 'side-plan': ('player_build_side', 'side_plan'),
    'replay': ('replay_locator', None),
}


def evidence_request(path, query):
    """Parse the relative public/internal evidence path identically at both boundaries."""
    parts = path.split('/')
    if len(parts) == 2 and parts[0] == 'meta' and parts[1] in (
            'overview', 'matrix', 'matrix-cell', 'card-report'):
        route, entity = parts[1], None
    elif len(parts) == 3 and parts[0] == 'player' and parts[2] in ('decks', 'side-plan'):
        try:
            entity = query_player(urllib.parse.unquote(parts[1], errors='strict'), required=True)
        except (QueryRequestError, UnicodeError):
            raise QueryRequestError('bad_param') from None
        route = parts[2]
    elif len(parts) == 2 and parts[0] == 'replay':
        route, entity = 'replay', parts[1]
        if not re.fullmatch('[0-9a-f]{64}', entity):
            raise QueryRequestError('bad_param')
    else:
        raise QueryRequestError('not_found', 404)
    args = urllib.parse.parse_qs(query, keep_blank_values=True)
    if any(len(values) != 1 for values in args.values()):
        raise QueryRequestError('bad_param')
    values = {key: items[0] for key, items in args.items()}
    stale = values.pop('allow_stale', '1')
    if stale not in ('0', '1'):
        raise QueryRequestError('bad_param')
    options = {'allow_stale': int(stale)}
    if route == 'side-plan':
        options.update(query_options(urllib.parse.urlencode(values), 'side-plan'))
        return route, entity, options
    if route in ('matrix', 'matrix-cell', 'card-report'):
        for key in ('self_range', 'opponent_range'):
            value = values.pop(key, '200')
            if value not in ('100', '200', 'all'):
                raise QueryRequestError('bad_param')
            options[key] = value
        labels = ('deck',) if route == 'card-report' else ('row', 'column')
        if 'col' in values and route != 'card-report':
            if 'column' in values:
                raise QueryRequestError('bad_param')
            values['column'] = values.pop('col')
        for key in labels:
            if key in values:
                options[key] = query_player_label(values.pop(key))
            elif route == 'matrix-cell':
                raise QueryRequestError('bad_param')
        numbers = {'limit': (100, 1, 500)}
        if route == 'card-report':
            if 'min_games' in values:
                if 'min' in values:
                    raise QueryRequestError('bad_param')
                values['min'] = values.pop('min_games')
            numbers.update(min=(10, 0, 1000000), code=(None, 1, 4294967295))
        if 'threshold' in values:
            from decimal import Decimal
            raw = values.pop('threshold')
            if not re.fullmatch(r'[0-9]{1,3}(?:\.[0-9]{1,6})?', raw) or Decimal(raw) > 100:
                raise QueryRequestError('bad_param')
            options['threshold'] = format(Decimal(raw).normalize(), 'f')
        for key, (default, low, high) in numbers.items():
            if key in values:
                raw = values.pop(key)
                if not re.fullmatch('[0-9]{1,10}', raw) or not low <= int(raw) <= high:
                    raise QueryRequestError('bad_param')
                options[key] = int(raw)
            elif default is not None:
                options[key] = default
    if values:
        raise QueryRequestError('bad_param')
    return route, entity, options


def query_player_label(raw):
    if not raw.strip() or len(raw) > 128 or any(unicodedata.category(c) == 'Cc' for c in raw):
        raise QueryRequestError('bad_param')
    return raw.strip()


class PortalBusy(PortalUnavailable):
    """统计门户正在计算（可重试）；retry_after 来自门户或默认 3 秒。"""

    def __init__(self, retry_after: int = 3):
        super().__init__("portal_busy")
        self.retry_after = int(retry_after)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect)


class PortalClient:
    """回环访问统计门户的 JSON API。"""

    def __init__(self, base_url: str = "http://127.0.0.1:8788", secret_path=None,
                 timeout: float = 8.0, clock=time.time):
        self.base = str(base_url or "http://127.0.0.1:8788").rstrip("/")
        self.secret_path = Path(secret_path) if secret_path else None
        self.timeout = float(timeout)
        self.clock = clock
        self._cookie = ("", 0.0)

    def _session_cookie(self, force: bool = False, *, read_only=False) -> str:
        from .statistics_portal import COOKIE, owner_secret
        value, at = self._cookie
        if not force and value and self.clock() - at < 4 * 3600:
            return value
        if self.secret_path is None:
            raise PortalUnavailable("portal_secret_missing")
        url = f"{self.base}/statistics/access/{owner_secret(self.secret_path, create=not read_only)}"
        request = urllib.request.Request(url)
        try:
            _OPENER.open(request, timeout=self.timeout)
            raise PortalUnavailable("portal_access_no_redirect")
        except urllib.error.HTTPError as exc:
            if exc.code not in (301, 302, 303, 307):
                raise PortalUnavailable(f"portal_access_{exc.code}") from exc
            set_cookie = exc.headers.get("Set-Cookie") or ""
            exc.close()
        except (urllib.error.URLError, OSError) as exc:
            raise PortalUnavailable("portal_unreachable") from exc
        value = set_cookie.split(";", 1)[0].strip()
        if not value.startswith(COOKIE + "=") or len(value) <= len(COOKIE) + 1:
            raise PortalUnavailable("portal_cookie_invalid")
        self._cookie = (value, self.clock())
        return value

    def get_json(self, path: str, params: dict | None = None):
        evidence_mode = (path.startswith('/statistics/api/query-evidence/') or
                         (path == '/statistics/api/query-card/winrate'
                          and (params or {}).get('precomputed_only') == 1))
        query = ("?" + urllib.parse.urlencode(params)) if params else ""
        url = f"{self.base}{path}{query}"
        last: Exception | None = None
        for attempt in (1, 2):
            try:
                request = urllib.request.Request(
                    url, headers={"Cookie": self._session_cookie(force=attempt == 2, read_only=evidence_mode),
                                  **({"X-Query-Internal": "1"} if path.startswith(
                                      "/statistics/api/query-") else {})})
                with _OPENER.open(request, timeout=self.timeout) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except PortalUnavailable:
                raise
            except urllib.error.HTTPError as exc:
                body = b""
                try:
                    body = exc.read(65536 if path.startswith('/statistics/api/query-evidence/') else 4096)
                except OSError:
                    pass
                finally:
                    exc.close()
                if path.startswith('/statistics/api/query-') and exc.code == 404:
                    try:
                        missing = json.loads(body.decode('utf-8')).get('error')
                    except (ValueError, UnicodeError, AttributeError):
                        missing = None
                    if missing in ('no_build', 'card_not_found'):
                        raise QueryRequestError(missing, 404)
                if exc.code == 503 and body:
                    try:
                        doc = json.loads(body.decode("utf-8"))
                    except (ValueError, UnicodeError):
                        doc = None
                    if evidence_mode and isinstance(doc, dict) and doc.get('error') == 'evidence_not_ready':
                        return doc
                    if evidence_mode and isinstance(doc, dict) and doc.get('error') == 'evidence_disabled':
                        raise QueryRequestError('evidence_disabled', 503)
                    if isinstance(doc, dict) and doc.get("code") == "query_busy":
                        try:
                            retry = int(doc.get("retry_after") or 3)
                        except (TypeError, ValueError):
                            retry = 3
                        raise PortalBusy(max(2, min(retry, 5)))
                if exc.code == 403 and attempt == 1:
                    last = exc
                    continue  # cookie 失效：强制重取一次再试
                raise PortalUnavailable(f"portal_http_{exc.code}") from exc
            except (urllib.error.URLError, OSError, ValueError) as exc:
                raise PortalUnavailable("portal_unreachable") from exc
        raise PortalUnavailable("portal_session") from last


class QueryCore:
    """对 /query-api/* 的数据服务：门户透传 + 简单 TTL 缓存（计算放锁外）。

    store/share/replay_root/database 可选注入：提供后解锁 P3 的饼图与 /s/ 链接。"""

    def __init__(self, portal: PortalClient, clock=time.monotonic,
                 store=None, share=None, replay_root=None, database=None, data_dir=None):
        self.portal = portal
        self.clock = clock
        self.store = store
        self.share = share
        self.replay_root = Path(replay_root) if replay_root else None
        self.database = Path(database) if database else None
        self.data_dir = Path(data_dir) if data_dir else (self.database.parent if self.database else None)
        self._cache: OrderedDict = OrderedDict()
        self._lock = threading.Lock()
        self._owned_store = False
        self._cache_bytes = 0
        self._inflight: OrderedDict = OrderedDict()
        self._negative: OrderedDict = OrderedDict()
        self._binding_windows = {}
        self._binding_lock = threading.Lock()

    def close(self):
        if self._owned_store and self.store is not None:
            self.store.close()
            self._owned_store = False

    def _cached(self, key: tuple, ttl: float, fn):
        # 按 key 单飞：锁只保护字典，门户请求在锁外；不同 key 可并行。
        now = self.clock()
        with self._lock:
            neg = self._negative.get(key)
            if neg and neg[0] > now:
                raise PortalBusy(neg[1])
            hit = self._cache.get(key)
            if hit and hit[0] > now:
                self._cache.move_to_end(key)
                return hit[1]
            if key in self._inflight:
                raise PortalBusy(2)
            self._inflight[key] = now
            while len(self._inflight) > 64:
                self._inflight.popitem(last=False)
        try:
            value = fn()
        except PortalBusy as exc:
            with self._lock:
                self._negative[key] = (self.clock() + 2.5,
                                       max(2, min(int(getattr(exc, "retry_after", 3) or 3), 5)))
                while len(self._negative) > 64:
                    self._negative.popitem(last=False)
            raise
        finally:
            with self._lock:
                self._inflight.pop(key, None)
        size = len(json.dumps(value, ensure_ascii=False).encode("utf-8"))
        with self._lock:
            old = self._cache.pop(key, None)
            if old:
                self._cache_bytes -= old[2]
            if size <= 4 * 1024 * 1024:
                self._cache[key] = (self.clock() + ttl, value, size)
                self._cache_bytes += size
                while len(self._cache) > 32 or self._cache_bytes > 8 * 1024 * 1024:
                    _, expired = self._cache.popitem(last=False)
                    self._cache_bytes -= expired[2]
        return value

    def binding_get(self, identity):
        if self.store is None:
            raise PortalUnavailable('binding_store_unavailable')
        return dict(player=self.store.get_binding(identity))

    def _binding_write_allow(self, identity):
        if self.store is None:
            raise PortalUnavailable('binding_store_unavailable')
        now = self.clock()
        self._binding_windows = {key: [t for t in times if now - t < 60]
                                 for key, times in self._binding_windows.items()
                                 if times and now - times[-1] < 60}
        times = self._binding_windows.get(identity, [])
        if len(times) >= 10 or identity not in self._binding_windows and len(self._binding_windows) >= 4096:
            retry = max(1, int(60 - (now - times[0])) + 1) if times else 60
            raise QueryRequestError('busy', 429, retry)
        self._binding_windows[identity] = times + [now]

    def binding_set(self, identity, player):
        text = query_player(player, required=True)
        with self._binding_lock:
            self._binding_write_allow(identity)
            names = self.store.player_names()
            if text not in names:
                target = re.sub(r'\s+', ' ', text)
                matches = {name for name in names
                           if re.sub(r'\s+', ' ', name.strip()) == target}
                if len(matches) == 1:
                    text = matches.pop()
            changed = self.store.get_binding(identity) != text
            known = self.store.has_player(text)
            if changed:
                self.store.set_binding(identity, text, time.time())
        return dict(player=text, known=known, changed=changed)

    def binding_clear(self, identity):
        with self._binding_lock:
            self._binding_write_allow(identity)
            return dict(removed=self.store.delete_binding(identity))

    def side_plan(self, name, **options):
        params = dict(player=name, **options)
        key = ('side-plan', name, tuple(sorted(options.items())))
        return self._cached(key, 30.0, lambda: self.portal.get_json(
            '/statistics/api/query-side-plan', params))

    def published_evidence(self, path, query):
        from .query_evidence import validate_envelope_11
        route, entity, options = evidence_request(path, query)
        if route in ('decks', 'side-plan'):
            path = 'player/' + urllib.parse.quote(entity, safe='') + '/' + route
        if not options.get('digest'):
            options.pop('digest', None)
        doc = self.portal.get_json('/statistics/api/query-evidence/' + path, options)
        if (not validate_envelope_11(doc) or
                (doc.get('kind'), doc.get('view')) != EVIDENCE_VIEWS[route]):
            raise PortalUnavailable('invalid_evidence_envelope')
        identity = doc['meta']['provenance']['entity']
        if ((route == 'replay' and identity.get('replay_digest') != entity)
                or (route in ('decks', 'side-plan') and identity.get('player') != entity)
                or (doc['ok'] and options.get('digest') and identity.get('selected_digest') != options['digest'])):
            raise PortalUnavailable('invalid_evidence_identity')
        return doc

    def card_profile(self, code, **options):
        from .query_evidence import PROFILE_SECTIONS, validate_envelope_11
        envelope = self.portal.get_json('/statistics/api/query-evidence/card/profile',
                                        dict(code=code, **options))
        sections = options.get('sections', ','.join(PROFILE_SECTIONS)).split(',')
        if (not validate_envelope_11(envelope) or envelope.get('kind') != 'card_profile'
                or envelope['meta']['provenance']['entity']['requested_code'] != code
                or set(envelope['data']) != set(sections)):
            raise PortalUnavailable('invalid_evidence_envelope')
        return envelope

    def card_stat(self, kind, code, **options):
        params = dict(code=code, **options)
        if kind == 'winrate' and options.get('precomputed_only') == 1:
            from .query_evidence import validate_envelope
            envelope = self.portal.get_json('/statistics/api/query-card/winrate', params)
            if not validate_envelope(envelope) or envelope.get('meta', {}).get('precomputed_only') is not True:
                raise PortalUnavailable('invalid_evidence_envelope')
            return envelope
        key = ('card-stat', kind, code, tuple(sorted(options.items())))
        payload = self._cached(key, 300.0, lambda: self.portal.get_json(
            '/statistics/api/query-card/' + kind, params))
        if not isinstance(payload, dict):
            raise PortalUnavailable('invalid_card_stat')
        return dict(payload, requested_code=code)

    def top100(self):
        # 门户对 roster 有 300s 缓存 + 后台预热；这里再兜一层，避免门户重启后的冷查询打到用户。
        return self._cached(("roster",), 300.0, lambda: self.portal.get_json("/statistics/api/roster"))

    def player_history(self, name: str):
        return self._cached(("history", name), 60.0,
                            lambda: self.portal.get_json("/statistics/api/player-history", {"player": name}))

    def player_pt(self, name: str):
        return self._cached(("pt", name), 60.0,
                            lambda: self.portal.get_json("/statistics/api/pt-history", {"player": name}))

    def player_decks(self, name: str):
        latest = 0.0
        if self.store is not None:
            try:
                rows = self.store.replays_for_player(name) or []
                latest = max((float(row.get("recorded_at") or 0) for row in rows), default=0.0)
            except Exception:
                latest = 0.0
        if self.data_dir is not None:
            from .query_precompute import MISS, read_precomputed
            hit = read_precomputed(self.data_dir, name, latest)
            if hit is not MISS:
                return hit
        payload = self._cached(("decks", name), 300.0,
                               lambda: self.portal.get_json("/statistics/api/build", {"player": name}))
        return self._with_side(name, payload)

    def _side_cards(self, name: str):
        """构筑页的推测 Side（只读）：/query-api 的 decks 也要能带 Side。

        优先在本进程用只读连接算，避免门户 /statistics/api/build-detail 的 3 秒锁超时
        （门户会 503）。没有 database/replay_root 时退回门户。
        """
        try:
            detail = self._cached(("build-detail", name), 300.0,
                                  lambda: self._build_detail_inprocess(name))
        except Exception:
            return None
        if not isinstance(detail, dict):
            return None
        side = detail.get("inferred_side") or {}
        return dict(cards=side.get("cards") or [],
                    complete=bool(side.get("complete")),
                    conflict=bool(side.get("conflict")),
                    reason=str(side.get("reason") or ""),
                    order=detail.get("side_order") or [])

    def _build_detail_inprocess(self, name: str):
        """和构筑页同一份 build_detail 逻辑，只取 Side；读事务只读、不写库。"""
        if not self.database or not self.replay_root:
            return self.portal.get_json("/statistics/api/build-detail", {"player": name})
        import sqlite3
        from contextlib import closing

        from .card_search import card_name
        from .statistics_build_detail import query as build_detail
        from .statistics_card_names import index

        path = Path(self.database).resolve()
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=15)) as db:
            db.row_factory = sqlite3.Row
            db.execute("BEGIN")
            detail = build_detail(db, Path(self.replay_root), self.clock(), name, None, "build")
        if isinstance(detail, dict):
            names = index(path.parent)
            for card in (detail.get("inferred_side") or {}).get("cards") or []:
                info = names.get(str(card.get("code")))
                card["name"] = card_name(info) if info else "卡名暂缺"
        return detail

    def _with_side(self, name: str, payload):
        """把推测 Side 按主卡/额外的同一形状并入 cards（partition=side、inferred=true）。"""
        if not isinstance(payload, dict):
            return payload
        side = self._side_cards(name)
        if not side:
            return payload
        cards = [dict(card) for card in (payload.get("cards") or []) if isinstance(card, dict)]
        seen = {(str(card.get("code")), str(card.get("partition"))) for card in cards}
        order = {str(code): index for index, code in enumerate(side.get("order") or [])}
        extra = []
        for card in side.get("cards") or []:
            if not isinstance(card, dict):
                continue
            item = dict(card)
            item["partition"] = "side"
            item["inferred"] = True
            if (str(item.get("code")), "side") in seen:
                continue
            extra.append(item)
        extra.sort(key=lambda item: order.get(str(item.get("code")), 999))
        result = dict(payload)
        result["cards"] = cards + extra
        result["side_inferred"] = dict(complete=side["complete"], conflict=side["conflict"],
                                       reason=side["reason"], order=side.get("order") or [])
        return result

    def player_replays(self, name: str, identity: str = ""):
        """返回录像列表；提供 store/replay_root 时使用查询 API 的认证下载 URL。

        不再创建公开分享链接：旧安卓的 QueryApi.downloadBytes() 会给
        ``/query-api/replay/<id>`` 带 Bearer 令牌，因此不需要 public_base_url，
        也不会每 3 秒重试就写一条 share_links。
        """
        if self.store is not None and self.replay_root is not None:
            return self._cached(("replay-items", name), 30.0,
                                lambda: self._replay_items(name))
        return self._cached(("replays", name), 30.0,
                            lambda: self.portal.get_json("/statistics/api/recordings", {"player": name}))

    def _replay_items(self, player: str) -> dict:
        from .share import safe_replay_file
        cutoff = time.time() - RETENTION_SECONDS
        rows = [row for row in (self.store.replays_for_player(player) or [])
                if float(row.get("recorded_at") or 0) >= cutoff
                and safe_replay_file(self.replay_root, row["rel_path"])][-1000:]
        items = [dict(id=row.get("id"), name=Path(row["rel_path"]).name,
                      recorded_at=row.get("recorded_at"),
                      url=f"/query-api/replay/{int(row['id'])}") for row in rows]
        return dict(ok=True, items=items, link=None)

    def replay_file(self, replay_id: int):
        """认证下载端点用：返回 (Path, row) 或 None；限制 28 天和录像根目录。"""
        if self.store is None or self.replay_root is None:
            return None
        try:
            row = self.store.get_replay(int(replay_id))
        except (TypeError, ValueError):
            return None
        if not row:
            return None
        if float(row.get("recorded_at") or 0) < time.time() - RETENTION_SECONDS:
            return None
        from .share import safe_replay_file
        path = safe_replay_file(self.replay_root, row.get("rel_path") or "")
        if path is None:
            return None
        return path, row

    def pie(self):
        """P3：前百卡组分布（top100_pie.collect 纯数据层；OCG 饼图无现成数据源，见 v5 默认决策 #2）。"""
        if self.database is None or self.replay_root is None:
            raise PortalUnavailable("pie_unavailable")
        def result():
            data = self.top100()
            items = [dict(name=str(row['name']), count=int(row['players']))
                     for row in data.get('deck_distribution', []) if int(row.get('players', 0)) > 0]
            return dict(items=items, pie=data.get('deck_pie'),
                        covered=int(data.get('covered_players', 0)),
                        current=int(data.get('current_players', 0)),
                        unidentified=int(data.get('unidentified_players', 0)))
        return self._cached(("pie",), 300.0, result)

    # ---- P4：订阅（写操作，双闸：账号 writes + 全局 writes_enabled） ------
    def subscription_list(self, identity: str) -> dict:
        if self.store is None:
            raise PortalUnavailable("store_unavailable")
        subs = self.store.list_subscriptions(identity)
        return dict(items=[dict(player=s["player"], rank_top=s.get("rank_top"),
                                notify=bool(s.get("notify"))) for s in subs])

    def subscribe(self, identity: str, player: str, rank_top=None, notify: bool = False) -> dict:
        """与 QQ「订阅」同表同语义（rank_top None=全部；notify False=静默）。
        调用方负责双闸校验（watch_api 层）。"""
        if self.store is None:
            raise PortalUnavailable("store_unavailable")
        player = str(player or "").strip()
        if not player or len(player) > 128:
            raise ValueError("bad_player")
        if rank_top is not None and (type(rank_top) is not int or not 1 <= rank_top <= 100):
            raise ValueError("bad_rank_top")
        row = self.store.upsert_subscription(identity, player, rank_top, bool(notify), time.time())
        return dict(player=row["player"], rank_top=row.get("rank_top"), notify=bool(row.get("notify")))

    def unsubscribe(self, identity: str, player: str) -> dict:
        if self.store is None:
            raise PortalUnavailable("store_unavailable")
        player = str(player or "").strip()
        if not player or len(player) > 128:
            raise ValueError("bad_player")
        ok = self.store.delete_subscription(identity, player)
        return dict(removed=bool(ok), player=player)

    # ---- P2：搜索与单卡 --------------------------------------------------
    def search_players(self, q: str):
        return self._cached(("psearch", q), 60.0,
                            lambda: self.portal.get_json("/statistics/api/player-search", {"q": q}))

    def search_cards(self, q: str):
        """卡名/卡号检索（门户 card-search，含本地卡库兜底）。
        「卡组搜索」也走这里：卡名 -> code -> card-metrics 的 by_deck 给出携带构筑分布。"""
        return self._cached(("csearch", q), 60.0,
                            lambda: self.portal.get_json("/statistics/api/card-search", {"q": q}))

    def search_decks(self, q: str):
        data = self.top100()
        key = q.casefold()
        items = [dict(row) for row in data.get('deck_distribution', [])
                 if key in str(row.get('name', '')).casefold()]
        return dict(items=items[:30], limited=len(items) > 30)

    def card_details(self, code: int):
        return self._cached(("cdetail", code), 600.0,
                            lambda: self.portal.get_json("/statistics/api/card-info", {"code": code}))

    def card_metrics(self, code: int, partition: str = "main"):
        """携带率/胜率（card_statistics 透传：metrics + by_deck 构筑分布）。"""
        return self._cached(("cmetrics", code, partition), 300.0,
                            lambda: self.portal.get_json("/statistics/api/card-metrics",
                                                         {"code": code, "partition": partition}))


def _admin_call(base_url: str, admin_token: str, action: str, identity: str,
                timeout: float = 4.0) -> dict:
    """回环调 collector 管理接口。

    返回 {ok, code, code_expires_at, identity} 或 {ok:False, error, status}。
    激活码只出现在本返回值里，调用方负责只通过 QQ 私聊展示、不写日志。
    """
    request = urllib.request.Request(
        f"{base_url.rstrip('/')}/query-api/admin/{action}",
        data=json.dumps({"identity": str(identity or "")}).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "X-Admin-Token": str(admin_token or "")})
    try:
        with _OPENER.open(request, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            return json.loads(exc.read().decode("utf-8"))
        except ValueError:
            return dict(ok=False, error=f"http_{exc.code}", status=exc.code)
    except (urllib.error.URLError, OSError):
        return dict(ok=False, error="query_service_unavailable", status=503)


def admin_issue(base_url: str, admin_token: str, identity: str, timeout: float = 4.0) -> dict:
    """QQ「开通查询」首次开通：建号并取一次性激活码；已有账号返回 already_provisioned。"""
    return _admin_call(base_url, admin_token, "issue", identity, timeout)


def admin_reissue(base_url: str, admin_token: str, identity: str, timeout: float = 4.0) -> dict:
    """QQ「开通查询」自助重发：旧待用码作废、发新一次性码；不动已有令牌。
    账号不存在或已停用返回 not_found（停用账号不能靠自助恢复）。"""
    return _admin_call(base_url, admin_token, "reissue", identity, timeout)
