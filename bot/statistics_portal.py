"""同一HTTP服务上的本机私有统计入口，独立于QQ分享链接权限。"""
import gzip
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import threading
import time
from concurrent.futures import Future, wait
from contextlib import closing, ExitStack
from datetime import datetime
from http.cookies import SimpleCookie, CookieError
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import urlsplit,parse_qs,quote as url_quote
from .card_search import card_name

# 2026-11-17：库 2.3GB（约 60 万页），SQLite 默认 mmap_size=0、cache_size 仅 2MB，
# 每次录像/构筑查询都得真读盘（实测磁盘 busy 591%、web 单进程读 17.5MB/s）。
# mmap 走 page cache：内存紧张时内核可直接回收，不像 cache_size 那样计入进程 RSS 去挤 OOM 线。
READONLY_MMAP_BYTES = 134217728


def open_readonly(database, timeout=5.0):
    """只读连接统一入口：mode=ro + 128MB mmap。

    只读路径必须保持“不持有跨请求事务”，否则会钉住 WAL 读标记、让 checkpoint 推不动。
    这里不能加 PRAGMA query_only：statistics_recording_filters 要在连接上建 TEMP 表，
    query_only 会连临时库一起禁写，recordings 直接 503（2026-11-17 踩过）。
    """
    db = sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro', uri=True, timeout=timeout)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA mmap_size=%d' % READONLY_MMAP_BYTES)
    return db

COOKIE='qqstats_owner'
SESSION_SECONDS=5*3600
QUERY_WAIT_SECONDS=8.0
# 玩家构筑冷启动在请求线程里算，单次 1–5 秒；串行等待上限 30 秒。
QUERY_CACHE_MAX_BYTES = 8 * 1024 * 1024
CARD_SAMPLES_LIMIT = 200
CARD_METRICS_CACHE_SECONDS = 600.0
# card-report 单次计算可达数分钟；同一时间桶内的同条件结果必须留着复用。
CARD_REPORT_CACHE_SECONDS = 600.0
PRECOMPUTED_ROSTER_SECONDS = 900.0
# 组合编辑的派生统计（每组命中多少最新构筑）只用于编辑参考，十分钟粒度足够；
# 快照由后台单 worker 重算，页面读快照，不再每次请求全量重算。
COMBO_STATS_SECONDS = 600.0
# 卡组命名页的名单/最新构筑/未识别集合同样是十来秒的全量计算，同样改成十分钟一次的
# 后台快照：列表与详情读快照，只有筛选和排序留在请求里。
DECK_NAMING_STATS_SECONDS = 600.0
# 预计算默认视图的保鲜期。14 天窗口每天约 2200 局，8 小时增量约 2.4%，
# 对百分比报表可忽略；换来默认页全天命中，不再落到几分钟的实时计算。
PRECOMPUTED_CARD_REPORT_SECONDS = 28800.0
# 100/all 是页面默认范围，必须一起预计算，否则默认页绕过成品走全量计算。
CARD_REPORT_PRECOMPUTED_SCOPES = (('100', 'all'), ('100', '100'), ('200', '200'))
CARD_REPORT_PRECOMPUTED_PHASES = ('main_first', 'main_second', 'side_first', 'side_second')
PRECOMPUTED_MATRIX_SECONDS = 28800.0
MATRIX_PRECOMPUTED_SCOPES = (('200', '200'),)
# 当前成品不可用时只回退上一代完整成品，且限制在重建窗口内；
# 更老的成品不再返回，避免已删除/已到期录像在页面上停留过久。
PREVIOUS_ARTIFACT_SECONDS = 1800.0


def matrix_precomputed_scope(args):
    """卡组胜率页面默认参数（200/200、first=all、无行列、samples=0）才吃预计算。"""
    if args.get('row') or args.get('column'):
        return None
    if args.get('first', ['all'])[0] != 'all':
        return None
    if args.get('internal', ['0'])[0] != '0':
        return None
    if args.get('samples', ['0'])[0] not in ('0', ''):
        return None
    scope = (args.get('self_range', ['100'])[0], args.get('opponent_range', ['all'])[0])
    if scope not in MATRIX_PRECOMPUTED_SCOPES:
        return None
    return scope


def card_report_precomputed_scope(args):
    """匹配预计算的原有视图和页面默认的双方前 200、最少 10 小局视图。"""
    for key in ('code', 'exclude', 'combo', 'deck', 'opponent', 'series', 'opponent_series', 'start', 'end'):
        if args.get(key):
            return None
    if args.get('phase_none', ['0'])[0] == '1':
        return None
    scope = (args.get('self_range', ['100'])[0], args.get('opponent_range', ['all'])[0])
    if scope not in CARD_REPORT_PRECOMPUTED_SCOPES:
        return None
    min_games = args.get('min', ['0'])[0]
    if min_games != '0' and (scope != ('200', '200') or min_games != '10'):
        return None
    defaults = dict(metric='opening', threshold='1', sort='rate',
                    partition='auto', limit='500', seat='all', internal='0', deck_match='contains',
                    deck_no60='0', opponent_no60='0')
    for key, expected in defaults.items():
        value = args.get(key, [expected])[0]
        if value != expected:
            return None
    phases = args.get('phase', [])
    if len(phases) != len(CARD_REPORT_PRECOMPUTED_PHASES) or sorted(phases) != sorted(CARD_REPORT_PRECOMPUTED_PHASES):
        return None
    return scope



def _deck_filter_options(args, default='exact'):
    return dict(deck_contains=args.get('deck_match',[default])[0] != 'exact',
                deck_no60=args.get('deck_no60',['0'])[0] == '1',
                opponent_no60=args.get('opponent_no60',['0'])[0] == '1')


def _time_arg(args, name):
    """时间条件：带时区的 ISO 8601，返回 epoch 秒；开始含、结束不含。"""
    raw = [value for value in args.get(name, []) if value != '']
    if len(raw) > 1:
        raise ValueError('%s 时间条件重复。' % name)
    if not raw:
        return None
    try:
        value = datetime.fromisoformat(raw[0].strip())
    except ValueError:
        raise ValueError('时间格式应为带时区的 ISO 8601，例如 2026-10-28T00:00:00+08:00。')
    if value.tzinfo is None:
        raise ValueError('时间必须包含时区偏移，例如 +08:00。')
    return value.timestamp()


def _time_range(args):
    start = _time_arg(args, 'start')
    end = _time_arg(args, 'end')
    if start is not None and end is not None and start >= end:
        raise ValueError('开始时间必须早于结束时间。')
    return start, end


def _trim_heap():
    """Return freed arenas to the OS after a heavy build (glibc only)."""
    try:
        import ctypes
        ctypes.CDLL('libc.so.6').malloc_trim(0)
    except (OSError, AttributeError):
        pass
CACHED_API_PATHS=frozenset('/statistics/api/'+name for name in (
    'recordings','deck-naming/groups','card-table','cards-extra','card-combo',
    'card-report','card-metrics','roster','build','matrix','side-analysis','side-recent',
    'query-side-plan','player-search','query-card/usage','query-card/flow','query-card/winrate'))


def owner_secret(path, *, create=True):
    path=Path(path)
    if create:
        try:
            with path.open('x',encoding='ascii') as stream:stream.write(secrets.token_urlsafe(32))
        except FileExistsError:pass
    secret=path.read_text(encoding='ascii').strip()
    if len(secret)!=43 or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-' for c in secret):
        raise ValueError('statistics owner credential invalid')
    return secret


class StatisticsPortal:
    def __init__(self, database, replay_root, clock, secret, background=False):
        self.database=Path(database);self.replay_root=Path(replay_root);self.clock=clock;self.secret=secret
        self._query_cache={}
        self._query_cache_lock=threading.Lock()
        from .web_perf_metrics import ObservedQueryLock
        self._query_compute_lock=ObservedQueryLock()
        # 矩阵格展开（matrix-cell）单独一把闸：它和矩阵网格一样要跑全库 eligible_views，
        # 冷算可达百秒级；挂在全局计算锁上会把 matrix/roster/card-report 一起堵到 8 秒超时
        # 并成片返回 503（2026-11-17 14:42 那笔持锁 163 秒）。这里只限制“同时最多一个
        # matrix-cell”，不再和别的接口互相排队。
        self._cell_lock=ObservedQueryLock()
        # 玩家构筑（/statistics/api/build 与构筑页）单独一把闸：冷算 1–5 秒，
        # 不能排进 single worker（那边等 4 秒拿不到就回 query_busy，安卓端首次查人必 503）。
        self._build_lock=ObservedQueryLock()
        self._side_recent_lock=ObservedQueryLock()
        self._player_search_lock=ObservedQueryLock()
        self._search_pending = {}
        self._search_pending_lock = threading.Lock()
        self._report_lock=ObservedQueryLock()
        self._refresh=None
        if background:
            from .statistics_refresh import QueryRefresh
            self._refresh=QueryRefresh(database)
        self._small_world_catalog_lock=threading.Lock()
        from .player_history import PlayerHistory
        self.player_history=PlayerHistory()
        from .statistics_pt import InteractiveHistory
        self.interactive_history=InteractiveHistory()

    def _session(self,expires):
        value=str(expires)
        return value+'.'+hmac.new(self.secret.encode(),value.encode(),hashlib.sha256).hexdigest()

    def _authenticated(self,cookie):
        try:
            cookies=SimpleCookie();cookies.load(cookie or '')
            value=cookies[COOKIE].value;expires=int(value.split('.',1)[0]);now=int(self.clock())
            return now<expires<=now+SESSION_SECONDS and hmac.compare_digest(value,self._session(expires))
        except (KeyError,ValueError,CookieError):return False

    def route(self,path,headers,client):
        api_path=urlsplit(path).path
        if api_path.startswith('/statistics/api/query-evidence/'):
            return self._route(path,headers,client)
        if api_path == '/statistics/api/query-card/winrate' and 'precomputed_only' in parse_qs(
                urlsplit(path).query, keep_blank_values=True):
            # The authenticated inner route parses the flag and owns any normal compute gate.
            return self._route(path,headers,client)
        # Cached queries own their gate: cache hits must never queue behind a cold query.
        candidate_groups=api_path=='/statistics/api/groups'
        # 组合编辑（组列表/单组详情）改读后台快照，本身已是亚秒级：不再争全局计算锁，
        # 否则会被 roster/card-report 的长计算堵到 8 秒超时（query_busy 的直接来源）。
        combo_path=api_path.startswith('/statistics/api/deck-naming/groups')
        if api_path.startswith('/statistics/api/') and not candidate_groups and not combo_path and api_path not in CACHED_API_PATHS and api_path not in (
                '/statistics/api/devices','/statistics/api/card-search','/statistics/api/card-info',
                '/statistics/api/small-world-cards','/statistics/api/card-options','/statistics/api/sample',
                '/statistics/api/matrix-cell'):
            from .web_perf_metrics import acquire_query_lock
            if not acquire_query_lock(self._query_compute_lock,timeout=QUERY_WAIT_SECONDS,task=api_path):
                return self._query_busy_reply()
            try:
                return self._route(path,headers,client)
            finally:
                self._query_compute_lock.release()
        return self._route(path,headers,client)

    def _route(self,path,headers,client):
        try:host=urlsplit('//'+headers.get('Host','')).hostname
        except ValueError:return self._reply(403,'本机入口地址无效。')
        try:local=ip_address(client).is_loopback
        except ValueError:local=False
        # 隧道转发也来自本机，但Host及转发头不属于本机入口。
        if not local or host not in ('127.0.0.1','localhost','::1') or any(headers.get(k) for k in ('Forwarded','X-Forwarded-For','X-Forwarded-Host')):
            return self._reply(403,'仅允许从本机入口访问。')
        parsed=urlsplit(path);parts=parsed.path.strip('/').split('/')
        if len(parts)==3 and parts[:2]==['statistics','access']:
            if not hmac.compare_digest(parts[2],self.secret):return self._reply(403,'入口凭据无效。')
            value=self._session(int(self.clock())+SESSION_SECONDS)
            # 只允许跳到固定的本机后台页，避免成为开放重定向。
            requested=parse_qs(parsed.query).get('next',[''])[0]
            target=requested if requested in ('/statistics/deck-naming','/statistics/devices') else '/statistics'
            return self._reply(303,'',extra={'Location':target,'Set-Cookie':f'{COOKIE}={value}; Path=/statistics; HttpOnly; SameSite=Strict; Max-Age={SESSION_SECONDS}'})
        if not self._authenticated(headers.get('Cookie')):return self._reply(403,'请使用本机“打开统计页面”入口。')
        if parsed.path.startswith('/statistics/api/query-'):
            # Public statistics proxies only forward Host/Cookie, never this header.
            if headers.get('X-Query-Internal') != '1':
                return self._reply(403, 'Internal query adapter only.')
            return self._query_extension_reply(parsed)
        if parts==['statistics','small-world']:
            return self._reply(200,Path(__file__).with_name('statistics_small_world.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if len(parts)==3 and parts[:2]==['statistics','assets'] and parts[2] in ('statistics_small_world.js','small_world_engine.js','statistics_small_world.css'):
            mime='text/css; charset=utf-8' if parts[2].endswith('.css') else 'text/javascript; charset=utf-8'
            return self._reply(200,Path(__file__).with_name(parts[2]).read_text(encoding='utf8'),mime,{'Cache-Control':'private, max-age=3600'})
        if parts==['statistics','api','small-world-cards']:
            from .small_world import read_cards
            from .statistics_local_cards import library_root
            if not self._small_world_catalog_lock.acquire(blocking=False):
                return self._reply(429,'卡库正在读取，请稍后重试。',extra={'Retry-After':'2'})
            try:
                root=library_root(self.database.parent) or self.database.parent.parent/'ygopro'
                cards=read_cards(root)
                payload={'cards':[[c.code,c.name,c.kind,*c.properties] for c in cards.values()]}
                return self._reply(200,json.dumps(payload,ensure_ascii=False,separators=(',',':')),'application/json; charset=utf-8')
            except (OSError,sqlite3.Error,ValueError):
                return self._reply(503,'小世界卡库暂不可用，请稍后重试。')
            finally:
                self._small_world_catalog_lock.release()
        if len(parts)==3 and parts[:2]==['statistics','assets'] and parts[2] in ('statistics_autocomplete.js','statistics_theme.css','statistics_ui.css','statistics_card_metrics.js','statistics_cards_report.js','statistics_cards_report.css','statistics_cards_report_combo.css','statistics_build.js','statistics_pt.js','statistics_filter_controls.js','statistics_nav.css','statistics_nav.js','statistics_busy.js','statistics_refresh.js'):
            mime='text/css; charset=utf-8' if parts[2].endswith('.css') else 'text/javascript; charset=utf-8'
            return self._reply(200,Path(__file__).with_name(parts[2]).read_text(encoding='utf8'),mime,{'Cache-Control':'private, max-age=3600'})
        if parts==['statistics','devices']:
            return self._reply(200,Path(__file__).with_name('statistics_devices.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','api','devices']:
            dashboard=getattr(self,'device_dashboard',None)
            if dashboard is None:return self._reply(503,'设备看板尚未配置。')
            from .web_perf_metrics import measure
            args=parse_qs(parsed.query)
            if 'before_id' in args:
                try:result=dashboard.recording_history(int(args['before_id'][0]))
                except (ValueError,TypeError):return self._reply(400,'录像游标无效。')
                except (OSError,sqlite3.Error):return self._reply(503,'录像读取失败，请重试。')
            else:
                result=dashboard.snapshot()
            with measure('devices_serialization_ms'):
                return self._reply(200,json.dumps(result,ensure_ascii=False),'application/json; charset=utf-8')
        if parts==['statistics']:
            return self._reply(200,Path(__file__).with_name('statistics_portal.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','build']:
            return self._reply(200,Path(__file__).with_name('statistics_build.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','decks']:
            # 卡组统计页已下线：旧链接（含 QQ“统计 卡组”）回到玩家排名。
            return self._reply(302,'',extra={'Location':'/statistics'})
        if parts==['statistics','recordings']:
            return self._reply(200,Path(__file__).with_name('statistics_recordings.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','api','recordings']:
            from .statistics_recording_filters import query as recordings
            args=parse_qs(parsed.query)
            if any(len(v)>2000 for v in args.values()):return self._reply(400,'筛选项过多。')
            def run(db):
                return recordings(db,self.replay_root,float(self.clock()),args)
            try:
                return self._cached_query_reply(('recordings',parsed.query),run,ttl=30.0)
            except ValueError as exc:
                return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
        if parts==['statistics','recording-zip']:
            from .statistics_recording_archive import archive
            from urllib.parse import quote
            args=parse_qs(parsed.query);player=args.get('player',[''])[0];digest=args.get('digest',[None])[0];match=args.get('match',[None])[0];scope=args.get('scope',['build'])[0]
            if not player or len(player)>128 or scope not in ('build','player')or(match is not None and(len(match)!=16 or any(c not in '0123456789abcdef'for c in match))):return self._reply(400,'打包条件无效。')
            try:
                with closing(open_readonly(self.database, timeout=5))as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN')
                    body,filename,count=archive(db,self.replay_root,float(self.clock()),player,digest,scope,match,clock=self.clock)
                status,kind,_,headers=self._reply(200,'','application/zip',{'Content-Disposition':"attachment; filename=replays.zip; filename*=UTF-8''"+quote(filename),'X-Replay-Count':str(count),'Cache-Control':'no-store'})
                return status,kind,body,headers
            except(ValueError,sqlite3.Error,OSError):return self._reply(409,'有效录像范围已变化、为空或过大，请刷新并缩小范围后重试。')
        if parts==['statistics','recordings-zip']:
            # 录像页"按当前全部筛选条件打包下载"：和 api/recordings 同一套条件与口径。
            from .statistics_recording_archive_filters import filtered_archive
            from urllib.parse import quote
            args=parse_qs(parsed.query)
            if any(len(v)>2000 for v in args.values()):return self._reply(400,'筛选项过多。')
            try:
                with closing(open_readonly(self.database, timeout=5))as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN')
                    body,filename,files,views=filtered_archive(db,self.replay_root,float(self.clock()),args,clock=self.clock)
                status,kind,_,headers=self._reply(200,'','application/zip',{'Content-Disposition':"attachment; filename=replays.zip; filename*=UTF-8''"+quote(filename),'X-Replay-Count':str(files),'X-View-Count':str(views),'Cache-Control':'no-store'})
                return status,kind,body,headers
            except ValueError as exc:
                message={'empty_scope':'当前筛选没有可打包的录像，请调整条件后重试。',
                         'scope_too_large':'筛选范围过大（超过 5000 个玩家小局视角），请缩小条件后重试。',
                         'archive_too_many_files':'命中的录像文件过多（超过 2000 个），请缩小条件后重试。',
                         'archive_too_large':'打包内容超过 256MB，请缩小范围后重试。',
                         'source_expired_during_archive':'有录像在打包过程中到期，请刷新后重试。',
                         'source_excluded':'有录像已被排除，请刷新后重试。',
                         'source_missing':'有原始录像文件缺失，请刷新后重试。',
                         'source_changed':'有原始录像字节已变化，请刷新后重试。'}.get(str(exc),'打包条件无效，请刷新后重试。')
                return self._reply(409,message)
            except(sqlite3.Error,OSError):return self._reply(409,'有效录像范围已变化、为空或过大，请刷新并缩小范围后重试。')
        if parts==['statistics','deck-naming']:
            return self._reply(200,Path(__file__).with_name('statistics_deck_naming.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','api','deck-naming','groups']:
            from .series_naming_admin import list_groups
            args=parse_qs(parsed.query)
            query=args.get('q',[''])[0]
            try:
                limit=int(args.get('limit',['50'])[0]);offset=int(args.get('offset',['0'])[0])
            except ValueError:return self._reply(400,'分页参数无效。')
            if len(query)>60:return self._reply(400,'搜索词过长。')
            snapshot,meta=self._combo_snapshot()
            if snapshot is None:return meta
            try:
                result=list_groups(None,self.database.parent,float(self.clock()),query,limit,offset,stats=snapshot)
            except (sqlite3.Error,OSError):return self._reply(503,'组合数据暂时不可用，请稍后刷新。')
            result['stats_generated_at']=snapshot.get('generated_at')
            result['stats_state']=meta.get('state')
            if not result['stats_generated_at']:
                for row in result['rows']:row['used_builds']=None
            return self._reply(200,json.dumps(result,ensure_ascii=False),'application/json; charset=utf-8',
                               meta.get('headers'))
        if len(parts)==5 and parts[:4]==['statistics','api','deck-naming','groups']:
            from .series_naming_admin import group_detail
            from urllib.parse import unquote
            snapshot,meta=self._combo_snapshot()
            if snapshot is None:return meta
            try:
                result=group_detail(None,self.database.parent,float(self.clock()),unquote(parts[4]),stats=snapshot)
            except LookupError:return self._reply(404,'找不到这个命名组。')
            except (sqlite3.Error,OSError):return self._reply(503,'组合数据暂时不可用，请稍后刷新。')
            except ValueError as exc:return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
            result['stats_state']=meta.get('state')
            result['stats_generated_at']=snapshot.get('generated_at')
            if not result['stats_generated_at']:
                result['used_builds']=None
                result['builds_total']=None
            return self._reply(200,json.dumps(result,ensure_ascii=False),'application/json; charset=utf-8',
                               meta.get('headers'))
        if parts==['statistics','api','deck-naming']:
            from .statistics_deck_naming import detail,list_rows
            args=parse_qs(parsed.query);player=args.get('player',[''])[0]
            scope=args.get('scope',['100'])[0];query=args.get('q',[''])[0];deck_query=args.get('deck',[''])[0]
            # 名单与最新构筑来自后台快照：请求里只做筛选、排序与单人的卡表读取，
            # 不再抢全局计算锁，也不会因为别处正在算而返回 query_busy。
            snapshot,meta=self._deck_naming_snapshot()
            if snapshot is None:return meta
            now=float(self.clock())
            try:
                if player:
                    with closing(open_readonly(self.database, timeout=5)) as db:
                        db.row_factory=sqlite3.Row;db.execute('BEGIN')
                        result=detail(db,self.database.parent,now,player,self.replay_root,stats=snapshot)
                else:
                    result=list_rows(None,now,scope,query,self.replay_root,deck_query=deck_query,stats=snapshot,
                                     deck_no60=args.get('deck_no60',['0'])[0]=='1')
            except LookupError:return self._reply(404,'没有找到这个玩家的有效构筑或名单记录。')
            except ValueError as exc:return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
            except (sqlite3.Error,OSError):return self._reply(503,'统计暂时不可用，请稍后刷新。')
            result['stats_state']=meta.get('state')
            result['stats_generated_at']=snapshot.get('generated_at')
            return self._reply(200,json.dumps(result,ensure_ascii=False),'application/json; charset=utf-8',
                               meta.get('headers'))
        if parts==['statistics','api','pt-history']:
            player=parse_qs(parsed.query).get('player',[''])[0]
            if not player.strip() or len(player)>100:return self._reply(400,'玩家名无效。')
            return self._reply(200,json.dumps(self.interactive_history.query(player),ensure_ascii=False),'application/json; charset=utf-8')
        if parts in (['statistics','api','player-history'],['statistics','pt-chart']):
            player=parse_qs(parsed.query).get('player',[''])[0]
            if not player.strip() or len(player)>100:return self._reply(400,'玩家名无效。')
            reply=self.player_history.handle(player)
            image=getattr(reply,'image_url','')
            if parts[1]=='api':
                return self._reply(200,json.dumps(dict(text=str(reply),has_chart=image.startswith('base64://')),ensure_ascii=False),'application/json; charset=utf-8')
            if not image.startswith('base64://'):return self._reply(404,str(reply))
            import base64
            blob=base64.b64decode(image[9:],validate=True)
            status,kind,_,headers=self._reply(200,'','image/png')
            return status,kind,blob,headers
        if parts==['statistics','api','card-info']:
            from .statistics_local_cards import card_details
            value=parse_qs(parsed.query).get('code',[''])[0]
            if not value.isdigit() or len(value)>10 or not 0<int(value)<=4294967295:return self._reply(400,'卡号无效。')
            return self._reply(200,json.dumps(card_details(self.database.parent,int(value)),ensure_ascii=False),'application/json; charset=utf-8')
        if len(parts)==3 and parts[:2]==['statistics','card-thumb']:
            from .statistics_local_cards import web_thumb, THUMB_REMOTE
            value=parts[2]
            if not value.isdigit() or len(value)>10 or not 0<int(value)<=4294967295:
                return self._reply(400,'卡号无效。')
            image=web_thumb(self.database.parent,int(value))
            if image is None:
                if int(value)>=100_000_000:
                    from .card_image_cache import full_url
                    target=full_url(self.database.parent,int(value))
                else:
                    target=THUMB_REMOTE % int(value)
                return self._reply(302,'',extra={'Location':target})
            mime={'.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png'}[image.suffix]
            status,kind,_,extra=self._reply(200,'',mime,{'Cache-Control':'private, max-age=86400'})
            return status,kind,image.read_bytes(),extra
        if parts==['statistics','api','deck-pie.png']:
            # 网站自己生成并缓存饼图 PNG；QQ「前百饼图」直接复用这张图。
            # Request path prefers the background-refreshed artifact;
            # only a missing/expired file falls back to rendering here.
            from .statistics_pie_image import render_from_roster, serve_latest
            blob=serve_latest(self.database)
            try:
                if blob is None:
                    reply=self._roster_reply()
                    blob=render_from_roster(self.database, json.loads(reply[2]))
            except ValueError:
                return self._reply(503,'暂无卡组档案。')
            except Exception:
                return self._reply(500,'饼图暂时无法生成，请稍后重试。')
            status,kind,_,extra=self._reply(200,'','image/png',{'Cache-Control':'private, max-age=60'})
            return status,kind,blob,extra
        if len(parts)==3 and parts[:2]==['statistics','card-image']:
            from .statistics_local_cards import picture
            if not parts[2].isdigit() or len(parts[2])>10:return self._reply(400,'卡号无效。')
            code=int(parts[2])
            if not 0<code<=4294967295:return self._reply(404,'卡号无效。')
            image=picture(self.database.parent,code)
            if image is None:
                # 缺本地图时不在请求里代下，直接 302 到正确图源（≥1e8 只在 super-pre）；
                # 后台仍会缓存到本地，之后同一卡号走 200 本地文件。
                from .card_image_cache import full_url
                return self._reply(302,'',extra={'Location':full_url(self.database.parent,code)})
            file,mime=image
            status,kind,_,extra=self._reply(200,'',mime,{'Cache-Control':'public, max-age=86400'})
            return status,kind,file.read_bytes(),extra
        if parts in (['statistics','api','build-detail'],['statistics','build-ydk']):
            from .statistics_build_detail import query as build_detail,ydk,ydk_filename
            args=parse_qs(parsed.query);player=args.get('player',[''])[0];digest=args.get('digest',[None])[0];scope=args.get('scope',['build'])[0]
            if digest is not None and (len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest)):return self._reply(400,'来源编号无效。')
            if not player or len(player)>128 or scope not in ('build','player'):return self._reply(400,'玩家或范围无效。')
            def run(db):
                result=build_detail(db,self.replay_root,float(self.clock()),player,digest,scope)
                if result:
                    from .statistics_card_names import index
                    names=index(self.database.parent)
                    for card in result['cards']+result['inferred_side']['cards']:
                        info=names.get(str(card['code']));card['name']=card_name(info) if info else '卡名暂缺'
                    for match in result['matches']:
                        for card in match['changes']['added']+match['changes']['removed']:
                            info=names.get(str(card['code']));card['name']=card_name(info) if info else '卡名暂缺'
                return result
            if parts[1]=='api':return self._query_reply(run)
            try:
                with closing(open_readonly(self.database, timeout=3)) as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN');result=run(db)
                    if result is None:return self._reply(404,'构筑来源当前不可用。')
                    inferred=args.get('inferred',['0'])[0]=='1'
                    try:
                        body=ydk(result,inferred)
                    except ValueError:
                        if not inferred:raise
                        # 推测 Side 冲突时不再挡下载：回落到直接记录的 Side。
                        inferred=False;body=ydk(result,False)
                    name,fallback=ydk_filename(result,inferred)
                    header = f'attachment; filename="{fallback}"; filename*=UTF-8\'\'{url_quote(name)}'
                    return self._reply(200,body,'text/plain; charset=utf-8',{'Content-Disposition':header})
            except ValueError:return self._reply(409,'构筑导出失败。')
            except (sqlite3.Error,OSError):return self._reply(503,'构筑暂不可用。')
        if parts==['statistics','api','player-investment']:
            from .statistics_investment import query as player_investment
            args=parse_qs(parsed.query)
            try:
                code=int(args.get('code',['0'])[0]);basis=args.get('basis',['observed'])[0]
                values=[[json.loads(v) for v in args.get(k,[])] for k in ('deck','series')]
                if not 0<code<=4294967295 or basis not in ('observed','initial') or any(len(v)>100 or any(x is not None and (not isinstance(x,str) or len(x)>128) for x in v) for v in values):raise ValueError()
            except (ValueError,TypeError):return self._reply(400,'卡号或筛选条件无效。')
            return self._query_reply(lambda db:player_investment(db,self.replay_root,code,float(self.clock()),*(tuple(v) for v in values),basis=basis))
        if parts==['statistics','investment']:
            return self._reply(200,Path(__file__).with_name('statistics_investment.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','groups']:
            return self._reply(200,Path(__file__).with_name('statistics_groups.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','card-table']:
            # 2026-10-31 合并：卡片对比升级为唯一的卡片统计页，旧入口 303 过去（书签/旧链接继续可用）。
            return self._reply(303,'',extra={'Location':'/statistics/cards-report'})
        if parts==['statistics','api','card-table']:
            from .statistics_card_overview import query as overview
            args=parse_qs(parsed.query,keep_blank_values=True)
            basis=args.get('basis',['observed'])[0]
            if basis not in ('observed','initial'):return self._reply(400,'选源无效。')
            try:
                from .statistics_rank_scope import parse_ranges,scoped_query
                ranges=parse_ranges(args)
                decks=tuple(json.loads(v) for v in args.get('deck',[]))
                if len(decks)>100 or any(v is not None and (not isinstance(v,str) or not v.strip() or len(v)>128) for v in decks):raise ValueError()
            except (ValueError,TypeError):
                return self._reply(400,json.dumps({'error':'卡组条件无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            return self._cached_query_reply(('card-table',parsed.query),lambda db:scoped_query(ranges,lambda:overview(db,self.replay_root,float(self.clock()),basis,decks,
                        deck_contains=args.get('deck_match',['exact'])[0]=='contains',
                        deck_no60=args.get('deck_no60',['0'])[0]=='1')))
        if parts==['statistics','api','card-options']:
            from .statistics_card_overview import choices
            return self._cached_query_reply(('card-options',),lambda db:choices(db,self.replay_root,float(self.clock())))
        if parts==['statistics','cards-report']:
            return self._reply(200,Path(__file__).with_name('statistics_cards_report.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','cards-extra']:
            return self._reply(200,Path(__file__).with_name('statistics_cards_extra.html').read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','api','cards-extra']:
            from .statistics_extra_report import query as extra_report, present as present_extra
            from .statistics_rank_scope import parse_ranges,scoped_query
            from .statistics_card_report import Filters
            args=parse_qs(parsed.query)
            try:
                ranges=parse_ranges(args)
                seat=args.get('seat',['all'])[0]
                if seat not in ('all','first','second'):raise ValueError()
                internal=args.get('internal',['0'])[0]=='1'
                phases=args.get('phase',[])
                phase_none=args.get('phase_none',['0'])[0]=='1'
                sort=args.get('sort',['carry'])[0]
                if sort not in ('carry','players','appearance','win','code'):raise ValueError()
                decks=tuple(json.loads(v) for v in args.get('deck',[]))
                opponents=tuple(json.loads(v) for v in args.get('opponent',[]))
                if any(len(v)>100 or any(s is not None and (not isinstance(s,str) or not s.strip() or len(s)>128) for s in v)
                       for v in (decks,opponents)):
                    raise ValueError()
            except (ValueError,TypeError):
                return self._reply(400,json.dumps({'error':'额外卡筛选条件无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            filters=Filters(decks,opponents,(),(),None if seat=='all' else seat=='first',internal,**_deck_filter_options(args, 'contains'))
            try:
                from urllib.parse import urlencode
                base_args=dict(args,sort=['carry'],limit=['all'])
                source=self._cached_query_reply(('cards-extra',urlencode(sorted(base_args.items()),doseq=True)),
                    lambda db:scoped_query(ranges,lambda:extra_report(db,self.replay_root,float(self.clock()),
                        filters=filters,phases=phases,phase_none=phase_none,sort='carry',limit=None)))
                def derive(reply):
                    return self._reply(200,json.dumps(present_extra(json.loads(reply[2]),sort),ensure_ascii=False),
                                       'application/json; charset=utf-8',reply[3])
                if self._refresh is not None:
                    return self._refresh.derive(('cards-extra',urlencode(sorted(args.items()),doseq=True)),source,derive)
                return derive(source) if source[0]==200 else source
            except ValueError as exc:
                return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
        if parts==['statistics','api','card-combo']:
            from .statistics_card_report import Filters
            from .statistics_combo_report import query as combo_report
            args=parse_qs(parsed.query,keep_blank_values=True)
            try:
                from .statistics_rank_scope import parse_ranges,scoped_query
                ranges=parse_ranges(args)
                values=[[json.loads(v) for v in args.get(k,[])] for k in ('deck','opponent','series','opponent_series')]
                if any(len(v)>100 or any(s is not None and (not isinstance(s,str) or not s.strip() or len(s)>128) for s in v) for v in values):
                    raise ValueError()
                seat=args.get('seat',['all'])[0]
                if seat not in ('all','first','second'):raise ValueError()
                combo=args.get('combo',[])
            except (ValueError,TypeError):
                return self._reply(400,json.dumps({'error':'组合筛选条件无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            filters=Filters(*(tuple(v) for v in values),None if seat=='all' else seat=='first',args.get('internal',['0'])[0]=='1',**_deck_filter_options(args, 'contains'))
            try:
                return self._cached_query_reply(('card-combo',parsed.query),lambda db:scoped_query(ranges,lambda:combo_report(
                    db,self.replay_root,float(self.clock()),combo,filters=filters,
                    phases=args.get('phase',[]),phase_none=args.get('phase_none',['0'])[0]=='1')))
            except ValueError as exc:
                return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
        if parts==['statistics','api','card-report']:
            from .card_statistics import Filters
            from .statistics_card_report import query as card_report, present, parse_sort, parse_limit, parse_min_games, threshold_value
            args=parse_qs(parsed.query,keep_blank_values=True)
            try:
                from .statistics_rank_scope import parse_ranges,scoped_query
                ranges=parse_ranges(args)
                codes=args.get('code',[])
                values=[[json.loads(v) for v in args.get(k,[])] for k in ('deck','opponent','series','opponent_series')]
                if any(len(v)>100 or any(s is not None and (not isinstance(s,str) or not s.strip() or len(s)>128) for s in v) for v in values):raise ValueError()
                seat=args.get('seat',['all'])[0]
                if seat not in ('all','first','second'):raise ValueError()
                start,end=_time_range(args)
            except (ValueError,TypeError):
                return self._reply(400,json.dumps({'error':'筛选条件无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            try:
                threshold=threshold_value(args.get('threshold',['1'])[0])
                minimum=parse_min_games(args.get('min',['0'])[0])
                sort=parse_sort(args.get('sort',['people'])[0])
                limit=parse_limit(args.get('limit',['500'])[0])
            except ValueError as exc:
                return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
            if codes and ranges == ('200','200'):
                from .statistics_card_report import parse_codes
                try:
                    wanted=parse_codes(codes)
                except ValueError:
                    wanted=()
                if wanted:
                    probe=dict(args,code=[],threshold=['1'],min=['10'],sort=['rate'],limit=['500'])
                    source=self._precomputed_card_report(probe, wanted=wanted)
                    if source is not None:
                        def subset(reply):
                            data=present(json.loads(reply[2]),threshold,minimum,sort,limit,wanted)
                            return self._reply(200,json.dumps(data,ensure_ascii=False),
                                               'application/json; charset=utf-8',reply[3])
                        if self._refresh is None:
                            return subset(source)
                        from urllib.parse import urlencode
                        key=('card-report',urlencode(sorted(args.items()),doseq=True))
                        return self._refresh.derive(key,source,subset)
            precomputed=self._precomputed_card_report(args)
            if precomputed is not None:
                return precomputed
            view_args=dict(args,sort=['rate'],limit=['500'])
            precomputed=self._precomputed_card_report(view_args)
            if precomputed is not None and not json.loads(precomputed[2]).get('truncated',True):
                # This source has the same thresholds; changing only order or
                # display limit cannot resurrect rows absent from it.
                def from_precomputed(reply):
                    payload=present(json.loads(reply[2]),threshold,minimum,sort,limit,codes)
                    return self._reply(200,json.dumps(payload,ensure_ascii=False),
                                       'application/json; charset=utf-8',reply[3])
                if self._refresh is not None:
                    from urllib.parse import urlencode
                    key=('card-report',urlencode(sorted(args.items()),doseq=True))
                    return self._refresh.derive(key,precomputed,from_precomputed)
                return from_precomputed(precomputed)
            from urllib.parse import urlencode
            base_args=dict(args,threshold=['0'],min=['0'],sort=['people'],limit=['all'])
            base_key=('card-report',urlencode(sorted(base_args.items()),doseq=True))
            filters=Filters(*(tuple(v) for v in values),None if seat=='all' else seat=='first',args.get('internal',['0'])[0]=='1',
                            start_at=start,end_at=end,**_deck_filter_options(args, 'contains'))
            def run(db):
                def compute():
                    basis=None
                    if start is not None and end is not None and ranges == ('200','200'):
                        try:
                            from .statistics_daily_views import load_range
                            from .card_series import reference
                            basis=load_range(self.database.parent,db,float(self.clock()),start,end,reference(db))
                        except (OSError,ValueError,TypeError,KeyError):
                            basis=None
                    return card_report(
                        db,self.replay_root,float(self.clock()),codes=codes,filters=filters,
                        metric=args.get('metric',['drawn'])[0],threshold='0',
                        min_games=0,sort='people',
                        partition=args.get('partition',['auto'])[0],limit=None,
                        exclude=args.get('exclude',[]),phases=args.get('phase',[]),phase_none=args.get('phase_none',['0'])[0]=='1',
                        combos=args.get('combo',[]),basis=basis)
                return scoped_query(ranges,compute)
            try:
                source=self._cached_query_reply(base_key,run,ttl=CARD_REPORT_CACHE_SECONDS)
                def derive(reply):
                    payload=present(json.loads(reply[2]),threshold,minimum,sort,limit,codes)
                    return self._reply(200,json.dumps(payload,ensure_ascii=False),
                                       'application/json; charset=utf-8',reply[3])
                key=('card-report',urlencode(sorted(args.items()),doseq=True))
                if self._refresh is not None:
                    return self._refresh.derive(key,source,derive)
                return derive(source) if source[0]==200 else source
            except ValueError as exc:
                return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
        if parts in (['statistics','cards'],['statistics','matrix']):
            name='statistics_card_metrics.html' if parts[-1]=='cards' else 'statistics_matrix.html'
            return self._reply(200,Path(__file__).with_name(name).read_text(encoding='utf8'),'text/html; charset=utf-8')
        if parts==['statistics','assets','statistics_samples.js']:
            return self._reply(200,Path(__file__).with_name('statistics_samples.js').read_text(encoding='utf8'),'text/javascript; charset=utf-8',{'Cache-Control':'private, max-age=3600'})
        if parts==['statistics','api','card-metrics']:
            from .card_statistics import query as card_query,Filters
            args=parse_qs(parsed.query)
            try:
                from .statistics_rank_scope import parse_ranges,scoped_query
                ranges=parse_ranges(args)
                code=int(args.get('code',['0'])[0]);partition=args.get('partition',['main'])[0]
                if not 0<code<=4294967295 or partition not in ('main','side','extra'):raise ValueError()
                order=args.get('first',['all'])[0]
                if order not in ('all','first','second'):raise ValueError()
                want_matchups=args.get('matchups',['0'])[0]
                if want_matchups not in ('0','1'):raise ValueError()
                investment_basis=args.get('basis',['observed'])[0]
                if investment_basis not in ('observed','initial'):raise ValueError()
                values=[[json.loads(v) for v in args.get(k,[])] for k in ('deck','opponent','series','opponent_series')]
                if any(len(v)>100 or any(s is not None and (not isinstance(s,str) or len(s)>128) for s in v) for v in values):raise ValueError()
                start,end=_time_range(args)
            except ValueError:return self._reply(400,'卡号或筛选条件无效。')
            filters=Filters(*(tuple(v) for v in values),None if order=='all' else order=='first',args.get('internal',['0'])[0]=='1',
                            start_at=start,end_at=end,**_deck_filter_options(args))
            full_request=(args.get('full',['0'])[0]=='1'
                          or 'Python-urllib' not in (headers.get('User-Agent') or ''))
            def run(db):
                from .statistics_investment import query as player_investment
                snapshot_now=float(self.clock())
                result=card_query(db,self.replay_root,code,partition,snapshot_now,filters,
                                  matchups_enabled=want_matchups=='1')
                if full_request:
                    result['investment']=player_investment(db,self.replay_root,code,snapshot_now,filters.deck_types,filters.series,basis=investment_basis,
                        deck_contains=filters.deck_contains, deck_no60=filters.deck_no60)
                digests=sorted({s['digest'] for s in result['samples']})
                times={}
                for start in range(0,len(digests),400):
                    chunk=digests[start:start+400]
                    marks=','.join('?' for _ in chunk)
                    times.update({r['digest']:r['recorded_at'] for r in db.execute(
                    f'SELECT digest,recorded_at FROM stat_games WHERE digest IN ({marks})',chunk)})
                for row in result['samples']:row['recorded_at']=times[row['digest']]
                result.setdefault('generated_at',snapshot_now);result['samples'].sort(key=lambda s:s['recorded_at'],reverse=True)
                if args.get('full',['0'])[0]!='1' and len(result['samples'])>CARD_SAMPLES_LIMIT:
                    result['samples']=result['samples'][:CARD_SAMPLES_LIMIT]
                    result['samples_truncated']=True
                return result
            return self._cached_query_reply(('card-metrics',parsed.query,full_request),
                lambda db:scoped_query(ranges,lambda:run(db)),ttl=CARD_METRICS_CACHE_SECONDS)
        if parts==['statistics','api','matrix']:
            from .statistics_matrix import query as matrix, filter_result
            from .statistics_rank_scope import parse_ranges,scoped_query
            from urllib.parse import urlencode
            args=parse_qs(parsed.query)
            try:
                row=[json.loads(v) for v in args.get('row',[])];column=[json.loads(v) for v in args.get('column',[])]
                if len(row)>100 or len(column)>100 or any(v is not None and (not isinstance(v,str) or len(v)>128) for v in row+column):raise ValueError()
                order=args.get('first',['all'])[0]
                if order not in ('all','first','second'):raise ValueError()
                ranges=parse_ranges(args)
                start,end=_time_range(args)
            except (ValueError,TypeError):return self._reply(400,'矩阵筛选条件无效。')
            from .web_perf_metrics import _current
            metrics = _current.get()
            if metrics is not None:
                metrics['matrix_query'] = {k: args[k] for k in (
                    'self_range', 'opponent_range', 'internal', 'first', 'samples',
                    'row', 'column', 'start', 'end') if k in args}
            precomputed=self._precomputed_matrix(args,start,end)
            if precomputed is not None:
                return precomputed
            # Every selector used to rescan the same eligible population. Keep
            # one ordinary matrix result with samples per scope/date range in
            # the existing queue/cache, then derive all selectors from it.
            base_args = {k: args[k] for k in ('start', 'end', 'internal') if k in args}
            base_args.update(self_range=[ranges[0]], opponent_range=[ranges[1]],
                             first=['all'], samples=['1'])
            base_key = ('matrix', urlencode(sorted(base_args.items()), doseq=True))
            def compute_matrix(db):
                worker_metrics = _current.get()
                if worker_metrics is not None:
                    worker_metrics['matrix_query'] = base_args
                return scoped_query(ranges, lambda: matrix(
                    db, self.replay_root, float(self.clock()),
                    internal_only=args.get('internal', ['0'])[0] == '1',
                    include_samples=True, start_at=start, end_at=end))
            source = self._cached_query_reply(base_key, compute_matrix, ttl=30.0)
            def derive(reply):
                payload = filter_result(json.loads(reply[2]), row, column,
                                        None if order == 'all' else order == 'first',
                                        args.get('samples', ['1'])[0] != '0', start, end)
                return self._reply(200, json.dumps(payload, ensure_ascii=False),
                                   'application/json; charset=utf-8', reply[3])
            key = ('matrix', urlencode(sorted(args.items()), doseq=True))
            if key == base_key:
                return source
            if getattr(self, '_refresh', None) is not None:
                return self._refresh.derive(key, source, derive)
            return derive(source) if source[0] == 200 else source
        if parts==['statistics','api','matrix-cell']:
            from .statistics_matrix_cell import query as matrix_cell
            from .statistics_rank_scope import parse_ranges,scoped_query
            args=parse_qs(parsed.query)
            try:
                row=json.loads(args.get('row',['null'])[0]);column=json.loads(args.get('column',['null'])[0])
                if not (row is None or isinstance(row,str)) or not (column is None or isinstance(column,str)) or len(row or '')>128 or len(column or '')>128:raise ValueError()
                order=args.get('first',['all'])[0]
                if order not in ('all','first','second'):raise ValueError()
                ranges=parse_ranges(args)
                start,end=_time_range(args)
            except (ValueError,TypeError):return self._reply(400,'矩阵格子条件无效。')
            from .web_perf_metrics import acquire_query_lock
            if not acquire_query_lock(self._cell_lock,timeout=QUERY_WAIT_SECONDS,task='/statistics/api/matrix-cell'):
                return self._query_busy_reply()
            def load_cell(db):
                cached_scope = None

                def compute():
                    nonlocal cached_scope
                    payload = matrix_cell(
                        db, self.replay_root, float(self.clock()), row, column,
                        None if order == 'all' else order == 'first', args.get('internal', ['0'])[0] == '1',
                        threshold=args.get('threshold', ['10'])[0], data_dir=self.database.parent, ranges=ranges,
                        start_at=start, end_at=end)
                    cached_scope = payload.get('rank_scope')
                    return payload

                payload = scoped_query(ranges, compute)
                if cached_scope is not None:
                    payload['rank_scope'] = cached_scope
                return payload

            try:
                return self._query_reply(load_cell)
            except ValueError as exc:
                return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
            finally:
                self._cell_lock.release()

        if parts==['statistics','api','side-analysis']:
            # 玩家排行/构筑页与对战矩阵共用的 Side 换入换出证据查询；只读。
            from .statistics_side_analysis import query as side_analysis
            args=parse_qs(parsed.query,keep_blank_values=True)
            mode=args.get('mode',['player'])[0]
            player=(args.get('player',[''])[0] or '').strip()
            deck=(args.get('deck',[''])[0] or '').strip()
            opponent_deck=(args.get('opponent_deck',[''])[0] or '').strip()
            algorithm=args.get('algorithm',['1'])[0]
            first=args.get('first',['all'])[0]
            cell_token=(args.get('cell_token',[''])[0] or '').strip()
            digest=(args.get('digest',[''])[0] or '').strip()
            scope=(args.get('scope',['build'])[0] or 'build').strip()
            if mode not in ('player','matrix') or algorithm not in ('0','1') or first not in ('all','first','second'):
                return self._reply(400,json.dumps({'error':'Side 分析入口无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            if digest and (len(digest)!=64 or any(char not in '0123456789abcdef' for char in digest)):
                return self._reply(400,json.dumps({'error':'来源编号无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            if scope not in ('build','player'):
                return self._reply(400,json.dumps({'error':'Side 范围无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            if len(cell_token)>64:
                return self._reply(400,json.dumps({'error':'矩阵格样本标记无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            if any(len(value)>128 for value in (player,deck,opponent_deck)):
                return self._reply(400,json.dumps({'error':'玩家或卡组条件过长。'},ensure_ascii=False),'application/json; charset=utf-8')
            if mode=='player' and not player:
                return self._reply(400,json.dumps({'error':'需要玩家名称。'},ensure_ascii=False),'application/json; charset=utf-8')
            if mode=='matrix' and not deck:
                return self._reply(400,json.dumps({'error':'矩阵分析需要我方卡组。'},ensure_ascii=False),'application/json; charset=utf-8')
            def side_run(db):
                if mode=='matrix':
                    from .statistics_rank_scope import parse_ranges,scoped_query
                    ranges=parse_ranges(args)
                    result=scoped_query(ranges,lambda:side_analysis(
                        db,self.replay_root,float(self.clock()),None,deck,opponent_deck or None,
                        mode='matrix',internal_only=args.get('internal',['0'])[0]=='1',
                        algorithm=False,first=first,cell_token=cell_token))
                else:
                    result=side_analysis(
                        db,self.replay_root,float(self.clock()),player,None,opponent_deck or None,
                        mode='player',algorithm=algorithm=='1',first=first,
                        digest=digest or None,scope=scope)
                from .statistics_card_names import index as name_index
                names=name_index(self.database.parent)
                def decorate(cards):
                    for card in cards:
                        info=names.get(str(card['code']))
                        card['name']=card_name(info) if info else ('#%d' % int(card['code']))
                for side in result['sides']:
                    for key in ('added','removed'):
                        decorate(side['observed'][key])
                    decorate(side['observed']['direct_side']['cards'])
                    decorate(side['observed']['unknown_outcome']['cards'])
                    decorate(side['algorithm']['cards'])
                    decorate(side['algorithm']['latent_cards'])
                    side['algorithm']['observed_only']=[
                        dict(code=code, name=(card_name(names.get(str(code))) if names.get(str(code)) else '#%d' % code))
                        for code in side['algorithm']['observed_only']]
                    for session in side['sessions']:
                        for key in ('added','removed'):
                            decorate(session[key])
                return result
            try:
                return self._cached_query_reply(('side-analysis',parsed.query),side_run,ttl=30.0)
            except ValueError as exc:
                return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
        if parts==['statistics','api','side-recent']:
            # 换备：当前构筑按对手场次取前 N，每个对手最近 M 场，先/后攻分列。
            from .statistics_side_recent import MIN_SIDE_GAMES, OPPONENT_RANK_LIMIT
            args=parse_qs(parsed.query,keep_blank_values=True)
            player=(args.get('player',[''])[0] or '').strip()
            digest=(args.get('digest',[''])[0] or '').strip()
            try:
                top=int(args.get('top',['6'])[0]);recent=int(args.get('recent',['5'])[0])
            except (TypeError,ValueError):
                return self._reply(400,json.dumps({'error':'换备参数无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            if not player or len(player)>128:
                return self._reply(400,json.dumps({'error':'需要玩家名称。'},ensure_ascii=False),'application/json; charset=utf-8')
            if digest and (len(digest)!=64 or any(char not in '0123456789abcdef' for char in digest)):
                return self._reply(400,json.dumps({'error':'来源编号无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            if not 1<=top<=12 or not 1<=recent<=10:
                return self._reply(400,json.dumps({'error':'换备范围无效。'},ensure_ascii=False),'application/json; charset=utf-8')
            try:
                options = dict(digest=digest, top=top, recent=recent,
                               min_side_games=MIN_SIDE_GAMES, opponent_range=OPPONENT_RANK_LIMIT)
                return self._side_plan_reply(player, options, lock_task='side-recent')
            except ValueError as exc:
                return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
        if parts==['statistics','api','sample'] or len(parts)==3 and parts[:2]==['statistics','sample']:
            from .statistics_samples import details
            args=parse_qs(parsed.query);player=args.get('player',[''])[0];digest=args.get('digest',[''])[0] if parts[1]=='api' else parts[2]
            try:
                with closing(open_readonly(self.database, timeout=3)) as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN');result=details(db,self.replay_root,float(self.clock()),player,digest,file_only=parts[1]=='sample')
                    if result is None:return self._reply(404,'样本已失效、被排除或不属于当前榜单。')
                    detail,file=result
                    if parts[1]=='sample':
                        from urllib.parse import quote
                        filename=detail.get('download_filename')or f'sample-{digest[:16]}.yrp'
                        status,kind,_,headers=self._reply(200,'','application/octet-stream',{'Content-Disposition':f"attachment; filename=sample-{digest[:16]}.yrp; filename*=UTF-8''"+quote(filename),'Cache-Control':'no-store'})
                        return status,kind,file.read_bytes(),headers
                from .statistics_card_names import index
                names=index(self.database.parent)
                for card in detail['cards']:
                    info=names.get(str(card['code']),{});card['name']=card_name(info) if info else '卡名暂缺'
                return self._reply(200,json.dumps(detail,ensure_ascii=False),'application/json; charset=utf-8')
            except (sqlite3.Error,OSError):return self._reply(503,'来源暂不可用。')
        if parts==['statistics','api','groups']:
            args=parse_qs(parsed.query)
            if args.get('candidates')==['1']:
                from .statistics_groups import deck_candidates
                try:
                    from urllib.parse import urlencode
                    term=args.get('q',[''])[0].strip()
                    if len(term)>128:raise ValueError('卡组名称最多128字。')
                    scope_args={k:v for k,v in args.items() if k!='q'}
                    reply=self._cached_query_reply(('deck-options',urlencode(sorted(scope_args.items()),doseq=True)),
                        lambda db:deck_candidates(db,self.replay_root,float(self.clock()),scope_args),ttl=600.0)
                    if reply[0]!=200:return reply
                    data=json.loads(reply[2])
                    for side in ('deck','opponent'):
                        data[side]=[name for name in data[side] if term.casefold() in name.casefold()]
                    return self._reply(200,json.dumps(data,ensure_ascii=False),'application/json; charset=utf-8',reply[3])
                except ValueError as exc:
                    return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
            from .statistics_groups import query as groups
            return self._cached_query_reply(('group-list',parsed.query),
                lambda db:groups(db,self.replay_root,float(self.clock())),ttl=10.0)
        if len(parts)==3 and parts[:2]==['statistics','source']:
            from .statistics_groups import source_file
            player=parse_qs(parsed.query).get('player',[''])[0]
            if not player or len(player)>128:return self._reply(400,'需要玩家名称。')
            try:
                with closing(open_readonly(self.database, timeout=3)) as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN')
                    file=source_file(db,self.replay_root,float(self.clock()),player,parts[2])
                    if file is None:return self._reply(404,'源录像已失效或不属于当前有效观测。')
                    blob=file.read_bytes()
                status,content_type,_,extra=self._reply(200,'','application/octet-stream',
                    {'Content-Disposition':f'attachment; filename="source-{parts[2][:16]}.yrp"'})
                return status,content_type,blob,extra
            except (sqlite3.Error,OSError):return self._reply(404,'源录像当前不可用。')
        if len(parts)==3 and parts[:2]==['statistics','replay']:
            from .share import safe_replay_file
            value=parts[2]
            if not value.isdigit() or len(value)>12:return self._reply(400,'录像编号无效。')
            try:
                with closing(open_readonly(self.database, timeout=3)) as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN')
                    row=db.execute('SELECT id,digest,rel_path FROM replays WHERE id=?',(int(value),)).fetchone()
                if row is None:return self._reply(404,'录像不存在或已过期。')
                path=safe_replay_file(self.replay_root,row['rel_path'])
                if path is None or not path.is_file():return self._reply(404,'录像文件不可用。')
                blob=path.read_bytes()
                digest=str(row['digest'] or '')
                filename=f"replay-{int(row['id'])}-{digest[:12]}.yrp"
                status,kind,_,extra=self._reply(200,'','application/octet-stream',
                    {'Content-Disposition':f'attachment; filename="{filename}"','Cache-Control':'no-store'})
                return status,kind,blob,extra
            except (sqlite3.Error,OSError):return self._reply(503,'录像暂时不可用，请稍后重试。')
        if parts==['statistics','api','card-search']:
            term=parse_qs(parsed.query).get('q',[''])[0].strip()
            if not term or len(term)>80:return self._reply(400,'请输入卡名或卡号。')
            from .statistics_card_names import search
            found=search(self.database.parent,term)
            return self._reply(200,json.dumps(dict(cards=found,limit=20),ensure_ascii=False),'application/json; charset=utf-8')
        if parts==['statistics','api','investment']:
            from .player_statistics import query as investment
            args=parse_qs(parsed.query)
            try:
                code=int(args.get('code',['0'])[0])
                if not 0<code<=4294967295:raise ValueError()
            except ValueError:return self._reply(400,'卡号无效。')
            deck=args.get('deck',[]);series=args.get('series',[])
            if len(deck)>100 or len(series)>100 or any(len(v)>128 for v in deck+series):return self._reply(400,'筛选条件过长。')
            try:
                with closing(open_readonly(self.database, timeout=3)) as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN')
                    result=investment(db,self.replay_root,code,float(self.clock()),deck,series,
                        deck_contains=args.get('deck_match',['exact'])[0]=='contains',
                        deck_no60=args.get('deck_no60',['0'])[0]=='1')
                return self._reply(200,json.dumps(result,ensure_ascii=False),'application/json; charset=utf-8')
            except (sqlite3.Error,OSError):return self._reply(503,'统计暂时不可用，请稍后刷新。')
        if parts==['statistics','api','player-search']:
            text=parse_qs(parsed.query).get('q',[''])[0].strip()
            if not text or len(text)>128:return self._reply(400,'请输入玩家名称。')
            return self._player_search_reply(text)
        if parts in (['statistics','api','roster'],['statistics','api','build']):
            from .query_precompute import collect_build, latest_replay_at as build_version
            from .web_perf_metrics import acquire_query_lock, measure
            args=parse_qs(parsed.query)
            player=args.get('player',[None])[0] if parts[-1]=='build' else None
            if parts[-1]=='build' and (not player or len(player)>128):return self._reply(400,'需要玩家名称。')
            if player is None:
                return self._roster_reply()
            precomputed=self._precomputed_build(player)
            if precomputed is not None:
                return precomputed
            # 首次查某个玩家不再排 single worker：worker 在忙（例如 50 秒的卡报）时，
            # 4 秒等待必然超时并回 query_busy，安卓端“查用户构筑”就会看到 503。
            # 这里在请求线程里算一次（约 1–5 秒），算完写 query-cache/build，
            # 之后同一玩家（含网页构筑页）直接读缓存；仍失败才回 503。
            if not acquire_query_lock(self._build_lock, timeout=QUERY_WAIT_SECONDS, task='build'):
                return self._query_busy_reply()
            try:
                precomputed=self._precomputed_build(player)
                if precomputed is not None:
                    return precomputed
                latest_replay_at = None
                snapshot_started_at = time.time()
                def build_with_names(db):
                    nonlocal latest_replay_at
                    result=collect_build(db,self.database.parent,self.replay_root,float(self.clock()),player)
                    if result:
                        # Read the freshness marker in the same transaction as the
                        # data. A replay added during this request must invalidate it.
                        with measure('build_cache_version_ms'):
                            try:
                                latest_replay_at = build_version(db, player)
                            except (OSError, ValueError, TypeError, sqlite3.Error):
                                pass
                    return result
                reply=self._query_reply(build_with_names)
                if reply[0] == 200 and latest_replay_at is not None:
                    with measure('build_cache_write_ms'):
                        self._store_build_cache(player, reply[2], latest_replay_at, snapshot_started_at)
                return reply
            finally:
                self._build_lock.release()
        return self._reply(404,'找不到此统计页面。')

    def warmup(self):
        """后台预热最常用的统计查询，走真实 route，确保缓存键与用户请求完全一致。"""
        headers = {"Host": "127.0.0.1:8788",
                   "Cookie": f"qqstats_owner={self._session(int(self.clock()) + 600)}"}
        for path in ("/statistics/api/roster", "/statistics/api/deck-naming?scope=100", "/statistics/api/deck-naming/groups?limit=50"):
            try:
                self.route(path, headers, "127.0.0.1")
            except Exception:
                pass

    def _precomputed_roster(self):
        """Serve the roster built by tools/roster_precompute.py.

        Keeps the 30-90 s build and its 250-300 MB intermediate out of this
        process, so _query_compute_lock is not held and query 503s drop.
        """
        try:
            path = self.database.parent / 'cache' / 'roster.json'
            item = json.loads(path.read_text(encoding='utf8'))
            saved = float(item['saved'])
            if not 0.0 <= float(self.clock()) - saved <= PRECOMPUTED_ROSTER_SECONDS:
                return None
            if int(item['status']) != 200:
                return None
            body = str(item['body'])
            if not body or len(body) > 4 * 1024 * 1024:
                return None
            headers = dict(item.get('headers') or {})
            headers['X-Statistics-State'] = 'precomputed'
            headers['X-Statistics-Saved-At'] = str(int(saved))
            return 200, str(item['kind']), body.encode('utf8'), headers
        except (OSError, ValueError, TypeError, KeyError):
            return None

    def _retention_sweep_at(self):
        """每日清理水位；比成品新的成品只能按 stale 复用，避免删除后仍显示为最新。"""
        path = self.database.parent / 'cache' / 'retention-sweep.json'
        try:
            stamp = path.stat().st_mtime_ns
            cached = getattr(self, '_sweep_cache', None)
            if cached is not None and cached[0] == stamp:
                return cached[1]
            value = float(json.loads(path.read_text(encoding='utf8')).get('at') or 0.0)
            self._sweep_cache = (stamp, value)
            return value
        except (OSError, ValueError, TypeError):
            return None

    def _precomputed_card_report(self, args, *, wanted=()):
        """Serve the default card-report views built by tools/precompute_card_report.py.

        低峰由独立进程算好、原子写盘；这里只读文件，命中时不进单 worker 队列。
        当前成品不可用时回退上一代完整成品，只限重建窗口，避免前端继续等全量重算。
        """
        scope = card_report_precomputed_scope(args)
        if scope is None:
            return None
        suffix = '-min10' if args.get('min', ['0'])[0] == '10' else ''
        path = self.database.parent / 'cache' / ('card-report-%s-%s' % scope + suffix + '.json')
        for candidate, state, limit in (
                (path, 'precomputed', PRECOMPUTED_CARD_REPORT_SECONDS),
                (path.with_name(path.stem + '.prev.json'), 'stale', PREVIOUS_ARTIFACT_SECONDS)):
            reply = self._read_precomputed_card_report(candidate, scope, state, limit, wanted=wanted)
            if reply is not None:
                return reply
        return None

    def _read_precomputed_card_report(self, path, scope, state, limit, *, wanted=()):
        try:
            item = json.loads(path.read_text(encoding='utf8'))
            from .statistics_quality import cache_compatible
            if not cache_compatible(item, self.database, version=2):
                return None
            saved = float(item['saved'])
            sweep_at = self._retention_sweep_at()
            if sweep_at is not None and saved < sweep_at:
                state = 'stale'
                limit = min(limit, PREVIOUS_ARTIFACT_SECONDS)
            if not 0.0 <= float(self.clock()) - saved <= limit:
                return None
            if int(item['status']) != 200:
                return None
            body = str(item['body'])
            if not body or len(body) > 4 * 1024 * 1024:
                return None
            data = json.loads(body)
            if data.get('version') != 2:
                return None
            from .statistics_rank_scope import membership_matches
            if '200' in scope and not membership_matches(self.database, data, float(self.clock()), allow_stale=True):
                return None
            if wanted:
                # A missing target may be an alternate printing or absent in this
                # population. Never infer a zero or silently drop it.
                candidates = {r['code']:r for r in data['rows']}
                if not all(c in candidates for c in wanted):
                    hidden = item.get('omitted_rows')
                    if not isinstance(hidden,str) or len(hidden)>4*1024*1024:
                        return None
                    candidates.update((r['code'],r) for r in json.loads(hidden))
                data['rows'] = [candidates[c] for c in wanted]
                body = json.dumps(data,ensure_ascii=False)
            return self._reply(200, body, 'application/json; charset=utf-8',
                               {'X-Statistics-State': state,
                                'X-Statistics-Saved-At': str(int(saved))})
        except (OSError, ValueError, TypeError, KeyError):
            return None

    def _precomputed_matrix(self, args, start=None, end=None):
        """Serve the default matrix view (200/200, first=all) built out of process."""
        validation_args = dict(args, first=['all'], samples=['0'])
        validation_args.pop('row', None)
        validation_args.pop('column', None)
        scope = matrix_precomputed_scope(validation_args)
        if scope is None:
            from .web_perf_metrics import add_metric
            add_metric('matrix_precomputed_miss_scope', 1)
            return None
        path = self.database.parent / 'cache' / ('matrix-%s-%s.json' % scope)
        for candidate, state, limit in (
                (path, 'precomputed', PRECOMPUTED_MATRIX_SECONDS),
                (path.with_name(path.stem + '.prev.json'), 'stale', PREVIOUS_ARTIFACT_SECONDS)):
            reply = self._read_precomputed_matrix(candidate, args, state, limit, start, end)
            if reply is not None:
                return reply
        return None

    def _read_precomputed_matrix(self, path, args, state, limit, start=None, end=None):
        from .web_perf_metrics import add_metric
        def miss(reason):
            add_metric('matrix_precomputed_miss_' + reason, 1)
            return None
        try:
            item = json.loads(path.read_text(encoding='utf8'))
            from .statistics_quality import cache_compatible
            if not cache_compatible(item, self.database, version=2):
                return miss('format_quality')
            saved = float(item['saved'])
            sweep_at = self._retention_sweep_at()
            if sweep_at is not None and saved < sweep_at:
                state = 'stale'
                limit = min(limit, PREVIOUS_ARTIFACT_SECONDS)
            if not 0.0 <= float(self.clock()) - saved <= limit:
                return miss('age')
            if int(item['status']) != 200:
                return miss('status')
            body = str(item['body'])
            if not body or len(body) > 8 * 1024 * 1024:
                return miss('body')
            from .statistics_rank_scope import membership_matches
            matrix = json.loads(body)
            if not membership_matches(self.database, matrix, float(self.clock()), allow_stale=True):
                return miss('membership')
            if matrix_precomputed_scope(args) is None or start is not None or end is not None:
                from .statistics_matrix import filter_snapshot
                order = args.get('first', ['all'])[0]
                result = filter_snapshot(
                    path, matrix,
                    [json.loads(v) for v in args.get('row', [])],
                    [json.loads(v) for v in args.get('column', [])],
                    None if order == 'all' else order == 'first',
                    args.get('samples', ['1'])[0] != '0',
                    start_at=start, end_at=end)
                if result is None:
                    return miss('samples')
                body = json.dumps(result, ensure_ascii=False)
            return self._reply(200, body, 'application/json; charset=utf-8',
                               {'X-Statistics-State': state,
                                'X-Statistics-Saved-At': str(int(saved))})
        except (OSError, ValueError, TypeError, KeyError):
            return miss('read_decode')

    def _precomputed_build(self, player):
        """Serve the build detail precomputed by tools/precompute_query_cache.py."""
        try:
            from .web_perf_metrics import measure
            from .query_precompute import read_build, cache_path, latest_replay_at, MISS
            path = cache_path(self.database.parent, player)
            if not path.is_file():
                return None
            with measure('build_cache_version_ms'):
                with closing(open_readonly(self.database, timeout=2)) as db:
                    db.execute('BEGIN')
                    latest = latest_replay_at(db, player)
                    payload = read_build(db, self.database.parent, player, latest, self.clock(),
                                         allow_stale=True)
                    if payload is MISS:
                        return None
            saved = path.stat().st_mtime
            return self._reply(200, json.dumps(payload, ensure_ascii=False),
                               'application/json; charset=utf-8',
                               {'X-Statistics-State': 'precomputed',
                                'X-Statistics-Saved-At': str(int(saved))})
        except (OSError, ValueError, TypeError, KeyError, sqlite3.Error):
            return None

    def _store_build_cache(self, player, body, latest_replay_at, snapshot_started_at):
        """首次查询成功后落盘，格式与 tools/precompute_query_cache.py 一致。"""
        try:
            from .query_precompute import write_precomputed
            payload = json.loads(body)
            if not isinstance(payload, dict):
                return
            write_precomputed(self.database.parent, player, payload, latest_replay_at,
                              ttl_seconds=86400, snapshot_started_at=snapshot_started_at)
        except (OSError, ValueError, TypeError):
            pass

    def _roster_reply(self, force=False, background=False):
        """榜首查询的唯一入口：route 与后台保活共用，保证缓存键一致。"""
        if not force:
            precomputed = self._precomputed_roster()
            if precomputed is not None:
                return precomputed
        from .statistics_dashboard import query
        return self._cached_query_reply(('roster',), lambda db:query(db,self.replay_root,float(self.clock()),None), ttl=300.0, stamp_seconds=86400, force=force, background=background)

    def keep_roster_warm(self):
        """后台保活让位于已请求的任务；按结果年龄与上次耗时退避。"""
        return self._roster_reply(force=getattr(self,'_refresh',None) is None, background=True)

    def _cached_query_reply(self,key,callback,ttl=10.0,stamp_seconds=30,force=False,background=False):
        if getattr(self,'_refresh',None) is not None and key and key[0] in ('deck-options','card-options'):
            from .statistics_roster_version import snapshot_version
            # Small persisted labels only. Refresh at most every ten minutes,
            # yield to queued statistics, and serve dated last-success immediately.
            return self._refresh.get(key,
                lambda:self._cached_query_reply_sync(key,callback,600.0,stamp_seconds,force),
                lambda:snapshot_version(self.database),600.0,background=True)
        if getattr(self,'_refresh',None) is not None and key and key[0] in ('roster','card-report','recordings','matrix','cards-extra','card-combo','card-metrics','deck-detail','card-table','group-list'):
            from urllib.parse import parse_qs,urlencode
            # deck-detail 的 key[1] 是玩家名，不是查询串：不能按参数归一化，否则不同玩家会撞成同一个 key。
            if len(key)>1 and key[0]!='deck-detail':key=(key[0],urlencode(sorted(parse_qs(key[1],keep_blank_values=True).items()),doseq=True),*key[2:])
            from .statistics_roster_version import snapshot_version
            wait=4.0 if key[0]=='deck-detail' else 1.0
            if key[0]=='deck-detail':
                # 构筑页计算本身是亚秒级：不要排进全局 _query_compute_lock，
                # 否则会被 roster/matrix 的长计算堵到 8 秒超时。
                compute=lambda:self._query_reply(callback)
            else:
                compute=lambda:self._cached_query_reply_sync(key,callback,ttl,stamp_seconds,force)
            return self._refresh.get(key,compute,lambda:snapshot_version(self.database),ttl,background=background,wait=wait)
        return self._cached_query_reply_sync(key,callback,ttl,stamp_seconds,force)

    def _cached_query_reply_sync(self,key,callback,ttl=10.0,stamp_seconds=30,force=False,*,lock_task=None):
        card_summary=bool(key and key[0]=='card-report')
        # Summary validity includes WAL, evidence and naming versions. The old
        # process-local cache only checked a coarse database mtime bucket.
        hit=None if force or card_summary else self._query_cache_hit(key,ttl,stamp_seconds)
        if hit is not None:return hit
        if not force and key and key[0]=='card-report':
            from .statistics_report_intermediate import response_get,response_identity
            try:hit=response_get(response_identity(self.database,key),ttl)
            except OSError:hit=None
            if hit is not None:return hit
        from .web_perf_metrics import acquire_query_lock
        from .statistics_refresh import HEAVY_KINDS
        gate = (self._side_recent_lock if key and key[0] in ('query-side-plan','side-recent')
                else self._report_lock if key and key[0] in HEAVY_KINDS
                else self._query_compute_lock)
        if not acquire_query_lock(gate,timeout=QUERY_WAIT_SECONDS,task=lock_task or (key[0] if key else 'other')):
            # The owner may have finished just as our wait expired.
            hit=None if force or card_summary else self._query_cache_hit(key,ttl,stamp_seconds)
            if card_summary and not force:
                try:hit=response_get(response_identity(self.database,key),ttl)
                except OSError:hit=None
            return hit if hit is not None else self._query_busy_reply()
        try:
            return self._cached_query_reply_locked(key,callback,ttl,stamp_seconds,force)
        finally:
            gate.release()

    def _combo_snapshot(self):
        """组合编辑的共享统计快照：算一次，组列表与单组详情都读它。

        返回 (snapshot, meta)；snapshot 为 None 时 meta 就是可直接返回的响应。
        有后台刷新时走单 worker 排队 + 磁盘 last-success，交互请求不再同步等计算；
        进程没开后台刷新（测试/工具）时退回同步计算，结果与旧实现一致。
        """
        from .series_naming_admin import combo_stats
        def compute():
            try:
                with closing(open_readonly(self.database, timeout=5)) as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN')
                    payload=combo_stats(db,self.database.parent,float(self.clock()))
                return self._reply(200,json.dumps(payload,ensure_ascii=False),'application/json; charset=utf-8')
            except (sqlite3.Error,OSError):
                return self._reply(503,json.dumps(dict(error='组合统计暂时不可用，请稍后刷新。',
                                                       code='combo_unavailable'),ensure_ascii=False),
                                   'application/json; charset=utf-8')
        if getattr(self,'_refresh',None) is None:
            status,kind,body,extra=compute()
            if status!=200:return None,(status,kind,body,extra)
            return json.loads(body),dict(state='fresh',saved_at=float(self.clock()))
        from .statistics_roster_version import snapshot_version
        status,kind,body,extra=self._refresh.get(
            ('combo-stats',),compute,lambda:snapshot_version(self.database),
            COMBO_STATS_SECONDS,wait=0.0,background=False)
        # Enter the existing bounded FIFO even while other work is pending.
        # wait=0 keeps all computation off the request thread. Configuration
        # remains editable when usage is unavailable; no synthetic zero counts.
        if status!=200:
            try:pending=json.loads(body).get('code')=='query_busy'
            except (ValueError,TypeError,AttributeError):pending=False
            return dict(usage={},used_by={}),dict(state='pending' if pending else 'unavailable')
        data=json.loads(body)
        refresh=data.pop('_query_refresh',None) or {}
        return data,dict(state=refresh.get('state') or 'fresh',
                         saved_at=refresh.get('saved_at') or 0.0,headers=extra)

    def _deck_naming_snapshot(self):
        """卡组命名页的共享快照（名单/最新构筑/未识别/榜外名次）。

        返回 (snapshot, meta)；snapshot 为 None 时 meta 就是可直接返回的响应。
        有后台刷新时走单 worker 排队 + 磁盘 last-success，请求里不再同步重算；
        进程没开后台刷新（测试/工具）时退回同步计算，结果与旧实现一致。
        """
        from .statistics_deck_naming import snapshot as naming_snapshot
        def compute():
            try:
                with closing(open_readonly(self.database, timeout=5)) as db:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN')
                    payload=naming_snapshot(db,self.database.parent,float(self.clock()),self.replay_root)
                return self._reply(200,json.dumps(payload,ensure_ascii=False),'application/json; charset=utf-8')
            except (sqlite3.Error,OSError):
                return self._reply(503,json.dumps(dict(error='命名统计暂时不可用，请稍后刷新。',
                                                       code='naming_unavailable'),ensure_ascii=False),
                                   'application/json; charset=utf-8')
        if getattr(self,'_refresh',None) is None:
            status,kind,body,extra=compute()
            if status!=200:return None,(status,kind,body,extra)
            return json.loads(body),dict(state='fresh',saved_at=float(self.clock()))
        from .statistics_roster_version import snapshot_version
        status,kind,body,extra=self._refresh.get(
            ('deck-naming',),compute,lambda:snapshot_version(self.database),
            DECK_NAMING_STATS_SECONDS,wait=0.0,background=True)
        if status!=200:return None,(status,kind,body,extra)
        data=json.loads(body)
        refresh=data.pop('_query_refresh',None) or {}
        saved=refresh.get('saved_at') or 0.0
        memo=getattr(self,'_naming_memo',None)
        if memo is not None and memo[0]==saved:
            data=memo[1]
        else:
            self._naming_memo=(saved,data)
        return data,dict(state=refresh.get('state') or 'fresh',
                         saved_at=saved,headers=extra)

    def _player_search_reply(self, text):
        """Only identical, currently active searches share a reply."""
        from .web_perf_metrics import measure
        key = text.casefold()
        with self._search_pending_lock:
            task = self._search_pending.get(key)
            owner = task is None
            if owner:
                task = self._search_pending[key] = Future()
        if not owner:
            with measure('player_join_ms'):
                done, _ = wait((task,), timeout=QUERY_WAIT_SECONDS)
            if not done:
                return self._query_busy_reply()
            status, kind, body, headers = task.result()
            return status, kind, body, dict(headers)
        try:
            result = self._search_once(text)
            task.set_result(result)
            return result
        except BaseException as exc:
            task.set_exception(exc)
            raise
        finally:
            with self._search_pending_lock:
                del self._search_pending[key]

    def _search_roster(self, db, selected, now):
        """Serve all selected names from one complete roster, or none."""
        from .statistics_quality import enabled
        try:
            reply = self._precomputed_roster()
            if reply is None:
                return None
            snapshot = json.loads(reply[2])
            if (not 0 <= now - float(snapshot['generated_at']) <= PRECOMPUTED_ROSTER_SECONDS
                    or snapshot['roster']['available'] is not True
                    or snapshot['data_quality']['quality_filter']['enabled'] is not enabled(self.database)):
                return None
            people = snapshot['people']
            if not isinstance(people, list) or len(people) != 100 or snapshot['current_players'] != 100:
                return None
            by_name = {p['player']:p for p in people}
            if len(by_name) != len(people):
                return None
            result = []
            for name in selected:
                person = by_name[name]
                if (type(person['rank']) is not int or not 1 <= person['rank'] <= 100
                        or type(person['observed']) is not bool or 'points' not in person):
                    return None
                if person['observed']:
                    required = ('deck_type','classification_status','label_source','label_score',
                                'series','series_status','observation_kind','recorded_at','expires_at')
                    if not all(field in person for field in required) or not person['expires_at'] > now:
                        return None
                    # Roster responses omit the digest. Require an unambiguous
                    # live source at the recorded time and honor later exclusions.
                    sources = db.execute(
                        "SELECT EXISTS(SELECT 1 FROM stat_exclusions e WHERE e.digest=v.digest "
                        "AND e.scope='default' AND e.player IN ('',v.player)) "
                        "FROM stat_views v JOIN stat_games g ON g.digest=v.digest "
                        "WHERE v.player=? AND g.recorded_at=? AND g.expires_at>? LIMIT 2",
                        (name,person['recorded_at'],now)).fetchall()
                    if len(sources) != 1 or sources[0][0]:
                        return None
                result.append(person)
            return result
        except (OSError,sqlite3.Error,ValueError,TypeError,KeyError,OverflowError):
            return None

    def _search_once(self, text):
        from .statistics_dashboard import search_players, resolve_player_ranks
        from .web_perf_metrics import acquire_query_lock, measure
        with ExitStack() as gate:
            if not acquire_query_lock(self._player_search_lock,timeout=QUERY_WAIT_SECONDS,task='player-search'):
                return self._query_busy_reply()
            gate.callback(self._player_search_lock.release)
            now = float(self.clock())

            def enrich(result):
                # Called only after _query_reply has closed the read connection.
                # ExitStack still releases the gate on every early error path.
                gate.close()
                if result['people']:
                    with measure('player_rank_ms'):
                        resolve_player_ranks(self.database.parent, result['people'], now)

            with measure('player_search_ms'):
                return self._query_reply(
                    lambda db: search_players(db, self.replay_root, now, text, resolve_rank=False,
                                              roster_lookup=self._search_roster),
                    after_read=enrich)

    def _query_busy_reply(self):
        return self._reply(503,json.dumps(dict(error='统计正在计算，请稍后重试。',
            code='query_busy',retry_after=3),ensure_ascii=False),
            'application/json; charset=utf-8',extra={'Retry-After':'3'})

    def _side_plan_reply(self, player, options, *, lock_task):
        """Share normalized side results between the web page and query API."""
        def compute(db):
            from .statistics_side_recent import query
            now = float(self.clock())
            result = query(db, self.replay_root, now, player,
                           **dict(options, digest=options['digest'] or None,
                                  opponent_range=options['opponent_range'] or None))
            if result is None:
                return None
            from .statistics_card_names import index
            names = index(self.database.parent)
            for opponent in result.get('opponents') or []:
                for section in (opponent['first'], opponent['second'], *(opponent.get('sessions') or [])):
                    for direction in ('added', 'removed'):
                        for card in section[direction]:
                            info = names.get(str(card['code']))
                            card['name'] = card_name(info) if info else '#%d' % int(card['code'])
            if result.get('generated_at') is None:
                result['generated_at'] = now
            return result

        key = ('query-side-plan', player, tuple(sorted(options.items())))
        return self._cached_query_reply_sync(key, compute, ttl=30.0, lock_task=lock_task)

    def _query_extension_reply(self, parsed):
        """Owner-authenticated, loopback-only adapters for the query API."""
        import os
        from .query_core import query_options, query_player, QueryRequestError
        path = parsed.path
        args = parse_qs(parsed.query, keep_blank_values=True)
        try:
            if path == '/statistics/api/query-side-plan':
                if len(args.get('player', [])) != 1:
                    raise QueryRequestError('bad_player')
                player = query_player(args['player'][0])
                remaining = {k: v for k, v in args.items() if k != 'player'}
                from urllib.parse import urlencode
                options = query_options(urlencode(remaining, doseq=True), 'side-plan')

                reply = self._side_plan_reply(player, options, lock_task='query-side-plan')
                if reply[0] == 200 and reply[2] == b'null':
                    raise QueryRequestError('no_build', 404)
                return reply
            kind = path.rsplit('/', 1)[-1]
            profile_route = path == '/statistics/api/query-evidence/card/profile'
            if path.startswith('/statistics/api/query-evidence/') and not profile_route:
                from .query_core import evidence_request
                from .query_meta_evidence import published_evidence
                route, entity, options = evidence_request(
                    path.removeprefix('/statistics/api/query-evidence/'), parsed.query)
                if os.environ.get('YGO_QUERY_EVIDENCE', '1') != '1':
                    return self._reply(503, '{"ok":false,"error":"evidence_disabled"}', 'application/json')
                doc = published_evidence(self.database, self.replay_root, self.clock(), route, entity, options)
                return self._reply(200 if doc['ok'] else 503, json.dumps(doc, ensure_ascii=False),
                                   'application/json; charset=utf-8')
            if not profile_route and (path != '/statistics/api/query-card/' + kind
                                      or kind not in ('usage', 'flow', 'winrate')):
                return self._reply(404, '{}', 'application/json')
            code_values = args.pop('code', [])
            if len(code_values) != 1 or not re.fullmatch(r'[0-9]{1,10}', code_values[0]):
                raise QueryRequestError('bad_code')
            code = int(code_values[0])
            if not 1 <= code <= 4294967295:
                raise QueryRequestError('bad_code')
            from urllib.parse import urlencode
            options = query_options(urlencode(args, doseq=True), kind)
            if profile_route or options.get('precomputed_only') == 1:
                from .card_winrate_query import evidence
                from .query_evidence import to_envelope
                if os.environ.get('YGO_QUERY_EVIDENCE', '1') != '1':
                    return self._reply(503, '{"ok":false,"error":"evidence_disabled"}', 'application/json')
                if profile_route:
                    from .query_card_profile import profile
                    doc = profile(self.database, self.database.parent, self.clock(), code=code,
                                  limit=options['limit'], allow_stale=bool(options['allow_stale']),
                                  sections=options['sections'])
                    return self._reply(200 if doc['ok'] else 503, json.dumps(doc, ensure_ascii=False),
                                       'application/json; charset=utf-8')
                result = evidence(self.database, self.database.parent, self.clock(), code=code,
                                  limit=options['limit'], allow_stale=bool(options['allow_stale']))
                return self._reply(result.http_status, json.dumps(to_envelope(result), ensure_ascii=False),
                                   'application/json; charset=utf-8')

            def compute_card(db):
                # collect owns its connection; do not hold a second read snapshot.
                db.rollback()
                now = float(self.clock())
                if kind == 'usage':
                    from .card_usage_pie import collect
                    inputs, data_at = self._card_snapshot_inputs(code, db)
                    if inputs is not None:
                        result = collect(self.database, self.database.parent, now, code=code,
                                         load_inputs=lambda value=inputs: value)
                    else:
                        result = collect(self.database, self.database.parent, now, code=code)
                        data_at = now
                    records = result['records']
                    result = dict(result, records=records[:options['limit']],
                                  records_total=len(records), limit=options['limit'],
                                  truncated=len(records) > options['limit'],
                                  generated_at=data_at if data_at is not None else now)
                elif kind == 'flow':
                    from .card_flow import collect_flow
                    import copy
                    inputs, data_at = self._card_snapshot_inputs(code, db)
                    if inputs is not None:
                        raw = collect_flow(self.database, self.database.parent, now, code=code,
                                           load_inputs=lambda value=inputs: value)
                    else:
                        raw = collect_flow(self.database, self.database.parent, now, code=code)
                        data_at = now
                    result = copy.deepcopy(raw)
                    result.pop('records', None)
                    result.pop('shown', None)
                    for item in result['items']:
                        for partition in ('main', 'side', 'total'):
                            if not item[partition]['known']:
                                item[partition]['rate'] = None
                    for item in result['small_groups']:
                        for partition in ('main', 'side', 'total'):
                            if not item[partition]['known']:
                                item[partition]['rate'] = None
                    result['generated_at'] = data_at if data_at is not None else now
                else:
                    from .card_winrate_query import query
                    result = query(self.database, self.database.parent, self.replay_root, now,
                                   code=code, limit=options['limit'])
                return dict(result, requested_code=code)

            key = ('query-card', kind, code, tuple(sorted(options.items())))
            fast = self._query_card_fast_reply(key, code, kind, options)
            if fast is not None:
                return fast
            return self._cached_query_reply_sync(key, compute_card, ttl=300.0)
        except QueryRequestError as exc:
            return self._reply(exc.status, json.dumps(dict(error=exc.error)),
                               'application/json; charset=utf-8')
        except KeyError as exc:
            if exc.args != ('card_not_found',):
                raise
            return self._reply(404, json.dumps(dict(error='card_not_found')),
                               'application/json; charset=utf-8')

    def _card_snapshot_inputs(self, code, db):
        """读 QQ 前百人口快照底座供 query-card 复用；不可用返回 (None, None)。

        返回 (inputs, data_at)：inputs 喂给 collect/collect_flow 的 load_inputs，
        data_at 是快照 built_at（响应 generated_at 用数据时间）。快照不可用、
        卡号身份与快照 canonical 不一致时回实时路径；卡库无此卡仍抛
        KeyError('card_not_found') 保持 404 语义。
        """
        try:
            from . import qq_card_cache
            from .card_usage_pie import resolve_code
        except Exception:
            return None, None
        try:
            canonical, _name = resolve_code(Path(self.database).parent, code, db)
            meta = qq_card_cache.load_snapshot(self.database, float(self.clock()), allow_stale=True)
        except (KeyError, ValueError):
            raise
        except Exception:
            return None, None
        if meta is None:
            return None, None
        try:
            inputs = qq_card_cache.inputs_for(self.database, self.database.parent,
                                              float(self.clock()), code=code)
        except Exception:
            return None, None
        if inputs is None or int(inputs[0]) != int(canonical):
            return None, None
        built = meta.get('built_at')
        return inputs, (float(built) if isinstance(built, (int, float)) else None)

    def _query_winrate_profile(self, code, now, limit=20):
        from .card_winrate_query import cached
        payload, _ = cached(self.database, self.database.parent, now, code=code, limit=limit)
        return payload

    def _query_card_fast_reply(self, key, code, kind, options):
        """query-card 免锁快路径：快照/档案命中时不经全局查询锁直接服务。

        只读快照/档案 + 内存计算，不参与重查询串行排队（2026-11-24 下午事故：
        安卓请求即使命中缓存也要排队等 8 秒锁，被长计算全灭）。未命中返回 None，
        由原路径（全局锁 + 实时回退）处理；结果照常写入 300s 进程内缓存。
        """
        hit = self._query_cache_hit(key, 300.0, 30)
        if hit is not None:
            return hit
        import copy as _copy
        now = float(self.clock())
        try:
            if kind in ('usage', 'flow'):
                with closing(open_readonly(self.database, timeout=3)) as db:
                    inputs, data_at = self._card_snapshot_inputs(code, db)
                if inputs is None:
                    return None
                if kind == 'usage':
                    from .card_usage_pie import collect
                    result = collect(self.database, self.database.parent, now, code=code,
                                     load_inputs=lambda value=inputs: value)
                    records = result['records']
                    result = dict(result, records=records[:options['limit']],
                                  records_total=len(records), limit=options['limit'],
                                  truncated=len(records) > options['limit'],
                                  generated_at=data_at if data_at is not None else now)
                else:
                    from .card_flow import collect_flow
                    result = _copy.deepcopy(collect_flow(
                        self.database, self.database.parent, now, code=code,
                        load_inputs=lambda value=inputs: value))
                    result.pop('records', None)
                    result.pop('shown', None)
                    for item in result['items']:
                        for partition in ('main', 'side', 'total'):
                            if not item[partition]['known']:
                                item[partition]['rate'] = None
                    for item in result['small_groups']:
                        for partition in ('main', 'side', 'total'):
                            if not item[partition]['known']:
                                item[partition]['rate'] = None
                    result['generated_at'] = data_at if data_at is not None else now
            else:
                profile = self._query_winrate_profile(code, now, options['limit'])
                if profile is None:
                    return None
                result = profile
            result = dict(result, requested_code=code)
        except (KeyError, ValueError):
            raise
        except Exception:
            return None
        body = json.dumps(result, ensure_ascii=False)
        reply = self._reply(200, body, 'application/json; charset=utf-8')
        if len(reply[2]) <= QUERY_CACHE_MAX_BYTES:
            with self._query_cache_lock:
                self._query_cache[key] = (self._query_cache_stamp(key, 30), time.monotonic(), reply)
                while (len(self._query_cache) > 32 or
                       sum(len(entry[2][2]) for entry in self._query_cache.values()) > QUERY_CACHE_MAX_BYTES):
                    oldest = min(self._query_cache, key=lambda k: self._query_cache[k][1])
                    self._query_cache.pop(oldest, None)
        return reply

    def _query_cache_hit(self,key,ttl,stamp_seconds):
        try:
            stamp=self._query_cache_stamp(key,stamp_seconds)
        except OSError:return None
        with self._query_cache_lock:
            hit=self._query_cache.get(key)
            if hit and hit[0]==stamp and time.monotonic()-hit[1]<=ttl:
                return hit[2]
        return None

    def _query_cache_stamp(self,key,stamp_seconds):
        from .statistics_rank_scope import ranked_key, membership_version
        if ranked_key(key):
            return (int(self.database.stat().st_mtime_ns//(stamp_seconds*1_000_000_000)),
                    membership_version(self.database))
        if key and key[0] == 'query-card':
            # 2026-11-24：采集进程持续写库，按 DB mtime 30s 粒度判失效会让安卓 query-card
            # 缓存几乎永远不命中（每次查询全量重算并排队持全局锁，8s 等锁超时即 503）。
            # query-card 改按设计 TTL（300s）纯时间失效，响应自带 generated_at 数据时间；
            # 口径与取源不变，仅放宽复用窗口（维护者 2026-11-24 同意）。
            return membership_version(self.database)
        if key and key[0] in ('roster','matrix'):
            from .statistics_roster_version import snapshot_version
            return snapshot_version(self.database)
        return int(self.database.stat().st_mtime_ns//(stamp_seconds*1_000_000_000))

    def _cached_query_reply_locked(self,key,callback,ttl=10.0,stamp_seconds=30,force=False):
        """相同条件 + 相同数据库文件版本时复用完整响应；DB 一写就失效。

        force=True 跳过命中直接重算并覆盖缓存（供后台保活续期，命中本身不会续期）。
        """
        card_summary=bool(key and key[0]=='card-report')
        if card_summary and not force:
            from .statistics_report_intermediate import response_get,response_identity
            try:hit=response_get(response_identity(self.database,key),ttl)
            except OSError:hit=None
            if hit is not None:return hit
        try:
            # 观战进程会持续写库，按文件 mtime 精确比对会让缓存永远失效；
            # 用 30 秒粒度做数据版本，最多容忍半分钟旧数据。
            stamp=self._query_cache_stamp(key,stamp_seconds)
        except OSError:
            return self._query_reply(callback)
        now=time.monotonic()
        with self._query_cache_lock:
            hit=self._query_cache.get(key)
            if hit and hit[0]==stamp and now-hit[1]<=ttl and not force and not card_summary:
                return hit[2]
        from .statistics_report_intermediate import response_identity,response_put
        try:disk_identity=response_identity(self.database,key)
        except OSError:disk_identity=None
        result=self._query_reply(callback)
        if key and key[0] in ('roster','matrix','card-report','recordings'):
            _trim_heap()
        try:
            if disk_identity is not None and disk_identity==response_identity(self.database,key):
                response_put(disk_identity,result)
        except OSError:pass
        if not card_summary and result[0]==200 and len(result[2]) <= QUERY_CACHE_MAX_BYTES:
            with self._query_cache_lock:
                self._query_cache[key]=(stamp,time.monotonic(),result)
                while (len(self._query_cache)>32 or
                       sum(len(entry[2][2]) for entry in self._query_cache.values()) > QUERY_CACHE_MAX_BYTES):
                    oldest=min(self._query_cache,key=lambda k:self._query_cache[k][1])
                    self._query_cache.pop(oldest,None)
        return result

    def _query_reply(self,callback,*,after_read=None):
        from .statistics_refresh import QUERY_DEADLINE, QueryTimeout
        deadline = QUERY_DEADLINE.get()
        timer = None
        try:
            with closing(open_readonly(self.database, timeout=3)) as db:
                if deadline is not None:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise QueryTimeout('compute_timeout')
                    db.set_progress_handler(lambda: int(time.monotonic() >= deadline), 10000)
                    timer = threading.Timer(remaining, db.interrupt)
                    timer.daemon = True
                    timer.start()
                try:
                    db.row_factory=sqlite3.Row;db.execute('BEGIN');result=callback(db)
                finally:
                    if timer is not None:
                        timer.cancel()
                        timer.join()
                        db.set_progress_handler(None, 0)
            if after_read is not None:
                after_read(result)
            return self._reply(200,json.dumps(result,ensure_ascii=False),'application/json; charset=utf-8')
        except (sqlite3.Error,OSError):
            if deadline is not None and time.monotonic() >= deadline:
                raise QueryTimeout('compute_timeout')
            return self._reply(503,'统计暂时不可用，请稍后刷新。')

    def post(self,path,headers,client,body):
        # 网页默认仍只提供查询与下载；唯一例外是本机 owner 的“卡组命名/组合编辑”后台。
        # 要求：本机回环 + 本机 Host + owner cookie + 自定义请求头 + 同源 Origin + 有界请求体。
        parsed=urlsplit(path)
        # 卡报筛选（按卡组/按对手可多选）参数会随选择数增长，超过网关 8KB 请求行就 414。
        # 读查询允许改用表单 POST：参数体与 GET 的查询串同构，直接按原路径走同一套缓存与锁。
        if parsed.path.endswith('/statistics/api/card-report') and not parsed.query:
            kind=(headers.get('Content-Type') or '').split(';',1)[0].strip().lower()
            if kind!='application/x-www-form-urlencoded':
                return self._reply(415,'请求格式不支持。')
            if len(body)>32768:
                return self._reply(413,'筛选条件过大，请减少选择后重试。')
            try:
                query=body.decode('utf-8')
            except UnicodeDecodeError:
                return self._reply(400,'参数无效。')
            return self.route(parsed.path+'?'+query,headers,client)
        if parsed.path not in ('/statistics/api/deck-naming','/statistics/api/deck-naming/groups'):
            return self._reply(403,'用户统计页面仅提供查询与下载，不支持管理操作。')
        if parsed.path == '/statistics/api/deck-naming':
            # 旧人工命名已整体下线：名字只由“组合编辑”的规则统一生成。
            return self._reply(410,'旧人工命名已停用；卡组名由组合编辑规则统一生成。')
        try:host=urlsplit('//'+headers.get('Host','')).hostname
        except ValueError:return self._reply(403,'本机入口地址无效。')
        try:local=ip_address(client).is_loopback
        except ValueError:local=False
        if (not local or host not in ('127.0.0.1','localhost','::1')
                or any(headers.get(k) for k in ('Forwarded','X-Forwarded-For','X-Forwarded-Host'))):
            return self._reply(403,'仅允许从本机入口访问。')
        if not self._authenticated(headers.get('Cookie')):return self._reply(403,'请使用本机“打开统计页面”入口。')
        if headers.get('X-Deck-Naming')!='1':return self._reply(403,'缺少本页操作标记。')
        if headers.get('Origin','')!='http://'+headers.get('Host',''):return self._reply(403,'来源校验失败。')
        limit=16384 if parsed.path.endswith('/groups') else 4096
        if len(body)>limit:return self._reply(400,'请求内容过大。')
        try:
            payload=json.loads(body.decode('utf-8'))
            if not isinstance(payload,dict):raise ValueError()
        except (UnicodeDecodeError,ValueError):
            return self._reply(400,'参数无效。')
        if parsed.path.endswith('/groups'):
            from .series_naming_admin import update_group
            try:
                with closing(sqlite3.connect(str(self.database),timeout=10)) as db:
                    db.row_factory=sqlite3.Row;db.execute('PRAGMA busy_timeout=5000')
                    result=update_group(db,self.database.parent,float(self.clock()),payload)
            except LookupError:return self._reply(404,'找不到这个命名组。')
            except ValueError as exc:return self._reply(400,json.dumps({'error':str(exc)},ensure_ascii=False),'application/json; charset=utf-8')
            except sqlite3.Error:return self._reply(409,'统计库正忙，请稍后重试。')
            except OSError:return self._reply(500,'命名组配置保存失败，请检查数据目录。')
            return self._reply(200,json.dumps(result,ensure_ascii=False),'application/json; charset=utf-8')

    @staticmethod
    def _reply(status,body,content_type='text/plain; charset=utf-8',extra=None):
        headers={'Cache-Control':'private, no-store','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff',
            'Content-Security-Policy':"default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' https://cdntx.moecube.com https://cdn.233.momobako.com data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"}
        headers.update(extra or {})
        return status,content_type,body.encode('utf8'),headers
