#!/bin/bash
# perf of the same sheets on the WP-10 base tree and on the package branch, twice each (the better min is reported)
S=/tmp/claude-0/s/700943689241/scratchpad; D=$S/factory/runs/wp10b/director
for i in $(seq 1 1440); do if flock -n $S/browser.lock true && { flock -n $S/heavy01.lock true || flock -n $S/heavy23.lock true; }; then break; fi; sleep 5; done
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp10b
for run in 1 2; do
  for tree in $D/base_tree $PWD; do
    sh="hall_v1,bones_v1,seats,mats"; [ "$tree" = "$PWD" ] && sh="hall_v1,bones_v1,seats,mats,hall_v1@cheap,mats@cheap,hall,bones"
    $S/factory/plan/bin/hrun wp10b browser 900 node $D/tools/parts_gallery.mjs --wt $tree --out $D/perf_out --sheets $sh --perf 12 --port 8896 > /dev/null
    echo "== run $run $(basename $tree)"; grep '^perf' $(ls -t $S/factory/runs/wp10b/logs/*node.log | head -1)
  done
done
