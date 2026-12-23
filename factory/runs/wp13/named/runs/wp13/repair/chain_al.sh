#!/bin/bash
# test_hollow_aliens at fixed hash seeds: fp/wp13 head, the factory tip, and the branch base 76526d4 (the WP-23 residual)
HR=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/repair/chain_al.out
: > $OUT
for hs in 1 2; do
  for tree in /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp13 /tmp/claude-0/s/700943689241/scratchpad/wp13r_fac /tmp/claude-0/s/700943689241/scratchpad/wp13r_b76; do
    cd $tree || continue
    echo "hash $hs tree $(basename $tree) $(git rev-parse --short HEAD)" >> $OUT
    PYTHONHASHSEED=$hs $HR wp13-al heavy 2400 tests/test_hollow_aliens.py >> $OUT 2>&1
    L=$(ls -t /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13-al/logs/*test_hollow_aliens.log | head -1)
    grep "^FAIL" $L | sed 's/^/    /' >> $OUT
  done
done
echo DONE >> $OUT
