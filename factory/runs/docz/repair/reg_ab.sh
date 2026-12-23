#!/bin/bash
# the registry suite's processor time, base (factory) and branch in turn, three times
for i in 1 2 3; do for d in /tmp/claude-0/s/700943689241/scratchpad/factory/out/docz/base /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-docz; do cd $d; echo "== $d"; ( TIMEFORMAT='%R wall %U user %S sys'; time python3 -B tests/test_hollow_registry.py ) 2>&1 | grep -E "^FAIL|run in|runs in|wall"; done; done
