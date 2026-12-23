#!/bin/bash
# the verifier's shared suites on one tree; $1 = tag
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-throatway-v
for s in registry lines words chores safety panel_kind factory_client captive_mind minds2 devices framework2 panel holds saves logistics route economy cantor2 controls_fuzz; do
  $H d1-throatway-v light 900 tests/test_hollow_$s.py > $O/$1_$s.out 2>&1
  echo "$1 $s rc=$?" >> $O/$1_summary.txt
done
