"""02_panel.src.md -> 02_panel.md: @@a-b@@ = those lines of demo/panel/dev_demo.py, taken out of their common indent (verbatim otherwise)."""
import re, textwrap, os
DK = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit"
demo = open(DK + "/demo/panel/dev_demo.py", encoding="utf-8").read().split("\n")
def block(m):
    a, b = int(m.group(1)), int(m.group(2))
    return textwrap.dedent("\n".join(demo[a - 1:b])).rstrip("\n")
src = open(DK + "/scratch/panel/02_panel.src.md", encoding="utf-8").read()
out = re.sub(r"@@(\d+)-(\d+)@@", block, src)
open(DK + "/02_panel.md", "w", encoding="utf-8").write(out)
L = out.split("\n")
print(len(L), "lines", len(out), "bytes; longest", max(map(len, L)))
