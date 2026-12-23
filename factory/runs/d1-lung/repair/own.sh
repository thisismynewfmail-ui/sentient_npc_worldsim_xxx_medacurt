#!/bin/bash
# the kind's own checks alone; prints what failed (and what matches $1)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-lung
$F/plan/bin/hrun d1-lung light 400 tests/test_hollow_kind.py --kind lung --only OWN 2>&1 | tail -1 | cut -c1-60; L=$(ls -t $F/runs/d1-lung/logs/*test_hollow_kind.log | head -1); grep "^FAIL\|Error\|${1:-ZZZ}" $L | cut -c1-900
