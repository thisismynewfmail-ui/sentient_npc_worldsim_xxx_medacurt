#!/bin/bash
# pic.sh <out> <halls or cams> [gal.mjs args] : pictures without a browser of C's mix of everybody (A's light, C's great spaces, ways3's racks, my live files). NOWAYS=1: without the racks; LANE
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h2; T=$F/runs/halls/b/tools
o=$1; s=$2; shift 2; cd $W; D=$F/out/halls-b/mix_$o; rm -rf $D; mkdir -p $D; python3 -B $F/runs/halls/c/mix.py $D/web || exit 1; [ -f $T/post.sh ] && bash $T/post.sh $D/web
R=""; [ -z "$NOWAYS" ] && R="--ways $F/runs/ways1"
$F/plan/bin/hrun halls-b ${LANE:-light} 560 node $T/gal.mjs --native $F/runs/halls/t/gl --web $D/web --halls "$s" --size ${HSIZE:-medium} --doctrine ${DOC:-harvest} --seed ${SEED:-1234} --out $F/out/halls-b/$o --cache $F/out/halls-b/cache $R "$@"
rm -rf $D
