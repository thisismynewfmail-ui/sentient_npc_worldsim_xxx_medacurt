#!/bin/bash
# The two suites that failed on fp/wp08, run on the base 2ace123 (a --shared scratch clone), then on fp/wp08 again.
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp08/verify/chain_base.txt
: > $OUT
cd /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp08-v/base || exit 2
$H wp08-v heavy 1800 tests/test_hollow_aliens.py >> $OUT 2>&1
$H wp08-v heavy 1800 tests/test_hollow_creative.py >> $OUT 2>&1
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp08 || exit 2
$H wp08-v heavy 1800 tests/test_hollow_aliens.py >> $OUT 2>&1
$H wp08-v heavy 1800 tests/test_hollow_creative.py >> $OUT 2>&1
echo CHAIN_DONE >> $OUT
