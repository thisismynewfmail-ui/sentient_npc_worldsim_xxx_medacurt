"""Every line number the document cites, moved from one commit of the preview to another (renumber.py <old> <new> [write])."""
import re, subprocess, sys, difflib, os
REPO = "/home/user/sentient_npc_worldsim_xxx_medacurt"
P = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
old, new = sys.argv[1:3]
def text(c, f):
    for d in ("sentient/hollow/", "sentient/hollow/hive2/", "tests/", "tools/"):
        r = subprocess.run(["git", "-C", REPO, "show", "%s:%s%s" % (c, d, f)], capture_output=True, text=True)
        if r.returncode == 0: return r.stdout.split("\n")
MAPS = {}
def mapped(f, n):
    if f not in MAPS:
        a, b = text(old, f), text(new, f)
        m = {}
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag == "equal":
                for k in range(i2 - i1): m[i1 + k + 1] = j1 + k + 1
        MAPS[f] = m
    return MAPS[f].get(n)
s = open(P, encoding="utf-8").read()
log = []
def move(f, n, where):
    k = mapped(f, n)
    if k is None: log.append("LOST %s:%d  (%s)" % (f, n, where)); return n
    if k != n: log.append("%s:%d -> %d" % (f, n, k))
    return k
# 1. file.py:N, file.py:N-M, file.py:N, M
def r1(m):
    f = m.group(1)
    if text(new, f) is None: return m.group(0)
    return f + ":" + re.sub(r"\d+", lambda x: str(move(f, int(x.group()), m.group(0))), m.group(2))
s = re.sub(r"\b([a-z_0-9]+\.py):(\d+(?:(?:-|, )\d{3,4})*)", r1, s)
# 2. `name` N and `name` (N): the file that has the name on that line in the old commit
FILES = ("economy.py", "cantor.py", "alloc.py", "background.py", "logistics.py", "devices.py", "growth.py", "kindspec.py", "panel.py", "beat2.py", "table.py")
def r2(m):
    nm, n = m.group(2).split(".")[-1], int(m.group(4))
    for f in FILES:
        L = text(old, f)
        if n <= len(L) and re.search(r"\b%s\b" % re.escape(nm), L[n - 1]):
            return m.group(1) + m.group(2) + m.group(3) + str(move(f, n, m.group(0)))
    log.append("?? " + m.group(0)); return m.group(0)
s = re.sub(r"(`)([A-Za-z_][A-Za-z_0-9\.]*)((?:\([^`]*\))?` \(?)(\d{2,4})\b(?! (?:clock|gh|ok|of))", r2, s)
# 3. the bare ones, by hand
for a, n, b in (("the hive's doctrine wants the kind, ", 602, ")"), ("consoler lavage cradle vigil, ", 122, ")"), ("no `mx`, no stop (", 1370, ")"), ("never ends (", 3794, ", cleared nowhere)")):
    k = a + str(n) + b
    if s.count(k) != 1: log.append("BARE not found: " + k); continue
    s = s.replace(k, a + str(move("economy.py", n, k)) + b)
print("\n".join(log))
if "write" in sys.argv:
    open(P + ".new", "w", encoding="utf-8").write(s); os.replace(P + ".new", P); print("written")
