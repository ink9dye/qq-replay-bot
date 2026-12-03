"""Select fresh failed records for the PC using the existing protected export plan."""
import argparse
import bisect
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, '/opt/ygobot')
from bot import replay_compat as C
from tools import replay_pc_batch as pc


def select(name, since, backlog=None):
    cache = pc.cache()
    dest = pc.batch(name)
    with pc.slot('replay-pc-export') as guard:
        existing = pc.read(dest/'plan.json', {})
        if existing.get('follow'):
            return dict(ready=True, selected=len(existing['items']), proof=existing['prior_sha256'])
        statefile = cache/'pc-batches/follow-cursor.json'
        now = time.time()
        state = pc.read(statefile, dict(cursor='', floor=since, sweep_start=now))
        files = sorted(p.name for p in (cache/'results').glob('*.json'))
        data = pc.read(backlog,[]) if backlog else []
        queued = data.get('items',[]) if isinstance(data,dict) else data
        materials=data.get('materials',{}) if isinstance(data,dict) else {}
        if materials:
            seen=state.setdefault('seen_material',{})
            state['seen_material']=seen={d:seen[d] for d in queued if d in seen}
            queued=[d for d in queued if d in materials and seen.get(d)!=materials[d]]
        epoch=data.get('revision') if isinstance(data,dict) else None
        revision = C.json_hash([queued,epoch,pc.read(cache/'current.json',{}).get('target')]) if queued else None
        if revision and revision!=state.get('backlog_revision'):
            state.update(backlog_next=0,backlog_revision=revision)
        offset = 0 if materials else state.get('backlog_next',0)
        backlog_items = queued[offset:offset+4]
        index = bisect.bisect_right(files, state['cursor'])
        selected, records = [], {}
        for n,filename in enumerate([s+'.json' for s in backlog_items]+files[index:index+256]):
            if guard():
                break
            backlog_item = n < len(backlog_items)
            digest = filename[:-5]
            p = cache/'results'/filename
            if p.is_file() and (backlog_item or p.stat().st_mtime >= state['floor']):
                row = pc.read(p, {})
                if row.get('status') in ('pending','failed') and (backlog_item or row.get('checked_at',0) >= state['floor']):
                    source = Path(row.get('production_source_path') or row.get('source_path') or '')
                    if not source.is_absolute():source=pc.ROOT/source
                    if source.is_absolute() and source.is_relative_to(pc.ROOT/'data/replays') and source.is_file():
                        waiting=backlog_item and isinstance(data,dict) and digest in data.get('ready',{})
                        if digest not in records and len(digest)==64 and digest==row.get('digest') and (waiting or row.get('reason') in (
                                'translation_semantics_not_proven','no_playable_historical_source','no_unambiguous_verified_mapping',
                                'worker_memory_budget','worker_crash')):
                            selected.append(dict(digest=digest,path=source.relative_to(pc.ROOT).as_posix()))
                            records[digest]=dict(row, pc_known_backlog=True) if backlog_item else row
            if backlog_item and materials:seen[digest]=materials[digest]
            elif backlog_item:state['backlog_next']=state.get('backlog_next',0)+1
            else:state['cursor']=filename
            guard.advanced=True
            if len(selected)>=8:
                break
        wrapped = not files or state['cursor']==files[-1]
        if wrapped:
            state.update(cursor='',floor=state['sweep_start'],sweep_start=now)
        if selected:
            # Publish the plan last. A retry can always recover its bound source records.
            pc.write(dest/'follow-prior.json',records)
            pc.write(dest/'plan.json',dict(follow=True,items=selected,prior_sha256=C.json_hash(records)))
        pc.write(statefile,state)
        return dict(ready=bool(selected), selected=len(selected), wrapped=wrapped, proof=C.json_hash(records))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--batch',required=True)
    parser.add_argument('--since',type=float)
    parser.add_argument('--deliver')
    parser.add_argument('--backlog')
    args=parser.parse_args()
    if args.deliver:
        if hasattr(pc,'select_verifier'):C=pc.select_verifier(args.batch)
        from replay_pc_history import ARCHIVE,facts,view
        original=pc.checked_record
        contexts={}
        def checked(record,info,target,item,copy):
            if record.get('identity_archive'):
                C.require(record['identity_archive']==ARCHIVE,'unrecognised_history_proof')
                if target['version'] not in contexts:
                    additions=facts(pc,C,False)
                    C.require(bool(additions),'qualified_history_receipt_missing')
                    contexts[target['version']]=view(pc,C,target,additions)
                target=contexts[target['version']]
            return original(record,info,target,item,copy)
        pc.checked_record=checked
        print(json.dumps(pc.deliver(args.batch,args.deliver,90)))
    else:
        print(json.dumps(select(args.batch,args.since,args.backlog)))
