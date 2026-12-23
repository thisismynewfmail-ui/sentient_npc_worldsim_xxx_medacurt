#!/bin/bash
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
HEAD_WT=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp13
BASE_WT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/verify/base76
D=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-v/save_probe
(cd $HEAD_WT && PYTHONHASHSEED=0 $H wp13-v heavy 1800 tests/test_hollow_holds.py)
(cd $BASE_WT && PYTHONHASHSEED=0 $H wp13-vbase heavy 1800 tests/test_hollow_holds.py)
(cd $HEAD_WT && $H wp13-v heavy 300 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/verify/probe_save_looks2.py a $D)
(cd $HEAD_WT && $H wp13-v heavy 300 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/verify/probe_save_looks2.py b $D)
(cd $HEAD_WT && PYTHONHASHSEED=1 $H wp13-v heavy 1800 tests/test_hollow_holds.py)
(cd $BASE_WT && PYTHONHASHSEED=1 $H wp13-vbase heavy 1800 tests/test_hollow_holds.py)
(cd $HEAD_WT && $H wp13-v heavy 2400 tests/test_hollow_creative.py)
echo CHAIN_G_DONE
