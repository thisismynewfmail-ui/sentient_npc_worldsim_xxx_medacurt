#!/bin/bash
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13 || exit 1
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2/chain_light.out
: > $O
r() { $H wp13-rv light "$@" >> $O 2>&1; }
r 120 tests/test_hollow_registry.py
r 300 tests/test_hollow_framework2.py
r 300 tests/test_hollow_devices.py
r 300 tests/test_hollow_captive_mind.py --no-world
r 300 tests/test_hollow_safety.py --unit
r 300 tests/test_hollow_work_devices.py --unit
r 300 tests/test_hollow_panel.py --unit
r 300 tests/test_hollow_economy.py
r 300 tests/test_hollow_econz.py
r 300 tests/test_hollow_lines.py
r 300 tests/test_hollow_words.py
r 300 tests/test_hive_v1_pin.py
r 300 tests/test_hollow_people.py --no-browser
r 300 tests/test_hollow_panel_math.py
r 300 tests/test_hollow_standins.py
r 300 tests/test_hollow_factory_client.py
r 300 tests/test_hollow_background.py
r 300 tests/test_hollow_cantor2.py
r 300 tests/test_hollow_logistics.py
echo "$(date -Is) CHAIN DONE" >> $O
