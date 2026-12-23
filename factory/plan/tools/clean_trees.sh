#!/bin/bash
# clean_trees.sh <id>... - removes the worktrees that a stopped checker of these packages left (v-<id>*, rv-<id>*, rv2-<id>* ...): its successor makes them again under the same names. Only trees without
# any edit (compiled files do not count) and without a running program in them; a tree with edits stays and is named. Run it only while the packages' workflows are stopped (recover.sh does).
R=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; busy=$(for p in /proc/[0-9]*/cwd; do readlink "$p" 2>/dev/null; done | sort -u)
for id in "$@"; do for w in "$R"/.claude/worktrees/v-"$id" "$R"/.claude/worktrees/v-"$id"-* "$R"/.claude/worktrees/rv-"$id"* "$R"/.claude/worktrees/rv[0-9]-"$id"*; do
  [ -d "$w" ] || continue; grep -qF "$w" <<<"$busy" && { echo "${w##*/}: a program runs in it, left"; continue; }
  if [ -z "$(git -C "$w" status --porcelain -- . ':(exclude)*.pyc' 2>/dev/null | head -1)" ]; then git -C "$R" worktree remove --force "$w" 2>/dev/null && echo "${w##*/}: a stopped checker's tree, clean, removed"; else echo "${w##*/}: has edits, left as it is (move it away before its successor starts)"; fi
done; done
git -C "$R" worktree prune
