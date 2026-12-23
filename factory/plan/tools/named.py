#!/usr/bin/env python3
"""named.py save <id>... | restore - the small text files (trial patches, probes, a checker's notes) that lie outside the report folders (out/, tmp/, runs/<id>-rv/ ...) but that a package's notes name.
save: copies them to runs/<id>/named/<the same path> (runs on every save, from save_edits.sh); restore: puts them back where the notes say they are, never over a file that is there (recover.sh, recover_main.sh).
Without it a successor on a new container reads "the tried patch is out/wp13-rv/r2/fix/1.patch" and finds nothing.  Pictures, worlds, logs folders and staged copies of the game are left out: they can be made again."""
import filecmp, glob, json, os, re, shutil, sys
S = os.environ.get("S", "/tmp/claude-0/s/700943689241/scratchpad"); F = S + "/factory"
TEXT = re.compile(r"\.(md|jsonl?|txt|patch|diff|py|mjs|cjs|js|sh|csv|cc|css|html|glsl|frag|vert|out|log)$")
SKIP = {"web", "node_modules", "sentient", "docs", "tests", ".git", "__pycache__", "logs", "named", "other_trees"}
FILE, DIR, DIR_N, ALL = 200_000, 250_000, 50, 2_500_000       # one file; what is taken of a folder that a note names (the shallowest first); one package (the files named themselves come first)
PRIVATE = ("robotics" + "co").encode()
TOK = re.compile(r"(?:/tmp/claude-0/s/\d+/scratchpad/factory/|(?<![\w/.-])\$?\{?F\}?/|(?<![\w/.-]))((?:runs|out|tmp)/[A-Za-z0-9_][A-Za-z0-9_./+-]*[A-Za-z0-9_])")
def good(p):
    try:
        if not TEXT.search(p) or os.path.islink(p) or os.path.getsize(p) > FILE: return False
        b = open(p, "rb").read()
        return b"\0" not in b[:4096] and PRIVATE not in b
    except OSError: return False
def notes(d):
    for a, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x not in SKIP and a[len(d):].count("/") < 2]
        for x in fs:
            if re.search(r"\.(md|json|txt)$", x) and os.path.getsize(f"{a}/{x}") < 3_000_000: yield f"{a}/{x}"
def over(i):
    """nobody goes on with it: in the trunk, closed, or passed"""
    try: st = json.load(open(f"{F}/runs/{i}/stage.json"))
    except (OSError, ValueError): st = {}
    try: closed = json.load(open(f"{F}/plan/cloud/closed.json"))
    except (OSError, ValueError): closed = {}
    return i in closed or st.get("now") in ("in the trunk", "finished")
def save(i):
    d = f"{F}/runs/{i}"; got, direct, left = {}, set(), 0
    if not os.path.isdir(d) or over(i): return
    names = set()
    for p in notes(d): names.update(TOK.findall(open(p, errors="replace").read()))
    for m in sorted(names):
        q = f"{F}/{m}"
        if m.startswith(f"runs/{i}/") and (m.count("/") < 3 or os.path.exists(f"{F}/farm_packages.txt")): continue      # (in the save already)
        if os.path.isfile(q):
            if good(q): got[m] = os.path.getsize(q); direct.add(m)
        elif os.path.isdir(q) and m.count("/") >= 1:
            fs = []
            for a, ds, xs in os.walk(q):
                ds[:] = [x for x in ds if x not in SKIP]
                fs += [f"{a}/{x}" for x in xs if TEXT.search(x)]
                if len(fs) > 4000: break
            n = z = 0
            for p in sorted(fs, key=lambda p: (p.count("/"), p)):
                if n >= DIR_N or z >= DIR: left += 1; continue
                if good(p): got[os.path.relpath(p, F)] = os.path.getsize(p); n += 1; z += os.path.getsize(p)
    n = z = new = 0
    for m, k in sorted(got.items(), key=lambda r: (r[0] not in direct, r[0].count("/"), r[1])):
        if z + k > ALL: left += 1; continue
        n += 1; z += k; t = f"{d}/named/{m}"
        if os.path.exists(t) and filecmp.cmp(f"{F}/{m}", t, shallow=False): continue
        os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copyfile(f"{F}/{m}", t); new += 1
    if n: print(f"{i}: {n} files its notes name are kept beside it, {z // 1024} KB, {new} new" + (f"; {left} further text files in large folders left out" if left else ""))
def restore():
    n = 0
    for d in glob.glob(f"{F}/runs/*/named") + glob.glob(f"{F}/runs/agents/*/named"):
        for a, _, fs in os.walk(d):
            for x in fs:
                p = f"{a}/{x}"; t = f"{F}/{os.path.relpath(p, d)}"
                if not os.path.exists(t): os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copyfile(p, t); n += 1
    print(f"{n} files that the notes name are back in their places")
if sys.argv[1:2] == ["restore"]: restore()
else:
    ids = sys.argv[2:]
    if not os.path.exists(f"{F}/farm_packages.txt"): ids += ["agents/" + os.path.basename(p) for p in glob.glob(f"{F}/runs/agents/*")] + ["halls"]      # (the main machine's direct agents)
    for i in dict.fromkeys(ids): save(i)
