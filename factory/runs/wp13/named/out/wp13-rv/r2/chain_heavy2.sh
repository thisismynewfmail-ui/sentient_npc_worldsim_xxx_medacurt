#!/bin/bash
# after chain_heavy: the suites red only on a wall clock, again in the pinned lanes; then the real-save probes (one at a time)
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13
until grep -q "^done\|test_hollow_aliens rc=" $P/chain_heavy.out; do sleep 5; done
cd $W
$H wp13-rv heavy 1800 $P/probes/pa_roundtrip.py
$H wp13-rv heavy 1200 $P/probes/pb_junk_load.py control body consoles
( cd $P/base && $H wp13-rv heavy 1200 $P/probes/pb_junk_load_base.py control body consoles )
for i in 1 2 3; do echo "load $(cut -d' ' -f1 /proc/loadavg)"; $H wp13-rv timed 900 tests/test_hollow_registry.py; done
for t in test_hollow_economy.py test_hollow_panel_math.py test_hollow_factory_client.py test_hollow_background.py test_hollow_cantor2.py; do echo "load $(cut -d' ' -f1 /proc/loadavg)"; $H wp13-rv timed 900 tests/$t; done
echo done2
