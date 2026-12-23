"""Every name `:line` of the section against the code: prints the ones whose line does not hold the name."""
import re, os
W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next/"
H = W + "sentient/hollow/"
txt = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/01_server.md").read()
L = {}
def lines(p):
    if p not in L: L[p] = open(p).read().split("\n")
    return L[p]
where = [H + f for f in ("devices.py", "kindspec.py", "economy.py", "dev_cradle.py", "panel.py", "cantor.py", "ambient.py", "growth.py", "manager.py", "hive_gen2.py", "logistics.py", "dev_basic.py", "__init__.py")] + [W + "tests/test_hollow_registry.py", W + "tests/hollowstand.py"]
good = bad = 0
for m in re.finditer(r"`([A-Za-z_\.]+)(?:\([^`]*\))?`?[^`\n|]{0,24}?\(?(?:`?([a-z_0-9/]+\.(?:py|js))|\b(panel|economy|cantor|ambient|growth|dev_cradle|registry|kindspec|devices)\b)? ?:(\d{2,4})\b", txt):
    name, f, mod, n = m.group(1).split(".")[-1], m.group(2), m.group(3), int(m.group(4))
    if f: cand = [p for p in where if p.endswith("/" + f)] or [W + "sentient/" + f, W + "web/js/hollow/" + f]
    elif mod: cand = [p for p in where if p.endswith(mod + ".py")]
    else: cand = where
    cand = [c for c in cand if os.path.exists(c)]
    hit = [os.path.basename(c) for c in cand if n <= len(lines(c)) and any(name in x for x in lines(c)[max(0, n - 2):n + 1])]
    if hit: good += 1
    else: bad += 1; print("?", repr(m.group(0))[:110], "->", [(os.path.basename(c), lines(c)[n - 1].strip()[:70]) for c in cand if n <= len(lines(c))][:2])
print(good, "hold,", bad, "to look at")
