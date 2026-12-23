F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/d4-thorn; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn
until grep -q ALLDONE $O/final_gates.txt; do sleep 3; done
cd $W
g(){ lane=$1; shift; t=$1; shift; l=$($F/plan/bin/hrun d4-thorn $lane $t "$@" 2>&1); rc=$?; log=$(echo "$l" | tail -1 | sed 's/.*log=//'); echo "== $* rc=$rc $log"; grep -hE "^ *FAIL|unrecognized" "$log" 2>/dev/null | cut -c1-260 | head -12; }
for s in 1 2 3; do export FUZZ_SEED=$s; echo seed $s; g light 300 tests/test_hollow_kind.py --kind thorn; done; unset FUZZ_SEED
g light 300 tests/test_hollow_kind.py --kind thorn --world
g light 300 tests/test_hollow_ground.py --unit
g light 300 $F/runs/devkit/demo/mind/check_mind.py --kind thorn
g light 300 $F/runs/devkit/demo/look/check_pose.py web/js/hollow/pose_thorn.js --repo $W
rm -rf $O/finalp; g browser 600 node tools/hollow_people_gallery.mjs --only holds,standins --kinds thorn --port 8842 --out $O/finalp
cd $O/try && git reset -q --hard && git checkout fp/wp23 -- tests/test_hollow_castes2.py sentient/hollow 2>/dev/null; bash $O/sync.sh; git diff --stat HEAD | tail -1
PYTHONHASHSEED=0 g light 600 tests/test_hollow_castes2.py --kind thorn --unit
echo ALLDONE2
