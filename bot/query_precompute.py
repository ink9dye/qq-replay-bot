# -*- coding: utf-8 -*-
"""查询层磁盘预计算缓存（当前只用于构筑 build）。

设计：一个玩家一个 JSON 文件，原子写、权限 600；查询侧只读，脚本侧低峰写。
文件名用玩家名哈希，避免中文/长度/路径问题。
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from contextlib import nullcontext
from pathlib import Path
from tempfile import NamedTemporaryFile

CACHE_VERSION = 1
MISS = object()


def cache_root(data_dir) -> Path:
    return Path(data_dir) / "query-cache"


def cache_path(data_dir, player: str) -> Path:
    digest = hashlib.sha256(str(player).strip().encode("utf-8")).hexdigest()[:32]
    return cache_root(data_dir) / "build" / (digest + ".json")


def read_precomputed(data_dir, player: str, latest_replay_at: float = 0, *, allow_stale=False):
    """返回缓存 payload；不可用/过期/有更新录像时返回 MISS。"""
    if not data_dir:
        return MISS
    path = cache_path(data_dir, player)
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return MISS
    if not isinstance(doc, dict):
        return MISS
    if doc.get("version") != CACHE_VERSION or doc.get("player") != str(player):
        return MISS
    if "payload" not in doc:
        return MISS
    try:
        expires = float(doc.get("expires_at") or 0)
        cached_latest = float(doc.get("latest_replay_at") or 0)
    except (TypeError, ValueError):
        return MISS
    if expires <= time.time():
        return MISS
    if not allow_stale and cached_latest < float(latest_replay_at or 0):
        return MISS
    return doc["payload"]


def write_precomputed(data_dir, player: str, payload, latest_replay_at: float = 0,
                      ttl_seconds: int = 86400, *, snapshot_started_at: float | None = None) -> Path:
    path = cache_path(data_dir, player)
    path.parent.mkdir(parents=True, exist_ok=True)
    now = time.time()
    doc = dict(
        version=CACHE_VERSION,
        group="build",
        player=str(player),
        fetched_at=now,
        expires_at=now + max(60, int(ttl_seconds)),
        latest_replay_at=float(latest_replay_at or 0),
        snapshot_started_at=snapshot_started_at,
        payload=payload,
    )
    # A foreground and background process can publish the same player. Only
    # lock the final publish, and do not overwrite a newer snapshot.
    try:
        import fcntl
    except ImportError:
        fcntl = None
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", dir=path.parent, prefix=path.name + ".",
                                suffix=".tmp", encoding="utf-8", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(doc, stream, ensure_ascii=False)
        with (path.parent / ".write.lock").open("a") if fcntl else nullcontext() as lock:
            if lock is not None:
                fcntl.flock(lock, fcntl.LOCK_EX)
            if snapshot_started_at is not None:
                try:
                    previous = json.loads(path.read_text(encoding="utf-8"))
                    if (isinstance(previous, dict) and previous.get("version") == CACHE_VERSION
                            and previous.get("player") == str(player)
                            and float(previous["expires_at"]) > now
                            and float(previous.get("snapshot_started_at") or previous["fetched_at"])
                            > snapshot_started_at):
                        return path
                except (OSError, ValueError, TypeError, KeyError):
                    pass
            os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return path


def latest_replay_at(db, player):
    row = db.execute('SELECT MAX(recorded_at) FROM replays WHERE focus_player=?',
                     (player,)).fetchone()
    return float(row[0] or 0)


def read_build(db, data_dir, player, latest, now, *, allow_negative=False, allow_stale=False):
    payload = read_precomputed(data_dir, player, latest, allow_stale=allow_stale)
    if payload is None and allow_negative:
        return None
    if not isinstance(payload, dict):
        return MISS
    source = payload.get('source')
    if not isinstance(source, dict) or not isinstance(source.get('digest'), str):
        return MISS
    # An unchanged replay timestamp does not keep a dropped, expired or
    # explicitly excluded source eligible.
    eligible = db.execute(
        "SELECT 1 FROM stat_views v JOIN stat_games g ON g.digest=v.digest "
        "WHERE v.digest=? AND v.player=? AND g.expires_at>? "
        "AND (? OR EXISTS (SELECT 1 FROM stat_current_top100 m WHERE m.player=v.player)) "
        "AND NOT EXISTS (SELECT 1 FROM stat_exclusions e "
        "WHERE e.digest=v.digest AND (e.player='' OR e.player=v.player) "
        "AND e.scope='default')",
        (source['digest'], player.strip(), float(now), bool(allow_stale)),
    ).fetchone()
    return payload if eligible is not None else MISS


def collect_build(db, data_dir, replay_root, now, player):
    """Compute the normal web payload and names using the caller's read transaction."""
    from .statistics_dashboard import query
    from .web_perf_metrics import measure
    with measure('build_query_ms'):
        result = query(db, replay_root, now, player)
    if result:
        from .card_search import card_name
        from .statistics_card_names import index
        with measure('build_card_names_ms'):
            names = index(data_dir)
            for card in result.get('cards', []):
                info = names.get(str(card['code']), {})
                card['name'] = card_name(info) if info else '卡名暂缺'
    return result


def cleanup(data_dir, days: int = 7) -> int:
    """删除超过 days 天未更新的缓存文件；返回删除数。"""
    root = cache_root(data_dir) / "build"
    cutoff = time.time() - max(1, int(days)) * 86400
    removed = 0
    try:
        for path in root.glob("*.json"):
            try:
                if path.stat().st_mtime < cutoff:
                    path.unlink(missing_ok=True)
                    removed += 1
            except OSError:
                continue
    except OSError:
        pass
    return removed
