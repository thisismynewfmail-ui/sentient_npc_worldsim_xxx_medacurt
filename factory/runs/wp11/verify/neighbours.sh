#!/bin/bash
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp11
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp11-v light 120 tests/test_hollow_words.py
$H wp11-v light 120 tests/test_hollow_registry.py
$H wp11-v light 120 tests/test_hollow_panel_math.py
$H wp11-v light 180 tests/test_hollow_safety.py --unit
echo NEIGHBOURS_DONE
