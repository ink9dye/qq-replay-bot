#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""低峰预计算前 200 内战卡片统计与矩阵到 data/cache/。

只写 data/cache/card-report-<own>-<opp>.json，不写数据库、不改统计口径。
基础视图参数：seat=all、metric=opening、threshold=1、min=0、sort=rate、
partition=auto、limit=500、四个 phase；任何筛选请求仍走实时计算。
200/200 默认每 45 分钟才重算一次（--heavy-interval），减少单轮 60 秒负载。
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import shutil
import sqlite3
import sys
import time
from pathlib import Path
from contextlib import closing
from heapq import nlargest
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bot import statistics_card_report as card_report  # noqa: E402
from bot import statistics_matrix as matrix_report  # noqa: E402
from bot.card_statistics import Filters  # noqa: E402
from bot.statistics_matrix_cell import publish_cell_basis, query as query_cell  # noqa: E402
from bot.statistics_rank_scope import scoped_query  # noqa: E402

PSI_MAX = 50.0
AVAILABLE_MIN_MB = 300
LOAD_MAX = 3.5
# 2026-11-22 守卫死锁修复：生产 io PSI 长期 50–80，正常阈值永远过不去，
# 成品停更后请求只能回退全量重算。成品已过刷新目标时，改用与请求端同一档阈值重建一次。
PAUSE_FILE = Path('/run/ygobot-batch-pause')
REBUILD_LIMITS = dict(available_mb=200, psi=80.0, load=4.0)
NORMAL_INTERVAL = 1800
PHASES = ('main_first', 'main_second', 'side_first', 'side_second')
# 后台只生成前 200 内战，较窄范围从共用资格底座筛选。
SCOPES = (('200', '200'),)
HEAVY_SCOPES = (('200', '200'),)
MATRIX_SCOPES = (('200', '200'),)
# 守卫/生成失败退出码：systemd 按 Restart=on-failure + RestartSec 重试，
# 而不是把这一轮的任务丢掉等下一个 2 小时 tick（与 deck-pie 75-wait-retry 同一模式）。
EX_TEMPFAIL = 75


def available_mb():
    try:
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) / 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def io_pressure():
    try:
        for line in Path('/proc/pressure/io').read_text().splitlines():
            if line.startswith('some'):
                return float(line.split('avg10=')[1].split()[0])
    except (OSError, ValueError, IndexError):
        return 0.0
    return 0.0


def guard():
    free = available_mb()
    if free is not None and free < AVAILABLE_MIN_MB:
        return 'memory_low %.0fMB' % free
    if io_pressure() >= PSI_MAX:
        return 'io_pressure %.0f' % io_pressure()
    try:
        if os.getloadavg()[0] > LOAD_MAX:
            return 'load_high %.2f' % os.getloadavg()[0]
    except (AttributeError, OSError):
        pass
    return None


def pause_reason():
    """后台批处理暂停标记：由 tools/memory_relief.py 在低内存时写入 /run（tmpfs）。"""
    try:
        if PAUSE_FILE.exists():
            return 'batch_pause'
    except OSError:
        return None
    return None


def rebuild_guard():
    """成品已过期时的重建条件：与请求端同一档，比正常刷新宽一档。"""
    free = available_mb()
    if free is not None and free < REBUILD_LIMITS['available_mb']:
        return 'memory_low %.0fMB' % free
    pressure = io_pressure()
    if pressure >= REBUILD_LIMITS['psi']:
        return 'io_pressure %.0f' % pressure
    try:
        load = os.getloadavg()[0]
    except (AttributeError, OSError):
        load = None
    if load is not None and load > REBUILD_LIMITS['load']:
        return 'load_high %.2f' % load
    return None


def retention_sweep_at(data_dir):
    """每日保留期清理写下的水位；比成品新时强制重建，移除已删除录像。"""
    try:
        payload = json.loads((Path(data_dir) / 'cache' / 'retention-sweep.json').read_text(encoding='utf-8'))
        value = payload.get('at')
        return float(value) if isinstance(value, (int, float)) else None
    except (OSError, ValueError, TypeError):
        return None


def artifact_age(path):
    try:
        from bot.statistics_quality import cache_compatible
        item = json.loads(path.read_text(encoding='utf-8'))
        database = path.parent.parent / 'bot.sqlite3'
        if not cache_compatible(item, database, version=2):
            return None
        if '200' in path.stem.split('-'):
            from bot.statistics_rank_scope import membership_matches
            if not membership_matches(database, json.loads(item['body'])):
                return None
        sweep_at = retention_sweep_at(path.parent.parent)
        if sweep_at is not None and sweep_at > path.stat().st_mtime:
            return None
        return time.time() - path.stat().st_mtime
    except (OSError, ValueError, KeyError, TypeError):
        return None


def release_memory():
    """把上一个 scope 占用的堆真正还给系统。

    否则同一进程内紧接着的 guard() 读到的仍是「还没释放」的可用内存：
    实测 19:36 建完 100-all 后只剩 120MB，后三个成品全被自己的残留挡住，
    一次运行只能补一个成品。gc 只回收对象，glibc 仍握着 arena，需 malloc_trim。
    """
    gc.collect()
    try:
        import ctypes
        ctypes.CDLL('libc.so.6').malloc_trim(0)
    except (OSError, AttributeError, ImportError):
        pass


def log(path, message):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('a', encoding='utf-8') as handle:
            handle.write('%s %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%S'), message))
    except OSError:
        pass


def compute(db, replay_root, own, opponent, min_games=0, *, omitted=None):
    filters = Filters((), (), (), (), None, False, deck_contains=True)
    value = scoped_query((own, opponent), lambda: card_report.query(
        db, replay_root, time.time(), filters=filters, metric='opening', threshold='1',
        min_games=min_games, sort='rate', partition='auto', limit=None, phases=PHASES))
    # Keep the public response unchanged. Retain only rows hidden by presentation
    # in this same artifact so exact code requests can reuse its population.
    visible = card_report.present(value,'1',min_games,'rate',500)
    if omitted is not None:
        shown = {r['code'] for r in visible['rows']}
        omitted.extend(r for r in value['rows'] if r['code'] not in shown)
    value = visible
    return json.dumps(value, ensure_ascii=False)


def derive_minimum(source, target, max_age):
    """Reuse the full 200:200 generation without advancing its freshness."""
    try:
        if artifact_age(source) is None:
            return None
        item = json.loads(source.read_text(encoding='utf8'))
        saved = float(item['saved'])
        if (item['status'] != 200 or item['own'] != '200' or item['opponent'] != '200'
                or not 0 <= time.time()-saved < max_age or 'omitted_rows' not in item):
            return None
        if target.exists() and float(json.loads(target.read_text(encoding='utf8'))['saved']) >= saved:
            return None
        data = json.loads(item['body'])
        filters = data['filters']
        if (data['version'] != 2 or filters['metric'] != 'opening' or filters['partition'] != 'auto'
                or filters['min_games'] != 0 or sorted(filters['phase']) != sorted(PHASES)):
            return None
        rows = data['rows'] + json.loads(item['omitted_rows'])
        if len({r['code'] for r in rows}) != len(rows):
            return None
        visible = card_report.present(dict(data,rows=rows),'1',10,'rate',500)
        shown = {r['code'] for r in visible['rows']}
        return json.dumps(visible,ensure_ascii=False),[r for r in rows if r['code'] not in shown],saved
    except (OSError,ValueError,TypeError,KeyError,AttributeError):
        return None


def compute_matrix(db, replay_root, own, opponent, cell_groups=None):
    value = scoped_query((own, opponent), lambda: matrix_report.query(
        db, replay_root, time.time(), (), (), None, False, include_samples=False, cell_groups=cell_groups))
    return json.dumps(value, ensure_ascii=False)


def _pair_consistent(path):
    """当前矩阵 JSON 与 cells.zip 是否来自同一次发布。"""
    try:
        body = json.loads(json.loads(path.read_text(encoding='utf-8'))['body'])
        with ZipFile(path.with_suffix('.cells.zip')) as archive:
            meta = json.loads(archive.read('meta.json'))
        return (meta.get('stamp') == path.stat().st_mtime_ns
                and meta.get('generated_at') == body.get('generated_at')
                and meta.get('rank_scope') == body.get('rank_scope'))
    except (OSError, ValueError, KeyError, TypeError, BadZipFile):
        return False


def _rotate_previous(path):
    """发布前保留上一份完整成品。

    矩阵必须连 cells.zip 一起保留；当前世代本身不完整（例如上次 cells 写入失败）
    时不能覆盖上一份完整世代，否则前端兜底会拿到不匹配的 JSON/样本对。
    """
    if not path.is_file():
        return
    previous = path.with_name(path.stem + '.prev.json')
    if path.name.startswith('matrix-'):
        if not _pair_consistent(path):
            return
        previous_cells = previous.with_suffix('.cells.zip')
        try:
            shutil.copy2(path, previous)
            shutil.copy2(path.with_suffix('.cells.zip'), previous_cells)
        except OSError:
            previous.unlink(missing_ok=True)
            previous_cells.unlink(missing_ok=True)
        return
    try:
        if int(json.loads(path.read_text(encoding='utf-8')).get('status') or 0) != 200:
            return
        shutil.copy2(path, previous)
    except (OSError, ValueError, TypeError):
        previous.unlink(missing_ok=True)


def write_atomic(path, own, opponent, body, saved, *, omitted=None):
    from bot.statistics_quality import enabled
    quality = enabled(path.parent.parent / 'bot.sqlite3')
    if '200' in (own, opponent):
        from bot.statistics_rank_scope import membership_matches
        if not membership_matches(path.parent.parent / 'bot.sqlite3', json.loads(body), allow_stale=True):
            raise OSError('rank_membership_changed_during_build')
    # A completed generation remains publishable after the roster changes.
    # An older concurrent build must not replace a newer compatible result.
    try:
        current = json.loads(path.read_text(encoding='utf-8'))
        if (current.get('version') == 2 and current.get('status') == 200
                and isinstance(json.loads(current.get('body') or 'null'), dict)
                and str(current.get('own')) == str(own)
                and str(current.get('opponent')) == str(opponent)
                and current.get('quality_enabled') == quality
                and (not path.name.startswith('matrix-') or _pair_consistent(path))
                and float(current.get('saved') or 0) > float(saved)):
            return
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    _rotate_previous(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(dict(version=2, own=own, opponent=opponent,
                                         saved=saved, status=200, body=body, quality_enabled=quality,
                                         **({'omitted_rows':json.dumps(omitted,ensure_ascii=False)}
                                            if omitted else {})),
                                    ensure_ascii=False), encoding='utf-8')
    os.chmod(temporary, 0o600)
    if omitted is not None:
        os.utime(temporary,(saved,saved))
    os.replace(temporary, path)


def warm_matrix_cells(db_path, replay_root, groups):
    """Warm only three large default matchups, while the normal background guard permits."""
    if guard() or pause_reason():
        return 0
    warmed = 0
    with closing(sqlite3.connect(db_path.as_uri() + '?mode=ro', uri=True, timeout=3)) as db:
        db.row_factory = sqlite3.Row
        for row, column in nlargest(3, groups, key=lambda key: len(groups[key])):
            if guard() or pause_reason():
                break
            try:
                db.execute('BEGIN')
                result = query_cell(db, replay_root, time.time(), row, column,
                                    data_dir=db_path.parent, ranges=('200', '200'),
                                    require_basis=True)
                warmed += result is not None
            finally:
                db.rollback()
    return warmed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', default='/opt/ygobot/config.json')
    parser.add_argument('--data-dir', default='')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--force', action='store_true', help='refresh regardless of cache age while respecting resource guards')
    parser.add_argument('--heavy-interval', type=int, default=2700,
                        help='minimum seconds between 200/200 refreshes (default 2700)')
    parser.add_argument('--matrix-interval', type=int, default=1800,
                        help='minimum seconds between matrix 200/200 refreshes (default 1800)')
    parser.add_argument('--only', default='',
                        help='只刷新一个成品（100:all / 100:100 / 200:200 / matrix:200:200）；'
                             '由 unit 串行多次调用，让每个 scope 用独立进程、内存彻底归还')
    parser.add_argument('--min-games', type=int, choices=(0, 10), default=0,
                        help='--only 200:200 时可生成最少 10 小局的网页默认成品')
    args = parser.parse_args()
    if args.min_games and args.only != '200:200':
        parser.error('--min-games 10 requires --only 200:200')
    card_suffix = '-min10' if args.min_games else ''

    config = {}
    try:
        config = json.loads(Path(args.config).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        config = {}
    from bot.statistics_quality import enable as enable_quality_filter
    quality = (config.get('statistics') or {}).get('quality_filter') or {}
    enable_quality_filter(bool(quality.get('enabled')))
    data_dir = Path(args.data_dir or config.get('data_dir') or '/opt/ygobot/data')
    replay_root = Path(config.get('replay_dir') or data_dir / 'replays')
    log_path = data_dir / 'logs' / 'card-report-precompute.log'

    # --only 让 unit 把每个成品拆成独立进程：单进程连续建时，上一个 scope 的堆还没归还，
    # 下一个 guard 必然判低（实测建完 100-all 只剩 120–198MB），一轮只能补一个成品。
    scopes, matrices = list(SCOPES), list(MATRIX_SCOPES)
    if args.only:
        if args.only.startswith('matrix'):
            rest = args.only.split(':', 1)[1] if ':' in args.only else '200:200'
            own, _, opponent = rest.partition(':')
            matrices = [(own, opponent or '200')]
            scopes = []
        else:
            own, _, opponent = args.only.partition(':')
            scopes = [(own, opponent or 'all')]
            matrices = []

    try:
        os.nice(10)
    except (AttributeError, OSError):
        pass

    cache_dir = data_dir / 'cache'
    pause = pause_reason()
    if pause:
        log(log_path, 'skip_pause %s' % pause)
        print('skip_pause')
        return EX_TEMPFAIL
    reason = guard()
    if reason:
        # 任一成品已过刷新目标时，按请求端同一档阈值放行（各 scope 后面仍逐个再判）。
        # min10 与普通 200:200 同等待遇：过期就允许在请求端阈值内重建，而不是无条件放弃这一轮。
        overdue = False
        for own, opponent in scopes:
            limit = args.heavy_interval if (own, opponent) in HEAVY_SCOPES else NORMAL_INTERVAL
            age = artifact_age(cache_dir / ('card-report-%s-%s%s.json' % (own, opponent, card_suffix)))
            if age is None or age > limit:
                overdue = True
                break
        for own, opponent in matrices:
            age = artifact_age(cache_dir / ('matrix-%s-%s.json' % (own, opponent)))
            if age is None or age > args.matrix_interval:
                overdue = True
                break
        blocked = rebuild_guard() if overdue else 'artifacts_fresh'
        if blocked:
            log(log_path, 'skip_guard %s override=%s' % (reason, blocked))
            print('skip_guard', reason)
            return EX_TEMPFAIL
        log(log_path, 'guard_override %s' % reason)
    if args.dry_run:
        print('dry_run scopes', scopes, 'matrix', matrices, 'data', data_dir, 'replays', replay_root)
        return 0

    try:
        lock = open(cache_dir / 'card-report-precompute.lock', 'w', encoding='utf-8')
    except OSError:
        log(log_path, 'lock_open_failed')
        return EX_TEMPFAIL
    try:
        try:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (ImportError, OSError):
            log(log_path, 'already_running')
            return EX_TEMPFAIL

        db_path = data_dir / 'bot.sqlite3'
        for own, opponent in scopes:
            scope = (own, opponent)
            scope_name = '%s-%s' % scope + card_suffix
            path = cache_dir / ('card-report-%s.json' % scope_name)
            if scope in HEAVY_SCOPES and not args.force:
                age = artifact_age(path)
                if age is not None and age < args.heavy_interval:
                    log(log_path, 'skip_heavy age=%ds scope=%s-%s' % (age, own, opponent))
                    continue
            reason = guard()
            if reason:
                age = artifact_age(path)
                limit = args.heavy_interval if scope in HEAVY_SCOPES else NORMAL_INTERVAL
                if (age is None or age > limit) and rebuild_guard() is None:
                    log(log_path, 'guard_override %s scope=%s-%s' % (reason, own, opponent))
                    reason = None
            if reason:
                log(log_path, 'skip_guard %s scope=%s' % (reason, scope_name))
                return EX_TEMPFAIL
            started = time.monotonic()
            derived = (derive_minimum(cache_dir/'card-report-200-200.json',path,args.heavy_interval)
                       if args.min_games == 10 and not args.force else None)
            try:
                if derived is not None:
                    body,omitted,saved = derived
                else:
                    db = sqlite3.connect('file:%s?mode=ro' % db_path, uri=True, timeout=20)
                    db.row_factory = sqlite3.Row
                    db.execute('BEGIN')
                    try:
                        omitted = []
                        body = compute(db, replay_root, own, opponent, args.min_games, omitted=omitted)
                    finally:
                        db.rollback()
                        db.close()
                    saved = time.time()
            except Exception as exc:  # noqa
                log(log_path, 'error scope=%s %s: %s' % (scope_name,
                                                             type(exc).__name__, str(exc)[:120]))
                return EX_TEMPFAIL
            try:
                write_atomic(path, own, opponent, body, saved, omitted=omitted)
            except OSError as exc:
                log(log_path, 'write_failed scope=%s %s' % (scope_name, type(exc).__name__))
                return EX_TEMPFAIL
            log(log_path, 'ok scope=%s bytes=%d seconds=%.1f source=%s' % (
                scope_name, len(body.encode('utf8')), time.monotonic() - started,
                'derived' if derived is not None else 'query'))
            del body, omitted, derived
            release_memory()
        for own, opponent in matrices:
            scope = (own, opponent)
            path = cache_dir / ('matrix-%s-%s.json' % scope)
            if not args.force:
                age = artifact_age(path)
                if age is not None and age < args.matrix_interval:
                    log(log_path, 'skip_matrix age=%ds scope=%s-%s' % (age, own, opponent))
                    continue
            reason = guard()
            if reason:
                age = artifact_age(path)
                if (age is None or age > args.matrix_interval) and rebuild_guard() is None:
                    log(log_path, 'guard_override %s scope=matrix-%s-%s' % (reason, own, opponent))
                    reason = None
            if reason:
                log(log_path, 'skip_guard %s scope=matrix-%s-%s' % (reason, own, opponent))
                return EX_TEMPFAIL
            started = time.monotonic()
            try:
                db = sqlite3.connect('file:%s?mode=ro' % db_path, uri=True, timeout=20)
                db.row_factory = sqlite3.Row
                db.execute('BEGIN')
                try:
                    cell_groups = {} if scope == ('200', '200') else None
                    body = compute_matrix(db, replay_root, own, opponent, cell_groups)
                    if cell_groups is not None:
                        builds_rowid = db.execute('SELECT COALESCE(MAX(rowid),0) FROM stat_builds').fetchone()[0]
                finally:
                    db.rollback()
                    db.close()
            except Exception as exc:  # noqa
                log(log_path, 'error scope=matrix-%s-%s %s: %s' % (
                    own, opponent, type(exc).__name__, str(exc)[:120]))
                return EX_TEMPFAIL
            saved = time.time()
            try:
                write_atomic(path, own, opponent, body, saved)
            except OSError as exc:
                log(log_path, 'write_failed scope=matrix-%s-%s %s' % (
                    own, opponent, type(exc).__name__))
                return EX_TEMPFAIL
            if cell_groups is not None:
                try:
                    publish_cell_basis(path, json.loads(body), cell_groups, builds_rowid)
                except OSError as exc:
                    log(log_path, 'write_failed scope=matrix-cell-basis %s' % type(exc).__name__)
                else:
                    try:
                        warmed = warm_matrix_cells(db_path.resolve(), replay_root, cell_groups)
                        log(log_path, 'ok_matrix_cells_precompute count=%d' % warmed)
                    except (OSError, sqlite3.Error) as exc:
                        log(log_path, 'error scope=matrix-cell-warm %s' % type(exc).__name__)
            del cell_groups
            log(log_path, 'ok_matrix scope=%s-%s bytes=%d seconds=%.1f' % (
                own, opponent, len(body.encode('utf8')), time.monotonic() - started))
            del body
            release_memory()
        log(log_path, 'done')
        return 0
    finally:
        try:
            lock.close()
        except OSError:
            pass


if __name__ == '__main__':
    raise SystemExit(main())
