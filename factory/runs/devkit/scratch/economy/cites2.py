"""Every scratch proof and every demo file the document names exists; every `ECO.x`/`LG.x`/`CANTOR.x`/`BG.x` it names is there; no forbidden words."""
import re, os, sys
sys.path[:0] = ["/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next", "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next/tests"]
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit"
doc = open(D + "/03_economy.md", encoding="utf-8").read()
for f in sorted(set(re.findall(r"\bv_[a-z0-9_]+\.py", doc))): print(f, os.path.exists(D + "/scratch/economy/" + f))
from sentient.hollow import economy as ECO, logistics as LG, cantor as CANTOR, background as BG, alloc, devices, growth, kindspec, panel
for m, mod in (("ECO", ECO), ("LG", LG), ("CANTOR", CANTOR), ("BG", BG), ("alloc", alloc), ("devices", devices), ("growth", growth)):
    names = sorted(set(re.findall(r"\b%s\.([A-Za-z_]+)" % m, doc)))
    print(m, {n: hasattr(mod, n) for n in names if not hasattr(mod, n)} or "all %d there" % len(names), [n for n in names if not hasattr(mod, n)])
bad = re.findall(r"(?i)\b(claude|opus|sonnet|haiku|fable|anthropic|gpt|@gmail|@[a-z]+\.com)\b", doc)
print("forbidden words:", bad)
print("unverified marks:", [l[:120] for l in doc.split("\n") if "unverified" in l])
print(len(doc.split("\n")), "lines;", len(doc), "chars; longest", max(map(len, doc.split("\n"))))
