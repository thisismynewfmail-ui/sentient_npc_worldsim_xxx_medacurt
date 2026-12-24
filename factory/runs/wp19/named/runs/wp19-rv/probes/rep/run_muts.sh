#!/bin/bash
# the repairer's fail-before proofs, on the trunk
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19
export TMPDIR=/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp19-rv PYTHONDONTWRITEBYTECODE=1
for i in 1 2 3 4 5 6 7 8 9; do echo "=== step $i"; python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/rep/mutate_r.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp19 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes/rep/muts_step$i.py; done
