#!/bin/bash
# s.sh <dir> <suites...> : light-lane runs, one line each
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd $1; shift
for s in "$@"; do $F/plan/bin/hrun d3-drover light 200 tests/$s.py > /tmp/claude-0/s/532679847384/scratchpad/drv_$s.out 2>&1; rc=$?; echo "$s rc=$rc"; [ $rc != 0 ] && grep -iE "FAIL|Error" /tmp/claude-0/s/532679847384/scratchpad/drv_$s.out | cut -c1-260 | head -8; done
