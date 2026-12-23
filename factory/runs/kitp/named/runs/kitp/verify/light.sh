F=/tmp/claude-0/s/700943689241/scratchpad/factory
r="$F/plan/bin/hrun kitp-v"
$r light 300 tests/test_hollow_panel.py --unit
$r light 300 tests/test_hollow_panel_ground.py
$r light 300 tests/test_hollow_panel_client.py
$r light 300 tests/test_hollow_panel_math.py
$r light 400 tests/test_hollow_panel_kind.py
$r light 300 tests/test_hollow_registry.py
$r light 300 tests/test_hollow_words.py
$r light 300 tests/test_hollow_safety.py --unit
$r light 300 tests/test_hollow_economy.py
$r light 600 tests/test_hollow_controls_fuzz.py --skip S4
