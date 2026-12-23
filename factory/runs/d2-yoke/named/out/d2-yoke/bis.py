import subprocess,sys,re
O=sys.argv[1]; T=O+"/bx"; K=T+"/web/js/hollow/kind_yoke.js"; S=open(O+"/z_head/web/js/hollow/kind_yoke.js").read()
def run(name,s):
    open(K,"w").write(s)
    o=subprocess.run(["python3","-B",O+"/tool1200/run.py","--kind","yoke","--tree",T],cwd=T,capture_output=True,text=True).stdout
    m=re.search(r"makes ([\d.]+) bytes",o); print(name,m and m.group(1),flush=True)
V={"held_hy":("else if (held) hy = STAND_SH","else if (0) hy = STAND_SH"),
"u":("u = i ? s.u1 : s.u0,","u = 0.4,"),
"tip":("const tip = TIP_Y + sd * END * s.theta;","const tip = 2.1;"),
"model":("m = D._model(e),","m = null,"),
"k":("const k = m ? Math.min(1, ease * 4) : ease;","const k = ease;"),
"ease":("const car = st.car | 0, ease = 1 - Math.exp(-dt * 6);","const car = st.car | 0, ease = 0.1;"),
"hypot":("sx = Math.sqrt((P0.x - P1.x) * (P0.x - P1.x) + (P0.z - P1.z) * (P0.z - P1.z)) / 2 / HALF0; sy = m.s / PX0;",""),
"sy":("sy = m.s / PX0;",""),
"set":("v.cords.set(i * 2 + j, P0, P1, 0.014, 0.0125);",""),
"mat":("v.bars.setMatrixAt(i, M0);",""),
"compose":("M0.compose(P0, QS[i], S0);","")}
for n,(a,b) in V.items():
    c=S.count(a); 
    if c!=1: print(n,"count",c); continue
    run(n,S.replace(a,b))
