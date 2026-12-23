cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-lavage-run
F=/tmp/claude-0/s/700943689241/scratchpad/factory; H="$F/plan/bin/hrun d3-lavage-v"
run(){ m=$1; t=$2; shift 2; out=$F/out/d3-lavage-v/$(echo "$*"|tr -c 'A-Za-z0-9_\n' _).txt; $H $m $t "$@" >$out 2>&1; echo "rc=$? $* -> $out"; }
for s in 11 222 3333 44444; do FUZZ_SEED=$s run light 400 tests/test_hollow_kind.py --kind lavage; mv $F/out/d3-lavage-v/tests_test_hollow_kind_py___kind_lavage.txt $F/out/d3-lavage-v/kind_$s.txt; tail -4 $F/out/d3-lavage-v/kind_$s.txt; done
run light 400 tests/test_hollow_castes2.py
for t in words lines registry chores minds2 holds safety panel econz devices standins; do run light 600 tests/test_hollow_$t.py; done
run light 600 tests/test_hollow_controls_fuzz.py --kinds lavage
run light 600 tests/test_hollow_captive_mind.py --no-world
run heavy 1500 tests/test_hollow_kind.py --kind lavage --world
