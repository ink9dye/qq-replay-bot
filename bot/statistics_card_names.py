"""公开卡名缓存以cid为资料键；所有统计与录像卡号必须使用条目id。"""
import json,threading
from pathlib import Path
from .card_search import card_name,normalize

_cache={}
_lock=threading.RLock()


def public_index(data_dir):
    path=Path(data_dir)/'cache/cards.json'
    try:
        stat=path.stat();stamp=(stat.st_mtime_ns,stat.st_size)
        with _lock:
            previous=_cache.get(str(path))
            if previous and previous[0]==stamp:return previous[1]
            raw=json.loads(path.read_text(encoding='utf-8-sig'))
            if not isinstance(raw,dict):return {}
            result={}
            for key,info in raw.items():
                if not isinstance(info,dict):continue
                # 兼容旧的按卡片密码直接索引、且不带cid/id字段的公开资料。
                # 只要有id/cid字段，就绝不能把资料字典键当作卡片密码。
                value=info.get('id') if 'id' in info or 'cid' in info else key
                if type(value) is int:code=value
                elif isinstance(value,str) and value.isdigit():code=int(value)
                else:continue
                if not 0<code<=4294967295:continue
                entry=dict(info,id=code)
                if not isinstance(entry.get('text'),dict):entry['text']={}
                result[str(code)]=entry
            _cache[str(path)]=(stamp,result)
            if len(_cache)>16:_cache.pop(next(iter(_cache)))
            return result
    except (OSError,ValueError):return {}


_merged={}
_merged_lock=threading.RLock()


def _superpre_index(data_dir):
    """Read the existing super-pre snapshot by its exact card IDs, without network I/O."""
    path=Path(data_dir)/'cache/superpre-cards.json'
    try:
        stat=path.stat();stamp=(stat.st_mtime_ns,stat.st_size)
        with _lock:
            previous=_cache.get(str(path))
            if previous and previous[0]==stamp:return previous[1]
            raw=json.loads(path.read_text(encoding='utf-8-sig'))
            if not isinstance(raw,dict):return {}
            result={}
            for row in raw.values():
                if not isinstance(row,dict):continue
                value=row.get('id');name=row.get('name')
                if type(value) is int:code=value
                elif isinstance(value,str) and value.isascii() and value.isdigit():code=int(value)
                else:continue
                if not 0<code<=4294967295 or not isinstance(name,str) or not name.strip():continue
                result[str(code)]=dict(id=code,cn_name=name.strip(),superpre=True,
                    picture=row.get('picUrl') or '',
                    text={'desc':row.get('desc') or '', 'types':row.get('types') or ''})
            _cache[str(path)]=(stamp,result)
            if len(_cache)>16:_cache.pop(next(iter(_cache)))
            return result
    except (OSError,ValueError):return {}


def index(data_dir):
    """公开卡名 + 本地卡名，缺卡时补现有超先行快照；按来源文件指纹缓存。

    返回的对象只读（调用方都只 get），避免每次请求重新复制两万条字典（约 0.5 秒）。
    """
    from .statistics_local_cards import local_index
    public=public_index(data_dir)
    local=local_index(data_dir)
    superpre=_superpre_index(data_dir)
    key=(id(public),id(local),id(superpre))
    with _merged_lock:
        hit=_merged.get(key)
        if hit is not None:
            return hit[3]
    result=dict(superpre)
    result.update(public)
    for code,local_info in local.items():
        result[code]=dict(result.get(code,{}),**local_info)
    with _merged_lock:
        _merged[key]=(public,local,superpre,result)
        if len(_merged)>8:
            _merged.pop(next(iter(_merged)))
    return result


def matching_cards(cards, terms, names):
    """Yield cards with a name containing every normalized search term."""
    if not terms:
        return
    for info in cards:
        for name in names(info):
            target = normalize(name)
            if all(term in target for term in terms):
                yield info
                break


def _search_names(info):
    for key in ('cn_name', 'sc_name', 'md_name', 'jp_name', 'en_name', 'nwbbs_n', 'cnocg_n'):
        yield info.get(key, '')
    yield (info.get('text') or {}).get('name', '')


def search(data_dir,term,limit=20):
    cards=index(data_dir);term=term.strip();needle=normalize(term)
    if term.isdigit() and 0<int(term)<=4294967295:
        code=int(term);info=cards.get(str(code))
        if not info:return [dict(code=code,name='卡号'+str(code)+'（名称暂无）')]
        name=card_name(info)
        minimum=min((int(other) for other,value in cards.items() if card_name(value)==name),default=code)
        return [dict(code=minimum,name=name)]
    found={}
    for info in matching_cards(cards.values(), (needle,) if needle else (), _search_names):
        name=card_name(info);code=int(info['id'])
        if name not in found or code<found[name]:
            found[name]=code
    return [dict(code=code,name=name) for name,code in sorted(found.items(),key=lambda item:item[1])[:limit]]
