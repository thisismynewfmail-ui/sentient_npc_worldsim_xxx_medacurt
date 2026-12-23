"""Move the line numbers 05_client.md cites from one commit to another: python3 -B remap.py <old> <new> [--write]"""
import difflib, re, subprocess, sys
P = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
T = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/05_client.md"
old, new, write = sys.argv[1], sys.argv[2], "--write" in sys.argv
H = "web/js/hollow/"
M = {"dev": H + "devices.js", "index": H + "index.js", "common": H + "kinds_common.js", "fx": H + "fx.js", "bmat": H + "bmat.js", "biomech": H + "biomech.js", "chores": H + "chores.js",
     "decks": H + "decks.js", "standins": H + "standins.js", "widgets": H + "widgets.js", "panel_math": H + "panel_math.js", "conduits": H + "conduits.js", "person": "web/js/person.js",
     "tests/test_hollow_factory_client.py": "tests/test_hollow_factory_client.py"}
show = lambda c, f: subprocess.run(["git", "-C", P, "show", "%s:%s" % (c, f)], capture_output=True, text=True).stdout.split("\n")
maps = {}
def mp(f):
    if f not in maps:
        a, b = show(old, f), show(new, f); m = {}
        for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
            for k in range(n): m[i + k + 1] = j + k + 1
        maps[f] = (m, a, b)
    return maps[f]
s = open(T, encoding="utf-8").read(); out = []
pat = re.compile(r"(?<![\w/.])(dev|devices\.js|index|common|fx|bmat|biomech|chores|decks|standins|widgets|panel_math|conduits|person)(?:\.js)?([: ])((?:\d{2,4})(?:-\d{2,4})?(?:, ?\d{3,4}(?:-\d{2,4})?)*)")
def sub(m):
    k = m.group(1).replace("devices.js", "dev"); f = M[k]; mm, a, b = mp(f)
    def one(x):
        n = int(x.group(0))
        if a == b or n > len(a): return x.group(0)
        if n in mm: return str(mm[n])
        out.append("LOST %s:%d  %s" % (k, n, a[n - 1].strip()[:110])); return x.group(0)
    r = re.sub(r"\d{2,4}", one, m.group(3))
    if r != m.group(3): out.append("%s:%s -> %s" % (k, m.group(3), r))
    return m.group(0)[:len(m.group(0)) - len(m.group(3))] + r
t = pat.sub(sub, s)
print("\n".join(out))
if write: open(T, "w", encoding="utf-8").write(t); print("written")
