export PYTHONDONTWRITEBYTECODE=1
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward; r(){ /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d3-shelfward "$@" | cut -c1-90; }
case $1 in
1) for s in 1 2 3 7; do FUZZ_SEED=$s r light 900 tests/test_hollow_kind.py --kind shelfward; done; r light 900 tests/test_hollow_kind.py --kind shelfward; r light 600 tests/test_hollow_factory_client.py --kind shelfward;;
2) r light 600 tests/test_hollow_standins.py; r light 600 tests/test_hollow_devices.py; r light 600 /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward/r3/client/run.py --kind shelfward --tree $PWD; r light 600 /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward/r3/look/check_pose.py web/js/hollow/pose_shelfward.js --repo $PWD; r light 600 /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward/r3/look/check_fit.py shelfward --repo $PWD; r browser 600 tests/test_hollow_shaders.py --kinds shelfward;;
esac
echo DONE
