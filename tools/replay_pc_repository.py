"""Assemble an isolated source reference from public MyCard server, card and script revisions."""
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import re
import zipfile
import datetime
import time
import urllib.error
import urllib.request

from bot import replay_compat as C


class Repository:
    def __init__(self, path):
        self.path=Path(path)
        self.git=['git','--git-dir='+str(self.path)]
        self.reader=None

    def get(self,*args):
        return subprocess.check_output(self.git+list(args),stderr=subprocess.PIPE,timeout=45)

    @lru_cache(maxsize=100)
    def tree(self,rev):
        return {name.decode():metadata.split()[2].decode() for line in self.get('ls-tree','-z',rev).split(b'\0')
                if line for metadata,name in [line.split(b'\t',1)] if name.endswith(b'.lua')}

    @lru_cache(maxsize=8192)
    def last_change(self, rev, path=None):
        args=['log','-1','--format=%ct',rev]
        if path:args+=['--',path]
        value=self.get(*args).strip()
        return int(value) if value else 0

    @lru_cache(maxsize=2048)
    def blob(self,oid):
        if self.reader is None:
            self.reader=subprocess.Popen(self.git+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        self.reader.stdin.write((oid+'\n').encode())
        self.reader.stdin.flush()
        head=self.reader.stdout.readline().split()
        if len(head)!=3 or head[:2]!=[oid.encode(),b'blob']:
            raise ValueError('missing_source_object:'+oid)
        size=int(head[2])
        if size>32*1024*1024:raise ValueError('source_object_too_large')
        data=self.reader.stdout.read(size)
        if len(data)!=size or self.reader.stdout.read(1)!=b'\n':
            raise ValueError('source_object_truncated')
        if hashlib.sha1(b'blob '+str(size).encode()+b'\0'+data).hexdigest()!=oid:
            raise ValueError('source_object_identity_mismatch')
        return data


class CardHashes:
    def __init__(self, database):
        self.rows=database.rows

    def get(self,code,default=None):
        row=self.rows.get(int(code))
        return C.json_hash(vars(row)) if row else default


class ScriptFiles:
    """The server package keeps primary scripts, then adds qualifying fork differences."""
    def __init__(self, primary, primary_files, stable, stable_tip, stable_pin, fork, fork_ref):
        self.primary,self.primary_files=primary,primary_files
        self.stable,self.stable_tip,self.stable_pin=stable,stable_tip,stable_pin
        self.fork,self.fork_ref=fork,fork_ref
        self.stable_table=stable.tree(stable_tip)
        self.base_table=stable.tree(stable_pin)
        self.fork_table=fork.tree(fork_ref)
        self.resolved={}
        self.touched={}

    def location(self,name):
        if name in self.resolved:return self.resolved[name]
        if name in self.primary_files:
            result=self.primary,self.primary_files[name]
        else:
            mod=self.fork_table.get(name)
            upstream=self.stable_table.get(name)
            use_mod=mod and (not upstream or mod!=upstream and self.fork.last_change(self.fork_ref,name)>=self.stable.last_change(self.stable_tip,name))
            result=(self.fork,mod) if use_mod else (self.stable,self.base_table[name]) if name in self.base_table else None
        self.resolved[name]=result
        return result

    def __contains__(self,name):
        return self.location(name) is not None

    def __getitem__(self,name):
        repo,oid=self.location(name)
        data=repo.blob(oid)
        self.touched[name]=dict(object=oid,sha256=C.sha(data))
        return data


def atomic_bytes(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data)
    os.replace(f.name,path)


class SourceLibrary:
    def __init__(self, cache, facts, engines):
        root=Path(cache)/'pc-recovery'
        self.directory=root/'snapshots'
        self.directory.mkdir(parents=True,exist_ok=True)
        self.primary=Repository(root/'git/mycard-primary.git')
        self.fork=Repository(root/'git/mycard-scripts.git')
        self.stable=Repository(root/'git/stable-scripts.git')
        self.formal=Repository(root/'git/formal-db.git')
        self.facts,self.engines=facts,engines

    def database_blob(self, repo, oid):
        p=self.directory/'database-objects'/(oid+'.cdb')
        if not p.is_file():
            data=repo.blob(oid)
            if not data.startswith(b'SQLite format 3\0'):
                raise ValueError('not_a_card_database:'+oid)
            atomic_bytes(p,data)
        return p

    def release_database(self,files):
        sources=[(n,v) for n,v in sorted(files.items()) if n!='test-update.cdb']
        key=C.json_hash(sources)
        dest=self.directory/'database-objects'/('release-'+key+'.cdb')
        if dest.exists():return dest
        dest.parent.mkdir(exist_ok=True,parents=True)
        temp=dest.with_name(dest.name+'.'+str(os.getpid())+'.tmp')
        try:
            with sqlite3.connect(temp) as output:
                for name,oid in sources:
                    source=self.database_blob(self.primary,oid)
                    output.execute('ATTACH DATABASE ? AS cardset',(str(source),))
                    for table in ('datas','texts'):
                        if not output.execute("SELECT 1 FROM main.sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():
                            schema=output.execute("SELECT sql FROM cardset.sqlite_master WHERE name=?",(table,)).fetchone()[0]
                            output.execute(schema)
                        cols=[r[1] for r in output.execute('PRAGMA cardset.table_info('+table+')')]
                        if not all(col.replace('_','').isalnum() for col in cols):raise ValueError('invalid_card_column')
                        names=','.join('"'+c+'"' for c in cols)
                        # Upstream concatenates sorted SQLite dumps. The first row with a given primary key wins.
                        output.execute('INSERT OR IGNORE INTO main.'+table+' ('+names+') SELECT '+names+' FROM cardset.'+table)
                    output.commit()
                    output.execute('DETACH DATABASE cardset')
            os.replace(temp,dest)
        finally:
            temp.unlink(missing_ok=True)
        return dest

    @lru_cache(maxsize=10)
    def environment(self,primary,db_ref,stable_tip,stable_pin,fork_ref,core,clear=False):
        dbfiles=self.facts['primary_db'][primary]
        meta=dict(primary_commit=primary,formal_database_commit=db_ref,official_database_blob=self.facts['official_db'][db_ref],
                  expansion_database_blobs=dbfiles,stable_commit=stable_tip,server_script_gitlink=stable_pin,
                  fork_commit=fork_ref,server_core_gitlink=core,kind='reconstructed_mycard_server_inputs')
        if clear:
            meta.update(kind='reconstructed_clear_server',fork_commit=None)
        proof=self.engines[core]
        meta['actual_engine_sha256']=proof['engine']
        version=C.json_hash(meta)
        root=self.directory/'source-environments'/version
        exp=root/'expansions'
        exp.mkdir(parents=True,exist_ok=True)
        formal=self.database_blob(self.formal,self.facts['official_db'][db_ref])
        for path,actual in ((root/'cards.cdb',formal),(exp/'test-release.cdb',self.release_database(dbfiles)),
                            (exp/'test-update.cdb',self.database_blob(self.primary,dbfiles['test-update.cdb']))):
            if not path.exists():
                try:path.symlink_to(actual)
                except FileExistsError:pass
        scripts=ScriptFiles(self.primary,self.facts['primary_scripts'][primary],self.stable,stable_tip,stable_pin,
                            self.stable if clear else self.fork,stable_pin if clear else fork_ref)
        special='c57312333.lua'
        if special in scripts and not (exp/'script'/special).exists():
            atomic_bytes(exp/'script'/special,scripts[special])
        db=C._card_database(str(root),version)
        env=dict(version=version,root=str(root),engine=proof['engine'],engine_path=proof['engine_path'],
                 cards=CardHashes(db),scripts={},identities={},provenance=meta)
        return env,scripts

    def identity(self,env,scripts,code):
        row=C._card_database(env['root'],env['version']).rows.get(int(code))
        name='c%d.lua'%int(code)
        if not row or name not in scripts:return None
        data=scripts[name]
        return dict(identity=C.script_identity(data),face=[row.setcode,row.type,row.attack,row.defense,row.level,row.race,row.attribute],
                    script=data.decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n'))

    @lru_cache(maxsize=12)
    def packaged(self,archive,archive_sha,db_ref,stable_pin,core):
        """Use the CI binaries and Lua overrides verbatim, falling back to the server script gitlink."""
        meta=dict(kind='mycard_server_job',archive_sha256=archive_sha,formal_database_commit=db_ref,
                  official_database_blob=self.facts['official_db'][db_ref],server_script_gitlink=stable_pin,
                  server_core_gitlink=core,actual_engine_sha256=self.engines[core]['engine'])
        version=C.json_hash(meta)
        root=self.directory/'source-environments'/version
        exp=root/'expansions'
        exp.mkdir(parents=True,exist_ok=True)
        formal=self.database_blob(self.formal,self.facts['official_db'][db_ref])
        if not (root/'cards.cdb').exists():
            try:(root/'cards.cdb').symlink_to(formal)
            except FileExistsError:pass
        raw=Path(archive).read_bytes()
        if C.sha(raw)!=archive_sha:raise ValueError('ci_archive_changed')
        from io import BytesIO
        blobs={}
        with zipfile.ZipFile(BytesIO(raw)) as package:
            members=[m for m in package.infolist() if re.fullmatch(
                r'server-dist/(test-(?:update|release)\.cdb|script/[\w-]+\.lua)',m.filename,re.ASCII)]
            if sum(m.file_size for m in members)>64000000:raise ValueError('oversized_ci_archive')
            names=set()
            for m in members:
                name=Path(m.filename).name
                if name in names:raise ValueError('duplicate_ci_member')
                names.add(name)
                b=package.read(m)
                if name.endswith('.lua'):blobs[name]=b
                else:
                    if not b.startswith(b'SQLite format 3\0'):raise ValueError('invalid_ci_database')
                    if not (exp/name).exists():atomic_bytes(exp/name,b)
            if not {'test-release.cdb','test-update.cdb'}<=names:raise ValueError('ci_databases_missing')
        library=self.stable
        base=library.tree(stable_pin)
        class Files:
            def __init__(self):
                self.touched={}
            def __contains__(self,name):
                return name in blobs or name in base
            def __getitem__(self,name):
                data=blobs[name] if name in blobs else library.blob(base[name])
                self.touched[name]=dict(sha256=C.sha(data),layer='server_job' if name in blobs else 'server_gitlink')
                return data
        files=Files()
        if 'c57312333.lua' in files and not (exp/'script/c57312333.lua').exists():
            atomic_bytes(exp/'script/c57312333.lua',files['c57312333.lua'])
        env=dict(version=version,root=str(root),engine=meta['actual_engine_sha256'],
                 engine_path=self.engines[core]['engine_path'],cards=CardHashes(C._card_database(str(root),version)),
                 scripts={},identities={},provenance=meta)
        return env,files


def server_card_fields(row,rows):
    """DataManager::ReadDB at MyCard blob d5e5a862707ffee62ad5bdd464bb96112182fe37."""
    alias=row.alias or 0
    def rule(code,alternate,card_type):
        return code==5405695 or (alternate and not(card_type & 0x4000) and abs(code-alternate)>=20)
    if rule(row.code,alias,row.type):return 0,alias
    base=rows.get(alias)
    inherited=base.alias if base and not(row.type & 0x4000) and rule(base.code,base.alias,base.type) else 0
    return alias,inherited or 0


def official_reader(base):
    class Reader(base):
        def _read_card(self,code,data):
            super()._read_card(code,data)
            row=self.cards.rows.get(code)
            if row:
                card=data.contents
                card.alias,card.rule_code=server_card_fields(row,self.cards.rows)
                if code in (8512558,55088578):
                    for n,value in enumerate((0x8f,0x54,0x59,0x82,0x13a)):
                        card.setcode[n]=value
            return 0
    return Reader


class PublishedSources:
    """Refresh known official server inputs for the dated replay, with immutable local payloads."""
    def __init__(self,cache):
        self.cache=Path(cache)
        self.root=self.cache/'pc-recovery'
        self.registry=C.read_json(self.root/'published-sources.json',{})
        self.library=SourceLibrary(self.cache,dict(official_db={},primary_db={},primary_scripts={}),self.registry.get('engines',{}))
        self.server=Repository(self.root/'git/server-source.git')

    @lru_cache(maxsize=6)
    def head(self,repo,ref):
        key=repo.path.stem
        statefile=self.root/'official'/('head-'+key+'.json')
        state=C.read_json(statefile,{})
        if time.time()-state.get('at',0)>86400:
            try:
                repo.get('fetch','--quiet','--no-tags','--filter=blob:none','origin',ref)
                commit=repo.get('rev-parse','FETCH_HEAD').decode().strip()
                if not re.fullmatch('[a-f0-9]{40}',commit):raise ValueError('invalid_public_head')
                state=dict(commit=commit,at=time.time())
                C.atomic_json(statefile,state)
            except (subprocess.SubprocessError,OSError):
                if not state:return self.registry.get('heads',{}).get(key)
        return state.get('commit')

    def inventory(self,start):
        if not self.registry:return []
        from replay_pc_recovery import fetch_json
        tagfile=self.root/'official/server-tags.json'
        saved=C.read_json(tagfile,{})
        if time.time()-saved.get('at',0)>86400:
            try:
                tags=fetch_json('https://code.moenext.com/api/v4/projects/627/repository/tags?per_page=100')
                rows=[]
                for tag in tags:
                    if re.fullmatch(r'\d+\.\d+',tag['name']) and re.fullmatch('[a-f0-9]{40}',tag['commit']['id']):
                        rows.append(dict(tag=tag['name'],revision=tag['commit']['id'],
                            start=datetime.datetime.fromisoformat(tag['commit']['committed_date']).timestamp()))
                saved=dict(at=time.time(),tags=rows)
                C.atomic_json(tagfile,saved)
            except (OSError,ValueError):
                pass
        known=list(self.registry.get('packages',[]))
        tags=sorted((r for r in saved.get('tags',[]) if r['start']<=start),key=lambda r:-r['start'])
        for tag in tags[:2]:
            if any(r.get('tag')==tag['tag'] and r.get('revision')==tag['revision'] for r in known):continue
            directory=self.root/'official/server-archives'/tag['revision']
            path=directory/'server.zip'
            receipt=directory/'receipt.json'
            r=C.read_json(receipt,{})
            if not r.get('sha256') and time.time()-r.get('checked',0)>86400:
                url='https://code.moenext.com/api/v4/projects/627/jobs/artifacts/'+tag['tag']+'/download?job=server'
                try:
                    with urllib.request.urlopen(url,timeout=8) as f:raw=f.read(12000001)
                    if len(raw)>12000000:raise ValueError('upstream_package_size')
                    from io import BytesIO
                    with zipfile.ZipFile(BytesIO(raw)) as z:
                        if not all('server-dist/'+n in z.namelist() for n in ('test-update.cdb','test-release.cdb')):
                            raise ValueError('upstream_server_package_incomplete')
                    atomic_bytes(path,raw)
                    r=dict(tag,sha256=C.sha(raw),path=str(path),url=url,checked=time.time())
                except (OSError,ValueError,zipfile.BadZipFile) as error:r=dict(checked=time.time(),error=str(error))
                C.atomic_json(receipt,r)
            if r.get('sha256'):known.append(r)
        return sorted((r for r in known if r['start']<=start),key=lambda r:-r['start'])

    @lru_cache(maxsize=1024)
    def revision_at(self,repo,head,start):
        """Follow the recorded first parent even across shallow archive boundaries."""
        if not head:return None
        for _ in range(8):
            revision=repo.get('rev-list','--first-parent','-1','--before=@'+str(start),head).decode().strip()
            if revision:return revision
            boundary=repo.get('rev-list','--first-parent','--max-parents=0',head).decode().splitlines()
            if len(boundary)!=1:return None
            raw=repo.get('cat-file','-p',boundary[0]).split(b'\n\n',1)[0]
            parent=next((line[7:].decode() for line in raw.splitlines() if line.startswith(b'parent ')),None)
            if not parent:return None
            if subprocess.run(repo.git+['cat-file','-e',parent+'^{commit}'],capture_output=True).returncode:
                repo.get('fetch','--quiet','--depth=32','--no-tags','--filter=blob:none','origin',parent)
            head=parent
        return None

    def candidates(self,start,mapping,target):
        from tools.repair_replays import identity_key
        if not self.registry:return
        server=self.revision_at(self.server,self.head(self.server,'server'),start)
        db=self.revision_at(self.library.formal,self.head(self.library.formal,'master'),start)
        if not server or not db:return
        def link(name):
            return self.server.get('rev-parse',server+':'+name).decode().strip()
        core=link('ocgcore')
        if core not in self.library.engines:return
        scripts=link('script')
        if subprocess.run(self.library.stable.git+['cat-file','-e',scripts+'^{commit}'],capture_output=True).returncode:
            self.library.stable.get('fetch','--quiet','--depth=1','--no-tags','origin',scripts)
        self.library.facts['official_db'][db]=self.library.formal.get('rev-parse',db+':locales/zh-CN/cards.cdb').decode().strip()
        seen=set()
        offered=0
        for r in self.inventory(start):
            if r['sha256'] in seen:continue
            seen.add(r['sha256'])
            env,files=self.library.packaged(r['path'],r['sha256'],db,scripts,core)
            qualified=True
            for old,new in mapping.items():
                a=self.library.identity(env,files,int(old));b=target['identities'].get(str(new))
                if not a or not b or not identity_key(a['identity']) or identity_key(a['identity'])!=identity_key(b['identity']) or a['face'][1:]!=b['face'][1:]:
                    qualified=False
                    break
            if qualified:
                yield env,files,dict(kind='published_server_job',base=env['version'],source=env['provenance'],
                                     receipt=r,recorded_at=start)
                offered+=1
            if offered>=2:break
        primary=self.library.primary
        head=self.head(primary,'master') or primary.get('rev-parse','HEAD').decode().strip()
        rev=self.revision_at(primary,head,start)
        if not rev:return
        ci=primary.get('show',rev+':.gitlab-ci.yml').replace(b'\r\n',b'\n')
        if not re.search(rb'^server_clear:\n  extends: server\n  dependencies:\n    - merge_databases\n(?:\n|$)',ci,re.M):return
        table={name.decode():metadata.split()[2].decode() for entry in primary.get('ls-tree','-z',rev).split(b'\0') if entry
               for metadata,name in [entry.split(b'\t',1)] if name.endswith(b'.cdb') and not name.startswith((b'test-update-',b'script-fix'))}
        if 'test-update.cdb' not in table:return
        self.library.facts['primary_db'][rev]=table
        self.library.facts['primary_scripts'][rev]=primary.tree(rev+':script')
        env,files=self.library.environment(rev,db,scripts,scripts,None,core,clear=True)
        for old,new in mapping.items():
            a=self.library.identity(env,files,int(old));b=target['identities'].get(str(new))
            if not a or not b or not identity_key(a['identity']) or identity_key(a['identity'])!=identity_key(b['identity']) or a['face'][1:]!=b['face'][1:]:return
        yield env,files,dict(kind='reconstructed_clear_server',base=env['version'],source=env['provenance'],
                             ci_sha256=C.sha(ci),recorded_at=start)
