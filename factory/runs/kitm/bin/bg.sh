#!/bin/bash
# bg.sh <name> <plain|live> <lane> <timeout> "suite args" ... : many suites one after another, detached; results in /tmp/bg_<name>.txt
n=$1; shift; nohup setsid bash /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitm/bin/many.sh "$@" > /tmp/bg_$n.txt 2>&1 < /dev/null &
