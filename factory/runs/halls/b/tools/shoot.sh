#!/bin/bash
# shoot.sh <out name> <shots> [more args]: my pictures through the light lane, from the worktree
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h2
cd $W; O=$1; S=$2; shift 2; WORLD=${WORLD:-$F/out/halls-b/wLH}
WEB=${WEB:-$W/web} $F/plan/bin/hrun halls-b light 420 node --import $F/runs/halls/b/tools/gl/three_hook.mjs $F/runs/halls/b/tools/shootb.mjs --world $WORLD --shots "$S" --out $F/out/halls-b/$O "$@"
L=$(ls -t $F/runs/halls-b/logs/*node.log | head -1); grep -v "^#\|KHR_par" $L | cut -c1-1500 | tail -25
