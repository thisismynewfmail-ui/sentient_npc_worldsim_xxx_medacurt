import subprocess,sys,os
f="sentient/hollow/dev_mindseye.py"; o=open(f).read()
M={"slate spare":("        self._spare(dev)\n        tray[\"designs\"]","        tray[\"designs\"]"),
"worn stop":('p["worn"] = 1 if e < WORN','p["worn"] = 0 if e < WORN'),
"false flaw kept":('if pr.get("false"):   ','if False:   '),
"bent laid to her":('by = pr["bent"] if isinstance(pr.get("bent"), str) else nid','by = nid'),
"free_t floored (the fix)":('round(now + self.quiet_left(dev, now) + max(0.0, left) / pace * GH, 3)','now + self.quiet_left(dev, now) + max(0.0, left) / pace * GH')}
try:
  for n,(a,b) in M.items():
    assert o.count(a)==1,(n,o.count(a)); open(f,"w").write(o.replace(a,b))
    r=subprocess.run([sys.executable,"-B","tests/test_hollow_kind.py","--kind","mindseye","--only","OWN"],capture_output=True,text=True)
    print("##",n,r.returncode,[l[:170] for l in r.stdout.splitlines() if l.startswith("FAIL")][:4],r.stderr[-200:])
    if "fix" in n: print(subprocess.run([sys.executable,"-B",os.environ["Q3"]],capture_output=True,text=True).stdout[-260:])
finally: open(f,"w").write(o)
