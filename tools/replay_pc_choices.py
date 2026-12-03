"""Lossless translations of recorded card selections and field coordinates."""
import collections
import ctypes
import lzma
from pathlib import Path
import struct

from bot import replay_compat as C
from replay_pc_recovery import RecordedChoice


def instance_observer(engine,registry):
    entry=registry.get(engine)
    if not entry:return None
    path=Path(entry['path'])
    C.require(C.sha(path.read_bytes())==entry['sha256'],'instance_reader_changed')
    probe=ctypes.CDLL(str(path)).replay_instance_ids
    probe.argtypes=[ctypes.c_void_p,ctypes.c_uint8,ctypes.c_uint8,ctypes.c_uint32,ctypes.POINTER(ctypes.c_uint64)]
    probe.restype=ctypes.c_int
    def snapshot(core,duel,field):
        values={}
        for player,zone,n,_ in field:
            if zone not in (2,16,32):continue
            ids=(ctypes.c_uint64*max(n,1))()
            C.require(probe(duel,player,zone,n,ids)==1,'instance_snapshot_incomplete')
            values['%d/%d'%(player,zone)]=list(ids)[:n]
        return values
    return snapshot


def groups(kind, body):
    """Return complete candidate records, including controller, location and sequence."""
    if kind == 11:
        pos, layout = 1, [(7,0,None)]*5+[(11,0,7)]
    elif kind == 10:
        pos, layout = 1, [(11,0,7),(8,0,None)]
    elif kind in (15,20,26):
        pos, layout = (5 if kind==26 else 4), [(8,0,None)]*(2 if kind==26 else 1)
    elif kind == 25:
        pos, layout = 1, [(7,0,None)]
    elif kind == 23:
        pos, layout = 8, [(11,0,None)]*2
    elif kind == 16:
        C.require(len(body)==11+body[1]*14,'bad_chain_menu')
        return [[(11+i*14,14,2,10) for i in range(body[1])]],len(body)
    else:
        return [],0
    result=[]
    for width,offset,desc in layout:
        count=body[pos]
        pos+=1
        C.require(pos+count*width<=len(body),'truncated_menu')
        result.append([(pos+i*width,width,offset,desc) for i in range(count)])
        pos+=count*width
    return result,pos


class SelectedChoice(RecordedChoice):
    def _translate(self,kind,old,new,response):
        try:
            return super()._translate(kind,old,new,response)
        except C.N.ReplayError as error:
            if str(error) not in ('candidate cards/effects differ','recorded action removed'):
                raise
        C.require(old[0]==new[0] and kind in (10,11,15,16,20,26),'selected_action_not_supported')
        left,end=groups(kind,old)
        right,finish=groups(kind,new)
        C.require(old[end:]==new[finish:],'command_flags_changed')
        def keys(body,entries):
            return [self.card_key(body[p:p+w],off,desc) for p,w,off,desc in entries]
        def selected(a,b,index):
            C.require(0<=index<len(a),'selection_outside_menu')
            key=a[index]
            C.require(a.count(key)==b.count(key)==1,'recorded_choice_missing_or_ambiguous')
            return b.index(key)
        if kind in (10,11):
            C.require(len(response)==4,'unexpected_command_width')
            v=int.from_bytes(response,'little')
            cmd,index=v&65535,v>>16
            if cmd<len(left):
                a,b=keys(old,left[cmd]),keys(new,right[cmd])
                if kind==11 and cmd==5 and getattr(self,'fusion_label',False) and index<len(a):
                    k=a[index]
                    # The same sole activation gained the shared fusion procedure's display label.
                    if k[0]==32548318 and k[4][1][1]==0:
                        candidate=(*k[:4],(k[4][0],(k[4][1][0],1169)))
                        if sum(v[:4]==k[:4] for v in a)==sum(v[:4]==k[:4] for v in b)==1 and candidate in b:
                            a[index]=candidate
                index=selected(a,b,index)
                return struct.pack('<I',cmd|(index<<16))
            C.require(index==0 and cmd in ((2,3) if kind==10 else (6,7,8)),'unsupported_phase_command')
            return response
        if kind==16:
            C.require(old[2:11]==new[2:11] and len(response)==4,'chain_constraints_changed')
            index=int.from_bytes(response,'little')
            C.require(index!=0xffffffff,'chain_decline_requires_unchanged_force_rules')
            return struct.pack('<I',selected(keys(old,left[0]),keys(new,right[0]),index))
        header=5 if kind==26 else 4
        C.require(old[:header]==new[:header] and bool(response),'selection_constraints_changed')
        if response[:4]==b'\xff'*4:
            C.require(old[1]!=0 or kind==26 and old[2]!=0,'selection_cannot_end')
            return response
        a=[(g,k) for g,rows in enumerate(left) for k in keys(old,rows)]
        b=[(g,k) for g,rows in enumerate(right) for k in keys(new,rows)]
        count=response[0]
        C.require(len(response)>count,'truncated_selection')
        return bytes([count,*[selected(a,b,i) for i in response[1:1+count]]])+response[1+count:]


def reordered_slots(before,after,instances=None):
    C.require(len(before)==len(after),'field_zone_count_changed')
    positions={}
    for a,b in zip(before,after):
        player,zone,count,left=a
        right=b[3]
        pair=instances.get((player,zone)) if instances else None
        if a==b and (not pair or pair[0]==pair[1]):continue
        C.require(a[:3]==b[:3] and zone in (2,16,32) and len(left)==len(right)==count
                  and collections.Counter(left)==collections.Counter(right),'field_cards_changed')
        if pair:
            old_ids,new_ids=pair
            C.require(len(old_ids)==len(new_ids)==count and len(set(old_ids))==count
                      and sorted(zip(old_ids,left))==sorted(zip(new_ids,right)),'field_instance_set_changed')
            for index,ident in enumerate(old_ids):
                pos=new_ids.index(ident)
                if pos!=index:positions[player,zone,index]=(left[index],pos)
            continue
        for index,code in enumerate(left):
            if right[index]!=code:
                C.require(code and left.count(code)==1,'reordered_card_instance_ambiguous')
                positions[player,zone,index]=(code,right.index(code))
    return positions


def project(entry,state,mapping,instances=None):
    slots=reordered_slots(entry['field'],state,instances)
    if not slots:return entry
    kind=entry['type']
    body=bytearray.fromhex(entry['body'])
    parts,_=groups(kind,body)
    offsets=[p+off for group in parts for p,_,off,_ in group]
    if kind==12:offsets=[1]
    for pos in offsets:
        where=tuple(body[pos+4:pos+7])
        if where in slots:
            code=int.from_bytes(body[pos:pos+4],'little')&0x7fffffff
            expected,index=slots[where]
            C.require(mapping.get(code,code)==expected,'field_reference_card_changed')
            body[pos+6]=index
    return dict(entry,body=body.hex(),field=state)


def zone_group(trace,i):
    first=trace[i]
    if first['type']!=24:return None
    b=bytes.fromhex(first['body'])
    if len(b)!=6 or b[1]!=1:return None
    mask=int.from_bytes(b[2:],'little')
    original_mask=mask
    coordinates=[]
    for step in trace[i:]:
        body=bytes.fromhex(step['body'])
        response=bytes.fromhex(step['response'])
        if not (step['type']==24 and step['field']==first['field'] and body[:2]==b[:2]
                and len(body)==6 and int.from_bytes(body[2:],'little')==mask and len(response)==3):break
        p,loc,s=response
        if p not in (0,1) or loc not in (4,8) or s>=8:break
        bit=1<<(s+(0 if p==b[0] else 16)+(0 if loc==4 else 8))
        if bit&mask:break
        coordinates.append(response)
        mask|=bit
        if bit==1<<5:mask|=1<<22
        if bit==1<<6:mask|=1<<21
    if len(coordinates)<2:return None
    return dict(first,body=(bytes([b[0],len(coordinates)])+original_mask.to_bytes(4,'little')).hex(),
                response=b''.join(coordinates).hex()),len(coordinates)


def patch_payload(source,dest,mapping,inputs):
    replay=C.N.parse_replay(source)
    if len(inputs)==len(replay.responses):
        return C.patch_replay(source,dest,mapping,inputs)
    changed=C.patch_replay(source,dest,mapping)
    blob=Path(dest).read_bytes()
    raw=C.N.decompress_replay(blob)
    old=b''.join(bytes([len(x)])+x for x in replay.responses)
    C.require(old and raw.endswith(old) and len(inputs)<len(replay.responses),'input_boundaries_changed')
    raw=raw[:-len(old)]+b''.join(bytes([len(x)])+x for x in inputs)
    size=80 if blob[:4]==b'yrp2' else 32
    header=bytearray(blob[:size])
    struct.pack_into('<I',header,16,len(raw))
    if replay.flag&C.N.REPLAY_COMPRESSED:
        prop=header[24]
        raw=lzma.compress(raw,format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA1,
            dict_size=int.from_bytes(header[25:29],'little'),lc=prop%9,lp=prop//9%5,pb=prop//45)])
    Path(dest).write_bytes(header+raw)
    return changed


def equivalent(reference,report,instances=None):
    if (reference['playback'] not in C.GOOD or report['playback']!=reference['playback']
            or report['responses_consumed']!=report['responses_total']):return False
    if any(reference.get(k)!=report.get(k) for k in ('events','draws','signals','winner','win_reason','first_player')):
        return False
    reordered_slots(reference['final_field'],report['final_field'],instances)
    return True


def transform(source,dest,mapping,target,reference,combine_zones=False,source_instances=None,read_instances=None,
              defer_singleton=None):
    """Each original record has one checked owner, including every coordinate in a combined native reply."""
    from tools.repair_replays import compact
    original=C.N.parse_replay(source)
    trace=reference['trace']
    C.require([bytes.fromhex(x['response']) for x in trace]==original.responses
              or tuple(bytes.fromhex(x['response']) for x in trace)==tuple(original.responses),'source_trace_response_mismatch')
    entries=[]
    joins=[]
    i=0
    while i<len(trace):
        group=zone_group(trace,i) if combine_zones else None
        entry,n=group or (trace[i],1)
        if n>1:joins.append(dict(source_begin=i,source_count=n,target_index=len(entries),
                                 original=[x['response'] for x in trace[i:i+n]],target=entry['response']))
        entries.append(entry)
        i+=n
    if defer_singleton is not None:
        first=defer_singleton
        initial=entries[first]
        body=bytes.fromhex(initial['body'])
        C.require(not joins and initial['type']==15 and body[1:5]==bytes([0,1,1,1])
                  and initial['response']=='0100','not_a_recorded_singleton')
        end=first+1
        while end<len(entries) and entries[end]['type']==26 and entries[end]['field']==initial['field']:
            end+=1
        C.require(end>first+1,'no_same_field_material_selection')
        entries[first:end]=entries[first+1:end]+[initial]
    C.require(sum(r['source_count']-1 for r in joins)+len(entries)==len(original.responses),'unaccounted_record')
    inputs=[bytes.fromhex(x['response']) for x in entries]
    patch_payload(source,dest,mapping,inputs)
    current=[]
    instance_states=[]
    permutations={}
    field=C.field_state
    translator=C.ChoiceTranslator
    class View:
        def __len__(self):return len(entries)
        def __getitem__(self,index):
            entry=entries[index]
            instances=instance_pairs(index)
            converted=project(entry,current[0],mapping,instances)
            if converted is not entry:
                permutations[index]=[(list(k),list(v)) for k,v in reordered_slots(entry['field'],current[0],instances).items()]
            return converted
    def instance_pairs(index):
        if source_instances is None:return None
        old=source_instances[index]
        return {(int(k.split('/')[0]),int(k.split('/')[1])):(v,instance_states[-1][k]) for k,v in old.items()}
    def capture(*args):
        result=field(*args)
        if read_instances:instance_states.append(read_instances(args[0],args[1],result))
        current[:]=[result]
        return result
    try:
        C.field_state=capture
        old_scripts=reference.get('dependencies',{}).get('scripts',{})
        new_scripts=target.get('scripts',{})
        class BoundChoice(SelectedChoice):
            fusion_label=(old_scripts.get('c32548318.lua')=='4d811b76634e9fb8744c04c425ca4654127e129a4a4846e2d3a031ded188fc3c'
                          and new_scripts.get('c32548318.lua')=='402119f72258bb095595f0afd70c07d39f319e8a1735b33784a8b843073c04a6'
                          and new_scripts.get('procedure.lua')=='a49044aca6ee41d26571957e33dcda628a9a51702334ac7588a933efeabe2a3c')
        C.ChoiceTranslator=BoundChoice
        converted=C.native_replay(dest,target,mapping=mapping,reference=dict(reference,trace=View()),capture_trace=True,timeout=40)
    finally:
        C.field_state=field
        C.ChoiceTranslator=translator
    facts=dict(source_records=len(trace),target_records=len(entries),zone_groups=joins,native_calls=1,
               field_permutations=permutations,translation=compact(converted))
    if not equivalent(reference,converted,instance_pairs(-1) if read_instances and converted['playback'] in C.GOOD else None):return None,facts
    inputs=[bytes.fromhex(x['response']) for x in converted['trace']]
    for group in joins:
        C.require(inputs[group['target_index']].hex()==group['target'],'zone_coordinates_changed')
    changed=patch_payload(source,dest,mapping,inputs)
    final=C.native_replay(dest,target,timeout=40,capture_trace=True)
    facts['native_calls']+=1
    facts['verification']=compact(final)
    if (not equivalent(converted,final) or len(final['trace'])!=len(entries)):return None,facts
    checker=SelectedChoice({})
    for left,right in zip(converted['trace'],final['trace']):
        C.require(left['type']==right['type'],'independent_prompt_changed')
        body=project(left,right['field'],{})
        actual=checker.translate(left['type'],bytes.fromhex(body['body']),bytes.fromhex(right['body']),bytes.fromhex(left['response']))
        C.require(actual.hex()==right['response'],'independent_selected_action_changed')
    return (final,changed),facts
