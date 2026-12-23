F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d2-vigil-server-m
r(){ n=$1; m=$2; shift 2; $F/plan/bin/hrun d2-vigil-v $m 900 "$@" > $F/runs/d2-vigil/verify/m_$n.log 2>&1; echo "$n rc=$?"; }
r panel_kind light tests/test_hollow_panel_kind.py --kind vigil
r minds2 light tests/test_hollow_minds2.py --kind vigil
r captive_mind light tests/test_hollow_captive_mind.py --no-world
r mind light $F/runs/devkit/demo/mind/check_mind.py --kind vigil
FUZZ_N=100 FUZZ_SEED=4711 r fuzz heavy tests/test_hollow_controls_fuzz.py --kinds vigil
