cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv3-d2-yoke
r(){ n=$1; shift; /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d2-yoke-rv3 $L 1500 "$@" > /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv3/s_$n.txt 2>&1; echo $n $? $(grep -o 'log=.*' /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv3/s_$n.txt | tail -1) >> /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv3/sum; }
rm -f /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv3/sum; L=light
r kind tests/test_hollow_kind.py --kind yoke
r panel_kind tests/test_hollow_panel_kind.py --kind yoke
r panel tests/test_hollow_panel.py --kind yoke
for s in lines words devices shaders standins registry chores economy ground safety nopreg kept; do r $s tests/test_hollow_$s.py; done
r fuzz tests/test_hollow_controls_fuzz.py --kind yoke
r minds2 tests/test_hollow_minds2.py --kind yoke
r cmind tests/test_hollow_captive_mind.py --no-world
r live tests/test_hollow_kind.py --live
r cantor2 tests/test_hollow_cantor2.py --kind yoke
r client /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/client/run.py --kind yoke --tree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv3-d2-yoke
r mind /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/check_mind.py --kind yoke
r fcall tests/test_hollow_factory_client.py
L=browser
r people tests/test_hollow_people.py --kind yoke
r gdev node tools/hollow_devices_gallery.mjs --kinds yoke --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv3/dev
r gppl node tools/hollow_people_gallery.mjs --kinds yoke --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv3/ppl
echo DONE >> /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv3/sum
