#!/bin/bash
# base.sh <lane> <timeout> <script>: the same suite on the integration preview (read only), for comparison
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next
o=$($F/plan/bin/hrun d6-lexicon "$@" | tail -1); echo "$o"; cut -c1-300 "${o##*log=}" | grep "^FAIL\|FAILED\|ailure"
