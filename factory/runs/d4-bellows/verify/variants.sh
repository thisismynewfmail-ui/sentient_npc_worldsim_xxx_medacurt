mk() { # name  st  st2 view detail height look mode
 X=/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/d4-bellows-v/t_$1; rm -rf $X; mkdir -p $X; cp -r /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-bellows-client/web /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-bellows-client/tools /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-bellows-client/sentient $X/; mkdir -p $X/tests; cp /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-bellows-client/tests/*.py $X/tests/; cp -r /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-bellows-client/tests/kinds $X/tests/ 2>/dev/null; cp /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-bellows-client/*.py $X/ 2>/dev/null
 python3 -B - "$X" "$2" "$3" "$4" "$5" "$6" "$7" "$8" <<'P'
import sys,re
X,st,st2,view,det,h,look,mode=sys.argv[1:]
p=X+'/web/js/hollow/kind_bellows.js'; s=open(p).read()
s=re.sub(r"demo: \{ st: \{.*?\}, st2: \{.*?\}, occ: 1 \}","demo: { st: {%s}, st2: {%s}, occ: 1 }"%(st,st2),s)
s=re.sub(r"view: \[.*?\], detail: \[.*?\]","view: [%s], detail: [%s]"%(view,det),s); open(p,'w').write(s)
p=X+'/tools/hollow_devices_gallery.mjs'; s=open(p).read()
s=s.replace('    women.append({"app": app,','    app["h"] = %s\n    app.update(%s)\n    women.append({"app": app,'%(h,look or '{}'),1)
open(p,'w').write(s)
if mode:
  p=X+'/web/js/hollow/kind_bellows.js'; s=open(p).read(); s=s.replace("on: 'doze', off","on: '%s', off"%mode,1); open(p,'w').write(s)
P
}
W0="wv: 1, pr: 1, fl: 0.56, punct: 0, back: 0"
mk big "$W0" "$W0" "0.7, 3.0, 0.32, 0.75, 2.5" "0, 1.25, 0.45, 1.5, 0.35, 0.15" 1.67 "" "watch"
mk tall "wv: 1, pr: 1, fl: 1, punct: 1, back: 0" "wv: 1, pr: 1, fl: 1, punct: 0, back: 0" "0.8, 2.6, 1.35, 0.2, 3.6" "0, 0.9, -0.1, 1.9, 0.4, 1.4" 1.92 "{'hairstyle': {'style': 'long_straight'}}" "struggle"
mk short "wv: 0, pr: 0, fl: 0.5, punct: 0, back: 1" "wv: 0, pr: 0, fl: 0.5, punct: 0, back: 1" "0.7, 2.6, 0.25, -0.9, 1.6" "0, 0.9, 0.0, 1.6, 0.6, 0.5" 1.5 "{'hairstyle': {'style': 'twin_tails'}}" "plead"
