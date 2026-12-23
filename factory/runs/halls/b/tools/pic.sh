#!/bin/bash
# pic.sh <out> <halls or cams> [gal.mjs args] : pictures without a browser (light lane) of the mixed web; env WEBD (default the mix), NOMIX=1 (keep the mix as it is), LANE
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h2; T=$F/runs/halls/b/tools
o=$1; s=$2; shift 2; cd $W; D=$F/out/halls-b/mix_$o; if [ -z "$NOMIX" ]; then flock $F/tmp/mixa.lock $T/mixa.sh $MIX || exit 1; rm -rf $D; cp -r $F/out/halls-b/mixa $D; else D=$F/out/halls-b/mixa; fi
$F/plan/bin/hrun halls-b ${LANE:-light} 560 node $T/gal.mjs --native $F/runs/halls/t/gl --web ${WEBD:-$D/web} --halls "$s" --size ${HSIZE:-large} --doctrine ${DOC:-harvest} --seed ${SEED:-4242} --out $F/out/halls-b/$o --cache $F/out/halls-b/cache "$@"
[ -n "$NOMIX" ] || rm -rf $D
