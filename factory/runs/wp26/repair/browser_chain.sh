#!/bin/bash
# WP-26 repair: the browser and heavy runs, one after another (never two of mine at once)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp26 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
$H wp26 browser 1500 node /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp26/repair/tools/repair_sheets.mjs "$PWD" /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp26/repair/sheets
$H wp26 browser 1500 tests/test_hollow_people.py
$H wp26 heavy 900 tests/test_culture_clothing.py
echo CHAIN-DONE
