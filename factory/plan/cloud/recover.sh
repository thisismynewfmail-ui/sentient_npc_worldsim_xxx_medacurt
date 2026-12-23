#!/bin/bash
# recover.sh <machine number> - "continue...": this helper machine goes on where it stood, after a stop of any length, whether its container is still there or a new one.
# On a fresh container (get this file first: git fetch origin claude/bold-tesla-5qkxg2-wip/coord && git show FETCH_HEAD:factory/plan/cloud/recover.sh > /tmp/recover.sh; bash /tmp/recover.sh <N>)
# it rebuilds everything from GitHub: briefs, tools, branches, worktrees, reports, stages, unfinished edits (as patches). Then, in both cases, it writes for each unfinished package what its next agent
# must know (runs/<id>/resume_note.md) and the arguments of its workflow (runs/<id>/resume_args.json) and says what to launch. It never touches a branch, worktree or report that exists here.
set -u
N=$1; REPO=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; export S=${S:-/tmp/claude-0/s/700943689241/scratchpad}; export REPO; F=$S/factory; W=claude/bold-tesla-5qkxg2-wip; cd "$REPO" || exit 2
git fetch -q origin "+refs/heads/$W/*:refs/remotes/wip/*" || { echo "GitHub does not answer: try again"; exit 1; }
mkdir -p "$F"; T=$(mktemp -d); git archive refs/remotes/wip/coord factory/plan | tar -x -C "$T" && cp -r --remove-destination "$T/factory/plan/." "$(mkdir -p "$F/plan"; echo "$F/plan/")"; rm -rf "$T"
chmod +x "$F"/plan/bin/* "$F"/plan/*.sh "$F"/plan/cloud/*.sh "$F"/plan/tools/*.sh 2>/dev/null
fresh=0; [ -s "$F/farm_packages.txt" ] || fresh=1
if [ $fresh = 1 ]; then      # the lists of a lost machine: what it had of its own (machines.json) and what travelled in its carrier
  python3 - "$N" "$F" <<'PY'
import json, sys
n, F = sys.argv[1:]; m = json.load(open(F + "/plan/cloud/machines.json"))[n]
import os, subprocess
r = subprocess.run(["git", "-C", os.environ["REPO"], "show", f"refs/remotes/wip/farm-{n}:factory/refs.txt"], capture_output=True, text=True).stdout.split()[::2]      # what its carrier brought: those packages have no branch of their own that is up to date
own = [i for i in m if i.startswith("d") and not i.startswith("d7-")] if int(n) <= 8 else [i for i in m if i not in r]; extra = [i for i in m if i not in own] + [i for i in r if i not in m]
open(F + "/farm_packages.txt", "w").write(" ".join(own) + "\n")
if extra: open(F + "/farm_extra.txt", "w").write(" ".join([n] + extra) + "\n")
PY
fi
OWN=$(cat "$F/farm_packages.txt"); EXTRA=$(cut -d' ' -f2- "$F/farm_extra.txt" 2>/dev/null)
bash "$F/plan/cloud/bootstrap.sh" $OWN | tail -3
for i in $EXTRA; do                       # packages that travel in the carrier: their branch at the carrier's commit, their worktree
  h=$(git show "refs/remotes/wip/farm-$N:factory/refs.txt" 2>/dev/null | awk -v i="$i" '$1==i{print $2}')
  [ -d ".claude/worktrees/fp-$i" ] && continue
  if git rev-parse -q --verify "refs/remotes/wip/$i" >/dev/null && [ -z "$h" ]; then h=refs/remotes/wip/$i; fi
  git worktree prune; git worktree add -q -B "fp/$i" ".claude/worktrees/fp-$i" "${h:-factory-next}" && echo "$i: worktree at $(git rev-parse --short "fp/$i")"
done
for i in $OWN $EXTRA; do                  # reports: this machine's own, saved with the package; a file that is newer here stays
  d=$F/runs/$i; mkdir -p "$d"; t=refs/remotes/wip/$i-notes; case " $OWN " in *" $i "*) ;; *) t=refs/remotes/wip/farm-$N;; esac
  if { [ $fresh = 1 ] || [ ! -f "$d/stage.json" ]; } && git cat-file -e "$t:factory/runs/$i" 2>/dev/null; then rm -f "$d"/{stage.json,last_steps.md,uncommitted.patch,uncommitted_base.txt}; git archive "$t" "factory/runs/$i" 2>/dev/null | tar -x --strip-components=3 -C "$d" 2>/dev/null && echo "$i: reports back from GitHub"; fi
done
python3 -B "$F/plan/tools/named.py" restore      # (trial patches and probes that the notes name, back at their paths)
bash "$F/plan/tools/clean_trees.sh" $OWN $EXTRA      # (a stopped verifier's trees: its successor makes them again under the same names)
[ $fresh = 1 ] || { python3 -B "$F/plan/tools/stage.py" --write; bash "$F/plan/tools/save_edits.sh" $OWN $EXTRA; }      # (the container is still there: its own records are the newest)
grep -q '^https://claude.ai/code/session_' "$F/farm_session.txt" 2>/dev/null || echo "FIRST write this session's own URL (https://claude.ai/code/<session id>) into $F/farm_session.txt, one line, then run this again"
echo; python3 -B "$F/plan/cloud/resume_args.py" $OWN $EXTRA
echo; echo "Now: 1. farm_loop.sh in the background (timeout 7200000 ms)   2. for each line 'goes on with': one Workflow call with a copy of the script named (F/plan/<script>, copied into your own scratchpad) and the JSON object of its args file - all at once, no finished stage is done again."
