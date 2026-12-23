P = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/check_mind.py"
s = open(P, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)
rep('''note(V1 or not mind["readers"] or all('ah.get("%s"' % f in src for f in mind["readers"]), "R-5 (tests/test_hollow_registry.py:587) looks for the literal ah.get(\\"<flag>\\" in the "
     "methods of mind.readers: it fails on kindspec.will(ah, ...) until it is repaired; leave `readers` out if it still does")
''', '''# R-5 and the registry suite's rule for a live kind (66dabc8 on): mind.readers names, for every will flag, the function that reads it
check(V1 or not src or set(flags) <= set(mind["readers"]), "mind.readers names the function that reads each will flag (test_hollow_registry.py asks it of a live kind)",
      ["%s: \\"readers\\": {\\"%s\\": \\"<Class>.tick\\"}" % (f, f) for f in flags if f not in mind["readers"]])
reads_flag, bad = getattr(TR, "_reads_flag", None), []
for f, fn in mind["readers"].items() if src and reads_flag else ():
    try:
        got = reads_flag(KEY, f, fn)
    except Exception as e:
        got = None
        fn = "%s (%s: %s)" % (fn, type(e).__name__, e)
    if not got:
        bad.append("%s: %s" % (f, fn))
check(not bad, "each reader's own source holds the literal will(ah, \\"<flag>\\" or ah.get(\\"<flag>\\" (R-5; not her.ah, not a constant for the name, not a helper it calls)", bad)
note(reads_flag is not None, "this tree's test_hollow_registry.py is older than 66dabc8 (R-5 accepts only ah.get(\\"<flag>\\" there): merge factory-next")
''')
rep('''import test_hollow_minds2 as TM                                     # noqa: E402
''', '''import test_hollow_minds2 as TM                                     # noqa: E402
import test_hollow_registry as TR                                   # noqa: E402
''')
rep('''note(not set(flags) & set(EMOTIONS), "a will flag named like a feeling: her.set / her.pin(<name>=...) of the kinds' runner sets the FEELING; give the flag its own name",
''', '''note(not set(flags) & set(EMOTIONS), "a will flag named like a feeling: in the kinds' runner her.set / her.pin(<name>=...) is the FLAG and feel_<name>= the feeling; a new flag gets a name of its own",
''')
rep('''for tab, name in ((PT.DONE, "DONE"), (PT.LOG, "LOG")):
''', '''mod = sys.modules.get("sentient.hollow.klines." + KEY)
if not V1 and mod is not None:
    check(all(getattr(mod, t, None) for t in ("PAINS", "WORDS")), "PAINS and WORDS are written (the registry suite asks both of a live kind, with the persona)",
          [t for t in ("PAINS", "WORDS") if not getattr(mod, t, None)])
    note(row["live"], "the row says live: False: the registry suite wants a stub EMPTY (no mind, verbs or words), so `live: True` comes in the same commit as these")
for tab, name in ((PT.DONE, "DONE"), (PT.LOG, "LOG")):
''')
open(P, "w", encoding="utf-8").write(s)
