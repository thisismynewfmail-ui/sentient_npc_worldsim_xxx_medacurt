#!/bin/bash
# findings 1 and 3 on MY untouched worktree: the live loom sweep and the filaments (the re-verifier's probes)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=$F/out/wp18-rv/fix2/basetree; R=$F/runs/wp18/rv; O=$F/out/wp18-rv/fix2; I=$F/out/wp18-rv
export PYTHONDONTWRITEBYTECODE=1
cd $W
time python3 -B $R/rvh.py $W $R/p_loom_live.mjs all --people --data $I/loom_more.json > $O/loom_more_base.out 2>&1; python3 -B $R/sum_more.py $O/loom_more_base.out
time python3 -B $R/rvh.py $W $R/p_loom_live.mjs all --people --data $I/loom_all.json > $O/loom_all_base.out 2>&1; python3 -B $R/sum_loom.py $O/loom_all_base.out
time python3 -B $R/rvh.py $W $R/p_filament2.mjs all --people > $O/fil2_base.out 2>&1; tail -c 1500 $O/fil2_base.out
