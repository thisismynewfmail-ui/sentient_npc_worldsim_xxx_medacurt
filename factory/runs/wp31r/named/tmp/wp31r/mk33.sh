#!/bin/bash
# a scratch tree: HEAD of fp/wp31r (+ its uncommitted runner) with every finished kind's own files laid over it
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/tmp/wp31r/all33; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp31r
cd $W
if [ ! -d $T ]; then mkdir -p $T; git archive HEAD | tar x -C $T
 for b in $(git branch --list 'fp/d[1-6]-*' --format='%(refname:short)'); do k=${b#fp/d?-}
  fs=$(git diff --name-only factory-next...$b); [ -n "$fs" ] && git archive $b $fs | tar x -C $T; done
  (cd $T && python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp31r/renum.py >/dev/null)
 (cd $T && git init -q . ) 
fi
cp tests/test_hollow_kind.py $T/tests/; cp tests/kinds/_*.py $T/tests/kinds/
