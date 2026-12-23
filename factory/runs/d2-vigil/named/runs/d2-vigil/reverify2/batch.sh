R=/home/user/sentient_npc_worldsim_xxx_medacurt; F=/tmp/claude-0/s/700943689241/scratchpad/factory; H=$F/plan/bin/hrun; O=$F/runs/d2-vigil/reverify2
wt=$1; tag=$2; cd $R/.claude/worktrees/$wt || exit 1
r(){ n=$1; m=$2; shift 2; $H d2-vigil-rv2 $m 900 "$@" 2>&1 | sed "s/^/$tag $n | /" >> $O/$tag.txt; }
: > $O/$tag.txt
for s in 3 808 60606; do FUZZ_SEED=$s r kind_$s light tests/test_hollow_kind.py --kind vigil; done
for t in registry words lines devices standins saves creative safety chores plan_msg; do r $t light tests/test_hollow_$t.py; done
r panel light tests/test_hollow_panel.py --kind vigil
r panel_kind light tests/test_hollow_panel_kind.py --kind vigil
r minds2 light tests/test_hollow_minds2.py --kind vigil
r captive_mind light tests/test_hollow_captive_mind.py --no-world
r mind light $F/runs/devkit/demo/mind/check_mind.py --kind vigil
r fclient light tests/test_hollow_factory_client.py --kind vigil
r shaders light tests/test_hollow_shaders.py --kinds vigil
r people light tests/test_hollow_people.py --kind vigil --no-browser
r economy light tests/test_hollow_economy.py
FUZZ_N=100 FUZZ_SEED=2468 r fuzz heavy tests/test_hollow_controls_fuzz.py --kinds vigil
echo DONE >> $O/$tag.txt
