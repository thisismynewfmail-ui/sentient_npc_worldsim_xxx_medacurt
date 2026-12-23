cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next
export PYTHONDONTWRITEBYTECODE=1
echo "== E10"; python3 -B -c "import sys; sys.path.insert(0,'tests'); import test_hollow_economy as T; T.sec_e10(); sys.exit(bool(T.FAILS))" 2>&1 | tail -12 | cut -c1-300
echo "== cantor2"; python3 -B -c "import sys; sys.path.insert(0,'tests'); import test_hollow_cantor2 as T; T.f2_answers(); T.a12_live(); sys.exit(bool(T.FAILS))" 2>&1 | tail -12 | cut -c1-300
echo "== demo"; python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy/run_demo.py 2>&1 | grep -v "^  ok" | cut -c1-220
