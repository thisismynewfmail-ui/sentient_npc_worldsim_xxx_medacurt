#!/usr/bin/env python3
# mix.py <out>: a web folder to draw = my worktree's web + the branches of A (fp/halls-a), B (fp/halls-b) and ways3 (fp/ways3), each file put together on the branch's own base
# (git merge-file), nothing committed. Env: LIVE=A,B (their worktrees as they stand, not their last commits), NOWAYS=1 (without the racks' part)
import os, re, shutil, subprocess as sp, sys, tempfile
R = "/home/user/sentient_npc_worldsim_xxx_medacurt"; W = R + "/.claude/worktrees"; F = "/tmp/claude-0/s/700943689241/scratchpad/factory"
out = sys.argv[1]; live = (os.environ.get("LIVE") or "").split(",")
def git(*a):
    r = sp.run(["git", "-C", W + "/art-h3", *a], capture_output=True); return r.stdout if r.returncode == 0 else None
rd = lambda p: open(p, "rb").read() if os.path.exists(p) else None
ok = lambda f: sp.run(["node", "--check", out + "/" + f], capture_output=True).returncode == 0
shutil.rmtree(out, ignore_errors=True); shutil.copytree(W + "/art-h3/web", out)
def one_list():     # the hub's list of parts: every branch writes the whole line; here they are put together
    p = out + "/js/hollow/index.js"; s = open(p).read(); L = re.findall(r"^    this\.parts = \[.*\]\.filter\(Boolean\);\n", s, re.M)
    if len(L) > 1:
        names = []
        for l in L:
            for q in re.findall(r"this\.\w+", l[l.index("[") + 1:l.index("]")]):
                if q not in names: names.append(q)
        s = s.replace(L[0], "    this.parts = [" + ", ".join(names) + "].filter(Boolean);\n")
        for l in L[1:]: s = s.replace(l, "", 1)
        open(p, "w").write(s)
for who, br, tree in (("A", "fp/halls-a", W + "/art-h1"), ("B", "fp/halls-b", W + "/art-h2"), ("ways3", "fp/ways3", None)):
    if who == "ways3" and os.environ.get("NOWAYS"): continue
    base = git("merge-base", br, "HEAD").decode().strip()
    for f in git("diff", "--name-only", base, br, "--", "web").decode().split():
        g = f[4:]; p = out + "/" + g; b = git("show", base + ":" + f); t = rd(tree + "/" + f) if who in live and tree else git("show", br + ":" + f)
        if t is None or g == "js/hollow/halls_great.js" or g == "js/hollow/halls_bones.js": continue
        if b is None or not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(t); continue
        with tempfile.TemporaryDirectory(dir=F + "/tmp") as d:
            open(d + "/b", "wb").write(b); open(d + "/t", "wb").write(t); r = sp.run(["git", "merge-file", "-p", p, d + "/b", d + "/t"], capture_output=True)
            if r.returncode != 0: r = sp.run(["git", "merge-file", "-p", "--union", p, d + "/b", d + "/t"], capture_output=True); (g.endswith("index.js") or print("mix: both kept in", g, "(" + who + ")"))
            open(p, "wb").write(r.stdout)
    one_list()
# (until decks.js hands the plan's ways on: B's mask asks P.ways)
p = out + "/js/hollow/decks.js"; s = open(p).read(); K = "runs: [], stations: [], tanks: [], buds: [], v: 0 };"
if "P.ways" not in s and s.count(K) == 1: open(p, "w").write(s.replace(K, K + "\n  if (Array.isArray(m.ways)) P.ways = m.ways;"))
for f in ("index", "bmat", "decks", "halls", "halls_core", "halls_rooms", "halls_great"):
    if not ok("js/hollow/" + f + ".js"): print("mix:", f, "does not parse")
