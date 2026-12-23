cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward; H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun; DK=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo
r(){ $H d3-shelfward "$@"; }
r light 900 tests/test_hollow_kind.py --kind shelfward
r light 900 tests/test_hollow_kind.py --kind shelfward --seed 7
r light 900 tests/test_hollow_registry.py
r timed 900 tests/test_hollow_panel_kind.py --kind shelfward
r light 900 tests/test_hollow_panel.py --kind shelfward
r light 1500 tests/test_hollow_controls_fuzz.py --kind shelfward
r light 600 tests/test_hollow_minds2.py --kind shelfward
r light 600 tests/test_hollow_lines.py
r light 600 tests/test_hollow_words.py
r light 600 tests/test_hollow_captive_mind.py --no-world
r timed 600 tests/test_hollow_cantor2.py --kind shelfward
r light 600 tests/test_hollow_chores.py
r light 600 tests/test_hollow_seams.py
r light 600 tests/test_hollow_kept.py
r timed 600 tests/test_hollow_economy.py
r light 600 tests/test_hollow_framework2.py
r light 600 tests/test_hollow_creative.py
r light 600 tests/test_hollow_factory_client.py --kind shelfward
r light 600 tests/test_hollow_devices.py
r light 600 tests/test_hollow_standins.py
r browser 600 tests/test_hollow_shaders.py --kinds shelfward
r light 600 tests/test_hollow_people.py --kind shelfward --no-browser
r light 600 $DK/client/run.py --kind shelfward --tree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward
r light 600 $DK/mind/check_mind.py --kind shelfward
r light 600 $DK/look/check_pose.py --kind shelfward --tree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward
r light 600 $DK/look/check_fit.py --kind shelfward --tree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward
r browser 900 node tools/hollow_devices_gallery.mjs --kinds shelfward --sheets all --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward/fin/dev
r browser 900 node tools/hollow_people_gallery.mjs --only holds,standins --kinds shelfward --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-shelfward/fin/ppl
r heavy 3000 tests/test_hollow_kind.py --kind shelfward --world
echo DONE
