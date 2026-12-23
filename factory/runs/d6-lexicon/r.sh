#!/bin/bash
# r.sh <lane> <timeout> <script> [args]: hrun, then the log itself
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon
o=$($F/plan/bin/hrun d6-lexicon "$@" | tail -1); echo "$o"; cut -c1-420 "${o##*log=}" | tail -${N:-60}
