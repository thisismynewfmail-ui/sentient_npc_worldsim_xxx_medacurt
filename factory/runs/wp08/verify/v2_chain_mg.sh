#!/bin/bash
# verifier round 2: fp/wp08 merged after MG1 (scratch clone r2/mg = factory 5444a31 + factory-gen 69ec8d4 + fp/wp08 6e198b6)
cd /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp08-v/r2/mg || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp08/verify/v2_chain_mg.txt
: > $OUT
for t in tests/test_hollow_registry.py tests/test_hollow_words.py tests/test_hollow_lines.py tests/test_hive_v1_pin.py; do
  $H wp08-v light 600 $t >> $OUT 2>&1
done
for t in tests/test_hollow.py tests/test_hollow_town_watch.py tests/test_hollow_captive_mind.py tests/test_hollow_work_devices.py; do
  $H wp08-v heavy 2400 $t >> $OUT 2>&1
done
echo CHAIN-DONE >> $OUT
