cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-server
r(){ n=$1; shift; echo "=== $n"; "$@" > /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-thorn/verify/$n.log 2>&1; echo "$n rc $?"; }
r registry /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 600 tests/test_hollow_registry.py
for s in 11 222 3333; do FUZZ_SEED=$s r kind_$s /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 1200 tests/test_hollow_kind.py --kind thorn; done
r panelkind /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_panel_kind.py --kind thorn
PYTHONHASHSEED=0 r fuzz0 /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_controls_fuzz.py --kinds thorn
PYTHONHASHSEED=5 r fuzz5 /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_controls_fuzz.py --kinds thorn
r minds2 /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_minds2.py --kind thorn
r lines /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_lines.py
r captive /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_captive_mind.py --no-world
r words /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_words.py
r economy /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_economy.py
r cantor /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v timed 1500 tests/test_hollow_cantor2.py --kind thorn
r background /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v heavy 1500 tests/test_hollow_background.py
r saves /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v heavy 1500 tests/test_hollow_saves.py
r creative /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v heavy 1500 tests/test_hollow_creative.py
r chores /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_chores.py
r logistics /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-thorn-v light 900 tests/test_hollow_logistics.py
