#!/bin/bash
# the hall sheet tool without a browser: my own tree, then explorer B's halls
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees
A="--size medium --cache /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/cache --native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl"
node $T/fp-halls/tools/hollow_halls_gallery.mjs --worktree $T/fp-halls $A --halls sanguine,column_d2 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/native1
echo "== rc $?"
node $T/fp-halls/tools/hollow_halls_gallery.mjs --worktree $T/art-h2 $A --halls sanguine --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/native_b
echo "== rc $?"
