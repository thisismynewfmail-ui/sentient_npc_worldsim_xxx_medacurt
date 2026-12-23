import subprocess,os,sys
R=os.getcwd()
M=[("sentient/hollow/panel.py","return 4 if tone <= 1 and _sleeps(c) else tone","return 4 if tone == 0 and _sleeps(c) else tone"),
("sentient/hollow/panel.py","return 4 if tone <= 1 and _sleeps(c) else tone","return 4 if _sleeps(c) else tone"),
("sentient/hollow/panel.py","return CM._spec(kd, m if m and CM._hm(kd, m) == sign else sign)[3] <= 0.05","return True"),
("sentient/hollow/panel.py",'if sign not in ("doze", "dream") and (sign or not m):','if sign not in ("doze",):'),
("sentient/hollow/panel.py",'            and not arg_check(_args_now(cp, vb), e.wd["arg"])[0]:','            and False:'),
("sentient/hollow/panel.py","return VALUES_MS + VALUES_MS_PLACE * max(0, int(places or 0) - VALUES_PLACES)","return 10.0"),
("sentient/hollow/panel_math.py","        t = v * p + 0.5\n","        t = v * p + 0.49999\n"),
("tests/test_hollow_panel_kind.py","for v in sorted(set(his) | set(mine)) if","for v in sorted(set(his)) if"),
("tests/test_hollow_panel_kind.py",'elif cls(v) == "release" or v.startswith("dial.") or not said:','elif not said:'),
("tests/test_hollow_panel_kind.py","        if fill:\n            seat(W)\n",""),
]
for i,(f,a,b) in enumerate(M):
    t=open(f).read(); assert t.count(a)==1,(i,t.count(a))
    open(f,"w").write(t.replace(a,b))
    out=[]
    for s in (["tests/test_hollow_panel_ground.py"],["tests/test_hollow_panel_math.py"]) if "math" in f else (["tests/test_hollow_panel_ground.py"],):
        p=subprocess.run([sys.executable,"-B"]+s,capture_output=True,text=True); fl=[l[:200] for l in p.stdout.splitlines() if l.startswith("FAIL")]
        out.append((p.returncode,len(fl),fl[:1]))
    open(f,"w").write(t); print(i,b[:60].strip(),out,flush=True)
