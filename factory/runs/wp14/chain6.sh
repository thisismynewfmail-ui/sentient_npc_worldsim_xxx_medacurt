#!/bin/bash
# WP-14 heavy chain 6: the rest of the plan 4.3 heavy sweep that exists (after chain 5)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
while pgrep -f "runs/wp14/chain5.sh" >/dev/null; do sleep 5; done
for t in test_hollow_body_devices test_hollow_work_devices test_hive_gen test_creative test_map_creative test_hollow_aliens; do
  $H wp14 heavy 2400 tests/$t.py
done
