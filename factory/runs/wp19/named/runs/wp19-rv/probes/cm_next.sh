#!/bin/bash
# the joined test on factory-next as it is and with the patches, then the crowd's, the manager's, the tethers' and the factory suite there
W=/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp19-rv; bad=0
for d in fn2_plain fn2_fixed; do
  cd $W/$d; PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_crowd_manager.py > $W/next_$d.txt 2>&1; echo "$d rc=$? ok=$(grep -c '^ok ' $W/next_$d.txt) fail=$(grep -c '^FAIL' $W/next_$d.txt)"
done
cd $W/fn2_fixed; for t in test_hollow_standins test_hollow_devices test_hollow_ufo_client test_hollow_factory_client; do
  o=$(PYTHONDONTWRITEBYTECODE=1 python3 -B tests/$t.py 2>&1); r=$?; [ $r -ne 0 ] && bad=1
  echo "fn2_fixed $t rc=$r ok=$(grep -c '^ok ' <<<"$o") fail=$(grep -c '^FAIL' <<<"$o")"; grep '^FAIL' <<<"$o" | cut -c1-400
done
exit $bad
