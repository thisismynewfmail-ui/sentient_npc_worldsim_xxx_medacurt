#!/bin/bash
# trunk_suites.sh light|heavy  - the trunk's merge check suites, one at a time, through hrun (logs: runs/trunk/logs, summary.txt)
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-trunk || exit 2
case "$1" in
light)
  for s in "tests/test_hollow_logistics.py" "tests/test_hollow_economy.py" "tests/hivetwin.py --self-test" "tests/test_hollow_background.py" \
           "tests/test_hollow_registry.py" "tests/test_hollow_words.py" "tests/test_hive_v1_pin.py" "tests/test_compat.py" \
           "tests/test_hollow_devices.py" "tests/test_hollow_cantor2.py" "tests/test_hollow_panel.py --unit" "tests/test_hollow_safety.py --unit" \
           "tests/test_hollow_lines.py" "tests/test_hollow_panel_math.py" "tests/test_hollow_panel_client.py"; do
    $H trunk light 600 $s
  done;;
heavy)
  for s in "tests/test_hollow.py" "tests/test_hollow_creative.py" "tests/smoke_server.py"; do
    $H trunk heavy 1500 $s
  done;;
client)
  for s in "tests/test_hollow_biomech.py" "tests/test_hollow_devices.py" "tests/test_hollow_people.py --no-browser" "tests/test_hollow_words.py" \
           "tests/test_hud.py --no-browser" "tests/test_hollow_ufo_client.py" "tests/test_hollow_panel_client.py"; do
    $H trunk light 900 $s
  done
  $H trunk browser 1500 tests/test_hollow_shaders.py;;
*) echo "usage: trunk_suites.sh light|heavy|client" >&2; exit 2;;
esac
echo "trunk_suites $1 done"
