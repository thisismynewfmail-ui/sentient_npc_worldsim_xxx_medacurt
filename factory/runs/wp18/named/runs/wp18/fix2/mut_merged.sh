#!/bin/bash
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp18/fix2; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2
python3 -B $R/mutate.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2 $O/$1 "${@:2}"
