#!/bin/bash
# mk_devices.sh <id>... : a branch fp/<id> and its worktree from factory-next's head, for device packages (d1-inmost ...)
R=/home/user/sentient_npc_worldsim_xxx_medacurt
for i in "$@"; do
  if git -C $R rev-parse -q --verify refs/heads/fp/$i >/dev/null; then echo "$i exists: $(git -C $R log --oneline -1 fp/$i)"; continue; fi
  git -C $R worktree add -q -b fp/$i $R/.claude/worktrees/fp-$i factory-next && echo "$i $(git -C $R log --oneline -1 fp/$i | cut -c1-60)"
done
