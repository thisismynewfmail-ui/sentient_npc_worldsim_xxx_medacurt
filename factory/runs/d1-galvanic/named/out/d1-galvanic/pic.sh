#!/bin/bash
# pic.sh <name> <shots.json> [size]: the verifier's shots tool on this package's files as they stand
F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/d1-galvanic; R=$F/runs/d1-galvanic; WT=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-galvanic
cp $WT/web/js/hollow/*galvanic.js $O/tree/web/js/hollow/; cp $WT/sentient/hollow/dev_galvanic.py $O/tree/sentient/hollow/; cp $WT/sentient/hollow/kspec/galvanic.py $O/tree/sentient/hollow/kspec/
cp $R/verify/client/_vshots2.mjs $O/tree/tools/_shots.mjs; cd $O/tree
SHOTS=$2 timeout 590 $F/plan/bin/hrun d1-galvanic browser 570 node tools/_shots.mjs --kinds galvanic --sheets device --size ${3:-800x570} --port 8857 --out $O/pics/$1 | tail -4
rm -f $O/tree/tools/_shots.mjs; ls $O/pics/$1/*.png
