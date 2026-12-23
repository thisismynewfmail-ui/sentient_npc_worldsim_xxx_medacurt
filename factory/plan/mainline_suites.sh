#!/bin/bash
# mainline_suites.sh - every suite the trunk runs, plus main's own newer tests, on the mainline checkout
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt || exit 2
for s in "tests/test_hollow_logistics.py" "tests/test_hollow_economy.py" "tests/hivetwin.py --self-test" "tests/test_hollow_background.py" \
         "tests/test_hollow_registry.py" "tests/test_hollow_words.py" "tests/test_hive_v1_pin.py" "tests/test_compat.py" \
         "tests/test_hollow_devices.py" "tests/test_hollow_cantor2.py" "tests/test_hollow_panel.py --unit" "tests/test_hollow_safety.py --unit" \
         "tests/test_hollow_lines.py" "tests/test_hollow_panel_math.py" "tests/test_hollow_panel_client.py" "tests/test_hollow_framework2.py" \
         "tests/test_hollow_saves.py" "tests/test_hollow_work_devices.py --unit" "tests/test_hollow_captive_mind.py --no-world" \
         "tests/test_hollow_biomech.py" "tests/test_hollow_people.py --no-browser" "tests/test_hud.py --no-browser" "tests/test_hollow_ufo_client.py" \
         "tests/test_hollow_standins.py" "tests/test_hollow_factory_client.py" "tests/test_motion_client.py" "tests/test_client_state.py" \
         "tests/test_admin_inventory.py" "tests/test_hollow_capsule_place.py" "tests/test_display_stand.py"; do
  $H mainline light 900 $s
done
$H mainline browser 1500 tests/test_hollow_shaders.py
$H mainline browser 1800 tests/test_hollow_people.py
$H mainline browser 1800 tests/test_admin_inventory_browser.py
for s in "tests/test_hollow.py" "tests/test_hollow_creative.py" "tests/smoke_server.py" "tests/test_hive_gen2.py" "tests/test_hollow_town_watch.py" \
         "tests/test_hollow_plan_msg.py" "tests/test_hollow_route.py" "tests/test_fast_travel.py" "tests/test_hollow_ufo.py" "tests/test_hollow_holds.py" \
         "tests/test_hollow_body_devices.py" "tests/test_hollow_work_devices.py" "tests/test_persistence.py" "tests/test_hollow_safety.py" \
         "tests/test_creative.py" "tests/test_captivity.py" "tests/test_collar.py" "tests/test_explorers.py"; do
  $H mainline heavy 1500 $s
done
echo "mainline_suites done"
