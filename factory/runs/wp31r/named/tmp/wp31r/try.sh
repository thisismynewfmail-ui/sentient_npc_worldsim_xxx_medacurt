#!/bin/bash
# try.sh <kinds> <checks> [seed]: the runner as it is now over the scratch tree of all finished kinds
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp31r; T=$F/tmp/wp31r/all33
cp $W/tests/test_hollow_kind.py $T/tests/; cp $W/tests/kinds/{__init__,_broken,_mind,_world}.py $T/tests/kinds/; cd $T
$F/plan/bin/hrun wp31r light 580 env FUZZ_SEED=${3:-7} python3 -B tests/test_hollow_kind.py --kind $1 ${2:+--only $2} -v
L=$(ls -t $F/runs/wp31r/logs/*env.log | head -1); grep -A${4:-0} "^FAIL\|Error" $L | cut -c1-600
