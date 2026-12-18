#!/bin/bash
# chain5b.sh <tag> <dir> <entry>... : run each entry ("[H=<hashseed>] script args") through hrun23 (heavy, lane 23) from
# <dir>; one summary line each to chain_<tag>.txt (the repair round's chains).
tag=$1; dir=$2; shift 2
out=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/chain_$tag.txt
: > $out
cd "$dir" || exit 2
for s in "$@"; do
  set -- $s
  hs=
  case "$1" in H=*) hs=${1#H=}; shift;; esac
  if [ -n "$hs" ]; then
    echo "# PYTHONHASHSEED=$hs $*" >> $out
    PYTHONHASHSEED=$hs /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/hrun23 wp02 browser 1800 "$@" >> $out 2>&1
  else
    /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/hrun23 wp02 browser 1800 "$@" >> $out 2>&1
  fi
done
echo DONE >> $out
