export PYTHONDONTWRITEBYTECODE=1
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward; r(){ /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d3-shelfward "$@" | cut -c1-200; }
case $1 in
1) for t in registry minds2:k lines words captive_mind:w controls_fuzz:k seams; do n=${t%%:*}; a=""; case $t in *:k) a="--kind shelfward";; *:w) a="--no-world";; esac; r light 1500 tests/test_hollow_$n.py $a; done;;
2) r light 900 tests/test_hollow_panel.py --kind shelfward; for n in chores framework2 creative kept economy body_devices; do r light 900 tests/test_hollow_$n.py; done;;
3) r light 600 tests/test_hollow_factory_client.py --kind shelfward; r light 600 tests/test_hollow_devices.py; r light 600 tests/test_hollow_standins.py; r browser 600 tests/test_hollow_shaders.py --kinds shelfward; r light 600 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/client/run.py --kind shelfward --tree $PWD; r light 600 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/check_mind.py --kind shelfward;  r light 900 tests/test_hollow_people.py --kind shelfward --no-browser;;
esac
echo DONE
