#!/bin/bash
# t.sh [sections]: the suite's sections, only what is red (short)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp26; export PYTHONDONTWRITEBYTECODE=1
python3 -B tests/test_hollow_chores.py ${1:+--only $1} 2>&1 | grep -v '^ok' | cut -c1-${2:-900}
