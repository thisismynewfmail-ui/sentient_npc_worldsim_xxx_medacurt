F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d4-bellows; T=$F/tmp/d4-bellows-rv2; O=$F/out/d4-bellows-rv2
mk() { X=$T/t_$1; rm -rf $X; mkdir -p $X/tests; cp -r $W/web $W/tools $W/sentient $X/; cp $W/tests/*.py $X/tests/; cp -r $W/tests/kinds $X/tests/; cp $W/*.py $X/ 2>/dev/null
 python3 -B - "$X" "$2" "$3" "$4" "$5" "$6" "$7" "$8" <<'P'
import sys,re
X,st,st2,view,det,h,look,mode=sys.argv[1:]
p=X+'/web/js/hollow/kind_bellows.js'; s=open(p).read(); o=s
s=re.sub(r"demo: \{ st: \{.*?\}, st2: \{.*?\}, occ: 1 \}","demo: { st: {%s}, st2: {%s}, occ: 1 }"%(st,st2),s); assert s!=o
o=s; s=re.sub(r"view: \[.*?\], detail: \[.*?\]","view: [%s], detail: [%s]"%(view,det),s); assert s!=o
if mode: o=s; s=s.replace("on: 'doze', off","on: '%s', off"%mode,1); assert s!=o
open(p,'w').write(s)
p=X+'/tools/hollow_devices_gallery.mjs'; s=open(p).read(); o=s
s=s.replace('    women.append({"app": app,','    app["h"] = %s\n    app.update(%s)\n    women.append({"app": app,'%(h,look or '{}'),1); assert s!=o
open(p,'w').write(s)
P
 (cd $X && git init -q . && $F/plan/bin/hrun d4-bellows-rv2 browser 400 node tools/hollow_devices_gallery.mjs --out $O/$1 --kinds bellows --sheets device --port 89$((RANDOM%90+10))); rm -rf $X; }
W0="wv: 1, pr: 1, fl: 0.7, punct: 0, back: 0"; WP="wv: 1, pr: 1, fl: 0.9, punct: 1, back: 0"
SK="{'outfit': {'outer_bottom': {'k': 'clothes:long_skirt', 'col': '#5a3a48'}, 'inner_top': {'k': 'clothes:blouse', 'col': '#d8d0c0'}}}"
WD="wv: 1, pr: 1, fl: 0.9, punct: 1, back: 0"
DR="{'outfit': {'outer_top': {'k': 'clothes:work_dress', 'col': '#4a5a3a'}}}"
mk crack "$WP" "$WP" "0.75, 3.0, 0.2, 0.0, 1.57" "-0.18, 1.1, 0.59, 0.95, 0.1, 0.3" 1.67 "" watch
mk hose "$W0" "$W0" "0.7, 3.0, 0.25, 1.57, -1.57" "-0.6, 0.75, -0.45, 0.95, 0.35, 1.3" 1.67 "" endure
mk dress "$W0" "$W0" "0.6, 2.6, 0.12, 1.2, 0.0" "0, 0.8, -1.2, 1.3, 0.3, 1.0" 1.92 "$DR" endure
