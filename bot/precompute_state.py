# -*- coding: utf-8 -*-
"""预存任务三态账本：running / blocked / idle，带优先级与阻塞原因。

所有预存任务共用 data/cache/precompute-state/<task>.json；只写状态，不参与调度决策。
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

STATE_DIR = Path('/opt/ygobot/data/cache/precompute-state')


def write(task, state, *, priority, reason=None, total=None, remaining=None,
          last_code=None, seconds=None, extra=None):
    payload = dict(task=task, state=state, priority=priority, reason=reason,
                   updated_at=time.time(), total=total, remaining=remaining,
                   last_code=last_code,
                   seconds=round(seconds, 1) if seconds is not None else None)
    if isinstance(extra, dict):
        payload.update(extra)
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        path = STATE_DIR / (str(task) + '.json')
        tmp = path.with_name(path.name + '.tmp')
        tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, path)
    except OSError:
        pass
    return payload
