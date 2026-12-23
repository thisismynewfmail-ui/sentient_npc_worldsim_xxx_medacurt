#!/bin/bash
# save_edits.sh [<id>...] - the unfinished (uncommitted) edits of every package worktree as F/runs/<id>/uncommitted.patch (+ uncommitted_base.txt = the commit it applies to).
# Made with an index of its own: neither the worktree nor its index is touched. Not committed on the branch on purpose: a stopped agent may have had a trial change in the tree -
# whoever goes on reads the patch and takes what is good. A worktree without edits has no patch file. Runs on every backup pass, on every machine of the farm.
set -u
S="${S:-/tmp/claude-0/s/700943689241/scratchpad}"; F="$S/factory"; R="${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}"; T="$F/tmp"; mkdir -p "$T"
[ $# -gt 0 ] || set -- $(python3 -B "$F/plan/cloud/who.py" $(ls -d "$R"/.claude/worktrees/fp-* 2>/dev/null | sed 's|.*/fp-||'))
for id in "$@"; do
  w="$R/.claude/worktrees/fp-$id"; d="$F/runs/$id"; [ -d "$w" ] || continue; mkdir -p "$d"      # (a follow-up branch <id>-r2 may have no folder of its own yet)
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
# other trees of this machine (a trial tree, a live tree, a checker's): what is uncommitted there and in no package - kept beside the package whose name the tree has, else beside the first one
P0=${1:-}
git -C "$R" worktree list --porcelain | sed -n 's/^worktree //p' | while read -r w; do
  n=${w##*/}; case "$n" in fp-*|factory-next|next-*|trunk*|"${R##*/}") continue;; esac; [ -d "$w" ] || continue
  o=$P0; for id in "$@"; do case "$w" in *"$id"*) o=$id;; esac; done; d="$F/runs/$o/other_trees"; [ -n "$o" ] && [ -d "$F/runs/$o" ] || continue
  if [ -z "$(git -C "$w" status --porcelain -- . ':(exclude)*.pyc' 2>/dev/null | head -1)" ]; then rm -f "$d/$n.patch"; continue; fi
  ix="$T/ix.$n.$$"; rm -f "$ix"; h=$(git -C "$w" rev-parse HEAD); mkdir -p "$d"
  if GIT_INDEX_FILE="$ix" git -C "$w" read-tree HEAD && GIT_INDEX_FILE="$ix" git -C "$w" add -A -- . ':(exclude)*.pyc' 2>/dev/null && { echo "# worktree $n on $h"; GIT_INDEX_FILE="$ix" git -C "$w" diff --cached --binary HEAD; } > "$T/patch.$n.$$" && [ "$(stat -c %s "$T/patch.$n.$$")" -lt 4000000 ]; then
    cmp -s "$T/patch.$n.$$" "$d/$n.patch" 2>/dev/null || { mv "$T/patch.$n.$$" "$d/$n.patch"; echo "other tree $n: $(grep -c '^diff --git' "$d/$n.patch") files, beside $o"; }
  fi; rm -f "$ix" "$T/patch.$n.$$"
done
# what the notes name outside the report folders (trial patches, probes): kept beside each package
python3 -B "$F/plan/tools/named.py" save "$@"
