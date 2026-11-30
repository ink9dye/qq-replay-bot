# -*- coding: utf-8 -*-
"""QQ「对局胜率 [玩家名]」：主卡局/Side局的先攻、后攻小局胜率
+ 对前百饼图占比最高的5个具体卡组的大局（整场BO3）胜率。

口径（2026-11-17 用户纠正，最新构筑维度）：
- 直接复用 statistics_build_detail.query(scope='build') 的 matches，
  与构筑页当前构筑录像范围完全一致（28天、有效源、排除状态同源）；
  同场换备后的小局随场次保留，不另写构筑匹配算法；
- 主卡局 = 该场第 1 局；Side局 = 第 2/3 局；
- 先攻/后攻按该小局该玩家自己的座位（first_player=1/0），不用首局座位代替；
- 胜负明确才计入各分项，平局进分母；胜负未知不计入任何胜率，座位未知只进总体；
- 大局 = 同一场 BO3（observed_session_id 相同）按该玩家已收录小局汇总：
  胜局多即胜、负局多即负；打平/全未知/对手不唯一（或卡组无法识别）的场不计入；
- 对手卡组按该场第 1 局（主卡局）对手实际构筑命名，第 1 局缺失时依次取第 2/3 局
  ——同一场各小局的构筑推断与命名可能微差（如“鹰身亚马逊”/“亚马逊”），
  统一以主卡局为准，与「换备」的场次标签口径一致；
- Top5 卡组复用「单卡胜率」的前百饼图人数口径（每人最新有效首局、具体卡组）。
"""
from __future__ import annotations

import sqlite3
import threading
import time
from contextlib import closing
from pathlib import Path

CACHE_SECONDS = 30.0
CACHE_MAX = 16
POPULAR_LIMIT = 5
MIN_GAMES = 10       # 小局分项标“样本少”的门槛
MIN_MATCHES = 5      # 大局标“样本少”的门槛

_CACHE: dict = {}
_LOCK = threading.Lock()

_SECTION_LABELS = (
    ("main_first", "主卡局先攻"),
    ("main_second", "主卡局后攻"),
    ("side_first", "Side局先攻"),
    ("side_second", "Side局后攻"),
)


def _new_bucket():
    return dict(games=0, wins=0, losses=0, draws=0)


def _add(bucket, outcome):
    bucket["games"] += 1
    if outcome == "win":
        bucket["wins"] += 1
    elif outcome == "loss":
        bucket["losses"] += 1
    else:
        bucket["draws"] += 1


def _finalize(bucket, low_sample_after):
    result = dict(bucket)
    result["rate"] = 100.0 * bucket["wins"] / bucket["games"] if bucket["games"] else None
    result["low_sample"] = 0 < bucket["games"] < low_sample_after
    return result


def _compute(database, replay_root, now, player):
    from .statistics_build_detail import query as build_query
    from .card_statistics import _opponent_rows
    from .card_winrate import _popular_decks

    with closing(sqlite3.connect(Path(database).resolve().as_uri() + "?mode=ro",
                                uri=True, timeout=5)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        detail = build_query(db, Path(replay_root), float(now), str(player), scope='build')
        if detail is None:
            return dict(player=player, found=False)
        rows = [dict(row, observed_game_no=row['game_no'],
                     observed_session_id=row['session_id']) for row in detail['matches']]

        total = _new_bucket()
        sections = {key: _new_bucket() for key, _ in _SECTION_LABELS}
        outcome_unknown = 0
        seat_unknown = 0
        sessions: dict[str, dict] = {}
        game_order: dict[str, int] = {}
        for row in rows:
            outcome = row.get("outcome")
            game_no = row.get("observed_game_no")
            if isinstance(game_no, int) and game_no > 0:
                game_order[row["digest"]] = game_no
            if outcome not in ("win", "loss", "draw"):
                outcome_unknown += 1
            else:
                _add(total, outcome)
                section = None
                if isinstance(game_no, int) and game_no == 1:
                    section = "main"
                elif isinstance(game_no, int) and game_no >= 2:
                    section = "side"
                seat = row.get("first_player")
                if section and seat in (1, 0):
                    _add(sections["%s_%s" % (section, "first" if seat == 1 else "second")], outcome)
                else:
                    seat_unknown += 1
            session_id = row.get("observed_session_id")
            if isinstance(session_id, str) and session_id:
                session = sessions.setdefault(session_id, dict(digests=set(), wins=0, losses=0))
                session["digests"].add(row["digest"])
                if outcome == "win":
                    session["wins"] += 1
                elif outcome == "loss":
                    session["losses"] += 1

        opponents = _opponent_rows(db, {row["digest"] for row in rows}, views=rows)
        matches = {}
        for deck in _popular_decks(db, replay_root, now)[:POPULAR_LIMIT]:
            matches[deck["deck_type"]] = dict(deck_type=deck["deck_type"],
                                              players=deck["players"], share=deck["share"],
                                              games=0, wins=0, losses=0)
        undetermined = 0
        ambiguous = 0
        for session in sessions.values():
            other_players = set()
            deck = None
            for digest in sorted(session["digests"],
                                 key=lambda item: (game_order.get(item, 99), item)):
                for other in opponents.get(digest, ()):
                    if other["player"] != player:
                        other_players.add(other["player"])
                        if deck is None and other.get("deck_type"):
                            deck = other["deck_type"]
            if len(other_players) != 1 or deck is None:
                ambiguous += 1
                continue
            if session["wins"] > session["losses"]:
                result = "wins"
            elif session["losses"] > session["wins"]:
                result = "losses"
            else:
                undetermined += 1
                continue
            bucket = matches.get(deck)
            if bucket is None:
                continue
            bucket["games"] += 1
            bucket[result] += 1

        no_session = sum(1 for row in rows if not row.get("observed_session_id"))
        return dict(
            player=player,
            found=True,
            basis_build=dict(detail['selected'], deck_type=detail['person'].get('deck_type')),
            scope='build',
            total=_finalize(total, MIN_GAMES),
            sections={key: _finalize(value, MIN_GAMES)
                      for key, value in sections.items()},
            outcome_unknown=outcome_unknown,
            seat_unknown=seat_unknown,
            no_session=no_session,
            popular_rows=[dict(row, rate=(100.0 * row["wins"] / row["games"] if row["games"] else None),
                               low_sample=0 < row["games"] < MIN_MATCHES)
                          for row in matches.values()],
            popular_limit=POPULAR_LIMIT,
            undetermined=undetermined,
            ambiguous=ambiguous,
        )


def collect(database, replay_root, now, player):
    text = str(player or "").strip()
    if not text:
        raise ValueError("请写上玩家名，例如：对局胜率 玩家名")
    if len(text) > 100:
        raise ValueError("玩家名最多100字。")
    key = (str(Path(database).resolve()), text)
    current = time.monotonic()
    with _LOCK:
        hit = _CACHE.get(key)
        if hit is not None and 0 <= current - hit[0] < CACHE_SECONDS:
            return dict(hit[1])
    payload = _compute(database, replay_root, float(now), text)
    with _LOCK:
        _CACHE[key] = (time.monotonic(), payload)
        if len(_CACHE) > CACHE_MAX:
            for old in sorted(_CACHE, key=lambda item: _CACHE[item][0])[:len(_CACHE) - CACHE_MAX]:
                _CACHE.pop(old, None)
    return dict(payload)


def message(payload, *, now=None):
    """Render the overall, seat and popular-deck results for QQ."""
    from .reply_format import fits_phone, note, relative_time, result, section, title

    player = payload.get("player")
    if not payload.get("found"):
        return f"最近28天没有找到 {player} 的有效构筑。请核对玩家名后再试。"
    lines = [title(player, "对局胜率")]
    basis = payload.get("basis_build") or {}
    if basis:
        deck = basis.get("deck_type") or "卡组待识别"
        recorded = basis.get("recorded_at")
        age = f"（{relative_time(recorded, now if now is not None else time.time())}）" if recorded else ""
        lines.append(f"最新构筑：{deck}{age}")
    lines.append(f"总体 {result(payload.get('total') or {})}")
    sections = payload.get("sections") or {}
    paired, separate = [], []
    for key, label in (("main", "主卡"), ("side", "Side")):
        first = result(sections.get(f"{key}_first") or {}, compact=True)
        second = result(sections.get(f"{key}_second") or {}, compact=True)
        paired.append(f"{label} · 先攻 {first} · 后攻 {second}")
        separate.extend((f"{label}先攻 {first}", f"{label}后攻 {second}"))
    lines.extend(paired if all(map(fits_phone, paired)) else separate)
    rows = payload.get("popular_rows") or []
    if any(row["games"] for row in rows):
        lines.append(section("对前百热门卡组（大局）"))
        for index, row in enumerate(rows, 1):
            record = result(row) if row["games"] else "暂无"
            lines.append(f"{index} {row['deck_type']} {row['players']}人 {record}")
    else:
        lines.append(section("对前百热门卡组") + "暂无大局样本")

    notes = []
    for key, text in (
        ("outcome_unknown", "{}局胜负未知未计入"),
        ("seat_unknown", "{}局先后攻未知仅计入总体"),
        ("undetermined", "{}场胜负无法判定"),
        ("ambiguous", "{}场对手或卡组无法确定"),
        ("no_session", "{}局缺场次关联"),
    ):
        if payload.get(key):
            notes.append(text.format(payload[key]))
    if notes:
        lines.append(note(" · ".join(notes)))
    return "\n".join(lines)
