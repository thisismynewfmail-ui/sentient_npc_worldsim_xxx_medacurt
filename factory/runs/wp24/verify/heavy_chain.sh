#!/bin/bash
# the verifier's heavy chain: one heavy suite at a time, through hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp24
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp24-v heavy 1800 tests/test_hollow.py
$H wp24-v heavy 1800 tests/test_hollow_holds.py
$H wp24-v heavy 1800 tests/test_hollow_creative.py
$H wp24-v heavy 1800 tests/test_hollow_saves.py
$H wp24-v heavy 1800 tests/test_hollow_town_watch.py
$H wp24-v heavy 1800 tests/test_hollow_safety.py
$H wp24-v heavy 1800 tests/test_hollow_aliens.py 777
echo CHAIN DONE
