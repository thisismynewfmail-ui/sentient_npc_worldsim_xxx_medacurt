#!/bin/bash
# the judge's own words after its rewrite: B's halls as they stand (high, then low), then A's light and air without halls
T=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; F=/tmp/claude-0/s/700943689241/scratchpad/factory
J="node --expose-gc $T/fp-halls/tests/hollow_halls_judge.mjs"
grep -q "expose-gc" $T/fp-halls/tests/hollow_halls_judge.mjs || true
echo "== B high"; $J --data $F/out/halls-t/data/medium --web $T/art-h2/web --report --do keep,slices,frame,free,junk,light; echo "== rc $?"
echo "== B low"; $J --data $F/out/halls-t/data/medium --web $T/art-h2/web --report --low --do keep,frame; echo "== rc $?"
echo "== A"; $J --data $F/out/halls-t/data/medium --web $T/art-h1/web --report --do frame,junk,light; echo "== rc $?"
