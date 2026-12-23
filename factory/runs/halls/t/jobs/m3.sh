#!/bin/bash
# B's and C's halls together, over the three hives with ways1's rails in them (all of the judge on medium, the kept places on the others, the low level)
J=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls/tests/hollow_halls_judge.mjs; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t; /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/tools/mix.sh $O/mix
node $J --data $O/data/ways_medium --web $O/mix --report --samples 2 --do keep,slices,frame,free,junk,light | grep -v " draws .* tris .* vertices" | cut -c1-420; echo "== medium rc ${PIPESTATUS[0]}"
node $J --data $O/data/ways_small,$O/data/ways_large --web $O/mix --report --samples 2 --do keep | grep -v " draws .* tris .* vertices" | cut -c1-420; echo "== small, large rc ${PIPESTATUS[0]}"
node $J --data $O/data/ways_medium --web $O/mix --report --low --do keep | grep -v " draws .* tris .* vertices" | cut -c1-420; echo "== low rc ${PIPESTATUS[0]}"
