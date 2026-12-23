#!/bin/bash
# the test over B's web folder (all of it, two plans), then the judge over C's mixed folder (the great spaces), then the ways again
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls
F=/tmp/claude-0/s/700943689241/scratchpad/factory
python3 -B tests/test_hollow_halls.py --plans small,medium --web ../art-h2/web | grep -v "^ok   the judge"; echo "== rc $?"
node tests/hollow_halls_judge.mjs --data $F/out/halls-t/data/medium --web $F/out/halls-c/web --report --do keep,slices,frame,free,junk; echo "== rc $?"
