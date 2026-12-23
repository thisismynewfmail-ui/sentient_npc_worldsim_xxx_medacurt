#!/bin/bash
# look.sh <out name> <shots> [more great.mjs args] : pictures in Chromium (browser lane) with the stand-in mood; env WORLD (default wLH), COLS
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h2; T=$F/runs/halls/b/tools
o=$1; s=$2; shift 2; cd $W; $T/mkweb.sh || exit 1
mkdir -p $F/out/halls-b/$o
WEB=$F/out/halls-b/mix/web $F/plan/bin/hrun halls-b browser 540 node $T/great.mjs --world ${WORLD:-$F/out/halls-b/wLH} --out $F/out/halls-b/$o --shots "$s" --size ${SIZE:-960x540} "$@"
L=$(ls -t $F/runs/halls-b/logs/*node.log | head -1); grep -v "GL Driver\|404\|parallel_shader" $L | cut -c1-430
cd $F/out/halls-b/$o && python3 $T/sheet.py sheet.jpg ${COLS:-2} 960 $(python3 -c "
import json,sys,os
r=json.load(open('report.json'))['rep']; print(' '.join(k+'.jpg' for k in r if os.path.exists(k+'.jpg')))" | sed "s#\([^ ]*\)#$PWD/\1#g")
