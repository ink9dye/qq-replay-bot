#!/bin/bash
# Compressed SQLite snapshot, keep 3 days locally.
set -eu
DATA=/opt/ygobot/data
DEST=$DATA/backup
mkdir -p "$DEST"
# A failed compression must not leave a full SQLite copy or a partial backup.
TMP=
PACKED=
cleanup() {
  status=$?
  trap - EXIT
  [ -z "$TMP" ] || rm -f -- "$TMP"
  [ -z "$PACKED" ] || rm -f -- "$PACKED"
  exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# Budget the temporary database, a compressed copy and the existing 2GiB floor.
DB_BYTES=$(stat -c %s "$DATA/bot.sqlite3")
PACKED_BYTES=$((DB_BYTES / 4))
for prior in "$DEST"/bot-*.sqlite3.gz; do
  [ -f "$prior" ] || continue
  size=$(stat -c %s "$prior")
  if [ "$size" -gt "$PACKED_BYTES" ]; then PACKED_BYTES=$size; fi
done
AVAILABLE=$(df -B1 --output=avail "$DEST" | tail -n 1)
REQUIRED=$((DB_BYTES + PACKED_BYTES + PACKED_BYTES / 5 + 2147483648))
if [ "$AVAILABLE" -lt "$REQUIRED" ]; then
  echo "backup skipped: insufficient space; available=$AVAILABLE required=$REQUIRED (includes 2GiB service reserve)" >&2
  exit 75
fi
TMP=$(mktemp /tmp/ygobot-backup-XXXXXX.sqlite3)
PACKED=$(mktemp "$DEST/.bot-$(date +%F)-XXXXXX.sqlite3.gz")
# 低优先级跑，别和录制/QQ 抢 CPU
nice -n 10 sqlite3 "$DATA/bot.sqlite3" ".backup '$TMP'"
nice -n 10 gzip -c "$TMP" > "$PACKED"
mv -f -- "$PACKED" "$DEST/bot-$(date +%F).sqlite3.gz"
PACKED=
rm -f -- "$TMP"
TMP=
find "$DEST" -name 'bot-*.sqlite3.gz' -mtime +3 -delete
echo "backup ok: $DEST/bot-$(date +%F).sqlite3.gz"
# 备份期间 WAL 会涨：收尾交给 wal_guard 在低峰抢一次 reset。
# 它自己只做 TRUNCATE、不重启服务；结果写 data/logs/wal-guard.jsonl，
# 抢不到（一直 busy）时这里补一行提示——不再用 || true 静默吞掉。
if ! nice -n 10 /usr/bin/python3 /opt/ygobot/tools/wal_guard.py; then
  echo "wal-guard: 本次未能重置 WAL（busy 表示有长读事务；见 data/logs/wal-guard.jsonl）"
fi
