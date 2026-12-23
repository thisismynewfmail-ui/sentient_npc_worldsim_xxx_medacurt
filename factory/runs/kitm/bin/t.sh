#!/bin/bash
# t.sh <plain|live> <lane> <timeout> <script> [args] - run one suite, print what is not ok
S=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees
t=$1; shift; [ $t = live ] && { bash $S/runs/kitm/bin/to_live.sh; cd $W/live; } || cd $W/fp-kitm
r=$($S/plan/bin/hrun kitm "$@" | grep rc= | tail -1); echo "$t $r"; L=${r##*log=}; grep -vE '^(ok |#)' $L | cut -c1-${CUT:-700} | head -${N:-60}
