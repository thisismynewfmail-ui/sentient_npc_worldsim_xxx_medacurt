"""Repair 3: each new guard of the model turned off in place (restored at the end): the kind's own check that turns red."""
import subprocess, sys, os
C="web/js/hollow/kind_murmur.js"
M=[("no wave at the wall","D.wave(dev, WALL, 3,","0 && D.wave(dev, WALL, 3,"),
("the wave again and again","s.sent = 1; if","s.sent = 0; if"),
("a silent horn sends it","if (s.say > 0 && !(dev.st.cut & 2))","if (!(dev.st.cut & 2))"),
("a cut vein sends it"," && !(dev.st.cut & 2))",")"),
("half a voice as strong","s.say > 0.6 ? 1 : 0.5","1"),
("the drum stands still","v.drumS[0] += 1;",""),
("her words in the hive's colour","hope >= 0.5 ? 1 : 0.25 * hope","0 * hope")]
for name,a,b in M:
    src=open(C).read(); assert src.count(a)==1,(name,src.count(a))
    try:
        open(C,"w").write(src.replace(a,b))
        r=subprocess.run([sys.executable,"-B","tests/test_hollow_kind.py","--kind","murmur","--only","OWN"],capture_output=True,text=True,env=dict(os.environ,FUZZ_SEED="7"))
        red=[l[:170] for l in r.stdout.splitlines() if l.startswith("FAIL OWN")]
        print(("RED   " if red else "GREEN ")+name); [print("      "+l) for l in red]
    finally: open(C,"w").write(src)
