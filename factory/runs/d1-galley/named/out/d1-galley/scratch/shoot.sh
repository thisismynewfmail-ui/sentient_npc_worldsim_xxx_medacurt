#!/bin/bash
# shoot.sh <states.json> <outdir> [size]
export GAL_ROOT=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-galley GAL_STATES=$1
cd $GAL_ROOT; F=/tmp/claude-0/s/700943689241/scratchpad/factory
$F/plan/bin/hrun d1-galley browser 400 node $F/out/d1-galley/scratch/gal/tools/states.mjs --kinds galley --out $2 --size ${3:-800x600} --port 8931
tail -8 $(ls -t $F/runs/d1-galley/logs/*_node.log | head -1) | cut -c1-600
