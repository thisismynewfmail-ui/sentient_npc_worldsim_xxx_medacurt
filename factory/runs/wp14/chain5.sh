#!/bin/bash
# WP-14 heavy chain 5: the acceptance suites once more on the final code (after chain 4)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
while pgrep -f "runs/wp14/chain4.sh" >/dev/null; do sleep 5; done
echo "head $(git rev-parse --short HEAD)"
$H wp14 heavy 1800 tests/test_hollow_town_watch.py
$H wp14 heavy 1500 tests/test_hollow_plan_msg.py
$H wp14 heavy 1800 tests/test_hollow.py
$H wp14 heavy 1800 tests/test_hollow_creative.py
