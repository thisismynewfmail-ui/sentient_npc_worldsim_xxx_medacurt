#!/bin/bash
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/out/d3-drover/tree; W=/tmp/claude-0/s/532679847384/scratchpad/drv
$F/out/d3-drover/lay.sh; cd $T/web/js; for f in *.js hollow/*.js; do sed "s#from 'three'#from 'file://$T/web/lib/three.module.min.js'#" $f > $W/$f; done
timeout 60 node $W/t.mjs 2>&1 | tail -${1:-110}
