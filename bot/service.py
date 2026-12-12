# -*- coding: utf-8 -*-
"""把订阅、观战保存、分享链接和 QQ 私聊接在一起。"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import random
import re
import sqlite3
import subprocess
import sys
import threading
import time
from datetime import datetime
from contextlib import closing
from pathlib import Path
from typing import Optional
from urllib.parse import urlsplit

from .card_extras import CardExtras
from .account_guard import webui_login_id
from .card_search import CardReply, CardSearch
from .qq_history_reply import QQPlayerHistory
from .price_reservations import PriceReservations
from .commands import HELP, PRICE_HELP, parse_command
from .roles import normalize_roles
from .replay_window import REPLAY_WINDOW_SECONDS, replay_in_window
from .qq import OneBotClient, event_text, group_command_text
from .qq_diagnostics import (observe, observed_lock, observed_thread, phase,
                             active_diagnostics, command_operation)
from .share import ShareApp, ShareServer, format_time, safe_replay_file
from .store import Store
from .watch_core import (
    RankRule,
    arena_rank_number,
    decks_from_replay,
    rank_is_within,
    ranks_from_filename,
    replay_recorded_time,
    safe_filename_part,
    serve,
)


_UPLOAD_FOLDER_UNSAFE = re.compile(r"[^0-9A-Za-z._\-()\u4e00-\u9fff ]+")
_WHITESPACE = re.compile(r"\s+")

# 组合命名（卡组自动命名）增量重算：每次循环最多重算多少个构筑，
# 以及没有新录像时重建待办清单的最小间隔（秒）。改组合名/改阈值后
# 全站版本串变化，待重算数量会远超“初始化”阈值，必须按批推进而不是整体跳过。
# 全量重算只捡机器空闲的空档做：改名本身走定向重算（series_naming.rename_builds），
# 这里追的是历史构筑，不该和实时录制/页面查询抢 CPU。
SERIES_NAME_BATCH = 200
SERIES_BACKLOG_INTERVAL = 300
# 机器一直忙时的“小步”兜底：每半小时只推 50 副，保证最终能追平又不抢 CPU。
SERIES_TRICKLE_BATCH = 50
SERIES_TRICKLE_INTERVAL = 1800
# 组合命名维护自身的节奏（秒）：不依赖 sync_replay_facts 何时返回。
SERIES_MAINTAIN_INTERVAL = 120
SERIES_IDLE_LOAD = float(os.environ.get("YGOPRO_SERIES_IDLE_LOAD") or 0)


def series_idle_enough(limit=None):
    """机器是否空闲到可以跑一批命名重算；取不到负载时按空闲处理。"""
    limit = SERIES_IDLE_LOAD if limit is None else float(limit)
    if limit <= 0:
        limit = max(1.0, (os.cpu_count() or 2) * 0.6)
    try:
        return os.getloadavg()[0] < limit
    except (OSError, AttributeError):
        return True



def upload_folder_part(text: str, fallback: str = "unknown") -> str:
    """上传接口（bot/watch_api.py 的 _safe_part）写录像目录时的同名口径。

    上传端会把 @、引号、假名等替换成 "_" 并按 80 字截断，与本地保存用的
    watch.safe_filename_part 不同；查找已存在的录像目录时两种口径都要认。
    """
    cleaned = _UPLOAD_FOLDER_UNSAFE.sub("_", str(text or "")).strip(" .")
    return cleaned[:80] or fallback


def player_folders(name: str) -> tuple[str, ...]:
    """同一玩家可能出现的录像目录名：本地保存口径与上传接口口径。"""
    return tuple(dict.fromkeys((safe_filename_part(name), upload_folder_part(name))))


def system_clock() -> float:
    """生产时钟。每次读取都是当前时间，不会停在进程启动的那一刻。"""
    return time.time()


class TextPages(str):
    """多页纯文本回复：str 兼容现有单条发送，pages 供慢命令任务逐条发送。"""

    def __new__(cls, pages):
        pages = [str(page) for page in pages]
        value = super().__new__(cls, "\n\n".join(pages))
        value.pages = pages
        return value



class ManualClock:
    """测试注入的时钟。只有显式修改 now 时，读到的时间才会变化。"""

    def __init__(self, now: float):
        self.now = float(now)

    def __call__(self) -> float:
        return self.now


# 慢命令先回一句“正在…”，结果再单独发：和既有“构筑图生成中”“历史查询中”“查价中”
# 保持一致的体验。只给确实要等几秒以上的命令加，避免每条指令都刷屏。
SLOW_COMMAND_HINTS = {
    "card_profile": "卡片资料读取中，完成后合并为一条聊天记录。",
    "card_select": "卡片读取中，完成后把结果发到这里。",
    "card_next": "正在读取下一页卡片候选。",
    "stats_page": "正在生成统计链接，约几秒…",
    "replays": "正在读取录像目录，约几秒…",
    "top100_pie": "正在读取前百饼图，完成后发到这里。",
    "top100_hot_cards": "热卡读取中，完成后合并为一条聊天记录。",
    "card_usage": "使用量统计中，约几秒…",
    "card_flow": "单卡流向统计中，约几秒…",
    "card_winrate": "单卡胜率统计中，约几秒；完成后合并为一条聊天记录。",
    "card_search": "查卡中，完成后把结果发到这里。",
    "top100_deck": "前百构筑请求已收到，按顺序处理；完成后把结果发到这里。",
    "side_plan": "换备统计中，约几秒…",
    "deck_winrate": "正在读取前200内战胜率，数据刷新期间会等待更新，完成后发到这里。",
    "game_winrate": "胜率统计中，约几秒…",
}

# 「绑定mc」后再发玩家名的等待时间：只认同一 QQ 号的下一条文字消息。
BIND_PENDING_SECONDS = 120.0

_PLAYER_DEFAULT_LABELS = {
    "player_history": "历史",
    "deck_build": "构筑",
    "replays": "录像",
    "side_plan": "换备",
    "player_profile": "玩家",
}


def _history_label(command):
    month_start = command.get("month_start")
    if month_start is not None:
        return f"{month_start.month}月历史"
    return "当月历史" if command.get("monthly") else "历史"


def join_rules(subscriptions: list[dict]) -> tuple[list[str], list[RankRule]]:
    """同一玩家只保留一份观战需求。有人要全部对局时直接观战，否则用最宽的名次。"""
    always: list[str] = []
    loosest: dict[str, int] = {}
    for sub in subscriptions:
        name = sub["player"]
        if sub["rank_top"] is None:
            if name not in always:
                always.append(name)
        else:
            loosest[name] = max(loosest.get(name, 0), int(sub["rank_top"]))
    rules = [RankRule(name, top) for name, top in loosest.items() if name not in always]
    return always, rules


def subscription_accepts(sub: dict, replay: dict) -> bool:
    """录像在订阅同一玩家的用户间共享。只按玩家、对手排名条件判断，最近28天由调用方另行限制。"""
    if replay["focus_player"] != sub["player"]:
        return False
    if sub["rank_top"] is None:
        return True
    opponents = [
        name
        for name in replay["players"]
        if name and name != "[Server]" and name != sub["player"]
    ]
    if not opponents:
        return False
    return any(rank_is_within(replay["ranks"].get(name), int(sub["rank_top"])) for name in opponents)


def join_mode_value(value) -> str:
    """房间口令模式：auto（有凭证用萌卡口令）/ plain（口令=房间号）/ mycard。"""
    mode = str(value or "").strip().lower()
    return mode if mode in ("auto", "plain", "mycard") else "auto"


def url_items(value) -> list[str]:
    """房间列表/推送地址只接受非空字符串；配置写错时宁可为空，也不猜。"""
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if isinstance(item, str) and item.strip()]


def room_items(value) -> list:
    """直连房间只接受房间号字符串或 {id,title} 字典。"""
    if not isinstance(value, list):
        return []
    rooms = []
    for item in value:
        if isinstance(item, str) and item.strip():
            rooms.append(item.strip())
        elif isinstance(item, dict):
            room_id = str(item.get("id") or "").strip()
            title = str(item.get("title") or "").strip()
            if room_id or title:
                rooms.append({"id": room_id, "title": title or room_id})
    return rooms


PUBLIC_BASE_MAX_AGE_SECONDS = 300.0

_PRIVATE_HOST_PREFIXES = ("192.168.", "10.", "127.", "172.16.", "172.17.", "172.18.", "172.19.",
                          "172.20.", "172.21.", "172.22.", "172.23.", "172.24.", "172.25.",
                          "172.26.", "172.27.", "172.28.", "172.29.", "172.30.", "172.31.")


def valid_public_https(base) -> str:
    """只接受"非本机/非内网的 https 地址"；其它一律返回空串（调用方回退）。"""
    text = str(base or "").strip().rstrip("/")
    if not text.startswith(("https://", "http://")):
        return ""
    try:
        host = (urlsplit(text).hostname or "").lower()
    except ValueError:
        return ""
    if not host or host in {"127.0.0.1", "localhost", "::1", "0.0.0.0"}:
        return ""
    if host.startswith(_PRIVATE_HOST_PREFIXES):
        return ""
    return text


def read_external_public_base(data_dir, fallback="", *, max_age=PUBLIC_BASE_MAX_AGE_SECONDS,
                              now=None) -> str:
    """读独立 share 进程写的 data/share-public-base.json。

    文件缺失/过期/损坏 → 用 config 的 public_base_url；结果仍必须是"非本机 https"，
    否则返回空串（QQ 会提示未配置公网地址，而不是发一个 127.0.0.1 的假链接）。
    """
    from .share_service import read_public_base, share_public_base_path
    moment = time.time() if now is None else float(now)
    try:
        path = share_public_base_path(data_dir)
        fresh = path.is_file() and (moment - path.stat().st_mtime) <= float(max_age)
    except OSError:
        fresh = False
    value = read_public_base(data_dir, fallback) if fresh else fallback
    return valid_public_https(value)


def _enroll_reply(result: dict, code_hours: int) -> str:
    """「开通查询」结果 → 用户回复文案。纯函数，便于单测。"""
    if result.get("ok"):
        head = ("已重新发放查询激活码（之前收到的旧码已作废）。" if result.get("reissued")
                else "已开通查询账号。")
        return (f"{head}\n登录账号：{result.get('identity')}\n"
                f"激活码：{result.get('code')}\n"
                f"每个激活码 {code_hours} 小时内有效、只能使用一次；请勿泄露。\n"
                f"以后需要新的激活码，再私聊发送“开通查询”即可。\n"
                f"在安卓端「我的-登录」里填上面的账号和激活码即可登录。")
    error = result.get("error")
    if error == "already_provisioned":
        return "查询账号已存在，但激活码重发失败；请稍后再试或联系管理员。"
    if error == "not_found":
        if result.get("after_reissue"):
            return "查询账号已被停用，不能自助重发激活码；请联系管理员恢复。"
        return "查询账号不存在，请先发送“开通查询”。"
    return "查询服务暂不可用，请稍后再试。"


def _profile_body(reply, player):
    lines = str(reply).splitlines()
    return '\n'.join(line.replace(f'录像 {player}', '录像 玩家名') for line in lines
                     if line != f'玩家：{player}'
                     and not line.startswith((f'{player} · ', '口径：')))


def _profile_preview(player, recent, monthly, deck):
    first = [player]
    if recent.get('rank'):
        first.append(f"#{recent['rank']}")
    if recent.get('score') is not None:
        first.append(f"{recent['score']:.0f}分")
    if recent.get('rate') is not None:
        first.append(f"近{recent['sample']}局 {recent['rate']:.0f}%")
    second = [deck] if deck else []
    if monthly.get('delta') is not None:
        second.append(f"{monthly['month']}月 {monthly['delta']:+d}")
    return '\n'.join(' · '.join(parts) for parts in (first, second) if parts)


class BotService:
    def __init__(self, config: dict, root: Path, clock=None, roles=None):
        # roles=None 仍是全开；拆分后每个进程只跑自己的任务，但共用同一个库。
        self.roles = normalize_roles(roles)
        self._started_at = time.time()
        self.config = config
        from .statistics_quality import enable as enable_quality_filter
        quality = (config.get('statistics') or {}).get('quality_filter') or {}
        enable_quality_filter(bool(quality.get('enabled')))
        self.root = Path(root)
        self.data_dir = Path(config.get("data_dir") or (self.root / "data"))
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.ygopro_dir = Path(str(config.get("ygopro_dir") or r"D:\MyCardLibrary\ygopro"))
        self.replay_root = Path(str(config.get("replay_dir") or (self.data_dir / "replays")))
        self.deck_dir = Path(str(config.get("deck_dir") or (self.data_dir / "decks")))
        self.replay_root.mkdir(parents=True, exist_ok=True)
        self.deck_dir.mkdir(parents=True, exist_ok=True)
        (self.data_dir / "logs").mkdir(parents=True, exist_ok=True)
        self.log_path = self.data_dir / "logs" / "bot.log"
        self.clock = system_clock if clock is None else clock
        self.store = Store(self.data_dir / "bot.sqlite3")
        self._fact_signatures = {}
        self._top100_enabled = bool(config.get('_pycharm_watch_entry')) and (config.get('statistics') or {}).get('top100_enabled', True) is not False
        self._capture_status_written = 0.0
        self._classification_rules_signature = None
        self._series_lock = threading.Lock()
        self._series_rules_signature = None
        self._series_backlog = []
        self._series_backlog_signature = None
        self._series_backlog_at = 0.0
        self._series_idle_skipped = False
        self._series_trickle_at = 0.0
        # 事实/录像索引只由观战进程写（设计：只有 collector 写事实库）。
        # 拆分后的 QQ 进程只读同一份库，启动时不再扫描录像、不再补写事实表，
        # 这样重启 QQ 窗口不会和正在录的观战抢写锁；M3 再把 QQ 的写请求交给 collector。
        # 索引可能扫描上千个旧录像（解析很慢），放到 run() 里后台执行，避免挡住分享端口。
        self._index_on_start = "watch" in self.roles
        share_cfg = config.get("share") or {}
        qq_cfg = config.get("qq") or {}
        self.link_hours = float(share_cfg.get("link_hours") or 5)
        self.share = ShareApp(
            self.store,
            self.replay_root,
            self.clock,
            public_base_url=str(share_cfg.get("public_base_url") or ""),
            bind_host=str(share_cfg.get("bind_host") or "127.0.0.1"),
            bind_port=int(share_cfg.get("bind_port", 8787)),
            link_hours=self.link_hours,
        )
        self.share.web_remote_only = os.environ.get('YGO_STATISTICS_REMOTE_ONLY') == '1'
        if bool(config.get('_pycharm_watch_entry')):
            try:
                if os.environ.get('YGO_STATISTICS_REMOTE_ONLY') == '1':
                    from .statistics_gateway import StatisticsGateway
                    self.share.statistics_portal=StatisticsGateway(self.data_dir/'statistics-owner.key')
                else:
                    from .statistics_portal import StatisticsPortal, owner_secret
                    secret=owner_secret(self.data_dir/'statistics-owner.key')
                    self.share.statistics_portal=StatisticsPortal(self.store.path,self.replay_root,self.clock,secret)
            except (OSError,ValueError):
                print('本机统计入口暂不可用：入口凭据文件无法安全读取。')
        self.share_server = ShareServer(self.share)
        self.tunnel = None
        self._public_status = None
        # share.mode=process（或 tunnel_owner=share）：分享与隧道都归独立 share_service，
        # QQ/watch 不再建自己的隧道，公网 base 直接读 share 进程写的 share-public-base.json；
        # 文件缺失/过期/损坏时回退 config 的 public_base_url（且必须是 非本机 https）。
        self._external_public_base = (
            self.share_external()
            or str(share_cfg.get("tunnel_owner") or "").strip().lower() == "share"
        )
        if self._external_public_base:
            fallback_base = str(share_cfg.get("public_base_url") or "")
            self.share.public_url_provider = (
                lambda: read_external_public_base(self.data_dir, fallback_base)
            )
        elif share_cfg.get("quick_tunnel") is True:
            self.tunnel = self.build_tunnel(share_cfg)
            self.share.public_url_provider = self.tunnel.current_url
        self.admins = {str(item) for item in (qq_cfg.get("admins") or [])}
        self.users = {str(item) for item in (qq_cfg.get("users") or [])}
        self.allow_all_users = qq_cfg.get("allow_all_users") is True
        self.group_commands = qq_cfg.get("group_commands") is True
        self.group_without_at = qq_cfg.get('group_without_at', True) is True
        self._webui_password = str(qq_cfg.get("webui_password") or "")
        self.qq: Optional[OneBotClient] = None
        self._deliver_lock: Optional[asyncio.Lock] = None
        self._guess_reveal_lock: Optional[asyncio.Lock] = None
        self.card_search = CardSearch(self.data_dir)
        self.card_extras = CardExtras(self.data_dir, self.card_search)
        from .ocg_pie import OcgPie
        self.ocg_pie = OcgPie(self.data_dir)
        self.player_history = QQPlayerHistory(log=self.write_log)
        # 价格库可能被 price-watch 占用：不在这里打开，第一次用到“预定”时再连。
        self._price_db = (self.config.get("price_watch") or {}).get("db")
        self._price_reservations = None
        self._price_ui_lock = threading.Lock()
        self._price_quote_tasks = set()
        self._history_tasks = set()
        self._deck_cache = {}
        self._top100_deck_candidates = {}
        self._statistics_command_lock = None
        self._top100_views_lock = threading.Lock()
        self._top100_views_cache = None
        self._deck_tasks = set()
        self._slow_tasks = set()
        self._profile_tasks = set()
        # 群内保密命令私聊发送失败后，给该用户一次性的私聊重发允许（10 分钟有效期）
        self._confidential_retry = {}
        # 「绑定mc」之后等待同一 QQ 号发来玩家名的临时状态（只在内存，重启即失效）
        self._bind_pending = {}
        # 名字空格归一用的玩家名清单：查询要扫 6 万行，缓存 5 分钟。
        self._player_names_cache = (0.0, [])
        self._known_replays_at = 0.0
        self._known_replays = set()

    @property
    def price_reservations(self):
        if self._price_reservations is None:
            self._price_reservations = PriceReservations(self._price_db)
        return self._price_reservations

    def authorized(self, user_id) -> bool:
        text = str(user_id)
        return (self.allow_all_users and text.isdigit() and int(text) > 0) or text in self.admins or text in self.users

    def _statistics_allowed(self, user_id, conversation: str = "") -> bool:
        cfg = self.config.get("statistics") or {}
        group = conversation.split(":", 1)[1] if conversation.startswith("group:") else ""
        if group:
            return group in {str(x) for x in (cfg.get("allowed_groups") or [])}
        owners = {str(x) for x in (cfg.get("private_users") or [])}
        return str(user_id) in owners

    def help_text(self, user_id, conversation: str = "", category: str = "") -> str:
        """帮助清单：保密功能只对名单内的群/人显示（与令牌分发同一份名单）。"""
        from .watch_token_command import confidential_allowed
        from .help import detail
        text = detail(category) if category else HELP
        if not confidential_allowed(self, user_id, conversation):
            text = "\n".join(line for line in text.splitlines()
                             if not line.startswith(("统计：", "观战设备：", "统计对局：",
                                                     "开通查询：", "令牌分发：")))
        from .watch_token_command import delegated_user
        if category in ("", "查玩家") and delegated_user(user_id) and confidential_allowed(self, user_id, conversation):
            text += "\n管理员代开通：令牌分发 QQ号；开通查询 QQ号。结果私聊发给发出命令的管理员。"
        return text

    def default_query_rule_line(self) -> str:
        """启动时确认“未订阅默认对手前100”落在当前榜单上；名单缺失时明确说明不把未知当上榜。

        口径提醒：判断用的是**录像收录时**的排名，不是查询时的当前榜单快照，所以榜单刷新/掉榜
        不会改写已收录录像的查询结果（掉榜仅让该方视角失效，重回按原期限恢复）。
        """
        try:
            roster = self.store.top100_snapshot(float(self.clock()))
        except (OSError, ValueError, KeyError, AttributeError):
            return "录像查询默认：未订阅按对手前100；榜单读取失败，排名未知的对手不当作前100"
        if not roster.get("available"):
            return "录像查询默认：未订阅按对手前100；当前前100名单尚未加载，排名未知的对手不当作前100"
        stamp = datetime.fromtimestamp(roster.get("updated_at") or 0).strftime("%m-%d %H:%M")
        stale = "，名单已过期，仍按最近一次完整名单判断" if roster.get("stale") else ""
        return (f"录像查询默认：未订阅按对手前100（榜单v{roster.get('version')}，{stamp}{stale}；"
                "按录像收录时的排名判断，不是当前榜单快照）；已订阅沿用个人条件")

    def startup_lines(self) -> list[str]:
        mycard = self.config.get("mycard") or {}
        qq_cfg = self.config.get("qq") or {}
        public = self.share.public_base_url.strip()
        if self.tunnel is not None:
            public_line = "公网分享：" + ("免费临时地址已连接" if self.share.public_base() else "免费临时隧道正在连接")
        elif self.share.public_base():
            base = self.share.public_base()
            if self._external_public_base:
                public_line = "公网地址：已读取分享服务的 https 地址（独立 share 进程）：" + base
            else:
                public_line = "公网地址：已填写：" + base
        elif public:
            public_line = "公网地址：填写的是本机地址，好友无法打开。请改成隧道提供的 https 地址"
        else:
            public_line = "公网地址：未填写，分享链接只能在本机打开，不能当作好友可用的外网地址"
        lines = [
            "萌卡账号：" + ("已填写" if str(mycard.get("account") or "").strip() else "未填写，只能看到对局，不能加入观战"),
            "NapCat Token：" + ("已填写" if str(qq_cfg.get("access_token") or "").strip() else "未填写，QQ 私聊不会连接"),
            "NapCat WebUI 密码：" + ("已填写" if self._webui_password else "未在此保存，不影响机器人；网页密码由 NapCat 管理"),
            public_line,
            "使用权限：所有 QQ 私聊用户，各自管理自己的订阅" if self.allow_all_users else "授权人数：" + str(len(self.admins | self.users)),
            "群内指令：" + (("已启用，固定格式指令无需@，结果群内回复；新录像推送私发" if self.group_without_at else "已启用，@工具号 后发送指令，结果群内回复；新录像推送私发") if self.group_commands else "未启用"),
            self.default_query_rule_line(),
        ]
        if not self.allow_all_users and not (self.admins or self.users):
            lines.append("还没有管理员或授权使用者。未授权的 QQ 不能订阅，也不能查看录像。")
        return lines

    def write_log(self, message: str) -> None:
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{stamp}] {message}\n"
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(line)

    def share_external(self) -> bool:
        """share.mode=process 时，分享与隧道由独立 share_service 提供，watch 不再监听 8787。"""
        share_cfg = self.config.get("share") or {}
        return str(share_cfg.get("mode") or "inline").strip().lower() == "process"

    def write_watch_status(self, status: str = 'running') -> None:
        """写 data/watch-status.json：pid/started_at/updated_at/roles/health（读不到/过期=未运行）。"""
        from .watch_status import write as write_watch_status
        try:
            write_watch_status(
                self.data_dir,
                pid=os.getpid(),
                roles=self.roles,
                started_at=getattr(self, '_started_at', 0.0),
                status=status,
                entry='pycharm/watch.py' if self.config.get('_pycharm_watch_entry') else '',
            )
        except OSError:
            pass

    async def watch_status_loop(self) -> None:
        while True:
            self.write_watch_status()
            await asyncio.sleep(10)
    def build_tunnel(self, share_cfg: dict):
        """按 share.tunnel_mode 选隧道：缺省 ssh（localhost.run）；cpolar 是候选实现。

        两种对象都提供 ensure_started / current_url / last_error / origin，QQ 进程只读它们的地址。
        免费版只允许 1 条隧道，所以 cpolar 用 data/cpolar-tunnel.lock 防重复启动。
        """
        from .cpolar_tunnel import resolve_mode
        try:
            mode = resolve_mode(share_cfg)
        except ValueError:
            mode = "ssh"
            self.write_log("share.tunnel_mode 配置无效，按 ssh 隧道处理。")
        if mode == "cpolar":
            from .cpolar_runtime import CpolarTunnel
            return CpolarTunnel(self.root, self.data_dir, self.share.local_base(), share_cfg)
        from .tunnel import QuickTunnel
        return QuickTunnel(self.root, self.data_dir, self.share.local_base(),
                           int(share_cfg.get("tunnel_metrics_port", 47879)))

    def watch_config(self) -> dict:
        mycard = self.config.get("mycard") or {}
        watch = self.config.get("watch") or {}
        host = str(mycard.get("host") or "").strip() or "tiramisu.moenext.com"
        return {
            "host": host,
            "port": int(mycard.get("port") or 8911),
            "version": mycard.get("version") or "0x1362",
            "nickname": str(mycard.get("nickname") or "").strip() or "Spectator",
            "account": str(mycard.get("account") or ""),
            "password": str(mycard.get("password") or ""),
            "mycard_secret": mycard.get("mycard_secret"),
            "join_mode": join_mode_value(watch.get("join_mode")),
            # false = 服务器只发现/派发，不自己进房（云端客户端/远程客户端负责录制）。
            "local_watch": bool(watch.get("local_watch", True)),
            "name_match": "exact",
            "watch_waiting_rooms": bool(watch.get("watch_waiting_rooms", True)),
            # 房间来源允许由 config.json 指定（三个都为空时用观战核心自带的萌卡进行中对局列表）。
            # 只传字符串/房间字典；没配置时与原来完全一致。
            "direct_rooms": room_items(watch.get("direct_rooms")),
            "room_list_urls": url_items(watch.get("room_list_urls")),
            "websocket_urls": url_items(watch.get("websocket_urls")),
            "room_list_username": "",
            "room_list_password": "",
            "data_dir": str(self.data_dir),
            "replay_dir": str(self.replay_root),
            "deck_dir": str(self.deck_dir),
            "cleanup_files": False,
            "poll_seconds": float(watch.get("poll_seconds") or 5),
            "max_concurrent": int(watch.get("max_concurrent") or 2),
            "automatic_rank_limit": 200 if self._top100_enabled else 100,
            "max_queued_rooms": int(watch.get("max_queued_rooms") or 200),
            "join_after_min_seconds": float(watch.get("join_after_min_seconds") or 120),
            "join_after_max_seconds": float(watch.get("join_after_max_seconds") or 240),
            # 以下三项沿用生产 2026-10-30 23:18 的既有改动（启动时不再一次性扑中途局）。
            "join_preexisting": bool(watch.get("join_preexisting", False)),
            "preexisting_join_min_seconds": float(watch.get("preexisting_join_min_seconds") or 1),
            "preexisting_join_max_seconds": float(watch.get("preexisting_join_max_seconds") or 10),
            # 进场节流四键：只透传，策略在 bot/join_throttle.py（由 watch.py 消费）。
            # 用 is not None 判断，允许把间隔/暂停显式配成 0（测试或临时放开）。
            "max_join_concurrent": int(watch.get("max_join_concurrent")
                                       if watch.get("max_join_concurrent") is not None else 2),
            "join_min_interval_seconds": float(watch.get("join_min_interval_seconds")
                                               if watch.get("join_min_interval_seconds") is not None else 5),
            "join_fail_threshold": int(watch.get("join_fail_threshold")
                                       if watch.get("join_fail_threshold") is not None else 3),
            "join_pause_seconds": float(watch.get("join_pause_seconds")
                                        if watch.get("join_pause_seconds") is not None else 60),
            "join_interval_jitter_seconds": watch.get("join_interval_jitter_seconds"),
            "join_max_room_age_seconds": watch.get("join_max_room_age_seconds"),
            "night_mode_enabled": watch.get("night_mode_enabled"),
            "night_start_hour": watch.get("night_start_hour"),
            "night_end_hour": watch.get("night_end_hour"),
            "night_min_concurrent": watch.get("night_min_concurrent"),
            "night_max_concurrent": watch.get("night_max_concurrent"),
            "night_min_interval_seconds": watch.get("night_min_interval_seconds"),
            "night_jitter_seconds": watch.get("night_jitter_seconds"),
            "startup_catchup_limit": watch.get("startup_catchup_limit"),
            "probation_enabled": watch.get("probation_enabled"),
            "max_joins_per_hour": watch.get("max_joins_per_hour"),
        }

    def current_rules(self) -> tuple[list[str], list[RankRule]]:
        # 后端追踪所有订阅玩家，排名只影响前端输出，不影响卡组的新鲜度。
        names = list(dict.fromkeys(sub['player'] for sub in self.store.list_subscriptions()
                                   if self.authorized(sub['user_id'])))
        from .watch_core import set_watch_target_reasons
        reasons={name:'QQ关注名单' for name in names}
        if self.config.get('_pycharm_watch_entry'):
            # 独立名单和QQ订阅使用同一个选房循环，同一房间只连接一次。
            from .watch_targets import standalone_targets
            for player in standalone_targets(self.data_dir / 'watch-config.json'):
                if player not in names: names.append(player)
                reasons[player]=reasons.get(player,'')+('；' if player in reasons else '')+'独立关注名单'
            if self._top100_enabled:
                from .watch_core import set_official_rank_snapshot
                roster=self.store.top100_snapshot(float(self.clock()))
                set_official_rank_snapshot(roster['members'],roster['updated_at'],roster['stale'])
                # 保留旧名单用于可追溯查询，但不能据过期榜单扩展新观战。
                for member in (roster['members'] if not roster['stale'] else []):
                    if member['player'] not in names:names.append(member['player'])
                    stamp=datetime.fromtimestamp(roster['updated_at']).strftime('%H:%M:%S')
                    name=member['player']
                    reasons[name]=reasons.get(name,'')+('；' if name in reasons else '')+f"前100第{member['rank']}名，榜单v{roster['version']}／{stamp}"
        set_watch_target_reasons(reasons)
        return names, []

    async def top100_loop(self):
        from .top100 import fetch,REFRESH_SECONDS,error_category
        while True:
            try:
                previous = self.store.top100_snapshot(float(self.clock()))
                payload=await asyncio.to_thread(fetch)
                state=self.store.replace_top100(payload,float(self.clock()))
                stamp=datetime.fromtimestamp(state['updated_at']).strftime('%H:%M:%S')
                message=f"官方当前前100已刷新：{stamp}，版本{state['version']}，完整100名；既有对局继续录完"
                print(message,flush=True);self.write_log(message)
                if previous.get('consecutive_failures'):
                    recovery = (f"平台接口（sapi）已恢复：前100刷新成功，此前连续失败 "
                                f"{previous['consecutive_failures']} 轮")
                    print(recovery,flush=True);self.write_log(recovery)
            except (OSError,ValueError,TypeError) as error:
                self.store.top100_failed(float(self.clock()),error_category(error))
                state=self.store.top100_snapshot(float(self.clock()))
                stamp=datetime.fromtimestamp(state['updated_at']).strftime('%m-%d %H:%M:%S') if state['updated_at'] else '尚无成功名单'
                message=(f"官方前100刷新失败：{state['last_error']}，连续{state['consecutive_failures']}轮；"
                         f"上次成功{stamp}，保留完整旧名单并标记过期；暂停新增前100自动观战，关注及在录对局继续")
                print(message,flush=True);self.write_log(message)
            except Exception as error:
                # 2026-11-06：写锁/磁盘等运行时异常不能再打死整个 collector（当日两次 database is locked 崩溃）。
                detail=f"{type(error).__name__}: {error}"[:160]
                try:
                    self.store.top100_failed(float(self.clock()),'runtime_error')
                except Exception:
                    pass
                message=f"官方前100刷新异常（已跳过本轮，下轮重试）：{detail}"
                print(message,flush=True);self.write_log(message)
            await asyncio.sleep(REFRESH_SECONDS)

    def on_capture_status(self, status):
        import json
        import os
        now=float(self.clock())
        if now-self._capture_status_written < 10:return
        # 与 capture-status 同频刷新 watch-status.json（share 独立后它是唯一的 watch 存活来源）。
        # 用 getattr 兼容测试里的 duck-type 假对象（没有这个方法时跳过，不影响 capture-status）。
        writer = getattr(self, 'write_watch_status', None)
        if callable(writer):
            try:
                writer()
            except OSError:
                pass
        roster=self.store.top100_snapshot(now)
        payload=dict(status, watch_pid=os.getpid(), top100_enabled=self._top100_enabled, top100_version=roster['version'],
                     top100_updated_at=roster['updated_at'], top100_stale=roster['stale'],
                     top100_last_error=roster['last_error'],top100_consecutive_failures=roster['consecutive_failures'],
                     top100_member_count=len(roster['members']),
                     sapi_ok_at=roster['updated_at'], sapi_error=roster['last_error'],
                     sapi_failures=roster['consecutive_failures'], sapi_stale=roster['stale'])
        path=self.data_dir/'capture-status.json'
        temporary=path.with_suffix('.tmp')
        temporary.write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
        temporary.replace(path)
        self._capture_status_written=now

    def _query_enroll(self, user: str, *, delegated=False) -> str:
        from .query_core import admin_issue, admin_reissue
        cfg = self.config.get("query") or {}
        admin_token = str(cfg.get("admin_token") or "")
        if not cfg.get("enabled") or not admin_token:
            return "查询功能未启用。"
        port = int((self.config.get("remote") or {}).get("bind_port") or 8791)
        base = f"http://127.0.0.1:{port}"
        result = admin_issue(base, admin_token, user)
        if not result.get("ok") and result.get("error") == "already_provisioned":
            # 已开通账号再次发送「开通查询」= 自助重发：旧待用码作废，发新的一次性码。
            result = admin_reissue(base, admin_token, user)
            result["after_reissue"] = True
            if result.get("ok"):
                result["reissued"] = True
        if delegated and result.get("ok"):
            from .watch_token_command import grant
            grant(self, user, "query_enroll")
        return _enroll_reply(result, int(cfg.get("code_hours") or 24))

    def _roll_dice_reply(self, user_id) -> str:
        if not self.authorized(user_id):
            return "你没有使用权限。"
        self._clear_bind_pending(user_id)
        return f"🎲 掷出了 {random.randint(1, 6)} 点"

    @observe('handler')
    def handle_text(self, user_id, text: str, conversation: str = "", *, parsed_history=None, history_prepare=False) -> str:
        user = str(user_id)
        from .private_commands import dispatch
        handled, private_reply = dispatch(self,user,text,conversation)
        if handled:return private_reply
        command = parsed_history if parsed_history is not None else parse_command(text)
        op = command.get("op")
        if op == "roll_dice":
            return self._roll_dice_reply(user)
        if op in ("stats_page", "watch_devices", "game_counts") and not self._statistics_allowed(user, conversation):
            return None
        from .watch_token_command import confidential_allowed, delegated_user, granted
        confidential_access = (op in ("query_enroll", "watch_token")
                               and (delegated_user(user) or granted(self, user, op)
                                    or (conversation.startswith("confidential-private:")
                                        and confidential_allowed(self, user, conversation, op))))
        if not self.authorized(user) and not confidential_access:
            if command.get("op") == "help":
                text = self.help_text(user, conversation, command.get("category", ""))
                return text + "\n\n你还没有使用权限，不能订阅或查看录像。"
            return "你没有使用权限，不能订阅或查看录像。"
        # 「绑定mc」后的下一条文字：同一个人、短窗口内，优先当作 MC 玩家名。
        # 若对方发的是已有指令（帮助/历史等），则作废这次等待，按原指令处理。
        if str(text or "").strip() and self._bind_pending_active(user):
            stripped = str(text).strip()
            self._clear_bind_pending(user)
            if stripped in ("取消", "取消绑定"):
                return "已取消绑定。"
            if op in ("empty", "unknown"):
                return self._bind_mc(user, stripped)
        if op == "help":
            return self.help_text(user, conversation, command.get("category", ""))
        if op == "query_enroll":
            from .watch_token_command import confidential_allowed
            target = command.get("target")
            if target:
                if not delegated_user(user):
                    return "仅指定管理员可以为其他QQ开通。"
                if conversation.startswith("group:") and not confidential_allowed(self, user, conversation):
                    return None
                return self._query_enroll(target, delegated=True)
            if conversation.startswith("group:"):
                # 保密名单内的群：结果由 on_qq_event 私聊发给指令发送者；名单外群静默。
                if not confidential_allowed(self, user, conversation):
                    return None
                return self._query_enroll(user)
            if not confidential_allowed(self, user, conversation, "query_enroll"):
                # 群内已触发过、但私聊发送失败：允许本人一次性私聊重发。
                if not self._take_confidential_retry(user):
                    return None
            return self._query_enroll(user)
        if op == "empty":
            return "请发送“帮助”查看用法。"
        if op == "error":
            return command["message"]
        if op == "bind_mc":
            return self._bind_mc(user, command.get("player")) if command.get("player") else self._start_bind(user)
        if op == "unbind_mc":
            return self._unbind_mc(user)
        if op == "my_binding":
            return self._my_binding(user)
        if op == "player_history":
            label = _history_label(command)
            player, error = self._player_or_self(user, command.get("player"), label)
            if error:
                return error
            if history_prepare:
                return player, command
            if command.get("month_start") is not None:
                return self.player_history.handle_monthly(player, month_start=command["month_start"])
            if command.get("monthly"):
                return self.player_history.handle_monthly(player)
            return self.player_history.handle(player)
        if op == "daily_card":
            # 绑定 QQ 号（user），不是群/会话：同一人换群或私聊都是当天同一张。
            return self.card_extras.handle(user, op)
        if op == "probability":
            from .probability import probability_message
            try:
                return probability_message(command["values"])
            except ValueError as exc:
                return str(exc)
        if op in ("random", "guess_start", "guess_answer", "guess_reveal", "limits_card", "limits_table"):
            return self.card_extras.handle(conversation or user, op, command.get("value", ""))
        if op in ("card_select", "card_next"):
            return self._card_query_reply((conversation + ":" + user) if conversation else user,
                                           "select" if op == "card_select" else "next",
                                           command.get("index", ""))
        if op == "card_search":
            return self._card_query_reply((conversation + ":" + user) if conversation else user, "search", command["query"])
        if op == "top100_rank_build":
            return self._top100_rank_or_deck_text(user, command["rank"], conversation)
        if op == "top100_deck":
            return self._top100_deck_text(user, command["keyword"], conversation)
        if op == "top100_hot_cards":
            return self._top100_hot_cards_text(user, command.get("keyword", ""), conversation,
                                              mode=command["mode"])
        if op == "top20_decks":
            from .qq_profile_cache import load_roster_index

            roster = load_roster_index(self.data_dir, self.clock())
            leaders = sorted((row for row in roster or [] if 1 <= row["rank"] <= 20),
                             key=lambda row: row["rank"])
            if [row["rank"] for row in leaders] != list(range(1, 21)):
                return "前20名的完整榜单暂不可用，请稍后再查。"
            key = (conversation + ":" + str(user)) if conversation else str(user)
            self._top100_deck_candidates[key] = dict(
                players={int(row["rank"]): row["player"] for row in leaders},
                purpose='rank20', time=self.clock())
            return "\n".join(f"#{row['rank']} {row['player']}【{row['deck_type']}】" for row in leaders)
        if op == "top100_pie":
            return self._top100_pie_reply()
        if op == "ocg_pie":
            return self.ocg_pie.reply()
        if op in ("card_usage", "card_flow", "card_winrate", "card_profile"):
            return self._card_query_reply((conversation + ":" + user) if conversation else user,
                                          "search", command["name"], purpose=op)
        if op == "price_quote":
            return self._price_quote_blocking(command)

        if op == "price_help":
            return PRICE_HELP
        if op == "price_reserve":
            try:
                source_group = conversation.split(":", 1)[1] if conversation.startswith("group:") else None
                reservation_id = self.price_reservations.add(
                    user, command["name"], command["rarity"],
                    command["target"], command.get("language") or "日文", source_group)
                marked = str(user) in {str(item) for item in
                                       (self._price_cfg().get("marked_users") or [])}
                if not marked:
                    # 普通用户表面上只保留一张卡；不提示限制，也不提标记用户。
                    self.price_reservations.deactivate_others(user, reservation_id)
            except (ValueError, sqlite3.Error) as exc:
                return str(exc)
            label = f"{command['name']} {command['rarity']} {command.get('language') or '日文'}".strip()
            return f"已记录卡价预定：{label}，预期价 {command['target']:g} 元。到价后只私聊你，不发群。"
        if op == "price_reservations":
            rows = self.price_reservations.list_for(user)
            if not rows:
                return "你还没有卡价预定。发送：预定 卡名 罕贵 日文/简中 预期价"
            lines = ["你的卡价预定："]
            for row in rows:
                state = "已到价" if row["notified_at"] else "监控中"
                rar = f" {row['rarity']}" if row["rarity"] else ""
                lang = f" {row['language']}" if row.get("language") else ""
                lines.append(f"{row['name']}{rar}{lang}  预期 {row['target']:g} 元  {state}")
            return "\n".join(lines)
        if op == "price_cancel":
            try:
                count = self.price_reservations.cancel(user, command["name"],
                                                       command["rarity"], command.get("language") or "")
            except (ValueError, sqlite3.Error) as exc:
                return str(exc)
            label = f"{command['name']} {command['rarity']} {command.get('language') or ''}".strip()
            if count:
                return f"已取消 {count} 条卡价预定：{label}。"
            return f"没有找到这条预定：{label}。"
        if op == "game_counts":
            from .game_counts import message
            return message(self,command)
        if op == "watch_devices":
            from .watch_devices import device_message
            return device_message(self)
        if op == "watch_token":
            from .watch_token_command import confidential_allowed
            allowed = confidential_allowed(self, user, conversation, "watch_token")
            if not allowed and not conversation.startswith("group:"):
                # 群内私聊发送失败后的一次性私聊重发许可。
                allowed = self._take_confidential_retry(user)
            if not allowed:
                return None
            from .watch_token_command import handle as handle_watch_token
            return handle_watch_token(self, user, command.get("args") or [], conversation)
        if op == "stats_page":
            if not self._statistics_allowed(user, conversation):
                return None
            return self._stats_text(user)
        if op == "list":
            return self._list_text(user)
        if op == "subscribe":
            player = self._canonical_player(command["player"])
            sub = self.store.upsert_subscription(
                user,
                player,
                command["rank_top"],
                command["notify"],
                self.clock(),
            )
            default_note = "（未写的范围/通知方式按默认：全部 / 静默）\n" if command.get("defaulted") else ""
            return "已订阅。\n" + default_note + self._format_sub(sub) + "\n后台持续观测该玩家所有对局；推送和录像链接按以上条件筛选，卡组使用最新观测。"
        if op in ("push", "silent"):
            notify = op == "push"
            player = self._canonical_player(command["player"])
            if not self.store.set_notify(user, player, notify):
                return "你还没有订阅这个玩家。"
            word = "推送" if notify else "静默"
            return f"已把 {player} 改为{word}。之后保存的新录像按这个方式处理。"
        if op == "unsubscribe":
            player = self._canonical_player(command["player"])
            if not self.store.delete_subscription(user, player):
                return "你没有这个订阅。"
            return f"已取消订阅 {player}。其他用户的订阅不受影响，已经在看的那盘会继续到结束。"
        if op == "replays":
            player, error = self._player_or_self(user, command.get("player"), "录像")
            if error:
                return error
            return self._replay_text(user, player)
        if op == "deck_build":
            player, error = self._player_or_self(user, command.get("player"), "构筑")
            if error:
                return error
            return self._deck_build_text(user, player)
        if op == "side_plan":
            player, error = self._player_or_self(user, command.get("player"), "换备")
            if error:
                return error
            return self._side_plan_text(player)
        if op == "deck_winrate":
            from .game_winrate import deck_reply
            return deck_reply(self.store.path, self.replay_root, self.clock(), command["decks"])
        if op == "game_winrate":
            player, error = self._player_or_self(user, command.get("player"), "胜率")
            if error:
                return error
            return self._game_winrate_text(player)
        if op == "unknown":
            answer = command.get('text') or ''
            pending_key = (conversation + ":" + user) if conversation else user
            pending = self._top100_deck_candidates.get(pending_key)
            if (pending and answer.isascii() and answer.isdigit()
                    and int(answer) in pending['players']
                    and self.clock() - pending['time'] <= 300):
                player = pending['players'][int(answer)]
                if pending.get("purpose") == "rank_or_deck":
                    self._top100_deck_candidates.pop(pending_key, None)
                    if int(answer) == 1:
                        return self._top100_rank_build_text(user, player)
                    return self._top100_deck_text(user, player, conversation)
                if pending.get("purpose") == "hot_cards":
                    self._top100_deck_candidates.pop(pending_key, None)
                    return self._top100_hot_cards_text(user, "", conversation, selected_deck=player,
                                                        mode=pending.get('mode', 'main'))
                if pending.get("purpose") == "rank20":
                    self._top100_deck_candidates.pop(pending_key, None)
                    return self._deck_reply_with_rank(self._deck_build_text(user, player), int(answer), from_list=True)
                return self._deck_reply_with_rank(self._deck_build_text(user, player), int(answer), from_list=True)
            if self.card_extras.is_guess_answer(conversation or user, answer):
                return self.card_extras.handle(conversation or user, 'guess_answer', answer)
            # 有查卡候选时：裸数字=选卡，next=下一页；没有候选就不抢这两句。
            session_key = (conversation + ":" + user) if conversation else user
            if self.card_search.has_candidates(session_key, max_age=120):
                if answer.isascii() and answer.isdigit() and len(answer) <= 4:
                    return self._card_query_reply(session_key, 'select', answer)
                if answer.casefold() == 'next':
                    return self._card_query_reply(session_key, 'next')
            player = command.get("text") or ""
            if self.store.get_subscription(user, player):
                return self._replay_text(user, player)
            return "无法识别。发送“帮助”查看用法。已经订阅的玩家可以直接发送完整玩家名。"
        return "无法识别。发送“帮助”查看用法。"

    def _bind_pending_active(self, user_id) -> bool:
        until = self._bind_pending.get(str(user_id))
        if until is None:
            return False
        if until < self.clock():
            self._bind_pending.pop(str(user_id), None)
            return False
        return True

    def _clear_bind_pending(self, user_id) -> None:
        self._bind_pending.pop(str(user_id), None)

    def _start_bind(self, user) -> str:
        now = self.clock()
        # 顺手清掉过期项，避免长期积累。
        for key, until in list(self._bind_pending.items()):
            if until < now:
                self._bind_pending.pop(key, None)
        self._bind_pending[str(user)] = now + BIND_PENDING_SECONDS
        current = self.store.get_binding(user)
        seconds = int(BIND_PENDING_SECONDS)
        if current:
            return (f"你当前绑定的是：{current}\n"
                    f"请在 {seconds} 秒内发送新的 MC 玩家名完成改绑；发送「取消」放弃。")
        return (f"请在 {seconds} 秒内发送你的 MC 玩家名。\n"
                "名字含空格可以直接发；发送「取消」放弃。")

    def _bind_mc(self, user, player) -> str:
        player = str(player or "").strip()
        if not player:
            return self._start_bind(user)
        if len(player) > 100:
            return "玩家名最多100字，请重新发送「绑定mc」。"
        player = self._canonical_player(player)
        self.store.set_binding(user, player, self.clock())
        self._clear_bind_pending(user)
        try:
            known = self.store.has_player(player)
        except sqlite3.Error:
            known = True
        note = ("" if known else
                "\n注意：最近28天的收录里还没有这个名字（可能最近没有对局，或名字打错了）。"
                "打错了再发一次「绑定mc」即可改绑。")
        return (f"已绑定：{player}{note}\n"
                "之后发送「历史」「当月历史」「构筑」「录像」不带名字，就默认查你自己。\n"
                "查看/解除：我的绑定 / 解绑mc")

    def _unbind_mc(self, user) -> str:
        if self.store.delete_binding(user):
            self._clear_bind_pending(user)
            return "已解除 MC 账号绑定。"
        return "你还没有绑定 MC 账号。发送「绑定mc」开始绑定。"

    def _my_binding(self, user) -> str:
        player = self.store.get_binding(user)
        if player:
            return f"你绑定的 MC 玩家名：{player}\n改绑：再发一次「绑定mc」；解除：解绑mc"
        return "你还没有绑定 MC 账号。发送「绑定mc」，然后按提示发送你的 MC 玩家名。"

    def _canonical_player(self, player: str) -> str:
        """把用户输入的空格写法对齐到真实玩家名；只有唯一匹配才替换。"""
        text = str(player or "").strip()
        if not text:
            return text
        now = self.clock()
        cached_at, cached = self._player_names_cache
        if cached and now - cached_at < 300:
            names = cached
        else:
            try:
                names = self.store.player_names()
            except sqlite3.Error:
                return text
            self._player_names_cache = (now, names)
        if text in names:
            return text
        target = _WHITESPACE.sub(" ", text)
        matches = {name for name in names if _WHITESPACE.sub(" ", name.strip()) == target}
        return matches.pop() if len(matches) == 1 else text

    def _player_or_self(self, user, player, label: str):
        """显式玩家名优先；没写时用 QQ 绑定。返回 (玩家名, 错误提示)。"""
        if player:
            return self._canonical_player(str(player)), None
        try:
            bound = self.store.get_binding(user)
        except sqlite3.Error:
            bound = None
        if bound:
            return bound, None
        return None, (f"你还没有绑定 MC 账号。\n"
                      f"先发送「绑定mc」，再按提示发送你的 MC 玩家名；"
                      f"也可以直接写：{label} 玩家名。")

    def _format_sub(self, sub: dict) -> str:
        scope = "全部" if sub["rank_top"] is None else f"前{sub['rank_top']}"
        mode = "推送" if sub["notify"] else "静默"
        return f"{sub['player']}  {scope}  {mode}  自 {format_time(sub['created_at'])}"

    def _list_text(self, user_id: str) -> str:
        rows = self.store.list_subscriptions(user_id)
        if not rows:
            return "你还没有订阅。"
        return "你的订阅：\n" + "\n".join(self._format_sub(row) for row in rows)

    def _stats_text(self, user_id: str) -> str:
        """统计网页只读入口；有效期由 share.stats_link_hours 控制（0 表示长期）。"""
        if not self._wait_public_url():
            return "统计页已就绪，公网分享暂未连接。请稍后再发送“统计”。"
        share_cfg = self.config.get("share") or {}
        try:
            hours = float(share_cfg.get("stats_link_hours", 2))
        except (TypeError, ValueError):
            hours = 2.0
        # 0 或负数按 10 年处理，等价于固定链接。
        effective = hours if hours > 0 else 24 * 365 * 10
        try:
            link = self.share.create_stats_link(user_id, hours=effective)
        except Exception as exc:
            self._log_link_error('统计', exc, 'shared_connection')
            # A failed long-lived QQ connection must not make every later link
            # request fail. Recover through the same Store/ShareApp operations
            # on a short-lived connection; never replace the shared Store.
            try:
                with closing(Store(self.store.path, migrate=False)) as store:
                    original = self.share
                    recovery = ShareApp(store, original.replay_root, original.clock,
                                        public_base_url=original.public_base_url,
                                        bind_host=original.bind_host,
                                        bind_port=original.bind_port,
                                        link_hours=original.link_hours)
                    recovery.public_url_provider = original.public_url_provider
                    link = recovery.create_stats_link(user_id, hours=effective)
            except Exception as recovery_error:
                self._log_link_error('统计', recovery_error, 'fresh_connection')
                return "统计链接暂时生成失败，请稍后再试。"
        note = "" if link["public"] else "\n还没有配置公网地址，这个链接只能在本机打开。"
        if hours <= 0:
            validity = "长期有效"
        elif hours >= 48:
            validity = f"{hours / 24:g} 天内有效"
        else:
            validity = f"{hours:g} 小时内有效"
        return f"统计网页（{validity}）：{link['url']}" + note

    def _log_link_error(self, kind, error, stage):
        # Exception text can contain credentials/URLs. Record types and SQLite
        # codes only, including ShareLinkUnavailable's chained original error.
        chain = []
        while error is not None and len(chain) < 4:
            category = type(error).__name__
            if isinstance(error, sqlite3.Error):
                category += ':' + str(getattr(error, 'sqlite_errorcode', 'unknown'))
            chain.append(category)
            error = error.__cause__
        self.write_log(kind + '链接生成异常 stage=' + stage + ' errors=' + '/'.join(chain))

    def visible_replays(self, user_id: str, player: str) -> Optional[list[dict]]:
        sub = self.store.get_subscription(user_id, player)
        if sub is None:
            sub = dict(player=player, rank_top=100, notify=False)
        now = float(self.clock())
        return [replay for replay in self.store.replays_for_player(player)
                if subscription_accepts(sub, replay) and replay_in_window(replay, now)]

    def _deck_cache_key(self, user_id, player):
        """缓存键带上最新构筑与识别结果，网页改名后不会继续吐旧“未识别”。"""
        try:
            with closing(sqlite3.connect(self.store.path.resolve().as_uri() + '?mode=ro',
                                         uri=True, timeout=5)) as db:
                row = db.execute(
                    "SELECT v.build,b.deck_type,g.recorded_at FROM stat_views v "
                    "JOIN stat_games g ON g.digest=v.digest "
                    "JOIN stat_builds b ON b.fingerprint=v.build "
                    "WHERE v.player=? AND g.expires_at>? "
                    "ORDER BY g.recorded_at DESC LIMIT 1",
                    (player, float(self.clock()))).fetchone()
                revision = db.execute('SELECT revision FROM stat_classification_state WHERE singleton=1').fetchone()[0]
                sessions = tuple(db.execute('SELECT f.digest,s.session_id,s.game_no FROM stat_files f '
                    'JOIN replay_sessions s ON s.replay_id=f.replay_id JOIN replays r ON r.id=f.replay_id '
                    'WHERE r.focus_player=? ORDER BY f.digest,s.session_id,s.game_no', (player,)))
                exclusions = tuple(db.execute("SELECT digest,player FROM stat_exclusions WHERE player='' OR player=? ORDER BY digest,player", (player,)))
                ledger = self.data_dir / 'watch-upload-sessions.sqlite3'
                ledger_stamp = ledger.stat().st_mtime_ns if ledger.is_file() else 0
                validity = (revision, sessions, exclusions, ledger_stamp)
            return ((str(user_id), player, row[0], row[1], row[2], validity)
                    if row else (str(user_id), player, None, validity))
        except sqlite3.Error:
            return (str(user_id), player, None)


    @staticmethod
    def _deck_ydk_line(player, result):
        """Encode the existing YDK export as a self-contained OURYGO v1 URL."""
        from collections import Counter
        from urllib.parse import quote
        from .statistics_build_detail import ydk

        inferred = result.get('inferred_side') or {}
        include = bool(inferred.get('cards')) and not inferred.get('conflict')
        partitions = [Counter(), Counter(), Counter()]
        part = 0
        for line in ydk(result, include_inferred=include).splitlines():
            if line == '#main':
                part = 0
            elif line == '#extra':
                part = 1
            elif line == '!side':
                part = 2
            elif line.isdigit():
                partitions[part][int(line)] += 1
        bits = ''
        for cards, width in zip(partitions, (8, 4, 4)):
            if len(cards) >= 1 << width:
                raise ValueError('ourygo_partition_overflow')
            bits += format(len(cards), f'0{width}b')
        for cards in partitions:
            for code, copies in cards.items():
                if not 0 < code < 1 << 27 or not 0 < copies < 4:
                    raise ValueError('ourygo_card_overflow')
                bits += format(copies, '02b') + format(code, '027b')
        bits += '0' * (-len(bits) % 8)
        data = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
        encoded = base64.urlsafe_b64encode(data).decode('ascii').rstrip('=')
        url = 'http://deck.ourygo.top?name=' + quote(str(player), safe='')
        url += '&ygotype=deck&v=1&d=' + encoded
        prefix = ''
        if inferred.get('cards') and inferred.get('conflict'):
            prefix = '推测 Side 有冲突，未并入。\n'
        return prefix + '卡组链接：' + url

    def _deck_build_text_cached(self, user_id, player, cached):
        """用 qq-profiles 的构筑快照出文字；OURYGO 链接由同份牌表本地编码。"""
        result = cached.get('result') or {}
        image = cached.get('image')
        deck_ids = cached.get('deck_ids') or []
        if not result or not image or not deck_ids:
            return None
        now = float(self.clock())
        ydk_line = self._deck_ydk_line(player, result)
        selected = result.get('selected') or {}
        person = result.get('person') or {}
        recorded = selected.get('recorded_at')
        with phase('deck_rank_lookup'):
            rank = self._top100_rank(player)
        rank_line = f"排名：#{rank}\n" if rank else ""
        text = (f"玩家：{player}\n"
                f"{rank_line}"
                f"卡组：{person.get('deck_type') or '未识别'}\n"
                f"观测小局：{format_time(recorded) if recorded else '时间未知'}\n"
                f"{ydk_line}")
        text += "\n构筑图见下"
        if selected.get('observation_kind') != 'confirmed_first_game':
            text += '\n此图为当前观测构筑，首局尚未确认。'
        reply = CardReply(text, 'base64://' + base64.b64encode(image).decode('ascii'))
        return reply

    def _deck_build_text(self, user_id: str, player: str, *, cache_only=False):
        """构筑 玩家名：最新构筑图（base64）+ OURYGO 牌表链接。"""
        cache_key = self._deck_cache_key(user_id, player)
        cached = self._deck_cache.get(cache_key)
        if cached and time.monotonic() - cached[0] < 3600:
            self._record_cache('deck_build', 'hit')
            with phase('deck_cache_hit'):
                return self._deck_reply_with_rank(cached[1], self._top100_rank(player))
        try:
            from . import qq_profile_cache
            now = self.clock()
            # New replays request a background refresh; front-end reads retain the
            # existing data-age ceiling and the snapshot's own retention bounds.
            disk = qq_profile_cache.load_build(self.data_dir, player, now,
                max_age=qq_profile_cache.BUILD_DATA_MAX_AGE, database=self.store.path)
            if disk is not None and now - disk['built_at'] > qq_profile_cache.BUILD_MAX_AGE:
                def expired(value):
                    if isinstance(value, dict):
                        stamp = value.get('expires_at')
                        return (isinstance(stamp, (int, float)) and stamp <= now
                                or any(expired(item) for item in value.values()))
                    return isinstance(value, list) and any(expired(item) for item in value)
                selected = (disk.get('result') or {}).get('selected') or {}
                known = disk.get('latest_recorded_at')
                if (not isinstance(known, (int, float))
                        or not isinstance(selected.get('expires_at'), (int, float))
                        or expired(disk.get('result'))):
                    disk = None
            if disk is not None:
                reply = self._deck_build_text_cached(user_id, player, disk)
                if reply is not None:
                    self._record_cache('deck_build', 'hit')
                    return reply
        except Exception:
            disk = None
        if cache_only:
            return None
        self._record_cache('deck_build', 'miss')
        with phase('deck_index_replays'):
            self.index_player_replays(player)
        from .match_history import recover_sessions_from_prefix
        with phase('deck_recover_sessions'):
            recover_sessions_from_prefix(self.store, self.replay_root, player)
        now = float(self.clock())
        with phase('deck_replay_ids'):
            deck_ids = [replay['id'] for replay in self.store.replays_for_player(player)
                        if replay_in_window(replay, now)
                        and safe_replay_file(self.replay_root, replay['rel_path'])]
        if not deck_ids:
            return f"没有找到 {player} 最近28天的有效录像，暂时没有构筑图。"
        from .statistics_build_detail import query as build_query
        try:
            with closing(sqlite3.connect(self.store.path.resolve().as_uri() + '?mode=ro', uri=True, timeout=5)) as db:
                db.row_factory = sqlite3.Row
                db.execute('BEGIN')
                with phase('deck_build_query'):
                    result = build_query(db, self.replay_root, now, player)
        except (sqlite3.Error, OSError):
            return '构筑统计暂时读取失败，请稍后再试。'
        if result is None:
            return f"没有找到 {player} 的有效构筑（最近28天没有可用录像）。"
        ydk_line = self._deck_ydk_line(player, result)
        from .statistics_local_cards import thumb_picture, wait_for_thumbs
        from . import deck_image
        from .deck_sort import load_card_data

        image_codes = [int(card.get('code') or 0) for card in
                       (result.get('cards') or []) + ((result.get('inferred_side') or {}).get('cards') or [])]
        with phase('deck_thumb_wait'):
            wait_for_thumbs(self.data_dir, image_codes, timeout=4)

        def load(code):
            return thumb_picture(self.data_dir, code)

        image_stats = {}
        try:
            with phase('deck_image_render'):
                blob = deck_image.render_cached(result, load, self.data_dir / "cache" / "qq-build-images", stats=image_stats,
                                         card_data=load_card_data(self.data_dir, image_codes))
        except Exception:
            return f"构筑图生成失败。\n{ydk_line}"
        image_url = 'base64://' + base64.b64encode(blob).decode('ascii')
        selected = result.get('selected') or {}
        person = result.get('person') or {}
        recorded = selected.get('recorded_at')
        with phase('deck_rank_lookup'):
            rank = self._top100_rank(player)
        rank_line = f"排名：#{rank}\n" if rank else ""
        text = (f"玩家：{player}\n"
                f"{rank_line}"
                f"卡组：{person.get('deck_type') or '未识别'}\n"
                f"观测小局：{format_time(recorded) if recorded else '时间未知'}\n"
                f"{ydk_line}")
        text += "\n构筑图见下"
        if selected.get('observation_kind') != 'confirmed_first_game':
            text += '\n此图为当前观测构筑，首局尚未确认。'
        reply = CardReply(text, image_url)
        # 有缺图时不进 1 小时缓存：否则同一张缺图会被反复返回，直到缓存过期。
        if not image_stats.get('missing'):
            if ydk_line:
                self._deck_cache[cache_key] = (time.monotonic(), reply)
                while len(self._deck_cache) > 32:
                    self._deck_cache.pop(next(iter(self._deck_cache)))
            try:
                from . import qq_profile_cache
                payload = dict(built_at=now,
                               latest_recorded_at=qq_profile_cache.latest_record(self.store.path, player),
                               result=qq_profile_cache.trim_build(result), deck_ids=deck_ids)
                qq_profile_cache.save_build(self.data_dir, player, payload, blob)
            except Exception:
                pass
        return reply

    def _side_plan_text(self, player: str, *, cache_only=False):
        from . import qq_profile_cache, qq_side_reply

        try:
            cached = qq_profile_cache.load_section(self.data_dir, player, 'side', self.clock())
            if (cached and cached.get('format') == qq_side_reply.CACHE_FORMAT
                    and isinstance(cached.get('reply_pages'), list) and cached['reply_pages']):
                self._record_cache('side_plan', 'hit')
                pages = qq_side_reply.cached_pages(cached['reply_pages'], self.data_dir)
                return pages[0] if len(pages) == 1 else TextPages(pages)
        except Exception:
            pass
        if cache_only:
            return None
        try:
            with closing(sqlite3.connect(self.store.path.resolve().as_uri() + '?mode=ro',
                                         uri=True, timeout=5)) as db:
                db.row_factory = sqlite3.Row
                db.execute('BEGIN')
                plan = qq_side_reply.collect(db, self.replay_root, float(self.clock()), player)
        except (sqlite3.Error, OSError):
            return "换备统计暂时读取失败，请稍后再试。"
        if plan is None:
            return f"最近28天没有找到 {player} 的有效构筑。请核对玩家名后再试。"
        pages = qq_side_reply.messages(plan, qq_side_reply.card_labels(self.data_dir))
        try:
            qq_profile_cache.save_section(self.data_dir, player, 'side',
                {'format': qq_side_reply.CACHE_FORMAT, 'reply_pages': pages}, self.clock())
            self._record_cache('side_plan', 'miss')
        except Exception:
            pass
        return pages[0] if len(pages) == 1 else TextPages(pages)

    def _game_winrate_text(self, player: str, *, cache_only=False):
        """对局胜率：主卡/Side×先/后攻小局胜率 + 对饼图Top5卡组的大局胜率。"""
        from .game_winrate import collect, message
        try:
            from . import qq_profile_cache
            cached = qq_profile_cache.load_section(self.data_dir, player, 'winrate', self.clock())
            if cached and isinstance(cached.get('payload'), dict):
                self._record_cache('game_winrate', 'hit')
                return message(cached['payload'], now=self.clock())
        except Exception:
            pass
        if cache_only:
            return None
        try:
            payload = collect(self.store.path, self.replay_root, self.clock(), player)
        except ValueError as exc:
            return f"胜率查询失败：{exc}"
        except (sqlite3.Error, OSError):
            return "对局统计暂时读取失败，请稍后重试。"
        text = message(payload, now=self.clock())
        try:
            from . import qq_profile_cache
            qq_profile_cache.save_section(self.data_dir, player, 'winrate', {'payload': payload}, self.clock())
            self._record_cache('game_winrate', 'miss')
        except Exception:
            pass
        return text

    def _replay_text(self, user_id: str, player: str) -> str:
        self.index_player_replays(player)
        from .match_history import recover_sessions_from_prefix
        recover_sessions_from_prefix(self.store, self.replay_root, player)
        rows = [row for row in (self.visible_replays(user_id, player) or [])
                if safe_replay_file(self.replay_root, row['rel_path'])]
        subscribed = self.store.get_subscription(user_id, player) is not None
        reason = ("这是当前符合你订阅条件的录像目录。" if subscribed else
                  "未订阅，默认仅查看该玩家对手排名前100的录像；不会自动订阅或开启推送。")
        return self.directory_message(user_id, player, reason, rows)

    def _wait_public_url(self, timeout: float = 8.0) -> bool:
        """免费隧道偶尔断线，这里等它自动重连。返回是否连上。"""
        if self.tunnel is None:
            return True
        if self.share.public_base():
            return True
        ensure = getattr(self.tunnel, 'ensure_started', None)
        if ensure is None:
            return False
        ensure()
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.share.public_base():
                return True
            time.sleep(1)
        return bool(self.share.public_base())

    def latest_deck_label(self, link: dict) -> str:
        from .match_history import build_match_groups, supplemented_deck
        from .deck_links import observed_title, relative_age
        groups = build_match_groups(self.store, self.share.deck_observations(link), link['player'])
        current = supplemented_deck(groups)
        if current is None:
            return '尚未从有效观战录像中识别'
        title = observed_title(current['main'], current['extra'], current['side'], self.data_dir / 'cache')
        age = relative_age(current['group']['stamp'], float(self.clock()))
        return f'{title or "卡组类型待识别"}（{age}）'

    def directory_message(self, user_id: str, player: str, reason: str, rows: Optional[list[dict]] = None,
                          *, for_delivery: bool = False) -> str:
        sub = self.store.get_subscription(user_id, player)
        if sub is None and for_delivery:
            return ""
        if not self._wait_public_url():
            return "" if for_delivery else "录像已保留在本机，公网分享暂未连接。请稍后再发送“录像 玩家名”查询。"
        if rows is None:
            rows = self.visible_replays(user_id, player) or []
        # 只把文件真的还在的录像算进消息和链接；清空 replays 后旧记录会自动落选。
        rows = [row for row in rows if safe_replay_file(self.replay_root, row['rel_path'])]
        try:
            link = self.share.create_link(
                user_id,
                player,
                [row["id"] for row in rows],
                float(self.clock()) - REPLAY_WINDOW_SECONDS,
                deck_replay_ids=[replay['id'] for replay in self.store.replays_for_player(player)
                                 if replay_in_window(replay, float(self.clock()))],
            )
        except Exception as exc:
            self._log_link_error('录像', exc, 'directory_message')
            return "" if for_delivery else "分享链接暂时生成失败，请稍后再试。"
        note = ""
        if self.tunnel is not None and not link["public"]:
            return "" if for_delivery else "录像已保留在本机，公网分享暂未连接。请稍后再发送“录像 玩家名”查询。"
        if not link["public"]:
            note = "\n还没有配置公网地址，这个链接只能在运行机器人的这台电脑上打开。"
        elif self.tunnel is not None:
            note = ('\n公网可访问时间：从现在起至下方最晚到期时间，且须保持电脑和当前隧道在线。'
                    '\n临时公网地址没有固定保活时长；网络中断、电脑休眠或公网地址变化都可能使链接提前打不开。'
                    f'打不开时请重新发送“录像 {player}”获取当前链接。')
        saved_link = self.store.get_link(link['token'])
        deck_label = self.latest_deck_label(saved_link)
        return (
            f"{reason}\n"
            f"玩家：{player}\n"
            f"对手条件：{'全部' if sub and sub['rank_top'] is None else '前'+str(sub['rank_top'] if sub else 100)}（按收录时排名，排名未知不计入限排名范围）\n"
            f"最近使用卡组：{deck_label}\n"
            f"收录范围：{format_time(link['range_start'])} 至 {format_time(link['created_at'])} 已保存的录像\n"
            f"共 {len(rows)} 个文件（仅提供最近28天保存的录像）。链接最晚到期：{format_time(link['expires_at'])}"
            f"（最长 {self.link_hours:g} 小时，不保证公网地址持续在线。重新查询不会延长这一条）\n"
            f"{link['url']}\n"
            f"直接下载 ZIP：{link['url'].rstrip('/')}/zip\n"
            f"{note}"
        )

    def _focus_player(self, path: Path) -> str:
        try:
            relative = path.resolve().relative_to(self.replay_root.resolve())
        except ValueError:
            return ""
        if len(relative.parts) < 2:
            return ""
        folder = relative.parts[0]
        subscribed = list(dict.fromkeys(
            sub["player"] for sub in self.store.list_subscriptions()
            if folder in player_folders(sub["player"])))
        if len(subscribed) == 1:
            return subscribed[0]
        # 独立名单及未来前100采集不要求QQ订阅；用录像内真实玩家校验目录。
        # 这里只建立事实索引，查询授权仍由订阅/分享范围独立判断。
        try:
            if path.stat().st_size <= 2 * 1024 * 1024:
                matches = [name for name, _main, _extra in decks_from_replay(path.read_bytes())
                           if name and name != '[Server]' and folder in player_folders(name)]
                # 上传端会把假名等压成 "_"，多个玩家可能共用一个目录；此时不猜。
                if len(matches) == 1:
                    return matches[0]
        except (OSError, ValueError):
            pass
        return ""

    def _index_replay_file(self, path: Path, focus: str, *, require_player: bool = False) -> bool:
        """把一个录像文件加入索引，返回是否新增。"""
        try:
            relative = path.resolve().relative_to(self.replay_root.resolve())
        except ValueError:
            return False
        rel_path = str(relative)
        try:
            blob = path.read_bytes()
        except OSError:
            return False
        decks = decks_from_replay(blob)
        players = [name for name, _, _ in decks if name and name != "[Server]"]
        if not players:
            return False
        if require_player and focus not in players:
            return False
        mtime = path.stat().st_mtime
        when = replay_recorded_time(blob)
        recorded = when.timestamp() if when else mtime
        file_ranks = ranks_from_filename(path.name)
        ranks = {}
        for name in players:
            key = name if name in file_ranks else safe_filename_part(name)
            if key in file_ranks:
                ranks[name] = file_ranks[key]
            else:
                ranks[name] = arena_rank_number(name)
        digest = hashlib.sha256(blob).hexdigest()
        self.store.add_replay(digest, focus, rel_path, players, ranks, recorded, saved_at=mtime)
        return True

    def index_player_replays(self, player: str) -> int:
        """查询时按目录补齐某玩家目录里的录像索引，让列表直接反映磁盘内容。

        本地保存与上传接口的目录名口径不同（@、引号、假名等），两种目录都要查；
        目录也可能被多个玩家共用（例如都压成 "_"），只收该玩家确实在场的文件。
        """
        directories = []
        for part in player_folders(player):
            directory = self.replay_root / part
            if directory.is_dir() and directory not in directories:
                directories.append(directory)
        if not directories:
            return 0
        now = time.monotonic()
        if now - self._known_replays_at > 5:
            self._known_replays = self.store.replay_paths()
            self._known_replays_at = now
        known = self._known_replays
        indexed = 0
        for directory in directories:
            for path in sorted(directory.glob("*.yrp")):
                try:
                    relative = path.resolve().relative_to(self.replay_root.resolve())
                except ValueError:
                    continue
                if str(relative) in known:
                    continue
                if self._index_replay_file(path, player, require_player=True):
                    indexed += 1
                    known.add(str(relative))
        return indexed

    def index_collector_data(self) -> None:
        """观战进程启动时补齐旧录像、会话和事实索引；QQ 进程不调用。

        旧版把每局开局时间当成收录时间：这里按落盘时间补齐，旧分享快照保持不变。
        """
        legacy = []
        for replay in self.store.legacy_replays():
            path = safe_replay_file(self.replay_root, replay["rel_path"])
            saved_at = path.stat().st_mtime if path is not None else replay["recorded_at"]
            legacy.append((float(saved_at), int(replay["id"])))
        if legacy:
            self.store.backfill_saved_times(legacy)
        from .match_history import recover_legacy_sessions
        recover_legacy_sessions(self.store, self.replay_root, self.deck_dir)
        self.index_existing_replays()
        self.sync_replay_facts()

    def index_existing_replays(self) -> int:
        """扫描录像目录，把已存在但还没索引的录像（例如 watch.py 保存的）加入索引。"""
        known = {replay["rel_path"] for replay in self.store.all_replays()}
        indexed = 0
        previous = os.environ.get("YGOPRO_SKIP_ARENA_RANK")
        os.environ["YGOPRO_SKIP_ARENA_RANK"] = "1"
        try:
            for path in sorted(self.replay_root.rglob("*.yrp")):
                try:
                    relative = path.resolve().relative_to(self.replay_root.resolve())
                except ValueError:
                    continue
                if str(relative) in known:
                    continue
                focus = self._focus_player(path)
                if not focus:
                    continue
                if self._index_replay_file(path, focus):
                    indexed += 1
        finally:
            if previous is None:
                os.environ.pop("YGOPRO_SKIP_ARENA_RANK", None)
            else:
                os.environ["YGOPRO_SKIP_ARENA_RANK"] = previous
        if indexed:
            self.write_log(f"已索引 {indexed} 个本地已有录像")
        return indexed

    def on_replay_saved(self, written: list[Path], players: list[str], when, digest: str) -> None:
        saved_at = float(self.clock())
        recorded = float(when.timestamp()) if isinstance(when, datetime) else float(self.clock())
        ranks = {
            name: arena_rank_number(name)
            for name in players
            if name and name != "[Server]"
        }
        clean_players = [name for name in players if name]
        for path in written:
            if not path.is_file() or path.stat().st_size <= 0:
                continue
            focus = self._focus_player(path)
            if not focus:
                continue
            relative = path.resolve().relative_to(self.replay_root.resolve())
            replay, created = self.store.add_replay(
                digest,
                focus,
                str(relative),
                clean_players,
                ranks,
                recorded,
                saved_at=saved_at,
            )
            if not created:
                stored = self.replay_root / replay["rel_path"]
                if path.resolve() != stored.resolve() and path.exists():
                    path.unlink()
                continue
            for sub in self.store.list_subscriptions():
                if not self.authorized(sub["user_id"]):
                    continue
                if not subscription_accepts(sub, replay):
                    continue
                if sub["notify"]:
                    self.store.enqueue_notification(sub["user_id"], replay["id"], focus)

    def cleanup_old_files(self) -> int:
        """物理清理复用统一watch后端，前端只负责同步数据库索引。"""
        from .watch_core import cleanup_old_files
        now = float(self.clock())
        from .copy_retention import purge
        try:copies=purge(self.data_dir,now)
        except (OSError,ValueError,TypeError,KeyError):
            copies=dict(removed=0,blocked=['invalid_registry'])
        if copies['removed']:self.write_log(f"已删除{copies['removed']}份按原期限到期的数据备份，源码备份保留")
        if copies['blocked']:self.write_log('到期数据备份有变更或删除失败，已保留待人工核对')
        purged = self.store.purge_expired_facts(now)
        timestamps = {}
        existing = set()
        for replay in self.store.all_replays():
            path = safe_replay_file(self.replay_root, replay['rel_path'])
            if path is not None:
                timestamps[str(path.resolve())] = float(replay['saved_at'])
                existing.add(replay['id'])
        removed = cleanup_old_files(self.replay_root, self.deck_dir, now, replay_times=timestamps)
        for replay in self.store.replays_older_than(now - REPLAY_WINDOW_SECONDS):
            if safe_replay_file(self.replay_root, replay['rel_path']) is None:
                self.store.delete_replay(replay['id'])
                if replay['id'] not in existing:
                    removed += 1
        if removed:
            self.write_log(f"已清理 {removed} 个超过28天的旧录像/卡组")
        self.sync_replay_facts()
        if purged or removed:
            # 记录本轮清理水位：资格快照与卡报/矩阵成品据此在后台重建，
            # 不再各自扫全库判断哪些录像已被删除。
            cache = self.data_dir / 'cache'
            try:
                cache.mkdir(parents=True, exist_ok=True)
                temporary = cache / 'retention-sweep.json.tmp'
                temporary.write_text(json.dumps(dict(at=now, purged=purged, removed=removed),
                                                ensure_ascii=False), encoding='utf-8')
                os.replace(temporary, cache / 'retention-sweep.json')
            except OSError:
                pass
        return removed

    def sync_replay_facts(self) -> int:
        """只同步新增、版本过旧或证据/解析已改变的文件；查询始终另行检查原始到期时间。

        2026-11-30：库内事实已是当前解析版本（report_version>=VERSION）时跳过重导。
        此前每次重启都会把 5 万多场全部重新解析、写库，耗时约 1 小时并与清理争锁；
        事实变化由入库/证据钩子处理，解析版本升级后这些行会因版本落后而自动补导。
        需要强制全量重扫时设 YGOPRO_FORCE_FACTS_RESYNC=1。
        """
        from .replay_analysis import VERSION
        from .share import safe_replay_file
        from .statistics_import import load_report, signature
        force = os.environ.get('YGOPRO_FORCE_FACTS_RESYNC') == '1'
        versions = self.store.fact_versions()
        updated = 0
        existing = set()
        now = float(self.clock())
        for replay in self.store.all_replays():
            identifier = replay['id']
            existing.add(identifier)
            if not replay_in_window(replay, now):
                continue
            if not force and versions.get(replay['digest'], -1) >= VERSION:
                continue
            path = safe_replay_file(self.replay_root, replay['rel_path'])
            if path is None:
                continue
            try:
                marker = signature(path)
                if self._fact_signatures.get(identifier) == marker:
                    continue
                changed = self.store.import_replay_facts(replay, path, load_report(path), now)
                self._fact_signatures[identifier] = marker
                updated += int(changed)
            except (OSError, ValueError, TypeError, KeyError):
                self.write_log(f'录像{identifier}的原子记录暂未同步，保留未知待核对')
        self._fact_signatures = {key:value for key,value in self._fact_signatures.items() if key in existing}
        self.maintain_series_names(updated)
        return updated

    def maintain_series_names(self, updated=0) -> None:
        if not self._series_lock.acquire(blocking=False):
            return
        try:
            self._maintain_series_names(updated)
        finally:
            self._series_lock.release()

    def _maintain_series_names(self, updated=0) -> None:
        """组合命名维护：规则变更后排队，机器空闲时按批重算。

        独立成一个循环调用（naming_loop），不再只挂在 sync_replay_facts 末尾：
        那里一旦重扫几百个录像就要十几分钟才返回，改名/重算会跟着一起“消失”。
        """
        now=float(self.clock())
        series_reference=self.data_dir/'card-series-reference.json'
        series_config=self.data_dir/'series-naming.json'
        series_marker=tuple((p.stat().st_mtime_ns,p.stat().st_size) if p.exists() else None
                            for p in (series_reference,series_config))
        if series_reference.is_file():
            try:
                from .precompute_state import foreground_busy
                if foreground_busy():
                    return
                from .series_naming import load_config, collect_edits
                config=load_config(self.data_dir)
                if series_marker!=self._series_rules_signature:
                    count=collect_edits(self.store,self.data_dir,config,now)
                    self.write_log('命名编辑涉及 %d 副有效构筑' % count)
                    self._series_rules_signature=series_marker
                    self._series_backlog=[]
                idle = series_idle_enough()
                if not idle and not self._series_idle_skipped:
                    self.write_log('组合命名待重算；机器正忙，等空闲再继续（忙时只小步追）')
                    self._series_idle_skipped = True
                if idle:
                    self._series_idle_skipped = False
                if not idle and now-self._series_trickle_at<SERIES_TRICKLE_INTERVAL:
                    return
                # 建清单：空闲时用精确口径（含录像证据）；忙时改用便宜的 SQL 口径，
                # 且半小时才建一次——不然“等空闲”会变成永远不动，历史构筑一直追不上。
                if (not self._series_backlog
                        and (updated or series_marker!=self._series_backlog_signature)
                        and now-self._series_backlog_at
                            >= (SERIES_BACKLOG_INTERVAL if idle else SERIES_TRICKLE_INTERVAL)):
                    self._series_backlog=self.store.pending_series_builds(
                        config,now,self.replay_root if idle else None)
                    self._series_backlog_signature=series_marker
                    self._series_backlog_at=now
                    if self._series_backlog:
                        self.write_log(f'组合命名待重算 {len(self._series_backlog)} 个构筑，'
                                       + ('空闲时按批处理' if idle else '忙时小步推进'))
                limit=SERIES_NAME_BATCH if idle else SERIES_TRICKLE_BATCH
                batch=self.store.fair_naming_batch(self._series_backlog,limit)
                if not batch:
                    return
                if not idle:
                    self._series_trickle_at=now
                result=self.store.name_series_builds(config,now,batch,self.replay_root if idle else None)
                self.store.finish_naming_batch(batch,now)
                done=set(batch)
                self._series_backlog=[b for b in self._series_backlog if b not in done]
                self.write_log('组合命名处理 %d 个，更新 %d 个；常规剩余 %d 个'
                               % (len(batch),int(result.get('changed') or 0),len(self._series_backlog)))
            except (OSError,ValueError,TypeError,KeyError,sqlite3.Error) as exc:
                reason=getattr(exc,'sqlite_errorname',type(exc).__name__)
                self.write_log('组合命名维护暂缓（%s），保留原名和待处理任务' % reason)

    async def naming_loop(self) -> None:
        """每 2 分钟看一次组合命名：改名排队、空闲时按批追历史构筑。"""
        while True:
            try:
                await asyncio.to_thread(self.maintain_series_names)
            except Exception as exc:  # noqa: BLE001
                self.write_log(f'组合命名维护失败：{exc}')
            await asyncio.sleep(SERIES_MAINTAIN_INTERVAL)

    async def cleanup_loop(self) -> None:
        while True:
            try:
                await asyncio.to_thread(self.cleanup_old_files)
                from retention_policy import next_daily_sweep
                delay = next_daily_sweep(float(self.clock()))
                self.write_log(
                    f"保留期批量清理完成，下次约 {int(delay // 60)} 分钟后（每日 03:50）；进程重启会先补跑一次")
            except Exception as exc:
                self.write_log(f"清理旧文件失败：{exc}")
                delay = 60
            await asyncio.sleep(delay)

    async def deliver(self) -> int:
        if self._deliver_lock is None:
            self._deliver_lock = asyncio.Lock()
        async with self._deliver_lock:
            delivered = 0
            if self.qq is None or not getattr(self.qq, "connected", False):
                return 0
            if self.tunnel is not None and not self.share.public_base():
                return 0
            batches = {}
            for row in self.store.pending_notifications():
                sub = self.store.get_subscription(row["user_id"], row["player"])
                replay = self.store.get_replay(row["replay_id"])
                if (not self.authorized(row["user_id"]) or sub is None or not sub["notify"]
                        or replay is None or not subscription_accepts(sub, replay)
                        or not replay_in_window(replay, float(self.clock()))):
                    self.store.mark_skipped(row["user_id"], row["replay_id"])
                    continue
                batches.setdefault((row['user_id'], row['player']), []).append(row)
            for batch in batches.values():
                row = batch[0]
                # 链接生成可能因写锁退避等待；放到线程里，避免卡住 asyncio 收发循环。
                text = await asyncio.to_thread(
                    self.directory_message, row["user_id"], row["player"],
                    "已保存新的观战录像。", for_delivery=True)
                if not text:
                    continue
                ok = await self.qq.send_private(row["user_id"], text)
                if ok:
                    for item in batch:
                        self.store.mark_sent(item['user_id'], item['replay_id'])
                    delivered += len(batch)
                else:
                    for item in batch:
                        self.store.mark_retry(item['user_id'], item['replay_id'])
            return delivered

    def accept_group_guess(self, event, text):
        return (self.authorized(event.get('user_id')) and
                self.card_extras.is_guess_answer('group:' + str(event.get('group_id')), text))

    def accept_group_card_shortcut(self, event, text):
        """群里免@接裸数字/next：只在该群该用户当前有查卡候选时成立。"""
        value = (text or '').strip()
        if not ((value.isascii() and value.isdigit() and len(value) <= 4)
                or value.casefold() == 'next'):
            return False
        user = str(event.get('user_id') or '')
        group = str(event.get('group_id') or '')
        if not user or not group:
            return False
        return self.card_search.has_candidates('group:' + group + ':' + user, max_age=120)

    def accept_group_top100_number(self, event, text):
        answer = str(text or "").strip()
        if not (answer.isascii() and answer.isdigit()):
            return False
        user = str(event.get("user_id") or "")
        group = str(event.get("group_id") or "")
        if not user or not group:
            return False
        key = "group:" + group + ":" + user
        pending = self._top100_deck_candidates.get(key)
        return bool(pending and int(answer) in pending.get("players", {})
                    and self.clock() - pending['time'] <= 300)

    def accept_group_bind_name(self, event, text):
        """「绑定mc」等待期内，允许同一 QQ 号在群里免@直接发玩家名。"""
        value = str(text or "").strip()
        if not value:
            return False
        return self._bind_pending_active(event.get("user_id"))

    def accept_group_extra(self, event, text):
        return (self.accept_group_bind_name(event, text)
                or self.accept_group_top100_number(event, text)
                or self.accept_group_guess(event, text)
                or self.accept_group_card_shortcut(event, text))

    async def _confidential_private_context(self, event, op):
        """临时私聊仅通过NapCat实际群成员查询授权，不猜target_id的含义。"""
        from .watch_token_command import confidential_allowed
        user = str(event.get("user_id") or "")
        if (op not in ("query_enroll", "watch_token")
                or event.get("message_type") != "private"
                or event.get("sub_type") != "group"
                or not user.isascii() or not user.isdigit()
                or confidential_allowed(self, user, "", op)):
            return ""
        remote = self.config.get("remote") or {}
        stats = self.config.get("statistics") or {}
        groups = remote.get("token_groups") if "token_groups" in remote else stats.get("allowed_groups", [])
        groups = {str(g) for g in (groups or []) if str(g).isascii() and str(g).isdigit()}
        source = event.get("group_id")
        if source is not None:
            groups &= {str(source)}
        for group in sorted(groups):
            try:
                result = await self.qq.call("get_group_member_info",
                    {"group_id": int(group), "user_id": int(user), "no_cache": True}, timeout=3)
                data = result.get("data") or {}
                if (result.get("retcode") == 0 and str(data.get("user_id")) == user
                        and str(data.get("group_id")) == group):
                    return "confidential-private:" + group
            except Exception:
                continue
        return ""

    async def on_qq_event(self, event: dict) -> None:
        if self.qq is None:
            return
        is_group = event.get("message_type") == "group"
        if is_group:
            if not self.group_commands:
                return
            text = group_command_text(event, self.group_without_at, self.accept_group_extra)
            if text is None:
                return
        else:
            text = event_text(event)
        user_id = event.get("user_id")
        receiver = event["group_id"] if is_group else user_id
        send = self.qq.send_group if is_group else self.qq.send_private
        forward = self.qq.send_group_forward if is_group else self.qq.send_private_forward
        conversation = "group:" + str(receiver) if is_group else ""
        parsed_command = parse_command(text)
        if parsed_command.get("op") == "roll_dice":
            if not await send(receiver, self._roll_dice_reply(user_id)):
                self.write_log('QQ 指令回复发送失败，未改为其他会话发送。')
            return
        if not is_group:
            conversation = await self._confidential_private_context(event, parsed_command.get("op"))
        # 保密名单群里的「开通查询」「令牌分发」：结果只私聊发给指令发送者，群里不回显。
        if is_group and parsed_command.get("op") in ("query_enroll", "watch_token"):
            from .watch_token_command import confidential_allowed
            if confidential_allowed(self, user_id, conversation):
                private_reply = await observed_thread(self.handle_text, user_id, text, conversation)
                if private_reply:
                    delivered = await self.qq.send_private(user_id, private_reply)
                    if not delivered:
                        self.write_log("保密名单指令私聊发送失败，未在群内回退发送。")
                        # 允许本人在 10 分钟内私聊重发一次，不必重新加名单。
                        self._grant_confidential_retry(user_id)
                        await send(receiver, "私聊发送失败，请私聊我重发一次。")
                return
        answer = str(text or '').strip()
        pending_key = conversation + ':' + str(user_id) if conversation else str(user_id)
        pending = self._top100_deck_candidates.get(pending_key)
        deck_selection = bool(pending and answer.isascii() and answer.isdigit()
                              and int(answer) in pending.get('players', {})
                              and self.clock() - pending['time'] <= 300)
        # 数字/next 选择类消息在 qq 层记成 unknown；这里把标签补成真实语义，
        # 让后台任务和后续阶段能归因（不改业务行为）。
        hot_selection = deck_selection and pending.get('purpose') == 'hot_cards'
        numeric_deck_selection = (deck_selection and pending.get('purpose') == 'rank_or_deck'
                                  and int(answer) == 2)
        deck_selection = deck_selection and not hot_selection and not numeric_deck_selection
        if hot_selection:
            command_operation.set('top100_hot_cards')
        elif numeric_deck_selection:
            command_operation.set('top100_deck')
        elif deck_selection:
            command_operation.set('deck_select')
        elif (parsed_command.get('op') in (None, 'unknown', 'error')
              and (answer.isdigit() or answer.casefold() == 'next')
              and self.card_search.has_candidates(pending_key, max_age=120)):
            command_operation.set('card_select')
        # 没写玩家名时先确认已绑定，避免先回“查询中”再回“未绑定”。
        if (self.authorized(user_id) and not deck_selection
                and parsed_command.get('op') in _PLAYER_DEFAULT_LABELS
                and not parsed_command.get('player')):
            label = _PLAYER_DEFAULT_LABELS[parsed_command['op']]
            if parsed_command.get('op') == 'player_history':
                label = _history_label(parsed_command)
            _, error = self._player_or_self(user_id, None, label)
            if error:
                await send(receiver, error)
                return
        if parsed_command.get('op') == 'player_profile':
            if not self.authorized(user_id):
                await send(receiver, "你没有使用权限，不能订阅或查看录像。")
                return
            await self._start_job_with_feedback(
                self._profile_tasks, receiver, send,
                "玩家资料读取中，依次读取历史、当月历史、构筑、换备、录像，约30秒；"
                "完成后合并成一条聊天记录发到这里。",
                lambda result_send, result_forward: self._player_profile_job(
                    user_id, text, conversation, receiver, result_send, result_forward, event.get('self_id')),
                forward=forward)
            return
        if parsed_command.get('op') in ('deck_build', 'top100_rank_build') or deck_selection:
            await self._start_job_with_feedback(
                self._deck_tasks, receiver, send,
                None if parsed_command.get("op") == "top100_rank_build" else
                "构筑请求已收到，按顺序生成；完成后把结果发到这里。",
                lambda result_send, result_forward: self._deck_build_job(
                    user_id, text, conversation, receiver, result_send,
                    result_forward, event.get('self_id')),
                forward=forward)
            return
        if parsed_command.get('op') == 'player_history':
            await self._start_job_with_feedback(
                self._history_tasks, receiver, send,
                f"{_history_label(parsed_command)}查询中，完成后把结果发到这里。",
                lambda result_send, _: self._history_job(
                    user_id, text, conversation, receiver, result_send, parsed_command))
            return
        if parsed_command.get('op') == 'price_quote':
            await send(receiver, "查价中，约 1 分钟；完成后把结果发到这里。")
            task = asyncio.create_task(self._price_quote_job(parsed_command, receiver, send))
            self._price_quote_tasks.add(task)
            task.add_done_callback(self._price_quote_tasks.discard)
            return
        hint = SLOW_COMMAND_HINTS.get('top100_hot_cards' if hot_selection else
                                      'top100_deck' if numeric_deck_selection else parsed_command.get('op'))
        if (parsed_command.get('op') == 'game_counts' and parsed_command.get('limit') in (100, 200)
                and self._statistics_allowed(user_id, conversation)):
            label = '内战' if parsed_command.get('internal') else '参与'
            hint = f"前{parsed_command['limit']}{label}统计中，完成后把结果发到这里。"
        if not hint and (text.strip().isdigit() or text.strip().casefold() == 'next'):
            session_key = (conversation + ':' + str(user_id)) if conversation else str(user_id)
            if self.card_search.has_candidates(session_key, max_age=120):
                hint = "卡片读取中，完成后把结果发到这里。"
        if hint and self.authorized(user_id) and (
                parsed_command.get('op') != 'stats_page'
                or self._statistics_allowed(user_id, conversation)):
            op = parsed_command.get('op')
            quick = op in ('card_usage', 'card_flow', 'card_winrate', 'card_profile',
                           'game_counts', 'deck_winrate', 'game_winrate', 'side_plan')
            # Card and matchup replies can spend most of the first second in OneBot.
            window = .020 if op in ('card_usage', 'card_flow', 'card_winrate', 'deck_winrate') else .120
            job = self._deck_winrate_job if op == 'deck_winrate' else self._slow_text_job
            await self._start_job_with_feedback(
                self._slow_tasks, receiver, send, None if op == 'card_search' else hint,
                lambda result_send, result_forward: job(
                    user_id, text, conversation, receiver, result_send, result_forward, event.get('self_id')),
                forward=forward, quick_until=(event.get('_local_received_mono', time.monotonic()) + window
                                              if quick else None))
            return
        if parsed_command.get('op') == 'help':
            # 帮助是一条分组清单，直接发文字，不再走合并转发。
            reply = await observed_thread(self.handle_text, user_id, text, conversation)
            if reply is None:
                return
            ok = await send(receiver, reply)
        else:
            reply = await observed_thread(self.handle_text, user_id, text, conversation)
            if reply is None:
                return
            pages = getattr(reply, 'forward_cards', None)
            if pages:
                ok = await forward(receiver, pages, event.get('self_id'))
                if not ok:
                    # 合并转发失败退回普通消息时保留 image_urls，别把图丢掉。
                    ok = await send(receiver, reply)
            else:
                ok = await send(receiver, reply)
        if not ok:
            self.write_log('QQ 指令回复发送失败，未改为其他会话发送。')

    async def _start_job_with_feedback(self, task_set, receiver, send, hint, job, *,
                                       forward=None, quick_until=None):
        """Fast statistics skip the hint. Once queued, a hint always precedes its result."""
        feedback_done = asyncio.Event()
        ready = asyncio.Event()

        async def send_result(*args):
            ready.set()
            await feedback_done.wait()
            return await send(*args)

        async def forward_result(*args):
            ready.set()
            await feedback_done.wait()
            return await forward(*args)

        task = asyncio.create_task(job(send_result, forward_result if forward is not None else None))
        task_set.add(task)
        task.add_done_callback(task_set.discard)
        try:
            if hint is not None:
                if quick_until is not None:
                    task.add_done_callback(lambda _: ready.set())
                    remaining = quick_until - time.monotonic()
                    if remaining > 0:
                        try:
                            await asyncio.wait_for(ready.wait(), remaining)
                        except asyncio.TimeoutError:
                            pass
                    if ready.is_set() or task.done():
                        return
                await send(receiver, hint)
        except asyncio.CancelledError:
            task.cancel()
            raise
        except Exception as exc:
            self.write_log(f"QQ 进度提示发送异常：{type(exc).__name__}")
        finally:
            feedback_done.set()

    async def notify_loop(self) -> None:
        while True:
            try:
                if self.tunnel is not None:
                    # 隧道进程归分享服务；QQ 进程只读同一份隧道状态，自己不再开第二条。
                    if "share" in self.roles:
                        await asyncio.to_thread(self.tunnel.ensure_started)
                    public_ready = bool(self.share.public_base())
                    status = (public_ready, self.tunnel.last_error)
                    if status != self._public_status:
                        self._public_status = status
                        message = ("免费公网分享已连接，之后生成的录像链接可从外网打开。" if public_ready else
                                   (self.tunnel.last_error or "免费公网分享正在连接，待发送的录像通知会保留。"))
                        print(message, flush=True)
                        self.write_log(message)
                await self.deliver()
            except Exception as exc:
                self.write_log(f"发送通知失败：{exc}")
            await asyncio.sleep(2)

    async def napcat_watchdog(self) -> None:
        """只执行本机暂停请求；接口恢复由OneBot重连，不重启或重新登录QQ。"""
        while True:
            await asyncio.sleep(1)
            if self.qq is not None and not self.qq.suspended and (self.data_dir / 'qq-paused.json').exists():
                await self.qq.pause_for_attention('已暂停QQ收发；处理官方QQ提示后请运行 resume-qq.bat。')

    async def deliver_guess_reveals(self) -> int:
        if self._guess_reveal_lock is None:
            self._guess_reveal_lock = asyncio.Lock()
        async with self._guess_reveal_lock:
            pending = self.card_extras.pending_reveals()
            if self.qq is None or not self.qq.connected:
                return 0
            delivered = 0
            for key, conversation, reply in pending:
                if conversation.startswith('group:'):
                    receiver = conversation.split(':', 1)[1]
                    if not self.group_commands or not receiver.isdigit():
                        continue
                    ok = await self.qq.send_group(receiver, reply)
                elif self.authorized(conversation):
                    ok = await self.qq.send_private(conversation, reply)
                else:
                    self.card_extras.acknowledge_reveal(key)
                    continue
                if ok:
                    self.card_extras.acknowledge_reveal(key)
                    delivered += 1
            return delivered

    async def guess_reveal_loop(self) -> None:
        while True:
            try:
                await self.deliver_guess_reveals()
            except Exception:
                self.write_log('猜卡自动揭晓发送失败，稍后重试。')
            await asyncio.sleep(1)

    async def price_watch_loop(self) -> None:
        """每张预定单独错峰巡检：一次只查一张，查完再排下一轮。"""
        cfg = self.config.get("price_watch") or {}
        if cfg.get("enabled") is not True:
            return
        cli = str(cfg.get("cli") or "").strip()
        if not cli:
            self.write_log("price_watch: 未配置 cli，跳过")
            return
        import random
        low = max(60.0, float(cfg.get("interval_min_seconds", 1500)))
        high = max(low, float(cfg.get("interval_max_seconds", 2400)))
        timeout = max(30.0, float(cfg.get("timeout_seconds", 300)))
        retries = max(1, int(cfg.get("retries", 3)))
        retry_delay = max(5.0, float(cfg.get("retry_delay_seconds", 20)))
        delay = max(0.0, float(cfg.get("initial_delay_seconds", 120))) + random.uniform(0, 180)
        self._price_next_allowed = 0.0
        self._price_idle_logged = False
        self._price_ensure_schedules(low, high)
        self.write_log(f"price_watch: 已启用，按预定逐张错峰；每张 {low/60:.0f}-{high/60:.0f} 分钟随机，"
                       f"两张之间至少隔 {float(cfg.get('min_gap_seconds', 300))/60:.0f}-"
                       f"{float(cfg.get('min_gap_max_seconds', 600))/60:.0f} 分钟")
        emu = cfg.get('emulator') or {}
        if emu.get('enabled') is True:
            self.write_log("price_watch: 启动时预热 MuMu 模拟器")
            try:
                await asyncio.to_thread(self._ensure_price_emulator)
            except Exception as exc:
                self.write_log(f"price_watch: 模拟器预热失败：{exc}")
        await asyncio.sleep(delay)
        while True:
            try:
                due = self._price_due_reservation()
                if due is None:
                    if not self._price_idle_logged:
                        self.write_log("price_watch: 当前没有到点的预定，等待")
                        self._price_idle_logged = True
                    await asyncio.sleep(30)
                    continue
                self._price_idle_logged = False
                if time.monotonic() < self._price_next_allowed:
                    await asyncio.sleep(20)
                    continue
                self.write_log(f"price_watch: 检查预定 #{due['id']} {due['name']} {due['rarity']}".strip())
                await asyncio.to_thread(self._price_cycle_one, cfg, cli, timeout, retries, retry_delay, due)
                for group_id in self._price_group_ids(due):
                    self._price_mark_checked(group_id, low, high)
                self._price_next_allowed = time.monotonic() + random.uniform(
                    max(60.0, float(cfg.get("min_gap_seconds", 300))),
                    max(120.0, float(cfg.get("min_gap_max_seconds", 600))))
            except Exception as exc:
                self.write_log(f"price_watch 异常: {exc}")
                await asyncio.sleep(30)
            await asyncio.sleep(20)

    def _price_database_path(self):
        from .price_reservations import DEFAULT_DB
        if self._price_db:
            return Path(self._price_db)
        return Path(self._price_cfg().get("db") or DEFAULT_DB)

    def _price_schedule_conn(self):
        import sqlite3
        conn = sqlite3.connect(self._price_database_path(), timeout=5)
        conn.row_factory = sqlite3.Row
        conn.execute("""CREATE TABLE IF NOT EXISTS reservation_schedule (
            reservation_id INTEGER PRIMARY KEY,
            next_check_at REAL NOT NULL,
            last_check_at REAL
        )""")
        conn.commit()
        return conn

    def _price_ensure_schedules(self, low, high):
        import random
        import sqlite3
        try:
            with closing(self._price_schedule_conn()) as conn:
                rows = conn.execute(
                    "SELECT r.id FROM reservations r LEFT JOIN reservation_schedule s "
                    "ON s.reservation_id=r.id WHERE r.active=1 AND s.reservation_id IS NULL").fetchall()
                now = time.time()
                for row in rows:
                    # 新预定随机摊到未来一个周期内，避免同时到点。
                    conn.execute("INSERT OR IGNORE INTO reservation_schedule (reservation_id, next_check_at) VALUES (?,?)",
                                 (int(row["id"]), now + random.uniform(0, high)))
                conn.commit()
        except (OSError, sqlite3.Error):
            pass

    def _price_due_reservation(self):
        import sqlite3
        try:
            with closing(self._price_schedule_conn()) as conn:
                row = conn.execute(
                    "SELECT r.id,r.name,r.rarity,r.language,s.next_check_at "
                    "FROM reservations r LEFT JOIN reservation_schedule s ON s.reservation_id=r.id "
                    "WHERE r.active=1 AND (s.next_check_at IS NULL OR s.next_check_at<=?) "
                    "ORDER BY COALESCE(s.next_check_at,0) LIMIT 1",
                    (time.time(),)).fetchone()
            return dict(row) if row else None
        except (OSError, sqlite3.Error):
            return None

    def _price_group_ids(self, due):
        """同名、同罕贵、同语言的所有 active 预定共用一次查询。"""
        import sqlite3
        try:
            with closing(self._price_schedule_conn()) as conn:
                rows = conn.execute(
                    "SELECT id FROM reservations WHERE active=1 AND name=? AND rarity=? AND COALESCE(language,'日文')=? ORDER BY id",
                    (due["name"], due["rarity"], due.get("language") or "日文")).fetchall()
            ids = [int(row["id"]) for row in rows]
            return ids or [int(due["id"])]
        except (OSError, sqlite3.Error):
            return [int(due["id"])]

    def _price_mark_checked(self, reservation_id, low, high):
        import random
        import sqlite3
        try:
            with closing(self._price_schedule_conn()) as conn:
                conn.execute(
                    "INSERT INTO reservation_schedule (reservation_id,next_check_at,last_check_at) "
                    "VALUES (?,?,?) ON CONFLICT(reservation_id) DO UPDATE SET "
                    "next_check_at=excluded.next_check_at,last_check_at=excluded.last_check_at",
                    (int(reservation_id), time.time() + random.uniform(low, high), time.time()))
                conn.commit()
        except (OSError, sqlite3.Error):
            pass

    def _top100_rank(self, player: str):
        from .qq_profile_cache import load_roster_index
        from . import deck_naming
        try:
            index = load_roster_index(self.data_dir, self.clock())
            if index is not None:
                return next((int(row['rank']) for row in index if row['player'] == player), None)
            with closing(deck_naming.connect(self.store.path, readonly=True)) as db:
                row = db.execute("SELECT rank FROM stat_current_top100 WHERE player=? AND rank<=100",
                                 (player,)).fetchone()
            return int(row["rank"]) if row else None
        except Exception:
            return None

    @staticmethod
    def _deck_reply_with_rank(reply, rank, *, from_list=False):
        """Refresh only the label; preserve the cached image and all CardReply metadata."""
        if not isinstance(reply, str) or not reply.startswith('玩家：'):
            return reply
        label = ('列表排名' if from_list else '排名') + f'：#{rank}\n' if rank else ''
        text, count = re.subn(r'(?m)^(?:列表排名|排名)：#[0-9]+\n?', label, str(reply), count=1)
        if not count and label:
            first, separator, rest = text.partition('\n')
            text = first + '\n' + label + rest if separator else first + '\n' + label.rstrip()
        if text == str(reply):
            return reply
        if isinstance(reply, CardReply):
            updated = CardReply(text)
            updated.__dict__.update(reply.__dict__)
            return updated
        return text

    def _top100_rank_player(self, rank):
        """Resolve the same in-age roster generation used by keyword lists."""
        from .qq_profile_cache import load_roster_index
        from . import deck_naming
        try:
            index = load_roster_index(self.data_dir, self.clock())
            if index is not None:
                player = next((row['player'] for row in index if row['rank'] == int(rank)), None)
            else:
                with closing(deck_naming.connect(self.store.path, readonly=True)) as db:
                    row = db.execute('SELECT player FROM stat_current_top100 WHERE rank=? AND rank<=100',
                                     (int(rank),)).fetchone()
                player = row['player'] if row else None
        except (sqlite3.Error, OSError, ValueError, TypeError):
            return None, '构筑统计暂时读取失败，请稍后再试。'
        if not player:
            return None, f'前100里没有第 {rank} 名，榜单可能刚刷新，请稍后再试。'
        return player, None

    def _top100_rank_or_deck_text(self, user, rank, conversation='', *, prepare_only=False):
        key = (conversation + ':' + str(user)) if conversation else str(user)
        pending = self._top100_deck_candidates.get(key)
        if (pending and pending.get('purpose') in (None, 'rank20')
                and 0 <= self.clock() - pending['time'] <= 300
                and int(rank) in pending.get('players', {})):
            player = pending['players'][int(rank)]
            if prepare_only:
                return dict(op='deck_build', player=player, rank=int(rank), from_list=True)
            return self._deck_reply_with_rank(self._deck_build_text(user, player), rank, from_list=True)
        self._top100_deck_candidates.pop(key, None)
        keyword = str(rank)
        if not self._top100_deck_hits(keyword):
            if prepare_only:
                player, error = self._top100_rank_player(rank)
                return error if error else dict(op='deck_build', player=player, rank=int(rank))
            return self._top100_rank_build_text(user, rank)
        self._top100_deck_candidates[key] = dict(
            players={1: rank, 2: keyword}, purpose='rank_or_deck', time=self.clock())
        return (f'「{keyword}」想查哪一种？\n'
                f'1. 第{rank}名玩家的构筑\n'
                f'2. 卡组名包含“{keyword}”的玩家\n'
                '注：5分钟内回复1或2')

    def _top100_rank_build_text(self, user_id, rank: int):
        player, error = self._top100_rank_player(rank)
        if error:
            return error
        return self._deck_reply_with_rank(self._deck_build_text(user_id, player), rank)

    def _card_snapshot_inputs(self, card_name=None, *, code=None, prepare=False):
        """前百人口快照的读取入口；快照不可用时返回 None，由原路径兜底。"""
        from . import qq_card_cache
        try:
            now = self.clock()
            meta = qq_card_cache.ensure_snapshot(self.store.path, self.data_dir, now) if prepare else None
            return qq_card_cache.inputs_for(self.store.path, self.data_dir, now,
                                            card_name, code=code, _meta=meta)
        except Exception:
            if prepare:
                raise ValueError('统计数据暂时不可用，请稍后再试。') from None
            return None

    def _record_cache(self, cache, outcome, code=None):
        """观测打点：缓存命中/未命中（不改业务行为；供 qq_weekly_report 统计命中率）。"""
        try:
            diagnostics = active_diagnostics.get()
            if diagnostics is None:
                return
            diagnostics.record('cache_result', operation=command_operation.get() or 'unknown',
                               cache=str(cache), outcome=outcome, code=code)
        except Exception:
            pass

    def _card_fast_reply(self, command):
        """锁外快路径：只读快照/胜率档案；未命中返回 None，交给原慢命令队列。"""
        op = command.get('op')
        name = command.get('name') or ''
        if op == 'card_usage':
            inputs = self._card_snapshot_inputs(name)
            if inputs is None:
                self._record_cache('card_usage', 'miss')
                return None
            self._record_cache('card_usage', 'hit')
            return self._card_usage_reply(name, load_inputs=lambda value=inputs: value)
        if op == 'card_flow':
            inputs = self._card_snapshot_inputs(name)
            if inputs is None:
                self._record_cache('card_flow', 'miss')
                return None
            self._record_cache('card_flow', 'hit')
            return self._card_flow_reply(name, load_inputs=lambda value=inputs: value)
        if op == 'card_winrate':
            from .card_winrate_query import cached
            payload, code = cached(self.store.path, self.data_dir, self.clock(), name)
            if payload is None:
                self._record_cache('card_winrate', 'miss', code=code)
                return None
            self._record_cache('card_winrate', 'hit', code=code)
            return self._card_winrate_pages(payload)
        return None

    def _card_query_reply(self, session_key, action, value="", purpose=None):
        from .card_search import card_name, compact_lookup_reply
        reply = self.card_search.handle(session_key, action, value, purpose=purpose, localized_image=True)
        card = getattr(reply, 'selected_card', None)
        purpose = getattr(reply, 'purpose', None)
        if not purpose:
            return compact_lookup_reply(reply, self.card_extras._select_table)
        if not card:
            return reply
        code = str(int(card['id']))
        handlers = (('使用量', 'card_usage', self._card_usage_reply),
                    ('单卡流向', 'card_flow', self._card_flow_reply),
                    ('单卡胜率', 'card_winrate', self._card_winrate_reply))
        if purpose != 'card_profile':
            return next(handler(code) for _, op, handler in handlers if op == purpose)
        from functools import cache
        from .card_usage_pie import load_card_inputs

        query_time = self.clock()

        @cache
        def load_inputs():
            return self._card_snapshot_inputs(code=code, prepare=True)

        sections = [{'text': f"卡片：{card_name(card)}（{int(code):08d}）\n卡片详情、使用量、单卡流向、单卡胜率。"},
                    {'text': '【卡片详情】\n' + str(reply), 'images': reply.image_urls}]
        for title, op, handler in handlers:
            try:
                with phase('profile_' + op):
                    if op == 'card_winrate':
                        result = handler(code)
                    else:
                        snapshot_inputs = self._card_snapshot_inputs(code=code)
                        result = handler(code, load_inputs=(lambda value=snapshot_inputs: value)
                                         if snapshot_inputs is not None else load_inputs)
                for page in (getattr(result, 'forward_cards', None)
                             or getattr(result, 'pages', None) or [result]):
                    text_page = page.get('text') if isinstance(page, dict) else page
                    sections.append({'text': f'【{title}】\n{text_page}',
                                     'images': list(getattr(result, 'image_urls', None) or [])})
            except Exception as exc:
                self.write_log(f"卡片资料 {title} 读取失败：{type(exc).__name__}: {exc}")
                sections.append({'text': f'【{title}】读取失败，请稍后单独查询。'})
        result = CardReply('\n\n'.join(node['text'] for node in sections))
        result.forward_cards = sections
        return result

    def _card_flow_reply(self, card_name, *, load_inputs=None):
        from .card_flow import render_flow
        if load_inputs is None:
            snapshot_inputs = self._card_snapshot_inputs(card_name, prepare=True)
            if snapshot_inputs is not None:
                load_inputs = lambda value=snapshot_inputs: value
        try:
            pages, data = render_flow(self.store.path, self.data_dir, self.clock(), card_name,
                                load_inputs=load_inputs)
        except ValueError as exc:
            return f"单卡流向查询失败：{exc}"
        image_urls = ["base64://" + base64.b64encode(page).decode("ascii") for page in pages]
        if data.get('partition') == 'extra':
            return CardReply(f"前100单卡流向 · {data['name']}（{data['code']:08d}）\n"
                             f"首局额外携带 {data['extra_used']}/{data['current']} 人，"
                             f"涉及 {len(data['shown'])} 个卡组。", image_urls=image_urls)
        shown = data.get('shown')
        shown = len(shown) if shown is not None else len(data['items'])
        total_used = data.get('total_used')
        if total_used is None:
            total_used = data.get('used') or 0
        small = data.get('small_groups') or []
        if len(pages) == 2:
            pages_text = f"共 2 张：第 1 张 ≥3 人卡组条形，第 2 张 ≤2 人卡组明细（{len(small)} 个，全列）"
        else:
            pages_text = "共 1 张：≥3 人卡组的条形（没有 ≤2 人卡组需要列）"
        text = (f"前100单卡流向：{data['name']}（{data['code']:08d}）\n"
                f"有构筑 {data['covered']}/{data.get('total_players') or data['current']} 人；"
                f"主卡 {data.get('main_used', 0)} 人 / 备牌换入 {data.get('side_used', 0)} 人 / "
                f"合计 {total_used} 人；{shown} 个卡组有人带卡（共 {len(data['items'])} 类）\n"
                f"{pages_text}；主卡/换入/合计均保留，条内数字为人数。")
        return CardReply(text, image_urls=image_urls)

    def _card_winrate_pages(self, payload):
        from .qq_card_winrate_reply import messages
        from .reply_format import BEIJING
        generated = payload.get('generated_at')
        footer = (f"数据时间 {datetime.fromtimestamp(generated, BEIJING):%m-%d %H:%M}"
                  if generated else None)
        pages = messages(payload, footer=footer)
        # 使用/起手两条结果合成一条聊天记录，避免群里连续刷两条。
        reply = CardReply('\n\n'.join(pages))
        reply.forward_cards = [{'text': page} for page in pages]
        return reply

    def _card_winrate_reply(self, card_name):
        from .card_winrate_query import query
        try:
            payload = query(self.store.path, self.data_dir, self.replay_root, self.clock(),
                            card_name, on_publish_failure=self.write_log)
        except ValueError as exc:
            return f"单卡胜率查询失败：{exc}"
        return self._card_winrate_pages(payload)

    def _card_usage_reply(self, card_name, *, load_inputs=None):
        from .card_usage_pie import render
        if load_inputs is None:
            snapshot_inputs = self._card_snapshot_inputs(card_name, prepare=True)
            if snapshot_inputs is not None:
                load_inputs = lambda value=snapshot_inputs: value
        try:
            blob, data = render(self.store.path, self.data_dir, self.clock(), card_name,
                                load_inputs=load_inputs)
        except ValueError as exc:
            return f"使用量查询失败：{exc}"
        image_url = "base64://" + base64.b64encode(blob).decode("ascii")
        if data.get('partition') == 'extra':
            return CardReply(f"前100使用量 · {data['name']}（{data['code']:08d}）\n"
                             f"首局额外携带 {data['extra_used']}/{data['current']} 人\n"
                             + '，'.join(f'{k}张 {v}人' for k,v in data['extra_dist'].items()), image_url)
        known = data.get('side_known') or 0
        unknown = data.get('side_unknown') or 0
        main_known = data.get('main_known') or 0
        main_unknown = data.get('main_unknown') or 0
        if not known:
            side = "备牌无换备证据"
        elif data['side_used']:
            side = f"备牌换入 {data['side_total']} 张（≥{data['side_used']} 人）"
        else:
            side = "备牌换入 0 人（未被换入）"
        total = data.get('total_players') or data['current']
        excluded = data.get('excluded') or 0
        head = (f"有构筑 {data['covered']}/{total} 人"
                + (f"（{excluded} 人无有效首局，已忽略）" if excluded else ""))
        text = (f"前100使用量：{data['name']}（{data['code']:08d}）\n"
                f"{head}；"
                f"主卡 {data['main_total']} 张（{main_known} 人确证首局）；{side}；"
                f"总投入 {data['total_total']} 张（下界）\n"
                f"主卡投入人数：" + "，".join(f"{k}张 {v}人" for k, v in data['main_dist'].items()) +
                (f"；未知 {main_unknown} 人" if main_unknown else "") +
                "\n备牌换入人数：" + ("，".join(f"{k}张 {v}人" for k, v in data['side_dist'].items())
                                    if known else "无换备证据") +
                (f"；未知 {unknown} 人" if unknown else "") +
                "\n总投入人数（主卡+换入）：" +
                ("，".join(f"{k}张 {v}人" for k, v in data['total_dist'].items())
                 if main_known else "无确证首局") + (f"；未知 {main_unknown} 人" if main_unknown else ""))
        return CardReply(text, image_url)

    def _top100_pie_reply(self):
        from .qq_pie_reply import load

        cached = load(self.store.path, self.clock())
        if cached is None:
            return "前百饼图尚无可用成品，后台会排队刷新，请稍后查询。"
        text, parts = cached
        urls = ["base64://" + base64.b64encode(part).decode("ascii") for part in parts]
        reply = CardReply(text, image_urls=urls)
        reply.image_first = True
        return reply

    def _top100_latest_views(self):
        from . import deck_naming
        # Single flight: a burst of different keywords computes the roster once.
        with self._top100_views_lock:
            now = float(self.clock())
            with closing(deck_naming.connect(self.store.path, readonly=True)) as db:
                stamp = (tuple(tuple(r) for r in db.execute(
                    'SELECT rank,player FROM stat_current_top100 ORDER BY rank')),
                    tuple(db.execute('SELECT revision FROM stat_classification_state WHERE singleton=1').fetchone()),
                    tuple(db.execute('SELECT COUNT(*),MAX(received_at) FROM stat_games WHERE expires_at>?', (now,)).fetchone()),
                    tuple(tuple(r) for r in db.execute('SELECT * FROM stat_exclusions ORDER BY digest,player')))
                cached = self._top100_views_cache
                if cached and cached[0] == stamp and 0 <= now - cached[1] < 30:
                    return cached[2]
                views = {r['player']: r for r in deck_naming.latest_views(db, now, self.replay_root)}
                self._top100_views_cache = (stamp, now, views)
                return views


    def _top100_hot_cards_text(self, user, keyword='', conversation='', *, mode='main', selected_deck=None):
        from .card_usage_pie import collect_hot_cards, hot_card_messages, load_hot_card_population

        now = float(self.clock())
        meta = load_hot_card_population(self.store.path, self.data_dir, now)
        if meta is None:
            return '前百暂无有效构筑档案，请稍后再查。'
        valid = [person for person in meta['people'] if meta['latest'].get(person['player'])]
        if not valid:
            return '前百暂无有效构筑档案，请稍后再查。'
        key = (conversation + ':' + str(user)) if conversation else str(user)
        self._top100_deck_candidates.pop(key, None)
        decks = {}
        for person in valid:
            decks.setdefault(person.get('deck_type') or '未识别', []).append(person['player'])
        deck = selected_deck
        if keyword:
            wanted = keyword.strip().lower()
            hits = sorted(name for name in decks if wanted in name.lower())
            if not hits:
                return f'前100里没有卡组名包含「{keyword}」的有效档案。'
            if len(hits) > 1:
                self._top100_deck_candidates[key] = dict(
                    players={index: name for index, name in enumerate(hits, 1)},
                    purpose='hot_cards', mode=mode, time=now)
                choices = [f'{index}. {name}（{len(decks[name])}人）'
                           for index, name in enumerate(hits, 1)]
                return TextPages(['\n'.join([f'【热卡 · 选择卡组｜{start + 1}—{min(start + 10, len(hits))}】',
                    *choices[start:start + 10], '注：5分钟内回复编号选择卡组'])
                    for start in range(0, len(choices), 10)])
            deck = hits[0]
        if deck is not None and deck not in decks:
            return '该卡组当前没有有效档案，请重新发送「前百热卡 卡组名」。'
        payloads = collect_hot_cards(self.store.path, self.data_dir, now, mode=mode,
                                    players=decks[deck] if deck is not None else None,
                                    snapshot=meta, limit=50)
        if not payloads and mode == 'extra':
            return '暂无可统计的首局额外卡记录。'
        if not payloads:
            return '暂无可用的备牌净换入记录。' if mode == 'side' else '暂无可统计的主卡记录。'
        pages = hot_card_messages(payloads, mode=mode, deck=deck)
        reply = CardReply(pages[0])
        reply.forward_cards = [{'text': page} for page in pages]
        return reply


    def _top100_deck_hits(self, keyword):
        from . import qq_profile_cache
        wanted = keyword.strip().lower()
        hits = []
        try:
            index = qq_profile_cache.load_roster_index(self.data_dir, self.clock())
        except Exception:
            index = None
        if index is not None:
            self._record_cache('top100_deck_index', 'hit')
            for person in index:
                deck = person['deck_type']
                if wanted in str(deck).lower():
                    hits.append((person['rank'], person['player'], deck))
        else:
            self._record_cache('top100_deck_index', 'miss')
            from . import deck_naming
            with closing(deck_naming.connect(self.store.path, readonly=True)) as db:
                roster = deck_naming.roster(db)
            views = self._top100_latest_views()
            for row in roster:
                deck = (views.get(row["player"]) or {}).get("deck_type") or "未识别"
                if wanted in str(deck).lower():
                    hits.append((row["rank"], row["player"], deck))
        hits.sort(key=lambda item: (item[0], item[1]))
        return hits

    def _top100_deck_text(self, user: str, keyword: str, conversation: str = "") -> str:
        hits = self._top100_deck_hits(keyword)
        key = (conversation + ":" + user) if conversation else user
        self._top100_deck_candidates.pop(key, None)
        if not hits:
            return f"前100里没有卡组名包含「{keyword}」的玩家。"
        if len(hits) == 1:
            return self._deck_build_text(user, hits[0][1])
        self._top100_deck_candidates[key] = {
            "players": {int(rank): player for rank, player, _ in hits},
            "time": self.clock(),
        }
        lines = [f"前100中卡组名包含「{keyword}」的玩家（{len(hits)} 人）："]
        for rank, player, deck in hits:
            lines.append(f"#{rank} {player} · {deck}")
        lines.append("注：回复天梯名次选择玩家")
        return "\n".join(lines)


    def _card_name_known(self, name):
        """查价前确认本地卡库有明确卡名，避免把“沉默”等词当卡名去翻页面。"""
        try:
            from .statistics_card_names import index
            from .card_usage_pie import normalize
            if not hasattr(self, "_card_name_lookup"):
                lookup = set()
                for info in index(self.data_dir).values():
                    for key in ("cn_name", "sc_name", "md_name", "nwbbs_n", "cnocg_n"):
                        if info.get(key):
                            lookup.add(normalize(info[key]))
                self._card_name_lookup = lookup
            wanted = normalize(name)
            if wanted.isdigit() and len(wanted) >= 5:
                return any(str(info.get("id")) == wanted for info in index(self.data_dir).values())
            if wanted in self._card_name_lookup:
                return True
            # 本地没有时再用百鸽精确匹配；API 不可用就按未知处理。
            cache = getattr(self, "_card_name_api_cache", None)
            if cache is None:
                cache = self._card_name_api_cache = {}
            if name in cache:
                return cache[name]
            answer = bool(self.card_search.api_has_exact_name(name))
            cache[name] = answer
            while len(cache) > 256:
                cache.pop(next(iter(cache)))
            return answer
        except Exception:
            return True

    def _price_quote_blocking(self, command):
        from .price_quote import PriceQuote, format_quote
        from .price_shipping import ShippingCache
        if not self._card_name_known(command.get("name") or ""):
            return (f"没有识别到明确卡名「{command.get('name') or ''}」。请写完整卡名，"
                    "例如：查价 灰流丽 日文；简体中文可写 简体中文/简中。")
        if not self._ensure_price_emulator():
            return "模拟器未就绪：已尝试启动 MuMu，但 90 秒内没有连上设备。请检查 MuMu 是否被关闭或 adb 端口是否变化。"
        if not self._price_ui_lock.acquire(timeout=180):
            return "前面还有查价在跑，请稍后再试。"
        try:
            result = PriceQuote(ShippingCache(self._price_database_path()), log=self.write_log).quote(
                command["name"], command.get("rarity") or "", command.get("language") or "日文")
            return format_quote(result)
        finally:
            self._price_ui_lock.release()

    def _profile_fast_reply(self, user_id, text, conversation):
        command = parse_command(text)
        op = command.get('op')
        if op not in ('deck_build', 'game_winrate', 'side_plan'):
            return None
        from .private_commands import dispatch
        handled, reply = dispatch(self, str(user_id), text, conversation)
        if handled:
            return reply
        if not self.authorized(user_id) or self._bind_pending_active(str(user_id)):
            return None
        player, error = self._player_or_self(user_id, command.get('player'), '玩家')
        if error:
            return error
        if op == 'deck_build':
            return self._deck_build_text(str(user_id), player, cache_only=True)
        if op == 'game_winrate':
            return self._game_winrate_text(player, cache_only=True)
        return self._side_plan_text(player, cache_only=True)

    async def _statistics_call(self, function, *args, timeout=None):
        async def work():
            async with observed_lock(self._statistics_queue_lock()):
                return await observed_thread(function, *args)
        task = asyncio.create_task(work())
        if not hasattr(self, '_statistics_jobs'):
            self._statistics_jobs = set()
        self._statistics_jobs.add(task)
        def finished(done):
            self._statistics_jobs.discard(done)
            if not done.cancelled():
                error = done.exception()
                if error is not None:
                    self.write_log('统计工作结束异常：' + type(error).__name__)
        task.add_done_callback(finished)
        protected = asyncio.shield(task)
        return await protected if timeout is None else await asyncio.wait_for(protected, timeout)

    def _statistics_queue_lock(self):
        # Bind only inside a running event loop (also works on Python 3.9).
        if self._statistics_command_lock is None:
            self._statistics_command_lock = asyncio.Lock()
        return self._statistics_command_lock


    def _grant_confidential_retry(self, user_id):
        """群内保密命令私聊发送失败后，给该用户一次性的私聊重发许可（10 分钟）。"""
        self._confidential_retry[str(user_id)] = self.clock() + 600

    def _take_confidential_retry(self, user_id) -> bool:
        """取出并作废一次性许可；过期视为无效。"""
        until = self._confidential_retry.pop(str(user_id), None)
        return until is not None and until >= self.clock()

    @observe('background_job')
    async def _deck_build_job(self, user_id, text, conversation, receiver, send, forward=None, self_id=None):
        try:
            reply = await observed_thread(self._profile_fast_reply, user_id, text, conversation)
            prepared = None
            command = parse_command(text)
            if reply is None and command.get('op') == 'top100_rank_build' and self.authorized(user_id):
                from .qq_profile_cache import load_roster_index
                # An absent roster can require expensive fallback selection;
                # leave that case behind the original generation queue.
                index = await observed_thread(load_roster_index, self.data_dir, self.clock())
                if index is not None:
                    prepared = await observed_thread(self._top100_rank_or_deck_text,
                        str(user_id), command['rank'], conversation, prepare_only=True)
                if isinstance(prepared, dict) and prepared.get('op') == 'deck_build':
                    reply = await observed_thread(self._deck_build_text, str(user_id),
                                                  prepared['player'], cache_only=True)
                    if reply is not None:
                        reply = self._deck_reply_with_rank(reply, prepared['rank'],
                                                          from_list=prepared.get('from_list', False))
                elif not isinstance(prepared, int):
                    reply = prepared
            if reply is None:
                async with observed_lock(self._statistics_queue_lock()):
                    if command.get('op') == 'top100_rank_build' and self.authorized(user_id):
                        if prepared is None:
                            prepared = await observed_thread(self._top100_rank_or_deck_text,
                                str(user_id), command['rank'], conversation, prepare_only=True)
                        if isinstance(prepared, int) or (isinstance(prepared, dict) and prepared.get('op') == 'deck_build'):
                            await send(receiver, '构筑请求已收到，按顺序生成；完成后把结果发到这里。')
                            if isinstance(prepared, dict):
                                reply = await observed_thread(self._deck_build_text, str(user_id), prepared['player'])
                                reply = self._deck_reply_with_rank(reply, prepared['rank'], from_list=prepared.get('from_list', False))
                            else:
                                reply = await observed_thread(self._top100_rank_build_text, str(user_id), prepared)
                        else:
                            reply = prepared
                    else:
                        reply = await observed_thread(self.handle_text, user_id, text, conversation)
        except asyncio.TimeoutError:
            reply = "构筑生成超时，请稍后再试。"
        except Exception as exc:
            reply = f"构筑暂时失败：{exc}"
        try:
            pages = getattr(reply, 'forward_cards', None)
            if pages and forward is not None:
                try:
                    if await forward(receiver, pages, self_id):
                        return
                except Exception as exc:
                    self.write_log(f"构筑合并转发失败：{type(exc).__name__}: {exc}")
            await send(receiver, reply)
        except Exception as exc:
            self.write_log(f"构筑结果发送失败：{exc}")


    @observe('background_job', foreground=False)
    async def _deck_winrate_job(self, user_id, text, conversation, receiver, send, forward=None, self_id=None):
        """Sleep outside both foreground.lock and the statistics queue, then resume once."""
        from .game_winrate import DeckPending, deck_generation
        from .precompute_state import foreground_activity
        try:
            with foreground_activity():
                reply = await self._statistics_call(self.handle_text, user_id, text, conversation)
            if isinstance(reply, DeckPending):
                if reply.reason == 'db_busy':
                    await asyncio.sleep(2)
                else:
                    deadline = time.monotonic() + 360
                    while time.monotonic() < deadline:
                        current = await asyncio.to_thread(deck_generation, self.store.path)
                        if current is not None and current != reply.generation:
                            break
                        await asyncio.sleep(min(8, max(0, deadline - time.monotonic())))
                    else:
                        reply = '前200内战数据仍未刷新完成，本次等待已结束，请稍后再试。'
                if isinstance(reply, DeckPending):
                    if not self.authorized(user_id):
                        return
                    with foreground_activity():
                        reply = await self._statistics_call(self.handle_text, user_id, text, conversation)
        except asyncio.TimeoutError:
            reply = '处理超时，请稍后再试。'
        except Exception as exc:
            self.write_log('卡组胜率查询异常：' + type(exc).__name__)
            reply = '前200内战数据读取失败，请稍后再试。'
        if reply is not None and self.authorized(user_id):
            try:
                await send(receiver, str(reply))
            except Exception as exc:
                self.write_log('卡组胜率发送异常：' + type(exc).__name__)

    @observe('background_job')
    async def _slow_text_job(self, user_id, text, conversation, receiver, send, forward=None, self_id=None):
        """在后台跑慢命令，结果（含合并转发卡片）单独发送。"""
        try:
            command = parse_command(text)
            ranked_count = command.get('op') == 'game_counts' and command.get('limit') in (100, 200)
            fast_reply = None
            if command.get('op') in ('card_usage', 'card_flow', 'card_winrate'):
                try:
                    fast_reply = await asyncio.to_thread(self._card_fast_reply, command)
                except Exception as exc:
                    self.write_log(f"卡片快路径失败：{type(exc).__name__}: {exc}")
            else:
                fast_reply = await observed_thread(self._profile_fast_reply, user_id, text, conversation)
            if fast_reply is not None:
                reply = fast_reply
            elif (ranked_count or command.get('op') in ('top100_deck', 'top100_pie', 'top100_hot_cards', 'card_usage', 'card_flow', 'card_winrate',
                                                'card_profile', 'card_select', 'card_next', 'deck_winrate', 'game_winrate', 'side_plan')
                    or text.strip().isdigit() or text.strip().casefold() == 'next'):
                reply = await self._statistics_call(self.handle_text, user_id, text, conversation)
            else:
                reply = await asyncio.wait_for(
                    observed_thread(self.handle_text, user_id, text, conversation), timeout=120)
        except asyncio.TimeoutError:
            reply = "处理超时，请稍后再试。"
        except Exception as exc:
            reply = f"处理失败：{exc}"
            self.write_log(f"慢命令任务异常：{type(exc).__name__}: {exc}")
        if reply is None:
            return
        try:
            text_pages = getattr(reply, 'pages', None)
            if text_pages:
                for page in text_pages:
                    await send(receiver, page)
                return
            pages = getattr(reply, 'forward_cards', None)
            if pages:
                try:
                    if forward is not None and await forward(receiver, pages, self_id):
                        return
                except Exception as exc:
                    self.write_log(f"合并转发失败：{type(exc).__name__}: {exc}")
                if all(isinstance(node, dict) for node in pages):
                    for node in pages:
                        await send(receiver, CardReply(node.get('text') or '',
                                                       image_urls=node.get('images') or []))
                    return
            await send(receiver, str(reply) if pages else reply)
        except Exception as exc:
            self.write_log(f"慢命令结果发送失败：{exc}")


    async def _history_reply(self, user_id, text, conversation, parsed_command):
        # Keep the normal authorization, binding and canonical name handling.
        with phase('history_resolve'):
            prepared = await asyncio.wait_for(observed_thread(
                self.handle_text, user_id, text, conversation,
                parsed_history=parsed_command, history_prepare=True), timeout=60)
        if not isinstance(prepared, tuple):
            return prepared
        player, command = prepared
        from .history_worker import query
        return await query(self.player_history, player, monthly=bool(command.get('monthly')),
                           month_start=command.get('month_start'))

    @observe('background_job')
    async def _history_job(self, user_id, text, conversation, receiver, send, parsed_command):
        try:
            reply = await self._history_reply(user_id, text, conversation, parsed_command)
        except asyncio.TimeoutError:
            reply = "历史查询超时，请稍后再试。"
        except Exception as exc:
            reply = f"历史查询失败：{exc}"
            self.write_log(f"历史查询任务异常：{type(exc).__name__}: {exc}")
        try:
            await send(receiver, reply)
        except Exception as exc:
            self.write_log(f"历史结果发送失败：{exc}")

    @observe('background_job')
    async def _player_profile_job(self, user_id, text, conversation, receiver, send, forward, self_id):
        """玩家 xxx：把历史/当月/构筑/胜率/换备/录像合并成一条聊天记录。"""
        command = parse_command(text)
        player, error = self._player_or_self(user_id, command.get('player'), '玩家')
        if error:
            await send(receiver, error)
            return
        sections = []
        recent, monthly = {}, {}
        deck = None
        for title, command_text in (('历史', '历史'), ('当月历史', '当月历史'), ('构筑', '构筑'),
                                    ('胜率', '胜率'), ('换备', '换备'), ('录像', '录像')):
            try:
                if command_text in ('构筑', '换备', '胜率'):
                    query_text = f'{command_text} {player}'
                    reply = await observed_thread(self._profile_fast_reply, user_id, query_text, conversation)
                    if reply is None:
                        reply = await self._statistics_call(self.handle_text, user_id, query_text,
                                                            conversation, timeout=90)
                elif command_text in ('历史', '当月历史'):
                    history_text = f'{command_text} {player}'
                    reply = await self._history_reply(user_id, history_text, conversation,
                                                      parse_command(history_text))
                else:
                    reply = await asyncio.wait_for(
                        observed_thread(self.handle_text, user_id,
                                          f'{command_text} {player}', conversation), timeout=60)
            except asyncio.TimeoutError:
                sections.append({'text': f'【{title}】\n注：读取超时，请稍后再试。'})
                continue
            except Exception as exc:
                sections.append({'text': f'【{title}】\n注：暂时取不到，请稍后再试。'})
                self.write_log(f"玩家资料 {title} 读取失败：{type(exc).__name__}: {exc}")
                continue
            if reply is None:
                continue

            summary = getattr(reply, 'summary', {})
            if command_text == '历史':
                recent = summary
            elif command_text == '当月历史':
                monthly = summary
                if monthly.get('month'):
                    title = f"{monthly['month']}月"
            elif command_text == '构筑':
                deck = next((line.removeprefix('卡组：') for line in str(reply).splitlines()
                             if line.startswith('卡组：')), None)
            elif command_text == '胜率' and not deck:
                deck = next((line.removeprefix('最新构筑：').split('（', 1)[0]
                             for line in str(reply).splitlines() if line.startswith('最新构筑：')), None)
            pages = getattr(reply, 'pages', None)
            if pages:
                for index, page in enumerate(pages, 1):
                    prefix = f'【{title}】' if len(pages) == 1 else f'【{title} {index}/{len(pages)}】'
                    sections.append({'text': prefix + '\n' + _profile_body(page, player)})
                continue
            urls = list(getattr(reply, 'image_urls', None) or [])
            one = getattr(reply, 'image_url', None)
            if one and one not in urls:
                urls.insert(0, one)
            sections.append({'text': f'【{title}】\n{_profile_body(reply, player)}',
                             'images': urls, 'image_first': True})
        sections.insert(0, {'text': _profile_preview(player, recent, monthly, deck)})
        try:
            sent = await forward(receiver, sections, self_id)
        except Exception as exc:
            self.write_log(f"玩家资料合并转发失败：{type(exc).__name__}: {exc}")
            sent = False
        if sent:
            return
        # 合并转发不支持图片/节点时，退回逐段发送，至少把文字送出。
        for node in sections:
            try:
                urls = node.get('images') or []
                if urls:
                    reply = CardReply(node.get('text') or '', urls[0])
                    reply.image_urls = urls
                    reply.image_first = True
                    await send(receiver, reply)
                else:
                    await send(receiver, node.get('text') or '')
            except Exception as exc:
                self.write_log(f"玩家资料分段发送失败：{type(exc).__name__}: {exc}")

    @observe('background_job')
    async def _price_quote_job(self, command, receiver, send):
        try:
            reply = await asyncio.wait_for(
                observed_thread(self._price_quote_blocking, command), timeout=300)
        except asyncio.TimeoutError:
            reply = "查价超时：集换社页面没有响应，已复位，请稍后重试。"
            await asyncio.to_thread(self._reset_price_ui)
        except Exception as exc:
            from .price_quote import PriceQuoteError
            reply = (str(exc) if isinstance(exc, PriceQuoteError)
                     else "查价暂时不可用：集换社页面异常，已复位，请稍后再试。")
            self.write_log(f"查价异常: {type(exc).__name__}: {exc}")
        try:
            await send(receiver, reply)
        except Exception as exc:
            self.write_log(f"查价结果发送失败：{exc}")

    def _reset_price_ui(self):
        if not self._price_ui_lock.acquire(timeout=90):
            self.write_log("查价: reset 等待 UI 锁超时，跳过复位")
            return
        try:
            try:
                self._adb(["shell", "am", "force-stop", self._price_package()], timeout=20)
                self._adb(["shell", "uiautomator", "dump", "/sdcard/jhs_ui.xml"], timeout=10)
            except Exception:
                pass
        finally:
            self._price_ui_lock.release()

    def _price_cycle_one(self, cfg, cli, timeout, retries, retry_delay, due):
        if not self._price_ui_lock.acquire(timeout=10):
            self.write_log("price_watch: 设备正被查价占用，本轮跳过")
            return
        try:
            from .price_ui_lock import PriceUiLock
            with PriceUiLock(timeout=120):
                self._price_cycle_one_unlocked(cfg, cli, timeout, retries, retry_delay, due)
        finally:
            self._price_ui_lock.release()

    def _price_cycle_one_unlocked(self, cfg, cli, timeout, retries, retry_delay, due):
        group_ids = self._price_group_ids(due)
        if len(group_ids) > 1:
            self.write_log(f"price_watch: 预定 #{due['id']} 同卡合并检查 {len(group_ids)} 条")
        if not self._ensure_price_emulator():
            self.write_log("price_watch: 模拟器/设备未就绪，本轮跳过，下一轮再试")
            return
        self._start_price_app()
        for attempt in range(1, retries + 1):
            started = datetime.now().astimezone().replace(microsecond=0)
            try:
                out, code = self._run_price_watch_once(cli, timeout, due["id"], group_ids)
            except Exception as exc:
                out, code = str(exc), -1
            if code == 0 and self._price_snapshot_fresh(started):
                self.write_log(f"price_watch: 预定 #{due['id']} 第 {attempt} 次检查成功")
                return
            self.write_log(f"price_watch: 预定 #{due['id']} 第 {attempt}/{retries} 次未刷新（exit={code}）：{out[-300:]}")
            if attempt < retries:
                time.sleep(retry_delay)
        self.write_log(f"price_watch: 预定 #{due['id']} 本轮多次未刷新，等下一轮")

    def _price_cfg(self):
        return self.config.get("price_watch") or {}

    def _price_cli_dir(self):
        return Path(str(self._price_cfg().get("cli") or "")).resolve().parent

    def _price_adb(self):
        emu = self._price_cfg().get("emulator") or {}
        if emu.get("adb"):
            return str(emu["adb"])
        bundled = self._price_cli_dir() / "tools" / "platform-tools" / "adb.exe"
        return str(bundled) if bundled.is_file() else "adb"

    def _price_device(self):
        emu = self._price_cfg().get("emulator") or {}
        if emu.get("serial"):
            return str(emu["serial"])
        try:
            import json
            cfg = json.loads((self._price_cli_dir() / "config.json").read_text(encoding="utf-8"))
            return str((cfg.get("device") or {}).get("serial") or "127.0.0.1:16416")
        except (OSError, ValueError):
            return "127.0.0.1:16416"

    def _price_package(self):
        emu = self._price_cfg().get("emulator") or {}
        if emu.get("app_package"):
            return str(emu["app_package"])
        try:
            import json
            cfg = json.loads((self._price_cli_dir() / "config.json").read_text(encoding="utf-8"))
            return str((cfg.get("device") or {}).get("app_package") or "com.jihuanshe")
        except (OSError, ValueError):
            return "com.jihuanshe"

    def _price_instance(self, serial):
        emu = self._price_cfg().get("emulator") or {}
        if emu.get("instance"):
            return str(emu["instance"])
        manager = emu.get("manager") or ""
        if not manager or not Path(manager).is_file():
            return "1"
        try:
            import json
            proc = subprocess.run([manager, "info", "-v", "all"], capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=30)
            raw = (proc.stdout or "").strip()
            data = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])
            port = str(serial).rsplit(":", 1)[-1]
            for index, info in data.items():
                if str(info.get("adb_port")) == port:
                    return str(index)
        except Exception:
            pass
        return "1"

    def _adb(self, args, timeout=20):
        import subprocess as _sp
        return _sp.run([self._price_adb()] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)

    def _ensure_price_emulator(self):
        """设备不在线就通过 MuMuManager 拉起对应实例；返回是否就绪。"""
        import subprocess as _sp
        serial = self._price_device()
        out = (self._adb(["devices"]).stdout or "")
        if serial in out:
            self._adb(["connect", serial]) if ":" in serial else None
            return True
        emu = self._price_cfg().get("emulator") or {}
        manager = str(emu.get("manager") or "")
        if manager and Path(manager).is_file():
            instance = self._price_instance(serial)
            try:
                _sp.Popen([manager, "control", "-v", instance, "launch"],
                          stdin=_sp.DEVNULL, stdout=_sp.DEVNULL, stderr=_sp.DEVNULL,
                          creationflags=getattr(_sp, "CREATE_NO_WINDOW", 0))
                self.write_log(f"price_watch: 已请求启动 MuMu 实例 {instance}")
            except OSError as exc:
                self.write_log(f"price_watch: 启动 MuMu 失败：{exc}")
        deadline = time.monotonic() + float(emu.get("wait_seconds", 90))
        while time.monotonic() < deadline:
            if ":" in serial:
                self._adb(["connect", serial], timeout=20)
            out = (self._adb(["devices"], timeout=20).stdout or "")
            if serial in out:
                return True
            time.sleep(3)
        return False

    def _start_price_app(self):
        serial, package = self._price_device(), self._price_package()
        try:
            self._adb(["-s", serial, "shell", "monkey", "-p", package, "-c",
                       "android.intent.category.LAUNCHER", "1"], timeout=30)
        except Exception as exc:
            self.write_log(f"price_watch: 打开集换社失败：{exc}")

    def _price_snapshot_fresh(self, since):
        from datetime import datetime
        from .price_reservations import DEFAULT_DB
        path = Path(self._price_cfg().get("db") or DEFAULT_DB)
        try:
            import sqlite3
            with closing(sqlite3.connect(path, timeout=5)) as conn:
                row = conn.execute("SELECT MAX(captured_at) FROM snapshots").fetchone()
            if not row or not row[0]:
                return False
            return datetime.fromisoformat(row[0]) >= since
        except Exception:
            return False

    def _price_cycle(self, cfg, cli, timeout, retries, retry_delay):
        if not self._ensure_price_emulator():
            self.write_log("price_watch: 模拟器/设备未就绪，本轮跳过，下一轮再试")
            return
        self._start_price_app()
        for attempt in range(1, retries + 1):
            started = datetime.now().astimezone().replace(microsecond=0)
            try:
                out, code = self._run_price_watch_once(cli, timeout)
            except Exception as exc:
                out, code = str(exc), -1
            if code == 0 and self._price_snapshot_fresh(started):
                self.write_log(f"price_watch: 第 {attempt} 次检查成功，价格已刷新")
                return
            self.write_log(f"price_watch: 第 {attempt}/{retries} 次未刷新（exit={code}）：{out[-300:]}")
            if attempt < retries:
                time.sleep(retry_delay)
        self.write_log("price_watch: 本轮多次未刷新，等待下一轮")

    def _run_price_watch_once(self, cli: str, timeout: float, reservation_id=None, reservation_ids=None):
        import os
        import subprocess as _sp
        # jhs_watch 的汇总里有 "¥"，管道下 Windows 默认 GBK 会 UnicodeEncodeError；
        # 强制子进程用 UTF-8 输出，父进程也按 UTF-8 读。
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
        proc = _sp.run(
            [sys.executable, cli, "once"] + (["--reservation-ids", ",".join(str(x) for x in reservation_ids)]
                                               if reservation_ids else
                                               (["--reservation-id", str(reservation_id)] if reservation_id else [])),
            cwd=str(Path(cli).resolve().parent),
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout, env=env,
        )
        out = ((proc.stdout or "") + (proc.stderr or "")).strip()
        self.write_log("price_watch: " + (out[-800:] if out else f"exit={proc.returncode}"))
        return out, proc.returncode

    async def run(self, roles=None) -> None:
        # 多进程共用同一个 SQLite：这里不是单写者；M3 才把 QQ 的写请求收敛到 collector。
        active = self.roles if roles is None else normalize_roles(roles)
        if "share" in active and not self.share_external():
            self.share_server.start()
            if self.tunnel is not None:
                self.tunnel.origin = self.share.local_base()
        for line in self.startup_lines():
            print(line, flush=True)
            self.write_log(line)
        if "share" in active and not self.share_external():
            self.write_log(f"分享服务监听 http://{self.share.bind_host}:{self.share.bind_port}/")
        elif "share" in active and self.share_external():
            self.write_log("分享服务由独立 share_service 提供（share.mode=process），watch 不再监听 8787。")
        if getattr(self, "_index_on_start", False) and "watch" in active:

            def _index_in_background():
                try:
                    self.index_collector_data()
                except Exception as exc:  # noqa: BLE001
                    self.write_log(f"后台索引旧录像失败：{exc!r}")

            threading.Thread(target=_index_in_background, name="index-collector", daemon=True).start()
        qq_cfg = self.config.get("qq") or {}
        token = str(qq_cfg.get("access_token") or "").strip()
        tasks = []
        # watch 存活状态：share.mode=process 后 8787 只代表分享进程，launcher/pycharm_link 改读这个文件。
        # 不单独起任务（否则 run() 的 gather 永远不结束）；启动写一次，之后跟着 on_capture_status 每 10 秒刷新。
        if "watch" in active:
            self.write_watch_status()
        # 只按角色裁剪；全开时任务创建顺序与原来完全一致。
        if "qq" in active:
            tasks.append(asyncio.create_task(self.notify_loop()))
        if "watch" in active:
            tasks.append(asyncio.create_task(self.cleanup_loop()))
            tasks.append(asyncio.create_task(self.naming_loop()))
        if "qq" in active:
            tasks.append(asyncio.create_task(self.guess_reveal_loop()))
            tasks.append(asyncio.create_task(self.napcat_watchdog()))
        if self._top100_enabled and "watch" in active:
            tasks.append(asyncio.create_task(self.top100_loop()))
        if "qq" in active:
            tasks.append(asyncio.create_task(self.price_watch_loop()))
        if "qq" in active:
            if token:
                def qq_status(message):
                    print(message, flush=True)
                    self.write_log(message)

                self.qq = OneBotClient(
                    str(qq_cfg.get("onebot_ws") or "ws://127.0.0.1:3001"), token,
                    self.on_qq_event, on_status=qq_status,
                    accept_group_messages=self.group_commands,
                    allow_unmentioned_commands=self.group_without_at,
                    group_extra_accept=self.accept_group_extra,
                    send_interval=float(qq_cfg.get('send_interval_seconds', 1)),
                    destination_interval=float(qq_cfg.get('destination_interval_seconds', 2)),
                    duplicate_reply_seconds=float(qq_cfg.get('duplicate_reply_seconds', 15)),
                    request_cooldown=float(qq_cfg.get('request_cooldown_seconds', .8)),
                    duplicate_command_seconds=float(qq_cfg.get('duplicate_command_seconds', 8)),
                    state_dir=self.data_dir,
                    expected_self_id=qq_cfg.get('expected_self_id'),
                    account_probe=lambda: webui_login_id(self.root),
                )
                tasks.append(asyncio.create_task(self.qq.run()))
            else:
                self.write_log("未填写 NapCat Token，跳过 QQ 连接。")
        if "watch" in active:
            names, rules = self.current_rules()
            tasks.append(
                asyncio.create_task(
                    serve(
                        self.watch_config(),
                        names,
                        rules,
                        rules_provider=self.current_rules,
                        on_saved=self.on_replay_saved,
                        on_session=self.store.record_session,
                        on_status=self.on_capture_status,
                    )
                )
            )
        try:
            if tasks:
                await asyncio.gather(*tasks)
            else:
                # 只开分享服务时没有后台任务，等窗口关闭或 Ctrl+C。
                await asyncio.Event().wait()
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            if "watch" in active:
                self.write_watch_status('stopped')
            self.share_server.stop()
            self.store.close()


def load_bot_config(path: Path) -> dict:
    import json

    raw = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(raw, dict):
        raise RuntimeError("配置文件必须是一个 JSON 对象")
    return {key: value for key, value in raw.items() if not str(key).startswith("_")}


