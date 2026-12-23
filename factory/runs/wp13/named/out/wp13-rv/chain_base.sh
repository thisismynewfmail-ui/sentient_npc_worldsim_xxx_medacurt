#!/bin/bash
# after the trunk chain: the junk-load probe at the base 76526d4 (one heavy at a time)
S=/tmp/claude-0/s/700943689241/scratchpad
OUT=$S/factory/out/wp13-rv/chain_heavy.out
while pgrep -f "wp13-rv/chain_heavy.sh" >/dev/null; do sleep 5; done
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13-base || exit 2
while true; do
  flock -n $S/heavy01.lock true 2>/dev/null && break
  flock -n $S/heavy23.lock true 2>/dev/null && break
  sleep 3
done
$S/factory/plan/bin/hrun wp13-rv heavy 1200 $S/factory/out/wp13-rv/probes/pb_junk_load_base.py control body consoles >> $OUT 2>&1
echo "base done $(date -Is)" >> $OUT
