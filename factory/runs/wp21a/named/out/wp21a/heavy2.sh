H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp21a
while pgrep -f "wp21a/heavy.sh" >/dev/null; do sleep 3; done
for t in cantor2 economy registry; do $H wp21a timed 600 tests/test_hollow_$t.py; done
for s in 22 7 31337; do FUZZ_SEED=$s $H wp21a heavy 1200 tests/test_hollow_controls_fuzz.py; done
cd $O/next; echo NEXT; $H wp21a timed 3000 tests/test_hollow_background.py
$H wp21a light 600 tests/test_hollow_panel.py --unit
