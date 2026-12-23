r(){ n=$1; shift; /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-orrery-v "$@" > /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery/v/$n.txt 2>&1; echo "$n rc=$?" >> /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery/v/rc2.txt; }
: > /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery/v/rc2.txt
export FUZZ_SEED=90210
r fuzz heavy 1800 tests/test_hollow_controls_fuzz.py --kinds orrery
r safety heavy 1800 tests/test_hollow_safety.py --unit
r saves heavy 1800 tests/test_hollow_saves.py
r background heavy 1800 tests/test_hollow_background.py
r ground heavy 1800 tests/test_hollow_ground.py --days
