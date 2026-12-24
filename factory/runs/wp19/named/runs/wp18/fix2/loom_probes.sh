#!/bin/bash
# the loom through entities.js on a frozen tree: loom_probes.sh <tree> <tag> <pts.json> [quick]
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=$1; T=$2; P=$3; R=$F/runs/wp18/rv; X=$F/runs/wp18/fix2; O=$F/out/wp18-rv/fix2; I=$F/out/wp18-rv
export PYTHONDONTWRITEBYTECODE=1
cd $W
python3 -B $R/rvh.py $W $R/p_loom_live.mjs all --people --data $X/trace_cases.json > $O/trace_$T.out 2>&1; python3 -B $X/trace.py $O/trace_$T.out > $O/trace_$T.txt 2>&1; wc -l $O/trace_$T.txt
python3 -B $R/rvh.py $W $R/p_loom_live.mjs all --people --data $I/loom_more.json > $O/loom_more_$T.out 2>&1; python3 -B $R/sum_more.py $O/loom_more_$T.out
python3 -B $R/rvh.py $W $R/p_loom_from.mjs all --people --data $I/loom_from.json > $O/loom_from_$T.out 2>&1; python3 -B $R/sum_more.py $O/loom_from_$T.out
python3 -B $R/rvh.py $W $R/p_loom_from.mjs all --people --data $I/loom_out.json > $O/loom_out_$T.out 2>&1; python3 -B $R/sum_more.py $O/loom_out_$T.out
python3 -B $R/rvh.py $W $X/p_ringstalk.mjs all --people --data $P > $O/ringstalk_$T.out 2>&1; tail -c 1500 $O/ringstalk_$T.out
[ "$4" = quick ] && exit 0
python3 -B $R/rvh.py $W $R/p_loom_live.mjs all --people --data $I/loom_all.json > $O/loom_all_$T.out 2>&1; python3 -B $R/sum_loom.py $O/loom_all_$T.out
