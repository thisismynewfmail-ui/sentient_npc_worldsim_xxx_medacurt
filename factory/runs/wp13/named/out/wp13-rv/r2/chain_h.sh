#!/bin/bash
# the real-save probes, one at a time in the heavy lanes
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13 || exit 2
$H wp13-rv heavy 1800 $P/probes/pa_roundtrip.py
$H wp13-rv heavy 1200 $P/probes/pb_junk_load.py control body consoles
( cd $P/base && $H wp13-rv heavy 1200 $P/probes/pb_junk_load_base.py control body consoles )
( cd $P/ho && $H wp13-rv heavy 1200 tests/test_hollow_saves.py )
echo doneh
