#!/bin/bash
F=/tmp/claude-0/s/700943689241/scratchpad/factory;  cd $F/out/d3-drover/tree; o=$F/out/d3-drover/$1; mkdir -p $o
timeout 118 $F/plan/bin/hrun d3-drover browser 110 node tools/dg.mjs --kinds drover --sheets device --size 640x480 --port 18491 --out $o 2>&1 | tail -1 | cut -c1-300
grep -iE "error|drover.png" $(ls -t $F/runs/d3-drover/logs/*node.log | head -1) | cut -c1-300
