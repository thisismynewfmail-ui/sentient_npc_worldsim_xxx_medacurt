#!/bin/bash
# light suites on the package's worktree and the gates tree
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; O=$F/out/d1-inmost/v
H="$F/plan/bin/hrun d1-inmost-v light"
cd $W/v-d1-inmost-server
r(){ n=$1; shift; $H "$@" > $O/$n.log 2>&1; echo "$n rc=$?" >> $O/RESULTS; }
r registry 600 tests/test_hollow_registry.py
r panel 600 tests/test_hollow_panel.py --kind inmost
r fuzz 900 tests/test_hollow_controls_fuzz.py --kinds inmost
r minds2 900 tests/test_hollow_minds2.py --kind inmost --no-world
r cantor2 900 tests/test_hollow_cantor2.py --kind inmost
r lines 300 tests/test_hollow_lines.py
r words 300 tests/test_hollow_words.py
r cmind 900 tests/test_hollow_captive_mind.py --no-world
r chores 600 tests/test_hollow_chores.py
r safety 900 tests/test_hollow_safety.py
r saves 900 tests/test_hollow_saves.py
r creative 900 tests/test_hollow_creative.py
r econ 900 tests/test_hollow_economy.py
echo DONE >> $O/RESULTS
