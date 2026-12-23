H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-lung-v
r(){ n=$1; shift; $H d1-lung-v "$@" >$O/$n.txt 2>&1; echo "$n rc $?" >>$O/RC.txt; }
( for s in 11 202 9091 31337; do FUZZ_SEED=$s r kind_$s light 900 tests/test_hollow_kind.py --kind lung; done ) &
( r lines light 600 tests/test_hollow_lines.py; r words light 600 tests/test_hollow_words.py; r registry light 600 tests/test_hollow_registry.py; r minds2 light 900 tests/test_hollow_minds2.py --kind lung; r capmind light 900 tests/test_hollow_captive_mind.py --no-world
 r cantor2 light 900 tests/test_hollow_cantor2.py --kind lung; r economy light 900 tests/test_hollow_economy.py ) &
( r panel light 900 tests/test_hollow_panel.py --kind lung; r pkind light 900 tests/test_hollow_panel_kind.py --kind lung; r fuzz light 1500 tests/test_hollow_controls_fuzz.py --kind lung; r pmath light 600 tests/test_hollow_panel_math.py
 r cmind light 600 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/check_mind.py --kind lung; r background light 900 tests/test_hollow_background.py; r growth light 900 tests/test_hollow_growth.py; r gate timed 900 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/panel/gate.py --kind lung ) &
wait; echo ALLDONE >>$O/RC.txt
