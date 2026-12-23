#!/bin/bash
# replant.sh <new base commit> <state...>: the states (taken on HEAD) carried over onto another base, in a scratch clone of
# my own (out/kits/scratch-repo): each state one scratch commit, cherry-picked in order; the states' files are rewritten
set -eu
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits
R=$O/scratch-repo; new=$1; shift
old=$(git -C "$W" rev-parse ${OLD:-HEAD}); new=$(git -C "$W" rev-parse "$new")
[ -d "$R/.git" ] || git clone -q --no-checkout --shared "$W" "$R"
G="git -C $R -c user.name=scratch -c user.email=scratch@invalid -c commit.gpgsign=false -c core.hooksPath=/dev/null"
echo "$(git -C "$W" rev-parse --path-format=absolute --git-common-dir)/objects" > "$R/.git/objects/info/alternates"
$G checkout -q -f --detach "$old"
picks=()
for st in "$@"; do
  while read -r f; do mkdir -p "$R/$(dirname "$f")"; cp -p "$O/states/$st/$f" "$R/$f"; $G add -- "$f"; done < "$O/states/$st/.files"
  $G commit -q --allow-empty -m "$st"; picks+=("$($G rev-parse HEAD)")
done
$G checkout -q -f --detach "$new"
i=0
for st in "$@"; do
  $G cherry-pick --allow-empty "${picks[$i]}" > /dev/null || { echo "CONFLICT at $st"; $G status --short | grep -E '^(UU|AA|DU|UD)'; exit 1; }
  i=$((i+1))
  D=$O/states/$st; rm -rf "$D.new"; mkdir -p "$D.new"
  $G diff --name-only "$new" HEAD > "$D.new/.files"
  while read -r f; do mkdir -p "$D.new/$(dirname "$f")"; cp -p "$R/$f" "$D.new/$f"; done < "$D.new/.files"
  rm -rf "$D"; mv "$D.new" "$D"; echo "$st: $(tr '\n' ' ' < "$D/.files")"
done
