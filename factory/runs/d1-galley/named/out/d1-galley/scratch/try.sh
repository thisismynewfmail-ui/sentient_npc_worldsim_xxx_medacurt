# try.sh L hand0 hand1 end elbowout loopw loopr : a copy of the tree's web with these numbers, fitted at slot 1
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-galley; T=$(mktemp -d /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-galley/scratch/tryXXXX)
cp -r $W/web $W/tests $W/sentient $T/ 2>/dev/null; cp -r $W/data $W/content $T/ 2>/dev/null
cd $T
sed -i "s/lowerArm - 0.7, b/lowerArm - $1, b/; s/hand: Object.freeze(\[0.43, 0.81\]), end: 0.95/hand: Object.freeze([$2, $3]), end: $4/; s/HAND\[3\] = 0.16;/HAND[3] = $5;/" web/js/hollow/pose_galley.js
sed -i "s/LOOP_R = 0.09, LOOP_W = 0.125/LOOP_R = $7, LOOP_W = $6/; s/0.012 \* bump(t, butt, 0.02)/0.004 * bump(t, butt, 0.02)/" web/js/hollow/kind_galley.js
PYTHONDONTWRITEBYTECODE=1 python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-galley/scratch/fit2.py '[1]' > $T/out.txt 2>&1
echo "== $*"; grep "BAD\|CLOTH\|rror" $T/out.txt | cut -c1-150; tail -1 $T/out.txt | cut -c1-200; rm -rf $T
