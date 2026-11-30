"""Bounded disk-only raw report intermediates; eligibility is always recalculated."""
from contextlib import closing
import hashlib
import json
import os
import shutil
import sqlite3
import time
from pathlib import Path

MAX_ENTRY = 4 * 1024 * 1024
MAX_BYTES = 64 * 1024 * 1024
MAX_ENTRIES = 96
MAX_RECORDS = 16000
MAX_AGE = 900
MIN_FREE = 2 * 1024 * 1024 * 1024


def _identity(db, projection=None, selected_table="_report_selected", builds_table="_report_builds"):
    def query(sql):
        return db.execute(sql.replace("_report_selected", selected_table).replace("_report_builds", builds_table))
    database = db.execute('PRAGMA database_list').fetchone()[2]
    if not database:
        return None
    # Selected rows are already qualified using current ranks, exclusions, time,
    # identity, and naming. The cache contains raw facts only, never that decision.
    keys = [tuple(r) for r in query('SELECT digest,player FROM _report_selected ORDER BY digest,player')]
    # 直接从选中表 join 修订表：原写法先扫 stat_games 再用 IN 过滤，1.1 秒；
    # 选中表本身已由 stat_games 产出，DISTINCT 后与原结果逐字节一致（已核对哈希）。
    versions = [tuple(r) for r in query(
        'SELECT DISTINCT s.digest,COALESCE(r.revision,0) FROM _report_selected s '
        'LEFT JOIN stat_fact_revisions r ON r.digest=s.digest ORDER BY s.digest')]
    if len(versions) != len({row[0] for row in keys}):
        return None  # old or not yet versioned facts are never persisted
    builds = [r[0] for r in query('SELECT build FROM _report_builds ORDER BY build')]
    # 版本号 5：事实行改由 BLOB 摘要解码（0/1/None 语义不变），与旧表读取分开缓存。
    raw = json.dumps([5,keys,versions,builds,projection],separators=(',',':')).encode()
    return Path(database).parent/'query-cache/card-report.sqlite3', hashlib.sha256(raw).hexdigest()


def _get(path, key, now, max_age=MAX_AGE):
    if not path.is_file():return None
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True,timeout=.1)) as cache:
        row=cache.execute('SELECT payload FROM entries WHERE key=? AND created>?',(key,now-max_age)).fetchone()
    if row and len(row[0])<=MAX_ENTRY:
        value=json.loads(row[0])
        if isinstance(value,dict) and ((isinstance(value.get('copies'),list) and isinstance(value.get('facts'),list)) or 'response' in value):
            return value
    return None


def _put(path, key, value, now):
    # Fail open to normal SQL when the disk or available memory is constrained.
    parent=path.parent.parent
    if shutil.disk_usage(parent).free<MIN_FREE:return
    if os.name!='nt':
        available=next((int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')),0)
        if available<400*1024:return
    if len(value.get('copies',[]))+len(value.get('facts',[]))>MAX_RECORDS:return
    payload=json.dumps(value,ensure_ascii=False,separators=(',',':')).encode()
    if len(payload)>MAX_ENTRY:return
    path.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(str(path),timeout=.1)) as cache, cache:
        os.chmod(path,0o600)
        page_size=cache.execute('PRAGMA page_size').fetchone()[0]
        cache.execute('PRAGMA max_page_count=%d' % (96*1024*1024//page_size))
        cache.execute('PRAGMA journal_size_limit=4194304')
        cache.execute('CREATE TABLE IF NOT EXISTS entries(key TEXT PRIMARY KEY,created REAL NOT NULL,payload BLOB NOT NULL)')
        cache.execute('CREATE INDEX IF NOT EXISTS entries_created ON entries(created)')
        cache.execute('DELETE FROM entries WHERE created<=?',(now-MAX_AGE,))
        cache.execute('INSERT OR REPLACE INTO entries VALUES(?,?,?)',(key,now,payload))
        sizes=cache.execute('SELECT key,length(payload) FROM entries ORDER BY created DESC').fetchall()
        total=0
        for index,(entry,size) in enumerate(sizes):
            total+=size
            if index>=MAX_ENTRIES or total>MAX_BYTES:
                cache.execute('DELETE FROM entries WHERE key=?',(entry,))


def _bucket_index(digest):
    return hashlib.sha256(str(digest).encode()).digest()[0] % 32


def _load_bucket(db, loader, rows):
    db.execute('DELETE FROM _report_chunk_selected');db.execute('DELETE FROM _report_chunk_builds')
    db.executemany('INSERT INTO _report_chunk_selected VALUES(?,?)',rows)
    db.execute('INSERT OR IGNORE INTO _report_chunk_builds SELECT v.build FROM stat_views v '
               'JOIN _report_chunk_selected s ON s.digest=v.digest AND s.player=v.player '
               'WHERE v.build IN (SELECT build FROM _report_builds)')
    return loader('_report_chunk_selected','_report_chunk_builds')


def _chunked_tables(db, loader, fact_digest_index=None, *, projection=None):
    # Stable digest buckets survive new uploads without invalidating every shard.
    # Cache stores raw facts only; current eligibility was already recalculated.
    # 未命中的桶合并成一次取数：逐桶查询会为每个桶各扫一遍 stat_card_facts，
    # 桶数越多越慢；单次读取后按 digest 哈希把行分回各桶，缓存键与桶划分保持不变。
    keys=list(db.execute('SELECT digest,player FROM _report_selected'))
    buckets={}
    for digest,player in keys:
        buckets.setdefault(_bucket_index(digest),[]).append((digest,player))
    db.execute('DROP TABLE IF EXISTS temp._report_chunk_selected')
    db.execute('DROP TABLE IF EXISTS temp._report_chunk_builds')
    db.execute('CREATE TEMP TABLE _report_chunk_selected(digest TEXT,player TEXT,PRIMARY KEY(digest,player))')
    db.execute('CREATE TEMP TABLE _report_chunk_builds(build TEXT PRIMARY KEY)')
    values={};missing=[]
    for bucket,rows in sorted(buckets.items()):
        db.execute('DELETE FROM _report_chunk_selected');db.execute('DELETE FROM _report_chunk_builds')
        db.executemany('INSERT INTO _report_chunk_selected VALUES(?,?)',rows)
        db.execute('INSERT OR IGNORE INTO _report_chunk_builds SELECT v.build FROM stat_views v '
                   'JOIN _report_chunk_selected s ON s.digest=v.digest AND s.player=v.player '
                   'WHERE v.build IN (SELECT build FROM _report_builds)')
        try:identity=_identity(db, ['wide-bucket',bucket,projection], '_report_chunk_selected', '_report_chunk_builds')
        except (sqlite3.Error,OSError,ValueError,TypeError):identity=None
        value=None
        if identity:
            try:value=_get(*identity,time.time())
            except (sqlite3.Error,OSError,ValueError,TypeError):pass
        if value is None:missing.append((bucket,identity))
        else:values[bucket]=value
    if missing:
        wanted={bucket for bucket,_ in missing}
        if fact_digest_index is None:
            # 调用方没有声明 facts 里 digest 的列位置：无法拆分，按原方式逐桶读取。
            for bucket,identity in missing:
                value=_load_bucket(db,loader,buckets[bucket])
                values[bucket]=value
                if identity:
                    try:_put(*identity,value,time.time())
                    except (sqlite3.Error,OSError,ValueError,TypeError):pass
        else:
            rows=[row for bucket in sorted(wanted) for row in buckets[bucket]]
            db.execute('DELETE FROM _report_chunk_selected');db.execute('DELETE FROM _report_chunk_builds')
            db.executemany('INSERT INTO _report_chunk_selected VALUES(?,?)',rows)
            db.execute('INSERT OR IGNORE INTO _report_chunk_builds SELECT v.build FROM stat_views v '
                       'JOIN _report_chunk_selected s ON s.digest=v.digest AND s.player=v.player '
                       'WHERE v.build IN (SELECT build FROM _report_builds)')
            combined=loader('_report_chunk_selected','_report_chunk_builds')
            raw_facts=combined.pop('facts',[])
            raw_copies=combined.pop('copies',[])
            # 单次取回的是“缺失桶的并集”，按 digest 哈希拆回各桶；copies 按 build 归属分发。
            # 桶内顺序可能与逐桶查询不同，但 _merge_fact_rows 与后续按卡聚合都与顺序无关。
            builds_by_bucket={bucket:set() for bucket in wanted}
            for row in db.execute('SELECT v.digest,v.build FROM stat_views v '
                                  'JOIN _report_chunk_selected s ON s.digest=v.digest AND s.player=v.player '
                                  'WHERE v.build IN (SELECT build FROM _report_builds)'):
                bucket=_bucket_index(row[0])
                if bucket in wanted:builds_by_bucket[bucket].add(row[1])
            buckets_by_build={}
            for bucket,builds in builds_by_bucket.items():
                for build in builds:buckets_by_build.setdefault(build,set()).add(bucket)
            bucket_of={digest:_bucket_index(digest) for bucket,rows in buckets.items()
                       for digest,_ in rows}
            facts_by_bucket={bucket:[] for bucket in wanted}
            split=True
            for row in raw_facts:
                if isinstance(row,dict):
                    split=False;break
                try:digest=row[fact_digest_index]
                except (IndexError,TypeError):split=False;break
                bucket=bucket_of.get(digest)
                if bucket is None:
                    split=False;break
                facts_by_bucket.setdefault(bucket,[]).append(row)
            if not split:
                # 无法按 digest 拆分（loader 结构不同）→ 逐桶读取，保持原语义与缓存行为。
                for bucket,identity in missing:
                    value=_load_bucket(db,loader,buckets[bucket])
                    values[bucket]=value
                    if identity:
                        try:_put(*identity,value,time.time())
                        except (sqlite3.Error,OSError,ValueError,TypeError):pass
            else:
                copies_by_bucket={bucket:[] for bucket in wanted}
                for row in raw_copies:
                    for bucket in buckets_by_build.get(row[0],()):copies_by_bucket[bucket].append(row)
                for bucket,identity in missing:
                    value=dict(facts=facts_by_bucket.get(bucket,[]),copies=copies_by_bucket.get(bucket,[]))
                    values[bucket]=value
                    if identity:
                        try:_put(*identity,value,time.time())
                        except (sqlite3.Error,OSError,ValueError,TypeError):pass
    facts=[];copies={}
    for bucket in sorted(values):
        facts.extend(values[bucket]['facts'])
        for row in values[bucket]['copies']:copies[tuple(row[:3])]=row
    return dict(copies=list(copies.values()),facts=facts)


def raw_tables(db, loader, projection=None, chunk_loader=None, fact_digest_index=None, use_cache=True):
    if chunk_loader is not None:
        count=db.execute('SELECT COUNT(*) FROM _report_selected').fetchone()[0]
        if count>300:
            return _chunked_tables(db,chunk_loader,fact_digest_index,projection=projection)

    # 选中集合会随新对局和保留期变化，缓存键很快失效；首次查询不应为
    # identity/写入付出几十毫秒。调用方明确需要时才启用。
    if not use_cache:
        return loader()
    identity=None
    try:
        identity=_identity(db, projection)
        if identity:
            value=_get(*identity,time.time())
            if value is not None:return value
    except (sqlite3.Error,OSError,ValueError,TypeError):
        identity=None
    value=loader()
    if identity:
        try:_put(*identity,value,time.time())
        except (sqlite3.Error,OSError,ValueError,TypeError):pass
    return value


def response_version(database):
    """Apply the card-report TTL to collection writes and invalidate on reference changes."""
    database=Path(database)
    state=[]
    for name in ('config.json','series-naming.json','card-series-reference.json','card-equivalence.json'):
        path=database.parent/name
        try:s=path.stat();state.append((path.name,s.st_mtime_ns,s.st_size))
        except FileNotFoundError:state.append((path.name,None,None))
    # 首局确认库/上传会话库决定身份归属，写入很少，仍按物理状态失效。
    for name in ('first-game-confirmations.sqlite3','watch-upload-sessions.sqlite3'):
        for path in (database.parent/name,database.parent/(name+'-wal')):
            try:s=path.stat();state.append((path.name,s.st_mtime_ns,s.st_size))
            except FileNotFoundError:state.append((path.name,None,None))
    return tuple(state)


def response_identity(database, key):
    """Key by query and reference version. The cache reader enforces the TTL."""
    if not key or key[0] != 'card-report':
        return None
    from urllib.parse import parse_qs
    database = Path(database)
    normalized = parse_qs(key[1], keep_blank_values=True)
    from .statistics_rank_scope import ranked_key, membership_version
    ranks = membership_version(database) if ranked_key(key) else None
    encoded = json.dumps([9, str(database.resolve()), response_version(database), normalized, ranks],
                         sort_keys=True).encode()
    return database.parent/'query-cache/card-report.sqlite3','response:'+hashlib.sha256(encoded).hexdigest()


def response_get(identity, ttl):
    if identity is None:return None
    try:
        data=_get(*identity,time.time(),min(MAX_AGE,max(1.0,ttl)))
        if data and 'response' in data:
            status,kind,body,headers=data['response']
            if status==200 and isinstance(body,str) and isinstance(headers,dict):
                return status,kind,body.encode('utf8'),headers
    except (sqlite3.Error,OSError,ValueError,TypeError):pass
    return None


def response_put(identity, result):
    if identity is None or result[0]!=200 or len(result[2])>MAX_ENTRY//2:return
    try:_put(*identity,dict(response=[result[0],result[1],result[2].decode('utf8'),result[3]]),time.time())
    except (sqlite3.Error,OSError,ValueError,TypeError):pass
