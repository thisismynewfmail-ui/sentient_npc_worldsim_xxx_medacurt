#!/bin/bash
# $1 = trunk | base
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
if [ "$1" = trunk ]; then cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13; else cd $P/base; fi
$H wp13-rv light 2400 $P/attack/fz_records.py $P/attack/fz_$1.json > $P/chain_fz_$1.out 2>&1
echo done >> $P/chain_fz_$1.out
