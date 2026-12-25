#!/bin/bash
# the stubs' delivery checks, all at once; one line each in deliver2.txt
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways0; O=$F/runs/ways0/deliver2; mkdir -p $O; : > $O/sum.txt
r() { n=$(echo "$*" | tr ' /' '_+'); HRUN_LANES= $F/plan/bin/hrun coord light 900 "$@" > "$O/$n.log" 2>&1; echo "rc=$? $*" >> $O/sum.txt; }
r tests/test_hollow_registry.py & r tests/test_hollow_words.py & r tests/test_hollow_seams.py & r tests/test_hollow_panel_math.py & r tests/test_hollow_decks.py & r tests/test_hollow_economy.py & 
wait; r tests/test_hollow_factory_client.py & r tests/test_hollow_kept.py & r tests/test_hive_v1_pin.py & r tests/test_hollow_growth.py & r tests/test_hollow_cantor2.py & r tests/test_hollow_saves.py &
wait; for k in shunt press litter; do r tests/test_hollow_kind.py --kind $k & done; wait; echo done >> $O/sum.txt
