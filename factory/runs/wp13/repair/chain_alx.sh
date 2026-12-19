#!/bin/bash
# more samples of test_hollow_aliens at PYTHONHASHSEED=2: $1 = tree dir, $2 = label; two runs
HR=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/repair/chain_alx_$2.out
: > $OUT
cd $1 || exit 2
for k in 1 2; do
  echo "hash 2 $2 sample $k" >> $OUT
  PYTHONHASHSEED=2 $HR wp13-alx-$2 heavy 2400 tests/test_hollow_aliens.py >> $OUT 2>&1
  L=$(ls -t /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13-alx-$2/logs/*test_hollow_aliens.log | head -1)
  grep "^FAIL" $L | sed 's/^/    /' >> $OUT
done
echo DONE >> $OUT
