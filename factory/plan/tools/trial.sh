#!/bin/bash
# trial.sh - rebuilds the LOCAL trial tree (.claude/worktrees/look, detached): factory-next + every device branch that has code (refs/remotes/wip/d*, mirrored by watch_farm.py). Never pushed.
# prints one line per branch that does not merge cleanly (left out) and the head at the end.
R=/home/user/sentient_npc_worldsim_xxx_medacurt; T=$R/.claude/worktrees/look
git -C $T checkout -q --detach ${1:-factory-next} || exit 1
n=0; bad=
for b in $(git -C $R for-each-ref --format='%(refname:short)' refs/remotes/wip | grep -E '^wip/d[1-6]-[a-z0-9]+$' | sort); do
  [ "$(git -C $R rev-list --count $b --not $(git -C $T rev-parse HEAD))" = 0 ] && continue
  if git -C $T merge --no-ff --no-gpg-sign -q -m "Trial: ${b#wip/}" $b >/dev/null 2>&1; then n=$((n+1)); else bad="$bad ${b#wip/}($(git -C $T diff --name-only --diff-filter=U | tr '\n' ' '))"; git -C $T merge --abort 2>/dev/null; fi
done
echo "trial tree $(git -C $T rev-parse --short HEAD): $n branches merged; conflicts:${bad:- none}"
