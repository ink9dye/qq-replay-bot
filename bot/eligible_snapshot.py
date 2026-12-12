"""资格视角快照：把 eligible_views 的结果按范围落盘，供报表与额外卡统计复用。

口径不变：快照内容就是 eligible_views 一次真实输出（视角行、名册、分类修订、诊断计数），
刷新任务直接调用原函数，不重写资格逻辑；查询条件仍按请求实时筛选。
对手配对由原 _report_opponents 生成并与紧凑事实一起保存，读取端按覆盖范围复用。
只读副本，不写业务库：文件在 data/cache/eligible-views.sqlite3，
删掉它（或让定时器停掉）即回到原路径。

三个年龄/兼容性轴必须分开：

- FRESH_AGE（刷新目标）：超过它就该重建，由定时任务决定，不影响请求可用性；
- MAX_AGE（业务可接受的数据年龄）：刷新被跳过或失败时，仍读最近一次成功发布的兼容快照，
  响应里带上数据时间；默认成品本身允许 8 小时，这里取 6 小时更保守；
- 版本/范围/internal/分类修订/名册可用性/质量开关：不兼容就当作没有快照，绝不混用。

读取端同时校验共用排名资格版本与口径锚点，并按 expires_at 过滤保留期。

跨修订复用（v3）：每次导入新对局都会推进 stat_classification_state.revision（新构筑首次命名），
这不是口径变化。所以命中判定不再要求 revision 完全相等，而是要求“变化只能由新增对局解释”：

- revision 增量 > stat_builds 的 MAX(rowid) 增量：说明有已有构筑被改名/清空（只有 assign 写 deck_type，
  而 assign 改已有名字时不会插入新构筑行）→ 判为口径变化，回原路径；
- 排除记录条数变化（删档/无效判定）→ 判为口径变化；
- 名册成员（不是名次）变化 → 100:all / 100:100 的资格边界变了，判为口径变化；
- 系列目录 revision/status 变化 → 标签口径变了，判为口径变化。

允许的漂移只有“新增对局、名次波动、结果从未知变为已判定”，它们与默认成品一样按快照时间标注，
并由下一轮刷新（10 分钟）收敛；6 小时上限只是刷新长期失败时的容错，不是正常年龄。
"""
from __future__ import annotations

import json
import marshal
import os
import sqlite3
import sys
import zlib
from pathlib import Path

VERSION = 4
# 增量快照格式版本；旧快照没有水位/成员/质量签名时先做一次全量，下一轮再增量。
INCREMENTAL_VERSION = 1
FRESH_AGE = 1500.0         # 25 分钟：定时器 10 分钟一轮，连续两轮被守卫跳过才到点
NOTE_AGE = 300.0           # 5 分钟：超过它就在结果里标注实际数据时间
MAX_AGE = 6 * 3600.0       # 6 小时：刷新失败时仍可展示的上限，响应会标注数据时间
FILE_NAME = 'eligible-views.sqlite3'
# 2026-11-22: 前 200 内战单独一份快照，读取端按 filters.internal_only 选择；
# 两份文件互不覆盖，守卫/发布逻辑完全复用。
CIVIL_FILE_NAME = 'eligible-views-civil200.sqlite3'
RANK200_FILE_NAME = 'eligible-views-200-200.sqlite3'
DEFAULT_SCOPE = ('100', 'all')

# 资源门槛分两档：后台构建要保护整机，请求内的兜底查询只需避免明显超载。
REFRESH_LIMITS = dict(available_mb=300, psi=50.0, load=3.5)
REQUEST_LIMITS = dict(available_mb=200, psi=80.0, load=4.0)


class ResourceBusy(RuntimeError):
    """请求内兜底计算超出资源预算：明确拒绝，而不是排队几分钟把整机拖垮。"""

    code = 'resource_busy'
    retry_after = 60

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def path(database, name=FILE_NAME):
    return Path(database).parent / 'cache' / name


def _readonly(target):
    return sqlite3.connect(target.resolve().as_uri() + '?mode=ro', uri=True, timeout=2.0)


def _available_mb():
    try:
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) / 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def _io_pressure():
    try:
        for line in Path('/proc/pressure/io').read_text().splitlines():
            if line.startswith('some'):
                return float(line.split('avg10=')[1].split()[0])
    except (OSError, ValueError, IndexError):
        return 0.0
    return 0.0


def _load_average():
    try:
        return os.getloadavg()[0]
    except (AttributeError, OSError):
        return None


def resource_state(mode='refresh'):
    """返回不满足资源门槛的原因；None 表示可以继续。非 Linux 环境不拦。"""
    limits = REFRESH_LIMITS if mode == 'refresh' else REQUEST_LIMITS
    free = _available_mb()
    if free is not None and free < limits['available_mb']:
        return 'memory_low %.0fMB' % free
    pressure = _io_pressure()
    if pressure >= limits['psi']:
        return 'io_pressure %.0f' % pressure
    load = _load_average()
    if load is not None and load > limits['load']:
        return 'load_high %.2f' % load
    return None


def _database_file(db):
    try:
        row = db.execute('PRAGMA database_list').fetchone()
    except sqlite3.Error:
        return None
    return Path(row[2]) if row and row[2] else None


def _meta(conn):
    try:
        row = conn.execute("SELECT payload FROM blobs WHERE name='meta'").fetchone()
        value = json.loads(row[0]) if row else None
    except (sqlite3.Error, ValueError, TypeError):
        return None
    return value if isinstance(value, dict) else None


def _blob(conn, name):
    """行数据用 marshal（同进程同版本写入/读取，加载约为 JSON 的三分之一）；
    旧快照或损坏时退回 JSON，仍解析不了就当未命中。"""
    row = conn.execute('SELECT payload FROM blobs WHERE name=?', (name,)).fetchone()
    if row is None:
        return None
    raw = zlib.decompress(row[0])
    if raw[:1] == b'[' or raw[:1] == b'{':
        return json.loads(raw.decode('utf8'))
    return marshal.loads(raw)


def status(database, name=FILE_NAME):
    """给运维看的快照状态；文件缺失或损坏时返回 None。"""
    target = path(database, name)
    if not target.is_file():
        return None
    conn = None
    try:
        conn = _readonly(target)
        meta = _meta(conn)
    except (sqlite3.Error, OSError):
        return None
    finally:
        if conn is not None:
            conn.close()
    if not meta:
        return None
    incremental_ready = bool(
        meta.get('incremental_version') == INCREMENTAL_VERSION
        and isinstance(meta.get('views_rowid'), int) and meta.get('views_rowid') > 0
        and isinstance(meta.get('games_rowid'), int) and meta.get('games_rowid') > 0
        and meta.get('quality_excluded') is not None
        and ('200' not in (meta.get('scope') or ()) or bool(meta.get('top200_members'))))
    return dict(built_at=meta.get('built_at'), scope=meta.get('scope'),
                internal_only=meta.get('internal_only'), views=meta.get('views'),
                build_seconds=meta.get('build_seconds'), revision=meta.get('revision'),
                bytes=target.stat().st_size,
                quality_enabled=meta.get('quality_enabled'),
                has_card_sets=meta.get('has_card_sets'),
                incremental_version=meta.get('incremental_version'),
                incremental_ready=incremental_ready)


def age_seconds(database, now, name=FILE_NAME):
    """最近一次成功发布的年龄；读不到返回 None。"""
    state = status(database, name)
    built = state.get('built_at') if state else None
    if not isinstance(built, (int, float)):
        return None
    age = now - float(built)
    return age if age >= 0 else None


def publish(database, payload, name=FILE_NAME):
    """整份原子替换：新版本完整写完后才 rename，读取方只会看到一份完整文件。"""
    target = path(database, name)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + '.tmp')
    tmp.unlink(missing_ok=True)
    meta = dict(payload['meta'])
    meta['version'] = VERSION
    meta['python'] = list(sys.version_info[:2])
    rows = zlib.compress(marshal.dumps(payload['rows']), 6)
    opponents = payload.get('opponents')
    blobs = [('meta', json.dumps(meta, ensure_ascii=False).encode('utf8')), ('rows', rows)]
    if opponents is not None:
        blobs.append(('opponents', zlib.compress(marshal.dumps(opponents), 6)))
    if payload.get('card_sets') is not None:
        blobs.append(('card_sets', zlib.compress(marshal.dumps(payload['card_sets']), 6)))
    conn = sqlite3.connect(str(tmp), timeout=10.0)
    try:
        conn.execute('PRAGMA journal_mode=DELETE')
        conn.execute('CREATE TABLE blobs(name TEXT PRIMARY KEY, payload BLOB NOT NULL)')
        conn.executemany('INSERT INTO blobs VALUES(?,?)', blobs)
        conn.commit()
    finally:
        conn.close()
    os.chmod(tmp, 0o600)
    if '200' in meta.get('scope', ()):
        from .statistics_rank_scope import membership_matches
        if not membership_matches(database, meta, allow_stale=True):
            tmp.unlink(missing_ok=True)
            raise ValueError('rank_membership_changed_before_publish')
    # POSIX 下 rename 可以直接覆盖被打开的文件；Windows 上会短暂占用，重试两次即可。
    for attempt in (0, 1, 2):
        try:
            os.replace(tmp, target)
            break
        except PermissionError:
            if attempt == 2:
                raise
            import time as _time
            _time.sleep(0.1)
    return status(database, name)


def _live_state(db, now):
    """名册与分类修订是快照有效性的锚点。"""
    from .top100 import snapshot
    roster = snapshot(db, now)
    revision = db.execute(
        'SELECT revision FROM stat_classification_state WHERE singleton=1').fetchone()[0]
    return roster, revision


def _anchors(db, now):
    """口径锚点：全部是单行/小表读取，热态不到 1 毫秒，可以放在每个请求里。

    revision 只应随“新构筑首次命名”推进；stat_builds 只插入不更新，新构筑命名时 MAX(rowid) 同时增大。
    因此 revision 增量一旦超过 rowid 增量，就说明有已有构筑被改名或清空（assign 改旧名字不插行）。
    """
    from .top100 import snapshot
    from .statistics_rank_scope import membership_version
    roster = snapshot(db, now)
    revision = db.execute(
        'SELECT revision FROM stat_classification_state WHERE singleton=1').fetchone()[0]
    builds_rowid = db.execute('SELECT COALESCE(MAX(rowid),0) FROM stat_builds').fetchone()[0]
    exclusions = db.execute('SELECT COUNT(*) FROM stat_exclusions').fetchone()[0]
    members = tuple(sorted(str(m.get('player') or '') for m in roster.get('members') or ()))
    return dict(roster=roster, revision=int(revision or 0), builds_rowid=int(builds_rowid or 0),
                exclusions=int(exclusions or 0), roster_members=members,
                rank_membership_version=membership_version(db, now))


def _drift(meta, anchors, catalog, *, allow_stale=False):
    """返回跨修订复用的依据；不能复用返回 None。

    只放行“新增对局带来的一切变化”，其余口径变化一律回原路径。
    """
    built_rev = meta.get('revision')
    built_rowid = meta.get('builds_rowid')
    # 旧快照没有锚点（v2 及更早）：不猜，按未命中处理，等下一轮刷新重建。
    if not isinstance(built_rev, int) or not isinstance(built_rowid, int):
        return None
    if anchors['revision'] < built_rev or anchors['builds_rowid'] < built_rowid:
        return None
    new_builds = anchors['builds_rowid'] - built_rowid
    revision_delta = anchors['revision'] - built_rev
    if revision_delta > new_builds:
        return None                                  # 已有构筑被改名/清空
    if anchors['exclusions'] != meta.get('exclusions'):
        return None                                  # 删档/排除判定变化
    if not allow_stale and tuple(meta.get('roster_members') or ()) != anchors['roster_members']:
        return None                                  # 前 100 成员变化
    if not allow_stale and '200' in meta.get('scope', ()) and meta.get('rank_membership_version') != anchors['rank_membership_version']:
        return None
    if catalog is None:
        return None
    if meta.get('catalog_revision') != catalog.get('revision'):
        return None                                  # 系列目录变化：标签口径不可比
    if meta.get('catalog_status') != catalog.get('status'):
        return None
    return dict(revision_delta=revision_delta, new_builds=new_builds)


def _quality_enabled(database=None):
    try:
        from . import statistics_quality
        return bool(statistics_quality.enabled(database))
    except Exception:
        return False


def _load_from(db, now, filters, catalog=None, name=FILE_NAME, *, metadata_only=False,
               allow_stale=False, include_card_sets=True):
    """返回快照内容或 None；任何不兼容都当作未命中，绝不混用两个口径。"""
    from .statistics_rank_scope import current
    from .web_perf_metrics import add_metric
    def reject(reason):
        add_metric('eligible_snapshot_miss_' + reason, 1)
        return None
    database = _database_file(db)
    if database is None:
        return reject('database')
    target = path(database, name)
    if not target.is_file():
        return reject('missing_file')
    try:
        conn = _readonly(target)
    except (sqlite3.Error, OSError):
        return reject('open')
    try:
        meta = _meta(conn)
        if not meta or meta.get('version') != VERSION:
            return reject('format')
        # marshal 的格式随解释器版本变化；Python 升级后先回原路径，等下一轮刷新重写。
        if list(meta.get('python') or ()) != list(sys.version_info[:2]):
            return reject('python')
        built = meta.get('built_at')
        if not isinstance(built, (int, float)):
            return reject('built_time')
        age = now - built
        if not 0 <= age <= MAX_AGE:
            return reject('age')
        scope = current()
        expected = [scope['own'], scope['opponent']] if scope else list(DEFAULT_SCOPE)
        built_scope = list(meta.get('scope') or ())
        want_internal = bool(filters.internal_only)
        built_internal = bool(meta.get('internal_only'))
        derived_internal = False
        derived_rank = False
        if built_internal:
            # 专为内战构建的快照只有内战行：可服务内战与 100:100，不能服务 100:all。
            if expected == ['100', '100'] and built_scope in (['100', 'all'], ['100', '100']):
                pass
            elif want_internal and expected == built_scope:
                pass
            else:
                return reject('internal_scope')
        elif expected == built_scope and not want_internal:
            pass
        elif built_scope == ['200', '200'] and _covered_by_rank200(expected, want_internal):
            if want_internal and not meta.get('roster_available'):
                return reject('availability')
            derived_rank = True
        elif (built_scope == list(DEFAULT_SCOPE) and expected[0] == '100'
              and (want_internal or expected[1] == '100')):
            # 100:all 快照里同局双方都在前 100 时两行都在：
            # 内战（internal_only）与 100:100（对手也限前 100）都能按 digest 在内存里派生。
            derived_internal = True
        else:
            return reject('scope')

        if getattr(filters, 'scope', 'default') != 'default':
            return reject('business_scope')
        if meta.get('quality_enabled') is not _quality_enabled(database):
            return reject('quality')
        anchors = _anchors(db, now)
        roster = anchors['roster']
        if not allow_stale and bool(roster.get('available')) != bool(meta.get('roster_available')):
            return reject('availability')
        drift = _drift(meta, anchors, catalog, allow_stale=allow_stale)
        if drift is None:
            return reject('drift')
        if allow_stale:
            from .statistics_rank_scope import membership_matches
            if '200' in built_scope and not membership_matches(database, meta, now, allow_stale=True):
                return reject('membership')
            names = meta.get('roster_members')
            if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
                return reject('roster')
            # Derive narrower scopes from this snapshot's members, never today's list.
            if (tuple(names) != anchors['roster_members'] or
                    bool(roster.get('available')) != bool(meta.get('roster_available'))):
                roster = dict(roster, members=[dict(player=n, rank=None, points=None) for n in names],
                              version=None, updated_at=meta.get('roster_updated_at'),
                              available=bool(meta.get('roster_available')), stale=True)
        if metadata_only:
            return meta
        rows = _blob(conn, 'rows')
        opponents = _blob(conn, 'opponents') if meta.get('has_opponents') else None
        card_sets = _blob(conn, 'card_sets') if include_card_sets and meta.get('has_card_sets') else None
    except (sqlite3.Error, ValueError, TypeError, OSError, EOFError, zlib.error):
        return reject('decode')
    finally:
        conn.close()
    if not isinstance(rows, list):
        return reject('rows')
    # 保留期在两次刷新之间会前进：按扫描时的 now 再过滤一次，语义与原 SQL 一致。
    kept = [row for row in rows
            if isinstance(row, dict) and float(row.get('expires_at') or 0.0) > now]
    # JSON 把元组写成列表；observed_match_players 在原函数里是元组，这里还原成同类型。
    # series 在原函数里本来就是列表，保持不动。
    for row in kept:
        pair = row.get('observed_match_players')
        if isinstance(pair, list):
            row['observed_match_players'] = tuple(pair)
    dropped = len(rows) - len(kept)
    diagnostics = meta.get('diagnostics')
    if dropped and isinstance(diagnostics, dict):
        diagnostics = dict(diagnostics)
        for key in ('after_scope_and_internal_views', 'after_game_no_filter_views'):
            if isinstance(diagnostics.get(key), int):
                diagnostics[key] = max(0, diagnostics[key] - dropped)
    if derived_rank:
        members = {member['player'] for member in roster['members']}
        if expected[0] == '100':
            kept = [row for row in kept if row['player'] in members]
        if expected[1] == '100' and kept:
            if not isinstance(opponents, dict):
                return reject('opponents')
            selected = []
            for row in kept:
                pair = opponents.get(row['digest'])
                if not isinstance(pair, (tuple, list)) or any(
                        not isinstance(other, dict) or not isinstance(other.get('player'), str)
                        for other in pair):
                    return reject('opponents')
                others = [other['player'] for other in pair if other['player'] != row['player']]
                if len(others) != 1:
                    return reject('opponents')
                if others[0] in members:
                    selected.append(row)
            kept = selected
        add_metric('eligible_derived_top200', 1)
        diagnostics = {'after_game_no_filter_views': len(kept)}
    if derived_internal and kept:
        players = {}
        for row in kept:
            players.setdefault(row['digest'], set()).add(row['player'])
        kept = [row for row in kept if len(players.get(row['digest'], ())) >= 2]
        # 100:all 快照没有“内战/100:100 在 game_no 之前”的计数；只保留能确证的一项，
        # 其余诊断计数不回填，避免把 100:all 的数字冒充成派生范围的数字。
        diagnostics = {'after_game_no_filter_views': len(kept)}
    return dict(rows=kept, meta=meta, roster=roster, opponents=opponents, card_sets=card_sets,
                diagnostics=diagnostics if isinstance(diagnostics, dict) else {},
                stale=(age > FRESH_AGE or tuple(meta.get('roster_members') or ()) != anchors['roster_members']
                       or meta.get('rank_membership_version') != anchors['rank_membership_version']),
                age=age, built_at=float(built),
                derived=derived_internal or derived_rank, drift=drift)


def scope_name(scope, internal_only=False):
    """One existing-format snapshot per genuinely different population."""
    if internal_only:
        return CIVIL_FILE_NAME
    if tuple(scope) == DEFAULT_SCOPE:
        return FILE_NAME
    return 'eligible-views-%s-%s.sqlite3' % tuple(scope)


def _covered_by_rank200(scope, internal_only):
    # parse_ranges resolves the explicit internal flag to exactly 100:100.
    # Unscoped legacy internal callers retain their existing fallback.
    if internal_only:
        return tuple(scope) == ('100', '100')
    return all(value in ('100', '200') for value in scope)


def _load(db, now, filters, catalog=None, *, allow_stale=False, include_card_sets=True):
    """内战请求先读 200 专用快照；不兼容再回退到 100:all 快照（派生逻辑不变）。"""
    from .statistics_rank_scope import current
    scope = current()
    ranges = (scope['own'], scope['opponent']) if scope else DEFAULT_SCOPE
    internal = bool(getattr(filters, 'internal_only', False))
    def read(name):
        return _load_from(db, now, filters, catalog, name, allow_stale=allow_stale,
                          include_card_sets=include_card_sets)
    if _covered_by_rank200(ranges, internal):
        result = read(RANK200_FILE_NAME)
        if result is not None:
            return result
    exact = scope_name(ranges, internal)
    if exact != RANK200_FILE_NAME:
        result = read(exact)
        if result is not None:
            return result
    if exact == FILE_NAME:
        return None
    return read(FILE_NAME)


def report_basis(db, replay_root, now, filters, catalog, *, allow_stale=True, build_missing=False,
                 include_card_sets=True):
    """报表/额外卡统计的共用入口：命中返回与 eligible_views 同构的 basis，否则 None。

    未命中一律回原路径，不返回半份结果，也不在请求里触发全量重算。
    命中的旧快照（超过 FRESH_AGE 但在 MAX_AGE 内）带 `snapshot` 元信息，
    调用方据此在结果里标注数据时间。
    """
    loaded = _load(db, now, filters, catalog, allow_stale=allow_stale, include_card_sets=include_card_sets)
    if build_missing:
        from .statistics_rank_scope import current
        current_scope = current()
        scope = (current_scope['own'], current_scope['opponent']) if current_scope else DEFAULT_SCOPE
        internal = bool(filters.internal_only)
        # Top-200 snapshots keep their existing timer. Other populations are
        # materialized only by an already accepted query worker, then reused.
        covered = _covered_by_rank200(scope, internal) and (
            not internal or (loaded is not None and loaded['meta'].get('scope') == ['200', '200']))
        needs_build = loaded is None or (not covered and loaded['age'] > FRESH_AGE)
        if needs_build:
            reason = resource_state('request')
            if reason is not None and loaded is None:
                raise ResourceBusy(reason)
            if reason is None:
                database = _database_file(db)
                if database is not None:
                    lock_path = database.parent / 'cache' / 'eligible-snapshot.lock'
                    lock_path.parent.mkdir(parents=True, exist_ok=True)
                    with lock_path.open('a') as guard:
                        try:
                            if os.name != 'nt':
                                import fcntl
                                fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        except BlockingIOError:
                            if loaded is None:
                                raise ResourceBusy('eligible_snapshot_busy')
                        else:
                            latest = _load(db, now, filters, catalog, allow_stale=allow_stale,
                                           include_card_sets=include_card_sets)
                            if latest is not None and latest['age'] <= FRESH_AGE:
                                loaded = latest
                            else:
                                payload = build(db, replay_root, now, scope=scope, internal_only=internal)
                                try:
                                    publish(database, payload, scope_name(scope, internal))
                                except (OSError, sqlite3.Error):
                                    from .web_perf_metrics import add_metric
                                    add_metric('eligible_snapshot_publish_failed', 1)
                                # The complete computed payload is usable even
                                # if cache publication failed. Do not scan again
                                # or decode a second full copy immediately.
                                loaded = dict(payload, roster=_live_state(db, now)[0],
                                              built_at=payload['meta']['built_at'], age=0.0,
                                              diagnostics=payload['meta']['diagnostics'],
                                              stale=False, derived=False,
                                              drift=dict(revision_delta=0, new_builds=0))
    if loaded is None:
        return None
    from .statistics_rank_scope import current
    scope = current()
    if scope is not None:
        scope['rank_membership_version'] = loaded['meta'].get('rank_membership_version')
    if scope is not None and (scope['own'], scope['opponent']) != ('100', '100'):
        scope['unknown'].update(loaded['meta'].get('rank_unknown', ()))
        scope['pending'].update(loaded['meta'].get('rank_pending', ()))
    from .card_series import SEMANTICS
    basis = dict(roster=loaded['roster'],
                 classification_revision=meta_get(loaded['meta'], 'revision'),
                 views=loaded['rows'], diagnostics=loaded['diagnostics'],
                 series_reference=dict(status=catalog['status'],
                                       revision=catalog['revision'],
                                       semantics=SEMANTICS))
    basis['snapshot'] = dict(built_at=loaded['built_at'], age=round(loaded['age'], 1),
                             stale=loaded['stale'],
                             derived=loaded['derived'],
                             revision_delta=loaded['drift']['revision_delta'],
                             new_builds=loaded['drift']['new_builds'])
    if loaded.get('opponents'):
        basis['opponents'] = loaded['opponents']
    if include_card_sets and isinstance(loaded.get('card_sets'), dict):
        basis['card_sets'] = loaded['card_sets']
    return basis


def meta_get(meta, key, default=None):
    return meta.get(key, default) if isinstance(meta, dict) else default


def extra_fact_rows(db, keys, *, positive_only=False):
    """Use the existing (digest,player,partition,code) key for absent views only."""
    ordered = sorted(keys)
    for start in range(0,len(ordered),200):
        chunk = ordered[start:start+200]
        marks = ','.join('(?,?)' for _ in chunk)
        positive = ' AND (f.appeared=1 OR f.used=1)' if positive_only else ''
        yield from db.execute(
            f'WITH wanted(d,p) AS (VALUES {marks}) '
            'SELECT f.digest,f.player,f.code,f.appeared,f.used '
            'FROM wanted w CROSS JOIN stat_card_facts f ON f.digest=w.d AND f.player=w.p '
            "AND f.partition='extra'" + positive,
            [value for pair in chunk for value in pair])


def _extra_card_sets(db, rows, previous=None, limit=512):
    """Fill extra-deck facts in bounded batches in the existing snapshot.

    Per-game fact revisions invalidate only changed entries. Explicit 0 and
    NULL are retained, and an empty complete view is distinct from a missing one.
    """
    import time
    keys = {(r['digest'], r['player']) for r in rows}
    previous = previous or {}
    # Validate retained entries and this batch only. The unselected tail has
    # no prior facts to invalidate, so it needs no revision lookup yet.
    retained = keys.intersection(previous)
    fresh = sorted(keys - retained)[:limit]
    digests = sorted({d for d, _ in retained} | {d for d,_ in fresh})
    # Legacy facts without a revision use 0; a later versioned write invalidates
    # that entry exactly as it does in the existing raw-fact cache.
    revisions = {digest: 0 for digest in digests}
    for start in range(0, len(digests), 400):
        chunk = digests[start:start + 400]
        marks = ','.join('?' for _ in chunk)
        revisions.update(db.execute('SELECT digest,revision FROM stat_fact_revisions '
                                    'WHERE digest IN (' + marks + ')', chunk))
    verified_at = time.time()
    extra = {key: dict(value, at=verified_at) for key, value in (previous or {}).items()
             if key in keys and isinstance(value, dict)
             and key[0] in revisions and value.get('revision') == revisions[key[0]]}
    pending = (sorted(retained - extra.keys()) + fresh)[:limit]
    records = {key: [] for key in pending}
    for digest,player,code,appeared,used in extra_fact_rows(db,pending):
        records[digest,player].append((int(code),appeared,used))
    at = time.time()
    for key in pending:
        extra[key] = dict(revision=revisions[key[0]], at=at, rows=records[key])
    return extra


def _retain_visited_extra(db, rows):
    """Carry only unchanged facts through an on-demand refresh of the same scope."""
    from contextlib import closing
    database = _database_file(db)
    if not database or not path(database, FILE_NAME).is_file():
        return None
    try:
        with closing(_readonly(path(database, FILE_NAME))) as src:
            meta = _meta(src) or {}
            if (not meta.get('has_card_sets') or meta.get('version') != VERSION
                    or meta.get('python') != list(sys.version_info[:2])
                    or meta.get('scope') != list(DEFAULT_SCOPE) or meta.get('internal_only')
                    or meta.get('quality_enabled') is not _quality_enabled(database)):
                return None
            previous = _blob(src, 'card_sets')
        if not isinstance(previous, dict):
            return None
        wanted = {r['build'] for r in rows}
        return dict(views={}, builds={b: v for b,v in previous.get('builds', {}).items() if b in wanted},
                    extra=_extra_card_sets(db, rows, previous.get('extra'), limit=0))
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, EOFError, zlib.error):
        return None


def refresh_visited_extra(database, now, stop, limit=512):
    """Supplement only an already materialized 100:all population under eligible-snapshot.lock.

    Retain the exact rows, names, membership and original acquisition time. A missing
    fact revision invalidates that view for the next batch; readers check coverage.
    """
    import shutil
    from contextlib import closing
    target = path(database, FILE_NAME)
    if not target.is_file() or stop():
        return None
    stamp = target.stat()
    with closing(_readonly(target)) as src:
        meta = _meta(src) or {}
        if (meta.get('version') != VERSION or meta.get('python') != list(sys.version_info[:2])
                or meta.get('scope') != list(DEFAULT_SCOPE) or meta.get('internal_only')
                or meta.get('quality_enabled') is not _quality_enabled(database)
                or not 0 <= now - float(meta.get('built_at') or 0) <= MAX_AGE):
            return None
        rows = _blob(src, 'rows')
        cached = _blob(src, 'card_sets') if meta.get('has_card_sets') else {}
    if not isinstance(rows, list) or not isinstance(cached, dict) or stop():
        return None
    alive = [r for r in rows if r.get('expires_at', 0) > now]
    previous = cached.get('extra') or {}
    if not alive:
        return None
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + '?mode=ro',
                                 uri=True, timeout=0)) as db:
        db.execute('BEGIN')
        db.set_progress_handler(lambda: int(bool(stop())), 20000)
        extra = _extra_card_sets(db, alive, previous, limit=limit)
        builds = dict(cached.get('builds') or {})
        wanted = {r['build'] for r in alive}
        pending = sorted(wanted - builds.keys())[:limit]
        for start in range(0, len(pending), 400):
            chunk = pending[start:start + 400]
            marks = ','.join('?' for _ in chunk)
            builds.update(db.execute('SELECT build,data FROM stat_build_card_sets '
                                     'WHERE build IN (' + marks + ')', chunk))
    info = dict(views=len(alive), covered=len(extra), builds=len(wanted.intersection(builds)),
                required_builds=len(wanted), built_at=meta['built_at'])
    if (len(builds) == len(cached.get('builds', {})) and extra.keys() == previous.keys() and
            all(v['revision'] == previous[k]['revision'] for k,v in extra.items())):
        return dict(info, changed=False)
    if stop():
        return None
    cached.update(extra=extra, builds={b: builds[b] for b in wanted if b in builds})
    cached.setdefault('views', {})
    meta['has_card_sets'] = True
    blob = zlib.compress(marshal.dumps(cached), 3)
    if stop():
        return None
    # Preserve the original compressed population and opponents byte-for-byte.
    tmp = target.with_name(target.name + '.tmp')
    try:
        tmp.unlink(missing_ok=True)
        tmp.touch(mode=0o600, exist_ok=False)
        shutil.copyfile(target, tmp)
        with closing(sqlite3.connect(str(tmp))) as dest:
            dest.execute("INSERT OR REPLACE INTO blobs(name,payload) VALUES('card_sets',?)", (blob,))
            dest.execute("UPDATE blobs SET payload=? WHERE name='meta'",
                         (json.dumps(meta,ensure_ascii=False).encode('utf8'),))
            dest.commit()
        current = target.stat()
        if stop() or (current.st_ino, current.st_mtime_ns) != (stamp.st_ino, stamp.st_mtime_ns):
            return None
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)
    return dict(info, changed=True)


def _card_sets(db, rows, *, include_extra=True):
    """Copy existing compact card facts for the retained views and builds."""
    keys = {(row['digest'], row['player']) for row in rows}
    digests = list({digest for digest, _ in keys})
    builds = list({row['build'] for row in rows})
    views = {}
    cards = {}
    try:
        for start in range(0, len(digests), 400):
            chunk = digests[start:start + 400]
            marks = ','.join('?' for _ in chunk)
            for digest, player, data in db.execute(
                    'SELECT digest,player,data FROM stat_view_card_sets '
                    'WHERE digest IN (' + marks + ')', chunk):
                if (digest, player) in keys and data:
                    views[digest, player] = bytes(data)
        for start in range(0, len(builds), 400):
            chunk = builds[start:start + 400]
            marks = ','.join('?' for _ in chunk)
            for build, data in db.execute(
                    'SELECT build,data FROM stat_build_card_sets '
                    'WHERE build IN (' + marks + ')', chunk):
                cards[build] = bytes(data)
    except sqlite3.OperationalError as exc:
        if 'no such table' in str(exc):
            return None
        raise
    return dict(views=views, builds=cards, extra=_extra_card_sets(db, rows) if include_extra else {})


def _top200_players(db, now, roster):
    """与 membership_version 同源的当前前 200 集合，用于增量补入新进榜玩家。"""
    from .statistics_rank_scope import RANK_MAX_AGE, stored_ranks
    members = {str(item.get('player') or '').strip()
               for item in roster.get('members') or () if item.get('player')}
    try:
        ranks = stored_ranks(db, now, max_age=RANK_MAX_AGE)
    except (OSError, sqlite3.Error, ValueError, TypeError):
        ranks = {}
    members |= {str(name).strip() for name, (rank, _) in ranks.items()
                if isinstance(rank, int) and 0 < rank <= 200}
    return members


def _quality_excluded(db):
    """当前质量过滤排除的 digest；增量据此移除新排除、补回恢复的 digest。"""
    try:
        from . import statistics_quality
        if not statistics_quality.enabled(db):
            return []
        return sorted(statistics_quality.excluded_digests(db))
    except Exception:
        return None


class IncrementalFallback(RuntimeError):
    """增量前置条件不满足；调用方回退全量构建。"""


def build(db, replay_root, now, scope=DEFAULT_SCOPE, internal_only=False):
    """跑一次真实的 eligible_views 并组装快照；失败抛异常，不写盘。"""
    import time
    from .statistics_rank_scope import population_scope, membership_version
    from .top100 import eligible_views

    started = time.monotonic()
    with population_scope(scope[0], scope[1]) as ranks:
        from .card_series import reference, annotate
        catalog = reference(db)
        basis = eligible_views(db, replay_root, now, internal_only, 'default', catalog,
                               annotate_series=False, with_diagnostics=False, reuse_context=True)
        rows = basis['views']
        rank_version = ranks.get('rank_membership_version') or membership_version(db, now)
        # Resolve eligibility first, then annotate only retained builds. Match
        # inheritance can change classification_source, so series annotation
        # must still receive the observed build's original source and status.
        builds = list({row['build'] for row in rows})
        original = {}
        for start in range(0, len(builds), 400):
            chunk = builds[start:start + 400]
            marks = ','.join('?' for _ in chunk)
            original.update((build, (source, status)) for build, source, status in db.execute(
                'SELECT fingerprint,classification_source,series_status FROM stat_builds '
                'WHERE fingerprint IN (' + marks + ')', chunk))
        annotations = [
            dict(row, classification_source=original[row['build']][0],
                 series_status=original[row['build']][1]) for row in rows]
        annotate(db, annotations, catalog)
        for row, annotation in zip(rows, annotations):
            for key in ('series', 'series_status', 'series_origin', 'series_membership'):
                row[key] = annotation[key]
        from .statistics_match_identity import inherit_first_game_types
        inherit_first_game_types(db, rows, context=basis['identity'])
    roster, revision = _live_state(db, now)
    anchors = _anchors(db, now)
    diagnostics = dict(basis.get('diagnostics') or {})
    opponents = _opponents(db, rows, catalog)
    card_sets = _card_sets(db, rows) if scope == ('200', '200') and not internal_only else None
    if tuple(scope) == DEFAULT_SCOPE and not internal_only:
        card_sets = _retain_visited_extra(db, rows)
    views_rowid = int(db.execute('SELECT COALESCE(MAX(rowid),0) FROM stat_views').fetchone()[0])
    games_rowid = int(db.execute('SELECT COALESCE(MAX(rowid),0) FROM stat_games').fetchone()[0])
    top200_members = sorted(_top200_players(db, now, roster)) if '200' in scope else []
    quality_excluded = _quality_excluded(db)
    meta = dict(built_at=float(now), scope=[scope[0], scope[1]],
                internal_only=bool(internal_only), revision=revision,
                rank_membership_version=rank_version,
                builds_rowid=anchors['builds_rowid'], exclusions=anchors['exclusions'],
                roster_members=list(anchors['roster_members']),
                catalog_revision=catalog.get('revision'), catalog_status=catalog.get('status'),
                roster_updated_at=roster.get('updated_at'),
                roster_available=bool(roster.get('available')),
                quality_enabled=_quality_enabled(), diagnostics=diagnostics,
                views=len(rows),
                build_seconds=round(time.monotonic() - started, 2),
                source_max_recorded=max((row.get('recorded_at') or 0.0) for row in rows) if rows else None,
                rank_unknown=sorted(ranks['unknown']), rank_pending=sorted(ranks['pending']),
                has_card_sets=card_sets is not None,
                has_opponents=bool(opponents),
                incremental_version=INCREMENTAL_VERSION,
                views_rowid=views_rowid, games_rowid=games_rowid,
                top200_members=top200_members, quality_excluded=quality_excluded)
    return dict(meta=meta, rows=rows, opponents=opponents, card_sets=card_sets)


def _view_signature(row):
    return (str(row.get('player') or ''), str(row.get('build') or ''),
            str(row.get('outcome') or ''), row.get('first_player'),
            int(row.get('usage_complete') or 0), int(row.get('draw_complete') or 0),
            int(row.get('report_version') or 0))


def _changed_digests(db, previous_by_digest):
    """快照行与当前 stat_views 逐字段比较；新增同场视角、结果/构筑变化都会命中。"""
    changed = set()
    digests = list(previous_by_digest)
    for start in range(0, len(digests), 400):
        chunk = digests[start:start + 400]
        marks = ','.join('?' for _ in chunk)
        current = {}
        for row in db.execute(
                'SELECT digest,player,build,outcome,first_player,usage_complete,draw_complete,report_version '
                'FROM stat_views WHERE digest IN (%s)' % marks, chunk):
            current.setdefault(row['digest'], {})[row['player']] = _view_signature(dict(row))
        for digest in chunk:
            old = {row['player']: _view_signature(row) for row in previous_by_digest[digest]}
            if old != current.get(digest, {}):
                changed.add(digest)
    return changed


def _annotate_rows(db, rows, catalog, identity):
    """对增量重建的行执行与全量 build 相同的系列标注与首局继承。"""
    from .card_series import annotate
    from .statistics_match_identity import inherit_first_game_types
    builds = list({row['build'] for row in rows})
    original = {}
    for start in range(0, len(builds), 400):
        chunk = builds[start:start + 400]
        marks = ','.join('?' for _ in chunk)
        original.update((build, (source, status)) for build, source, status in db.execute(
            'SELECT fingerprint,classification_source,series_status FROM stat_builds '
            'WHERE fingerprint IN (' + marks + ')', chunk))
    annotations = []
    for row in rows:
        source, status = original.get(row['build'], (row.get('classification_source'), row.get('series_status')))
        annotations.append(dict(row, classification_source=source, series_status=status))
    annotate(db, annotations, catalog)
    for row, annotation in zip(rows, annotations):
        for key in ('series', 'series_status', 'series_origin', 'series_membership'):
            row[key] = annotation[key]
    inherit_first_game_types(db, rows, context=identity)


def _plausible_digests(db, digests, scope, top100, top200):
    """只保留在给定范围下有可能出视角的 digest，避免把全库新局都塞进增量。"""
    if not digests:
        return set()
    if tuple(scope) == ('all', 'all'):
        return set(digests)
    values = sorted(digests)
    players = {}
    for start in range(0, len(values), 400):
        chunk = values[start:start + 400]
        marks = ','.join('?' for _ in chunk)
        for row in db.execute(
                'SELECT digest,player FROM stat_views WHERE digest IN (%s)' % marks, chunk):
            players.setdefault(row['digest'], set()).add(row['player'])

    def accept(name, value):
        if value == 'all':
            return True
        if value == '100':
            return name in top100
        return name in top200

    result = set()
    for digest in values:
        group = players.get(digest) or set()
        if not group:
            continue
        if any(accept(own, scope[0]) and accept(opponent, scope[1])
               for own in group for opponent in group if own != opponent):
            result.add(digest)
        elif scope[1] == 'all' and any(accept(own, scope[0]) for own in group):
            result.add(digest)
    return result


def _pairs_for(rows, opponents, identity):
    pairs = {}
    for row in rows:
        pairs.setdefault(row['digest'], set()).add(row['player'])
    for digest, items in (opponents or {}).items():
        for item in items:
            if isinstance(item, dict) and item.get('player'):
                pairs.setdefault(digest, set()).add(item['player'])
    if identity and isinstance(identity.get('pairs'), dict):
        for digest, players in identity['pairs'].items():
            pairs.setdefault(digest, set()).update(players)
    return pairs


def build_incremental(db, replay_root, now, scope=DEFAULT_SCOPE, internal_only=False, name=FILE_NAME):
    """按水位合并新增/变化/删除行；不能安全增量时抛 IncrementalFallback。"""
    import time
    from .card_series import reference
    from .card_statistics import Filters
    from .statistics_rank_scope import filter_rows, population_scope
    from .top100 import eligible_views

    started = time.monotonic()
    with population_scope(scope[0], scope[1]) as ranks:
        catalog = reference(db)
        previous = _load_from(db, now, Filters(internal_only=bool(internal_only)),
                              catalog, name, allow_stale=True)
        if previous is None:
            raise IncrementalFallback('no_previous')
        meta = previous['meta']
        if int(meta.get('incremental_version') or 0) != INCREMENTAL_VERSION:
            raise IncrementalFallback('old_meta')
        if list(meta.get('scope') or []) != [scope[0], scope[1]] or bool(meta.get('internal_only')) != bool(internal_only):
            raise IncrementalFallback('scope_changed')
        anchors = _anchors(db, now)
        if not anchors['roster'].get('available') or not meta.get('roster_available'):
            raise IncrementalFallback('roster_unavailable')
        if _drift(meta, anchors, catalog, allow_stale=True) is None:
            raise IncrementalFallback('hard_drift')
        previous_excluded = meta.get('quality_excluded')
        if previous_excluded is None:
            raise IncrementalFallback('old_quality')
        current_excluded = _quality_excluded(db)
        if current_excluded is None:
            raise IncrementalFallback('quality_unavailable')
        previous_excluded = set(previous_excluded)
        current_excluded = set(current_excluded)
        newly_excluded = current_excluded - previous_excluded
        newly_included = previous_excluded - current_excluded
        last_views = int(meta.get('views_rowid') or 0)
        if last_views <= 0:
            raise IncrementalFallback('no_views_watermark')
        previous_top200 = set(meta.get('top200_members') or ())
        if '200' in scope and not previous_top200:
            raise IncrementalFallback('no_top200_members')

        previous_rows = previous['rows']
        previous_by_digest = {}
        for row in previous_rows:
            previous_by_digest.setdefault(row['digest'], []).append(row)
        previous_digests = set(previous_by_digest)

        current_digests = {row[0] for row in db.execute(
            'SELECT DISTINCT digest FROM stat_games WHERE expires_at>?', (float(now),))}
        deleted = (previous_digests - current_digests) | newly_excluded
        last_games = int(meta.get('games_rowid') or 0)
        if last_games <= 0:
            raise IncrementalFallback('no_games_watermark')
        new_view_digests = {row[0] for row in db.execute(
            'SELECT DISTINCT digest FROM stat_views WHERE rowid>?', (last_views,))}
        new_game_digests = {row[0] for row in db.execute(
            'SELECT digest FROM stat_games WHERE rowid>?', (last_games,))}
        changed = _changed_digests(db, previous_by_digest) - deleted

        current_top100 = set(anchors['roster_members'])
        previous_top100 = set(meta.get('roster_members') or ())
        current_top200 = _top200_players(db, now, anchors['roster']) if '200' in scope else set()
        new_players = current_top100 - previous_top100
        if '200' in scope:
            new_players |= current_top200 - previous_top200
        player_digests = set()
        values = sorted(new_players)
        for start in range(0, len(values), 400):
            chunk = values[start:start + 400]
            marks = ','.join('?' for _ in chunk)
            for row in db.execute(
                    'SELECT DISTINCT digest FROM stat_views WHERE player IN (%s)' % marks, chunk):
                player_digests.add(row['digest'])

        candidates = (new_view_digests | new_game_digests
                      | newly_included | player_digests)
        candidate_new = _plausible_digests(db, candidates, scope, current_top100, current_top200)
        affected = (candidate_new | changed) & current_digests
        if len(affected) > 800:
            raise IncrementalFallback('too_many_digests')
        new_basis = None
        new_rows = []
        if affected:
            new_basis = eligible_views(db, replay_root, now, internal_only, 'default', catalog,
                                       annotate_series=False, with_diagnostics=False,
                                       reuse_context=True, digests=affected)
            new_rows = new_basis['views']

        merged = [row for row in previous_rows
                  if row['digest'] not in affected and row['digest'] not in deleted]
        by_key = {(row['digest'], row['player']): row for row in merged}
        for row in new_rows:
            by_key[(row['digest'], row['player'])] = row
        merged = list(by_key.values())

        membership_changed = (tuple(meta.get('roster_members') or ()) != tuple(anchors['roster_members'])
                              or meta.get('rank_membership_version') != anchors['rank_membership_version'])
        if membership_changed:
            pairs = _pairs_for(merged, previous.get('opponents'),
                               new_basis.get('identity') if new_basis else None)
            merged = filter_rows(db, merged, anchors['roster'], now, pairs=pairs)

        affected_rows = [row for row in merged if row['digest'] in affected]
        if affected:
            # 首局继承依赖全场身份；对合并后的完整行集重算一次，避免只看到增量行而改变口径。
            from .statistics_match_identity import identity_context
            full_context = identity_context(db, {row['digest'] for row in merged})
            _annotate_rows(db, merged, catalog, full_context)

        final_digests = {row['digest'] for row in merged}
        opponents = dict(previous.get('opponents') or {})
        for digest in affected | deleted | (previous_digests - final_digests):
            opponents.pop(digest, None)
        if affected_rows:
            opponents.update(_opponents(db, affected_rows, catalog))
        opponents = {digest: items for digest, items in opponents.items() if digest in final_digests}

        card_sets = None
        if tuple(scope) == DEFAULT_SCOPE and not internal_only:
            card_sets = _retain_visited_extra(db, merged)
        if scope == ('200', '200') and not internal_only:
            previous_sets = previous.get('card_sets')
            if not isinstance(previous_sets, dict):
                raise IncrementalFallback('old_card_sets')
            new_sets = _card_sets(db, affected_rows, include_extra=False) if affected_rows else {'views': {}, 'builds': {}}
            if new_sets is None:
                raise IncrementalFallback('card_sets_missing')
            views = dict(previous_sets.get('views') or {})
            for key in list(views):
                if key[0] in affected or key[0] not in final_digests:
                    views.pop(key, None)
            views.update(new_sets.get('views') or {})
            builds = dict(previous_sets.get('builds') or {})
            builds.update(new_sets.get('builds') or {})
            needed_builds = {row['build'] for row in merged}
            builds = {build: data for build, data in builds.items() if build in needed_builds}
            card_sets = dict(views=views, builds=builds,
                             extra=_extra_card_sets(db, merged, previous_sets.get('extra')))

        rank_version = ranks.get('rank_membership_version') or anchors['rank_membership_version']
        rank_unknown = sorted(ranks['unknown']) if membership_changed else list(meta.get('rank_unknown') or ())
        rank_pending = sorted(ranks['pending']) if membership_changed else list(meta.get('rank_pending') or ())
        top200_members = (sorted(_top200_players(db, now, anchors['roster']))
                          if '200' in scope else list(meta.get('top200_members') or ()))
        new_meta = dict(meta)
        new_meta.update(
            built_at=float(now), revision=int(anchors['revision']),
            rank_membership_version=rank_version,
            builds_rowid=anchors['builds_rowid'], exclusions=anchors['exclusions'],
            roster_members=list(anchors['roster_members']),
            catalog_revision=catalog.get('revision'), catalog_status=catalog.get('status'),
            roster_updated_at=anchors['roster'].get('updated_at'),
            roster_available=bool(anchors['roster'].get('available')),
            quality_enabled=_quality_enabled(), diagnostics={},
            views=len(merged), build_seconds=round(time.monotonic() - started, 2),
            source_max_recorded=max((row.get('recorded_at') or 0.0) for row in merged) if merged else None,
            rank_unknown=rank_unknown, rank_pending=rank_pending,
            has_card_sets=card_sets is not None, has_opponents=bool(opponents),
            incremental_version=INCREMENTAL_VERSION,
            views_rowid=int(db.execute('SELECT COALESCE(MAX(rowid),0) FROM stat_views').fetchone()[0]),
            games_rowid=int(db.execute('SELECT COALESCE(MAX(rowid),0) FROM stat_games').fetchone()[0]),
            top200_members=top200_members, quality_excluded=sorted(current_excluded))
        return dict(meta=new_meta, rows=merged, opponents=opponents, card_sets=card_sets)


def _opponents(db, rows, catalog):
    """复用报表同一函数，把对手配对结果一起落盘；只保留筛选真正消费的字段。

    读取端命中时直接用这份结果，缺失 digest 仍回原查询，因此不会出现另一套口径。
    """
    if not rows:
        return {}
    from .card_statistics import Filters
    from .statistics_card_report import _report_opponents
    raw = _report_opponents(db, rows, catalog, Filters())
    kept = {}
    for digest, items in raw.items():
        values = []
        for item in items:
            values.append(dict(player=item.get('player'), deck_type=item.get('deck_type'),
                               series=item.get('series')))
        if values:
            kept[digest] = values
    return kept
