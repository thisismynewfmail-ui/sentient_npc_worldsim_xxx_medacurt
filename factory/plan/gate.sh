#!/bin/bash
# gate.sh <light|node|heavy|browser|all> [--only <regex>]   env: WT (worktree), PKG (log folder; default gate), KINDS ("inmost lung ...": the wave's kinds)
# The wave gate of plan 4.3: every suite is its own hrun job, all queued at once - hrun's slots and lanes set how many run - then one table.
# Suites that do not exist yet are named as skipped, never dropped silently. Exit 1 if any suite failed.
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
WT=${WT:-/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-trunk}; export PKG=${PKG:-gate}; KINDS=${KINDS:-}
what=${1:-all}; shift; only=; [ "${1:-}" = "--only" ] && only=$2
cd "$WT" || exit 2
O=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/$PKG; mkdir -p "$O"; T=$O/gate_$(date +%m%d_%H%M%S)_$what.txt; : > "$T"
j() { local lane=$1 tmo=$2; shift 2
  [ -n "$only" ] && ! echo "$*" | grep -qE "$only" && return
  if [ ! -f "$1" ]; then echo "SKIP (not there yet) $*" >> "$T"; return; fi
  ( r=$("$H" "$PKG" "$lane" "$tmo" "$@" 2>&1 | tail -1); echo "$r" | sed "s|^$PKG |[$*] |" >> "$T" ) & }
light() { for s in "test_hollow_registry" "test_hollow_words" "test_hollow_panel_math" "test_hollow_panel --unit" "test_hollow_lines" "test_hollow_economy" "test_hollow_econz" "test_hollow_logistics" \
    "test_hollow_growth --unit" "test_hollow_cantor2" "test_hollow_background" "test_hollow_minds2 --unit" "test_hive_v1_pin" "test_hollow_safety --unit" "test_hollow_work_devices --unit" "test_hollow_balance" \
    "test_hollow_tools" "test_compat" "test_hollow_framework2" "test_hollow_saves" "test_hollow_captive_mind --no-world" "test_hollow_halls" "test_hollow_castes2 --unit"; do set -- $s; j light 900 tests/$1.py ${@:2}; done
  j light 600 tests/hivetwin.py --self-test
  for k in $KINDS; do j light 900 tests/test_hollow_kind.py --kind $k; j light 600 tests/test_hollow_panel.py --kind $k; j light 600 tests/test_hollow_factory_client.py --kind $k; done; }
node() { for s in "test_hollow_devices" "test_hollow_people --no-browser" "test_hollow_ufo_client" "test_hollow_factory_client" "test_hollow_biomech" "test_hollow_standins" "test_hollow_decks" "test_hollow_chores" \
    "test_hollow_panel_client" "test_hud --no-browser" "test_motion_client" "test_client_state"; do set -- $s; j light 900 tests/$1.py ${@:2}; done; }
heavy() { for s in "test_hollow" "test_hollow_safety" "test_hollow_body_devices" "test_hollow_work_devices" "test_hollow_captive_mind" "test_hollow_holds" "test_hollow_aliens" "test_hollow_creative" "test_hollow_town_watch" \
    "test_hollow_ufo" "test_hive_gen" "test_hive_gen2" "test_hollow_route" "test_hollow_site2" "test_hollow_plan_msg" "test_hollow_castes2" "test_hollow_minds2" "test_hollow_floor2" "test_hollow_controls_fuzz" \
    "test_hollow_panel --world" "test_hollow_factory_world" "test_hollow_kind --live --world" "smoke_server" "test_creative" "test_map_creative" "test_fast_travel" "test_persistence" "test_npc_life" "test_town_safety"; do
    set -- $s; j heavy 2700 tests/$1.py ${@:2}; done; }
browser() { for s in "test_hollow_shaders" "test_hollow_people" "test_hud" "test_display_stand"; do j browser 1800 tests/$s.py; done; }
case $what in light) light;; node) node;; heavy) heavy;; browser) browser;; all) light; node; heavy; browser;; *) echo "usage: gate.sh light|node|heavy|browser|all [--only <regex>]" >&2; exit 2;; esac
wait
n=$(grep -c . "$T"); bad=$(grep -v '^SKIP' "$T" | grep -vc ' rc=0 ')
sort "$T" | grep -v ' rc=0 '; echo "gate $what at $(git -C "$WT" rev-parse --short HEAD): $n lines, $bad failed -> $T"
[ "$bad" = 0 ]
