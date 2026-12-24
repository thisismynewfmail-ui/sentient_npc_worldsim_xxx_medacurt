#!/bin/bash
# t.sh <lane> <suite> args...: run through hrun and show what is not ok
cd ${TREE:-/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-galvanic}; export PYTHONDONTWRITEBYTECODE=1
l=$1; shift
o=$(/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d1-galvanic $l 590 "$@" 2>&1 | tail -1); echo "$o"
grep -vE "^ *ok|^#|^$" "${o##*log=}" | cut -c1-330 | head -${N:-40}
