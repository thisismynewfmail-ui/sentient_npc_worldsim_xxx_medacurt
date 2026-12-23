#!/bin/bash
# look.sh <kind> <branch or sha> <hall> [device.mjs args...] - pictures of one device kind in a real hall, no browser (Halls A's renderer); coordinator's own look
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/runs/halls/a/tools; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/look
k=$1; r=$2; hall=$3; shift 3
cd $W && git checkout -q --detach "$r" || exit 1
o=$F/out/coord/look/$k; mkdir -p $o
[ -f $o/people.json ] && [ "$(cat $o/sha 2>/dev/null)" = "$(git rev-parse HEAD)" ] || { PYTHONDONTWRITEBYTECODE=1 python3 -B $T/dump_people.py $W $o/people.json && git rev-parse HEAD > $o/sha; }
WEB=$W/web node --max-old-space-size=1100 --import $T/gl/three_hook.mjs $T/device.mjs --place $F/out/halls-a/hv2/world.bin --data $F/out/halls-a/hv2/data.json --people $o/people.json --kind $k --hall $hall --out $o "$@"
