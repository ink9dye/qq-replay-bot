#!/usr/bin/env python3
"""Continue this PC's bounded replay batches, with durable checkpoints and no model loop."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time

PROJECT=Path(__file__).resolve().parents[1]
HELPER='/opt/ygobot/tools/replay_pc_batch.py'
REMOTE='/opt/ygobot/data/replay-compat/pc-batches'


def read(path,default=None):
    try:return json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except (OSError,ValueError):return default


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+'.tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    os.replace(temporary,path)


def linux_path(path):
    value=str(Path(path).resolve()).replace('\\','/')
    return '/mnt/'+value[0].lower()+value[2:] if len(value)>2 and value[1]==':' else value


def command(args,timeout=240):
    result=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
    if result.returncode:raise RuntimeError((result.stdout+result.stderr)[-2500:] or 'command_exit_'+str(result.returncode))
    return result.stdout.strip()


class Client:
    def __init__(self,args):
        self.args=args;self.folder=Path(args.state_dir);self.folder.mkdir(exist_ok=True,parents=True)
        self.state=read(self.folder/'state.json',dict(sequence=args.start,reuse=args.reuse_batch,phase='export',batches=[]))
        self.claimed=False

    def save(self,**values):
        self.state.update(values);self.state['updated_at']=time.time();write(self.folder/'state.json',self.state)

    def event(self,kind,**values):
        row=dict(at=time.time(),event=kind,**values)
        with (self.folder/'events.jsonl').open('a',encoding='utf-8') as stream:stream.write(json.dumps(row,ensure_ascii=True)+'\n')
        print(json.dumps(row,ensure_ascii=True),flush=True)

    def ssh(self,command_text,timeout=240):
        return command(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=15',self.args.host,command_text],timeout)

    def wsl(self,*arguments,timeout=2000):
        return command(['wsl.exe','-d',self.args.distribution,'--exec',*arguments],timeout)

    def rpc(self,action,unit=False,**parameters):
        words=['python3',HELPER,action,'--batch',self.state['batch']]
        for key,value in parameters.items():
            if value is not None:words+=['--'+key.replace('_','-'),str(value)]
        if unit:
            words=['systemd-run','--quiet','--wait','--pipe','--collect','--unit=ygobot-replay-pc-transfer',
                   '--property=User=ygo','--property=Group=ygo','--property=WorkingDirectory=/opt/ygobot',
                   '--property=CPUQuota=35%','--property=MemoryMax=384M','--property=MemorySwapMax=0',
                   '--property=Nice=19','--property=IOSchedulingClass=idle','--property=RuntimeMaxSec=150']+words
        try:return json.loads(self.ssh(shlex.join(words)))
        except RuntimeError as error:
            if unit and str(error).startswith('command_exit_'):
                detail=self.ssh('journalctl -u ygobot-replay-pc-transfer.service -n 4 --no-pager -o cat')
                if 'timeout' in detail or 'runtime time limit' in detail:raise RuntimeError('resource_runtime_timeout') from error
            raise

    def transfer(self,source,destination):
        command(['scp','-q','-o','BatchMode=yes','-l','32768',source,destination],1800)

    def follow_command(self,name,*arguments):
        files=[PROJECT/'tools'/n for n in ('replay_pc_follow.py','replay_pc_history.py')]
        backlog=PROJECT/'.tmp-ops/replay-508-20261202/dated/follow-backlog.json'
        latest=PROJECT/'.tmp-ops/replay-417-20261202/follow-backlog.json'
        if '--since' in arguments and latest.is_file():
            self.wsl('python3',linux_path(PROJECT/'tools/replay_pc_client_generation.py'),'--follow-plan',linux_path(latest))
        available=(backlog.parent/'deployment.json').is_file()
        if latest.is_file():
            backlog=latest
            available=True
        use_backlog=available and backlog.is_file() and '--since' in arguments
        if use_backlog:files.append(backlog)
        key=hashlib.sha256(b''.join(f.read_bytes() for f in files)).hexdigest()
        directory='/var/lib/ygobot-replay-pc-tools/'+key
        if self.ssh('test -f '+directory+'/ready && echo present || echo absent')=='absent':
            self.ssh('install -d -m 0755 -o root -g root /var/lib/ygobot-replay-pc-tools '+directory)
            for f in files:self.transfer(str(f),self.args.host+':'+directory+'/'+f.name)
            self.ssh('touch '+directory+'/ready')
        words=['systemd-run','--quiet','--wait','--pipe','--collect','--unit=ygobot-replay-follow',
               '--property=User=ygo','--property=Group=ygo','--property=WorkingDirectory=/opt/ygobot',
               '--property=CPUQuota=35%','--property=MemoryMax=384M','--property=MemorySwapMax=0',
               '--property=Nice=19','--property=IOSchedulingClass=idle','--property=RuntimeMaxSec=150',
               'python3',directory+'/replay_pc_follow.py','--batch',name,*arguments]
        if use_backlog:words+=['--backlog',directory+'/'+backlog.name]
        return json.loads(self.ssh(shlex.join(words)))

    def claim(self):
        reply=self.rpc('claim');self.claimed=True;self.save(expires_at=reply['expires_at'])

    def release(self):
        if self.claimed:
            try:self.rpc('release')
            finally:self.claimed=False

    def retry(self,function,finished=lambda value:True):
        started=time.monotonic();last_notice=0;delay=20
        while True:
            if (self.folder/'STOP').exists():raise InterruptedError('operator_stop')
            try:
                result=function()
                if finished(result):return result
                reason='bounded_batch_yield'
            except (RuntimeError,subprocess.TimeoutExpired) as error:
                reason=str(error)
                transient=('batch_lock_busy','foreground_busy','io_pressure','memory_low','load_high',
                           'Connection timed out','Connection closed','Connection reset','Connection refused','timed out','resource_runtime_timeout')
                if not any(item in reason for item in transient):raise
            if time.monotonic()-last_notice>=300:
                self.event('waiting',phase=self.state['phase'],reason=reason.splitlines()[-1][-180:]);last_notice=time.monotonic()
            if time.monotonic()-started>1800:
                self.release();self.event('deferred',phase=self.state['phase']);time.sleep(60);self.claim();started=time.monotonic()
            resource=any(value in reason for value in ('batch_lock_busy','foreground_busy','pressure','memory_low','load_high','bounded_batch_yield','resource_runtime_timeout'))
            time.sleep(20 if resource else delay)
            delay=min(120,delay+10)

    def step(self):
        name=self.state['batch'];folder=self.folder/name;folder.mkdir(exist_ok=True)
        phase=self.state['phase'];remote=REMOTE+'/'+name
        if phase=='follow':
            try:
                result=self.follow_command(name,'--since',str(self.state['follow_since']))
            except RuntimeError as error:
                if not any(s in str(error) for s in ('batch_lock_busy','foreground_busy','pressure','memory_low','load_high')):
                    raise
                result={}
            if not result.get('ready'):
                time.sleep(60 if not result.get('wrapped') else 300)
                return
            self.save(phase='export',follow_proof=result['proof'])
        elif phase=='export':
            meta=self.retry(lambda:self.rpc('export',unit=True,budget=90,limit=self.args.batch_size,reuse_batch=self.state['reuse']),lambda r:r.get('state')=='ready')
            self.save(export=meta,phase='download');self.event('exported',selected=meta['selected'],bytes=meta['bytes'])
        elif phase=='download':
            meta=self.state['export'];write(folder/'export.json',meta)
            self.transfer(self.args.host+':'+remote+'/input.tar',str(folder/'input.tar'))
            self.save(phase='install')
        elif phase=='install':
            reply=json.loads(self.wsl('python3',HELPER,'install','--batch',name,'--archive',linux_path(folder/'input.tar'),
                                     '--metadata',linux_path(folder/'export.json'),'--reuse-batch',self.state['reuse']))
            info=json.loads(self.wsl('cat',remote+'/batch.json'));write(folder/'batch.json',info)
            if self.state.get('follow_proof'):
                self.transfer(self.args.host+':'+remote+'/follow-prior.json',str(folder/'follow-prior.json'))
                self.wsl('python3',linux_path(PROJECT/'tools/replay_pc_recovery.py'),'--batch',name,'--seed',
                         linux_path(folder/'follow-prior.json'),'--expect',self.state['follow_proof'])
            else:
                self.wsl('python3',linux_path(PROJECT/'tools/replay_pc_client_generation.py'),'--batch',name,'--seed-proven')
            self.save(info=info,phase='run');self.event('input_verified',files=reply['verified_files'])
        elif phase=='run':
            self.claim()
            run=json.loads(self.wsl('python3',HELPER,'run','--batch',name,'--workers',str(self.args.workers),'--budget','1800',
                                   '--limit',str(self.args.batch_size),'--deadline',str(self.state['expires_at'])))
            self.save(run=run)
            if run.get('stopped'):raise InterruptedError('pc_stop_file')
            if run['examined']<run['selected']:
                if run['errors'] and not run.get('budget_exhausted'):raise RuntimeError('native_outputs_rejected; inspect batch/errors')
                self.event('native_partial',examined=run['examined'],selected=run['selected']);return
            self.save(phase='recover')
        elif phase=='recover':
            self.claim()
            generation=json.loads(self.wsl('python3',linux_path(PROJECT/'tools/replay_pc_client_generation.py'),
                '--batch',name,'--budget','120','--deadline',str(self.state['expires_at'])))
            self.save(client_generation=generation)
            if not generation.get('complete'):return
            archive=['--archive'] if (PROJECT/'.tmp-ops/replay-508-20261202/archive-delta-deployment.json').is_file() else []
            recovery=json.loads(self.wsl('python3',linux_path(PROJECT/'tools/replay_pc_recovery.py'),'--batch',name,
                          '--budget','120','--deadline',str(self.state['expires_at']),*archive))
            self.save(recovery=recovery)
            if not recovery.get('complete'):
                return
            run=json.loads(self.wsl('cat',remote+'/run.json'))
            self.save(run=run)
            try:
                diagnosis=json.loads(self.wsl('python3','/opt/ygobot/tools/diagnose_replay_failures.py','--batch',name))
                self.save(diagnosis=diagnosis)
                self.wsl('cp',remote+'/diagnosis.json',linux_path(folder/'diagnosis.json'))
            except (RuntimeError,subprocess.TimeoutExpired,ValueError) as error:
                self.event('diagnosis_deferred',reason=str(error)[-200:])
            self.save(phase='return');self.event('examined',counts=run['counts'])
        elif phase=='return':
            self.wsl('python3',HELPER,'pack','--batch',name)
            self.wsl('cp',remote+'/output.tar',linux_path(folder/'output.tar'))
            upload='/tmp/'+name+'-output.tar'
            self.transfer(str(folder/'output.tar'),self.args.host+':'+upload)
            self.save(upload=upload,phase='import')
        elif phase=='import':
            def deliver():
                if self.state.get('recovery',{}).get('identity_archive'):
                    return self.follow_command(name,'--deliver',self.state['upload'])
                return self.rpc('deliver',unit=True,archive=self.state['upload'],budget=90)
            result=self.retry(deliver,
                              lambda r:r.get('received') and r.get('settled',0)>=self.state['run']['examined'])
            self.save(imported=result,phase='release');self.event('published',counts=result['counts'],settled=result['settled'],rejected=result.get('rejected',0))
        elif phase=='release':
            self.release()
            self.state['batches'].append(dict(batch=name,counts=self.state['run']['counts'],examined=self.state['run']['examined']))
            if self.state.get('follow_proof'):
                self.save(sequence=self.state['sequence']+1,reuse=name,phase='follow',follow_proof=None,info=None)
                return
            if self.state['info'].get('scan_finished'):
                self.save(phase='first_scan_finished',status='scan_finished_unresolved_remain')
                self.event('first_scan_finished',counts=self.state['imported']['counts']);return
            self.save(sequence=self.state['sequence']+1,reuse=name,phase='export',info=None)
        else:raise ValueError('unknown_client_phase')

    def run(self):
        lock=(self.folder/'client.lock').open('a+b')
        if lock.tell()==0:lock.write(b'0');lock.flush()
        lock.seek(0)
        if os.name=='nt':
            import msvcrt
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        self.save(status='running',error=None)
        try:
            while True:
                if (self.folder/'STOP').exists():raise InterruptedError('operator_stop')
                if self.state['phase']=='first_scan_finished':
                    if getattr(self.args,'once',False):break
                    self.save(phase='follow',sequence=self.state['sequence']+1,
                              reuse=self.state.get('batch') if (self.state.get('info') or {}).get('items') else self.state['reuse'],
                              follow_since=self.state.get('follow_since',time.time()),follow_proof=None,info=None)
                name='pc-20261202-'+str(self.state['sequence']).zfill(4)
                if self.state.get('batch')!=name:self.save(batch=name)
                try:
                    if self.state['phase']!='follow' and not self.claimed:self.claim()
                    self.step()
                except (RuntimeError,subprocess.TimeoutExpired) as error:
                    if not any(reason in str(error) for reason in ('Connection timed out','Connection closed','Connection reset',
                           'Connection refused','timed out','Resource temporarily unavailable')):raise
                    self.event('transport_backoff',reason=str(error).splitlines()[-1][-180:]);time.sleep(60)
            return 0
        except InterruptedError as error:
            self.save(status='paused',error=str(error));self.event('paused',reason=str(error));return 0
        except Exception as error:
            self.save(status='blocked',error=str(error));self.event('blocked',reason=str(error)[-1200:]);return 1
        finally:
            try:self.release()
            except Exception as error:self.event('lease_expiry_fallback',reason=str(error)[-500:])
            lock.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--host',default='root@101.201.108.188')
    parser.add_argument('--distribution',default='Ubuntu-24.04')
    parser.add_argument('--state-dir',default=str(PROJECT/'.tmp-ops/replay-pc-auto-20261202'))
    parser.add_argument('--reuse-batch',default='pc-20261202-0001');parser.add_argument('--start',type=int,default=2)
    parser.add_argument('--batch-size',type=int,default=5000);parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--once',action='store_true',help='Stop after the current sweep instead of following new failures.')
    args=parser.parse_args();args.workers=max(1,min(args.workers,4));args.batch_size=max(1,min(args.batch_size,5000))
    return Client(args).run()


if __name__=='__main__':sys.exit(main())
