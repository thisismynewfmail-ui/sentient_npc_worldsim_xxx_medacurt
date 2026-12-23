#!/bin/bash
# the ways between the halls, and the corners that stood in a tank
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t
A="--cache $O/cache --native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl --size medium"
G=$T/fp-halls/tools/hollow_halls_gallery.mjs
node $G --worktree $T/fp-halls $A --halls 'stair_d*,ramp,spoke_d2_e,light_shaft,lock_shaft,coil_link' --out $O/ways; echo "== rc $?"
node $G --worktree $T/fp-halls $A --halls recovery,galley_hall,well_hall,warm_gallery,sanguine --views corner --out $O/corners; echo "== rc $?"
