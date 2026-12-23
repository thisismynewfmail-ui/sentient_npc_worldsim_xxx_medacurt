# go.sh <tree> <prefix>: every long run of one tree, in independent parts
T=$1; P=$2; cd $T; L=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/batch/${P}log.out; : > $L
r() { /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp29 heavy 2400 tools/hollow_economy.py "$@" >> $L 2>&1; }
( r --size large --doctrine labor --days 30 --seed 3 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/${P}acc30
  r --matrix --days 30 --sizes small --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/${P}matrix30 ) &
( r --matrix --sizes small,large --doctrines labor --seeds 3 --scenarios all --days 10 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/${P}scen10
  r --matrix --days 30 --sizes medium --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/${P}matrix30 ) &
( r --wave 1 --as-live wave1 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/${P}wave1
  r --matrix --days 30 --sizes large --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/${P}matrix30 ) &
wait; echo BATCH-DONE >> $L
