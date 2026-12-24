#!/bin/bash
# variants of the fix (patches on a frozen tree): loom_vars.sh <tree> <names...>
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=$1; shift; R=$F/runs/wp18/rv; X=$F/runs/wp18/fix2; O=$F/out/wp18-rv/fix2; I=$F/out/wp18-rv
export PYTHONDONTWRITEBYTECODE=1
cd $W
for v in "$@"; do
  echo "################ $v"
  python3 -B $R/rvh.py $W $R/p_loom_live.mjs all --people --data $I/loom_more.json --patchfile $X/var_$v.json > $O/var_more_$v.out 2>&1; python3 -B $R/sum_more.py $O/var_more_$v.out | grep -v "leave:a\|settled" 
  python3 -B $R/rvh.py $W $R/p_loom_live.mjs all --people --data $X/loom_some.json --patchfile $X/var_$v.json > $O/var_some_$v.out 2>&1; python3 -B $R/sum_loom.py $O/var_some_$v.out | grep "enter\|leave\|refill\|cases"
done
