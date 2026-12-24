#!/bin/bash
# many.sh <parallel> <mode> <timeout> <suite args...> ...   each argument one suite (quoted, with its options)
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun; P=$1; M=$2; T=$3; shift 3
printf '%s\n' "$@" | xargs -P "$P" -I{} bash -c "$H kitc $M $T {}"
