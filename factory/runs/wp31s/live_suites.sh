#!/bin/bash
# my own suites on the export with the builders' real rows (42 kinds live)
S=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp31s; export PYTHONDONTWRITEBYTECODE=1
cd $S/snap/live
for w in "test_hollow_devices.py" "test_hollow_words.py" "test_hollow_factory_client.py" "test_hive_gen2.py --quick"; do
  n=$(echo $w | tr ' ' '_'); python3 -B tests/$w > $S/live_$n.log 2>&1; echo "== $w on live: rc=$?"; grep "^FAIL\|Traceback" $S/live_$n.log | cut -c1-500 | head -12
done
