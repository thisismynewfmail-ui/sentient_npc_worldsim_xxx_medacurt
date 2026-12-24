o=$1; shift; : > $o
for s in "$@"; do /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp28 heavy 1500 tests/test_hollow_floor2.py --kind all --seed $s >> $o 2>&1; done; echo DONE >> $o
