#!/bin/bash
# the racks' switch: a hall and the ring with the stand-in, then without a fixture, then without ways.js
T=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/next/tools/hollow_halls_gallery.mjs; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls
node $T --worktree $W --web $O/ways_web --cache $O/cache --size medium --native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl --halls recovery,throat_d2,throat_d3 --ways $O/fixture_try --out $O/ways_try 2>&1 | cut -c1-700; echo "== rc ${PIPESTATUS[0]}"
