#!/bin/bash
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls
python3 -B tests/test_hollow_halls.py --data /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/data/small --size small
python3 -B tests/test_hollow_halls.py --data /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/data/large --size large
node tests/hollow_halls_judge.mjs --data /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/data/small,/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/data/large --web ../art-h2/web --report --do keep,slices,frame,free
