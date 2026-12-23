#!/bin/bash
# after the light rule's repair and the racks: B's halls again (light, frame, slices, broken plans, the low level), then the whole test on this tree
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; F=/tmp/claude-0/s/700943689241/scratchpad/factory
cd $T/fp-halls
node tests/hollow_halls_judge.mjs --data $F/out/halls-t/data/ways_medium --web $T/art-h2/web --only-self --self-test --report --do none; echo "== self rc $?"
node tests/hollow_halls_judge.mjs --data $F/out/halls-t/data/small --web $T/art-h2/web --report --do frame,slices,light,junk | grep -v " draws .* tris .* vertices"; echo "== B rc ${PIPESTATUS[0]}"
node tests/hollow_halls_judge.mjs --data $F/out/halls-t/data/small --web $T/art-h2/web --report --low --do none | grep "vertices a deck\|busiest"; echo "== low rc ${PIPESTATUS[0]}"
python3 -B tests/test_hollow_halls.py | grep -v "^ok   the judge, .*: \(head\|part\|body\|device\|reach\)"; echo "== test rc ${PIPESTATUS[0]}"
