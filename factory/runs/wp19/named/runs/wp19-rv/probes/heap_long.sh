#!/bin/bash
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19
export TMPDIR=/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp19-rv PYTHONDONTWRITEBYTECODE=1
R="python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/v1/runprobe.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19"
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19/web/lib/three.module.min.js
$R /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/heap_long.mjs mixed $T 24000 prof
$R /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/heap_long.mjs mixed $T 24000
