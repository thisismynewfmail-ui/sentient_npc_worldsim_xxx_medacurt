#!/bin/bash
# repair chain A on fp/wp13 head (heavy lane)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp13 || exit 2
HR=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/repair/chain_a.out
: > $OUT
echo "head $(git rev-parse --short HEAD)" >> $OUT
for t in tests/test_hollow.py tests/test_hollow_safety.py tests/test_hollow_holds.py; do
  $HR wp13 heavy 2400 $t >> $OUT 2>&1
done
echo DONE >> $OUT
