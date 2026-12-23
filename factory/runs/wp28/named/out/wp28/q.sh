# q.sh <outfile> <lane:timeout:suite[:args]>...   one after another through hrun, from the current tree
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun; o=$1; shift; : > $o
for x in "$@"; do IFS=: read lane t s a <<<"$x"; $H wp28 $lane $t tests/$s.py $a >> $o 2>&1; done; echo DONE >> $o
