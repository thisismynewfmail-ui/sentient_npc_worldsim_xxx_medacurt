#!/bin/bash
# the real-save junk loads, one after another in ONE heavy lane: the trunk, v1's code, the proposed repair; then the save suites
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13
export PYTHONDONTWRITEBYTECODE=1
echo "@@ TRUNK"; cd $W && python3 -B $P/probes/pb_junk_load.py control body consoles
echo "@@ BASE 76526d4"; cd $P/base && python3 -B $P/probes/pb_junk_load_base.py control body consoles
echo "@@ PROPOSED REPAIR"; cd $P/fixtry && python3 -B $P/probes/pb_junk_load.py control body consoles
echo "@@ PROPOSED REPAIR test_hollow_saves"; cd $P/fixtry && python3 -B tests/test_hollow_saves.py; echo "@@ rc $?"
echo "@@ HAND-OFF COPY test_hollow_saves"; cd $P/ho && python3 -B tests/test_hollow_saves.py; echo "@@ rc $?"
echo "@@ END"
