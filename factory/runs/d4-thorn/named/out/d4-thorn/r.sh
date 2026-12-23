#!/bin/bash
# r.sh <lane> <timeout> <script> args: in the package's worktree; prints the tail of the log
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn
r=$($F/plan/bin/hrun d4-thorn "$@" 2>&1 | tail -1); echo "$r"; tail -${N:-60} "${r##*log=}" | cut -c1-${C:-700}
