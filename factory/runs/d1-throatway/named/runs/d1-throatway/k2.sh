# the kind runner on the scratch copy x2 (branch + the runner of fp/wp31r + the castes of fp/wp23)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-throatway; X=$F/out/d1-throatway/${T:-x2}
for f in sentient/hollow/kspec/throatway.py sentient/hollow/dev_throatway.py sentient/hollow/klines/throatway.py tests/kinds/throatway.py web/js/hollow/kind_throatway.js web/js/hollow/pose_throatway.js docs/hollow-kinds/throatway.md; do cp $W/$f $X/$f; done
cd $X; PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_kind.py --kind throatway "$@" 2>&1 | grep -v "^ok\|^\[hollow" | cut -c1-300
