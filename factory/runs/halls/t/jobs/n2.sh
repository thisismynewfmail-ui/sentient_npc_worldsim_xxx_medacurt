#!/bin/bash
# explorer B's hall again (whose programs are new?), then the low mood, the dead mood and the cheap level of my own tree, one shot each
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t
A="--size medium --cache $O/cache --native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl"
G=$T/fp-halls/tools/hollow_halls_gallery.mjs
node $G --worktree $T/art-h2 $A --halls sanguine --compare $O/native1 --out $O/native_b
echo "== rc $?"
node $G --worktree $T/fp-halls $A --halls sanguine --views tour --mood low --out $O/low
echo "== rc $?"
node $G --worktree $T/fp-halls $A --halls sanguine --views tour --mood dead --out $O/dead
echo "== rc $?"
node $G --worktree $T/art-h2 $A --halls sanguine --views tour --quality low --out $O/cheap
echo "== rc $?"
