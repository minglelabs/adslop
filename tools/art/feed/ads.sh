#!/bin/sh
# The ad videos of the home feed: data/ads/<name>.mp4 (originals, never in git) -> data/ads/feed/<slot>.mp4 (the ad without its closing logo, small enough for a phone) and .jpg (its first moment)
#   sh tools/art/feed/ads.sh [slot ...]      <slot> is the name in `slots` of site/index.html. The siege gorge's original is called shooter.mp4
cd "$(dirname "$0")/../../../data/ads" || exit 1; mkdir -p feed
[ $# -gt 0 ] || set -- $(ls *.mp4 | sed 's/\.mp4$//;s/^shooter$/gorge/')
# Two ads show a real person: alone at first, then in the top third above the game, with captions over the edge. Only the game is kept (seconds, and the part of the height below the captions), and without his voice.
# No ad with a person's face goes on the site (the owner's wish): look through a new one from start to end before it is added
person(){ case $1 in army) T='-ss 6.18 -to 38.96';; keg) T='-ss 15.26 -to 57.98';; *) T=; CROP=; A='-c:a aac -b:a 96k'; return;; esac; CROP='crop=iw:trunc(ih*.675/2)*2:0:ih-oh,'; A=-an; }
# Most ads end with the name and logo of the advertised game: the film stops just before that (seconds). None of it goes on the site (the owner's wish). The cave film shows it in the middle too, and goes on with the paper cup game: it stops there
last(){ case $1 in burg) E=49;; cart) E=26;; cliff) E=47.8;; fork|pier) E=54.1;; gold|snow) E=46.1;; gorge) E=34.8;; hedge) E=53.1;; ice) E=60.4;; king) E=55.5;; net) E=53.6;; pour) E=48.8;; pumpkin) E=55.6;; rift) E=56.8;; sand) E=56.7;; skull) E=56.2;; watch) E=43.5;; *) return;; esac; T="-to $E"; }
for v; do person "$v"; last "$v"; n=$v; [ "$v" = gorge ] && n=shooter; [ -f "$n.mp4" ] || { echo "$v: no original"; continue; }
 ffmpeg -v error -y $T -i "$n.mp4" -vf "${CROP}scale='min(720,iw)':-2,fps=30" -c:v libx264 -preset fast -crf 25 -maxrate 2500k -bufsize 5000k -pix_fmt yuv420p $A -movflags +faststart "feed/$v.part.mp4" </dev/null &&
 ffmpeg -v error -y -i "feed/$v.part.mp4" -frames:v 1 -q:v 4 "feed/$v.jpg" </dev/null && mv "feed/$v.part.mp4" "feed/$v.mp4" && echo "$v $(ffprobe -v error -select_streams v -show_entries stream=width,height:format=duration -of csv=p=0 "feed/$v.mp4" | tr '\n' ' ') $(du -h "feed/$v.mp4" | cut -f1)"
done
