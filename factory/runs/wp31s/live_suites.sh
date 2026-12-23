#!/bin/bash
# my own suites on the export with the builders' real rows (42 kinds live)
S=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp31s; export PYTHONDONTWRITEBYTECODE=1
cd $S/snap/live
for w in "test_hollow_devices.py" "test_hollow_words.py" "test_hollow_factory_client.py" "test_hive_gen2.py --quick"; do
  n=$(echo $w | tr ' ' '_'); python3 -B tests/$w > $S/live_$n.log 2>&1; echo "== $w on live: rc=$?"; grep "^FAIL\|Traceback" $S/live_$n.log | cut -c1-500 | head -12
done
# the two patches as they are handed over, on stubs (b) and on the real rows (live)
for t in b live; do
  cd $S/snap/$t
  python3 -B $S/../../runs/wp31s/some_sections.py test_hollow_safety sec_verbs sec_acts > $S/last_safety_$t.log 2>&1; echo "== safety sec_verbs, sec_acts on $t: rc=$?"; grep "^FAIL\|Traceback\|Error" $S/last_safety_$t.log | cut -c1-400 | head
  python3 -B $S/../../runs/wp31s/u_units.py u4_broken u5_regrow u6_plan u7_queue > $S/last_growth_$t.log 2>&1; echo "== growth U4-U7 on $t: rc=$?"; grep "^FAIL\|Traceback\|failure(s)" $S/last_growth_$t.log | cut -c1-400 | head
done
