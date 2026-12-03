#!/usr/bin/env python3
"""Maintain isolated, immutable playback environments and conservative identity history."""
from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot.replay_compat import (N, atomic_json, json_hash, read_json, sha,
                               script_identity, verified_mappings)

DATABASE = 'https://raw.githubusercontent.com/mycard/ygopro-database/{revision}/locales/zh-CN/cards.cdb'
SCRIPTS = 'https://api.github.com/repos/Fluorohydride/ygopro-scripts/commits/master'
DB_COMMIT = 'https://api.github.com/repos/mycard/ygopro-database/commits/master'


def script_path(root, name):
    for directory in ('expansions/script', 'script'):
        p = Path(root) / directory / name
        if p.is_file(): return p
    return None


def describe(root, engine, provenance):
    root, engine = Path(root), Path(engine)
    cards = N.CardDB(root)
    scripts = {}
    for directory in ('script', 'expansions/script'):
        for p in sorted((root / directory).glob('*.lua')):
            scripts[p.name] = sha(p.read_bytes())
    rows = {str(code): json_hash(vars(row)) for code, row in cards.rows.items()}
    identities = {}
    for code, row in cards.rows.items():
        p = script_path(root, 'c%d.lua' % code)
        if p:
            identities[str(code)] = dict(identity=script_identity(p.read_bytes()),
                face=[row.setcode, row.type, row.attack, row.defense, row.level, row.race, row.attribute])
    body = dict(cards=rows, scripts=scripts, engine=sha(engine.read_bytes()),
                databases={p.relative_to(root).as_posix(): sha(p.read_bytes()) for p in
                    [root/'cards.cdb', *sorted((root/'expansions').glob('*.cdb'))] if p.is_file()})
    version = json_hash(body)
    return dict(body, version=version, root=str(root.resolve()), engine_path=str(engine.resolve()),
                identities=identities, provenance=provenance, captured_at=time.time())


def capture(cache, source, engine, role, provenance, *, resume=False):
    """Copy only card definitions/scripts/core; never touch the statistics environment."""
    if resume:
        engine_sha = sha(Path(engine).read_bytes())
        for path in sorted((Path(cache)/'environments').glob(role+'-*/manifest.json')):
            saved = read_json(path, {})
            if (saved.get('provenance') == provenance and saved.get('engine') == engine_sha
                    and (path.parent/'cards.cdb').is_file() and Path(saved['engine_path']).is_file()):
                # Bootstrap is pinned to its already captured inputs. Daily refresh below
                # still scans the live source; a retry must not rebuild completed stages.
                return path.parent.relative_to(cache).as_posix(), saved
    manifest = describe(source, engine, provenance)
    relative = 'environments/%s-%s' % (role, manifest['version'])
    destination = Path(cache) / relative
    if not (destination / 'manifest.json').is_file():
        destination.mkdir(parents=True, exist_ok=True)
        for name in ('cards.cdb',):
            shutil.copy2(Path(source) / name, destination / name)
        for name in ('expansions', 'expansions/script', 'script'):
            (destination / name).mkdir(parents=True, exist_ok=True)
        for p in (Path(source) / 'expansions').glob('*.cdb'):
            shutil.copy2(p, destination / 'expansions' / p.name)
        for name in ('script', 'expansions/script'):
            for p in (Path(source) / name).glob('*.lua'):
                shutil.copy2(p, destination / name / p.name)
        core = destination / ('ocgcore.dll' if os.name == 'nt' else 'ocgcore.so')
        shutil.copy2(engine, core)
        manifest.update(root=str(destination.resolve()), engine_path=str(core.resolve()))
        atomic_json(destination / 'manifest.json', manifest)
    return relative, read_json(destination / 'manifest.json')


def maintain_mapping(cache, sources, target):
    history = read_json(Path(cache) / 'identity-history.json', {})
    for relative in sources:
        env = read_json(Path(cache) / relative / 'manifest.json')
        for code, identity in env['identities'].items():
            if int(code) < 100000000: continue
            script = script_path(env['root'], 'c%s.lua' % code)
            card = dict(identity, script=script.read_text(encoding='utf-8-sig'))
            variants = history.setdefault(code, [])
            if card not in variants: variants.append(card)
    atomic_json(Path(cache) / 'identity-history.json', history)
    needed = {(v['identity'], tuple(v['face'])) for variants in history.values() for v in variants}
    candidates = {}
    for code, identity in target['identities'].items():
        if (identity['identity'], tuple(identity['face'])) in needed:
            script = script_path(target['root'], 'c%s.lua' % code)
            candidates[code] = dict(identity, script=script.read_text(encoding='utf-8-sig'))
    mappings, conflicts = verified_mappings(history, candidates)
    payload = dict(mappings=mappings, conflicts=conflicts)
    payload['version'] = json_hash([payload, history])
    payload['updated_at'] = time.time()
    atomic_json(Path(cache) / 'mappings.json', payload)
    return payload


def fetch(url, limit, deadline):
    request = urllib.request.Request(url, headers={'User-Agent': 'ygobot-replay-compat/1'})
    data = bytearray()
    with urllib.request.urlopen(request, timeout=min(20, max(1, deadline-time.monotonic()))) as response:
        while True:
            if time.monotonic() >= deadline: raise TimeoutError('environment_download_budget')
            chunk = response.read(65536)
            if not chunk: break
            data.extend(chunk)
            if len(data) > limit: raise ValueError('environment_download_too_large')
    return bytes(data)


def refresh_official(cache, engine, current, budget=75):
    deadline = time.monotonic() + budget
    commits = [json.loads(fetch(url, 1024*1024, deadline))['sha'] for url in (DB_COMMIT, SCRIPTS)]
    revision = dict(database_commit=commits[0], scripts_commit=commits[1])
    if current.get('official_revisions') == revision: return current['target'], revision
    staging = Path(cache) / 'official-staging'
    # This directory contains only this updater's unfinished download, never published data.
    if staging.exists():
        if staging.resolve().parent != Path(cache).resolve(): raise ValueError('unsafe_staging')
        shutil.rmtree(staging)
    (staging / 'script').mkdir(parents=True)
    (staging / 'cards.cdb').write_bytes(fetch(DATABASE.format(revision=commits[0]), 16*1024*1024, deadline))
    archive = fetch('https://api.github.com/repos/Fluorohydride/ygopro-scripts/tarball/' + commits[1],
                    40*1024*1024, deadline)
    total = 0
    with tarfile.open(fileobj=io.BytesIO(archive), mode='r:gz') as tar:
        for member in tar:
            parts = Path(member.name).parts[1:]
            if member.isfile() and len(parts) == 1 and parts[0].endswith('.lua'):
                if member.size > 2*1024*1024: raise ValueError('script_too_large')
                total += member.size
                if total > 100*1024*1024: raise ValueError('scripts_too_large')
                (staging / 'script' / parts[0]).write_bytes(tar.extractfile(member).read())
    if not (staging / 'script/utility.lua').is_file(): raise ValueError('incomplete_script_archive')
    relative, _ = capture(cache, staging, engine, 'target', revision)
    return relative, revision


def update(cache, source, engine, *, target_seed=None, refresh=False, extra_source=None):
    cache = Path(cache)
    current = read_json(cache / 'current.json', {})
    sources = current.get('sources', [])
    for p in sorted((cache/'environments').glob('source-*/manifest.json')):
        relative = p.parent.relative_to(cache).as_posix()
        if relative not in sources: sources.append(relative)
    source_relative, _ = capture(cache, source, engine, 'source', {'source': str(source)}, resume=not current)
    if source_relative not in sources: sources.append(source_relative)
    if extra_source:
        extra, _ = capture(cache, extra_source, engine, 'source', {'source': str(extra_source)}, resume=not current)
        if extra not in sources: sources.append(extra)
    target = current.get('target')
    if target_seed:
        target, _ = capture(cache, target_seed, engine, 'target', {'seed': str(target_seed)}, resume=not current)
    revision = current.get('official_revisions')
    if refresh:
        target, revision = refresh_official(cache, engine, current)
    if not target: raise ValueError('target_environment_not_initialized')
    target_env = read_json(cache / target / 'manifest.json')
    mapping = maintain_mapping(cache, sources, target_env)
    history = read_json(cache/'identity-history.json', {})
    entries = {code: json_hash([mapping['mappings'].get(code), mapping['conflicts'].get(code), history.get(code, [])])
               for code in mapping['mappings'].keys() | mapping['conflicts'].keys()}
    current.update(sources=sources, target=target, mapping_version=mapping['version'],
                   mapping_entries=entries, official_revisions=revision, refreshed_at=time.time())
    atomic_json(cache / 'current.json', current)
    return current


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--root', default='/opt/ygobot')
    p.add_argument('--source', default='')
    p.add_argument('--target-seed')
    p.add_argument('--extra-source')
    p.add_argument('--refresh', action='store_true')
    args = p.parse_args()
    root = Path(args.root)
    current = update(root/'data/replay-compat', Path(args.source) if args.source else root/'ygopro',
                     root/'runtime'/('ocgcore.dll' if os.name == 'nt' else 'ocgcore.so'),
                     target_seed=args.target_seed, refresh=args.refresh, extra_source=args.extra_source)
    print(json.dumps({k: current[k] for k in ('target', 'mapping_version', 'refreshed_at')}))


if __name__ == '__main__': main()
