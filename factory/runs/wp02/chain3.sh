#!/bin/bash
# chain3.sh <tag> <dir> <suite args>... : run each suite (quoted "script args") through hrun23 from <dir>; one line each to chain_<tag>.txt
tag=$1; dir=$2; shift 2
out=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/chain_$tag.txt
: > $out
cd "$dir" || exit 2
for s in "$@"; do
  set -- $s
  /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/hrun23 wp02 heavy 1500 "$@" >> $out 2>&1
done
echo DONE >> $out
