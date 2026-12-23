F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d2-vigil-server-m
export PYTHONDONTWRITEBYTECODE=1
r(){ n=$1; shift; $F/plan/bin/hrun d2-vigil-v light 600 "$@" > $F/runs/d2-vigil/verify/m_$n.log 2>&1; echo "$n rc=$?"; }
for s in 7 911 31337; do FUZZ_SEED=$s r kind_$s tests/test_hollow_kind.py --kind vigil; done
for t in registry words lines devices standins saves creative safety economy; do r $t tests/test_hollow_$t.py; done
r panel tests/test_hollow_panel.py --kind vigil
r captive_mind tests/test_hollow_captive_mind.py --no-world
