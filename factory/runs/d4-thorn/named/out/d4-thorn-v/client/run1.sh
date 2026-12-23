cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun; D=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo
g(){ n=$1; shift; $H d4-thorn-vc "$@" > /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn-v/client/$n.log 2>&1; echo "$n rc=$? $(tail -1 /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn-v/client/$n.log)" >> /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn-v/client/done.txt; }
g fit light 400 $D/look/check_fit.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client/web/js/hollow/kind_thorn.js /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client/web/js/hollow/pose_thorn.js --repo /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client --modes endure,struggle:1,panic:1,despair:0:1,fever &
g pose light 300 $D/look/check_pose.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client/web/js/hollow/pose_thorn.js --repo /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client --hx '{"tmp":[0,0.5,1]}' --modes endure,struggle,fever,despair,doze &
g sketch light 400 $D/look/sketch.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client/web/js/hollow/kind_thorn.js /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client/web/js/hollow/pose_thorn.js --repo /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn-v/client/sketch.png --heights 1.92,1.5,1.67 --looks "broad and long-haired,long skirt,dress" --empty &
wait
g client light 400 $D/client/run.py --kind thorn --tree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client &
g fclient light 900 tests/test_hollow_factory_client.py --kind thorn &
g people light 900 tests/test_hollow_people.py --no-browser &
g panel light 900 tests/test_hollow_panel_kind.py --kind thorn &
g registry light 400 tests/test_hollow_registry.py &
g words light 400 tests/test_hollow_words.py &
g gal browser 900 node tools/hollow_devices_gallery.mjs --kinds thorn --sheets all --port 8893 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn-v/client/gal
g galp browser 900 node tools/hollow_people_gallery.mjs --only holds,standins --kinds thorn --port 8894 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn-v/client/galp
g dev browser 900 tests/test_hollow_devices.py
g shd browser 900 tests/test_hollow_shaders.py --kinds thorn
wait; echo ALL >> /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn-v/client/done.txt
