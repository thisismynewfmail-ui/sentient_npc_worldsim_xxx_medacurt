import re, sys, os, collections
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/design/"
FILES = ["selection.md", "selection.json", "layout.md", "economy_minds.md", "controls.md", "controls.json", "client_arch.md", "integration.md"]
terms = sys.argv[1].split(",")
ctx = int(sys.argv[2]) if len(sys.argv) > 2 else 0
show = sys.argv[3] if len(sys.argv) > 3 else "count"
pat = re.compile(r"(?<![a-z])(" + "|".join(terms) + r")", re.I)
for f in FILES:
    lines = open(D + f, encoding="utf-8").read().split("\n")
    cnt = collections.Counter()
    head = ""
    for i, l in enumerate(lines):
        if l.startswith("#"):
            head = l[:80]
        for m in pat.finditer(l):
            w = re.match(r"[A-Za-z_\-]+", l[m.start():]).group(0).lower()
            cnt[w] += 1
            if show == "show":
                s = max(0, m.start() - ctx); e = min(len(l), m.end() + ctx)
                print("%s:%d [%s] ...%s..." % (f, i + 1, head[:50], l[s:e].replace("\n", " ")))
    if show == "count":
        print(f, dict(cnt.most_common(40)))
