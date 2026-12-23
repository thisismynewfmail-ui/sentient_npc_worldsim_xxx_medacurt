#!/bin/bash
# WP-08 repair round: the other world suites of the acceptance list, one after the other (hrun picks the lane)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp08 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
echo "start $(date -Is) head $(git rev-parse --short HEAD)"
$H wp08 light 300 tests/test_hollow_lines.py
$H wp08 light 300 tests/test_hollow_captive_mind.py --no-world
$H wp08 light 300 tests/test_hollow_work_devices.py --unit
$H wp08 light 300 tests/test_hollow_safety.py --unit
$H wp08 heavy 1500 tests/test_hollow_captive_mind.py
$H wp08 heavy 1500 tests/test_hollow_work_devices.py
$H wp08 heavy 1500 tests/test_hollow_body_devices.py
$H wp08 heavy 1500 tests/test_hollow_safety.py
echo "end $(date -Is)"
