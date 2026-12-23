#!/bin/bash
# many.sh "tests/a.py --unit" "tests/b.py" ...: the suites one after another in this directory, each with its rc and time
rc=0
for s in "$@"; do
  echo "######## $s"; t0=$(date +%s)
  if [[ "$s" == node\ * || "$s" == bash\ * ]]; then eval "$s"; else eval "python3 -B $s"; fi; r=$?
  echo "######## rc=$r $(( $(date +%s) - t0 ))s  $s"; [ $r -ne 0 ] && rc=1
done
exit $rc
