cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d6-mirrorhands-client
for sk in 1 2 3 4 5; do for fd in 1 0.2; do
T=$(mktemp -d); cp -r /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-mirrorhands-v/tree $T/tree
sed -i "s/demo: { st: { sk: 0, rec: 0.62, scr: 0, rest: 0 }, st2: { sk: 3, rec: 0.3, scr: 1, rest: 1 }/demo: { st: { sk: $sk, rec: 0.62, scr: 0, rest: 0 }, st2: { sk: $sk, rec: 1, scr: 1, rest: 0 }/" $T/tree/web/js/hollow/kind_mirrorhands.js
grep -c "sk: $sk, rec: 1" $T/tree/web/js/hollow/kind_mirrorhands.js
sed "s/CFG.fd || 1/$fd/" /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-mirrorhands-v/look2/_device.mjs > $T/_device.mjs; cp /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-mirrorhands-v/look2/_mods.py /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-mirrorhands-v/look2/check_fit.* $T/
echo "=== sk $sk fd $fd"; python3 -B $T/check_fit.py mirrorhands --repo $T/tree --modes work,slump:0:0.55,despair:0:1,struggle:1 --heights 1.5,1.67,1.8,1.92 | grep -v "^  1\|^what\|^ok   the kind"
rm -rf $T; done; done
