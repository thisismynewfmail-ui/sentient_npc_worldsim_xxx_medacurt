#!/bin/bash
# wait until a heavy lane and the browser lock look free (avoid hrun's lane-23 trap), then render through hrun
# usage: render.sh <outdir> <sheets> <times> [extra args...]
S=/tmp/claude-0/s/700943689241/scratchpad
for i in $(seq 1 1440); do
  if flock -n $S/browser.lock true && { flock -n $S/heavy01.lock true || flock -n $S/heavy23.lock true; }; then break; fi
  sleep 5
done
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp10b
out=$1; sh=$2; tm=$3; shift 3
$S/factory/plan/bin/hrun wp10b browser 1500 node $S/factory/runs/wp10b/director/tools/parts_gallery.mjs --wt $PWD --out "$out" --sheets "$sh" --times "$tm" --port 8891 "$@"
tail -14 $(ls -t $S/factory/runs/wp10b/logs/*node.log | head -1) | cut -c1-300
