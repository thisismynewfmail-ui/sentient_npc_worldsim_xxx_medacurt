#!/bin/bash
# explorer C's great spaces (its own mixed web folder), beside the same shots without them; the shafts, the ramp; B's hall on the low level
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/halls-t
A="--cache $O/cache --native $F/runs/halls/t/gl --size medium"
G=$T/fp-halls/tools/hollow_halls_gallery.mjs
node $G --worktree $T/fp-halls $A --halls 'column,throat,light_shaft,lock_shaft,ramp,stair_d1d2_se' --out $O/great_before; echo "== rc $?"
node $G --worktree $T/fp-halls --web $F/out/halls-c/web $A --halls 'column,throat,light_shaft,lock_shaft,ramp,stair_d1d2_se' --compare $O/great_before --out $O/great_c; echo "== rc $?"
node $G --worktree $T/art-h2 $A --halls sanguine --views tour --quality low --out $O/cheap; echo "== rc $?"
