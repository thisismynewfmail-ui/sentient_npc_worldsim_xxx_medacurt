p = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/check_mind.py"
s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100])
    s = s.replace(a, b)
rep('''err = io.StringIO()
with redirect_stderr(err):
    M = mount(KEY, TREE, A.draft)
''', '''err = io.StringIO()
try:
    with redirect_stderr(err):
        M = mount(KEY, TREE, A.draft)
except Exception as e:                                              # (what would stop the whole game at import: said in one line)
    import traceback
    at = [f for f in traceback.extract_tb(e.__traceback__) if KEY in os.path.basename(f.filename)]
    print("FAIL refused at import: %s: %s%s" % (type(e).__name__, e, "\\n       at %s:%d  %s" % (at[-1].filename, at[-1].lineno, at[-1].line) if at else ""))
    sys.exit("\\n%s: refused at import; nothing else was looked at" % KEY)
''')
rep('''check(CM._cl() and not err.getvalue().strip(), "the row and the text module load without an error", err.getvalue().strip().split("\\n")[-3:])
''', '''told = [x for x in err.getvalue().strip().split("\\n") if x.strip()]
note(not [x for x in told if x.startswith("[hollow]")], "said at import (not the mind's; section 02 has the panel's rules)", [x for x in told if x.startswith("[hollow]")])
check(CM._cl() and not [x for x in told if not x.startswith("[hollow]")], "the row and the text module load without an error", told[-3:])
''')
rep('''check(all(words.values()) or V1, "the kind's own words for every mode, event-only ones too (else she is '%s')" % (
    next((CM.mode_words(None, m) for m in words if not words[m] and m in CM.PLAIN_WORDS), "held")), [m for m in words if not words[m]])
''', '''# without words of its own a mode falls to captive_mind.PLAIN_WORDS: right for some, another machine's for others
STRANGE = ("work", "walk", "hum", "break", "shield", "relive", "watch_gems", "silence", "speak", "calm", "claustro", "haze", "doze", "dream", "far", "enter")
none_ = [m for m in words if not words[m]]
check(V1 or not [m for m in none_ if m not in CM.PLAIN_WORDS or m in STRANGE], "words of its own for every mode whose plain words are missing or another machine's",
      ["%s: she is '%s'" % (m, CM.PLAIN_WORDS.get(m, m)) for m in none_ if m not in CM.PLAIN_WORDS or m in STRANGE])
note(V1 or not [m for m in none_ if m in CM.PLAIN_WORDS and m not in STRANGE], "modes with the plain words only: a line of this machine's own reads better",
     ["%s: she is '%s'" % (m, CM.PLAIN_WORDS[m]) for m in none_ if m in CM.PLAIN_WORDS and m not in STRANGE])
MAGIC = {"wake": "hope +0.20", "gem": "hope -0.02", "pulse": "hope -0.04, and ah['resist'] = 0", "band": "hope -0.05, hatred of her captor", "taken_home": "hope -0.08, hatred of the hive",
         "taken_kin": "hope -0.08, hatred of the hive", "taken_face": "hope -0.08, hatred of the hive", "taken_map": "hope -0.08, hatred of the hive"}
note(V1 or not set(mind["events"]) & set(MAGIC), "event words whose NAME does something besides the row (captive_mind.py:1530-1549): take another word unless you want it",
     ["%s: %s" % (w, MAGIC[w]) for w in mind["events"] if w in MAGIC])
''')
rep('''check(V1 or all((fac.search(mind["reads"].get(f, "")) or [None, None])[1] == f for f in flags), "mind.reads says the factor as the runner reads it: 'x (1 - 0.35 %s)'" % (
    flags[0] if flags else "flag"), ["%s: %r" % (f, mind["reads"].get(f)) for f in flags])
''', '''odd = [f for f in flags if (fac.search(mind["reads"].get(f, "")) or [None, None])[1] != f]
check(V1 or not [f for f in flags if not mind["reads"].get(f)], "mind.reads says of every will flag what it does", [f for f in flags if not mind["reads"].get(f)])
note(V1 or not odd, "mind.reads without a factor 'x (1 - 0.35 flag)' (a full one: 1.0): the kinds' runner cannot measure it, so your own checks(ctx) must", ["%s: %r" % (f, mind["reads"].get(f)) for f in odd])
''')
rep('''check(not src or not bad, "the device module reads every will flag in her hold (kindspec.will(ah, \\"<flag>\\", bg))", bad)
''', '''(note if V1 else check)(not src or not bad, "the device module reads every will flag in her hold (kindspec.will(ah, \\"<flag>\\", bg))", bad)
''')
open(p, "w", encoding="utf-8").write(s)
