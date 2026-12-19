#!/bin/bash
# After a container restart (or before a pause): save every package worktree's uncommitted work as a signed WIP commit;
# list heads and reports.   recover.sh ["why the work stopped"]
WHY=${1:-when the container restarted}
cd /home/user/sentient_npc_worldsim_xxx_medacurt || exit 1
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs
for d in .claude/worktrees/fp-* .claude/worktrees/factory-gen; do
  [ -d "$d" ] || continue
  w=$(basename $d)
  git -C $d status --short | grep '\.pyc$' | awk '{print $2}' | xargs -r git -C $d checkout -- 2>/dev/null
  paths=$(git -C $d status --porcelain | grep -v '\.pyc$' | awk '{print $2}')
  if [ -n "$paths" ]; then
    (cd $d && git add -- $paths) && git -C $d commit -q -m "WIP: the agent's uncommitted work $WHY, saved as it stood

Not complete or verified; the next agent of this package finishes it.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx" && echo "SAVED $w: $(git -C $d log -1 --format=%h) sig=$(git -C $d cat-file -p HEAD | grep -c '^gpgsig') ($(echo $paths | wc -w) files)"
  fi
  p=${w#fp-}; [ "$w" = factory-gen ] && p=wp02
  echo "$w HEAD $(git -C $d log -1 --format='%h %s' | cut -c1-90) | reports: $(ls $R/$p 2>/dev/null | grep -E 'builder_report.json|verdict.json|repair_report.json|report.md|verdict.md' | tr '\n' ' ')"
done
