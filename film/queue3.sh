#!/bin/bash
# Step 2a: one check picture, then the moving desktop preview (every third frame). Waits for the other project's lock to go.
cd "$(dirname "$0")/.."; export GATEMAX=0 GATE=4 TRIES=40; rm -f renders/logs/q_*.log
bash film/run.sh renders/logs/q_check.log film/build/scene.blend film/render.py stills desktop 45 960 24 || exit 1
for a in $(seq 0 30 239); do bash film/run.sh renders/logs/q_desktop.log film/build/scene.blend film/render.py preview desktop $a $((a+29)) 3 || exit 1; done
echo PREVIEWDONE >> renders/logs/q_desktop.log
