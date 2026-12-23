#!/bin/bash
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp13
D=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-v/save_probe
$H wp13-v heavy 1800 tests/test_hollow_holds.py
$H wp13-v heavy 300 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/verify/probe_save_looks2.py a $D
$H wp13-v heavy 300 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/verify/probe_save_looks2.py b $D
$H wp13-v heavy 2400 tests/test_hollow_creative.py
echo CHAIN_D_DONE
