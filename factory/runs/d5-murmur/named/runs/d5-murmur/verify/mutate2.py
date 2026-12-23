"""Repair 2: each new guard turned off in place (restored at the end): the kind's own check that turns red."""
import subprocess, sys, os
S="sentient/hollow/dev_murmur.py"; C="web/js/hollow/kind_murmur.js"
M=[(S,"far, a failing woman is worked",'        if sm.get("failing"):\n            self.let_be(','        if False:\n            self.let_be('),
(S,"let be, unrest is hers","p.update(on=0, t0=round(now, 3))\n        dev","p.update(on=0)\n        dev"),
(S,"let be, a rest gives nothing",'        if p["rest_t"] is not None:\n            t1','        if False:\n            t1'),
(S,"her stop is no bar",'            return "worn"','            pass'),
(S,"her hours done is no bar",'            return "done"','            pass'),
(S,"a worn voice cannot be rested",'self.barred(H, hive, dev, now) == "worn" or ',''),
(C,"the far lights are always lit","(d.occ && d.occ[0])","true"),
(C,"a sleeping model's last word is believed"," && d.tierN < 2",""),
(C,"switched off they glow","d.st.on === false ? 0 : 1","1")]
for f,name,a,b in M:
    src=open(f).read(); assert src.count(a)==1,(name,src.count(a))
    try:
        open(f,"w").write(src.replace(a,b))
        r=subprocess.run([sys.executable,"-B","tests/test_hollow_kind.py","--kind","murmur","--only","OWN"],capture_output=True,text=True,env=dict(os.environ,FUZZ_SEED="7"))
        red=[l[:170] for l in r.stdout.splitlines() if l.startswith("FAIL OWN")]
        print(("RED   " if red else "GREEN ")+name); [print("      "+l) for l in red]
    finally: open(f,"w").write(src)
