#!/bin/sh
# Puts the promo together:  sh tools/promo/cut.sh <folder with the pictures> <out.mp4> [voice]
# Photographs the edit in four parts at once, makes the sound with the narrator, brings it to -14 LUFS and joins them.  SOUND=1 keeps the photographs of the last time and only changes the sound.
set -e; D=$1; OUT=$2; V=${3:-af_heart}; H=$(dirname "$0"); N=$(node -p "Math.round(JSON.parse(require('fs').readFileSync('$H/times.json')).len*30)")
if [ -z "$SOUND" ]; then rm -rf "$D/out"; for i in 0 1 2 3; do node "$H/cut.mjs" "$D" $i/4 & done; wait; fi
[ "$(ls "$D/out" | wc -l)" -eq "$N" ] || { echo "frames are missing"; exit 1; }
[ -f "$D/voice/$V/times.json" ] || python3 "$H/voice.py" "$D" "$V"
python3 "$H/sound.py" "$D" "$D/mix.wav" "$V"
G=$(ffmpeg -hide_banner -nostats -i "$D/mix.wav" -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print -14-v}')
ffmpeg -v error -y -framerate 30 -i "$D/out/%04d.jpg" -i "$D/mix.wav" -filter_complex "[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]volume=${G}dB,alimiter=limit=0.84:level=false[a]" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 21 -maxrate 12M -bufsize 24M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
