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
T0=$(dirname "$0")/tools; timeout 200 python3 -B "$T0/stage.py" --write >> "$LOG" 2>&1; timeout 200 bash "$T0/save_edits.sh" > /dev/null 2>&1; timeout 200 python3 -B "$T0/agents_state.py" >> "$LOG" 2>&1; bash "$T0/gate_state.sh" > /dev/null 2>&1      # where each package stands, its last steps, its unfinished edits (they go out with the coordinator's folder)
pairs="factory:factory"
if git -C "$R" rev-parse -q --verify refs/heads/factory-next >/dev/null; then pairs="$pairs factory-next:factory-next"; fi   # the integration preview (Dec 23)
if git -C "$R" rev-parse -q --verify refs/heads/factory-gen >/dev/null && \
   ! git -C "$R" merge-base --is-ancestor factory-gen factory 2>/dev/null; then pairs="$pairs factory-gen:wp02"; fi
for b in $(git -C "$R" for-each-ref --format='%(refname:short)' refs/heads/fp/); do
  git -C "$R" merge-base --is-ancestor "$b" factory 2>/dev/null && continue    # merged (or untouched): the trunk holds it
  [ -n "$(python3 -B "$(dirname "$0")/cloud/who.py" "${b#fp/}")" ] || continue     # (a helper machine has it: cloud/machines.json - its branch on GitHub is that machine's alone, ours here may be old)
  [ "$b" = fp/wp28 ] && { pairs="$pairs $b:wp28-b2"; continue; }     # (wip/wp28 is the owner's own unrelated branch: never push there)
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
# a branch whose tip was amended after its last backup is refused (never forced): keep both - push it under <name>-b2, -b3 ...
echo "$out" | grep -E '^!	.*non-fast-forward|^!	.*fetch first' | awk -F'\t' '{print $2}' | while IFS=: read -r src dst; do
  for n in 2 3 4 5 6 7 8 9; do
    if git -C "$R" push --porcelain origin "$src:$dst-b$n" >/dev/null 2>&1; then echo "$(ts) amended: ${src#refs/heads/} -> ${dst#refs/heads/}-b$n" >> "$LOG"; break; fi
  done
done
# the briefs, handbook and reports for the farm machines (and against a loss of this machine), at most every 10 minutes
if [ -z "$(find "$(dirname "$0")/cloud/.coord_pushed" -mmin -10 2>/dev/null)" ]; then
  touch "$(dirname "$0")/cloud/.coord_pushed"; echo "$(ts) coord: $(timeout 300 "$(dirname "$0")/push_coord.sh" "Coordinator state" 2>&1 | tail -1)" >> "$LOG"
fi
exit $rc
