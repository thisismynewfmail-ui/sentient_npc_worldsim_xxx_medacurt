#!/bin/bash
F=/tmp/claude-0/s/700943689241/scratchpad/factory; SP=/tmp/claude-0/s/922215314773/scratchpad/v2; H=$F/plan/bin/hrun; K=$1
case $K in branch) D=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d1-galvanic;; *) D=$SP/$K;; esac
cd $D || exit 1; mkdir -p $SP/log/$K
r(){ n=$1; shift; "$H" d1-galvanic-rv2 "$@" > $SP/log/$K/$n.out 2>&1; echo "$K $n rc=$?" >> $SP/log/results.txt; }
if [ $K != base ]; then
r kind light 900 tests/test_hollow_kind.py --kind galvanic
r panel_kind light 600 tests/test_hollow_panel_kind.py --kind galvanic
r check_mind light 300 $F/runs/devkit/demo/mind/check_mind.py --kind galvanic
r minds2 light 600 tests/test_hollow_minds2.py --kind galvanic
r fuzz light 900 tests/test_hollow_controls_fuzz.py --kind galvanic
fi
[ $K = branch ] && exit
for s in registry devices chores work_devices safety captive_mind words lines saves standins economy panel panel_client panel_math econz decks holds cantor2 background people factory_client seams biomech; do
 [ -f tests/test_hollow_$s.py ] || { echo "$K $s none" >> $SP/log/results.txt; continue; }
 a=; [ $s = captive_mind ] && a=--no-world; [ $s = people ] && a=--no-browser
 r $s light 1200 tests/test_hollow_$s.py $a; done
r ground heavy 1800 tests/test_hollow_ground.py
[ $K = merged ] && r world heavy 1800 tests/test_hollow_kind.py --kind galvanic --world
r hollow heavy 1800 tests/test_hollow.py
echo "$K DONE" >> $SP/log/results.txt
