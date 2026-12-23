#!/bin/bash
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic; H=$R/../../plan/bin/hrun; cd $1; shift
while read -r l; do [ -z "$l" ] && continue; set -- $l; k=$1; shift; $H d1-galvanic $k 900 "$@" | tail -1; done
echo BATCH DONE
