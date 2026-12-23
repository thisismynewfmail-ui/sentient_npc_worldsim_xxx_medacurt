#!/bin/bash
# A's surfaces and light through the sheet tool: do its shots wait for the mood? day, then dead
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/halls-t
A="--cache $O/cache --native $F/runs/halls/t/gl --size medium"
G=$T/fp-halls/tools/hollow_halls_gallery.mjs
node $G --worktree $T/art-h1 $A --halls 'sanguine,recovery,mill_hall,column_d2' --views tour --out $O/a_day; echo "== rc $?"
node $G --worktree $T/art-h1 $A --halls 'sanguine' --views tour --mood dead --out $O/a_dead; echo "== rc $?"
