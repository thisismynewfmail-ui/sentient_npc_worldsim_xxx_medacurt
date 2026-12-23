#!/bin/bash
cd "$1"; P=d6-lexicon-v-merged; O=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/verify; H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
run(){ lane=$1; t=$2; shift 2; $H $P $lane $t "$@" > /dev/null 2>&1; echo "rc=$? $*" >> $O/merged.summary; }
run light 900 tests/test_hollow_kind.py --kind lexicon
run light 600 tests/test_hollow_panel.py --kind lexicon
run light 600 tests/test_hollow_registry.py
run light 600 tests/test_hollow_minds2.py
run light 300 tests/test_hollow_lines.py
run light 300 tests/test_hollow_words.py
run heavy 900 tests/test_hollow_controls_fuzz.py --kinds lexicon
run heavy 1500 tests/test_hollow_safety.py
run heavy 1500 tests/test_hollow_kind.py --kind lexicon --world
echo done >> $O/merged.summary
