F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d2-vigil-server
export PYTHONDONTWRITEBYTECODE=1
for s in 1337 90210; do FUZZ_N=150 FUZZ_SEED=$s $F/plan/bin/hrun d2-vigil-v heavy 1500 tests/test_hollow_controls_fuzz.py --kinds vigil > $F/runs/d2-vigil/verify/fuzz_$s.log 2>&1; echo "fuzz $s rc=$?"; done
