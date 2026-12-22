#!/bin/bash
# The final frames, unattended. Safe to stop and start again: finished frames are kept.
#   bash film/final.sh            everything: desktop film, cabin stills, phone film
#   bash film/final.sh desktop    only that part (desktop | mobile | stills); writes renders/<part>.done when it is complete
# RENDER_LOCK=<file> waits while that file exists, so another program's long render can go first. The film is made in pieces of 12 frames and looks at the lock before each one.
# Passes (film/plan.py): 1 even base film (renders/<part>.base when done), 2 more frames in the room, 3 more frames on the approach and circle.  SPP=<samples>
cd "$(dirname "$0")/.."; export GATEMAX=0 GATE=${GATE:-4} TRIES=400; W=${W:-1920}; S=${S:-96}; PY=$(ls tools/blender42/*/4.2/python/bin/python.exe)
for part in ${@:-desktop stills mobile}; do
  if [ $part = stills ]; then for c in mist oak peak day night; do bash film/run.sh renders/logs/still_$c.log - film/cabins.py $c $W $S || exit 1; done
  else for pass in 1 2 3; do
      for round in 1 2 3 4 5; do L=$("$PY" film/plan.py $part $pass | tr -d '\r'); [ -z "$L" ] && break
        for t in $L; do bash film/run.sh renders/logs/final_$part.log film/build/scene.blend film/render.py ticks $part $t ${SPP:-40} || exit 1; done; done
      [ -n "$("$PY" film/plan.py $part $pass)" ] && { echo "INCOMPLETE $part pass $pass"; exit 1; }
      echo "PASS $pass $part $(date +%H:%M)"; [ $pass = 1 ] && date > renders/$part.base
    done; fi
  date > renders/$part.done; echo "DONE $part"
done; echo ALLFINAL
