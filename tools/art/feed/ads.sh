#!/bin/sh
# The ad videos of the home feed: data/ads/<name>.mp4 (originals, never in git) -> data/ads/feed/<slot>.mp4 (whole ad, small enough for a phone) and .jpg (its first moment)
#   sh tools/art/feed/ads.sh [slot ...]      <slot> is the name in `slots` of site/index.html. The siege gorge's original is called shooter.mp4
cd "$(dirname "$0")/../../../data/ads" || exit 1; mkdir -p feed
[ $# -gt 0 ] || set -- $(ls *.mp4 | sed 's/\.mp4$//;s/^shooter$/gorge/')
for v; do n=$v; [ "$v" = gorge ] && n=shooter; [ -f "$n.mp4" ] || { echo "$v: no original"; continue; }
 ffmpeg -v error -y -i "$n.mp4" -vf "scale='min(720,iw)':-2,fps=30" -c:v libx264 -preset fast -crf 25 -maxrate 2500k -bufsize 5000k -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart "feed/$v.part.mp4" </dev/null &&
 ffmpeg -v error -y -i "feed/$v.part.mp4" -frames:v 1 -q:v 4 "feed/$v.jpg" </dev/null && mv "feed/$v.part.mp4" "feed/$v.mp4" && echo "$v $(ffprobe -v error -select_streams v -show_entries stream=width,height:format=duration -of csv=p=0 "feed/$v.mp4" | tr '\n' ' ') $(du -h "feed/$v.mp4" | cut -f1)"
done
