"""Run new PC repair rules on verified failures while keeping each verifier's return independent."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import subprocess
import urllib.error

ROOT=Path('/opt/ygobot')
CACHE=ROOT/'data/replay-compat'
REGISTRY=CACHE/'pc-recovery/client-release.json'


def seed_proven(name):
    """Place qualified local successes in a newly verified matching batch before native work."""
    if not REGISTRY.is_file():return 0
    release=json.loads(REGISTRY.read_text())
    folder=CACHE/'pc-batches'/name
    header=json.loads((folder/'batch.json').read_text())
    if header['tool']!=release['tool']:return 0
    sys.path.insert(0,release['path'])
    from bot import replay_compat as C
    from tools import replay_pc_batch as pc
    from replay_pc_history import facts,view
    C.require(C.tool_version()==header['tool'] and pc.batch(name)==folder,'cached_verifier_changed')
    C.require(pc.read(folder/'verified.json')['identity']==C.json_hash(header),'unverified_batch')
    current=header['current']
    target=pc.read(CACHE/current['target']/'manifest.json')
    target.update(mapping_version=current['mapping_version'],mapping_entries=current['mapping_entries'])
    store=CACHE/'pc-recovery/client-results'/release['tool']
    qualified=None
    reused=0
    with (CACHE/'pc-run.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        for item in header['items']:
            digest=item['digest']
            dest=folder/'output'/(digest+'.json')
            if pc.read(dest,{}).get('status') in ('passed','repaired'):continue
            key=C.json_hash([digest,release['tool'],target['version'],current['mapping_version'],current['sources']])
            saved=store/digest/(key+'.json')
            record=pc.read(saved,{})
            if record.get('status') not in ('passed','repaired'):continue
            if record.get('identity_archive') and qualified is None:
                archive=facts(pc,C,True)
                if not archive:continue
                qualified=view(pc,C,target,archive)
            source=saved.with_suffix('.yrp')
            pc.checked_record(record,header,qualified if record.get('identity_archive') else target,item,source)
            dest.parent.mkdir(exist_ok=True,parents=True)
            if record['status']=='repaired':
                temp=dest.with_suffix('.copying')
                shutil.copyfile(source,temp)
                os.replace(temp,dest.with_suffix('.yrp'))
            pc.write(dest,dict(record,source_path=str(ROOT/item['path'])))
            reused+=1
    return reused


def run(name,budget,deadline):
    if not REGISTRY.is_file():return dict(complete=True,active=False)
    release=json.loads(REGISTRY.read_text())
    root=Path(release['path'])
    sys.path.insert(0,str(root))
    from bot import replay_compat as C
    from tools import replay_pc_batch as pc
    from tools.repair_replays import worker
    from replay_pc_history import facts,view
    import replay_pc_recovery as recovery
    C.require(C.tool_version()==release['tool'] and Path(C.__file__).resolve()==(root/'bot/replay_compat.py').resolve(),
              'actual_client_verifier_changed')
    folder=pc.batch(name)
    header=pc.read(folder/'batch.json')
    C.require(pc.read(folder/'verified.json')['identity']==C.json_hash(header),'unverified_batch')
    current=header['current']
    target=pc.read(CACHE/current['target']/'manifest.json')
    target.update(mapping_version=current['mapping_version'],mapping_entries=current['mapping_entries'])
    proof_header=dict(header,tool=release['tool'])
    work=CACHE/'pc-recovery'
    store=work/'client-results'/release['tool']
    sandbox=work/'client-work'
    (sandbox/'build').mkdir(exist_ok=True,parents=True)
    for rel in ('environments','mappings.json','identity-history.json'):
        link=sandbox/rel
        if not link.exists():link.symlink_to(CACHE/rel)
    ledger=work/'attempts'
    history=recovery.OfficialHistory(work/'official')
    old_sources={r:pc.read(CACHE/r/'manifest.json') for r in reversed(current['sources'][-3:])}
    statefile=folder/'client-generation.json'
    state=pc.read(statefile,dict(next=0,queued=0,applied=0,pending=0))
    private_target=None
    with (CACHE/'pc-run.lock').open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        until=min(time.time()+budget,deadline-10)
        while state['next']<len(header['items']) and time.time()<until:
            if (CACHE/'pc-stop').exists():raise InterruptedError('pc_stop_file')
            item=header['items'][state['next']]
            digest=item['digest']
            livefile=folder/'output'/(digest+'.json')
            baseline=pc.read(livefile)
            if baseline['status'] in ('pending','failed'):
                material=C.json_hash([digest,release['tool'],target['version'],current['mapping_version'],current['sources']])
                family=store/digest
                path=family/(material+'.json')
                family.mkdir(parents=True,exist_ok=True)
                saved=pc.read(path,{})
                scratch=family/(material+'.generating.yrp')
                copy=path.with_suffix('.yrp')
                def accept(record,generated):
                    nonlocal private_target
                    if record.get('identity_archive') and private_target is None:
                        additions=facts(pc,C,True)
                        C.require(bool(additions),'missing_archived_identity_inputs')
                        private_target=view(pc,C,target,additions)
                    pc.checked_record(record,proof_header,private_target if record.get('identity_archive') else target,item,generated)
                    if record['status']=='repaired':
                        temp=copy.with_suffix('.copying')
                        shutil.copyfile(generated,temp)
                        os.replace(temp,copy)
                    pc.write(path,record)
                    return path
                if saved.get('status') not in ('passed','repaired'):
                    if not saved:
                        job=family/(material+'.job')
                        attempt=C.json_hash([target['version'],current['mapping_version'],release['tool'],current['sources']])
                        if header['tool']==release['tool']:
                            saved=baseline
                        else:
                            pc.write(job,dict(cache=str(sandbox),path=str(ROOT/item['path']),current=current,digest=digest,timeout=40,attempt_key=attempt))
                            worker(job)
                            saved=pc.read(Path(str(job)+'.result'))
                        if saved['status'] in ('passed','repaired'):
                            accept(saved,sandbox/'build'/(digest+'.yrp'))
                        else:pc.write(path,saved)
                    if saved['status'] in ('pending','failed'):
                        saved=dict(saved,source_path=str(ROOT/item['path']))
                        if saved.get('reason')=='no_unambiguous_verified_mapping':
                            additions=facts(pc,C,True)
                            if additions:
                                private_target=view(pc,C,target,additions)
                                recovery.recover_identity(saved,target,private_target,ledger,scratch,accept)
                        elif saved.get('reason') in ('translation_semantics_not_proven','no_playable_historical_source'):
                            try:recovery.recover_item(saved,target,old_sources,history,ledger,scratch,accept)
                            except (urllib.error.URLError,OSError,subprocess.SubprocessError) as error:
                                pc.write(family/'deferred.json',dict(error=str(error),at=time.time()))
                    saved=pc.read(path)
                if saved['status'] in ('passed','repaired'):
                    if saved.get('identity_archive') and private_target is None:private_target=view(pc,C,target,facts(pc,C,True))
                    pc.checked_record(saved,proof_header,private_target if saved.get('identity_archive') else target,item,copy)
                    if header['tool']==release['tool']:
                        if saved['status']=='repaired':
                            temp=livefile.with_suffix('.copying')
                            shutil.copyfile(copy,temp);os.replace(temp,livefile.with_suffix('.yrp'))
                        pc.write(livefile,saved)
                        state['applied']+=1
                    else:state['queued']+=1
                else:state['pending']+=1
                backlog=work/'unresolved-follow.json'
                known=pc.read(backlog,{})
                if saved['status'] in ('passed','repaired') and header['tool']==release['tool']:
                    known.pop(digest,None)
                else:
                    with (ROOT/item['path']).open('rb') as stream:header_bytes=stream.read(24)
                    start=int.from_bytes(header_bytes[20:24],'little')
                    if saved['status'] in ('passed','repaired'):
                        known[digest]=dict(start=start,ready=release['tool'])
                    else:
                        known[digest]=start
                        try:
                            replay=C.N.parse_replay(ROOT/item['path'])
                            mapping=saved.get('mapping',{})
                            if any(mapping.get(str(c),c)==22011594 for deck in replay.main+replay.extra for c in deck):
                                known[digest]=dict(start=start,fusion=True)
                        except (OSError,ValueError,C.N.ReplayError):
                            pass
                pc.write(backlog,known)
            elif header['tool']==release['tool'] and baseline['status'] in ('passed','repaired'):
                backlog=work/'unresolved-follow.json'
                known=pc.read(backlog,{})
                if digest in known:
                    known.pop(digest)
                    pc.write(backlog,known)
            state['next']+=1
            pc.write(statefile,state)
        state.update(complete=state['next']==len(header['items']),verifier=release['tool'])
        pc.write(statefile,state)
    return state


def follow_plan(destination):
    """Reselect unresolved originals only when a dated package, verifier, target, mapping, or generator changes."""
    if not REGISTRY.is_file():return
    release=json.loads(REGISTRY.read_text())
    sys.path.insert(0,release['path'])
    from bot import replay_compat as C
    from tools import replay_pc_batch as pc
    from replay_pc_repository import PublishedSources
    catalog=PublishedSources(CACHE)
    indexed=pc.read(CACHE/'pc-recovery/unresolved-follow.json',{})
    dates={d:v['start'] if isinstance(v,dict) else v for d,v in indexed.items()}
    ready={d:v['ready'] for d,v in indexed.items() if isinstance(v,dict) and v.get('ready')}
    fusion={d for d,v in indexed.items() if isinstance(v,dict) and v.get('fusion')}
    fusion_rule=C.sha(Path(__file__).with_name('replay_pc_fusion.py').read_bytes()) if fusion else None
    file=Path(destination)
    previous=pc.read(file,{})
    current=pc.read(CACHE/'current.json')
    dependencies=[release['tool'],current['target'],current['mapping_version'],current['sources'],
                  *[C.sha(Path(__file__).with_name(name).read_bytes()) for name in
                    ('replay_pc_choices.py','replay_pc_recovery.py','replay_pc_repository.py')]]
    now=time.time()
    base_key=C.json_hash([indexed,dependencies,fusion_rule])
    if previous.get('base')==base_key and now-previous.get('at',0)<86400:return
    by_time={}
    for epoch in sorted({t for d,t in dates.items() if d not in ready}):
        dated=[]
        for repo,ref in ((catalog.server,'server'),(catalog.library.formal,'master'),(catalog.library.primary,'master')):
            tip=catalog.head(repo,ref) or repo.get('rev-parse','HEAD').decode().strip()
            dated.append(catalog.revision_at(repo,tip,epoch))
        by_time[epoch]=[dated,[r['sha256'] for r in catalog.inventory(epoch)]]
    version=C.json_hash([dependencies,by_time])
    materials={}
    for d,t in dates.items():
        inputs=[dependencies,by_time.get(t) if d not in ready else None,ready.get(d)]
        if d in fusion:inputs.append(fusion_rule)
        materials[d]=C.json_hash(inputs)
    pc.write(file,dict(revision=version,base=base_key,items=sorted(indexed),materials=materials,ready=ready,at=now))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--batch')
    p.add_argument('--budget',type=int,default=120)
    p.add_argument('--deadline',type=float,default=0)
    p.add_argument('--follow-plan')
    p.add_argument('--seed-proven',action='store_true')
    a=p.parse_args()
    if a.follow_plan:follow_plan(a.follow_plan)
    elif a.seed_proven:print(json.dumps(dict(reused=seed_proven(a.batch))))
    else:print(json.dumps(run(a.batch,a.budget,a.deadline)))
