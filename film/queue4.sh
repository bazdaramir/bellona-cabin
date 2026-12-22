#!/bin/bash
# Desktop hero film. First three frames again with fewer samples (to compare), then the film itself.
cd "$(dirname "$0")/.."; export GATEMAX=0 GATE=4 TRIES=40
bash film/run.sh renders/logs/q_spp.log film/build/scene.blend film/render.py ticks desktop 1440,1452,1464 28 spp28
exec bash film/final.sh desktop
