#!/bin/bash
# ab_time.sh <base tree> <my tree> <suite.py> <rounds> <grep pattern>: the suite in both trees by turns; its rc, the lines that match, its CPU seconds
b=$1; m=$2; s=$3; n=$4; p=$5
export PYTHONDONTWRITEBYTECODE=1
for i in $(seq 1 $n); do for t in "$b" "$m"; do
  l=$(mktemp); cd "$t"; c=$( { /usr/bin/env bash -c "TIMEFORMAT='%U+%S cpu, %R wall'; time python3 -B tests/$s > $l 2>&1; exit \${PIPESTATUS[0]}" ; echo "rc=$?" >&2; } 2>&1 | tr '\n' ' ')
  echo "== round $i $(basename $t): $c $(grep -E "^FAIL|$p" "$l" | cut -c1-160 | tr '\n' ';')"; rm -f "$l"
done; done
