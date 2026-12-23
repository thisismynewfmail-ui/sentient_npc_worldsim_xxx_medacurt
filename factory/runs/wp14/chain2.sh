#!/bin/bash
# WP-14 heavy chain 2: the acceptance suites test_hollow, test_hollow_creative, test_hive_gen2 (one at a time)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
while pgrep -f "hrun wp14 heavy 1800 tests/test_hollow_town_watch.py" >/dev/null || pgrep -f "hrun wp14 heavy 1500 tests/test_hollow_plan_msg.py" >/dev/null; do sleep 5; done
$H wp14 heavy 1800 tests/test_hollow.py
$H wp14 heavy 1800 tests/test_hollow_creative.py
$H wp14 heavy 900 tests/test_hive_gen2.py
