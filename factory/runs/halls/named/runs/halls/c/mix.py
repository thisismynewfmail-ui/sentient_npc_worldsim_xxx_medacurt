#!/usr/bin/env python3
# mix.py <out>: a web folder to draw = my worktree's web (base N) + A's surfaces and mood (their last snapshot out/halls-a/web_s*) + B's hub part, core, rooms (art-h2 as it stands;
# the last good ones when it is between two states) + the racks of ways3 (branch fp/ways3), each file put together on its own base (git merge-file), nothing committed.
# Env: AWEB, B (folders), NOWAYS=1 (without the racks' part), KEEP=1 (remember B's files as the last good ones)
import os, re, shutil, subprocess as sp, sys, glob, tempfile
R = "/home/user/sentient_npc_worldsim_xxx_medacurt"; W = R + "/.claude/worktrees"; F = "/tmp/claude-0/s/700943689241/scratchpad/factory"
N, OLD = "90af7d5a", "f43b66c8"; out = sys.argv[1]; good = F + "/out/halls-c/b_good"
snaps = sorted(glob.glob(F + "/out/halls-a/web_s*/web"), key=lambda p: int(re.search(r"web_s(\d+)", p).group(1)))
A = os.environ.get("AWEB") or snaps[-1]; B = os.environ.get("B") or W + "/art-h2/web"
def git(*a, ok=False):
    r = sp.run(["git", "-C", R, *a], capture_output=True); return r.stdout if r.returncode == 0 or ok else None
shutil.rmtree(out, ignore_errors=True); shutil.copytree(W + "/art-h3/web", out)
def merge(f, base, theirs, who):
    p = out + "/" + f
    if theirs is None: return
    if base is None or not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(theirs); return
    if base == theirs: return
    with tempfile.TemporaryDirectory(dir=F + "/tmp") as t:
        open(t + "/b", "wb").write(base); open(t + "/t", "wb").write(theirs)
        r = sp.run(["git", "merge-file", "-p", p, t + "/b", t + "/t"], capture_output=True)
        if r.returncode != 0:
            r = sp.run(["git", "merge-file", "-p", "--union", p, t + "/b", t + "/t"], capture_output=True); print("mix: both kept in", f, "(" + who + ")")
        open(p, "wb").write(r.stdout)
rd = lambda p: open(p, "rb").read() if os.path.exists(p) else None
for f in "js/entities.js js/glow.js js/mesher_worker.js js/person.js js/textures.js js/world.js js/hollow/mood.js js/hollow/bmat.js js/hollow/index.js".split(): merge(f, git("show", OLD + ":web/" + f), rd(A + "/" + f), "A")
keep = {f: rd(out + "/" + f) for f in ("js/hollow/bmat.js", "js/hollow/index.js")}
mine = lambda f: subprocess_ok(["node", "--check", out + "/" + f])
def subprocess_ok(c): return sp.run(c, capture_output=True).returncode == 0
def part(d):
    for f, v in keep.items(): open(out + "/" + f, "wb").write(v)
    for f in ("js/hollow/halls.js", "js/hollow/halls_core.js", "js/hollow/halls_rooms.js"): open(out + "/" + f, "wb").write(rd(d + "/" + f))
    for f in ("js/hollow/bmat.js", "js/hollow/index.js"): merge(f, git("show", N + ":web/" + f), rd(d + "/" + f), "B")
    p = out + "/js/hollow/index.js"; s = open(p).read(); L = re.findall(r"^    this\.parts = \[.*\]\.filter\(Boolean\);\n", s, re.M)
    if len(L) > 1:
        names = []
        for l in L:
            for q in re.findall(r"this\.\w+", l[l.index("[") + 1:l.index("]")]):
                if q not in names: names.append(q)
        s = s.replace(L[0], "    this.parts = [" + ", ".join(names) + "].filter(Boolean);\n")
        for l in L[1:]: s = s.replace(l, "", 1)
        open(p, "w").write(s)
    return all(mine(f) for f in ("js/hollow/halls.js", "js/hollow/halls_core.js", "js/hollow/halls_rooms.js", "js/hollow/bmat.js", "js/hollow/index.js"))
if not part(B): print("mix: B's files are between two states, I take the last good ones"); part(good)
elif os.environ.get("KEEP"):
    for f in ("js/hollow/halls.js", "js/hollow/halls_core.js", "js/hollow/halls_rooms.js", "js/hollow/bmat.js", "js/hollow/index.js"): os.makedirs(os.path.dirname(good + "/" + f), exist_ok=True); shutil.copy(B + "/" + f, good + "/" + f)
if not os.environ.get("NOWAYS"):
    b0 = git("merge-base", N, "fp/ways3").decode().strip()
    for f in ("js/hollow/ways.js", "js/hollow/ways_math.js", "js/hollow/vessels.js"):
        v = git("show", "fp/ways3:web/" + f)
        if v: open(out + "/" + f, "wb").write(v)
    s0 = rd(out + "/js/hollow/index.js"); merge("js/hollow/index.js", git("show", b0 + ":web/js/hollow/index.js"), git("show", "fp/ways3:web/js/hollow/index.js"), "ways3")
    p = out + "/js/hollow/index.js"; s = open(p).read(); L = re.findall(r"^    this\.parts = \[.*\]\.filter\(Boolean\);\n", s, re.M)
    if len(L) > 1:
        names = []
        for l in L:
            for q in re.findall(r"this\.\w+", l[l.index("[") + 1:l.index("]")]):
                if q not in names: names.append(q)
        s = s.replace(L[0], "    this.parts = [" + ", ".join(names) + "].filter(Boolean);\n")
        for l in L[1:]: s = s.replace(l, "", 1)
        open(p, "w").write(s)
    if not mine("js/hollow/index.js"): print("mix: ways3's hook does not fit yet"); open(p, "wb").write(s0)
# (until decks.js hands the plan's ways on: B's mask asks P.ways)
p = out + "/js/hollow/decks.js"; s = open(p).read()
if "P.ways" not in s and s.count("runs: [], stations: [], tanks: [], buds: [], v: 0 };") == 1: open(p, "w").write(s.replace("runs: [], stations: [], tanks: [], buds: [], v: 0 };", "runs: [], stations: [], tanks: [], buds: [], v: 0 };\n  if (Array.isArray(m.ways)) P.ways = m.ways;"))
shutil.copy(W + "/art-h3/web/js/hollow/halls_great.js", out + "/js/hollow/halls_great.js")
