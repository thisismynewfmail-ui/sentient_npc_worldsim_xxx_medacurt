"""The drafts laid over my own copy of the tree (runs/d1-galvanic/tree): galvanic as the 15th kind there (block 485)."""
import os, re, shutil
R = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(R, "tree"); D = os.path.join(R, "draft")
for d, _, fs in os.walk(D):
    for f in fs:
        if f.endswith(".pyc"): continue
        src = os.path.join(d, f); dst = os.path.join(T, os.path.relpath(src, D))
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
p = os.path.join(T, "sentient/hollow/kspec/galvanic.py"); s = open(p).read().replace('"id": 507', '"id": 485'); open(p, "w").write(s)
def once(path, mark, old, new):
    p = os.path.join(T, path); s = open(p).read()
    if mark not in s:
        assert old in s, (path, old); open(p, "w").write(s.replace(old, new, 1))
once("sentient/hollow/kspec/__init__.py", '"galvanic"', '"rest", "nexus")', '"rest", "nexus", "galvanic")')
if os.path.exists(os.path.join(D, "sentient/hollow/klines/galvanic.py")):
    once("sentient/hollow/klines/__init__.py", '"galvanic"', "KINDS = ()", 'KINDS = ("galvanic",)')
once("sentient/world/blocks.py", '"galvanic"', '    ("nexus",   "Cantor\'s Dais",           "carpet", (93, 255, 138),  9),\n',
     '    ("nexus",   "Cantor\'s Dais",           "carpet", (93, 255, 138),  9),\n    ("galvanic", "Galvanic String", "stool", (40, 60, 50), 5),\n')
