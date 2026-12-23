H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp21a light 600 tests/test_hollow_panel.py --unit
$H wp21a light 600 tests/test_hollow_safety.py --unit
for t in panel_client devices registry words panel_math cantor2 logistics economy econz hive_v1_pin framework2; do [ -f tests/test_hollow_$t.py ] && $H wp21a light 1200 tests/test_hollow_$t.py; done
