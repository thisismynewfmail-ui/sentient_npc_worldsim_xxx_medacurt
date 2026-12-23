#!/bin/bash
# runner.sh - run my own queued jobs one after another in the one slot hrun gave this script: every $R/jobs/*.sh by name, each
# taken out of the queue as it starts, its output in $R/jobs_done/<name>.log; ends when the queue is empty.
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/repair
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-v1img || exit 2
export PYTHONDONTWRITEBYTECODE=1
while :; do
  j=$(ls $R/jobs/*.sh 2>/dev/null | head -1)
  [ -n "$j" ] || break
  n=$(basename "$j" .sh)
  mv "$j" "$R/jobs_done/$n.sh" || continue          # (two runners never take the same job)
  echo "== $(date -u +%H:%M:%S) $n"
  t0=$SECONDS
  bash "$R/jobs_done/$n.sh" > "$R/jobs_done/$n.log" 2>&1; rc=$?
  echo "# rc=$rc $((SECONDS - t0))s" >> "$R/jobs_done/$n.log"
  echo "   $n rc=$rc $((SECONDS - t0))s"
done
echo "queue empty"
