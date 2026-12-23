H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
lane=$1; shift
for t in "$@"; do $H wp28 $lane 2400 tests/test_hollow_$t.py; done
