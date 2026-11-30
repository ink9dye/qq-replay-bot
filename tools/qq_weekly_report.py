#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每周只读巡检：统计近 N 天 QQ 账号离线 / 接口断连 / 发送量，追加到日志。

只读 qq-diagnostics.jsonl（含 .gz 轮转），不连网、不发消息、不写数据目录以外的东西。
由 ygobot-qq-weekly.timer 每周一 09:00 调用。

2026-11-24 内存版：
- 单遍流式聚合，不再把全部行载入内存（rows=list(...) 在 1.7G 机器上会顶内存）；
- statistics_wait→statistics_hold 归属按起始时间排序后扫描，等待/持锁各设上限；
- 报告尾部打印本进程峰值 RSS，便于核对内存边界；
- 其余 2026-11-23 增项保留：--since/--until 窗口、每命令最近样本时间、
  锁等待归属、cache_result 命中率、预存缓存新鲜度。
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import re
import resource
import sqlite3
import time
import zlib
from collections import deque
from datetime import datetime
from pathlib import Path

ACCOUNT = "account_offline"
INTERFACE = "interface"
MAX_GROUPS = 256
MAX_SAMPLES = 2000
MAX_WAITS = 2000
MAX_HOLDS = 20000
MAX_MISS_CODES = 2000


def parse_when(text):
    if text is None:
        return None
    try:
        return float(text)
    except ValueError:
        pass
    try:
        return datetime.fromisoformat(text).timestamp()
    except ValueError:
        raise SystemExit(f'无法解析时间：{text}（用 ISO "2026-11-23T22:05" 或 epoch 秒）')


def window(since, until, stamp):
    return (since is None or stamp >= since) and (until is None or stamp <= until)


def iter_rows(paths):
    for path in paths:
        opener = gzip.open if path.suffix == ".gz" else open
        try:
            with opener(path, "rt", encoding="utf-8", errors="replace") as handle:
                for line in handle:
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(row, dict) and isinstance(row.get("time"), (int, float)):
                        yield row
        except OSError:
            continue


def collect(paths, since, until):
    """单遍流式聚合；只保留窗口内且各段有界的紧凑结构。"""
    timeline = []          # (time, kind, value) 连接状态
    sends = commands = api_errors = 0
    phase_groups = {}      # (operation, phase) -> 计数 + 样本 deque
    tl_groups = {}         # operation -> start/done/failure/missing + 指标 deque
    last = {}              # operation -> [命令数, 最近时间]
    waits = deque(maxlen=MAX_WAITS)
    holds = deque(maxlen=MAX_HOLDS)
    cache_groups = {}      # (operation, cache) -> hit/miss/other
    miss_codes = {}        # (operation, cache) -> {code: count}

    for row in iter_rows(paths):
        stamp = row.get('time')
        if type(stamp) not in (int, float) or not math.isfinite(stamp) or not window(since, until, stamp):
            continue
        event = row.get('event')
        operation = row.get('operation')
        if isinstance(operation, str) and re.fullmatch('[A-Za-z_]{1,64}', operation):
            last_entry = last.setdefault(operation, [0, 0.0])
            if event in ('command_timeline_start', 'command_lifecycle_complete'):
                last_entry[0] += 1
            if event in ('command_timeline_start', 'command_lifecycle_complete', 'phase_complete', 'command_start'):
                last_entry[1] = max(last_entry[1], stamp)

        if event in ('connection_state', 'connect_attempt'):
            timeline.append((float(stamp), 'state' if event == 'connection_state' else 'attempt',
                             row.get('state') if event == 'connection_state' else None))
        elif event == 'reply_queued':
            sends += 1
        elif event == 'command_start':
            commands += 1
        elif event == 'api_error':
            api_errors += 1

        if event == 'phase_complete':
            phase = row.get('phase')
            if isinstance(operation, str) and re.fullmatch('[A-Za-z_]{1,64}', operation) \
                    and isinstance(phase, str) and re.fullmatch('[A-Za-z_]{1,64}', phase):
                key = (operation, phase)
                if key not in phase_groups:
                    if len(phase_groups) >= MAX_GROUPS:
                        continue
                    phase_groups[key] = dict(count=0, errors=0, cancelled=0, samples=deque(maxlen=MAX_SAMPLES))
                group = phase_groups[key]
                group['count'] += 1
                group['errors'] += row.get('outcome') == 'error'
                group['cancelled'] += row.get('outcome') == 'cancelled'
                elapsed = row.get('elapsed_ms')
                if type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed >= 0:
                    group['samples'].append(float(elapsed))
                when = row.get('time')
                if type(when) in (int, float) and type(elapsed) in (int, float) and elapsed >= 0:
                    interval = (when - elapsed / 1000.0, when)
                    if phase == 'statistics_wait':
                        waits.append((row.get('trace'), operation, interval[0], interval[1], float(elapsed)))
                    elif phase == 'statistics_hold':
                        holds.append((row.get('trace'), operation, interval[0], interval[1]))

        if event in ('command_timeline_start', 'command_lifecycle_complete'):
            if not (isinstance(operation, str) and re.fullmatch('[A-Za-z_]{1,64}', operation)):
                continue
            if operation not in tl_groups:
                if len(tl_groups) >= MAX_GROUPS:
                    continue
                tl_groups[operation] = dict(start=0, done=0, failure=0, missing=0,
                                            metrics={f: deque(maxlen=MAX_SAMPLES)
                                                     for f in ('first_feedback_ms', 'last_result_ms', 'elapsed_ms')})
            group = tl_groups[operation]
            if event == 'command_timeline_start':
                group['start'] += 1
                continue
            group['done'] += 1
            group['failure'] += row.get('outcome') in ('send_failure', 'error', 'cancelled')
            group['missing'] += row.get('outcome') == 'no_result'
            for field in ('first_feedback_ms', 'last_result_ms', 'elapsed_ms'):
                value = row.get(field)
                if type(value) in (int, float) and math.isfinite(value) and value >= 0:
                    group['metrics'][field].append(value)
            if row.get('background') is False:
                value = row.get('last_reply_ms')
                if type(value) in (int, float) and math.isfinite(value) and value >= 0:
                    group['metrics']['last_result_ms'].append(value)

        if event == 'cache_result':
            cache = row.get('cache') or 'unknown'
            outcome = row.get('outcome') or 'other'
            key = (operation or 'unknown', cache)
            group = cache_groups.setdefault(key, dict(hit=0, miss=0, other=0))
            if outcome == 'hit':
                group['hit'] += 1
            elif outcome == 'miss':
                group['miss'] += 1
                code = row.get('code')
                if code is not None:
                    by_code = miss_codes.setdefault(key, {})
                    text = str(code)
                    by_code[text] = by_code.get(text, 0) + 1
                    if len(by_code) > MAX_MISS_CODES:
                        for old in sorted(by_code, key=by_code.get)[: len(by_code) - MAX_MISS_CODES]:
                            by_code.pop(old, None)
            else:
                group['other'] += 1

    return dict(timeline=timeline, sends=sends, commands=commands, api_errors=api_errors,
                phase_groups=phase_groups, tl_groups=tl_groups, last=last,
                waits=list(waits), holds=list(holds),
                cache_groups=cache_groups, miss_codes=miss_codes)


def build_episodes(timeline):
    """按状态迁移切分：qq_offline=账号离线，reconnecting=接口断连，online=结束。"""
    timeline = sorted(timeline, key=lambda item: item[0])
    episodes, current = [], None
    for when, kind, value in timeline:
        if kind == "attempt":
            if current is not None:
                current["attempts"] += 1
            continue
        if value == "qq_offline":
            if current is not None:
                episodes.append(current)
            current = {"kind": ACCOUNT, "start": when, "end": when, "attempts": 0}
        elif value == "reconnecting":
            if current is None:
                current = {"kind": INTERFACE, "start": when, "end": when, "attempts": 0}
        elif value == "online":
            if current is not None:
                current["end"] = when
                episodes.append(current)
                current = None
        elif value in ("manual_attention", "stopped"):
            if current is not None:
                current["end"] = when
                episodes.append(current)
                current = None
    if current is not None:
        current["end"] = timeline[-1][0]
        episodes.append(current)
    return episodes


def timeline_summary(tl_groups):
    fields = ('first_feedback_ms', 'last_result_ms', 'elapsed_ms')
    lines = ['QQ用户等待时间线（从本机收到事件起，毫秒）：',
             '首次反馈=首次实际发送且接口确认；最终回复=后台结果或同步回复的最后确认发送。',
             '生命周期结束含后台任务，不把前台回执当完成；不是QQ客户端收件/已读证明。',
             '错误文案/候选列表也是一次回复，不代表业务查询成功；失败及无结果单列。',
             '最多256指令类别，每项保留文件顺序末2000值；开始/结束可能跨窗口，数量差不直接称为卡死。']
    for operation, group in sorted(tl_groups.items()):
        lines.append(f'{operation}: 接收受理{group["start"]} 生命周期结束{group["done"]} '
                     f'发送/任务异常{group["failure"]} 无确认结果{group["missing"]}')
        for field, label in zip(fields, ('首次反馈', '最终回复', '生命周期结束')):
            values = sorted(group['metrics'][field])
            if not values:
                lines.append(f'  {label}: 未观测到确认样本')
                continue
            p95 = f'{values[math.ceil(len(values) * .95) - 1]:.1f}' if len(values) >= 20 else '样本不足20'
            lines.append(f'  {label}: 采样{len(values)} p50={values[math.ceil(len(values) * .5) - 1]:.1f} '
                         f'p95={p95} 样本最大={values[-1]:.1f}')
    if not tl_groups:
        lines.append('暂无新版时间线样本；旧command_complete不可替代。')
    return '\n'.join(lines)


def phase_summary(phase_groups):
    lines = ['QQ分阶段耗时（毫秒；嵌套/并行阶段不可相加；返回正常不等于业务成功）：',
             '按文件读取顺序每组最多保留末2000个完成样本，最多256组；无字段表示未观测，不作0。',
             'foreground可能只到查询回执；background_job含后台任务与发送。超时后worker可能继续。',
             'send_wait含发送锁/节流/序列化；无回调的去重/拒绝发送没有此样本；API返回不证明收件人看到。']
    result = []
    for (operation, phase), group in phase_groups.items():
        samples = sorted(group['samples'])

        def percentile(p):
            return samples[max(0, math.ceil(len(samples) * p) - 1)]
        result.append((percentile(.95), f'{operation}/{phase}: 完成{group["count"]} '
                       f'采样{len(samples)} p50={percentile(.5):.1f} p95={percentile(.95):.1f} '
                       f'样本最大={samples[-1]:.1f} 异常{group["errors"]} 取消{group["cancelled"]}'))
    lines.extend(text for _, text in sorted(result, key=lambda item: (-item[0], item[1])))
    if not phase_groups:
        lines.append('本窗口暂无分阶段完成样本（旧日志/尚未部署/任务未完成均可能）。')
    return '\n'.join(lines)


def last_samples(last):
    lines = ['每命令最近样本时间（判断窗口是否覆盖变更后的流量）：']
    if not last:
        lines.append('本窗口没有任何命令样本。')
        return '\n'.join(lines)
    for operation, entry in sorted(last.items(), key=lambda item: -item[1][1]):
        when = datetime.fromtimestamp(entry[1]).strftime('%m-%d %H:%M:%S')
        lines.append(f'{operation}: 样本{entry[0]} 最近 {when}')
    return '\n'.join(lines)


def queue_attribution(waits, holds):
    """statistics_wait 的每段等待，谁在 statistics_hold 持锁（不同 trace 的最大重叠）。"""
    lines = ['锁等待归属（statistics_wait 与 statistics_hold 的最大重叠，不同 trace）：',
             '只说明“谁等谁”，不说明等待是否合理；样本不足时不作结论。']
    if not waits:
        lines.append('本窗口没有 statistics_wait 样本（快路径/无排队）。')
        return '\n'.join(lines)
    holds_sorted = sorted(holds, key=lambda item: item[2])
    held = {}
    matched = 0
    for waiter_trace, waiter_op, ws, we, _elapsed in waits:
        best = None
        for holder_trace, holder_op, hs, he in holds_sorted:
            if hs > we:
                break
            if holder_trace == waiter_trace:
                continue
            overlap = min(we, he) - max(ws, hs)
            if overlap > 0.05 and (best is None or overlap > best[0]):
                best = (overlap, holder_op)
        if best is None:
            continue
        matched += 1
        overlap, holder_op = best
        key = (waiter_op or 'unknown', holder_op or 'unknown')
        entry = held.setdefault(key, dict(seconds=0.0, samples=0))
        entry['seconds'] += overlap
        entry['samples'] += 1
    for (waiter, holder), entry in sorted(held.items(), key=lambda item: -item[1]['seconds']):
        lines.append(f'{waiter} → {holder}: 重叠 {entry["seconds"]:.1f} s / {entry["samples"]} 段')
    lines.append(f'（{matched}/{len(waits)} 段等待找到持锁方；等待样本上限 {MAX_WAITS}、持锁样本上限 {MAX_HOLDS}）')
    return '\n'.join(lines)


def cache_summary(cache_groups, miss_codes):
    lines = ['缓存命中率（cache_result 打点；未部署打点前无样本）：']
    if not cache_groups:
        lines.append('本窗口没有 cache_result 样本。')
        return '\n'.join(lines)
    for (operation, cache), group in sorted(cache_groups.items()):
        total = group['hit'] + group['miss'] + group['other']
        rate = 100.0 * group['hit'] / total if total else 0.0
        lines.append(f'{operation}/{cache}: hit={group["hit"]} miss={group["miss"]} other={group["other"]} '
                     f'命中率 {rate:.1f}%')
    for (operation, cache), by_code in sorted(miss_codes.items()):
        top = sorted(by_code.items(), key=lambda item: -item[1])[:10]
        if top:
            lines.append(f'{operation}/{cache} 未命中Top10: ' + ' '.join(f'{code}x{cnt}' for code, cnt in top))
    return '\n'.join(lines)


def _read_json_file(path):
    try:
        raw = path.read_bytes()
    except OSError:
        return None
    for decode in (gzip.decompress, zlib.decompress):
        try:
            blob = decode(raw)
            try:
                return json.loads(blob)
            except ValueError:
                pass
        except OSError:
            pass
    try:
        return json.loads(raw)
    except ValueError:
        return None


def cache_freshness(log_dir):
    data_dir = Path(log_dir).resolve().parent
    lines = ['预存缓存新鲜度/数量（只读 data/cache；缺失=未生成）：']
    now = time.time()

    def age_line(name, built):
        if built is None:
            lines.append(f'{name}: 未生成')
            return
        try:
            age = now - float(built)
        except (TypeError, ValueError):
            lines.append(f'{name}: built_at 不可读')
            return
        lines.append(f'{name}: {datetime.fromtimestamp(float(built)).strftime("%m-%d %H:%M:%S")} '
                     f'({age / 60:.0f} 分钟前)')

    snapshot = _read_json_file(data_dir / 'cache' / 'qq-card-snapshot.json.gz')
    age_line('qq-card-snapshot', snapshot.get('built_at') if isinstance(snapshot, dict) else None)
    if isinstance(snapshot, dict):
        lines.append(f'  top_codes={len(snapshot.get("top_codes") or ())} people={len(snapshot.get("people") or ())}')

    basis_meta = None
    try:
        with sqlite3.connect((data_dir / 'cache' / 'qq-winrate-basis.sqlite3').resolve().as_uri() + '?mode=ro',
                             uri=True, timeout=2) as conn:
            row = conn.execute("SELECT payload FROM blobs WHERE name='meta'").fetchone()
        if row is not None:
            try:
                basis_meta = json.loads(zlib.decompress(row[0]))
            except zlib.error:
                basis_meta = json.loads(row[0])
    except (OSError, sqlite3.Error, ValueError):
        basis_meta = None
    age_line('qq-winrate-basis', basis_meta.get('built_at') if isinstance(basis_meta, dict) else None)
    if isinstance(basis_meta, dict):
        lines.append(f'  views={basis_meta.get("views")} popular={basis_meta.get("popular")}')

    def count_glob(directory, pattern):
        try:
            return len(list(Path(directory).glob(pattern)))
        except OSError:
            return -1

    lines.append(f'card-images: {count_glob(data_dir / "card-images", "*")} 张；'
                 f'card-thumbs: {count_glob(data_dir / "card-thumbs", "*")} 张；'
                 f'qq-card-winrate: {count_glob(data_dir / "cache" / "qq-card-winrate", "*.json.gz")} 份')
    for name, pattern in (('qq-profiles build', '*.build.json.gz'),
                          ('qq-profiles winrate', '*.winrate.json.gz'),
                          ('qq-profiles side', '*.side.json.gz')):
        lines.append(f'{name}: {count_glob(data_dir / "cache" / "qq-profiles", pattern)} 份')
    return '\n'.join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="QQ 诊断周报（只读）")
    parser.add_argument("--log-dir", default="/opt/ygobot/data/logs")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--since", default=None, help="ISO 时间或 epoch 秒；缺省=近 days 天")
    parser.add_argument("--until", default=None, help="ISO 时间或 epoch 秒；缺省=现在")
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    log_dir = Path(args.log_dir)
    paths = sorted(log_dir.glob("qq-diagnostics.jsonl*"))
    since = parse_when(args.since) if args.since else time.time() - max(1, args.days) * 86400
    until = parse_when(args.until)

    aggregates = collect(paths, since, until)
    episodes = build_episodes(aggregates['timeline'])
    account = [e for e in episodes if e["kind"] == ACCOUNT]
    interface = [e for e in episodes if e["kind"] == INTERFACE]

    def minutes(items):
        return round(sum(max(0.0, e["end"] - e["start"]) for e in items) / 60, 1)

    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    window_text = (datetime.fromtimestamp(since).strftime('%m-%d %H:%M') + ' → '
                   + (datetime.fromtimestamp(until).strftime('%m-%d %H:%M') if until else '现在'))
    line = (f"{stamp} 窗口[{window_text}]：账号离线 {len(account)} 段/{minutes(account)} 分钟；"
            f"接口断连 {len(interface)} 段/{minutes(interface)} 分钟；"
            f"发送 {aggregates['sends']}；命令 {aggregates['commands']}；接口错误 {aggregates['api_errors']}")
    if account:
        line += "；离线时间：" + "、".join(
            datetime.fromtimestamp(e["start"]).strftime("%m-%d %H:%M") for e in account)

    line += '\n' + phase_summary(aggregates['phase_groups'])
    line += '\n' + timeline_summary(aggregates['tl_groups'])
    line += '\n' + last_samples(aggregates['last'])
    line += '\n' + queue_attribution(aggregates['waits'], aggregates['holds'])
    line += '\n' + cache_summary(aggregates['cache_groups'], aggregates['miss_codes'])
    line += '\n' + cache_freshness(log_dir)
    peak_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    line += f'\n本报告进程峰值内存 {peak_kb / 1024:.0f} MB（单遍流式聚合；等待/持锁/样本均有上限）。'

    target = Path(args.out) if args.out else (log_dir / "qq-weekly-report.log")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
