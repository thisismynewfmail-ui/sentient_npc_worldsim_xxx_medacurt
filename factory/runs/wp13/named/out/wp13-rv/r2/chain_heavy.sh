#!/bin/bash
# my heavy acceptance chain: one at a time (wp13-rv), from the re-verification worktree
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13 || exit 1
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2/chain_heavy.out
: > $O
for t in tests/test_hollow_saves.py tests/test_hollow_body_devices.py tests/test_hollow_work_devices.py tests/test_hollow_safety.py tests/test_hollow_holds.py tests/test_hollow.py tests/test_hollow_aliens.py; do
  echo "$(date -Is) start $t" >> $O
  $H wp13-rv heavy 2400 $t >> $O 2>&1
done
echo "$(date -Is) CHAIN DONE" >> $O
