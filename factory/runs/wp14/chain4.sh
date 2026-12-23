#!/bin/bash
# WP-14 heavy chain 4: base-game party/follow suites and the Hollow's world suites my files touch (after the mutations)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
while pgrep -f "runs/wp14/chain_mut.sh" >/dev/null; do sleep 5; done
for t in smoke_server test_collar test_fast_travel test_explorers test_captivity test_hollow_holds test_hollow_ufo test_hollow_safety test_hollow_captive_mind; do
  $H wp14 heavy 1800 tests/$t.py
done
