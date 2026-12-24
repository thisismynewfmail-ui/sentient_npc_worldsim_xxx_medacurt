#!/bin/bash
# commit several files' given contents: pieces.sh <dir with the files at their paths> <message file>
set -e
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2; cd $W
[ -z "$(git diff --cached --name-only)" ] || { echo "the index is not empty"; exit 1; }
(cd "$1" && find . -type f | sed 's|^\./||') | while read -r f; do H=$(git hash-object -w "$1/$f"); git update-index --cacheinfo 100644,$H,$f; done
git diff --cached --stat
git commit -q -S -F "$2"
git cat-file -p HEAD | grep -q '^gpgsig' && echo "signed: $(git log --oneline -1)"
git status --short
