"""Each guard of the repair turned off in a copy: the kind's own check that turns red. Run in the test tree."""
import subprocess, sys, os
P="sentient/hollow/dev_murmur.py"; src=open(P).read()
M=[("the seat time is the capture's","p.update(who=nid, t0=round(t, 3))","p.update(who=nid, t0=round(t - 2400.0, 3))"),
("silence of the hive's making is hers","if self.bars(hive, dev, now, med) or not decks or p.get(\"rest_t\") is not None:","if False:"),
("a cut hall is hers","if self.bars(hive, dev, now, med) or not decks or","if self.bars(hive, dev, now) or"),
("the ambient record ignores the cowl, the rest and the ease","        if self.bars(hive, dev, now, med, eased):\n            return 0.0, 0.0","        if False:\n            return 0.0, 0.0"),
("the last horn written wins","if o.get(\"kind\") == self.kind and any(o.get(\"occ\") or ()):","if o is dev:"),
("eased is not a bar","        if eased:\n            return \"eased\"\n",""),
("asleep she drinks","return \"She cannot swallow now.\" if f_(getattr(n.body, \"consciousness\", 1.0), 1.0) < AWAKE else None","return None"),
("the cut has no lasting effect"," effect=KEY_CUT,",""),
("the picked deck is not shown at once"," | 1 << (arg - 1)","")]
try:
    for name,a,b in M:
        assert src.count(a)==1,(name,src.count(a)); open(P,"w").write(src.replace(a,b))
        r=subprocess.run([sys.executable,"-B","tests/test_hollow_kind.py","--kind","murmur","--only","OWN"],capture_output=True,text=True,env=dict(os.environ,FUZZ_SEED="7"))
        red=[l[:170] for l in r.stdout.splitlines() if l.startswith("FAIL OWN")]
        print(("RED   " if red else "GREEN ")+name); [print("      "+l) for l in red]
finally: open(P,"w").write(src)
