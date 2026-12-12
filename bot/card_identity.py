"""经过实际卡名和效果核对的异画映射；原始事实不改写。"""
import json
import hashlib
from pathlib import Path

_cache={}
_resolved={}


def _cache_key(path):
    """resolve 每次都要走一遍文件系统；同一路径的解析结果不会变，直接记住。"""
    key=str(path)
    hit=_resolved.get(key)
    if hit is None:
        hit=str(path.resolve());_resolved[key]=hit
        if len(_resolved)>64:_resolved.pop(next(iter(_resolved)))
    return hit


def verify_alias(row,target):
    if not target:return 'target_missing'
    if row['name']!=target['name']:return 'different_printed_name'
    if any(row[field]!=target[field] for field in ('type','atk','def','level','race','attribute','setcode')):
        return 'different_card_attributes'
    # 普通怪兽异画允许叙述文字不同；衍生物说明可能含生成效果及限制，不能套用。
    flavor_only=bool(row['type']&0x10) and not bool(row['type']&(0x20|0x4000|0x1000000))
    if not flavor_only and ''.join((row['description'] or '').split())!=''.join((target['description'] or '').split()):
        return 'different_effect_text'
    return None


def reference(db):
    database=next((r[2] for r in db.execute('PRAGMA database_list') if r[1]=='main'),None)
    if not database:return {},None,'exact'
    return reference_for_dir(Path(database).parent)[:3]


def reference_for_dir(data_dir):
    """Share the validated identity index with readers without a DB connection."""
    path=Path(data_dir)/'card-equivalence.json'
    if not path.is_file():return {},None,'exact',{}
    try:
        stamp=(path.stat().st_mtime_ns,path.stat().st_size)
        key=_cache_key(path)
        if key not in _cache or _cache[key][0]!=stamp:
            raw=path.read_bytes();value=json.loads(raw.decode('utf-8'))
            if value['version']!=1:raise ValueError('unsupported_identity_reference')
            index={};names={}
            for group in value['groups']:
                canonical=group['canonical'];codes=group['codes']
                if type(canonical) is not int or canonical not in codes or not codes or len(codes)>1000:
                    raise ValueError('invalid_identity_group')
                if isinstance(group.get('name'),str):names[canonical]=group['name'].strip()
                for member in codes:
                    if type(member) is not int or member<=0 or member in index:raise ValueError('overlapping_identity_group')
                    index[member]=(canonical,sorted(codes))
            _cache[key]=(stamp,index,hashlib.sha256(raw).hexdigest(),names)
        _,index,version,names=_cache[key]
        return index,version,'verified_same_name_effect',names
    except (OSError,ValueError,KeyError,TypeError):return {},None,'invalid_reference_exact_only',{}


def codes(db,code):
    """该卡等价类的全部卡号；无匹配时返回 [code]。"""
    index,_version,_status=reference(db)
    return list(index.get(int(code),(int(code),[int(code)]))[1])


def canonical(db,code):
    """该卡等价类的 canonical 卡号；无匹配时返回原卡号。"""
    index,_version,_status=reference(db)
    return index.get(int(code),(int(code),[int(code)]))[0]


def expand(db,codes):
    """对一批卡号做等价类闭包，返回 set（参数名与模块函数 codes 同名，按约定不改）。"""
    index,_version,_status=reference(db)
    result=set()
    for code in codes:
        result.update(index.get(int(code),(int(code),[int(code)]))[1])
    return result


_versions={}


def reference_version(db):
    """等价表自带的 reference_version（内容摘要），供命名/统计版本串使用。"""
    database=next((r[2] for r in db.execute('PRAGMA database_list') if r[1]=='main'),None)
    if not database:return None
    path=Path(database).parent/'card-equivalence.json'
    try:
        stamp=(path.stat().st_mtime_ns,path.stat().st_size)
        key=_cache_key(path)
        cached=_versions.get(key)
        if cached and cached[0]==stamp:return cached[1]
        value=json.loads(path.read_text(encoding='utf-8-sig'))
        version=value.get('reference_version')
        if not isinstance(version,str) or not version:return None
        _versions[key]=(stamp,version)
        return version
    except (OSError,ValueError,TypeError,KeyError):return None


def identity(db,code):
    index,version,status=reference(db)
    canonical,codes=index.get(code,(code,[code]))
    return dict(requested_card=code,canonical_card=canonical,codes=codes,
                status=status if code in index or status=='invalid_reference_exact_only' else 'exact',reference_version=version)


def facts(db,codes,partition,selected_table=None):
    placeholders=','.join('?' for _ in codes)
    if selected_table:
        # 先按 (code,partition) 取出该卡的少量事实，再回连小的选中集；
        # 反过来会逐行回连，单卡查询会慢一个数量级。
        source=f'stat_card_facts f CROSS JOIN {selected_table} s'
        selected=' AND f.digest=s.digest AND f.player=s.player'
    else:
        source='stat_card_facts f'
        selected=''
    groups={}
    for row in db.execute(f'SELECT f.* FROM {source} '
                          f'WHERE f.code IN ({placeholders}) AND f.partition=?{selected}',
                          [*codes,partition]):
        groups.setdefault((row['digest'],row['player']),[]).append(dict(row))
    # Older reports may emit a different print's code and store it under "other".
    # Include that event only when this exact identity is carried in the requested
    # partition. Prefer an existing same-code row there to avoid replay duplicates.
    for row in db.execute(f'''SELECT f.* FROM {source} JOIN stat_views v ON v.digest=f.digest AND v.player=f.player
        WHERE f.code IN ({placeholders}) AND f.partition='other'{selected}
        AND EXISTS(SELECT 1 FROM stat_build_cards c WHERE c.build=v.build AND c.partition=? AND c.code IN ({placeholders}))
        AND NOT EXISTS(SELECT 1 FROM stat_card_facts own WHERE own.digest=f.digest AND own.player=f.player AND own.partition=? AND own.code=f.code)''',
        [*codes,partition,*codes,partition]):
        groups.setdefault((row['digest'],row['player']),[]).append(dict(row))
    result={}
    for key,rows in groups.items():
        merged={k:rows[0][k] for k in ('digest','player','partition')}
        merged['partition']=partition
        for field in ('drawn','used','used_after_draw','appeared'):
            values=[r[field] for r in rows]
            merged[field]=1 if 1 in values else 0 if all(v==0 for v in values) else None
        for field in ('draw_count','initial_count','use_count','appearance_count'):
            values=[r[field] for r in rows]
            merged[field]=sum(values) if all(v is not None for v in values) else None
        if len(rows)>1 and merged['drawn']==1 and merged['used']==1 and merged['used_after_draw']!=1:
            merged['used_after_draw']=None
        result[key]=merged
    return result
