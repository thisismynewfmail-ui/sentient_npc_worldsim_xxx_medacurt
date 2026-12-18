#!/bin/bash
# verifier round 2: the heavy acceptance suites on fp/wp08 (6e198b6), one after another through hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp08 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp08/verify/v2_chain_heavy.txt
: > $OUT
for t in tests/test_hollow.py tests/test_hollow_captive_mind.py tests/test_hollow_work_devices.py tests/test_hollow_body_devices.py tests/test_hollow_safety.py tests/test_hollow_town_watch.py; do
  $H wp08-v heavy 1800 $t >> $OUT 2>&1
done
$H wp08-v heavy 3000 tests/test_display_stand.py --no-browser >> $OUT 2>&1
echo CHAIN-DONE >> $OUT
