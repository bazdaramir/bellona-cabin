#!/bin/bash
# The whole final film, unattended. Safe to stop and start again: finished frames are kept.   bash film/final.sh
# RENDER_LOCK=<file> waits while that file exists, so another program's long render can go first.
cd "$(dirname "$0")/.."; export GATEMAX=0 GATE=${GATE:-4} TRIES=400
for k in desktop mobile; do bash film/run.sh renders/logs/final_$k.log film/build/scene.blend film/render.py film $k || exit 1; done
W=${W:-1920}; S=${S:-96}; for c in mist oak peak day night; do bash film/run.sh renders/logs/still_$c.log - film/cabins.py $c $W $S || exit 1; done; echo ALLFINAL
