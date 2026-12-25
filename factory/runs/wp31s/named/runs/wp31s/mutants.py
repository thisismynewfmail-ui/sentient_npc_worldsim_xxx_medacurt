"""Does tests/test_hollow_registry.py notice?  Eighteen mistakes a package could make in the shared registries, each made in a scratch copy
of the tree (never in a worktree), the suite's sections that should see it run, and the file put back.

    mutants.py <scratch copy of the tree>"""
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(sys.argv[1])
assert "/scratchpad/" in ROOT and not os.path.exists(os.path.join(ROOT, ".git")), "a scratch copy only"
HERE = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
KS, JS, DOC = "sentient/hollow/kspec/", "web/js/hollow/", "docs/hollow.md"
# (a kind that is a stub still: the first by name; none is left once all 33 are live, and the two mutations of a stub go with it)
STUB = next((f[:-3] for f in sorted(os.listdir(os.path.join(ROOT, KS))) if f.endswith(".py") and f != "__init__.py"
             and re.search(r"\blive=False", open(os.path.join(ROOT, KS, f), encoding="utf-8").read())), None)
print("a stub: %s" % STUB)


def swap(s):
    a, b = re.search(r'^    \("tally", .*\n', s, re.M).group(0), re.search(r'^    \("shelfward", .*\n', s, re.M).group(0)
    return s.replace(a + b, b + a)


M = [
    ("a stub set live", KS + "%s.py" % STUB, "live=False", "live=True", "rows_validate factory_shared"),
    ("a kind left out of its aggregator", JS + "kinds_fold.js", "import * as censer from './kind_censer.js';\n", "", "factory_shared"),
    ("a kind in another deck's aggregator", JS + "kinds_works.js", "import * as ", "import * as censer from './kind_censer.js';\nimport * as ",
     "factory_shared"),
    ("a pose under another name", JS + "pose_consoler.js", "registerPose('consoler'", "registerPose('consolar'", "factory_shared"),
    ("a pose not imported", JS + "poses_all.js", "import './pose_galley.js';\n", "", "factory_shared"),
    ("a page with another title", "docs/hollow-kinds/censer.md", "# Lull Censer", "# Lull Thurible", "factory_shared"),
    ("two anchors' ids changed over", "sentient/world/blocks.py", swap, None, "r1_r2_r10 block_pin factory_shared"),
    ("an anchor of another shape", "sentient/world/blocks.py", '("censer",      "Lull Censer",           "cube"',
     '("censer",      "Lull Censer",           "carpet"', "r1_r2_r10 factory_shared"),
    ("a kind's line out of the page's table", DOC, re.compile(r"^\| \[`censer`\]\(hollow-kinds/censer\.md\) \| Lull Censer .*\n", re.M), "",
     "docs_index"),
    ("a number in the page's table", DOC, "| 0.005 idle | 2 | - | calm 0.3 |", "| 0.005 idle | 2 | - | calm 0.4 |", "docs_index"),
    ("another number of places", KS + "galley.py", "slots=8,", "slots=7,", "rows_validate factory_shared"),
    ("another deck", KS + "censer.py", "deck=(1,)", "deck=(2,)", "factory_shared rows_validate r1_r2_r10"),
    ("words in a stub", "sentient/hollow/klines/%s.py" % STUB, "LINES = {}", 'LINES = {"' + str(STUB) + '.enter": ("The haze again.",)}', "factory_shared"),
    ("a wet Lavage", KS + "lavage.py", "a warm, dry antiseptic vapour", "a warm, damp antiseptic mist", "strings factory_shared"),
    ("an item with no drawing", "sentient/items/items.py", 'sprite=spr("resin"', 'sprite=spr("resinn"', "factory_items"),
    ("Hush Resin with a use on a person", "sentient/items/items.py", 'item("hush_resin", "Hush Resin", "material", stack=32, value=8.0, weight=0.2, '
     'sprite=spr("resin", "#a884c8", "#4a3658"),\n     tags=["hollow", "alien"])',
     'item("hush_resin", "Hush Resin", "material", stack=32, value=8.0, weight=0.2, sprite=spr("resin", "#a884c8", "#4a3658"),\n'
     '     tags=["hollow", "alien"])\nITEMS["hush_resin"]["potion"] = {"effects": [("calm", 1.0, 0)]}', "factory_items"),
    ("the docs tool reads a bare 'any' by its letters", "tools/hollow_docs.py", "for c in (r,) if isinstance(r, dict) else r or ():", "for c in r or ():",
     "docs_index"),
    ("a kind without a sigil", "web/js/textures.js", "  censer(sh) {", "  censor(sh) {", "factory_shared"),
]
if STUB is None:
    M = [m for m in M if m[0] not in ("a stub set live", "words in a stub")]


def fails(sections):
    p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "some_sections.py"), "test_hollow_registry"] + sections.split(),
                       cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=300)
    out = [x for x in p.stdout.split("\n") if x.startswith("FAIL")]
    if sections == "docs_index" and not out:
        out = ["(told, not failed) " + x.strip() for x in p.stdout.split("\n") if "tables' numbers" in x and "behind" in x]
    if p.returncode and not out:
        out = ["(the registry refuses it: %s)" % (p.stderr.strip().split("\n") or ["?"])[-1]]
    return out


base = fails("rows_validate factory_shared r1_r2_r10 block_pin docs_index strings factory_items")
print("unchanged: %d failures %s" % (len(base), base[:2]))
missed = 0
for name, path, old, new, sections in M:
    p = os.path.join(ROOT, path)
    was = open(p, encoding="utf-8").read()
    if callable(old):
        now = old(was)
    elif isinstance(old, re.Pattern):
        now = old.sub(new, was, count=1)
    else:
        now = was.replace(old, new, 1)
    if now == was:
        print("NOT MADE    %s (%s)" % (name, path))
        missed += 1
        continue
    try:
        open(p, "w", encoding="utf-8").write(now)
        got = fails(sections)
    finally:
        open(p, "w", encoding="utf-8").write(was)
    missed += not got
    print("%-11s %-40s %s" % ("caught" if got else "NOT CAUGHT", name, got[0][:210] if got else ""))
again = fails("rows_validate factory_shared r1_r2_r10 block_pin docs_index strings factory_items")
print("put back: %d failures; %d of %d not caught" % (len(again), missed, len(M)))
sys.exit(1 if missed or base or again else 0)
