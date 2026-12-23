#!/bin/bash
# the whole test on the merged tree
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls; python3 -B tests/test_hollow_halls.py | grep -v "^ok   the judge, .*: \(head\|part\|body\|device\|reach\)"; echo "== test rc ${PIPESTATUS[0]}"
