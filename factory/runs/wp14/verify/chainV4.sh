#!/bin/bash
# verifier chain V4: Hollow world suites near WP-14's files (admin gate, the band, PD-1 layouts)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp14 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp14-v heavy 1200 tests/test_hollow_ufo.py
$H wp14-v heavy 1200 tests/test_hollow_holds.py
$H wp14-v heavy 1200 tests/test_hollow_work_devices.py
echo CHAIN_V4_DONE
