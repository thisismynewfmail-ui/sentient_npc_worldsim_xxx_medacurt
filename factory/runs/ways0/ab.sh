#!/bin/bash
# ab.sh <base tree> <my tree> <suite.py> <rounds> [args]: the same suite in both trees, by turns, in one lane
b=$1; m=$2; s=$3; n=$4; shift 4
export PYTHONDONTWRITEBYTECODE=1
for i in $(seq 1 $n); do for t in "$b" "$m"; do
  l=$(mktemp); (cd "$t" && python3 -B tests/$s "$@" > "$l" 2>&1); rc=$?
  echo "== round $i $(basename $t) rc=$rc"; grep "FAIL\|built in small steps\|8 stations is joined" "$l" | cut -c1-330; rm -f "$l"
done; done
