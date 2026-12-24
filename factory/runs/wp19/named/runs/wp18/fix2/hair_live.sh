#!/bin/bash
# her hair against the loom through entities.js: hair_live.sh <tree> <tag> [patchfile]
F=/tmp/claude-0/s/700943689241/scratchpad/factory; X=$F/runs/wp18/fix2; O=$F/out/wp18-rv/fix2
export PYTHONDONTWRITEBYTECODE=1; cd $1
P=""; [ -n "$3" ] && P="--patchfile $3"
python3 -B $F/runs/wp18/rv/rvh.py $1 $X/p_hair_live.mjs all --people $P > $O/hair_live_$2.out 2>&1; echo "== $2"; python3 -B $X/sum_hair.py $O/hair_live_$2.out
