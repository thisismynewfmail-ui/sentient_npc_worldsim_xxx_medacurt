#!/bin/bash
# a compare sheet after its guard was added
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/halls-t
node $T/fp-halls/tools/hollow_halls_gallery.mjs --worktree $T/art-h2 --cache $O/cache --size medium --native $F/runs/halls/t/gl --halls recovery,sanguine --views tour --compare $O/b2 --out $O/check_compare; echo "== rc $?"
