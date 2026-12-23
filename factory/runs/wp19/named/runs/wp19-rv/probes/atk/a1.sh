#!/bin/bash
set -e
python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/atk/a1_people.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19 /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp19-rv/people.json
STUB=1 python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/atk/run.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/atk/a1_looks.mjs /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp19-rv/people.json
