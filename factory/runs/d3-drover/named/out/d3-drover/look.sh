#!/bin/bash
# look.sh <out name> [gallery args]
F=/tmp/claude-0/s/700943689241/scratchpad/factory;  cd $F/out/d3-drover/tree; o=$F/out/d3-drover/$1; shift; mkdir -p $o
PYTHONDONTWRITEBYTECODE=1 timeout 60 python3 -B $F/runs/devkit/demo/client/run.py --kind drover --tree $PWD 2>&1 | grep -E "FAIL|near:|bytes|light rule" | cut -c1-300
timeout 118 $F/plan/bin/hrun d3-drover browser 110 node tools/hollow_devices_gallery.mjs --kinds drover --sheets device --size 640x480 --port 18492 --out $o "$@" 2>&1 | tail -1 | cut -c1-300
grep -A5 "errors\|gates failed" $(ls -t $F/runs/d3-drover/logs/*node.log | head -1) | cut -c1-300
