O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-rv2; F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd $O/priv
v(){ # name view detail demo palette
python3 -B - "$@" <<'P'
import sys,re
n,view,det,st2,pal=sys.argv[1:6]
O="/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-rv2/"
s=open(O+"kt.orig").read()
s,a=re.subn(r"view: \[2\.25[^\]]*\], detail: \[[^\]]*\]","view: %s, detail: %s"%(view,det),s); assert a==1
if st2!="-": s,a=re.subn(r"st2: \{[^\n]*? \}, occ: 0",'st2: %s, occ: 0'%st2,s); assert a==1
if pal!="-": s=s.replace("PAL[dev.cfg.palette] || PAL.hive","PAL.%s"%pal)
open(O+"priv/web/js/hollow/kind_tally.js","w").write(s)
P
$F/plan/bin/hrun d3-tally-rv2 browser 600 node tools/hollow_devices_gallery.mjs --kinds tally --sheets device --size 640x480 --out $O/g_$1; }
v crown "[4.2,2.4,0.1,-0.7,3.0]" "[0.0,4.25,0.42,1.7,-0.1,0.35]" "-" -
v foot "[0.5,3.6,0.35,-1.1,2.6]" "[-1.1,0.4,0.9,1.7,-0.9,0.3]" "{ c: [0.55, 0.2, 0.1, 0.1, 0.05], sort: 0, tg: 1, dimv: 0, bd: 12 }" ember
v broken "[2.25,7.4,0.1,-0.5,2.6]" "[0,2.4,0.42,5,-0.4,0.15]" "{ c: [0.55, 0.2, 0.1, 0.1, 0.05], sort: 0, tg: 0, dimv: 0, bd: 12, broken: 1 }" frost
v thorn "[2.25,7.4,0.1,-0.5,2.6]" "[0,2.4,-0.3,0.9,-0.2,0.1]" "-" -
