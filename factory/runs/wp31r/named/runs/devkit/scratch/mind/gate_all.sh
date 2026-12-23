#!/bin/bash
# the mind gate over every builder's draft as it is now (read-only: the draft is mounted, never written)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; S=$F/runs/devkit/scratch/mind; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next
cd $W
for d in $F/farm/*/draft; do
  k=$(basename $(dirname $d)); k=${k#*-}
  [ -f $d/sentient/hollow/kspec/$k.py ] || { echo "$k no row in its draft" > $S/gate_all/$k.txt; continue; }
  PYTHONDONTWRITEBYTECODE=1 timeout 60 python3 -B $F/runs/devkit/demo/mind/check_mind.py --kind $k --draft $d > $S/gate_all/$k.txt 2>&1
  echo "rc $?" >> $S/gate_all/$k.txt
done
date -u > $S/gate_all/done.txt
