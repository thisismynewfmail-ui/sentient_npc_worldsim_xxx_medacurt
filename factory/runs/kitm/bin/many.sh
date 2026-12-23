#!/bin/bash
# many.sh <plain|live> <lane> <timeout> "suite args" ... - all at once (hrun queues), then the FAIL lines of each
S=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees
t=$1 lane=$2 tmo=$3; shift 3; [ $t = live ] && cd $W/live || cd $W/fp-kitm
D=$(mktemp -d); for x in "$@"; do set -- $x; ( $S/plan/bin/hrun kitm $lane $tmo $x | grep rc= | tail -1 > $D/$(basename $1 .py)_$RANDOM ) & done; wait
cat $D/* | while read l; do echo "$t ${l%% log=*} $(basename ${l##*log=})"; grep '^FAIL' ${l##*log=} | cut -c1-${CUT:-600}; done
