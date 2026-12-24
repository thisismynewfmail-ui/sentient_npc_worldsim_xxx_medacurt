#!/bin/bash
# batch.sh out.txt mode:timeout:script[ args] ...
out=$1; shift; : > $out
for x in "$@"; do IFS=: read -r m t s <<< "$x"; ( /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp21b $m $t $s >> $out 2>&1 ) & done; wait; echo ALLDONE >> $out
