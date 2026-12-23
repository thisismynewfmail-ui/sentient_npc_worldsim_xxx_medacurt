#!/bin/bash
# t.sh <lane> <timeout> <script> [args]: hrun from the scratch tree (the worktree + wp31r's runner), then its log
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd $F/out/d6-lexicon/tree
o=$($F/plan/bin/hrun d6-lexicon "$@" | tail -1); echo "$o"; cut -c1-500 "${o##*log=}" | tail -${N:-60}
