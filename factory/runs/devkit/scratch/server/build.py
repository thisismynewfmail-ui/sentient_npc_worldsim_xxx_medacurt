"""01_server.md from its three parts and the demo's own files (the code in the text is the code that ran)."""
import ast, re, sys
B = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/"
S, DEMO = B + "scratch/server/", B + "demo/server/"
row = open(DEMO + "kspec_demo.py").read().strip()
src = open(DEMO + "dev_demo.py").read()
lines = src.split("\n")
tree = ast.parse(src)
cls = next(x for x in tree.body if isinstance(x, ast.ClassDef))
DROP = ("fill", "yield_of", "hours", "scores", "body_text", "snap", "vals", "vitals", "exposure", "restart")
gone, cut = [], set()
for x in cls.body:
    if isinstance(x, ast.FunctionDef) and x.name in DROP:
        cut |= set(range(x.lineno - 1, x.end_lineno)); gone.append((x.name, x.lineno))
    if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "controls":
        cut |= set(range(x.lineno - 1, x.end_lineno)); gone.append(("controls", x.lineno))
doc_end = tree.body[0].end_lineno
keep = [l for i, l in enumerate(lines) if i >= doc_end and i not in cut]
text = re.sub(r"\n{2,}(?=    )", "\n", "\n".join(keep)).strip()
text = re.sub(r"\n{3,}", "\n\n", text)
text = re.sub(r"\n    # -+ her mind, the snapshot, the panel\s*$", "", text)
text = re.sub(r"\n    # -{20,}[^\n]*", "", text)                    # (the dividers: the file has them)
text = text.replace("\n\n@register", "\n@register")
ast.parse(text)
out = "".join(open(S + p).read() for p in ("01_a.tpl", "01_b.tpl", "01_c.tpl"))
out = out.replace("@@ROW@@", row).replace("@@MODULE@@", text).replace("@@NDEV@@", str(len(lines) - 1))
out = out.replace("@@LEFT@@", ", ".join("`%s` :%d" % g for g in gone)).replace("@@RUNNER@@", "33 ok, 0 failed, 1 skipped (`takeable` is not in the game yet), 0.9 s of CPU")
out = re.sub(r"(?m)^(#{2,3} [^\n]*)\n\n(?!#)", r"\1\n", out)          # (no blank line after a heading)
out = re.sub(r"\n\n(### )", r"\n\1", out)                         # (a heading needs no blank line before it)
assert "@@" not in out, re.findall("@@[A-Z]+", out)
open(B + "01_server.md", "w").write(out)
print(out.count("\n"), "lines,", len(out), "bytes; row", row.count("\n") + 1, "module", text.count("\n") + 1, "| longest line", max(len(l) for l in out.split("\n")))
