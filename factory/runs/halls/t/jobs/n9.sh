#!/bin/bash
# the sheet tool after its lines were broken up: natively with a compare and a room above ground, then one hall in Chromium
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/halls-t
A="--cache $O/cache --size medium"
G=$T/fp-halls/tools/hollow_halls_gallery.mjs
node $G --worktree $T/art-h2 $A --native $F/runs/halls/t/gl --halls 'masks_stair,recovery' --compare $O/b2 --out $O/check_native; echo "== rc $?"
node $G --worktree $T/art-h2 $A --halls recovery --views tour --out $O/check_browser; echo "== rc $?"
