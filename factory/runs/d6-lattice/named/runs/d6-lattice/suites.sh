#!/bin/bash
# suites.sh <out> : the no-world suites, one after another
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lattice; H="$F/plan/bin/hrun d6-lattice"; O=$F/tmp/d6-lattice/$1; : > $O
$H heavy 1500 tests/test_hollow_controls_fuzz.py --kinds lattice | tail -1 >> $O
for s in lines registry minds2 cantor2 economy econz panel panel_client panel_math growth chores holds standins shaders words safety factory_client framework2 devices town_watch; do $H light 900 tests/test_hollow_$s.py | tail -1 >> $O; done
$H light 900 tests/test_hollow_people.py --no-browser | tail -1 >> $O
$H light 900 tests/test_hollow_captive_mind.py --no-world | tail -1 >> $O
echo DONE >> $O
