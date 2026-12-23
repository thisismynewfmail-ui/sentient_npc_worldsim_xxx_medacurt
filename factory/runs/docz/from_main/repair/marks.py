"""Every sentence of the merged deltas that carries a repair mark: how much of it stands in the pages (5-word runs)."""
import re, os
R = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/"
D = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-docz/docs/"
docs = " ".join(open(D + p, encoding="utf-8").read() for p in ("hollow.md", "client.md", "testing.md", "README.md"))
norm = lambda t: re.findall(r"[a-z0-9_.]+", re.sub(r"\[repair[^\]]*\]", " ", t.lower()))
W = norm(docs); G = set(tuple(W[i:i + 5]) for i in range(len(W) - 4))
for p in ("wp03", "wp04", "wp05", "wp06", "wp07", "wp08", "wp09", "wp10", "wp10b", "wp11", "wp12", "wp13", "wp14", "wp15", "wp17", "wp18", "wp19", "econz"):
    f = R + p + "/doc_delta.md"
    if not os.path.isfile(f): continue
    t = open(f, encoding="utf-8").read()
    for s in re.split(r"(?<=[.;])\s+(?=[\[A-Z`*(])|\n\n|\n(?=\* )", t):
        if "[repair" not in s.lower(): continue
        w = norm(s)
        g = [tuple(w[i:i + 5]) for i in range(max(0, len(w) - 4))]
        c = sum(1 for x in g if x in G) / max(1, len(g))
        print("%-6s %.2f %s" % (p, c, " ".join(s.split())[:360]))
