#!/bin/bash
# WP-27 verifier: the four browser acceptance runs, one at a time, through hrun (package tag wp27-v).
set -u
WT=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp27
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp27-v
mkdir -p "$O"
cd "$WT" || exit 9
echo "START devices $(date -Is)"
$H wp27-v browser 1800 node tools/hollow_devices_gallery.mjs --kinds all --out "$O/g1" --compare /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp27/g3
echo "END devices rc=$? $(date -Is)"
echo "START people $(date -Is)"
$H wp27-v browser 900 node tools/hollow_people_gallery.mjs --only holds,standins,chores,gear,cradle --zoom 0.8 --out "$O/p1"
echo "END people rc=$? $(date -Is)"
echo "START ui $(date -Is)"
$H wp27-v browser 900 node tools/hollow_ui_shots.mjs --only panels --out "$O/ui1"
echo "END ui rc=$? $(date -Is)"
echo "START tour $(date -Is)"
$H wp27-v browser 3600 node tools/hollow_tour.mjs --data "$O/tour" --found medium:labor --only surface,deck1,deck2,deck3,kinds
echo "END tour rc=$? $(date -Is)"
echo "ALLDONE $(date -Is)"
