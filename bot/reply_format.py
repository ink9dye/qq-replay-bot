"""Common formatting for QQ replies."""
from datetime import datetime, timedelta, timezone
from unicodedata import east_asian_width

BEIJING = timezone(timedelta(hours=8))


def title(subject, command):
    return f"{subject} · {command}"


def section(label):
    return f"【{label}】"


def note(text):
    return f"注：{text}"


def result(bucket, *, compact=False):
    wins = bucket.get("wins", 0)
    losses = bucket.get("losses", 0)
    draws = bucket.get("draws", 0)
    games = wins + losses + draws
    if not games:
        return "—"
    record = f"{wins}胜 {losses}负"
    if draws:
        record += f" {draws}平"
    if compact:
        record = record.replace(" ", "")
    decided = wins + losses
    if not decided:
        return record
    rate = f"{100 * wins / decided:.1f}%"
    return f"{rate} {record}"


def fits_phone(line):
    """Estimate the width of a line against a 20 full-width character bubble."""
    return sum(2 if east_asian_width(char) in ('W', 'F', 'A') else 1 for char in line) <= 40


def relative_time(timestamp, now):
    seconds = int(now - timestamp)
    if 0 <= seconds < 60:
        return "刚刚"
    if 60 <= seconds < 3600:
        return f"{seconds // 60}分钟前"
    if 3600 <= seconds < 86400:
        return f"{seconds // 3600}小时前"
    return datetime.fromtimestamp(timestamp, BEIJING).strftime("%m-%d %H:%M")
