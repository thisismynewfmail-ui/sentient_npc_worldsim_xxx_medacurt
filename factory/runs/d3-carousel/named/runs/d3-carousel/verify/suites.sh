cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-carousel-server; O=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carousel/verify/out; H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
r(){ n=$1; shift; $H d3-carousel-v light 900 "$@" > $O/$n.txt 2>&1; echo "$n rc $?" >> $O/_rc.txt; }
: > $O/_rc.txt
FUZZ_SEED=918273 r kindA tests/test_hollow_kind.py --kind carousel
FUZZ_SEED=55501 r kindB tests/test_hollow_kind.py --kind carousel
FUZZ_SEED=77 r kindC tests/test_hollow_kind.py --kind carousel
r registry tests/test_hollow_registry.py
r panel tests/test_hollow_panel.py --kind carousel
r fuzz1 tests/test_hollow_controls_fuzz.py --unit --kinds carousel
FUZZ_SEED=4711 r fuzz2 tests/test_hollow_controls_fuzz.py --unit --kinds carousel
FUZZ_SEED=90210 r fuzz3 tests/test_hollow_controls_fuzz.py --unit --kinds carousel
r fuzzall tests/test_hollow_controls_fuzz.py --unit
r minds2 tests/test_hollow_minds2.py --kind carousel
r lines tests/test_hollow_lines.py
r words tests/test_hollow_words.py
r mind tests/test_hollow_captive_mind.py --no-world
r cantor2 tests/test_hollow_cantor2.py
r chores tests/test_hollow_chores.py
r economy tests/test_hollow_economy.py
r framework2 tests/test_hollow_framework2.py
r saves tests/test_hollow_saves.py
r safety tests/test_hollow_safety.py --unit
r holds tests/test_hollow_holds.py
echo DONE >> $O/_rc.txt
