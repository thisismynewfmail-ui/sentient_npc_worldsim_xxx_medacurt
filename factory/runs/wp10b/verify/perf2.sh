#!/bin/bash
# one perf run of the same sheets on the WP-10 base tree and on the branch (director tool --perf 12), lane-aware
S=/tmp/claude-0/s/700943689241/scratchpad; V=$S/factory/runs/wp10b/verify
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp10b
for run in 1 2; do
for tree in $V/base_tree $PWD; do
  for i in $(seq 1 2880); do if flock -n $S/browser.lock true && { flock -n $S/heavy01.lock true || flock -n $S/heavy23.lock true; }; then break; fi; sleep 5; done
  sh="hall_v1,mats,seats"; [ "$tree" = "$PWD" ] && sh="hall_v1,hall_v1@cheap,mats,mats@cheap,seats"
  $S/factory/plan/bin/hrun wp10b-v browser 900 node $V/toolsD/parts_gallery.mjs --wt $tree --out $V/perf_out --sheets $sh --perf 12 --port 8897 > /dev/null
  echo "== run $run $(basename $tree)"; grep '^perf' $(ls -t $S/factory/runs/wp10b-v/logs/*node.log | head -1)
done
done
