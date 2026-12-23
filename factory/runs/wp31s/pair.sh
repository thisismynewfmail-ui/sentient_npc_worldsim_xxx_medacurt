#!/bin/bash
# the same suites on the plain export (a) and on the one with the stand-in's repair (b): each one's failures, side by side
#   pair.sh <out dir> "<suite> [args]" ...
S=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp31s/snap
O=$1; shift; mkdir -p "$O"
export PYTHONDONTWRITEBYTECODE=1
for what in "$@"; do
  name=$(echo "$what" | tr ' /' '__')
  for t in a b; do
    ( cd "$S/$t" && timeout 1500 python3 -B tests/$what > "$O/$name.$t.log" 2>&1; echo "rc=$?" >> "$O/$name.$t.log" )
    echo "== $what on $t: $(tail -1 "$O/$name.$t.log"), $(grep -c '^FAIL' "$O/$name.$t.log") FAIL"
    grep '^FAIL' "$O/$name.$t.log" | cut -c1-260
  done
done
