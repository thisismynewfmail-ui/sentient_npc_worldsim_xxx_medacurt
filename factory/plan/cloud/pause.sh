#!/bin/bash
# pause.sh <machine number> - puts this helper machine's exact state on GitHub and proves it: every package's commits, unfinished edits, reports, the stage each one is in and the last steps of
# agents that had not finished. It stops nothing and changes no worktree: safe at any time, also while everything runs (a save point), also twice. Prints a table and "SAVED" - or what is not saved.
set -u
N=$1; REPO=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; export S=${S:-/tmp/claude-0/s/700943689241/scratchpad}; export REPO; F=$S/factory; W=claude/bold-tesla-5qkxg2-wip; cd "$REPO" || exit 2
# 1. the newest tools (new files, never written over in place: a script that runs keeps its own copy)
git fetch -q origin "+refs/heads/$W/coord:refs/remotes/wip/coord" && T=$(mktemp -d) && git archive refs/remotes/wip/coord factory/plan | tar -x -C "$T" && cp -r --remove-destination "$T/factory/plan/." "$F/plan/"; rm -rf "${T:-/nonexistent}"
chmod +x "$F"/plan/bin/* "$F"/plan/*.sh "$F"/plan/cloud/*.sh "$F"/plan/tools/*.sh 2>/dev/null
EXTRA=$(cut -d' ' -f2- "$F/farm_extra.txt" 2>/dev/null | tr '\n' ' '); [ "$N" -le 8 ] && for i in $(cat "$F/farm_packages.txt"); do case "$i" in d[1-6]-*) ;; *) case " $EXTRA " in *" $i "*) ;; *) EXTRA="$EXTRA $i";; esac;; esac; done      # (machines 1 to 8 may push the wave devices' own branches only: all else goes by carrier)
OWN=; for i in $(cat "$F/farm_packages.txt"); do case " $EXTRA " in *" $i "*) ;; *) OWN="$OWN $i";; esac; done
# (a package given later and named to nobody: a branch fp/<id> with a worktree of this machine, in neither list - it travels in the carrier too)
for w in .claude/worktrees/fp-*; do i=${w##*/fp-}; [ -d "$F/runs/$i" ] || continue; case " $OWN $EXTRA " in *" $i "*) ;; *) EXTRA="$EXTRA $i"; echo "$i: in no list, taken into the carrier";; esac; done
[ -n "${EXTRA// /}" ] && echo "$N $EXTRA" | tr -s ' ' > "$F/farm_extra.txt"
# 2. where each package stands, what its stopped agent did last, its unfinished edits
python3 -B "$F/plan/tools/stage.py" --write; bash "$F/plan/tools/save_edits.sh" $OWN $EXTRA
# 3. to GitHub
bash "$F/plan/cloud/push_pkg.sh" $OWN; [ -n "${EXTRA// /}" ] && bash "$F/plan/cloud/carrier.sh" "$N" $EXTRA
# 4. the proof: what GitHub holds now against what is here
git fetch -q origin "+refs/heads/$W/*:refs/remotes/wip/*"; bad=0; echo; printf '%-16s %-10s %-9s %-26s %s\n' package branch on-GitHub stage unfinished
for i in $OWN $EXTRA; do
  h=$(git rev-parse -q --verify "fp/$i" || echo none); at=no; tree=
  case " $OWN " in
    *" $i "*) for r in $(git for-each-ref --format='%(refname)' "refs/remotes/wip/$i" "refs/remotes/wip/$i-b[2-9]"); do [ "$(git rev-parse "$r")" = "$h" ] && at=yes; done; tree=refs/remotes/wip/$i-notes;;
    *) git show "refs/remotes/wip/farm-$N:factory/refs.txt" 2>/dev/null | grep -qx "$i $h" && at=yes; tree=refs/remotes/wip/farm-$N;;
  esac
  for f in stage.json last_steps.md uncommitted.patch uncommitted_base.txt; do
    if [ -f "$F/runs/$i/$f" ]; then git show "$tree:factory/runs/$i/$f" 2>/dev/null | cmp -s - "$F/runs/$i/$f" || at="no($f)"; fi
  done
  [ "$at" = yes ] || bad=$((bad+1))
  printf '%-16s %-10s %-9s %-26s %s\n' "$i" "${h:0:9}" "$at" "$(python3 -c "import json;print(json.load(open('$F/runs/$i/stage.json'))['now'])" 2>/dev/null || echo 'no run yet')" "$([ -f "$F/runs/$i/uncommitted.patch" ] && grep -c '^diff --git' "$F/runs/$i/uncommitted.patch") "
done
left=$(ps -eo sess=,args= | grep '[/]plan/bin/hrun ' | awk '{print $1}' | sort -u)
[ -z "$left" ] || { echo; echo "suites still running or queued after their agents (an agent's own batch script starts the next one when a suite is ended: end the whole session, so that nothing writes into somebody's next run):"; for q in $left; do echo "  pkill -s $q    # $(ps -o args= -p "$q" 2>/dev/null | cut -c1-90) -> $(ps -s "$q" -o args= | grep -m1 '[/]plan/bin/hrun ' | cut -d' ' -f3-6)"; done; }
[ $bad = 0 ] && echo "SAVED: machine $N, all of it, $(date -u +%H:%M:%S) UTC" || echo "NOT SAVED: $bad package(s) differ - run it again; if it stays, say so to the coordinator"
exit $bad
