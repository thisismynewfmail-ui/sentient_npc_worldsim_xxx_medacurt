#!/bin/bash
# the patched suites (hollowstand_live.patch, safety_live.patch) on the export with stubs (b) and on the one with the
# builders' real rows (live)
S=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp31s; export PYTHONDONTWRITEBYTECODE=1
for t in b live; do
  for w in "test_hollow_safety.py --unit" "test_hollow_growth.py --unit"; do
    ( cd $S/snap/$t && python3 -B tests/$w > $S/patched_one.log 2>&1; echo "== $w on $t: rc=$?"; grep "^FAIL" $S/patched_one.log | cut -c1-400 )
  done
done
