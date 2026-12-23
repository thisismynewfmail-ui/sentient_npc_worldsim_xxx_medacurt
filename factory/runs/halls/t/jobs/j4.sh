#!/bin/bash
# the test on this checkout (three plans), the words and the tools' path guards
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls
python3 -B tests/test_hollow_halls.py --plans small,medium,large; echo "== halls rc $?"
python3 -B tests/test_hollow_words.py | tail -4; echo "== words rc ${PIPESTATUS[0]}"
python3 -B tests/test_hollow_tools.py | tail -12; echo "== tools rc ${PIPESTATUS[0]}"
