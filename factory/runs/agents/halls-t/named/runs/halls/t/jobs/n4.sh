#!/bin/bash
# the hub's warm-up as it is, and with the scene's lights given to it (a scratch copy of web/js with that one line changed): the programs, and the first picture
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t
A="--cache $O/cache --native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl --size medium --halls sanguine --views tour"
G=$T/fp-halls/tools/hollow_halls_gallery.mjs
export MESA_SHADER_CACHE_DISABLE=true
node $G --worktree $T/fp-halls $A --out $O/warm_as_is; echo "== rc $?"
node $G --worktree $T/fp-halls --web $O/webfix $A --out $O/warm_fixed; echo "== rc $?"
unset MESA_SHADER_CACHE_DISABLE
node $G --worktree $T/art-h2 $A --out $O/native_b3; echo "== rc $?"
