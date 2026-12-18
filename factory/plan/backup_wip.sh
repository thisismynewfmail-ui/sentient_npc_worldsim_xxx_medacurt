#!/bin/bash
# backup_wip.sh - one backup pass of the factory build's work in flight to GitHub (the owner's approval, Dec 18):
#   factory      -> claude/bold-tesla-5qkxg2-wip/factory   (the trunk: verified packages not yet in a push)
#   factory-gen  -> claude/bold-tesla-5qkxg2-wip/wp02      (WP-02's own branch, until it merges)
#   fp/<id>      -> claude/bold-tesla-5qkxg2-wip/<id>      (every package branch not yet merged into the trunk)
# Committed state only (agents commit early and often). Never forces: a rejected ref is logged and left alone.
# A branch carrying a commit without a signature is skipped this pass (logged), never pushed.
set -u
R=${FACTORY_REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}
P=claude/bold-tesla-5qkxg2-wip
LOG=${BACKUP_LOG:-/tmp/claude-0/s/700943689241/scratchpad/factory/runs/backup.log}
ts() { date -u +%Y-%m-%dT%H:%M:%SZ; }
pairs="factory:factory"
if git -C "$R" rev-parse -q --verify refs/heads/factory-gen >/dev/null && \
   ! git -C "$R" merge-base --is-ancestor factory-gen factory 2>/dev/null; then pairs="$pairs factory-gen:wp02"; fi
for b in $(git -C "$R" for-each-ref --format='%(refname:short)' refs/heads/fp/); do
  git -C "$R" merge-base --is-ancestor "$b" factory 2>/dev/null && continue    # merged (or untouched): the trunk holds it
  pairs="$pairs $b:${b#fp/}"
done
refspecs=()
for pr in $pairs; do
  src=${pr%%:*}; dst=$P/${pr#*:}
  bad=""
  for c in $(git -C "$R" rev-list "$src" --not --remotes=origin 2>/dev/null); do
    [ "$(git -C "$R" cat-file -p "$c" | grep -c '^gpgsig')" = 1 ] || { bad="$bad ${c:0:9}"; }
  done
  if [ -n "$bad" ]; then echo "$(ts) SKIP $src -> $dst: unsigned$bad" >> "$LOG"; continue; fi
  refspecs+=("refs/heads/$src:refs/heads/$dst")
done
[ ${#refspecs[@]} -gt 0 ] || { echo "$(ts) nothing to push" >> "$LOG"; exit 0; }
out=$(git -C "$R" push --porcelain origin "${refspecs[@]}" 2>&1); rc=$?
sum=$(echo "$out" | grep -E '^[ *+!=-]	' | awk -F'\t' '{split($2,a,":"); sub("refs/heads/","",a[2]); printf "%s%s %s; ", $1, a[2], $3}')
echo "$(ts) rc=$rc ${sum:-$(echo "$out" | tail -2 | tr '\n' ' ')}" >> "$LOG"
exit $rc
