H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
F=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp21a/run4/s4.txt; :>$F
for s in 12345 22 777; do FUZZ_SEED=$s $H wp21a light 900 tests/test_hollow_controls_fuzz.py --skip S0,S1,S2,S3,S5 >>$F 2>&1 & done
FUZZ_SEED=777 $H wp21a light 900 tests/test_hollow_controls_fuzz.py --kind yoke --skip S0,S2,S3,S4,S5 >>$F 2>&1 &
wait; echo ALLDONE >>$F
