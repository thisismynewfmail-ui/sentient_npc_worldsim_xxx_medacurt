H=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees
# lay my seven files over the scratch tree, where the runner is
for f in $(cat $H/runs/d2-orchard/allow.txt); do cp $W/fp-d2-orchard/$f $W/orchard-scratch/$f; done
cd $W/orchard-scratch; for s in "$@"; do FUZZ_SEED=$s $H/plan/bin/hrun d2-orchard light 600 tests/test_hollow_kind.py --kind orchard >/dev/null 2>&1; grep "^FAIL\|^Trace\|ok, \|live" $(ls -t $H/runs/d2-orchard/logs/*hollow_kind.log | head -1) | cut -c1-300; done
