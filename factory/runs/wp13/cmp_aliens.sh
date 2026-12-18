#!/bin/bash
# compare test_hollow_aliens on fp/wp13 and on factory 76526d4 at fixed hash seeds
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
out=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/chain_aliens_cmp.txt
for hs in "$@"; do
  cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13/base76 && echo "base76 hash=$hs: $($H wp13 heavy 2400 env PYTHONHASHSEED=$hs python3 -B tests/test_hollow_aliens.py 2>&1 | tail -1)" >> $out
  cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp13 && echo "wp13 hash=$hs ($(git rev-parse --short HEAD)): $($H wp13 heavy 2400 env PYTHONHASHSEED=$hs python3 -B tests/test_hollow_aliens.py 2>&1 | tail -1)" >> $out
done
echo "done $(date -u +%H:%M:%S)" >> $out
