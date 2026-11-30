"""Launch tools/watch_worker.py with an isolated watch data dir per worker.

The worker normally uses /opt/ygobot/data/session.json; two workers with
different accounts would overwrite each other's session and re-login every
minute. This wrapper gives each worker its own data dir before importing.
"""
import pathlib
import runpy
import sys

sys.path.insert(0, "/opt/ygobot")
import watch  # noqa: E402

name = sys.argv[1]
data = pathlib.Path("/opt/ygobot/data/test-watch/data") / name
watch.configure_paths(pathlib.Path("/opt/ygobot"), data)
sys.argv = ["/opt/ygobot/tools/watch_worker.py"] + sys.argv[2:]
runpy.run_path("/opt/ygobot/tools/watch_worker.py", run_name="__main__")
