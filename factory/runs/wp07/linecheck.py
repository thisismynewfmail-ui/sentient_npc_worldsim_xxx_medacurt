"""linecheck - WP-07: every line of the original devices.js is in one of the four new files (whitespace, an `export ` prefix
and the S.m./S.tex. -> m./tex. renames of the moved material lines aside), and the lines the split added are listed.

    PYTHONDONTWRITEBYTECODE=1 python3 -B linecheck.py <original devices.js> <folder with the four files>
"""
import collections
import os
import sys


def norm(s):
    s = s.strip()
    if s.startswith("export "):
        s = s[len("export "):]
    return s.replace("S.m.", "m.").replace("S.tex.panes", "tex.panes")


orig = [norm(s) for s in open(sys.argv[1], encoding="utf-8").read().split("\n")]
new = []
for f in ("devices.js", "biomech.js", "bmat.js", "anchors.js"):
    new += [norm(s) for s in open(os.path.join(sys.argv[2], f), encoding="utf-8").read().split("\n")]
co, cn = collections.Counter(x for x in orig if x), collections.Counter(x for x in new if x)
gone = co - cn
added = cn - co
print("original lines (non-blank): %d; new: %d" % (sum(co.values()), sum(cn.values())))
print("\n-- in the original only (%d):" % sum(gone.values()))
for s, n in gone.items():
    print("  %s%s" % (s[:150], "  x%d" % n if n > 1 else ""))
print("\n-- added by the split (%d):" % sum(added.values()))
for s, n in added.items():
    print("  %s%s" % (s[:150], "  x%d" % n if n > 1 else ""))
