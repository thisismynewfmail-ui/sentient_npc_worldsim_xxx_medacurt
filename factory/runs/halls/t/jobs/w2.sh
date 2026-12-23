#!/bin/bash
# the ring along its curve: C's ring of the moment with the stand-in racks, the turned small hive without them
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls/tools/hollow_halls_gallery.mjs; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t
rm -rf $O/ways_web_c; cp -r /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/web $O/ways_web_c && cp /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/ways_standin.js $O/ways_web_c/js/hollow/ways.js
node $T --web $O/ways_web_c --cache $O/cache --size medium --native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl --halls throat --views corner --ways $O/fixture_try --out $O/ways_ring 2>&1 | cut -c1-700; echo "== rc ${PIPESTATUS[0]}"
node $T --web $O/ways_web_c --cache $O/cache --size small --doctrine labor --seed 4242 --rot 1 --native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl --halls deck2_corner_throat_d2 --ways --out $O/ways_none 2>&1 | cut -c1-700; echo "== rc ${PIPESTATUS[0]}"
