import sys
W = sys.argv[1].rstrip("/") + "/"
p = W + "sentient/hollow/economy.py"
s = open(p, encoding="utf-8").read()
for a, b in (('''INSTANT = tuple(x for x in K.LINES if x not in EVENT_LINES and x != "water")     # lines that are what they are now: the
#                                                   settle sets them from the rows and nothing can be put by of them
''', '''UNBANKED = INSTANT + ("light", "mainspring", "power")   # lines that are what they are now: the settle sets them from the rows
'''), ('''a line of the moment (INSTANT: the settle
    sets those''', '''a line of the moment (UNBANKED: the settle
    sets those'''), ('''    if res in INSTANT:
        return _stray(''', '''    if res in UNBANKED:
        return _stray(''')):
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok", W)
