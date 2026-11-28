#!/bin/bash
# Cut a piece out of a live recording (rec.ts.mp4) safely: seek 10 s early, then decode forward to the exact start.
# Seeking straight to the start in Kai's recording gave 0.4-4.5 s frozen openings (sparse keyframes) - owner flagged lag.
# Usage: bash pipeline/cutrec.sh <rec.ts.mp4> <start_sec> <dur_sec> <out.mp4>   -> exits 1 if the piece is frozen or A/V misaligned.
FF=${FFMPEG_DIR:-$(dirname "$(command -v ffmpeg)")}
src=$1; s=$2; d=$3; out=$4
pre=$(python -c "print(max(0, $s - 10))"); off=$(python -c "print($s - $pre)")
"$FF/ffmpeg" -y -v error -ss "$pre" -i "$src" -ss "$off" -t "$d" -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p -r 60 \
  -c:a aac -b:a 256k -ar 48000 -ac 2 "$out" || exit 1
st=$("$FF/ffprobe" -v error -show_entries stream=codec_type,start_time -of csv=p=0 "$out" | tr '\n' ' ')
fr=$("$FF/ffmpeg" -hide_banner -i "$out" -vf freezedetect=n=0.001:d=0.4 -an -f null - 2>&1 | grep -c freeze_start)
echo "$out | starts: $st| freezes: $fr"
case "$st" in *"video,0.000000"*"audio,0.000000"*|*"audio,0.000000"*"video,0.000000"*) ;; *) echo "BAD A/V START"; exit 1;; esac
[ "$fr" = "0" ] || { echo "FROZEN FRAMES"; exit 1; }
