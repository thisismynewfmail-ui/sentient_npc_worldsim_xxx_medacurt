#!/bin/bash
# the crowd's, the manager's, the tethers' and the joined suite, one after the other, from the current directory (a scratch copy)
bad=0
for t in test_hollow_standins test_hollow_devices test_hollow_ufo_client test_hollow_factory_client; do
  o=$(PYTHONDONTWRITEBYTECODE=1 python3 -B tests/$t.py 2>&1); r=$?; [ $r -ne 0 ] && bad=1
  echo "$t rc=$r ok=$(grep -c '^ok ' <<<"$o") fail=$(grep -c '^FAIL' <<<"$o")"; grep '^FAIL' <<<"$o" | cut -c1-400
done
exit $bad
