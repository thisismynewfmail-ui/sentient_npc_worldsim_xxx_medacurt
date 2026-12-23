#!/bin/bash
# verifier (fresh round) chain V1: WP-14 acceptance suites on fp/wp14 1669d5b, serial, one lane at a time
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp14 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp14-v light 300 tests/test_hive_v1_pin.py
$H wp14-v heavy 1500 tests/test_hollow_plan_msg.py
$H wp14-v heavy 1800 tests/test_hollow_town_watch.py
$H wp14-v heavy 600 tests/test_hollow_route.py
$H wp14-v heavy 900 tests/test_hive_gen2.py
$H wp14-v heavy 1800 tests/test_hollow.py
$H wp14-v heavy 1800 tests/test_hollow_creative.py
echo CHAIN_V1_DONE
