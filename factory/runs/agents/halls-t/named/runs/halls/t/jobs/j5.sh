#!/bin/bash
# the whole test over B's halls as they stand (one plan), so that every branch of it has run with a halls.js
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls
python3 -B tests/test_hollow_halls.py --plans small --web ../art-h2/web | grep -v "^ok   the judge"; echo "== rc ${PIPESTATUS[0]}"
