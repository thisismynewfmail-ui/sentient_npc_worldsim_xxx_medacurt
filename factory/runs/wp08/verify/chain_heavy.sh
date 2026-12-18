#!/bin/bash
# The verifier's heavy chain (sequential: one lane at a time), run from the verifier's worktree root.
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp08 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp08/verify/chain_heavy.txt
: > $OUT
for t in "tests/test_hollow.py" "tests/test_hollow_town_watch.py" "tests/test_hollow_captive_mind.py" "tests/test_hollow_work_devices.py" \
         "tests/test_hollow_body_devices.py" "tests/test_hollow_safety.py" "tests/test_hollow_aliens.py" "tests/test_hollow_creative.py" \
         "tests/test_hollow_holds.py" "tests/test_hollow_ufo.py" "tests/smoke_server.py"; do
  $H wp08-v heavy 1800 $t >> $OUT 2>&1
done
$H wp08-v heavy 3000 tests/test_display_stand.py --no-browser >> $OUT 2>&1
echo CHAIN_DONE >> $OUT
