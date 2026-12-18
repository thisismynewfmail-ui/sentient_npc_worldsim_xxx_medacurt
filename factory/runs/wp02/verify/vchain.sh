#!/bin/bash
# vchain.sh <tag> <tree> <suite args>... : run each suite (quoted "script args") through hrun23v (heavy, lane 23) from <tree>; one line each to vchain_<tag>.txt
tag=$1; tree=$2; shift 2
V=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/verify
out=$V/vchain_$tag.txt
: > $out
cd "$tree" || exit 2
for s in "$@"; do
  set -- $s
  $V/hrun23v wp02-v heavy 1800 "$@" >> $out 2>&1
done
echo DONE >> $out
