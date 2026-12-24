#!/bin/bash
F=/tmp/claude-0/s/700943689241/scratchpad/factory; H=$F/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp31s
( $H wp31s-v heavy 900 tests/test_hive_gen.py; $H wp31s-v heavy 900 tests/test_hive_v1_pin.py; $H wp31s-v heavy 900 tests/test_hollow_kind.py --all; $H wp31s-v browser 1200 tests/test_hud.py ) &
( $H wp31s-v timed 900 tests/test_hive_gen2.py; $H wp31s-v heavy 900 tests/test_hollow_people.py; $H wp31s-v light 600 tests/test_hollow_factory_client.py; $H wp31s-v heavy 900 tests/test_hollow_background.py ) &
wait; echo ALLDONE
