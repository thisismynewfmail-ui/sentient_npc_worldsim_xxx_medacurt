#!/bin/bash
# verifier chain V2: test_hollow's deck-3 escape check - branch vs factory tip, interleaved; then the touched suites
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
BR=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp14
BA=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp14-base
(cd $BA && $H wp14-vbase heavy 1800 tests/test_hollow.py)
(cd $BR && $H wp14-v heavy 1800 tests/test_hollow.py)
(cd $BA && $H wp14-vbase heavy 1800 tests/test_hollow.py)
(cd $BR && $H wp14-v heavy 1800 tests/test_hollow.py)
echo CHAIN_V2_DONE
