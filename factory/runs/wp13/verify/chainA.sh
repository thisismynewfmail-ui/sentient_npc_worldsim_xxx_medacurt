#!/bin/bash
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp13
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp13-v heavy 900 tests/test_hollow_saves.py
$H wp13-v heavy 2400 tests/test_hollow.py
$H wp13-v heavy 2400 tests/test_hollow_aliens.py
$H wp13-v heavy 1800 tests/test_hollow_holds.py
echo CHAIN_A_DONE
