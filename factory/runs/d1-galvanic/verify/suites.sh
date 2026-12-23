#!/bin/bash
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees
P=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit
cd $W/v-d1-galvanic-server$1 || exit
run(){ $H d1-galvanic-v$1 "${@:2}"; }
T="$1"
for sd in "" 5151 90210; do FUZZ_SEED=$sd run "$T" light 600 tests/test_hollow_kind.py --kind galvanic; done
run "$T" light 300 $P/demo/mind/check_mind.py --kind galvanic
for s in registry devices panel panel_math panel_client lines saves standins words econz decks chores holds minds2 economy hive_gen; do [ -f tests/test_hollow_$s.py ] && run "$T" light 900 tests/test_hollow_$s.py; done
for sd in 911 424242 77031; do FUZZ_SEED=$sd run "$T" light 900 tests/test_hollow_controls_fuzz.py --kinds galvanic; done
run "$T" light 900 tests/test_hollow_captive_mind.py --no-world
run "$T" heavy 1800 tests/test_hollow_ground.py
run "$T" heavy 1800 tests/test_hollow_work_devices.py
run "$T" heavy 1800 tests/test_hollow_safety.py
run "$T" heavy 1800 tests/test_hollow_background.py
[ -z "$T" ] && run "$T" heavy 1800 tests/test_hollow.py
