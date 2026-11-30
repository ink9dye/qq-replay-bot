#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""卡图缺图台账巡检：聚合 card-image-misses.jsonl 并批量补图。

用法（服务器）：
    cd /opt/ygobot && sudo -u ygo python3 tools/card_image_miss_audit.py [--limit 50] [--json]

* 独立进程运行，不受 web/QQ 进程内失败冷却影响，会完整重试网络源；
* 只调 card_image_cache.resolve（本地→网络→占位图），不改任何缓存命名；
* 每张卡间隔 1 秒，避免压源站；结果默认打印表格，--json 输出机器可读。
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

MISS_FIELDS = ("want", "reason", "entry")


def aggregate(log_path: Path) -> dict[int, dict]:
    rows: dict[int, dict] = {}
    with log_path.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            code = row.get("code")
            if not isinstance(code, int) or not 0 < code <= 0xFFFFFFFF:
                continue
            entry = rows.setdefault(code, {"count": 0, "last": 0.0})
            entry["count"] += 1
            entry["last"] = max(entry["last"], float(row.get("t") or 0))
            for field in MISS_FIELDS:
                value = row.get(field)
                if value:
                    entry.setdefault(field, Counter())[value] += 1
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="卡图缺图台账巡检与批量补图")
    parser.add_argument("--data-dir", default="/opt/ygobot/data")
    parser.add_argument("--log", default=None, help="缺图台账路径，默认 <data-dir>/logs/card-image-misses.jsonl")
    parser.add_argument("--limit", type=int, default=0, help="只处理缺图次数最多的前 N 张")
    parser.add_argument("--sleep", type=float, default=1.0, help="每张卡之间的间隔秒数")
    parser.add_argument("--json", action="store_true", help="输出 JSON 而不是表格")
    args = parser.parse_args()

    data = Path(args.data_dir).resolve()
    log_path = Path(args.log).resolve() if args.log else data / "logs" / "card-image-misses.jsonl"
    if not log_path.is_file():
        print("no miss log:", log_path, file=sys.stderr)
        return 1
    rows = aggregate(log_path)
    if not rows:
        print("miss log is empty:", log_path)
        return 0

    sys.path.insert(0, str(data.parent))
    try:
        from bot.card_image_cache import resolve  # noqa: E402
    except ImportError as error:
        print("cannot import bot.card_image_cache:", error, file=sys.stderr)
        return 1

    codes = sorted(rows, key=lambda c: (-rows[c]["count"], -rows[c]["last"]))
    if args.limit > 0:
        codes = codes[:args.limit]

    results = []
    for code in codes:
        full = resolve(data, code, "full", allow_fetch=True, entry="miss-audit")
        thumb = resolve(data, code, "thumb", allow_fetch=True, entry="miss-audit")
        results.append({
            "code": code, "miss_count": rows[code]["count"],
            "last_miss": rows[code]["last"],
            "full": full["source"], "thumb": thumb["source"],
            "full_ok": full["source"] not in ("placeholder", "none", "invalid"),
            "thumb_ok": thumb["source"] not in ("placeholder", "none", "invalid"),
        })
        if not args.json:
            print(f"{code:>10}  miss x{rows[code]['count']:>3}  "
                  f"full={full['source']:<12} thumb={thumb['source']:<12}")
        time.sleep(max(0.0, args.sleep))

    fixed = [r for r in results if r["full_ok"] and r["thumb_ok"]]
    partial = [r for r in results if r["full_ok"] != r["thumb_ok"]]
    still = [r for r in results if not r["full_ok"] and not r["thumb_ok"]]
    summary = {"total": len(results), "fixed": len(fixed),
               "partial": len(partial), "still_missing": len(still)}
    if args.json:
        print(json.dumps({"summary": summary, "results": results},
                         ensure_ascii=False, indent=1))
    else:
        print()
        print(f"合计 {summary['total']} 张：补全 {summary['fixed']}，"
              f"部分 {summary['partial']}，仍缺 {summary['still_missing']}")
        for item in still:
            print(f"  仍缺 {item['code']}（miss x{item['miss_count']}）—— "
                  f"源站无图或映射不可信，只能等更新")
    return 0


if __name__ == "__main__":
    sys.exit(main())
