"""Playback-only compatibility copies. Originals and statistical evidence are immutable."""
from __future__ import annotations

import collections
import ctypes
import hashlib
import json
import lzma
import os
import re
import sqlite3
import struct
import time
from pathlib import Path

from . import replay_native as N
from .replay_analysis import Events, mt19937_first

VERSION = 1
GOOD = ('completed', 'responses_exhausted')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_hash(value):
    return sha(json.dumps(value, sort_keys=True, ensure_ascii=False).encode())


def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return default


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.%s.tmp' % os.getpid())
    try:
        temp.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def tool_version():
    root = Path(__file__).resolve().parents[1]
    return json_hash({p.name: sha(p.read_bytes().replace(b'\r\n', b'\n')) for p in
                      (Path(__file__), Path(N.__file__), Path(__file__).with_name('replay_analysis.py'),
                       root/'tools/repair_replays.py', root/'tools/refresh_replay_environment.py')})


def compatible(record, current):
    """Changes outside the actual dependency set do not invalidate a successful replay."""
    if record.get('tool') != tool_version() or record.get('engine') != current['engine']:
        return False
    if record.get('mapping_version') != current['mapping_version']:
        if 'mapping_dependencies' not in record: return False
        for code, value in record['mapping_dependencies'].items():
            if current.get('mapping_entries', {}).get(code) != value: return False
    for kind in ('cards', 'scripts'):
        for key, value in record.get('dependencies', {}).get(kind, {}).items():
            if current[kind].get(key) != value:
                return False
    return bool(record.get('dependencies'))


def script_identity(data):
    text = data.decode('utf-8-sig', 'replace')
    # Official scripts carry the Japanese card identity on their first comment line.
    title = next((s[2:].strip() for s in text.splitlines()[:4] if s.startswith('--')), '')
    return ''.join(title.split())


def script_semantics(data, old, new):
    text = data.decode('utf-8-sig', 'replace')
    text = re.sub(r'--\[\[.*?\]\]', '', text, flags=re.S)
    text = re.sub(r'--[^\n]*', '', text)
    text = re.sub(r'\b%s\b' % old, str(new), text)
    # A guarded compatibility constant does not change the effect implementation.
    text = re.sub(r'if\s+not\s+(CATEGORY_\w+)\s+then\s*\1\s*=\s*0x[0-9a-fA-F]+\s*end', '', text)
    return ''.join(text.split())


def verified_mappings(old_cards, new_cards):
    """Only a unique Japanese identity + face attributes + effect script match is enabled."""
    buckets = collections.defaultdict(list)
    for code, card in new_cards.items():
        if int(code) < 100000000 and card['identity']:
            buckets[(card['identity'], tuple(card['face']))].append(code)
    mappings, conflicts = {}, {}
    for code, variants in old_cards.items():
        if int(code) < 100000000:
            continue
        if len({json_hash([v['identity'], v['face'],
                          script_semantics(v['script'].encode(), code, code)]) for v in variants}) != 1:
            conflicts[code] = 'old_id_reused_or_changed'
            continue
        old = variants[0]
        choices = buckets.get((old['identity'], tuple(old['face'])), [])
        choices = [n for n in choices if script_semantics(old['script'].encode(), code, n)
                   == script_semantics(new_cards[n]['script'].encode(), n, n)]
        if len(choices) == 1:
            mappings[code] = int(choices[0])
        elif choices or old['identity']:
            conflicts[code] = 'identity_or_script_ambiguous' if choices else 'no_verified_formal_identity'
    return mappings, conflicts


def patch_replay(source, target, mapping, responses=None):
    replay = N.parse_replay(source)
    blob = Path(source).read_bytes()
    data = bytearray(N.decompress_replay(blob))
    pos = 96
    changed = []
    for player in range(2):
        for zone in ('main', 'extra'):
            count = struct.unpack_from('<I', data, pos)[0]
            pos += 4
            for slot in range(count):
                code = struct.unpack_from('<I', data, pos)[0]
                if code in mapping:
                    struct.pack_into('<I', data, pos, mapping[code])
                    changed.append(dict(player=player, zone=zone, slot=slot, old=code, new=mapping[code]))
                pos += 4
    if responses is not None:
        require(len(responses) == len(replay.responses), 'response count changed')
        data[pos:] = b''.join(bytes([len(r)]) + r for r in responses)
    header_size = 80 if blob[:4] == b'yrp2' else 32
    header = bytearray(blob[:header_size])
    struct.pack_into('<I', header, 16, len(data))
    if replay.flag & N.REPLAY_COMPRESSED:
        prop = blob[24]
        filters = [dict(id=lzma.FILTER_LZMA1, dict_size=struct.unpack_from('<I', blob, 25)[0],
                        lc=prop % 9, lp=prop // 9 % 5, pb=prop // 45)]
        body = lzma.compress(bytes(data), format=lzma.FORMAT_RAW, filters=filters)
    else:
        body = bytes(data)
    Path(target).write_bytes(header + body)
    return changed


def require(condition, message):
    if not condition:
        raise N.ReplayError(message)


def canonical_events(items, mapping):
    return [{k: mapping.get(v, v) if k == 'card' else v for k, v in e.items()
             if k not in ('raw', 'sequence')} for e in items]


def field_state(core, duel, mapping):
    result = []
    buf = ctypes.create_string_buffer(4096)
    for player in (0, 1):
        for zone in (1, 2, 4, 8, 16, 32, 64, 128):
            count = core.lib.query_field_count(duel, player, zone)
            cards = []
            for slot in range(7 if zone == 4 else 8 if zone == 8 else count):
                size = core.lib.query_card(duel, player, zone, slot, N.QUERY_CODE, buf, 0)
                code = struct.unpack_from('<I', buf.raw, 8)[0] if size >= 12 else 0
                cards.append(mapping.get(code, code))
            if zone in (1, 64):
                cards.sort()
            result.append([player, zone, count, cards])
    return result


from functools import lru_cache


@lru_cache(maxsize=2)
def _card_database(root, version):
    # Playback archives are immutable; version/root isolate different identities.
    return N.CardDB(Path(root))


@lru_cache(maxsize=4096)
def _description_row(root, version, code):
    root=Path(root);files=[root/'cards.cdb',*sorted((root/'expansions').glob('*.cdb'))];result=()
    for path in files:
        if not path.is_file():continue
        con=sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
        try:
            row=con.execute('SELECT '+','.join('str%d'%i for i in range(1,17))+' FROM texts WHERE id=?',(code,)).fetchone()
            if row is not None:result=tuple(row)
        except sqlite3.DatabaseError:pass
        finally:con.close()
    return result


def description_offsets(kind,body):
    if kind==12:return [9]
    if kind==13:return [1]
    if kind==14:return list(range(2,len(body),4))
    if kind==16:return [11+14*i+10 for i in range(body[1])]
    if kind in (10,11):
        pos=1;offsets=[]
        for group in range(2 if kind==10 else 6):
            count=body[pos];pos+=1;effect=group==(0 if kind==10 else 5)
            width=11 if effect else 8 if kind==10 else 7
            if effect:offsets.extend(pos+width*i+7 for i in range(count))
            pos+=width*count
        return offsets
    return []


def description_aliases(old_rows,mapping,lookup):
    result={}
    for key,old in old_rows.items():
        code=int(key)
        if code>=100000000 and code not in mapping:continue
        target=mapping.get(code,code);new=lookup(target)
        a=collections.Counter(s for s in old if isinstance(s,str) and s)
        b=collections.Counter(s for s in new if isinstance(s,str) and s)
        positions={text:i for i,text in enumerate(new) if isinstance(text,str) and text}
        for i,text in enumerate(old):
            if isinstance(text,str) and text and a[text]==b[text]==1 and positions[text]!=i:
                result[code*16+i]=target*16+positions[text]
    return result


def amazoness_menu_compatible(reference, env):
    if not reference or not reference.get('environment_root'):return False
    def script(root):
        return next((p for p in (Path(root)/'expansions/script/c57312333.lua',Path(root)/'script/c57312333.lua') if p.is_file()),None)
    before=script(reference['environment_root']);after=script(env['root'])
    if before is None or after is None:return False
    a,b=before.read_bytes(),after.read_bytes();condition=b'e2:SetCondition(aux.bpcon)'
    return (reference.get('dependencies',{}).get('scripts',{}).get('c57312333.lua')==sha(a)
            and env.get('scripts',{}).get('c57312333.lua')==sha(b) and b.count(condition)==1
            and script_semantics(a,57312333,57312333)==script_semantics(b.replace(condition,b''),57312333,57312333))


def native_replay(path, env, *, mapping=None, reference=None, timeout=15, capture_trace=False):
    """No live sidecar, deck naming, statistics imports, or winner override."""
    mapping = mapping or {}
    report = dict(playback='pending', responses_consumed=0, trace=[], events=[], draws=[],
                  signals=[], dependencies={'cards': {}, 'scripts': {}}, warnings=[],description_texts={},environment_root=env['root'])
    duel = None
    context = {'stage': 'parse'}
    core = None
    try:
        replay = N.parse_replay(Path(path))
        report['responses_total'] = len(replay.responses)
        require(struct.unpack_from('<I', Path(path).read_bytes(), 4)[0] == 0x1362,
                'unsupported_replay_version')
        cards = _card_database(env['root'], env['version'])
        aliases=description_aliases(reference.get('description_texts',{}),mapping,
                    lambda code:_description_row(env['root'],env['version'],code)) if reference is not None else {}
        translator=ChoiceTranslator(mapping,aliases,amazoness_menu_compatible(reference,env))
        core = N.Core(Path(env['engine_path']), cards, Path(env['root']))
        seen_cards = set(c for d in replay.main + replay.extra for c in d)
        original_read = core._card_cb
        def read_card(code, output):
            seen_cards.add(code)
            return original_read(code, output)
        callback = ctypes.CFUNCTYPE(ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(N.CardData))(read_card)
        core.lib.set_card_reader(callback)
        duel = (core.lib.create_duel_v2((ctypes.c_uint32 * 8)(*replay.seeds)) if replay.seeds
                else core.lib.create_duel(mt19937_first(replay.seed)))
        require(bool(duel), 'create_duel_failed')
        for player in (0, 1):
            core.lib.set_player_info(duel, player, replay.start_lp, replay.start_hand, replay.draw_count)
            for code in replay.main[player]: core.lib.new_card(duel, code, player, player, 1, 0, 8)
            for code in replay.extra[player]: core.lib.new_card(duel, code, player, player, 64, 0, 8)
        core.lib.start_duel(duel, replay.duel_flag)
        context = {'stage': 'process', 'response_index': 0}
        events = Events(start_hand=replay.start_hand)
        until = time.monotonic() + timeout
        consumed = 0
        for _ in range(100000):
            require(time.monotonic() < until, 'timeout')
            messages, flag = core.messages(duel)
            if core.errors:
                report['playback'] = 'failed'
                raise N.ReplayError('engine_error: ' + '; '.join(core.errors[:3]))
            missing = [s for s in core.missing_scripts if not re.fullmatch(r'c\d+\.lua', s)
                       or (cards.rows.get(int(s[1:-4])) is not None
                           and cards.rows[int(s[1:-4])].type & (0x20 | 6))]
            require(not missing, 'missing_scripts: ' + ','.join(missing[:3]))
            held = None
            for message in messages:
                if message.type == N.MSG_RETRY:
                    report['playback'] = 'failed'
                    raise N.ReplayError('response_rejected_at_%d' % consumed)
                events.observe(message)
                if message.type in (5, 40, 41, 91, 92, 94, 100, 130, 131):
                    report['signals'].append([message.type, message.body.hex()])
                if message.type in N.RESPONSE_MSGS: held = message
            if events.winner is not None:
                require(consumed == len(replay.responses), 'unconsumed_responses_after_win')
                if capture_trace: report['final_field'] = field_state(core, duel, mapping)
                report['playback'] = 'completed'
                break
            require(flag != N.PROCESSOR_END, 'engine_ended_without_result')
            if flag == N.PROCESSOR_WAITING and held:
                state = field_state(core, duel, mapping) if capture_trace or reference is not None else None
                if consumed == len(replay.responses):
                    report['final_field'] = state
                    report['playback'] = 'responses_exhausted'
                    break
                response = replay.responses[consumed]
                if capture_trace:
                    for offset in description_offsets(held.type,held.body):
                        code=int.from_bytes(held.body[offset:offset+4],'little')>>4
                        if code>=1000 and code in cards.rows and str(code) not in report['description_texts']:
                            report['description_texts'][str(code)]=_description_row(env['root'],env['version'],code)
                context = dict(stage='response',response_index=consumed,prompt_type=held.type,
                               prompt_body=held.body.hex(),recorded_response=response.hex())
                if reference is not None:
                    require(consumed < len(reference['trace']), 'extra_target_prompt')
                    old = reference['trace'][consumed]
                    context.update(reference_type=old['type'],reference_body=old['body'],
                                   reference_field_sha256=json_hash(old['field']),field_sha256=json_hash(state))
                    require(held.type == old['type'], 'prompt_type_changed')
                    require(state == old['field'], 'field_semantics_changed')
                    response = translator.translate(held.type, bytes.fromhex(old['body']),held.body,response)
                    if translator.used_descriptions:report['description_translation']=dict(translator.used_descriptions)
                    if translator.used_menu_differences:report['ignored_unselected_amazoness_options']=translator.used_menu_differences
                report['trace'].append(dict(type=held.type, body=held.body.hex(),
                                            response=response.hex(), field=state))
                core.respond(duel, response)
                consumed += 1
                report['responses_consumed'] = consumed
                context = {'stage':'process','response_index':consumed}
        else:
            raise N.ReplayError('step_limit')
        report.update(events=canonical_events(events.items, mapping),
                      draws=canonical_events(events.draws, mapping), winner=events.winner,
                      win_reason=events.win_reason, first_player=events.first)
        report['dependencies']['cards'] = {str(c): env['cards'].get(str(c)) for c in seen_cards}
        report['dependencies']['scripts'] = {Path(k.replace('\\', '/')).name: v
                                            for k, v in core.script_hashes.items()}
    except (OSError, ValueError, N.ReplayError, struct.error, IndexError, KeyError) as exc:
        if report['playback'] != 'failed': report['playback'] = 'pending'
        report['warnings'].append(str(exc))
        report['failure'] = dict(context,error=str(exc))
    finally:
        if duel: core.lib.end_duel(duel)
    return report


def equivalent(old, new):
    return (old.get('playback') in GOOD and new.get('playback') == old['playback']
            and old['responses_consumed'] == new['responses_consumed'] == new['responses_total']
            and all(old.get(k) == new.get(k) for k in
                    ('events', 'draws', 'signals', 'winner', 'win_reason', 'first_player', 'final_field')))


_manifest_cache = {}


def select_download(original, cache_dir):
    """Bounded disk-only lookup. Missing exports enqueue a hint; they never replay inline."""
    original, cache_dir = Path(original), Path(cache_dir)
    try:
        if (cache_dir / 'disabled').exists(): return original
        blob = original.read_bytes()
        digest = sha(blob)
        current = read_json(cache_dir / 'current.json')
        if not current: return original
        path = cache_dir / current['target'] / 'manifest.json'
        stamp = (str(path), path.stat().st_mtime_ns)
        if stamp not in _manifest_cache:
            _manifest_cache.clear()
            _manifest_cache[stamp] = read_json(path)
        env = _manifest_cache[stamp]
        env = dict(env, mapping_version=current['mapping_version'], mapping_entries=current.get('mapping_entries', {}))
        record = read_json(cache_dir / 'results' / (digest + '.json'), {})
        if (record.get('status') == 'repaired' and record.get('digest') == digest
                and compatible(record, env)):
            copy = cache_dir / 'copies' / (digest + '.yrp')
            if sha(copy.read_bytes()) == record.get('copy_sha256'): return copy
        # A digest hint is sufficient: the normal bounded scan resolves the original path.
        if not record or not compatible(record, env):
            hint = cache_dir / 'requested' / (digest + '.json')
            if not hint.exists(): atomic_json(hint, {'digest': digest, 'path': str(original),
                                                    'requested_at': time.time()})
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return original


def announce_code_domain(body):
    """Recognize only a left-fold OR of exact card-code tests, preserving every operand."""
    if len(body)<2 or len(body)!=2+4*body[1]:return None
    tokens=[int.from_bytes(body[i:i+4],'little') for i in range(2,len(body),4)]
    if len(tokens)<2 or tokens[1]!=0x40000100:return None
    codes=[tokens[0]]
    for offset in range(2,len(tokens),3):
        if tokens[offset+1:offset+3]!=[0x40000100,0x40000005]:return None
        codes.append(tokens[offset])
    return tuple(sorted(codes))


class ChoiceTranslator:
    def __init__(self, mapping, descriptions=None, amazoness_menu=False):
        self.mapping = mapping
        self.descriptions=descriptions or {}
        self.used_descriptions={}
        self.amazoness_menu=amazoness_menu
        self.used_menu_differences=0

    def u32(self, data):
        return int.from_bytes(data, 'little')


    def description(self, value):
        return self.mapping.get(value >> 4, value >> 4) * 16 + (value & 15)


    def card_key(self, record, code_offset=0, description_offset=None):
        code = self.u32(record[code_offset:code_offset + 4])
        controller, location, sequence = record[code_offset + 4:code_offset + 7]
        if location in (1, 64):
            sequence = None  # hidden-zone display order changes when card codes change
        tail = record[code_offset + 7:]
        if description_offset is not None:
            tail = (record[code_offset + 7:description_offset],
                    self.description(self.u32(record[description_offset:description_offset + 4])))
        flag = code & 0x80000000
        code = self.mapping.get(code & 0x7fffffff, code & 0x7fffffff) | flag
        return code, controller, location, sequence, (record[:code_offset], tail)


    def match(self, old, new):
        require(collections.Counter(old) == collections.Counter(new),
                'candidate cards/effects differ')
        positions = collections.defaultdict(collections.deque)
        for index, key in enumerate(new):
            positions[key].append(index)
        return [positions[key].popleft() for key in old]


    def records(self, body, offset, count, width, **kwargs):
        return [self.card_key(body[offset + i * width:offset + (i + 1) * width], **kwargs)
                for i in range(count)]


    def idle_effects(self, old, new):
        if collections.Counter(old)==collections.Counter(new):return self.match(old,new)
        removed=collections.Counter(old)-collections.Counter(new)
        require(self.amazoness_menu and removed and not (collections.Counter(new)-collections.Counter(old))
                and all(k[0]==57312333 and k[2]==16 and k[4][1][1]==57312333*16+1 for k in removed),
                'candidate cards/effects differ')
        positions=collections.defaultdict(collections.deque)
        for index,key in enumerate(new):positions[key].append(index)
        self.used_menu_differences+=1
        return [positions[key].popleft() if positions[key] else None for key in old]


    def translate(self,kind,old,new,response):
        try:return self._translate(kind,old,new,response)
        except N.ReplayError:
            changed=bytearray(old);used={}
            for offset in description_offsets(kind,old):
                value=self.u32(old[offset:offset+4]);replacement=self.descriptions.get(value)
                if replacement is not None:
                    changed[offset:offset+4]=struct.pack('<I',replacement);used[value]=replacement
            if not used:raise
            result=self._translate(kind,bytes(changed),new,response)
            self.used_descriptions.update(used)
            return result

    def _translate(self, kind, old, new, response):
        require(old[0] == new[0], 'player changed')
        value = self.u32(response)
        if kind == 10:  # battle effects and attackers each carry their own candidate order
            old_pos = new_pos = 1
            mappings = []
            for group in range(2):
                old_count, new_count = old[old_pos], new[new_pos]
                old_pos += 1
                new_pos += 1
                width = 11 if group == 0 else 8
                extra = {'description_offset': 7} if group == 0 else {}
                mappings.append(self.match(self.records(old, old_pos, old_count, width, **extra),
                                           self.records(new, new_pos, new_count, width, **extra)))
                old_pos += width*old_count
                new_pos += width*new_count
            require(old[old_pos:] == new[new_pos:], 'available battle phase commands changed')
            command, index = value & 65535, value >> 16
            if command < 2: value = (mappings[command][index] << 16) | command
            return struct.pack('<I', value)
        if kind == 11:  # idle command: five card groups, followed by activated effects
            old_pos = new_pos = 1
            mappings = []
            for group in range(6):
                old_count, new_count = old[old_pos], new[new_pos]
                old_pos += 1
                new_pos += 1
                width = 11 if group == 5 else 7
                extra = {'description_offset': 7} if group == 5 else {}
                matcher=self.idle_effects if group==5 else self.match
                mappings.append(matcher(self.records(old, old_pos, old_count, width, **extra),
                                        self.records(new, new_pos, new_count, width, **extra)))
                old_pos += width * old_count
                new_pos += width * new_count
            require(old[old_pos:] == new[new_pos:], 'available phase commands changed')
            command, index = value & 65535, value >> 16
            if command <= 5:
                require(index<len(mappings[command]) and mappings[command][index] is not None,'recorded action removed')
                value = (mappings[command][index] << 16) | command
            return struct.pack('<I', value)
        if kind in (15, 20, 26):
            header = 5 if kind == 26 else 4
            require(old[:header] == new[:header], 'selection constraints changed')
            old_pos = new_pos = header
            keys_old, keys_new = [], []
            for group in range(2 if kind == 26 else 1):
                old_count, new_count = old[old_pos], new[new_pos]
                old_pos += 1
                new_pos += 1
                keys_old.extend((group, key) for key in self.records(old, old_pos, old_count, 8))
                keys_new.extend((group, key) for key in self.records(new, new_pos, new_count, 8))
                old_pos += 8 * old_count
                new_pos += 8 * new_count
            indexes = self.match(keys_old, keys_new)
            if response[:4] == b'\xff' * 4:
                return response
            require(bool(response) and len(response) >= response[0] + 1, 'truncated selection encoding')
            count=response[0]
            require(all(i<len(indexes) for i in response[1:count+1]),'selection index out of range')
            # The core reads count + indexes only; recordings may retain unused buffer bytes.
            return bytes([count, *(indexes[i] for i in response[1:count+1])])+response[count+1:]
        if kind == 16:
            require(old[:11] == new[:11], 'chain constraints changed')
            indexes = self.match(self.records(old, 11, old[1], 14, code_offset=2, description_offset=10),
                            self.records(new, 11, new[1], 14, code_offset=2, description_offset=10))
            return response if value == 0xffffffff else struct.pack('<I', indexes[value])
        if kind == 25:
            require(old[:2]==new[:2],'sort constraints changed')
            count=old[1]
            indexes=self.match(self.records(old,2,count,7),self.records(new,2,count,7))
            if response and response[0]==0xff:return response
            require(len(response)>=count and sorted(response[:count])==list(range(count)),'invalid sort ranks')
            result=bytearray(response)
            for before,after in enumerate(indexes):result[after]=response[before]
            return bytes(result)
        if kind == 23:
            require(old[:8]==new[:8],'sum constraints changed')
            a=b=8;indexes=None;mandatory=0
            for group in range(2):
                na,nb=old[a],new[b];a+=1;b+=1
                matched=self.match(self.records(old,a,na,11),self.records(new,b,nb,11))
                if group==0:mandatory=na
                else:indexes=matched
                a+=na*11;b+=nb*11
            require(bool(response) and mandatory<=response[0] and len(response)>=response[0]+1,'truncated sum response')
            result=bytearray(response)
            # The core ignores the mandatory placeholders and indexes optional cards separately.
            for pos in range(mandatory+1,response[0]+1):
                require(response[pos]<len(indexes),'sum selection index out of range')
                result[pos]=indexes[response[pos]]
            return bytes(result)
        if kind == 14:
            indexes = self.match([self.description(self.u32(old[i:i + 4])) for i in range(2, len(old), 4)],
                            [self.description(self.u32(new[i:i + 4])) for i in range(2, len(new), 4)])
            return struct.pack('<I', indexes[value])
        if kind == 142:
            require(len(old)>=2 and len(old)==2+4*old[1],'invalid announce-card program')
            tokens=[self.u32(old[i:i+4]) for i in range(2,len(old),4)]
            canonical=[self.mapping.get(v,v) if i+1<len(tokens) and tokens[i+1]==0x40000100 else v
                       for i,v in enumerate(tokens)]
            program=old[:2]+b''.join(struct.pack('<I',v) for v in canonical)
            domain=announce_code_domain(program)
            require(program==new or domain is not None and domain==announce_code_domain(new),
                    'announce-card predicate changed')
            return struct.pack('<I',self.mapping.get(value,value))+response[4:]
        canonical = bytearray(old)
        if kind in (12, 19):
            canonical[1:5] = struct.pack('<I', self.mapping.get(self.u32(old[1:5]), self.u32(old[1:5])))
        if kind == 12:
            canonical[9:13] = struct.pack('<I', self.description(self.u32(old[9:13])))
        if kind == 13:
            canonical[1:5] = struct.pack('<I', self.description(self.u32(old[1:5])))
        require(bytes(canonical) == new,
                f'prompt meaning changed: type {kind}')
        return response

