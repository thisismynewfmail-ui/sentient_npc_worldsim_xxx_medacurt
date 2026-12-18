#!/bin/bash
# WP-14 mutation runs (scratch copies; plan 4.2)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
M=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp14/mut
$H wp14 heavy 1800 $M/rescue/tests/test_hollow_town_watch.py
$H wp14 heavy 1500 $M/band/tests/test_hollow_plan_msg.py
