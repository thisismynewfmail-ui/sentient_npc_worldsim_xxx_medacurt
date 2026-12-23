#!/bin/bash
# trunk_suites.sh light|heavy  - the trunk's merge check suites, one at a time, through hrun (logs: runs/trunk/logs, summary.txt)
H0=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd ${WT:-/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-trunk} || exit 2
PKG=${PKG:-trunk}
# a suite whose file is not on the trunk yet (its package not merged) is skipped, said once
H() { local pkg=$1 lane=$2 tmo=$3 f=$4; shift 4
  if [ -f "$f" ]; then "$H0" "$pkg" "$lane" "$tmo" "$f" "$@"; else echo "SKIP (not on the trunk yet): $f"; fi; }
case "$1" in
light)
  for s in "tests/test_hollow_logistics.py" "tests/test_hollow_economy.py" "tests/hivetwin.py --self-test" "tests/test_hollow_background.py" \
           "tests/test_hollow_registry.py" "tests/test_hollow_words.py" "tests/test_hive_v1_pin.py" "tests/test_compat.py" \
           "tests/test_hollow_devices.py" "tests/test_hollow_cantor2.py" "tests/test_hollow_panel.py --unit" "tests/test_hollow_safety.py --unit" \
           "tests/test_hollow_lines.py" "tests/test_hollow_panel_math.py" "tests/test_hollow_panel_client.py" \
           "tests/test_hollow_framework2.py" "tests/test_hollow_saves.py" "tests/test_hollow_work_devices.py --unit" "tests/test_hollow_captive_mind.py --no-world" \
           "tests/test_hollow_econz.py" "tests/test_hollow_tools.py"; do
    H $PKG light 600 $s
  done;;
heavy)
  for s in "tests/test_hollow.py" "tests/test_hollow_creative.py" "tests/smoke_server.py" "tests/test_hive_gen2.py" "tests/test_hollow_town_watch.py" \
           "tests/test_hollow_plan_msg.py" "tests/test_hollow_route.py" "tests/test_fast_travel.py" "tests/test_hollow_ufo.py" "tests/test_hollow_holds.py" \
           "tests/test_hollow_body_devices.py" "tests/test_hollow_work_devices.py" "tests/test_persistence.py" "tests/test_hollow_safety.py" \
           "tests/test_hollow_growth.py" "tests/test_hollow_minds2.py" "tests/test_hollow_controls_fuzz.py" "tests/test_hollow_panel.py --world" \
           "tests/test_npc_life.py" "tests/test_town_safety.py"; do
    H $PKG heavy 1500 $s
  done;;
client)
  for s in "tests/test_hollow_biomech.py" "tests/test_hollow_devices.py" "tests/test_hollow_people.py --no-browser" "tests/test_hollow_words.py" \
           "tests/test_hud.py --no-browser" "tests/test_hollow_ufo_client.py" "tests/test_hollow_panel_client.py" \
           "tests/test_hollow_standins.py" "tests/test_hollow_factory_client.py" "tests/test_motion_client.py" "tests/test_client_state.py" \
           "tests/test_hollow_decks.py" "tests/test_hollow_chores.py"; do
    H $PKG light 900 $s
  done
  H $PKG browser 1500 tests/test_hollow_shaders.py
  H $PKG browser 1800 tests/test_hollow_people.py;;
*) echo "usage: trunk_suites.sh light|heavy|client" >&2; exit 2;;
esac
echo "trunk_suites $1 done"
