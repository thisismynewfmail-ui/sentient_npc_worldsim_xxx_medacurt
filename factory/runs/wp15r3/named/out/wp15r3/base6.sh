until grep -q "AFTER5 DONE" /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/ab5.txt; do sleep 3; done
cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/base; for r in 1 2; do /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp15r3 heavy 3000 tests/test_hollow.py; done
echo BASE6 DONE
