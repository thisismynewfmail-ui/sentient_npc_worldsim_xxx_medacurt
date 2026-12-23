"""N: a rule's clause may itself be an {"any": ...}: the paths a rule reads, all the way down.  argv[1]: the root."""
import sys
W = sys.argv[1].rstrip("/") + "/"
for path, pairs in (("sentient/hollow/kindspec.py", [('''    """The paths a checked rule reads."""
    for r in rule["any"] if isinstance(rule, dict) else ():
        yield from _reads(r)
    for c in rule if isinstance(rule, (list, tuple)) else ():
        yield c[0]
''', '''    """The paths a checked rule reads (a clause may be an {"any": [rules]} of its own)."""
    for c in rule["any"] if isinstance(rule, dict) else rule or ():
        if isinstance(c, dict) or isinstance(rule, dict):
            yield from _reads(c)
        else:
            yield c[0]
''')]), ("tests/test_hollow_ground.py", [('''                       ("gel", [["dev.tray.gel", ">=", 1]])):
''', '''                       ("gel", [["dev.tray.gel", ">=", 1]]),
                       ("a choice among other clauses", [["dev.broken", "is", False],
                                                         {"any": [[["dev.tray.haem", ">=", 1]], [["dev.jam", "is", True]]]}])):
'''), ('''    check(refused([["dev.tray.salt", ">=", 3]]) is None, "trays: ... a collect of goods a hand carries needs none (%s)"
          % (refused([["dev.tray.salt", ">=", 3]]),))
''', '''    for when in ([["dev.tray.salt", ">=", 3]], [["dev.broken", "is", False], {"any": [[["dev.tray.salt", ">=", 1]], [["dev.jam", "is", True]]]}]):
        check(refused(when) is None, "trays: ... a collect of goods a hand carries needs none (%s)" % (refused(when),))
''')])):
    p = W + path
    s = open(p, encoding="utf-8").read()
    for a, b in pairs:
        n = s.count(a)
        assert n == 1, (path, n, a[:90])
        s = s.replace(a, b)
    compile(s, p, "exec")
    open(p, "w", encoding="utf-8").write(s)
print("ok", W)
