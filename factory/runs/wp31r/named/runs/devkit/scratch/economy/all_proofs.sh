#!/bin/bash
# every proof v_*.py of 03_economy.md on the preview's present tip, each into now/<name>.txt, a line each here
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next
S=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/scratch/economy
export PYTHONDONTWRITEBYTECODE=1
cd $W; echo "HEAD $(git rev-parse --short HEAD)"
for f in $S/v_*.py; do
  n=$(basename $f .py); [ $n = v_ue_kinds ] && continue
  a=""; [ $n = v_runner2 ] && a="U-E,U-C,U-W"
  timeout 100 python3 -B $f $a > $S/now/$n.txt 2>&1; rc=$?
  echo "$n rc $rc: $(grep -v '^$' $S/now/$n.txt | tail -1 | cut -c1-190)"
done
