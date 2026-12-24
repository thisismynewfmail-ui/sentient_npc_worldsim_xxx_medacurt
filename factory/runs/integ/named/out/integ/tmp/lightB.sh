for t in devices ufo_client factory_client biomech standins decks chores panel_client nopreg panel_demo panel_kind; do /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun integ light 1500 tests/test_hollow_$t.py; done
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun integ light 900 tests/test_hollow_people.py --no-browser
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun integ light 900 tests/test_hollow_panel.py --unit
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun integ light 900 tests/test_hud.py --no-browser
echo DONE
