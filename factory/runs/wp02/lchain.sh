#!/bin/bash
# lchain.sh <tag> <dir> <suite args>... : light (unlocked) runs through the plan's hrun from <dir>; one line each to chain_<tag>.txt
tag=$1; dir=$2; shift 2
out=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/chain_$tag.txt
: > $out
cd "$dir" || exit 2
for s in "$@"; do
  set -- $s
  /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp02 light 600 "$@" >> $out 2>&1
done
echo DONE >> $out
