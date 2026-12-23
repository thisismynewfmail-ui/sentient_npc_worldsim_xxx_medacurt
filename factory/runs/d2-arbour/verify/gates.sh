run(){ t=$1; shift; $H d2-arbour-v light 900 "$@" > /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-arbour/verify/$t.txt 2>&1; echo "$t rc $?" >> /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-arbour/verify/summary.txt; }
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
: > /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-arbour/verify/summary.txt
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d2-arbour-server
run reg tests/test_hollow_registry.py
run lines tests/test_hollow_lines.py
run words tests/test_hollow_words.py
run minds2 tests/test_hollow_minds2.py
run capmind tests/test_hollow_captive_mind.py --no-world
run safety tests/test_hollow_safety.py
FUZZ_SEED=5151 run fuzz tests/test_hollow_controls_fuzz.py --kinds arbour
run econ tests/test_hollow_economy.py
run cantor2 tests/test_hollow_cantor2.py
run panel tests/test_hollow_panel.py
run creative tests/test_hollow_creative.py
run chores tests/test_hollow_chores.py
echo done >> /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-arbour/verify/summary.txt
