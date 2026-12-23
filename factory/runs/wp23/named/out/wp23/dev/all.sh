#!/bin/bash
# all.sh "C4 C5 ..." : each section alone, side by side (light slots queue by themselves)
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp23/dev
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp23
for s in $1; do ( out=$(/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp23 heavy 900 $O/sec.sh $s $2); log=${out##*log=}; log=${log%%$'\n'*}; cp $log $O/$s.out; echo "== $s"; sed -n '/crew of 24/,/checks,/p' $O/$s.out | cut -c1-500; grep -A20 Traceback $O/$s.out ) & done; wait
