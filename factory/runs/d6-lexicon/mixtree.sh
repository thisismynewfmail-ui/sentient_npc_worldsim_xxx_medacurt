#!/bin/bash
# mixtree.sh <dir name> <branch>: a scratch copy of my branch merged with another's (no branch is touched), the kind live
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon; T=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon/$1
r=$(git merge-tree --write-tree --name-only $2 fp/d6-lexicon) || echo "conflicts: $(echo "$r" | sed -n 2,8p)"
rm -rf $T; mkdir -p $T; git archive $(echo "$r" | head -1) | tar -x -C $T; sed -i 's/live=False/live=True/' $T/sentient/hollow/kspec/lexicon.py
