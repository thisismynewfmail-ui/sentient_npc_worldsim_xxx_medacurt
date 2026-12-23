#!/bin/bash
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd $F/out/d4-thorn/try
r=$($F/plan/bin/hrun d4-thorn "$@" 2>&1 | tail -1); echo "$r"; grep -E "FAIL|Error|thorn:|not in the game" "${r##*log=}" | cut -c1-300 | head -${N:-14}
