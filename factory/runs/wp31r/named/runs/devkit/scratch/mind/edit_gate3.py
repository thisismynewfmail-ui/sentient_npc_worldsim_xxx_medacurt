P = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/check_mind.py"
s = open(P, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)
# (1) the two parts a fixture has too become a function
a = s.index('for tab, name in ((PT.DONE, "DONE"), (PT.LOG, "LOG")):')
b = s.index('# ==================================================================== 6. how it plays')
part = s[a:b].rstrip("\n")
s = s[:a] + "panel_and_words()\n\n\n" + s[b:]
head, tail = part.split('\n\n# ==================================================================== 5. the words suite, on this kind\'s files alone\n')
ind = lambda t: "\n".join(("    " + x if x.strip() else x) for x in t.split("\n"))
fn = '''def panel_and_words():
    """The panel's texts, and the words suite on this kind's files alone: a fixture that holds nobody has these too."""
''' + ind(head) + "\n" + ind(tail) + "\n\n\n"
rep('''row = KS.SPECS[KEY]
mind = row["mind"]
''', '''row = KS.SPECS[KEY]
mind = row["mind"]
import test_hollow_words as TW                                      # noqa: E402


''' + fn)
rep('''import test_hollow_registry as TR                                   # noqa: E402
import test_hollow_words as TW                                      # noqa: E402
''', '''import test_hollow_registry as TR                                   # noqa: E402
''')
rep('''if not mind:
    sys.exit("%s has no mind in its row%s" % (KEY, " (a fixture holds nobody)" if not row["holds"] else " yet: a stub"))
''', '''if not mind and row["holds"]:
    sys.exit("%s has no mind in its row yet: a stub" % KEY)
if not mind:                                                        # a fixture: its panel's texts and its files' words, no more
    panel_and_words()
    print("\\n%s: holds nobody, so no mind: %d failure(s), %d note(s)" % (KEY, len(FAILS), len(NOTES)))
    sys.exit(1 if FAILS else 0)
''')
open(P, "w", encoding="utf-8").write(s)
s = open(P, encoding="utf-8").read()
rep('''bad = [f for f in flags if not re.search(r'(?:will\\(ah,|will\\(None,|ah\\.get\\()\\s*"%s"' % f, src)]
''', '''bad = [f for f in flags if not re.search(r"""(?:will|get)\\([^\\n]{0,90}?["']%s["']""" % re.escape(f), src)]
''')
open(P, "w", encoding="utf-8").write(s)
