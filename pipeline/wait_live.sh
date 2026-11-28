#!/bin/bash
# Exit as soon as any channel in the list goes live (prints LIVE <channel> <url> <title>). Checks every 10 min.
S="${CLIP_SKILL:-$HOME/.claude/skills/gta-clip-studio}"; Y="$S/.venv/Scripts/yt-dlp"; [ -e "$Y.exe" ] || [ -e "$Y" ] || Y="$S/.venv/bin/yt-dlp"
while true; do
  for c in "$@"; do
    st=$(timeout 60 "$Y" --no-warnings --skip-download --print "%(live_status)s %(webpage_url)s %(title)s" "https://www.youtube.com/@$c/live" 2>/dev/null | tail -1)
    case "$st" in is_live*) echo "LIVE $c $st"; exit 0;; esac
  done
  sleep 600
done
