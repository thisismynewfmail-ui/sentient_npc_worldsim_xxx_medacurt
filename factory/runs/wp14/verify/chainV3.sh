#!/bin/bash
# verifier chain V3: the base game's party/follow paths WP-14 touched (npcs.py, actions.py) + aliens 777 (PD-1's red)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp14 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp14-v heavy 600 tests/smoke_server.py
$H wp14-v heavy 900 tests/test_fast_travel.py
$H wp14-v heavy 900 tests/test_collar.py
$H wp14-v heavy 900 tests/test_explorers.py
$H wp14-v heavy 900 tests/test_captivity.py
$H wp14-v heavy 2400 tests/test_hollow_aliens.py
echo CHAIN_V3_DONE
