#!/bin/bash
# WP-14 heavy chain 3: after chain 2, the plan message and town watch suites again
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp14 heavy 1500 tests/test_hollow_plan_msg.py
$H wp14 heavy 1800 tests/test_hollow_town_watch.py
