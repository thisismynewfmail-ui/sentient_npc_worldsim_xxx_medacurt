#!/bin/bash
# U-E of the preview's runner over the builders' drafts (their backup branches), a process a kind: ue_all.sh <key>...
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next
S=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/scratch/economy
export PYTHONDONTWRITEBYTECODE=1
cd $W; echo "HEAD $(git rev-parse --short HEAD)"
for k in "$@"; do
  timeout 70 python3 -B $S/v_ue_kinds.py $k > $S/ue/$k.txt 2>&1; rc=$?
  echo "$k rc $rc: $(grep '^== ' $S/ue/$k.txt | tail -1 | cut -c1-160)"
  grep "FAIL" $S/ue/$k.txt | cut -c1-230
done
