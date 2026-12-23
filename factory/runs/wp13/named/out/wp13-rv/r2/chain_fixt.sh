#!/bin/bash
# the proposed tests on the proposed repair: 10 seeds x 10 hash seeds, then the registry suite
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2; cd $P/fixtry; export PYTHONDONTWRITEBYTECODE=1
for i in 1 2 3 4 5 6 7 8 9 10; do PYTHONHASHSEED=$((i * 17)) python3 -B tests/test_hollow_framework2.py $((20261300 + i * 13)) 2>&1 | grep "^FAIL\|failure" | cut -c1-200; done
echo "registry"; python3 -B tests/test_hollow_registry.py 2>&1 | grep "^FAIL\|failure\|checks" | cut -c1-200
echo "@@ END"
