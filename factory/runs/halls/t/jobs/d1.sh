#!/bin/bash
# the fixtures' hives, small and large, as the judge reads them; their racks' own way; B's halls against the racks of medium
set -u
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t; T=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/tools; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls
for s in small large; do
  PYTHONDONTWRITEBYTECODE=1 python3 -B $W/tests/test_hollow_halls.py --data $O/data/harvest_$s --size $s --doctrine harvest --seed 1234 --rot 0
  python3 -B $T/with_ways.py $O/data/harvest_$s /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_$s.json $O/data/ways_$s
done
node $T/ways_free.mjs $W/tests/hollow_halls_judge.mjs $W/web $O/data/ways_small $O/data/ways_large
node $W/tests/hollow_halls_judge.mjs --data $O/data/ways_medium --web /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h2/web --do keep --report --samples 3
