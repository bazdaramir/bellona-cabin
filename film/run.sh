#!/bin/bash
# Run any render job to the end. If the GPU driver gives up (another program took the memory) wait for room and go on; finished frames are kept.
#   run.sh <log> <blend file or -> <script> <args...>
cd "$(dirname "$0")/.."; B=$(ls tools/blender42/*/blender.exe); LOG=$1; F=$2; P=$3; shift 3; [ "$F" = - ] && O="--factory-startup" || O="$F"
for n in $(seq 1 ${TRIES:-200}); do
  powershell -NoProfile -ExecutionPolicy Bypass -File film/gate.ps1 ${GATE:-4.5} ${GATEMAX:-20} $LOCK >> $LOG
  "$B" -b $O --python-exit-code 3 -P $P -- "$@" 2>&1 | grep --line-buffered -E "^SHOT|^ALLDONE|^DEVICE|^BUILT|Error" >> $LOG
  tail -n 3 $LOG | grep -q ALLDONE && { echo "finished after $n run(s)"; exit 0; }
  echo "RESTART $n $(date +%H:%M:%S)" >> $LOG; sleep 5
done; echo "gave up"; exit 1
