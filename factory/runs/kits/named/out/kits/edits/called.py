"""Item T (= MM): the Carillon calls only a woman who knows a pattern well enough to answer it.  argv[1]: the root."""
import sys
W = sys.argv[1].rstrip("/") + "/"


def sub(path, pairs):
    p = W + path
    s = open(p, encoding="utf-8").read()
    for a, b in pairs:
        n = s.count(a)
        assert n == 1, (path, n, a[:100])
        s = s.replace(a, b)
    compile(s, p, "exec")
    open(p, "w", encoding="utf-8").write(s)
    print("ok", path, len(pairs))


sub("sentient/hollow/cantor.py", [
    ('''HUSH_CALL = 0.35                # hushed at least this and knowing a call: the Carillon calls her (5.8)
''', '''HUSH_CALL = 0.35                # hushed at least this and knowing a call: the Carillon calls her (5.8) ...
CALL_MIN = 0.3                  # ... knowing it: a pattern learned less than this moves nobody's feet (integration 2.4)
'''),
    ('''    c["call"] = bool(world and hush >= HUSH_CALL and med.get("calls"))
''', '''    c["call"] = bool(world and hush >= HUSH_CALL and _best_call(med) >= CALL_MIN)
'''),
    ('''def _cand(H, hive, cs, plan, nid, sm, where,''', '''def _best_call(med):
    """How well she knows the pattern of the bells she knows best, 0..1 (med.calls: {pattern: strength})."""
    known = med.get("calls")
    return max([_fnum(v, 0.0) for v in known.values()] or [0.0]) if isinstance(known, dict) else 0.0


def _cand(H, hive, cs, plan, nid, sm, where,'''),
])
sub("tests/test_hollow_ground.py", [
    ('''  * days       a small, a medium''', '''  * called     the Cantor counts on the Carillon only for a woman who knows a pattern well enough to answer it;
  * days       a small, a medium'''),
    ('''# ====================================================================== four days alone
''', '''@guarded
def called(seed=1):
    """Whom a round of the bells can move: hushed, and a pattern known to 0.3."""
    H, hive, _ = world(0)
    dev = one(H, hive, "berth")
    n = HS.woman(H, "w0", seed=3)
    HS.hold_in(H, hive, dev, n)

    def seen(hush, calls):
        n.d.setdefault("med", {}).update(hush=hush, calls=calls)
        return next(c for c in C._snapshot(H, hive)["cands"] if c["nid"] == "w0")["call"]
    got = {k: seen(*v) for k, v in {
        "none": (0.6, {}), "barely": (0.6, {"work": 0.04, "sleep": 0.29}), "one": (0.6, {"work": 0.04, "sleep": 0.3}),
        "awake": (0.2, {"work": 0.9}), "junk": (0.6, {"work": None}), "list": (0.6, ["work"])}.items()}
    check(got == {"none": False, "barely": False, "one": True, "awake": False, "junk": False, "list": False},
          "called: a woman is the Carillon's to call when she is hushed and knows one pattern to %.1f, never for having heard "
          "them once (%s)" % (C.CALL_MIN, got))


# ====================================================================== four days alone
'''),
    ('''undone, stray, trays, hoard)
''', '''undone, stray, trays, hoard, called)
'''),
])
