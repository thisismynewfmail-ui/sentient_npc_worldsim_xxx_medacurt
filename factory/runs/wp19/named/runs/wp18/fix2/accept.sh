#!/bin/bash
# the package's acceptance and the neighbours' suites on the merged tree, each through hrun; accept.sh light|browser
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2; H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd $W
if [ "$1" = light ]; then
  for t in "tests/test_hollow_panel_client.py" "tests/test_hollow_biomech.py" "tests/test_hollow_words.py" "tests/test_hud.py --no-browser" "tests/test_hollow_registry.py" "tests/test_hollow_decks.py" "tests/test_hollow_chores.py" "tests/test_hollow_people.py --no-browser" "tests/test_hollow_kind.py --live"; do
    [ -f ${t%% *} ] && $H wp18-r2 light 900 $t
  done
else
  for t in "tests/test_hollow_shaders.py" "tests/test_hollow_people.py"; do $H wp18-r2 browser 1500 $t; done
fi
echo "accept $1 done"
