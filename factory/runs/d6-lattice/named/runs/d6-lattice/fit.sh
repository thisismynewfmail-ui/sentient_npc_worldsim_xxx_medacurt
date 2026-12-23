#!/bin/bash
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lattice; D=$F/runs/devkit; cd $W
PYTHONDONTWRITEBYTECODE=1 python3 -B $D/demo/look/check_fit.py lattice --repo $W --slot ${1:-1} --modes ${2:-work} --heights ${3:-1.50,1.67,1.92} 2>&1 | cut -c1-260
