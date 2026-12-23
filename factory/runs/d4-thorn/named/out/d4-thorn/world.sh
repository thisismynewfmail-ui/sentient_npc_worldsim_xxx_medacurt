F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd $F/out/d4-thorn/try
$F/plan/bin/hrun d4-thorn heavy 900 tests/test_hollow_kind.py --kind thorn --world 2>&1 | tail -1
