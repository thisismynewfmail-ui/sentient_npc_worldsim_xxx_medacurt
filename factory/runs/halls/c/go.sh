#!/bin/bash
# go.sh <out name> <shots> [more look.mjs args]: my look tool through hrun (light), from the worktree; each run draws a web folder of its own, so that I can go on writing
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3
n=$1; s=$2; shift 2; O=$F/out/halls-c/web_$n
cd $W && OUT=$O $F/runs/halls/c/mix.sh; WEB=$O $F/plan/bin/hrun halls-c ${LANE:-light} 580 node --import $F/runs/halls/a/tools/gl/three_hook.mjs $F/runs/halls/c/look.mjs --hv $F/out/halls-c/hv_${SIZE:-medium} --out $F/out/halls-c/$n --shots "$s" "$@" | tee /tmp/halls_c_$n.txt | tail -1
L=$(grep -o "/tmp[^ ]*_node.log" /tmp/halls_c_$n.txt | tail -1); [ -n "$L" ] || L=$(ls -t $F/runs/halls-c/logs/*_node.log | head -1)
grep -v "^#" "$L" | tail -${TAIL:-60}; rm -f /tmp/halls_c_$n.txt; rm -rf $O
