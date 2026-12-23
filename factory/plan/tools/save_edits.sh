#!/bin/bash
# save_edits.sh [<id>...] - the unfinished (uncommitted) edits of every package worktree as F/runs/<id>/uncommitted.patch (+ uncommitted_base.txt = the commit it applies to).
# Made with an index of its own: neither the worktree nor its index is touched. Not committed on the branch on purpose: a stopped agent may have had a trial change in the tree -
# whoever goes on reads the patch and takes what is good. A worktree without edits has no patch file. Runs on every backup pass, on every machine of the farm.
set -u
S="${S:-/tmp/claude-0/s/700943689241/scratchpad}"; F="$S/factory"; R="${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}"; T="$F/tmp"; mkdir -p "$T"
[ $# -gt 0 ] || set -- $(ls -d "$R"/.claude/worktrees/fp-* 2>/dev/null | sed 's|.*/fp-||')
for id in "$@"; do
  w="$R/.claude/worktrees/fp-$id"; d="$F/runs/$id"; [ -d "$w" ] && [ -d "$d" ] || continue
  if [ -z "$(git -C "$w" status --porcelain -- . ':(exclude)*.pyc' 2>/dev/null | head -1)" ]; then rm -f "$d/uncommitted.patch" "$d/uncommitted_base.txt"; continue; fi
  ix="$T/ix.$id.$$"; rm -f "$ix"; h=$(git -C "$w" rev-parse HEAD)
  if GIT_INDEX_FILE="$ix" git -C "$w" read-tree HEAD && GIT_INDEX_FILE="$ix" git -C "$w" add -A -- . ':(exclude)*.pyc' 2>/dev/null && GIT_INDEX_FILE="$ix" git -C "$w" diff --cached --binary HEAD > "$T/patch.$id.$$"; then
    if [ -s "$T/patch.$id.$$" ]; then
      if ! cmp -s "$T/patch.$id.$$" "$d/uncommitted.patch" 2>/dev/null; then mv "$T/patch.$id.$$" "$d/uncommitted.patch"; fi; echo "$h" > "$d/uncommitted_base.txt"
      echo "$id: $(grep -c '^diff --git' "$d/uncommitted.patch") files, $(stat -c %s "$d/uncommitted.patch") bytes on ${h:0:8}"
    else rm -f "$d/uncommitted.patch" "$d/uncommitted_base.txt"; fi
  else echo "$id: COULD NOT SAVE its edits"; fi
  rm -f "$ix" "$T/patch.$id.$$"
done
