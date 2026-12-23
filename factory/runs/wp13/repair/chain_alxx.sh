#!/bin/bash
# isolation: test_hollow_aliens at PYTHONHASHSEED=2 on factory 683a3f2 + fp/wp13 at 1f1b076 (the branch before this repair)
HR=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/repair/chain_alx_pre.out
: > $OUT
cd /tmp/claude-0/s/700943689241/scratchpad/wp13r_mx || exit 2
for k in 1 2; do
  echo "hash 2 merged-pre-repair sample $k" >> $OUT
  PYTHONHASHSEED=2 $HR wp13-alx-pre heavy 2400 tests/test_hollow_aliens.py >> $OUT 2>&1
  L=$(ls -t /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13-alx-pre/logs/*test_hollow_aliens.log | head -1)
  grep "^FAIL" $L | sed 's/^/    /' >> $OUT
done
echo DONE >> $OUT
