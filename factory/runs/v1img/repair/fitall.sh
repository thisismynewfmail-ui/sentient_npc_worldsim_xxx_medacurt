#!/bin/bash
# the static body as drawn against every measured map of where she can be: fitall.sh <n> [margin]
export PYTHONDONTWRITEBYTECODE=1
python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/repair/static_front.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-v1img /tmp/claude-0/s/700943689241/scratchpad/factory/out/v1img/repair/front_$1.json || exit 1
python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/repair/fit.py /tmp/claude-0/s/700943689241/scratchpad/factory/out/v1img/repair/front_$1.json ${2:-0.01} $(ls /tmp/claude-0/s/700943689241/scratchpad/factory/out/v1img/repair/{env_look,brim_*,hats_*,hair_*,wardb_*,cloaks_*,modes_*,mhair_*,mhats_*}.json 2>/dev/null)
