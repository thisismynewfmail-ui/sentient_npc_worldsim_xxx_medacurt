#!/bin/bash
# the test's data and the judge judged, on the small plan and the medium one; then explorer B's halls held against them
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls
python3 -B tests/test_hollow_halls.py --plans small,medium
echo "== rc $?"
python3 -B tests/test_hollow_halls.py --data /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/data/medium --size medium
node tests/hollow_halls_judge.mjs --data /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/data/medium --web ../art-h2/web --report --do keep,slices,frame,free
echo "== rc $?"
