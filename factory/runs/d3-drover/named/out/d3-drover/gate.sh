#!/bin/bash
F=/tmp/claude-0/s/700943689241/scratchpad/factory;  cd $F/out/d3-drover/tree
$F/plan/bin/hrun d3-drover light 500 $F/runs/devkit/demo/panel/gate.py --kind drover --tree $PWD "$@" | tail -1 | cut -c1-200; tail -n 110 $(ls -t $F/runs/d3-drover/logs/*gate.log | head -1)
