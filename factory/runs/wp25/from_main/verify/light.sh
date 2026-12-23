#!/bin/bash
# WP-25 verifier: the light suites, one after another (hrun light), from the verifier's worktree
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp25 || exit 2
HR=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$HR wp25-v light 600 tests/test_hollow_factory_client.py
$HR wp25-v light 300 tests/test_hud.py --no-browser
$HR wp25-v light 300 tests/test_hollow_standins.py
$HR wp25-v light 300 tests/test_hollow_devices.py
$HR wp25-v light 300 tests/test_hollow_people.py --no-browser
$HR wp25-v light 300 tests/test_hollow_ufo_client.py
$HR wp25-v light 300 tests/test_hollow_biomech.py
$HR wp25-v light 300 tests/test_hollow_panel_client.py
$HR wp25-v light 300 tests/test_hollow_decks.py
echo LIGHT_DONE
