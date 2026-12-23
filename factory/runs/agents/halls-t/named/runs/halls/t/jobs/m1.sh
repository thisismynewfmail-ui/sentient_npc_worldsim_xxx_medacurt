#!/bin/bash
# the judge's data over the new base (every kind stamped): the test's three hives, and the fixtures' three with ways1's rails in their plans
set -u
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/data90; T=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/tools; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls; mkdir -p $O
mk() { python3 -B $W/tests/test_hollow_halls.py --data $O/$1 --size $2 --doctrine $3 --seed $4 --rot $5; }
mk medium medium harvest 1234 0; mk small small labor 4242 1; mk large large choir 77 2; mk harvest_small small harvest 1234 0; mk harvest_large large harvest 1234 0
python3 -B $T/with_ways.py $O/medium /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_medium.json $O/ways_medium
python3 -B $T/with_ways.py $O/harvest_small /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_small.json $O/ways_small
python3 -B $T/with_ways.py $O/harvest_large /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_large.json $O/ways_large
node $W/tests/hollow_halls_judge.mjs --data $O/small,$O/medium,$O/large,$O/ways_medium,$O/ways_small,$O/ways_large --web $W/web --only-self --self-test --report --do none; echo "== self rc $?"
node $T/ways_free.mjs $W/tests/hollow_halls_judge.mjs $W/web $O/ways_small $O/ways_medium $O/ways_large; echo "== rails rc $?"
