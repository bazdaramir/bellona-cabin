#!/bin/bash
# one critique round: [lib] rebuild library, [scene] rebuild scene, render stills.  round.sh <lib|scene|none> <kind> <percent list> <width> <samples>
cd "$(dirname "$0")/.."; B=$(ls tools/blender42/*/blender.exe)
[ "$1" = lib ] && "$B" -b --factory-startup -P film/assets.py 2>&1 | grep -E "MISSING|Error"
[ "$1" != none ] && { "$B" -b --factory-startup -P film/render.py -- build 2>&1 | grep -E "BUILT|Error|line [0-9]" | cut -c1-300; rm -f film/build/*.blend1; }
powershell -NoProfile -ExecutionPolicy Bypass -File film/gate.ps1 ${GATE:-5} ${GATEMAX:-45}
"$B" -b film/build/scene.blend -P film/render.py -- stills $2 $3 $4 $5 2>&1 | grep -E "^SHOT|^DEVICE|Error" | cut -c1-200
