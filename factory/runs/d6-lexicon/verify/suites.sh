#!/bin/bash
cd "$1"; P=$2; TAG=$3; O=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/verify; H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
run(){ out=$O/$TAG.$1.txt; shift; lane=$1; t=$2; shift 2; $H $P $lane $t "$@" > $out 2>&1; echo "rc=$? $*" >> $O/$TAG.summary; }
run kind light 900 tests/test_hollow_kind.py --kind lexicon
run panel light 600 tests/test_hollow_panel.py --kind lexicon
run registry light 600 tests/test_hollow_registry.py
run lines light 300 tests/test_hollow_lines.py
run capmind light 600 tests/test_hollow_captive_mind.py --no-world
run words light 300 tests/test_hollow_words.py
run minds2 light 600 tests/test_hollow_minds2.py
run chores light 600 tests/test_hollow_chores.py
run fuzz heavy 1500 tests/test_hollow_controls_fuzz.py --kinds lexicon
run cantor2 timed 900 tests/test_hollow_cantor2.py
run safety heavy 1500 tests/test_hollow_safety.py
run logistics light 600 tests/test_hollow_logistics.py
run economy light 600 tests/test_hollow_economy.py
run fw2 light 900 tests/test_hollow_framework2.py
run creative heavy 900 tests/test_hollow_creative.py
run saves heavy 900 tests/test_hollow_saves.py
FUZZ_SEED=991 run kind991 light 900 tests/test_hollow_kind.py --kind lexicon
FUZZ_SEED=424242 run kind424242 light 900 tests/test_hollow_kind.py --kind lexicon
run world heavy 1500 tests/test_hollow_kind.py --kind lexicon --world
echo done >> $O/$TAG.summary

