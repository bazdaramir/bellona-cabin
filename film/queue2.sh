#!/bin/bash
# Check pictures, then the moving preview (every third frame) in pieces of a few minutes, then the unattended final.
cd "$(dirname "$0")/.."; export GATEMAX=0 GATE=4 TRIES=40; rm -f renders/logs/q_*.log
RENDER_LOCK= bash film/run.sh renders/logs/q_check.log film/build/scene.blend film/render.py stills desktop 45 960 24
RENDER_LOCK= bash film/run.sh renders/logs/q_night.log - film/cabins.py night 960 24
for k in desktop:239 mobile:149; do n=${k#*:}; k=${k%:*}; for a in $(seq 0 30 $n); do b=$((a+29)); [ $b -gt $n ] && b=$n; RENDER_LOCK= bash film/run.sh renders/logs/q_$k.log film/build/scene.blend film/render.py preview $k $a $b 3; done; echo PREVIEWDONE >> renders/logs/q_$k.log; done
