"""Read the released MyCard replay inputs for a dated tag, without downloading card images."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import struct
import tempfile
import time
import urllib.request
import zipfile

TAGS = 'https://code.moenext.com/api/v4/projects/627/repository/tags'
CDN = 'https://cdntx.moecube.com/ygopro-super-pre/archive/ygopro-super-pre-{}.ypk'
MAX_TRANSFER = 20 * 1024 * 1024


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf8', dir=path.parent, delete=False) as f:
        json.dump(value, f, ensure_ascii=False)
    os.replace(f.name, path)


def tags(directory, page=1):
    file = Path(directory)/('tags-%d.json' % page)
    if file.exists() and time.time()-file.stat().st_mtime < 86400:
        return json.loads(file.read_text('utf8'))
    with urllib.request.urlopen(TAGS+'?per_page=100&page='+str(page), timeout=12) as response:
        data=response.read(4*1024*1024+1)
    if len(data)>4*1024*1024:
        raise ValueError('tag_catalogue_size_exceeded')
    entries=json.loads(data)
    if not isinstance(entries,list):
        raise ValueError('invalid_tag_catalogue')
    write_json(file,entries)
    return entries


class ArchiveRanges(io.RawIOBase):
    def __init__(self, url):
        self.url, self.pos, self.used = url, 0, 0
        self.windows = []
        self.validator = None
        request=urllib.request.Request(url,headers={'Range':'bytes=-131072','Accept-Encoding':'identity'})
        with urllib.request.urlopen(request,timeout=18) as res:
            if res.status!=206:
                raise ValueError('archive_range_unavailable')
            a,b,self.size=self.bounds(res)
            if b!=self.size-1 or b-a+1>131072:
                raise ValueError('invalid_archive_tail')
            self.validator=res.headers.get('ETag') or res.headers.get('Last-Modified')
            self.windows.append((a,self.payload(res,b-a+1)))

    @staticmethod
    def bounds(res):
        match=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',res.headers.get('Content-Range',''))
        if not match:
            raise ValueError('missing_content_range')
        return tuple(map(int,match.groups()))

    def payload(self,res,length):
        if length>MAX_TRANSFER-self.used:
            raise ValueError('archive_transfer_budget')
        data=res.read(length+1)
        if len(data)!=length:
            raise ValueError('truncated_archive_range')
        self.used+=len(data)
        return data

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self,offset,whence=0):
        self.pos=(0 if whence==0 else self.pos if whence==1 else self.size)+offset
        if self.pos<0:
            raise OSError('negative_seek')
        return self.pos

    def read(self,size=-1):
        a=self.pos
        stop=self.size if size<0 else min(self.size,a+size)
        if stop<=a:
            return b''
        for left,data in self.windows:
            if left<=a and stop<=left+len(data):
                self.pos=stop
                return data[a-left:stop-left]
        h={'Range':'bytes=%d-%d'%(a,stop-1),'Accept-Encoding':'identity'}
        if self.validator:
            h['If-Range']=self.validator
        with urllib.request.urlopen(urllib.request.Request(self.url,headers=h),timeout=18) as res:
            if res.status!=206 or self.bounds(res)!=(a,stop-1,self.size):
                raise ValueError('archive_range_changed')
            data=self.payload(res,stop-a)
        self.pos=stop
        return data


def download(directory, tag):
    name,revision=tag['name'],tag['commit']['id']
    if not re.fullmatch(r'\d+(?:\.\d+){1,3}',name) or not re.fullmatch(r'[0-9a-f]{40}',revision):
        raise ValueError('invalid_release_identity')
    dest=Path(directory)/('ypk-'+name+'-'+revision[:12])
    ready=dest/'archive.json'
    if ready.exists():
        return json.loads(ready.read_text('utf8'))
    dest.mkdir(parents=True,exist_ok=True)
    remote=ArchiveRanges(CDN.format(name))
    with zipfile.ZipFile(remote) as z:
        members=[m for m in z.infolist() if re.fullmatch(r'script/[\w-]+\.lua',m.filename,re.ASCII)
                 or m.filename in ('test-release.cdb','test-update.cdb')]
        names=[m.filename for m in members]
        if len(set(names))!=len(names) or 'test-release.cdb' not in names or 'test-update.cdb' not in names:
            raise ValueError('incomplete_or_ambiguous_archive')
        if not any(n.startswith('script/') for n in names) or sum(m.file_size for m in members)>65*1024*1024:
            raise ValueError('invalid_script_extent')
        spans=[]
        for m in sorted(members,key=lambda e:e.header_offset):
            start=m.header_offset
            end=min(remote.size,start+30+len(m.filename.encode())+len(m.extra)+m.compress_size+48)
            if spans and start-spans[-1][1]<=32768:
                spans[-1][1]=max(spans[-1][1],end)
            else:
                spans.append([start,end])
        for start,end in spans:
            remote.seek(start)
            remote.windows.append((start,remote.read(end-start)))
        files={}
        for m in members:
            path=dest/m.filename
            data=z.read(m)   # verifies ZIP CRC before publication
            if m.filename.endswith('.cdb') and not data.startswith(b'SQLite format 3\0'):
                raise ValueError('invalid_card_database')
            path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists() or path.read_bytes()!=data:
                path.write_bytes(data)
            files[m.filename]=hashlib.sha256(data).hexdigest()
    proof=dict(tag=name, revision=revision, url=remote.url, etag_or_modified=remote.validator,
               committed=tag['commit']['committed_date'], captured_at=time.time(), root=str(dest.resolve()),
               transferred=remote.used, archive_size=remote.size, files=files)
    write_json(ready,proof)
    return proof
