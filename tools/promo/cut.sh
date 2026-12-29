#!/bin/sh
# Puts the promo together:  sh tools/promo/cut.sh <folder with the pictures> <out.mp4>
# Photographs the edit in four parts at once, makes the sound, brings it to -14 LUFS and joins them.
set -e; D=$1; OUT=$2; H=$(dirname "$0"); rm -rf "$D/out"
for i in 0 1 2 3; do node "$H/cut.mjs" "$D" $i/4 & done; wait
[ "$(ls "$D/out" | wc -l)" -eq 885 ] || { echo "frames are missing"; exit 1; }
python3 "$H/sound.py" "$D/mix.wav" > /dev/null
G=$(ffmpeg -hide_banner -i "$D/mix.wav" -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print -14-v}')
ffmpeg -v error -y -framerate 30 -i "$D/out/%04d.jpg" -i "$D/mix.wav" -filter_complex "[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]volume=${G}dB,alimiter=limit=0.84:level=false[a]" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 20 -maxrate 14M -bufsize 28M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart "$OUT"
