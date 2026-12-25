cd $1; P=$2; T="/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp29 heavy 3000 tools/hollow_economy.py"; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29
$T --size large --doctrine labor --days 30 --seed 3 --out $O/${P}acc30
$T --matrix --sizes small,large --doctrines labor --seeds 3 --scenarios all --days 10 --out $O/${P}scen10
$T --matrix --days 30 --out $O/${P}matrix30
