#!/usr/bin/env python3
"""Explain saved native failures without replaying, guessing moves, or changing results."""
from __future__ import annotations
import argparse
import collections
import difflib
from functools import lru_cache
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

def load(path,default=None):
    try:return json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError,ValueError):return default

def warnings(report):return report.get('warnings',[])[:3]

@lru_cache(maxsize=4)
def manifest(path):return load(Path(path)/'manifest.json',{})

def prompt_difference(row,cache,current):
    from bot import replay_compat as compatibility
    ChoiceTranslator=compatibility.ChoiceTranslator
    failure=row.get('translation',{}).get('failure',{})
    if not failure.get('reference_body'):return None
    old=bytes.fromhex(failure['reference_body']);new=bytes.fromhex(failure['prompt_body']);kind=failure['prompt_type']
    mapping={int(k):v for k,v in row.get('mapping',{}).items()};t=ChoiceTranslator(mapping)
    environment=row.get('reference',{}).get('environment')
    if environment and hasattr(compatibility,'description_aliases'):
        before=manifest(str(cache/environment));after=manifest(str(cache/current['target']))
        offsets=compatibility.description_offsets(kind,old)
        rows={str(int.from_bytes(old[i:i+4],'little')>>4):None for i in offsets}
        rows={code:compatibility._description_row(before['root'],before['version'],int(code)) for code in rows}
        aliases=compatibility.description_aliases(rows,mapping,lambda code:compatibility._description_row(after['root'],after['version'],code))
        changed=bytearray(old)
        for offset in offsets:
            value=int.from_bytes(old[offset:offset+4],'little')
            if value in aliases:changed[offset:offset+4]=aliases[value].to_bytes(4,'little')
        old=bytes(changed)
    def groups(body):
        if kind in (10,11):
            pos=1;result=[]
            for group in range(2 if kind==10 else 6):
                count=body[pos];pos+=1
                effect=group==(0 if kind==10 else 5);width=11 if effect else (8 if kind==10 else 7)
                result.append(t.records(body,pos,count,width,**({'description_offset':7} if effect else {})));pos+=count*width
            return result
        if kind in (15,20,26):
            pos=5 if kind==26 else 4;result=[]
            for _ in range(2 if kind==26 else 1):
                count=body[pos];pos+=1;result.append(t.records(body,pos,count,8));pos+=count*8
            return result
        if kind==16:return [t.records(body,11,body[1],14,code_offset=2,description_offset=10)]
        return []
    a,b=groups(old),groups(new)
    if not a or len(a)!=len(b):return None
    changes=[];removed_codes=set();added_codes=set()
    for group,(before,after) in enumerate(zip(a,b)):
        removed=collections.Counter(before)-collections.Counter(after);added=collections.Counter(after)-collections.Counter(before)
        if removed or added:
            changes.append(dict(group=group,old_count=len(before),new_count=len(after),removed=[repr(k) for k in list(removed)[:4]],added=[repr(k) for k in list(added)[:4]]))
            removed_codes.update(key[0]&0x7fffffff for key in removed);added_codes.update(key[0]&0x7fffffff for key in added)
    response=bytes.fromhex(failure.get('recorded_response',''));selected=[]
    if kind in (10,11) and len(response)>=4:
        value=int.from_bytes(response[:4],'little');group=value&65535;index=value>>16
        if group<len(a) and index<len(a[group]):selected=[(group,a[group][index])]
    elif kind in (15,20,26) and response and response[:4]!=b'\xff'*4:
        flattened=[(group,key) for group,items in enumerate(a) for key in items]
        selected=[flattened[index] for index in response[1:response[0]+1] if index<len(flattened)]
    elif kind==16 and len(response)>=4:
        index=int.from_bytes(response[:4],'little')
        if index<len(a[0]):selected=[(0,a[0][index])]
    available=all(key in b[group] for group,key in selected) if selected else None
    return dict(changes=changes,removed_cards=sorted(removed_codes),added_cards=sorted(added_codes),
                selected_action_available=available,same_field=failure.get('reference_field_sha256')==failure.get('field_sha256'))

def script_changes(cache,current,row,codes):
    environment=row.get('reference',{}).get('environment')
    if not environment:return []
    oldroot=cache/environment;newroot=cache/current['target'];mapping={int(k):v for k,v in row.get('mapping',{}).items()};result=[]
    def script(root,code):
        for rel in ('script/c%d.lua'%code,'expansions/script/c%d.lua'%code):
            if (root/rel).is_file():return root/rel
    for code in codes[:3]:
        before=script(oldroot,code);after=script(newroot,code)
        if before is None:
            for original,target in mapping.items():
                if target==code:
                    before=script(oldroot,original)
                    if before:break
        if before and after:
            a=before.read_text(encoding='utf-8-sig',errors='replace').splitlines();b=after.read_text(encoding='utf-8-sig',errors='replace').splitlines()
            diff=list(difflib.unified_diff(a,b,n=1))
            if diff:result.append(dict(card=code,source=environment,changed_lines=diff[:18]))
    return result

def diagnose(row,cache,current):
    raw=row.get('original',{});trans=row.get('translation',{});identity=row.get('identity_candidates',{});stage=row.get('reason','native_failed')
    original=warnings(raw);conversion=warnings(trans);text='; '.join(original)
    missing=sorted({int(v) for v in re.findall(r'\uff1a(\d+)',text)})
    native_kind='target_cards_missing' if missing else 'recorded_response_rejected' if 'response_rejected_at_' in text else 'other_native_failure'
    result=dict(digest=row['digest'],status=row['status'],stage=stage,
                original=dict(kind=native_kind,warnings=original,missing_cards_observed=missing,consumed=raw.get('responses_consumed'),total=raw.get('responses_total')),
                conversion=dict(warnings=conversion,failure=trans.get('failure')),
                root_cause_status='not_fully_determined')
    if identity.get('reason'):
        result['category']='identity_data_or_matching_gap';result['identity']=identity
    elif stage=='no_playable_historical_source':
        result['category']='no_valid_reference_in_available_archives'
        result['sources']=[dict(environment=c['environment'],playback=c['report'].get('playback'),warnings=warnings(c['report']),consumed=c['report'].get('responses_consumed'),last_prompt=c['report'].get('last_prompts',[])[-1:]) for c in row.get('source_checks',[])]
    elif conversion:
        message=conversion[-1]
        known={'unsupported selection encoding':'selection_response_encoding_rejected','truncated selection encoding':'truncated_response_buffer',
               'field_semantics_changed':'game_state_diverged','prompt_type_changed':'prompt_sequence_diverged',
               'player changed':'prompt_owner_changed','chain constraints changed':'chain_timing_constraints_changed',
               'announce-card predicate changed':'announce_predicate_changed',
               'sort constraints changed':'sort_constraints_changed','sum constraints changed':'sum_constraints_changed'}
        result['category']=known.get(message,'prompt_or_script_difference')
        if message=='candidate cards/effects differ':
            difference=prompt_difference(row,cache,current);result['prompt_difference']=difference
            if difference:
                result['category']='recorded_action_unavailable_in_target' if difference['selected_action_available'] is False else 'other_candidate_options_changed' if difference['selected_action_available'] else 'candidate_set_changed'
                result['script_changes']=script_changes(cache,current,row,difference['removed_cards']+difference['added_cards'])
                result['root_cause_status']='prompt_difference_observed'
        if message=='unsupported selection encoding':result['root_cause_status']='converter_limitation_observed'
    else:result['category']='native_failure_requires_matching_reference'
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--cache',type=Path,default=Path('/opt/ygobot/data/replay-compat'))
    parser.add_argument('--batch');parser.add_argument('--results-dir',type=Path);parser.add_argument('--output',type=Path)
    args=parser.parse_args();folder=args.cache/'pc-batches'/args.batch if args.batch else args.results_dir
    source=args.results_dir or folder/'output';output=args.output or folder/'diagnosis.json';output.parent.mkdir(exist_ok=True,parents=True)
    current=load(args.cache/'current.json');counts=collections.Counter();native=collections.Counter();categories=collections.Counter();certainty=collections.Counter();protocols=collections.Counter();conversion_errors=collections.Counter();reference_types=collections.Counter();rows=0;errors=[]
    details=output.with_suffix('.jsonl');temporary=details.with_name(details.name+'.tmp')
    with temporary.open('w',encoding='utf-8') as stream:
        for path in sorted(source.glob('*.json')):
            if not re.fullmatch(r'[0-9a-f]{64}',path.stem):continue
            row=load(path,{})
            if row.get('status') not in ('pending','failed'):continue
            try:
                diagnosis=diagnose(row,args.cache,current);categories[diagnosis['category']]+=1;native[diagnosis['original']['kind']]+=1;certainty[diagnosis['root_cause_status']]+=1
                failure=row.get('translation',{}).get('failure',{});kind=failure.get('prompt_type')
                for warning in warnings(row.get('translation',{})):
                    conversion_errors[warning]+=1
                    if kind is None:
                        match=re.search(r'prompt meaning changed: type (\d+)',warning)
                        if match:kind=int(match.group(1))
                if kind is not None:protocols[str(kind)]+=1
                for check in row.get('source_checks',[]):
                    report=check.get('report',{});prompts=report.get('last_prompts',[])
                    if report.get('playback') not in ('completed','responses_exhausted') and prompts:
                        reference_types[str(prompts[-1].get('type'))]+=1
                stream.write(json.dumps(diagnosis,ensure_ascii=False)+'\n');rows+=1;counts[row['status']]+=1
            except (KeyError,TypeError,ValueError,IndexError,OSError) as error:errors.append(dict(file=path.name,error=str(error)))
    temporary.replace(details)
    summary=dict(batch=args.batch,unresolved_analyzed=rows,counts=counts,original_failures=native,categories=categories,protocol_types=protocols,reference_failure_types=reference_types,conversion_errors=dict(conversion_errors.most_common(50)),root_cause_status=certainty,errors=errors,
                 evidence=str(details),note='Observed native errors and repair blockers; unknown causes remain explicit. No replay or result mutation.')
    temporary=output.with_name(output.name+'.tmp');temporary.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');temporary.replace(output)
    print(json.dumps(summary,ensure_ascii=True))

if __name__=='__main__':main()
