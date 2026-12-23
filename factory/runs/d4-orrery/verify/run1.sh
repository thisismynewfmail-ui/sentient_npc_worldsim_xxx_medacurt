r(){ n=$1; shift; /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-orrery-v "$@" > /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery/v/$n.txt 2>&1; echo "$n rc=$?" >> /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery/v/rc1.txt; }
: > /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery/v/rc1.txt
r kind light 900 tests/test_hollow_kind.py --kind orrery
r registry light 600 tests/test_hollow_registry.py
r mindgate light 300 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/check_mind.py --kind orrery
r words light 300 tests/test_hollow_words.py
r lines light 300 tests/test_hollow_lines.py
r panel light 900 tests/test_hollow_panel.py --unit
r cantor light 900 tests/test_hollow_cantor2.py
r economy light 900 tests/test_hollow_economy.py
r cmind light 900 tests/test_hollow_captive_mind.py --no-world
r panelmath light 300 tests/test_hollow_panel_math.py
r minds2 light 900 tests/test_hollow_minds2.py
r chores light 900 tests/test_hollow_chores.py
