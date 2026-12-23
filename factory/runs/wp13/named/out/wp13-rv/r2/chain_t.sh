#!/bin/bash
# the light suites that were red only on a wall clock, in the pinned lanes (the registry three times)
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13 || exit 2
for i in 1 2 3; do echo "load $(cut -d' ' -f1 /proc/loadavg)"; $H wp13-rv timed 900 tests/test_hollow_registry.py; done
for t in test_hollow_economy.py test_hollow_panel_math.py test_hollow_factory_client.py test_hollow_background.py test_hollow_cantor2.py; do echo "load $(cut -d' ' -f1 /proc/loadavg)"; $H wp13-rv timed 900 tests/$t; done
echo donet
