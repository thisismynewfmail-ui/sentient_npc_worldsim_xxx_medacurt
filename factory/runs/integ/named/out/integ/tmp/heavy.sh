/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun integ heavy 3000 /tmp/claude-0/s/700943689241/scratchpad/factory/out/integ/liveserver.py 110 110
for t in test_hollow test_hollow_safety test_hollow_body_devices test_hollow_work_devices test_hollow_captive_mind test_hollow_holds test_hollow_aliens test_hollow_creative test_hollow_town_watch test_hollow_ufo test_hive_gen test_hive_gen2 test_hollow_route test_hollow_site2 test_hollow_plan_msg test_hollow_controls_fuzz test_hollow_framework2 test_hollow_saves smoke_server test_creative test_map_creative test_hollow_capsule_place; do /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun integ heavy 3600 tests/$t.py; done
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun integ heavy 3600 tests/test_hollow_panel.py --world
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun integ heavy 3600 tests/test_hollow_growth.py
echo DONE
