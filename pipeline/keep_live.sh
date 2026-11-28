#!/bin/bash
# Re-run Studio's live recorder whenever it drops while the stream is still live (Speed's finale dropped twice in 15 min).
# Usage: bash pipeline/keep_live.sh <watch-url> <channel-live-url>   -> exits when the stream is no longer live.
S="${CLIP_SKILL:-$HOME/.claude/skills/gta-clip-studio}"; V="$S/.venv/Scripts"; [ -d "$V" ] || V="$S/.venv/bin"; PY="$V/python"; Y="$V/yt-dlp"
[ -n "$FFMPEG_DIR" ] && export PATH="$FFMPEG_DIR:$PATH"; export PYTHONIOENCODING=utf-8
while true; do
  st=""
  for try in 1 2 3; do  # an empty answer is a failed check, not "ended": retry before giving up
    st=$(timeout 60 "$Y" --no-warnings --skip-download --print "%(live_status)s %(webpage_url)s" "$2" 2>/dev/null | tail -1)
    [ -n "$st" ] && break; sleep 20
  done
  case "$st" in is_live*"$1"*|is_live*"${1##*=}"*) ;; *) echo "NOT_LIVE $st"; exit 0;; esac
  echo "[$(date +%H:%M:%S)] (re)starting recorder"
  "$PY" "$S/scripts/run.py" clipwatch live "$1" --source both --factor 1.7 --min-msgs 6 --loud-db 8 2>&1 | grep -E "FOLDER|ended|done:"
  sleep 5
done
