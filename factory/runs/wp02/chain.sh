#!/bin/bash
# chain.sh <tag> <suite>... : run each suite through hrun23 (heavy, lane 23) from the worktree; one line each to chain_<tag>.txt
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-gen || exit 2
tag=$1; shift
out=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/chain_$tag.txt
: > $out
for s in "$@"; do
  set -- $s
  /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/hrun23 wp02 heavy 1500 "$@" >> $out 2>&1
done
echo DONE >> $out
