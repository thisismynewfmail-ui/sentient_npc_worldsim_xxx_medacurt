#!/bin/bash
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d1-galvanic-server-base || exit
for s in chores holds minds2 economy; do $H d1-galvanic-v-base light 900 tests/test_hollow_$s.py; done
FUZZ_SEED=911 $H d1-galvanic-v-base light 900 tests/test_hollow_controls_fuzz.py --kinds dynamo
$H d1-galvanic-v-base light 900 tests/test_hollow_captive_mind.py --no-world
for s in ground work_devices safety background; do $H d1-galvanic-v-base heavy 1800 tests/test_hollow_$s.py; done
