#!/bin/bash
# the package's seven files from its worktree into the scratch tree (live there)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/out/d4-thorn/try; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn
for f in $(cat $F/runs/d4-thorn/allow.txt); do cp $W/$f $T/$f; done
sed -i 's/live=False, distressing/live=True, distressing/' $T/sentient/hollow/kspec/thorn.py
