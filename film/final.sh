#!/bin/bash
# The final frames, unattended. Safe to stop and start again: finished frames are kept.
#   bash film/final.sh            everything: desktop film, phone film, cabin stills
#   bash film/final.sh desktop    only that part (desktop | mobile | stills); writes renders/<part>.done when it is complete
# RENDER_LOCK=<file> waits while that file exists, so another program's long render can go first. The film is made in pieces of 12 frames and looks at the lock before each one.
cd "$(dirname "$0")/.."; export GATEMAX=0 GATE=${GATE:-4} TRIES=400; W=${W:-1920}; S=${S:-96}
for part in ${@:-desktop mobile stills}; do
  if [ $part = stills ]; then for c in mist oak peak day night; do bash film/run.sh renders/logs/still_$c.log - film/cabins.py $c $W $S || exit 1; done
  else
    N=240; [ $part = mobile ] && N=150; D=renders/final/$part; mkdir -p $D; have() { ls $D | grep -cE '^[0-9]{4}\.png$'; }
    for round in 1 2 3 4 5; do
      for a in $(seq 0 12 $((N-1))); do b=$((a+11)); [ $b -ge $N ] && b=$((N-1)); miss=0; for i in $(seq -f %04g $a $b); do [ -f $D/$i.png ] || miss=1; done
        [ $miss = 0 ] || bash film/run.sh renders/logs/final_$part.log film/build/scene.blend film/render.py film $part $a $b || exit 1; done
      [ $(have) = $N ] && break
    done
    [ $(have) = $N ] || { echo "INCOMPLETE $part $(have) of $N"; exit 1; }
  fi
  date > renders/$part.done; echo "DONE $part"
done; echo ALLFINAL
