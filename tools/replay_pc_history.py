"""Reuse already qualified historical card facts in a single PC import or generation process."""
import sqlite3
from pathlib import Path

ARCHIVE = 'pc-20261202-primary508'
REVISION = '8ffa4ff4c4909e213126d28be504682bfaee69fa'


def facts(pc, C, local):
    batch = pc.batch(ARCHIVE)
    folder = batch/'output' if local else batch/'returned/output'
    info = pc.read(batch/'batch.json', {})
    proof = pc.read(folder/'primary-proof.json', {})
    if not proof or (not local and not (batch/'repair508-acceptance.json').exists()):
        return {}
    C.require(proof.get('project')==627 and proof.get('revision')==REVISION
              and C.json_hash(proof)==info.get('identity_source_proof_sha256'), 'archive_receipt_changed')
    dbfile = folder/'primary-RV02.cdb'
    C.require(pc.sha(dbfile)==proof['files']['RV02.cdb'],'historical_card_database_changed')
    verified = {}
    with sqlite3.connect(dbfile.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as db:
        for code, variants in proof['added_history'].items():
            filename='c%s.lua'%int(code)
            data=(folder/('primary-'+filename)).read_bytes()
            row=db.execute('SELECT setcode,type,atk,def,level,race,attribute FROM datas WHERE id=?',(int(code),)).fetchone()
            C.require(row and C.sha(data)==proof['files'][filename], 'historical_card_or_script_changed')
            script=data.decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
            entries=[dict(identity=C.script_identity(data),face=list(row),script=script)]
            C.require(entries==variants,'historical_identity_changed')
            verified[code]=entries
    return verified


def view(pc, C, target, additions):
    base=pc.read(pc.cache()/'identity-history.json')
    for code, variants in additions.items():
        if code not in base:
            base[code]=variants
        else:
            for row in variants:
                if row not in base[code]:
                    base[code]=base[code]+[row]
    return dict(target,_identity_history=base)
