#!/bin/bash
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13 && $H wp13-rv light 1200 $P/attack/fz_partial.py $P/attack/pf_trunk.json
cd $P/base && $H wp13-rv light 1200 $P/attack/fz_partial.py $P/attack/pf_base.json
echo done
