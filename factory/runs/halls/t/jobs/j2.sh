#!/bin/bash
# the halls' test: my own tree (no halls.js: the data, the judge, the tools), then over explorer B's web folder (everything)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls
python3 -B tests/test_hollow_halls.py; echo "== rc $?"
python3 -B tests/test_hollow_halls.py --plans small,medium --web ../art-h2/web; echo "== rc $?"
python3 -B tests/test_hollow_words.py | tail -5
