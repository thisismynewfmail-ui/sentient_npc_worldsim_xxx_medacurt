F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn; cd $W; H=$F/plan/bin/hrun
$H d4-thorn light 900 $F/runs/devkit/demo/client/run.py --kind thorn --tree $W 2>&1 | tail -1
$H d4-thorn light 900 tests/test_hollow_factory_client.py 2>&1 | tail -1
$H d4-thorn browser 900 tests/test_hollow_devices.py 2>&1 | tail -1
$H d4-thorn browser 900 tests/test_hollow_shaders.py --kinds thorn 2>&1 | tail -1
$H d4-thorn browser 900 node tools/hollow_devices_gallery.mjs --kinds thorn --sheets all --port 8841 --out $F/out/d4-thorn/final 2>&1 | tail -1
$H d4-thorn browser 900 node tools/hollow_people_gallery.mjs --only holds,standins --kinds thorn --port 8842 --out $F/out/d4-thorn/finalp 2>&1 | tail -1
