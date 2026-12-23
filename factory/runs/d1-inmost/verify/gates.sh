#!/bin/bash
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; O=$F/out/d1-inmost/v
cd $W/v-d1-inmost-gates
for s in 11 7331 90210; do FUZZ_SEED=$s $F/plan/bin/hrun d1-inmost-v light 600 tests/test_hollow_kind.py --kind inmost > $O/kind_$s.log 2>&1; echo "kind $s rc=$?" >> $O/GATES; done
echo DONE >> $O/GATES
