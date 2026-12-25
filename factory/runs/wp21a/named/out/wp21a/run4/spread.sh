H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
F=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp21a/run4/spread.txt; :>$F
a(){ for s in "$@"; do FUZZ_SEED=$s $H wp21a light 1500 tests/test_hollow_controls_fuzz.py >>$F 2>&1; done; }
a 12345 3 99 & a 777 5 2027 & wait; echo ALLDONE >>$F
