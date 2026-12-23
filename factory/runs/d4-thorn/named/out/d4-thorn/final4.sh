F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/d4-thorn
until grep -q ALLDONE3 $O/final_gates3.txt; do sleep 3; done
g(){ lane=$1; shift; t=$1; shift; l=$($F/plan/bin/hrun d4-thorn $lane $t "$@" 2>&1); rc=$?; log=$(echo "$l" | tail -1 | sed 's/.*log=//'); echo "== $* rc=$rc $log"; grep -hE "^ *FAIL" "$log" 2>/dev/null | cut -c1-260 | head -12; }
export PYTHONHASHSEED=0
cd $O/try && git reset -q --hard && git checkout -q --detach edca05be || exit 1
echo "-- $(git rev-parse --short HEAD) live thorn: $(grep -c 'live=True' sentient/hollow/kspec/thorn.py)"
g light 300 tests/test_hollow_registry.py; g light 600 tests/test_hollow_controls_fuzz.py --kinds frame
g timed 600 tests/test_hollow_cantor2.py; g timed 600 tests/test_hollow_economy.py
echo ALLDONE4
