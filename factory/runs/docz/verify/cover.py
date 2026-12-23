"""Independent coverage: every sentence of a delta's fenced (or quoted) new text -> is it in the four pages word for word (whitespace-normalised)?"""
import re, sys
W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-docz/"
docs = {n: open(W + "docs/" + n, encoding="utf-8").read() for n in ("hollow.md", "client.md", "testing.md", "README.md")}
def norm(s):
    s = re.sub(r"^\s*[*>-]\s+", "", s, flags=re.M)
    s = s.replace("**", "")
    return re.sub(r"\s+", " ", s).strip()
D = {k: norm(v) for k, v in docs.items()}
ALL = " ".join(D.values())
def sentences(t):
    t = norm(t)
    # split at sentence ends, semicolons, table cells
    parts = re.split(r"(?<=[.;:])\s+(?=[A-Z`(*\"'a-z0-9])|\s\|\s|\|", t)
    return [p.strip(" |") for p in parts if len(p.strip(" |")) > 12]
for f in sys.argv[1:]:
    txt = open(f, encoding="utf-8").read()
    blocks = re.findall(r"^(```+)[a-z]*\n(.*?)^\1", txt, flags=re.S | re.M)
    body = "\n\n".join(b for _, b in blocks) if blocks else txt
    if "--all" in sys.argv: body = txt
    miss = [s for s in sentences(body) if s not in ALL]
    tot = len(sentences(body))
    print("=" * 20, f.split("runs/")[-1], "sentences", tot, "missing", len(miss))
    for m in miss: print("  -", m[:600])
