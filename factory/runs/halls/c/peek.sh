#!/bin/bash
# peek.sh <shots> <halls> [more peek.mjs args]: a quick look (2-4 s of one core), on a fresh mix; pictures in out/halls-c/peek (OUTD=)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/halls-c/web_peek; s=$1; h=$2; shift 2
OUT=$O $F/runs/halls/c/mix.sh; mkdir -p $F/tmp/halls-c; TMPDIR=$F/tmp/halls-c nice -n 15 timeout 110 node --max-old-space-size=1200 $F/runs/halls/c/peek.mjs --web $O --out ${OUTD:-$F/out/halls-c/peek} --shots "$s" --halls "$h" "$@" 2>&1 | cut -c1-${CUT:-400} | tail -${TAIL:-14}
