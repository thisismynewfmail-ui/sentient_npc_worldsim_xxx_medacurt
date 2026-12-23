import subprocess,sys,os
P=os.environ["PRIV"]+"/"; f="sentient/hollow/dev_tally.py"; g="web/js/hollow/kind_tally.js"
src={x:open(P+x).read() for x in (f,g)}
M=[("stamp only while turning",f,"        if player_hidden(H.s):\n            note_hidden","        if player_hidden(H.s) and turning(hive, dev, now):\n            note_hidden"),
("no time",f,"f_(r.get(\"t\"), -1e18) <= _proc(dev, \"hid_t\", -1e19)","False"),
("no spot",f,"any(math.dist(p, pos) <= SAME_SPOT for p in _hid_spots(dev))","False"),
("time too wide: every loss hushed for good",f,"f_(r.get(\"t\"), -1e18) <= _proc(dev, \"hid_t\", -1e19)","_proc(dev, \"hid_t\", None) is not None"),
("hush kept when heard",f,'("stray", "calls", "called", "hush")','("stray", "calls", "called")'),
("fields not cleaned",f,"                r[k] = None\n","                pass\n"),
("town back in the line",f,'r["ago"] = r["town"] = None','r["ago"] = None'),
("brackets",f,'w.split(" (")[0] if isinstance(rec.get("deck"), int) else w','w'),
("note without town",f,'r.get("note") or r.get("town")','r.get("note")'),
("off gate",g,"tg || !q[ON] || dev.pw","tg || dev.pw"),]
for n,p,a,b in M[5:]:
    assert src[p].count(a)==1,(n,src[p].count(a))
    open(P+p,"w").write(src[p].replace(a,b))
    r=subprocess.run([sys.executable,"-B","tests/test_hollow_kind.py","--kind","tally"],cwd=P,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"))
    print("CAUGHT" if r.returncode else "SURVIVED",n,[l[:170] for l in r.stdout.splitlines() if l.startswith("FAIL")][:1],flush=True)
    open(P+p,"w").write(src[p])
