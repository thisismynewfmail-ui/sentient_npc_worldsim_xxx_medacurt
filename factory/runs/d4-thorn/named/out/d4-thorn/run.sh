#!/bin/bash
# run.sh <timeout> <script> args: scratch tree, light lane, output of the log's tail
F=/tmp/claude-0/s/700943689241/scratchpad/factory; $F/out/d4-thorn/sync.sh; cd $F/out/d4-thorn/try
r=$($F/plan/bin/hrun d4-thorn light "$@" 2>&1 | tail -1); echo "$r"; tail -${N:-60} "${r##*log=}" | cut -c1-${C:-700}
