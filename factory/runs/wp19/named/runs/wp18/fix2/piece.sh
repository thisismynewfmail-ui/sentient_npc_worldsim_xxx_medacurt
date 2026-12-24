#!/bin/bash
# commit one file's given content (not the worktree's): piece.sh <path in the repo> <file with the content> <message file>
set -e
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2
cd $W
[ -z "$(git diff --cached --name-only)" ] || { echo "the index is not empty"; exit 1; }
H=$(git hash-object -w "$2")
git update-index --cacheinfo 100644,$H,$1
git commit -q -S -F "$3"
git cat-file -p HEAD | grep -q '^gpgsig' && echo "signed: $(git log --oneline -1)"
git status --short
