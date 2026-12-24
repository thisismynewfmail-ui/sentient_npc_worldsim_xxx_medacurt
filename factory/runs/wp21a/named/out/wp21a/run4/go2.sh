H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
R=/tmp/claude-0/s/700943689241/scratchpad/factory
F=$R/out/wp21a/run4/sum2.txt
for p in p01b_bg_b4 p02_crown_free p04_clock p05_crown_bound p06_junk p07_bg_inherit p08_trap_seed p09_memory_goal; do $H wp21a light 600 $R/runs/wp21a/verify/$p.py >>$F 2>&1; done
for s in 12345 1 22 777 4242 2026; do FUZZ_SEED=$s $H wp21a light 900 tests/test_hollow_controls_fuzz.py --skip S0,S2,S3,S5 >>$F 2>&1; done
FUZZ_N=6 $H wp21a light 900 tests/test_hollow_controls_fuzz.py --full >>$F 2>&1
echo ALLDONE >>$F
