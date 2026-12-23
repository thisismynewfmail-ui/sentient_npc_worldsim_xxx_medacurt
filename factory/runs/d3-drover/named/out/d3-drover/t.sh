#!/bin/bash
# t.sh <lane> <secs> <suite> [args]: one suite over the scratch tree, its failures
F=/tmp/claude-0/s/700943689241/scratchpad/factory; $F/out/d3-drover/lay.sh; cd $F/out/d3-drover/tree
o=$($F/plan/bin/hrun d3-drover $1 $2 tests/$3 "${@:4}" | tail -1); echo "$o" | cut -c1-100; l=${o##*log=}; grep -E "FAIL|Traceback|Error|drover" "$l" | cut -c1-${W:-330} | head -${N:-25}
