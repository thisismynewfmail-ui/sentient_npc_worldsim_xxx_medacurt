#!/bin/bash
# the lock and argument checks on the tree, and the argument check on the tree without the repair (it must fail there)
export PYTHONDONTWRITEBYTECODE=1
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits
cd $O/snap/aqw && python3 -B tests/test_hollow_ground.py locks chosen usable; rc=$?
echo "---- without the repair (must fail once)"; cd $O/snap/aqw_mut && python3 -B tests/test_hollow_ground.py chosen | sed 's/^FAIL/MUTATION FAILS AS IT SHOULD/'
exit $rc
