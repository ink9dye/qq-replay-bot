"""Foreground QQ history: one killable worker, reaped before the next request."""
from __future__ import annotations

import asyncio
import json
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from .qq_diagnostics import (active_diagnostics, command_operation, parent_span,
                             phase, _phase_record)

MAX_LINE = 4 * 1024 * 1024
_STREAM_LOCK = threading.Lock()


def _worker_command():
    return [sys.executable, '-m', 'bot.history_worker']


async def _reap(process):
    """Cancellation of a caller must not leave a worker or an occupied slot."""
    with phase('history_worker_cleanup'):
        async def discard():
            while await process.stdout.read(65536):
                pass
        drain = asyncio.create_task(discard())
        if process.returncode is None:
            try:
                process.terminate()
            except ProcessLookupError:
                pass
            try:
                await asyncio.wait_for(process.wait(), 1)
            except asyncio.TimeoutError:
                try:
                    process.kill()
                except ProcessLookupError:
                    pass
                await process.wait()
        await drain
        _phase_record('history_worker_state', state='reaped', code=process.returncode)


async def _run(payload, timeout):
    process = None
    reply = None
    cacheable = False
    try:
        with phase('history_process'):
            # Keep creation itself inside the cleanup boundary, including cancellation.
            creation = asyncio.create_task(asyncio.create_subprocess_exec(
                *_worker_command(), cwd=str(Path(__file__).resolve().parents[1]),
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL, limit=MAX_LINE))
            try:
                process = await asyncio.shield(creation)
            except asyncio.CancelledError:
                process = await creation
                raise
            _phase_record('history_worker_state', state='started', code=process.pid)
            process.stdin.write(json.dumps(payload, ensure_ascii=True).encode('utf-8'))
            await process.stdin.drain()
            process.stdin.close()

            async def receive():
                nonlocal reply, cacheable
                for _ in range(512):
                    line = await process.stdout.readline()
                    if not line:
                        break
                    message = json.loads(line)
                    if message.get('kind') == 'event':
                        fields = message['fields']
                        fields.pop('operation', None)
                        _phase_record(message['event'], observed_at=message['at'], **fields)
                    elif message.get('kind') == 'reply':
                        from .card_search import CardReply
                        reply = CardReply(message['text'], message.get('image_url'))
                        for field in ('image_first', 'image_fallback', 'summary'):
                            if field in message:
                                setattr(reply, field, message[field])
                        cacheable = message.get('cacheable') is True
                    else:
                        raise ValueError('invalid history worker response')
                else:
                    raise ValueError('too many history worker events')
                code = await process.wait()
                if code or reply is None:
                    raise RuntimeError('history worker failed')
                _phase_record('history_worker_state', state='finished', code=code)
                return reply, cacheable

            return await asyncio.wait_for(receive(), timeout)
    finally:
        if process is not None:
            cleanup = asyncio.create_task(_reap(process))
            try:
                await asyncio.shield(cleanup)
            except asyncio.CancelledError:
                await cleanup
                raise


async def query(history, player, *, monthly=False, month_start=None,
                timeout=60, queue_timeout=120):
    """User work has normal service priority; this is not a maintenance queue."""
    from .player_history import CST
    now = history.now().astimezone(CST)
    start = month_start or now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    key = (('last_month' if month_start else 'monthly', player, start.year, start.month)
           if monthly or month_start else (player, now.year, now.month))
    cached = history.cache.get(key)
    if cached and time.monotonic() - cached[0] < 300:
        return cached[1]
    lock = getattr(history, '_foreground_lock', None)
    if lock is None:
        lock = history._foreground_lock = asyncio.Lock()
    with phase('history_queue_wait'):
        try:
            await asyncio.wait_for(lock.acquire(), queue_timeout)
        except asyncio.TimeoutError:
            _phase_record('history_worker_state', state='queue_timeout')
            return '历史查询排队超时，请稍后再试。'
    started = time.monotonic()
    try:
        with phase('history_slot_hold'):
            cached = history.cache.get(key)
            if cached and time.monotonic() - cached[0] < 300:
                return cached[1]
            payload = dict(player=player, monthly=monthly, now=now.isoformat(),
                           month_start=month_start.isoformat() if month_start else None,
                           operation=command_operation.get(), parent_span=parent_span.get())
            try:
                reply, cacheable = await _run(payload, timeout)
            except asyncio.TimeoutError:
                _phase_record('history_worker_state', state='timed_out',
                              elapsed_ms=round((time.monotonic()-started)*1000, 3))
                reply, cacheable = '历史查询超时，请稍后再试。', False
            except asyncio.CancelledError:
                _phase_record('history_worker_state', state='cancelled')
                raise
            except Exception as exc:
                _phase_record('history_worker_state', state='failed', error_type=type(exc).__name__,
                              elapsed_ms=round((time.monotonic()-started)*1000, 3))
                reply, cacheable = '历史查询失败，请稍后再试。', False
            if cacheable:
                history.cache[key] = (time.monotonic(), reply)
                history.cache.move_to_end(key)
                while len(history.cache) > 16:
                    history.cache.popitem(last=False)
                history._remember_good(key, reply)
            else:
                stale = history._stale_reply(key)
                if stale is not None:
                    previous, age = stale
                    reply = history._with_note(previous, history._stale_note(
                        max(1, int(age // 60)), time.monotonic() - started))
            return reply
    finally:
        lock.release()
        _phase_record('history_worker_state', state='slot_released')


class _StreamDiagnostics:
    def record(self, event, **fields):
        _emit(dict(kind='event', event=event, fields=fields, at=time.time()))


def _emit(payload):
    with _STREAM_LOCK:
        sys.stdout.write(json.dumps(payload, ensure_ascii=True) + '\n')
        sys.stdout.flush()


def main():
    from .qq_history_reply import QQPlayerHistory
    payload = json.loads(sys.stdin.buffer.read(4096))
    player = payload['player']
    if not isinstance(player, str) or not player or len(player) > 100:
        raise ValueError('invalid history player')
    active_diagnostics.set(_StreamDiagnostics())
    command_operation.set(payload.get('operation') or 'player_history')
    parent_span.set(payload.get('parent_span'))
    now = datetime.fromisoformat(payload['now'])
    start = datetime.fromisoformat(payload['month_start']) if payload.get('month_start') else None
    history = QQPlayerHistory(now=lambda: now)
    with phase('history_worker'):
        reply = (history.handle_monthly(player, month_start=start)
                 if payload.get('monthly') or start else history.handle(player))
    result = dict(kind='reply', text=str(reply), image_url=getattr(reply, 'image_url', None),
                  cacheable=bool(history.cache))
    for field in ('image_first', 'image_fallback', 'summary'):
        if hasattr(reply, field):
            result[field] = getattr(reply, field)
    _emit(result)


if __name__ == '__main__':
    main()
