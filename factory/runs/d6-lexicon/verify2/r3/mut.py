import subprocess,sys,os
T=sys.argv[1]; D=T+"/sentient/hollow/dev_lexicon.py"; J=T+"/web/js/hollow/kind_lexicon.js"
fix=('    return s[4:] if s.startswith("npc ") else s\n','    for a in ("npc ", "the ", "an ", "a "):\n        if s.startswith(a):\n            s = s[len(a):]\n    return s\n')
M=[("fix only",D,None,None),
("salt hour",D,' and now - f_(pr.get("salted_t"), -1e9) >= GH',''),
("awake",D,'return not (isinstance(ah, dict) and ah.get("ease")) and not (n is not None and n.body.unconscious)','return True'),
("water when",D,'NO_SWALLOW if c.n is not None and c.n.body.unconscious else None','None'),
("mute",D,'mute = _draw(dev, num, "|mute") < f_(pr.get("mute"))','mute = False'),
("stores",D,'"stores" if c == "product" else "kept"','"bait" if c == "product" else "kept"'),
("best",D,'if true >= BEST_SHARE * asked and true >= BEST_MIN:','if True:'),
("second alike",J,' || (it && v.rt >= 0 && s.slide >= 1 && rt < 0)',''),
("ask",J,'h && h.ask === 0 ? 0 : 1','1'),
("clue",J,'told = clue[j] | 0','told = GUL.length'),
("jam tray",J,'(jam ? 0.5 : v.rt','(v.rt')]
od,oj=open(D).read(),open(J).read(); assert od.count(fix[0])==1
for n,p,a,b in M:
    d,j=od.replace(*fix),oj
    if a:
        s=d if p==D else j; assert s.count(a)==1,(n,s.count(a)); s=s.replace(a,b)
        if p==D: d=s
        else: j=s
    open(D,"w").write(d); open(J,"w").write(j)
    r=subprocess.run([sys.executable,"-B","tests/test_hollow_kind.py","--kind","lexicon"],cwd=T,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"))
    print(n,"rc",r.returncode,[l[:170] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")][:3],flush=True)
open(D,"w").write(od); open(J,"w").write(oj)
