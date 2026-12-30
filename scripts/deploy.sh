#!/bin/bash
# Puts origin/main on the Windows server (README "공개 서버"): scripts/deploy.sh. HashChat's containers on the same machine are never touched.
# The ad films are not in the repository: scripts/deploy.sh films [slot …] copies data/ads/feed (or only those slots) there.
set -euo pipefail; cd "$(dirname "$0")/.."; H=${ADSLOP_HOST:-hashchat-win}
if [ "${1:-}" = films ]; then shift; F=feed; [ $# -gt 0 ] && F=$(for v; do echo feed/$v.mp4 feed/$v.jpg; done); tar -C data/ads -cf - $F | ssh "$H" 'mkdir -p ~/adslop/data/ads && tar -C ~/adslop/data/ads -xf - && chmod -R a+rX ~/adslop/data/ads && ls ~/adslop/data/ads/feed/*.mp4 | wc -l'; exit; fi
git fetch -q origin; C=$(git rev-parse --short origin/main)
git archive origin/main Dockerfile package.json package-lock.json server.js match.js make.js ranks.js site | ssh "$H" "set -e; umask 022; rm -rf ~/adslop/src; mkdir -p ~/adslop/src ~/adslop/data; tar -C ~/adslop/src -xf -; cd ~/adslop
 [ -f app.env ] || { umask 077; echo \"STATS_KEY=\$(head -c 18 /dev/urandom | base64 | tr -d '/+=')\" > app.env; umask 022; }
 docker build -q -t adslop:$C src >/dev/null; docker image inspect adslop:live >/dev/null 2>&1 && docker tag adslop:live adslop:prev || true; docker tag adslop:$C adslop:live
 run(){ docker stop -t 3 adslop >/dev/null 2>&1 || true; docker rm -f adslop >/dev/null 2>&1 || true; docker run -d --name adslop --restart unless-stopped --memory 768m --cpus 2 --user \$(id -u):\$(id -g) --env-file app.env -e DATA_DIR=/data -v ~/adslop/data:/data -p 127.0.0.1:8110:4173 \$1 >/dev/null; for i in 1 2 3 4 5 6 7 8 9 10; do sleep 1; curl -fs http://127.0.0.1:8110/health >/dev/null && return 0; done; return 1; }
 if run adslop:live; then echo \"adslop $C is up\"; else docker logs --tail 20 adslop; echo 'did not start, back to the one before'; docker tag adslop:prev adslop:live; run adslop:live; exit 1; fi"
