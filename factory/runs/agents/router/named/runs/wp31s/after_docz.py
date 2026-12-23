"""Six sentences of docs/hollow.md that only the docs closer's page (fp/docz) has, and that WP-31's registry made untrue.
Run once in the tree where fp/docz and fp/wp31s have both been merged (git merges the two pages without a conflict):

    python3 -B after_docz.py <worktree>             edits <worktree>/docs/hollow.md in place, and prints what it did
    python3 -B after_docz.py <worktree> --dry       prints it and writes nothing

A sentence that is not there (already corrected, or reworded) is named and left alone.  Then: the page's tables are written
anew by that tree's own tools/hollow_docs.py, so they say what its rows say."""
import importlib.util
import os
import sys

W = os.path.abspath(sys.argv[1])
dry = "--dry" in sys.argv[2:]
sys.dont_write_bytecode = True
sys.path.insert(0, W)
spec = importlib.util.spec_from_file_location("hollow_docs", os.path.join(W, "tools", "hollow_docs.py"))
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)

EDITS = (
    ("Files: devices.py", "`dev_*.py` the fourteen device kinds |", "`dev_*.py` the device kinds, one a module |"),
    ("Files: klines/", "(`KINDS`: the kind at index i owns anchor block 471 + i) |\n",
     "(`KINDS`: the kind at index i owns anchor block 471 + i) |\n"
     "| `klines/` | one module a kind of the factory: her lines, thoughts and persona in it, the panel's words; "
     "`klines/__init__.py` lists them |\n"),
    ("Files: the browser's kinds", """kinds by deck, merged with the fourteen - a v1 kind is never replaced; empty until they are built) with
`kinds_common.js` (tiers, LOD radii and budgets, `stubKind`, the seat, glow and pulse helpers, `collect`), all built
from""", """kinds by deck, merged with the fourteen - a v1 kind is never replaced; each lists its kinds' own modules,
`kind_<key>.js`, a stub until the kind is built) with `kinds_common.js` (tiers, LOD radii and budgets, `stubKind`, the
seat, glow and pulse helpers, `collect`), all built from"""),
    ("The factory below: which kinds are made", "a device is made only for a kind the game has (`devices.KINDS`, the fourteen today),",
     "a device is made only for a live kind (`kindspec.live`),"),
    ("tools/hive_plans.py", "as stamped today (a kind the game has no device for yet is an empty bay)",
     "as stamped today (a kind that is not live yet is an empty bay)"),
    ("The KindSpec registry: the dump", """`PYTHONDONTWRITEBYTECODE=1 python3 -B tools/dump_kindspec.py --out <path outside the repository>` writes every row as
JSON.
""", """`PYTHONDONTWRITEBYTECODE=1 python3 -B tools/dump_kindspec.py --out <path outside the repository>` writes every row as
JSON; `tools/hollow_docs.py` writes this page's tables from them ("The device kinds").
"""),
)
path = os.path.join(W, "docs", "hollow.md")
page = was = open(path, encoding="utf-8").read()
for name, old, new in EDITS:
    n = page.count(old)
    if new in page:
        print("already right   %s" % name)
    elif n == 1:
        page = page.replace(old, new)
        print("corrected       %s" % name)
    else:
        print("LOOK (%d times)  %s: %r" % (n, name, old[:80]))
late = H.behind(page, H.tables())
page = H.written(page, H.tables())
print("tables          %s" % (", ".join("%s written anew (%d lines)" % x for x in late) or "say what the rows say"))
for word in ("kneeling captive", "`echo` | kneeling", "ids 452-484", "the fourteen device kinds", "the thirteen device kinds"):
    if word in page:
        print("LOOK            the page still says %r" % word)
if page != was and not dry:
    open(path, "w", encoding="utf-8").write(page)
print("%s %s" % ("would write" if dry else "wrote" if page != was else "nothing to write in", path))
