import subprocess, difflib, sys
REPO = "/home/user/sentient_npc_worldsim_xxx_medacurt"
old, new = sys.argv[1:3]
def text(c, f): return subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (c, f)], capture_output=True, text=True).stdout.split("\n")
H = "sentient/hollow/"
P = {H+"economy.py": (1102, 1109, 2411, 2416, 2535, 3794, 2655, 2718, 695, 706, 889, 935, 1370, 1390, 2425, 2476, 2104, 2107), H+"cantor.py": (1153,), H+"alloc.py": (1199, 1706, 2407), H+"panel.py": (4007,), H+"dev_frame.py": (358, 361, 448), "tests/test_hollow_economy.py": (98,)}
for f, ns in P.items():
    a, b = text(old, f), text(new, f); m = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2-i1): m[i1+k+1] = j1+k+1
    for n in ns:
        k = m.get(n); print("%-30s %5d -> %-5s | %s" % (f, n, k, (b[k-1] if k else "LOST").strip()[:140]))
