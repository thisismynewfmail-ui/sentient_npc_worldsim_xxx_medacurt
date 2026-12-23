F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/d4-thorn; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn
until grep -q ALLDONE2 $O/final_gates2.txt; do sleep 3; done
g(){ lane=$1; shift; t=$1; shift; l=$($F/plan/bin/hrun d4-thorn $lane $t "$@" 2>&1); rc=$?; log=$(echo "$l" | tail -1 | sed 's/.*log=//'); echo "== $* rc=$rc $log"; grep -hE "^ *FAIL" "$log" 2>/dev/null | cut -c1-260 | head -12; }
export PYTHONHASHSEED=0
cd $W; g light 600 tests/test_hollow_minds2.py; g timed 600 tests/test_hollow_cantor2.py --kind thorn
cd $O/try; git reset -q --hard; git checkout -qf factory-next; echo "-- plain factory-next $(git rev-parse --short HEAD)"
g timed 600 tests/test_hollow_cantor2.py; g timed 600 tests/test_hollow_economy.py; g light 600 tests/test_hollow_minds2.py; g light 600 tests/test_hollow_controls_fuzz.py --kinds frame; g light 300 tests/test_hollow_registry.py
echo ALLDONE3
