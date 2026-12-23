# mutations of repair 2's guards: which checks notice
import subprocess,sys,os
f="sentient/hollow/dev_mindseye.py"; o=open(f).read()
j="web/js/hollow/kind_mindseye.js"; oj=open(j).read()
M=[("round free_t + no blocked-now",[(" H.now() if self.blocked(hive, dev) else None"," None"),("p[\"free_t\"] = now + self.quiet_left(dev, now) + max(0.0, left) / pace * GH","p[\"free_t\"] = round(now + self.quiet_left(dev, now) + max(0.0, left) / pace * GH, 3)")]),
("spent only by till",[("t = [x for x in (P.end_of(H.s.npcs.active.get(nid), H.s.npcs.index.get(nid)), num","t = [x for x in (None, num")]),
("settle pays",[('dev["pend"] = {"tools": 0.0 if f_((dev.get("proc") or {}).get("ref")) > 0 else ASKS}','dev.pop("pend", None)')]),
("draw free",[('ECO.draw(hive, "tools", max(0.0, q - ref))','pass')]),
("vals not spent",[("bool(nid and p[\"worn\"]), self.spent(H, dev, now)","bool(nid and p[\"worn\"]), False")]),
("lamp not spent",[(' or self.spent(H, dev, H.now())) else None',') else None')]),
("no scarce cap",[(", self._tools(hive, pr) / rate)",")")])]
try:
  for n,e in M:
    s=o
    for a,b in e:
        assert s.count(a)==1,(n,a,s.count(a)); s=s.replace(a,b)
    open(f,"w").write(s)
    r=subprocess.run([sys.executable,"-B","tests/test_hollow_kind.py","--kind","mindseye","--only","OWN"],capture_output=True,text=True)
    print("##",n,r.returncode,[l[:150] for l in r.stdout.splitlines() if l.startswith("FAIL")][:3],r.stderr[-200:])
finally: open(f,"w").write(o)
