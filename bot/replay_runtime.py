"""Select the installed replay verifier while already-running legacy downloaders retain their original files."""
import importlib.util
import json
from pathlib import Path
import runpy
import sys

ACTIVE=Path('/var/lib/ygobot-replay-pc-tools/replay-active.json')
_loaded={}


def verifier(expected=None):
    from . import replay_compat as baseline
    if not ACTIVE.is_file():return baseline
    try:
        config=json.loads(ACTIVE.read_text())
        key=config['tool']
        if expected and key!=expected:return baseline
        if key not in _loaded:
            import re
            if not re.fullmatch('[a-f0-9]{64}',key):raise ValueError('bad_replay_generation')
            file=ACTIVE.parent/key/'bot/replay_compat.py'
            spec=importlib.util.spec_from_file_location('bot._verified_replay_'+key,file)
            module=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if module.tool_version()!=key:raise ValueError('installed_replay_generation_changed')
            _loaded[key]=module
        return _loaded[key]
    except (KeyError,OSError,ValueError):
        if expected:raise
        return baseline


def bind(expected=None):
    """Only worker processes bind the implementation imported by the existing batch functions."""
    import bot
    module=verifier(expected)
    if expected and module.tool_version()!=expected:raise ValueError('required_replay_generation_unavailable')
    sys.modules['bot.replay_compat']=module
    bot.replay_compat=module
    return module


def select_download(original,cache_dir):
    return verifier().select_download(original,cache_dir)


if __name__=='__main__':
    sys.path.insert(0,'/opt/ygobot')
    from bot.replay_runtime import bind
    bind()
    runpy.run_path('/opt/ygobot/tools/repair_replays.py',run_name='__main__')
