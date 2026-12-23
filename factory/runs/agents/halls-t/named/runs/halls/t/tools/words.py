"""The words test's own scanners over files it does not look at: python3 -B words.py <worktree> <file>...  (a planted word must be found)"""
import importlib.util, os, re, sys
W = os.path.abspath(sys.argv[1]); sys.path.insert(0, W); sys.path.insert(0, os.path.join(W, "tests"))
sp = importlib.util.spec_from_file_location("tw", os.path.join(W, "tests", "test_hollow_words.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
import tempfile
def scan(rel, text):
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, rel), "w", encoding="utf-8").write(text)
        src = T.Source(d, rel)
        return (T.scan_python(src) if rel.endswith(".py") else T.scan_js(src))[0]
def show(h):
    return str(h)[:200]
probe = {"x.py": "# a w" + "omb of steel\n", "x.js": "const a = 'the w" + "omb'; // w" + "omb\n"}
for k, t in probe.items():
    assert scan(k, t), "the scanner does not bite on " + k
MORE = re.compile(r"\b(eggs?|sacs?|pods?|skulls?|corpses?|claude|opus|sonnet|haiku|fable|anthropic|gpt|gemini)\b", re.I)
bad = 0
for f in sys.argv[2:]:
    t = open(f, encoding="utf-8").read()
    h = scan(os.path.basename(f), t); m = [(t.count("\n", 0, q.start()) + 1, q.group(0)) for q in MORE.finditer(t)]
    bad += len(h) + len(m)
    print(os.path.basename(f), "hits", [show(x) for x in h], "other words", m)
print("ALL CLEAN" if not bad else "%d TO LOOK AT" % bad)
