#!/bin/bash
Q=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp21a/verify/q.sh
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp21a || exit 1
FUZZ_SEED=12345 $Q wp21a-v heavy 900 tests/test_hollow_controls_fuzz.py
FUZZ_N=6 $Q wp21a-v heavy 1800 tests/test_hollow_controls_fuzz.py --full
$Q wp21a-v heavy 900 tests/test_hollow_safety.py
$Q wp21a-v heavy 900 tests/test_hollow_creative.py
$Q wp21a-v heavy 900 tests/test_hollow_body_devices.py
$Q wp21a-v heavy 900 tests/test_hollow_work_devices.py
$Q wp21a-v heavy 900 tests/test_hollow_framework2.py
$Q wp21a-v heavy 900 tests/test_hollow_saves.py
$Q wp21a-v heavy 900 tests/test_hollow_capsule_place.py
echo QUEUE1 DONE
