#!/bin/bash
# batch.sh <suite[:arg,arg]> ... : one after another, output to out/wp30/b_<suite>.txt
export PYTHONDONTWRITEBYTECODE=1
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp30
rc=0
for t in "$@"; do
  n=${t%%:*}; a=""; [ "$n" != "$t" ] && a=$(echo "${t#*:}" | tr ',' ' ')
  t0=$(date +%s); timeout 1700 python3 -B tests/$n.py $a > $O/b_$n.txt 2>&1; r=$?
  [ $r -ne 0 ] && rc=1
  echo "=== $n $a rc=$r $(( $(date +%s)-t0 ))s ok=$(grep -c '^ok' $O/b_$n.txt)"
  grep -n "FAIL\|Traceback\|Error:" $O/b_$n.txt | head -12 | cut -c1-600
done
exit $rc
