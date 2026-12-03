"""Recover failed PC batch items using dated official scripts and the installed native verifier."""
import argparse
import base64
import collections
import contextlib
import datetime
import fcntl
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

if __name__ == '__main__':
    sys.path.insert(0, '/opt/ygobot')
from bot import replay_compat as C
from tools import replay_pc_batch as pc
from tools.repair_replays import compact, identity_key
from tools.refresh_replay_environment import script_path

REPOSITORY = 'https://code.moenext.com/api/v4/projects/627/repository'
RULE = 'recording-date-and-unique-choice-v1'
ORIGINAL_TRANSLATOR = C.ChoiceTranslator


class RecordedChoice(ORIGINAL_TRANSLATOR):
    def match(self, old, new):
        def position(key):
            if not isinstance(key, tuple) or len(key) != 5:
                return None
            tail = key[4][1]
            return (key[:4], key[4][0], tail[0]) if isinstance(tail, tuple) else None

        fixed = []
        for key in old:
            place = position(key)
            if place is not None and key[4][1][1] == 0:
                before = [k for k in old if position(k) == place]
                after = [k for k in new if position(k) == place]
                if len(before) == len(after) == 1 and (after[0][4][1][1] >> 4) == key[0]:
                    key = after[0]
            fixed.append(key)
        return super().match(fixed, new)

    def idle_effects(self, old, new):
        try:
            return self.match(old, new)
        except C.N.ReplayError:
            return super().idle_effects(old, new)

    def _translate(self, kind, old, new, response):
        if kind != 16:
            return super()._translate(kind, old, new, response)
        for body in (old, new):
            C.require(len(body) >= 11 and len(body) == 11 + 14 * body[1], 'invalid_chain_layout')
        C.require(old[0] == new[0] and old[3:11] == new[3:11], 'chain_constraints_changed')
        if response[:4] == bytes.fromhex('ffffffff'):
            C.require(not any(body[12 + 14 * i] for body in (old, new) for i in range(body[1])),
                      'forced_chain_cannot_be_declined')
            return response
        def keys(body):
            return self.records(body, 11, body[1], 14, code_offset=2, description_offset=10)
        indexes = self.match(keys(old), keys(new))
        value = self.u32(response)
        C.require(value < len(indexes), 'chain_selection_out_of_range')
        return struct.pack('<I', indexes[value]) + response[4:]


def fetch_json(url):
    with urllib.request.urlopen(url, timeout=8) as response:
        data = response.read(2 * 1024 * 1024 + 1)
    if len(data) > 2 * 1024 * 1024:
        raise ValueError('official_response_too_large')
    return json.loads(data)


class OfficialHistory:
    def __init__(self, directory):
        self.root = Path(directory)
        self.root.mkdir(parents=True, exist_ok=True)

    def script(self, code, start):
        name = 'c%d.lua' % int(code)
        index = self.root / (name + '.history.json')
        catalog = C.read_json(index, {})
        if time.time() - catalog.get('at', 0) >= 86400:
            # New official commits are discovered without changing converter code.
            path = urllib.parse.quote('script/' + name, safe='')
            commits = fetch_json(REPOSITORY + '/commits?per_page=100&path=' + path)
            catalog = dict(at=time.time(), commits=[(r['id'], r['committed_date']) for r in commits])
            C.atomic_json(index, catalog)
        revision = next((rev for rev, iso in catalog['commits']
                         if datetime.datetime.fromisoformat(iso).timestamp() <= start), None)
        if not revision:
            if len(catalog['commits']) < 100:
                return None
            until = datetime.datetime.fromtimestamp(start, datetime.timezone.utc).isoformat()
            args = urllib.parse.urlencode(dict(path='script/' + name, until=until, per_page=1))
            rows = fetch_json(REPOSITORY + '/commits?' + args)
            if not rows:
                return None
            revision = rows[0]['id']
        if not re.fullmatch('[a-f0-9]{40}', revision):
            raise ValueError('invalid_official_commit')
        dest = self.root / revision / name
        missing = dest.with_suffix('.absent')
        if missing.exists():
            return None
        dest.parent.mkdir(parents=True, exist_ok=True)
        meta = C.read_json(dest.with_suffix('.json'), {})
        if not dest.is_file() or not meta:
            url = REPOSITORY + '/files/' + urllib.parse.quote('script/' + name, safe='') + '?ref=' + revision
            try:
                file = fetch_json(url)
            except urllib.error.HTTPError as err:
                if err.code != 404:
                    raise
                missing.touch()
                return None
            data = base64.b64decode(file['content'])
            C.require(file['file_path'] == 'script/' + name and C.sha(data) == file['content_sha256'],
                      'official_script_identity_changed')
            tmp = dest.with_suffix('.part')
            tmp.write_bytes(data)
            os.replace(tmp, dest)
            meta = dict(revision=revision, sha256=C.sha(data), project=627, path='script/' + name)
            C.atomic_json(dest.with_suffix('.json'), meta)
        data = dest.read_bytes()
        C.require(C.sha(data) == meta['sha256'], 'cached_official_script_changed')
        return meta, data


@contextlib.contextmanager
def source_scripts(files, env=None):
    core = C.N.Core
    database = C._card_database
    class ArchiveCore(core):
        def _script_bytes(self, name):
            base = Path(name.replace(chr(92), '/')).name
            return files[base] if base in files else super()._script_bytes(name)
    try:
        if files:
            C.N.Core = ArchiveCore
        if env and env.get('_formal_rows'):
            from copy import copy
            def augmented(root,version):
                original=database(root,version)
                result=copy(original)
                result.rows=dict(original.rows)
                result.rows.update(env['_formal_rows'])
                return result
            C._card_database=augmented
        yield
    finally:
        C.N.Core = core
        C._card_database = database


def matching_faces(env, target, mapping):
    for code, formal in mapping.items():
        old = env['identities'].get(str(code), {})
        new = target['identities'].get(str(formal), {})
        if not old or not new or not identity_key(old['identity']) or identity_key(old['identity']) != identity_key(new['identity']):
            return False
        if len(old['face']) != 7 or len(new['face']) != 7 or old['face'][1:] != new['face'][1:]:
            return False
    return True


def generate(record, env, target, files, proof, scratch):
    source = Path(record['source_path'])
    digest = record['digest']
    mapping = {int(k): v for k, v in record['mapping'].items()}
    C.require(C.sha(source.read_bytes()) == digest and record['tool'] == C.tool_version(), 'source_or_verifier_changed')
    original_core = C.N.Core
    with source_scripts(files,env):
        old = C.native_replay(source, env, mapping=mapping, timeout=25, capture_trace=True)
    facts = dict(reference=compact(old), provenance=proof, native_calls=1)
    if old['playback'] not in C.GOOD:
        return None, facts
    merged = fusion_candidate(record, target, old, proof, scratch, facts)
    if merged is not None:
        return merged
    C.patch_replay(source, scratch, mapping)
    try:
        C.ChoiceTranslator = RecordedChoice
        converted = C.native_replay(scratch, target, mapping=mapping, reference=old, timeout=25, capture_trace=True)
    finally:
        C.ChoiceTranslator = ORIGINAL_TRANSLATOR
    facts.update(translation=compact(converted), native_calls=2)
    if not C.equivalent(old, converted):
        return None, facts
    responses = [bytes.fromhex(t['response']) for t in converted['trace']]
    C.require(len(responses) == old['responses_total'], 'record_count_changed')
    replacements = C.patch_replay(source, scratch, mapping, responses)
    C.require(C.N.Core is original_core and C.ChoiceTranslator is ORIGINAL_TRANSLATOR, 'generator_not_restored')
    final = C.native_replay(scratch, target, timeout=25, capture_trace=True)
    facts.update(verification=compact(final), native_calls=3)
    if not C.equivalent(old, final) or final['trace'] != converted['trace']:
        return None, facts
    C.require(C.sha(source.read_bytes()) == digest, 'original_changed_during_conversion')
    result = dict(record, status='repaired', acceptance='native_playback', checked_at=time.time(),
                  replacements=replacements, verification=compact(final), dependencies=final['dependencies'],
                  copy_sha256=C.sha(scratch.read_bytes()), generation_reference=dict(environment=env['version'], report=compact(old)),
                  generation_translation=compact(converted), generation_tool=dict(kind=RULE,
                  sha256=C.sha(Path(__file__).read_bytes().replace(b'\r\n', b'\n')), verifier_tool=C.tool_version(), source=proof))
    result.pop('reason', None)
    return result, facts


def candidates(record, target, sources, history):
    mapping = record.get('mapping', {})
    if not mapping:
        return
    if record.get('reason') == 'translation_semantics_not_proven':
        failure = record.get('translation', {}).get('failure', {})
        if failure.get('prompt_type') not in (11, 16):
            return
        reference = record.get('reference', {}).get('environment')
        if reference in sources and matching_faces(sources[reference], target, mapping):
            env = sources[reference]
            yield env, {}, dict(kind='recorded_choice', base=env['version'])
        return
    if record.get('reason') != 'no_playable_historical_source':
        return
    source = Path(record['source_path'])
    with source.open('rb') as stream:
        header = stream.read(24)
    start = struct.unpack_from('<I', header, 20)[0]
    if header[:4] != b'yrp2' or not (946684800 < start <= time.time()+3600):
        return
    checks={c['environment']:c['report'] for c in record.get('source_checks',[])}
    for relative,base in sources.items():
        warnings=checks.get(relative,{}).get('warnings',[])
        missing={int(c) for w in warnings for c in re.findall(r'缺少卡片[：:]\s*(\d+)',w)}
        if not missing or not matching_faces(base,target,mapping):
            continue
        replay=C.N.parse_replay(source)
        codes={c for side in replay.main+replay.extra for c in side}|missing
        absent={c for c in codes if c<100000000 and str(c) not in base['cards'] and str(c) in target['cards']}
        if not missing.issubset(absent):
            continue
        rows=C._card_database(target['root'],target['version']).rows
        files={}
        for c in absent:
            name='c%d.lua'%c
            if name not in base['scripts'] and name in target['scripts']:
                path=script_path(target['root'],name)
                data=path.read_bytes()
                C.require(C.sha(data)==target['scripts'][name],'formal_script_changed')
                files[name]=data
        cards=dict(base['cards'],**{str(c):target['cards'][str(c)] for c in absent})
        scripts=dict(base['scripts'],**{k:C.sha(v) for k,v in files.items()})
        additions={str(c):cards[str(c)] for c in absent}
        version=C.json_hash([base['version'],additions,{k:scripts[k] for k in files}])
        yield dict(base,cards=cards,scripts=scripts,version=version,_formal_rows={c:rows[c] for c in absent}),files,dict(
            kind='missing_formal_definitions',base=base['version'], cards=additions,formal=target['version'])
    catalog = C.read_json(history.root.parent/'validated-sources.json', [])
    for item in catalog:
        if not (item['code'] in mapping and item['since'] <= start < item['until']):
            continue
        env = C.read_json(Path(item['manifest']), {})
        if env.get('version') != item['version'] or env.get('engine') != target['engine']:
            continue
        if matching_faces(env, target, mapping):
            yield env, {}, dict(kind='proven_archive_cohort', base=env['version'], recorded_at=start,
                                rule_source=item, provenance=env['provenance'])
    dated = {code: history.script(int(code), start) for code in sorted(mapping)}
    # Keep retained sources independent. An archive is a candidate, never a claim
    # that these bytes actually ran on the recording server.
    for relative, base in sources.items():
        if not matching_faces(base, target, mapping):
            continue
        files, entries = {}, {}
        for code, fetched in dated.items():
            if not fetched:
                continue
            meta, data = fetched
            name = 'c%s.lua' % code
            if base['scripts'].get(name) == meta['sha256']:
                continue
            before = script_path(base['root'], name)
            if before and before.read_bytes().replace(b'\r\n', b'\n') == data.replace(b'\r\n', b'\n'):
                continue
            if identity_key(C.script_identity(data)) != identity_key(target['identities'][str(mapping[code])]['identity']):
                continue
            files[name], entries[name] = data, meta
        if not files:
            continue
        scripts = dict(base['scripts'], **{k: v['sha256'] for k,v in entries.items()})
        version = C.json_hash([base['version'], {k: v['sha256'] for k,v in entries.items()}])
        yield dict(base, scripts=scripts, version=version), files, dict(
            kind='dated_official_scripts', base=base['version'], relative=relative,
            recorded_at=start, project=627, files=entries)


def material_key(record, source, target, proof):
    replay = C.N.parse_replay(Path(record['source_path']))
    deck = {str(c) for side in replay.main + replay.extra for c in side}
    ids = deck | {str(c) for c in record['mapping'].values()}
    scripts = {'c%s.lua' % c for c in ids}
    for report in [record.get('reference', {}).get('report', {}), record.get('direct_playback', {}),
                   *[r.get('report', {}) for r in record.get('source_checks', [])]]:
        deps = report.get('dependencies', {})
        ids.update(deps.get('cards', {}))
        scripts.update(deps.get('scripts', {}))
    # Include shared script libraries and card/script dependencies from prior reports.
    scripts.update(n for env in (source, target) for n in env['scripts'] if not re.fullmatch(r'c\d+\.lua', n))
    def relevant(env):
        return [env['engine'], {c: env['cards'].get(c) for c in sorted(ids)},
                {k: env['scripts'].get(k) for k in sorted(scripts)}]
    return C.json_hash([RULE, record['tool'], record['digest'], record['mapping'],
                        relevant(source), relevant(target), proof['kind']])


def recover_item(record, target, sources, history, ledger, scratch, accept):
    def inputs():
        yield from candidates(record, target, sources, history)
        if hasattr(C,'client_rule_codes'):
            from replay_pc_repository import PublishedSources
            if not hasattr(history,'server_sources'):history.server_sources=PublishedSources(pc.cache())
            with Path(record['source_path']).open('rb') as stream:header=stream.read(24)
            if header[:4]==b'yrp2':
                yield from history.server_sources.candidates(int.from_bytes(header[20:24],'little'),record.get('mapping',{}),target)
    for env, files, proof in inputs():
        if proof['kind'] in ('published_server_job','reconstructed_clear_server'):
            import replay_pc_choices as choices
            key=C.json_hash([record['tool'],record['digest'],record.get('mapping',{}),target['version'],
                             env['version'],C.sha(Path(choices.__file__).read_bytes())])
        else:key = material_key(record, env, target, proof)
        evidence = ledger / record['digest'] / (key + '.json')
        prior = C.read_json(evidence,{})
        if prior.get('outcome')=='pending' and hasattr(C,'client_rule_codes'):
            import replay_pc_fusion as fusion
            scripts=prior.get('facts',{}).get('reference',{}).get('dependencies',{}).get('scripts',{})
            if fusion.applicable(scripts,target):
                revision=C.sha(Path(fusion.__file__).read_bytes())
                if prior.get('facts',{}).get('fusion_revision')!=revision:
                    key=C.json_hash([key,revision])
                    evidence=evidence.with_name(key+'.json')
                    prior=C.read_json(evidence,{})
        if prior:
            if prior.get('outcome')=='repaired' and prior.get('output'):
                from shutil import copyfile
                path=Path(prior['output'])
                saved=pc.read(path,{})
                copy=path.with_suffix('.yrp')
                if saved.get('digest')==record['digest'] and saved.get('target_version')==target['version'] and C.compatible(saved,target) and copy.is_file():
                    copyfile(copy,scratch)
                    try:accept(saved,scratch)
                    finally:scratch.unlink(missing_ok=True)
                    return True
            continue
        try:
            if proof['kind'] in ('published_server_job','reconstructed_clear_server'):
                result,facts=generate_published(record,env,target,files,proof,scratch)
            else:result, facts = generate(record, env, target, files, proof, scratch)
            if result:
                output=accept(result, scratch)
            if 'timeout' not in str(facts.get('reference', {}).get('warnings', [])) and 'timeout' not in str(facts.get('translation', {}).get('warnings', [])) and 'timeout' not in str(facts.get('verification', {}).get('warnings', [])):
                C.atomic_json(evidence, dict(rule=RULE, material=key, digest=record['digest'],
                              outcome='repaired' if result else 'pending', output=str(output) if result else None,
                              facts=facts, at=time.time()))
            if result:
                return True
        finally:
            scratch.unlink(missing_ok=True)
    return False


def fusion_candidate(record, target, old, proof, scratch, facts):
    """Use only the approved two-confirmation rule, with independent target proof."""
    if not hasattr(C,'client_rule_codes'):
        return None
    import replay_pc_fusion as fusion
    if not fusion.applicable(old['dependencies']['scripts'],target):
        return None
    revision=C.sha(Path(fusion.__file__).read_bytes())
    facts['fusion_revision']=revision
    mapping={int(k):v for k,v in record.get('mapping',{}).items()}
    pairs=fusion.confirmations(old,target,mapping)
    if not pairs:
        return None
    source=Path(record['source_path'])
    try:
        product, result=fusion.transform(source,scratch,mapping,target,old,pairs)
    except C.N.ReplayError as exc:
        facts.update(conversion_error=str(exc),fusion_confirmations=pairs)
        return None,facts
    facts.update(result,native_calls=facts['native_calls']+result['native_calls'])
    if not product:return None,facts
    final,changes=product
    C.require(C.sha(source.read_bytes())==record['digest'] and C.tool_version()==record['tool'],
              'fusion_source_or_verifier_changed')
    row=dict(record,status='repaired',acceptance='native_playback',checked_at=time.time(),replacements=changes,
             copy_sha256=C.sha(scratch.read_bytes()),dependencies=final['dependencies'],verification=result['verification'],
             generation_reference=dict(source=proof,report=facts['reference'],loaded_scripts=facts.get('loaded_scripts',{})),
             generation_translation=result['translation'],
             input_accounting={k:result[k] for k in ('source_records','target_records','fusion_confirmations','field_permutations')},
             generation_tool=dict(kind='bound_fusion_confirmation',sha256=revision,
                 choice_generator_sha256=C.sha(Path(fusion.choices.__file__).read_bytes()),verifier_tool=record['tool'],source=proof))
    row.pop('reason',None)
    return row,facts


def generate_published(record,env,target,files,proof,scratch):
    import replay_pc_choices as choices
    source=Path(record['source_path'])
    C.require(C.sha(source.read_bytes())==record['digest'],'changed_original')
    mapping={int(k):v for k,v in record.get('mapping',{}).items()}
    files.touched={}
    with source_scripts(files,env):
        old=C.native_replay(source,env,mapping=mapping,timeout=40,capture_trace=True)
    ref=compact(old)
    facts=dict(reference=ref,source=proof,loaded_scripts=dict(files.touched),native_calls=1)
    if old['playback'] not in C.GOOD:return None,facts
    merged=fusion_candidate(record,target,old,proof,scratch,facts)
    if merged is not None:return merged
    try:result,first=choices.transform(source,scratch,mapping,target,old)
    except C.N.ReplayError as error:
        facts['conversion_error']=str(error)
        return None,facts
    facts.update(first)
    facts['native_calls']=1+first['native_calls']
    failure=first['translation'].get('failure',{})
    if not result and failure.get('error')=='prompt meaning changed: type 24':
        try:result,second=choices.transform(source,scratch,mapping,target,old,combine_zones=True)
        except C.N.ReplayError as error:
            facts['conversion_error']=str(error)
            return None,facts
        facts['initial_translation']=first['translation']
        facts.update(second)
        facts['native_calls']=1+first['native_calls']+second['native_calls']
    if not result and failure.get('error')=='reordered_card_instance_ambiguous':
        probes=C.read_json(pc.cache()/'pc-recovery/instance-readers.json',{})
        source_probe=choices.instance_observer(env['engine'],probes)
        target_probe=choices.instance_observer(target['engine'],probes)
        if source_probe and target_probe:
            states=[]
            field=C.field_state
            def capture(core,duel,mapping):
                snapshot=field(core,duel,mapping)
                states.append(source_probe(core,duel,snapshot))
                return snapshot
            try:
                C.field_state=capture
                with source_scripts(files,env):
                    old=C.native_replay(source,env,mapping=mapping,timeout=40,capture_trace=True)
            finally:C.field_state=field
            if old['playback'] in C.GOOD and len(states)==len(old['trace'])+1:
                try:result,second=choices.transform(source,scratch,mapping,target,old,source_instances=states,read_instances=target_probe)
                except C.N.ReplayError as error:
                    facts['conversion_error']=str(error)
                    return None,facts
                ref=compact(old)
                facts.update(second,reference=ref,instance_readers={k:probes[k] for k in (env['engine'],target['engine'])})
                facts['native_calls']=2+first['native_calls']+second['native_calls']
    if not result:return None,facts
    final,changes=result
    C.require(C.sha(source.read_bytes())==record['digest'],'original_changed_during_conversion')
    saved=dict(record,status='repaired',acceptance='native_playback',checked_at=time.time(),replacements=changes,
               dependencies=final['dependencies'],verification=compact(final),copy_sha256=C.sha(scratch.read_bytes()),
               generation_reference=dict(environment=env['version'],report=ref,loaded_scripts=facts['loaded_scripts']),
               generation_translation=facts['translation'],input_accounting={k:facts[k] for k in (
                   'source_records','target_records','zone_groups','field_permutations')},
               generation_tool=dict(kind=proof['kind'],sha256=C.sha(Path(__file__).read_bytes()),
                   converter_sha256=C.sha(Path(choices.__file__).read_bytes()),verifier_tool=C.tool_version(),source=proof))
    saved.pop('reason',None)
    return saved,facts


def seed_prior(name, manifest, expected):
    dest = pc.batch(name)
    info = pc.read(dest/'batch.json')
    C.require(pc.read(dest/'verified.json')['identity']==C.json_hash(info), 'verified_input_required')
    saved = pc.read(manifest)
    C.require(C.json_hash(saved)==expected, 'follow_reports_changed')
    from replay_pc_client_generation import seed_proven
    seed_proven(name)
    current = info['current']
    target = pc.read(pc.cache()/current['target']/'manifest.json')
    target.update(mapping_version=current['mapping_version'], mapping_entries=current['mapping_entries'])
    for item in info['items']:
        row = saved.get(item['digest'], {})
        path = dest/'output'/(item['digest']+'.json')
        if path.exists() or row.get('status') not in ('pending','failed'):
            continue
        key = C.json_hash([target['version'],current['mapping_version'],info['tool'],current['sources']])
        if row.get('attempt_key') != key:
            continue
        pc.checked_record(row, info, target, item, dest/'output'/(item['digest']+'.yrp'))
        pc.write(path, dict(row, source_path=str(pc.ROOT/item['path'])))


def recover_identity(record, target, history, ledger, scratch, accept):
    from tools.repair_replays import identity_candidates
    source=Path(record['source_path'])
    replay=C.N.parse_replay(source)
    codes={c for deck in replay.main+replay.extra for c in deck}
    mappings=pc.read(pc.cache()/'mappings.json')['mappings']
    known={int(k):v for k,v in mappings.items() if int(k) in codes}
    proposed,evidence=identity_candidates(codes,history['_identity_history'],target,known)
    if not proposed:
        return False
    key=C.json_hash(['archived-identity-only-v1',record['tool'],record['digest'],proposed,evidence,
                     target['engine'],{str(c):[target['cards'].get(str(c)),target['scripts'].get('c%d.lua'%c)]
                                       for c in (codes|set(proposed.values()))}])
    file=ledger/record['digest']/(key+'.json')
    if file.exists():
        return False
    C.require(C.sha(source.read_bytes())==record['digest'] and record['tool']==C.tool_version(),'original_or_tool_changed')
    try:
        replacements=C.patch_replay(source,scratch,proposed)
        final=C.native_replay(scratch,target,timeout=25,capture_trace=True)
        passed=final['playback'] in C.GOOD and final['responses_consumed']==len(replay.responses)
        if passed:
            C.require(C.sha(source.read_bytes())==record['digest'],'original_changed_after_identity_repair')
            result=dict(record,status='repaired',mapping_scope='per_replay_semantic_proof',
                        mapping=proposed,identity_candidates=evidence,replacements=replacements,
                        mapping_dependencies={str(c):target['mapping_entries'].get(str(c)) for c in codes if c>=100000000},
                        dependencies=final['dependencies'],verification=compact(final),acceptance='native_playback',
                        copy_sha256=C.sha(scratch.read_bytes()),checked_at=time.time(),
                        identity_archive='pc-20261202-primary508',generation_tool=dict(kind='archived-identity-only-v1',
                        sha256=C.sha(Path(__file__).read_bytes().replace(b'\r\n',b'\n')),verifier_tool=C.tool_version()))
            result.pop('reason',None)
            accept(result,scratch)
        if 'timeout' not in str(final.get('warnings',[])):
            C.atomic_json(file,dict(digest=record['digest'],outcome='repaired' if passed else 'pending',
                          material=key,verification=compact(final),native_calls=1))
        return passed
    finally:
        scratch.unlink(missing_ok=True)


def run_batch(name, budget, deadline, archive=False):
    dest = pc.batch(name)
    info = pc.read(dest / 'batch.json')
    C.require(pc.read(dest/'verified.json')['identity'] == C.json_hash(info) and info['tool'] == C.tool_version(),
              'verified_native_inputs_required')
    cache = pc.cache()
    current = info['current']
    target = pc.read(cache / current['target'] / 'manifest.json')
    target.update(mapping_version=current['mapping_version'], mapping_entries=current['mapping_entries'])
    sources = {rel: pc.read(cache/rel/'manifest.json') for rel in reversed(current['sources'][-3:])}
    workspace = cache/'pc-recovery'
    generation=pc.read(dest/'client-generation.json',{})
    history = OfficialHistory(workspace/'official')
    qualified=None
    checkpoint = dest/'recovery-state.json'
    state = pc.read(checkpoint, {'next': 0, 'counts': {}, 'deferred': 0})
    until = min(time.time()+budget, deadline-10)
    out = dest/'output'
    with (cache/'pc-run.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        while state['next'] < len(info['items']) and time.time() < until:
            if (cache/'pc-stop').exists():
                raise InterruptedError('pc_stop_file')
            item = info['items'][state['next']]
            digest = item['digest']
            path = out/(digest+'.json')
            record = pc.read(path)
            reason=record.get('reason')
            queued=False
            newer=generation.get('verifier')
            if record['status'] in ('pending','failed') and newer and newer!=info['tool'] and generation.get('complete'):
                bound=C.json_hash([digest,newer,target['version'],current['mapping_version'],current['sources']])
                staged=pc.read(workspace/'client-results'/newer/digest/(bound+'.json'),{})
                queued=staged.get('status') in ('passed','repaired') and staged.get('tool')==newer
            if not queued and record['status'] in ('pending','failed') and reason in ('translation_semantics_not_proven','no_playable_historical_source','no_unambiguous_verified_mapping'):
                record = dict(record, source_path=str(pc.ROOT/item['path']))
                def accept(new, scratch):
                    pc.checked_record(new, info, qualified if new.get('identity_archive') else target, item, scratch)
                    os.replace(scratch, out/(digest+'.yrp'))
                    pc.write(path, new)
                    return path
                try:
                    scratch=out/(digest+'.generating.yrp')
                    if reason=='no_unambiguous_verified_mapping' and archive:
                        from replay_pc_history import facts,view
                        if qualified is None:
                            qualified=view(pc,C,target,facts(pc,C,True))
                        if recover_identity(record,target,qualified,workspace/'attempts',scratch,accept):
                            state['identity_archive']=True
                    elif reason!='no_unambiguous_verified_mapping':
                        recover_item(record,target,sources,history,workspace/'attempts',scratch,accept)
                except (urllib.error.URLError, OSError, TimeoutError, subprocess.SubprocessError) as error:
                    state['deferred'] += 1
                    pc.write(dest/'recovery-errors'/(digest+'.json'), dict(error=str(error), retryable=True))
            result = pc.read(path)
            if result.get('identity_archive'):
                state['identity_archive']=True
            state['counts'][result['status']] = state['counts'].get(result['status'], 0)+1
            state['next'] += 1
            pc.write(checkpoint, state)
        state['complete'] = state['next'] == len(info['items'])
        if state['complete']:
            summary = pc.read(dest/'run.json')
            summary['counts'] = state['counts']
            summary['unresolved_reasons'] = dict(collections.Counter(
                row.get('reason','native_failed') for i in info['items']
                for row in [pc.read(out/(i['digest']+'.json'))] if row['status'] in ('pending','failed')))
            pc.write(dest/'run.json', summary)
        pc.write(checkpoint, state)
    return state


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--batch', required=True)
    parser.add_argument('--budget', type=int, default=120)
    parser.add_argument('--deadline', type=float, default=0)
    parser.add_argument('--seed')
    parser.add_argument('--expect')
    parser.add_argument('--archive', action='store_true')
    options = parser.parse_args()
    if options.seed:
        seed_prior(options.batch, options.seed, options.expect)
        print(json.dumps({'seeded':True}))
    else:
        print(json.dumps(run_batch(options.batch, options.budget, options.deadline,options.archive)))
