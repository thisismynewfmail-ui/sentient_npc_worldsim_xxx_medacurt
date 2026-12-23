"""The drafts laid over my own copy of factory-next (runs/d1-galvanic/tree), with the runner's library in tests/kinds."""
import os, shutil, sys
R = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(R, "draft")
T = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, "tree")
for d, _, fs in os.walk(D):
    for f in fs:
        if not f.endswith(".pyc"):
            shutil.copyfile(os.path.join(d, f), os.path.join(T, os.path.relpath(os.path.join(d, f), D)))
if "tree" in os.path.basename(T):                 # (in my own copy it is live: the gates look at live kinds)
    p = os.path.join(T, "sentient/hollow/kspec/galvanic.py"); s = open(p).read(); open(p, "w").write(s.replace("live=False", "live=True"))
