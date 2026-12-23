#!/bin/bash
# scratch tree: fp/z6 with this branch's working files on top (3-way merges of the files both changed)
R=/home/user/sentient_npc_worldsim_xxx_medacurt; W=$R/.claude/worktrees/fp-ways1; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways1; Z=$O/z
mkdir -p $Z; cd $W
B=$(git merge-base HEAD fp/z6)
if [ ! -d $Z/sentient ]; then git archive fp/z6 sentient tests tools | tar -x -C $Z; fi
for f in $( (git diff --name-only $B; git ls-files -o --exclude-standard) | grep -v pyc | sort -u); do
  mkdir -p $Z/$(dirname $f)
  if git cat-file -e fp/z6:$f 2>/dev/null && git cat-file -e $B:$f 2>/dev/null; then
    git show $B:$f > $O/_b; git show fp/z6:$f > $O/_z; cp $f $O/_m
    git merge-file -p $O/_m $O/_b $O/_z > $Z/$f || echo "CONFLICT $f"
  else cp $f $Z/$f; fi
done
