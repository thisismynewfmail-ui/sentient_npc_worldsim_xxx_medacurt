#!/bin/bash
# wait until a heavy lane and the browser lock are free (hrun blocks on lane 23 otherwise), then render through hrun
# usage: render.sh <tooldir> <wt> <outdir> <sheets> <times> <port>
S=/tmp/claude-0/s/700943689241/scratchpad
for i in $(seq 1 2880); do
  if flock -n $S/browser.lock true && { flock -n $S/heavy01.lock true || flock -n $S/heavy23.lock true; }; then break; fi
  sleep 5
done
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp10b
$S/factory/plan/bin/hrun wp10b-v browser 1500 node "$1/parts_gallery.mjs" --wt "$2" --out "$3" --sheets "$4" --times "$5" --port "$6"
