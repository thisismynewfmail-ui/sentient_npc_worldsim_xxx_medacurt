#!/bin/bash
# sec.sh SECTION [seed]
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp23
exec python3 -B tests/test_hollow_castes2.py --only $1 ${2:-777}
