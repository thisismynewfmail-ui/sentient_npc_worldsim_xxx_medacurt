#!/bin/bash
Q=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp21a/verify/q.sh
BASE=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp21a-base
M=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp21a/verify/mut
cd $M && $Q wp21a-v heavy 1500 tests/test_hollow.py
cd $BASE && $Q wp21a-v heavy 1200 tests/test_hollow_aliens.py
echo QUEUE3 DONE
