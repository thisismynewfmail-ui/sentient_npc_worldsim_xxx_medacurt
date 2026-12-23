H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
for t in controls_fuzz safety creative body_devices work_devices; do $H wp21a heavy 2400 tests/test_hollow_$t.py; done
$H wp21a heavy 2400 tests/test_hollow.py
$H wp21a heavy 2400 tests/test_hollow_panel.py --world
FUZZ_N=6 $H wp21a heavy 2400 tests/test_hollow_controls_fuzz.py --full
FUZZ_SEED=12345 $H wp21a heavy 2400 tests/test_hollow_controls_fuzz.py
for t in saves holds capsule_place background; do $H wp21a heavy 2400 tests/test_hollow_$t.py; done
