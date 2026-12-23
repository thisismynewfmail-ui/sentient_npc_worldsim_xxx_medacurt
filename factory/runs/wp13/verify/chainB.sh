#!/bin/bash
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp13
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp13-v heavy 1800 tests/test_hollow_safety.py
$H wp13-v heavy 1200 tests/test_hollow_body_devices.py
$H wp13-v heavy 1200 tests/test_hollow_work_devices.py
$H wp13-v light 600 tests/test_hollow_captive_mind.py --no-world
$H wp13-v light 300 tests/test_hollow_devices.py
echo CHAIN_B_DONE
