#!/bin/bash
# verifier round 2: compare suites that failed for the earlier verifier (or touch the changed code) on fp/wp08 and on 2ace123
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp08
B=/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp08-v/r2/base
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp08/verify/v2_chain_cmp.txt
: > $OUT
run() { local where=$1; shift; echo "[$where] $*" >> $OUT; (cd $where && $H wp08-v heavy 2400 "$@") >> $OUT 2>&1; }
run $B tests/test_display_stand.py --no-browser
run $W tests/test_hollow_aliens.py
run $B tests/test_hollow_aliens.py
run $W tests/test_hollow_creative.py
run $B tests/test_hollow_creative.py
run $W tests/test_hollow_holds.py
run $W tests/test_hollow_ufo.py
run $W tests/test_hive_gen.py
run $W tests/smoke_server.py
echo CHAIN-DONE >> $OUT
