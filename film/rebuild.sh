#!/bin/bash
# rebuild.sh <lib|scene> : library (optional) and scene, short report
cd "$(dirname "$0")/.."; B=$(ls tools/blender42/*/blender.exe)
[ "$1" = lib ] && "$B" -b --factory-startup -P film/assets.py 2>&1 | grep -oE "MISSING.*|Error.*|'(dandelion|flower|periw)[^)]*\)"
"$B" -b --factory-startup -P film/render.py -- build 2>&1 | grep -E "BUILT|SLIM|Error|line [0-9]" | cut -c1-300; rm -f film/build/*.blend1
