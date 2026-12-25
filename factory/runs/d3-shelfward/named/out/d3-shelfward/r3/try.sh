PYTHONDONTWRITEBYTECODE=1 python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward/r3/dump.py -v | sed -n '/folk True/,/folk False/p' | grep "FAIL\|ok \|1.92, 'bar'\|slim call\|broad watch"
python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward/r3/poses_only.py shelfward 2>&1 | grep -A3 "^FAIL \|envelope" | grep -v "^FAILS" | cut -c1-200
