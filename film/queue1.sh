#!/bin/bash
# Short jobs of a few minutes each, so they fit in the gaps of the other project's long render.
cd "$(dirname "$0")/.."; export GATEMAX=0 GATE=4 TRIES=40; rm -f renders/logs/r7*.log renders/logs/cab*.log
bash film/run.sh renders/logs/r7a.log film/build/scene.blend film/render.py stills desktop 0,75,100 1920 48
bash film/run.sh renders/logs/cab_mist.log - film/cabins.py mist 800 20
bash film/run.sh renders/logs/cab_peak.log - film/cabins.py peak 800 20
bash film/run.sh renders/logs/r7b.log film/build/scene.blend film/render.py stills desktop 45,30,88 1920 48
bash film/run.sh renders/logs/cab_oak.log - film/cabins.py oak 800 20
bash film/run.sh renders/logs/cab_day.log - film/cabins.py day 800 20
bash film/run.sh renders/logs/cab_night.log - film/cabins.py night 800 20
bash film/run.sh renders/logs/r7c.log film/build/scene.blend film/render.py stills mobile 0,30,60,75,100 900 16
