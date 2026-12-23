#!/bin/bash
# run.sh <out subdir> <place> <args...>: shoot.mjs in the background through hrun light, WEB = art-h1's web (or $WEBDIR)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/runs/halls/a/tools; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h1
cd $W; out=$1; place=$2; shift 2
export WEB=${WEBDIR:-$W/web}
case $place in hv2) P=$F/out/halls-a/hv2/world.bin; D=$F/out/halls-a/hv2/data.json;; cap) P=$F/out/halls-a/cap/hive2.bin; D=$F/out/halls-a/cap/data.json;; v1) P=$F/out/halls-a/cap/hive1.bin; D=$F/out/halls-a/cap/data1.json;; town) P=$F/out/halls-a/cap/town.bin; D=$F/out/halls-a/cap/data1.json;; esac
exec $F/plan/bin/hrun halls-a light ${TMO:-900} node --max-old-space-size=1100 --import $T/gl/three_hook.mjs $T/shoot.mjs --place $P --data $D --out $F/out/halls-a/$out --size ${SIZE:-960x540} "$@"
