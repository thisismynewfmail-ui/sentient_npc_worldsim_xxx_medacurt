#!/bin/bash
# usage: chain.sh <tag> <suite[:args]> ...   - heavy suites in order through hrun, results appended to chain_<tag>.txt
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp13 || exit 1
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
tag=$1; shift
out=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/chain_${tag}.txt
echo "== chain $tag start $(date -u +%H:%M:%S) head $(git rev-parse --short HEAD)" >> $out
for s in "$@"; do
  IFS=':' read -r f a <<< "$s"
  $H wp13 heavy 2400 tests/$f $a >> $out 2>&1
done
echo "== chain $tag done $(date -u +%H:%M:%S)" >> $out
