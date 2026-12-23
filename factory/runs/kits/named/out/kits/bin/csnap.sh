#!/bin/bash
# csnap.sh <snapshot name> <message file> <file...>: commit exactly the tested files of a snapshot (the worktree keeps later edits)
set -e
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits
snap="$O/snap/$1"; msg="$2"; shift 2
cd "$W"
[ "$(git rev-parse --abbrev-ref HEAD)" = "fp/kits" ] || { echo "not on fp/kits"; exit 1; }
if ! git diff --cached --quiet; then echo "something is staged already"; git diff --cached --stat; exit 1; fi
for f in "$@"; do
  mode=100644
  [ -x "$snap/$f" ] && git ls-files -s -- "$f" | grep -q '^100755' && mode=100755
  b=$(git hash-object -w "$snap/$f")
  git update-index --add --cacheinfo "$mode,$b,$f"
done
git diff --cached --stat
git commit -q -F "$msg"
git cat-file -p HEAD | grep -q '^gpgsig' || { echo "UNSIGNED: amend"; sleep 2; git commit -q --amend --no-edit; }
git cat-file -p HEAD | grep -q '^gpgsig' && echo signed
git log --oneline -1
git status --short | grep -v pyc || true
