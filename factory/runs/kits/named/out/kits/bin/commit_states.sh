#!/bin/bash
# commit_states.sh <state...>: each state committed in order with its message out/kits/msg/<state>.txt - signed, on fp/kits only
set -eu
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits
cd "$W"
[ "$(git branch --show-current)" = fp/kits ] || { echo "not on fp/kits"; exit 1; }
[ -z "$(git diff --cached --name-only)" ] || { echo "something is staged"; exit 1; }
for st in "$@"; do
  D=$O/states/$st; M=$O/msg/$st.txt
  [ -s "$M" ] || { echo "no message $M"; exit 1; }
  while read -r f; do cp -p "$D/$f" "$f"; git add -- "$f"; done < "$D/.files"
  if git diff --cached --name-only | grep -q '\.pyc$'; then echo "a pyc staged"; exit 1; fi
  if [ -z "$(git diff --cached --name-only)" ]; then echo "$st: nothing new"; continue; fi
  git commit -q -F "$M"
  git cat-file -p HEAD | grep -q '^gpgsig' || { sleep 5; git commit -q --amend --no-edit; }
  git cat-file -p HEAD | grep -q '^gpgsig' || { echo "UNSIGNED $st"; exit 1; }
  git log -1 --format='%h %s'; git show --stat --format= HEAD | cat
done
git status --short | head
