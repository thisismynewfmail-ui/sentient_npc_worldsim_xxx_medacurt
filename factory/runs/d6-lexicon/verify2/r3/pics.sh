F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d6-lexicon; O=$F/out/d6-lexicon-rv2/r3
c=$1; o=$2; p=$3; T=$O/tree_$o; mkdir $T || exit 1; cp -r $W/sentient $W/web $W/tests $W/tools $W/*.py $T/
python3 -B $F/runs/d6-lexicon/verify/patch.py $T $c
sed -i 's/^  const anchorMesh = (kind, x, y, z) => {/&\n    if (kind === "lexicon") return;/' $T/tools/hollow_devices_gallery.mjs
cd $T; $F/plan/bin/hrun d6-lexicon-rv2 browser 500 node tools/hollow_devices_gallery.mjs --kinds lexicon --sheets devices --port $p --out $O/$o 2>&1 | tail -2
