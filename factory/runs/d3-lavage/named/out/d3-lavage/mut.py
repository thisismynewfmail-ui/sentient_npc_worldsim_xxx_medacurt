import subprocess,sys,os
S=os.path.dirname(os.path.abspath(__file__))+"/mut"
D="sentient/hollow/dev_lavage.py"; J="web/js/hollow/kind_lavage.js"
M=[("last steps not walked",D,"        self._last_steps(H, hive, dev, slot, nid)\n",""),
("pass past the last arch not counted",D,"if w.get(\"out\") is None and self.arch_at(dev, self.along(dev, slot)) < 0:","if False:"),
("short lane aside to both sides",D,"        s = -1.0 if short else s\n",""),
("height by the share of the way",D,"0.0, cls.height(x, back)","0.0, FLOOR * (1.0 - k)"),
("aside height by the share",D,"cls.height(OUT_X * k, -off)","FLOOR * (1.0 - k)"),
("long lever back in the way",J,"[0.96, 0.66, -0.92], LEVER.long]","[0.7, 0.66, 0.45], [0.66, 0.82, 0.5]]"),
("short lever back in the way",J,"[1.69, 0.62, -0.66], LEVER.short]","[0.66, 0.62, 0.45], [0.66, 0.82, 0.4]]")]
for n,f,a,b in M:
    p=S+"/"+f; s=open(p).read(); assert s.count(a)==1,(n,s.count(a))
    open(p,"w").write(s.replace(a,b))
    r=subprocess.run([sys.executable,"-B","tests/test_hollow_kind.py","--kind","lavage","--only","OWN"],cwd=S,capture_output=True,text=True)
    open(p,"w").write(s)
    print("==",n,"RED" if r.returncode else "GREEN!!"); print("\n".join("   "+l[:170] for l in r.stdout.splitlines() if l.startswith("FAIL"))[:600])
