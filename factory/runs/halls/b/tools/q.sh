#!/bin/bash
# q.sh <out name> <shots of cams.json or shots.json> [more args of quick.mjs]: the software preview, as a jpg
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/runs/halls/b/tools; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h2; o=$1; s=$2; shift 2
cd $W; WEB=$W/web timeout 200 node --import $T/gl/three_hook.mjs $T/quick.mjs --world ${WORLD:-$F/out/halls-b/wLH} --cams --shots $s --size ${SIZE:-960x540} --out $F/out/halls-b/q/$o.png "$@" 2>&1 | cut -c1-260
python3 -B -c "from PIL import Image; im=Image.open('$F/out/halls-b/q/$o.png').convert('RGB'); im.save('$F/out/halls-b/q/$o.jpg',quality=88)"; rm -f $F/out/halls-b/q/$o.png
