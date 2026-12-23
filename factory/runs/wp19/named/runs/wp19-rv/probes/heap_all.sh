#!/bin/bash
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19
export TMPDIR=/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp19-rv PYTHONDONTWRITEBYTECODE=1
R="python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/v1/runprobe.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19"
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19/web/lib/three.module.min.js
for m in mixed mixed dynamo loom echo; do echo "=== p3 heap $m"; $R /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/v1/p3_heap.mjs $m $T; done
