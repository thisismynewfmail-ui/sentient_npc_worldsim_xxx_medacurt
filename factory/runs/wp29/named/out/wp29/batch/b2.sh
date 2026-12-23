cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/future
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp29 light 300 tests/test_hollow_balance.py
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp29 light 300 /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/whatif.py
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp29 heavy 900 tools/hollow_economy.py --size large --doctrine labor --days 30 --seed 3 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/f_acc30
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp29 heavy 1500 tools/hollow_economy.py --wave 1 --as-live wave1 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/f_wave1
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp29 heavy 3000 tools/hollow_economy.py --matrix --days 30 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp29/f_matrix30
