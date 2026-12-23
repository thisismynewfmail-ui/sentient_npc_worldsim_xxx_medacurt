run(){ t=$1; shift; $H d2-arbour-v light 900 "$@" > /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-arbour/verify/$t.txt 2>&1; echo "$t rc $?" >> /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-arbour/verify/summary_base.txt; }
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
: > /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-arbour/verify/summary_base.txt
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next
run base_reg tests/test_hollow_registry.py
run base_minds2 tests/test_hollow_minds2.py
run base_capmind tests/test_hollow_captive_mind.py --no-world
run base_safety tests/test_hollow_safety.py

run base_econ tests/test_hollow_economy.py
run base_cantor2 tests/test_hollow_cantor2.py
echo done >> /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-arbour/verify/summary_base.txt
