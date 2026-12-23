#!/bin/bash
# the large hive: every hall, natively, my own tree (the time for all of them); then why B's halls make new programs
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t
A="--cache $O/cache --native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl"
G=$T/fp-halls/tools/hollow_halls_gallery.mjs
node $G --worktree $T/art-h2 $A --size medium --halls sanguine --views corner --out $O/native_b2
echo "== rc $?"
node $G --worktree $T/fp-halls $A --size large --doctrine choir --seed 77 --halls all --out $O/large_all
echo "== rc $?"
