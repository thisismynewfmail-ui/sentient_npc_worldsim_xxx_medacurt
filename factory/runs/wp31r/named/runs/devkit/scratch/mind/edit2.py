g = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/check_mind.py"
s = open(g, encoding="utf-8").read()
a = '''short = ["%s: %d" % (k, len(v)) for k, v in LINES.items() if len(v) < 4] + ["%s: %d thoughts" % (k, len(THOUGHTS.get(k) or ())) for k in LINES if len(THOUGHTS.get(k) or ()) < 3]
check(not short, "4 pairs and 3 thoughts a key, or more", short)
'''
b = '''short = ["%s: %d" % (k, len(v)) for k, v in LINES.items() if len(v) < 4] + ["%s: %d thoughts" % (k, len(THOUGHTS.get(k) or ())) for k in named if k in LINES and len(THOUGHTS.get(k) or ()) < 3] + \\
        ["%s: %d thoughts" % (k, len(v)) for k, v in THOUGHTS.items() if k not in named and len(v) < 3]
check(not short, "4 pairs a key; 3 thoughts for every key mind.lines names (sight.%s may do without)" % KEY, short)
'''
assert s.count(a) == 1
s = s.replace(a, b)
open(g, "w", encoding="utf-8").write(s)
p = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/04_mind.md"
s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)
rep("| `THOUGHTS` | the same keys | ≤ 110 | an empty list | ≥ 3 a key, no repeats |",
    "| `THOUGHTS` | the same keys | ≤ 110 | an empty list | ≥ 3 for every key `mind.lines` names, no repeats. Drawn: a mode's when it begins (6 in 10), `enter`, `sight.<key>` (optional). **An event word's thoughts are demanded and never drawn** (`_event` thinks its MODE's; run, reported): three plain ones, no polish |")
open(p, "w", encoding="utf-8").write(s)
