F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn; cd $W
export PYTHONHASHSEED=0
g(){ lane=$1; shift; t=$1; shift; l=$($F/plan/bin/hrun d4-thorn $lane $t "$@" 2>&1); rc=$?; log=$(echo "$l" | tail -1 | sed 's/.*log=//'); echo "== $* rc=$rc $log"; grep -hE "^ *FAIL" "$log" 2>/dev/null | cut -c1-260 | head -12; }
g light 300 tests/test_hollow_kind.py --kind thorn
g light 300 tests/test_hollow_kind.py --kind thorn --seed 3
g light 300 tests/test_hollow_kind.py --kind thorn --seed 11
g light 300 tests/test_hollow_registry.py
g light 300 tests/test_hollow_words.py
g light 300 tests/test_hollow_lines.py
g light 600 tests/test_hollow_captive_mind.py --no-world
g light 600 tests/test_hollow_minds2.py
g light 600 tests/test_hollow_panel.py --kind thorn
g light 600 tests/test_hollow_controls_fuzz.py --kinds thorn
g light 600 tests/test_hollow_cantor2.py --kind thorn
g light 600 tests/test_hollow_devices.py
g light 600 tests/test_hollow_factory_client.py
g light 600 tests/test_hollow_people.py --no-browser
g light 600 tests/test_hollow_economy.py
g browser 600 tests/test_hollow_shaders.py --kinds thorn
echo ALLDONE
