#!/bin/bash
# shoot.sh <shots.json> <name> [size]
F=/tmp/claude-0/s/700943689241/scratchpad/factory; R=$F/runs/d1-lung/repair
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-lung
SHOTS=$R/$1 NAME=$2.png $F/plan/bin/hrun d1-lung browser 500 node $R/shots.mjs --kinds lung --port $((8900+RANDOM%80)) --size ${3:-640x480} --out $F/out/d1-lung/repair 2>&1 | tail -12
