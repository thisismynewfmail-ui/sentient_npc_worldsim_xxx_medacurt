#!/bin/bash
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
HEAD_WT=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp13
BASE_WT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/verify/base76
for hs in 0 1; do
  (cd $HEAD_WT && PYTHONHASHSEED=$hs $H wp13-v heavy 1800 tests/test_hollow_holds.py)
  (cd $BASE_WT && PYTHONHASHSEED=$hs $H wp13-vbase heavy 1800 tests/test_hollow_holds.py)
done
echo CHAIN_F_DONE
