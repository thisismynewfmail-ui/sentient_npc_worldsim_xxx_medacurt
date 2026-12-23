H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp21a/run3
r(){ m=$1; t=$2; shift 2; $H wp21a $m $t "$@" >>$O/sum.txt 2>&1; }
lightq(){ for t in "test_hollow_panel --unit" "test_hollow_safety --unit" test_hollow_registry test_hollow_words test_hollow_panel_client test_hollow_devices test_hollow_panel_math test_hollow_cantor2 test_hollow_economy test_hollow_econz test_hollow_framework2 test_hollow_logistics test_hollow_saves; do set -- $t; f=$1; shift; r light 900 tests/$f.py "$@"; done; }
h1(){ r timed 1800 tests/test_hollow_background.py; r heavy 1800 tests/test_hollow_creative.py; r heavy 1800 tests/test_hollow.py; r heavy 1800 tests/test_hollow_capsule_place.py; }
h2(){ r heavy 2400 tests/test_hollow_controls_fuzz.py; r heavy 1800 tests/test_hollow_safety.py; r heavy 1800 tests/test_hollow_holds.py; }
h3(){ r heavy 2400 tests/test_hollow_panel.py --world; r heavy 1800 tests/test_hollow_body_devices.py; r heavy 1800 tests/test_hollow_work_devices.py; }
lightq & h1 & h2 & h3 & wait; echo ALLDONE >> $O/sum.txt
