F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/runs/d1-galley/verify/logs
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/$1
r(){ n=$1; shift; "$F/plan/bin/hrun" d1-galley-v "$@" > $O/$TAG.$n.log 2>&1; echo "$TAG $n exit $?" >> $O/$TAG.sum; }
export PYTHONDONTWRITEBYTECODE=1 TAG=$2; : > $O/$TAG.sum
r kind light 600 tests/test_hollow_kind.py --kind galley
r panel light 600 tests/test_hollow_panel.py --kind galley
r lines light 300 tests/test_hollow_lines.py
r words light 300 tests/test_hollow_words.py
r registry light 300 tests/test_hollow_registry.py
r economy light 300 tests/test_hollow_economy.py
r minds2 light 600 tests/test_hollow_minds2.py --kind galley
r capmind light 300 tests/test_hollow_captive_mind.py --no-world
FUZZ_SEED=90817 r fuzz heavy 900 tests/test_hollow_controls_fuzz.py --kind galley
r panelkind light 600 tests/test_hollow_panel_kind.py --kind galley
r cantor2 timed 600 tests/test_hollow_cantor2.py --kind galley
r safety heavy 900 tests/test_hollow_safety.py
r holds heavy 900 tests/test_hollow_holds.py
r background heavy 900 tests/test_hollow_background.py
r creative heavy 900 tests/test_hollow_creative.py
echo done >> $O/$TAG.sum
