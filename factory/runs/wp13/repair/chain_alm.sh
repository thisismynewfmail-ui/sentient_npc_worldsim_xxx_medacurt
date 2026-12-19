#!/bin/bash
# test_hollow_aliens on the merged tree (factory 683a3f2 + fp/wp13 2aecf38) at the same fixed hash seeds
HR=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/repair/chain_alm.out
: > $OUT
cd /tmp/claude-0/s/700943689241/scratchpad/wp13r_merge || exit 2
for hs in 1 2; do
  echo "hash $hs merged" >> $OUT
  PYTHONHASHSEED=$hs $HR wp13-alm heavy 2400 tests/test_hollow_aliens.py >> $OUT 2>&1
  L=$(ls -t /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13-alm/logs/*test_hollow_aliens.log | head -1)
  grep "^FAIL" $L | sed 's/^/    /' >> $OUT
done
echo DONE >> $OUT
