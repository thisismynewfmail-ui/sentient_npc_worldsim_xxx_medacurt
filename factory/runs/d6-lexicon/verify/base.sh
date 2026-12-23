#!/bin/bash
cd "$1"; P=d6-lexicon-v-base; O=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/verify; H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
run(){ lane=$1; t=$2; shift 2; $H $P $lane $t "$@" > $O/base.out 2>&1; echo "rc=$? $*" >> $O/base.summary; }
run light 600 tests/test_hollow_minds2.py
run light 600 tests/test_hollow_chores.py
run timed 900 tests/test_hollow_cantor2.py
run heavy 1500 tests/test_hollow_safety.py
run light 600 tests/test_hollow_logistics.py
run light 600 tests/test_hollow_economy.py
run light 900 tests/test_hollow_framework2.py
run heavy 900 tests/test_hollow_creative.py
echo done >> $O/base.summary
