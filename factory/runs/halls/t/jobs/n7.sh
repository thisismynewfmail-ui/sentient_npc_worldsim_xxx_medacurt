#!/bin/bash
# the ramp looked up and down along itself; then B's halls as they stand, both decks' busiest rooms
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/halls-t
A="--cache $O/cache --native $F/runs/halls/t/gl --size medium"
G=$T/fp-halls/tools/hollow_halls_gallery.mjs
node $G --worktree $T/fp-halls $A --halls 'ramp,masks_stair' --out $O/ramp; echo "== rc $?"
node $G --worktree $T/art-h2 $A --halls 'sanguine,coil_hall,loom_hall,recovery,well_hall,night_ward,hub,keepers_hall' --views tour --out $O/b2; echo "== rc $?"
