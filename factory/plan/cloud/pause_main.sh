#!/bin/bash
# pause_main.sh - puts the MAIN machine's exact state on GitHub and proves it. Stops nothing, changes no worktree: a save point at any time, also while everything runs. Prints a table and "SAVED" - or what is not saved.
set -u
REPO=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; export S=${S:-/tmp/claude-0/s/700943689241/scratchpad}; export REPO; F=$S/factory; W=claude/bold-tesla-5qkxg2-wip; cd "$REPO" || exit 2
touch "$F/.main_container" "$F/plan/cloud/.coord_pushed"      # (the coordinator's folder goes out once, below)
bash "$F/plan/backup_wip.sh"; tail -n 3 "$F/runs/backup.log" | cut -c1-300
bash "$F/plan/push_coord.sh" "Coordinator state (a save point: pause_main.sh)" | tail -n 2
git fetch -q origin "+refs/heads/$W/*:refs/remotes/wip/*" "+refs/heads/claude/bold-tesla-5qkxg2:refs/remotes/origin/claude/bold-tesla-5qkxg2"; bad=0; echo; printf '%-16s %-10s %-10s %-16s %s\n' branch here on-GitHub stage unfinished
on() { local r; for r in "$1" "$1"-b2 "$1"-b3 "$1"-b4 "$1"-b5 "$1"-b6 "$1"-b7 "$1"-b8 "$1"-b9; do [ "$r" = wp28 ] && continue; [ "$(git rev-parse -q --verify "refs/remotes/wip/$r")" = "$2" ] && { echo yes; return; }; done; echo no; }
for b in factory factory-next; do h=$(git rev-parse $b); a=$(on $b $h); [ $a = yes ] || bad=$((bad+1)); printf '%-16s %-10s %-10s\n' $b ${h:0:9} $a; done
ids=$(python3 -B "$F/plan/cloud/who.py" $(ls -d .claude/worktrees/fp-* | sed 's|.*/fp-||'))
for i in $ids; do
  h=$(git rev-parse -q --verify "fp/$i") || continue; git merge-base --is-ancestor "$h" factory && [ -z "$(git -C ".claude/worktrees/fp-$i" status --porcelain -- . ':(exclude)*.pyc' | head -1)" ] && continue
  a=$(on "$i" "$h"); git merge-base --is-ancestor "$h" factory && a=yes
  for f in stage.json last_steps.md uncommitted.patch uncommitted_base.txt; do if [ -f "$F/runs/$i/$f" ]; then git show "refs/remotes/wip/coord:factory/runs/$i/$f" 2>/dev/null | cmp -s - "$F/runs/$i/$f" || a="no($f)"; fi; done
  n=$(git -C ".claude/worktrees/fp-$i" status --porcelain -- . ':(exclude)*.pyc' | wc -l); [ "$n" = 0 ] || [ -s "$F/runs/$i/uncommitted.patch" ] || a="no($n unsaved files, no patch)"
  [ "$a" = yes ] || bad=$((bad+1)); printf '%-16s %-10s %-10s %-16s %s\n' "$i" "${h:0:9}" "$a" "$(python3 -c "import json;print(json.load(open('$F/runs/${i%-r2}/stage.json'))['now'])" 2>/dev/null)" "$([ -f "$F/runs/$i/uncommitted.patch" ] && grep -c '^diff --git' "$F/runs/$i/uncommitted.patch")"
done
# every other worktree: its commit on some branch on GitHub, its edits in a patch
git worktree list --porcelain | sed -n 's/^worktree //p' | while read -r w; do case "${w##*/}" in fp-*|factory-next|factory-trunk|next-*|"${REPO##*/}") continue;; esac; [ -d "$w" ] || continue
  h=$(git -C "$w" rev-parse HEAD); o=yes; [ -n "$(git for-each-ref --count=1 --contains "$h" --format=x refs/remotes/wip refs/remotes/origin)" ] || o="no(commit ${h:0:9} on no branch)"
  n=$(git -C "$w" status --porcelain -- . ':(exclude)*.pyc' | wc -l); [ "$n" = 0 ] || ls "$F"/runs/*/other_trees/"${w##*/}".patch >/dev/null 2>&1 || o="no($n unsaved files, no patch)"; [ "$o" = yes ] || echo "${w##*/}: $o"; done > "$F/tmp/pause_other.txt"; if [ -s "$F/tmp/pause_other.txt" ]; then echo "other worktrees (trial trees: a missing one matters only if somebody works in it):"; cat "$F/tmp/pause_other.txt"; fi
for f in $(cd "$F" && ls runs/agents/*/last_steps.md runs/RESUME_NOW.md runs/TASKS.md runs/STATUS.md runs/gate_state.md plan/cloud/recover_main.sh plan/cloud/sessions.json plan/cloud/machines.json 2>/dev/null); do git show "refs/remotes/wip/coord:factory/$f" 2>/dev/null | cmp -s - "$F/$f" || { echo "NOT on GitHub as it is here: $f"; bad=$((bad+1)); }; done
[ $bad = 0 ] && echo "SAVED: the main machine, all of it, $(date -u +%H:%M:%S) UTC" || echo "NOT SAVED: $bad item(s) differ - an agent may have written meanwhile: run it again"
exit $bad
