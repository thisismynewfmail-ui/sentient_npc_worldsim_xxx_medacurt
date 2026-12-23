"""Items 4 and GG, the rest: learn() says a study it has not; the checks.  argv[1]: the root."""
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


sub("sentient/hollow/economy.py", [
    ('''    its sub) raised by amount, held 0..1.  Returns the new value (0 for a v1 hive or a key that is not study's)."""
    if not is_v2(hive):
        return 0.0
    st = hive["eco"]["study"]
    if key not in st:
        return 0.0
    if key in STUDY_SUB:
        if sub is None:
            return 0.0
''', '''    its sub) raised by amount, held 0..1.  Returns the new value (0 for a v1 hive; a key that is not study's, or one kept
    by town or skill without its sub, is the caller's error and said: _stray)."""
    if not is_v2(hive):
        return 0.0
    st = hive["eco"]["study"]
    if key not in st:
        return _stray(key, None, "no study of the hive's (economy.STUDY0)")
    if key in STUDY_SUB:
        if sub is None:
            return _stray(key, None, "it is kept by town or by skill: economy.learn(hive, %r, amount, sub=...)" % (key,))
'''),
    ('''    text = "%s puts %r into the bank, and nothing keeps it: %s" % (kind or "somebody (put called without its device)", res, why)
''', '''    text = "%s puts %r by, and nothing keeps it: %s" % (kind or "somebody (called without a device)", res, why)
'''),
])

sub("tests/test_hollow_ground.py", [
    ('''  * days       a small, a medium''', '''  * undone     a stop or a jam undone leaves the machine's tile as it was: no key its kind does not keep;
  * stray      what no bank keeps - a line of the moment, a knowledge kept by town or skill, a name that is no resource -
               is refused and said, once a kind, never dropped in silence and never banked under a stray key;
  * days       a small, a medium'''),
    ('''# ====================================================================== four days alone
''', '''# ====================================================================== what an effect leaves, what a bank keeps
@guarded
def undone(seed=1):
    """Every row's kind stopped, jammed and set going again: its tile's keys as they were, and it runs."""
    H, hive, _ = world(0)
    some = one(H, hive, "berth")
    bad, dead, still, shown = [], [], [], []
    for kind, r in sorted(K.SPECS.items()):
        for eff in ("stop", "jam"):
            st0 = {k: (True if k == "on" else 0) for k in (r.get("st") or {})}
            dev = dict(some, id="u_%s" % kind, kind=kind, st=dict(st0), proc={}, occ=[None] * max(1, len(some["occ"])))
            dev.pop("jam", None)
            hive["devices"][dev["id"]] = dev
            told = D.published(dev)
            ECO.sabotage(H, hive, dev, eff, "someone", now=H.now())
            if ECO.usable(dev) or ECO.running(dev):
                still.append((kind, eff))
            ECO.resume(dev, "a Wright", hive=hive)
            if set(dev["st"]) != set(st0):
                bad.append((kind, eff, sorted(set(dev["st"]) ^ set(st0))))
            if not ECO.running(dev) or not ECO.usable(dev):
                dead.append((kind, eff))
            if set(D.published(dev)) != set(told):
                shown.append((kind, eff))
            del hive["devices"][dev["id"]]
    ECO.invalidate(hive)
    check(not still, "undone: a stopped or jammed machine is off for all %d kinds %s" % (len(K.SPECS), still[:4]))
    check(not bad, "undone: set going again, no kind's tile has a key more or less than before (%d of %d have: %s)"
          % (len(bad), 2 * len(K.SPECS), bad[:3]))
    check(not dead, "undone: ... and it runs %s" % dead[:4])
    check(not shown, "undone: ... and the browser is shown the same keys %s" % shown[:4])


@guarded
def stray(seed=1):
    """What a kind's work() puts by that nothing keeps: refused, said, counted - and what is kept goes in as before."""
    H, hive, _ = world(0)
    dev = one(H, hive, "organ")
    eco = hive["eco"]
    n = dict(eco["stock"])
    lines = [x for x in K.LINES if x not in ECO.EVENT_LINES and x != "water"]
    kept = [x for x in lines if quiet(lambda: ECO.put(hive, x, 0.5, dev))[0]]
    check(not kept and set(eco["stock"]) == set(n), "stray: a line of the moment (%s) is not banked, and no stock of its name "
          "comes to be (%s, %s)" % (", ".join(lines), kept, sorted(set(eco["stock"]) - set(n))))
    ways = [("torque", None), ("hands", None), ("lexicon", None), ("home", None), ("census", None), ("ledger", None),
            ("no_such_thing", None)]
    mute, twice = [], []
    for res, _ in ways:
        kind = dict(dev, kind="tk_%s" % res)                    # (a kind of its own each: said once a kind)
        c0 = said()
        got, out = quiet(lambda: ECO.put(hive, res, 0.5, kind))
        if got or said() != c0 + 1 or ("tk_%s" % res) not in out or repr(res) not in out:
            mute.append((res, got, said() - c0, out[:80]))
        got, out = quiet(lambda: ECO.put(hive, res, 0.5, kind))
        if out or said() != c0 + 2:
            twice.append((res, said() - c0, out[:80]))
    check(not mute, "stray: a kind that puts by what nothing keeps is named, with the thing, and it counts as an error %s" % mute[:3])
    check(not twice, "stray: ... once in the log, and counted from then on %s" % twice[:3])
    c0 = said()
    got = quiet(lambda: (ECO.learn(hive, "hands", 0.2), ECO.learn(hive, "nosuch", 0.2)))[0]
    check(got == (0.0, 0.0) and said() == c0 + 2, "stray: learn() without the town or the skill, or of a study the hive has "
          "not, is said too (%s, %d errors)" % (got, said() - c0))
    c0 = said()
    was = {r: ECO.stock_of(hive, r) for r in ("medicine", "salt", "faces")}
    eco["water_u"], eco["line"]["sap"], eco["line"]["charge"] = 1.0, 0.2, 0.2
    got = {r: ECO.put(hive, r, 1.0 if r in ("medicine", "salt", "faces", "water") else 0.1, dev)
           for r in ("medicine", "salt", "faces", "water", "sap", "charge", "mimic", "gel_q")}
    skill = ECO.learn(hive, "hands", 0.2, sub="crafting")
    check(all(v > 0 for v in got.values()) and skill == 0.2 and said() == c0
          and all(ECO.stock_of(hive, r) > was[r] for r in ("medicine", "salt", "faces")),
          "stray: stocks, the stored lines, the water, the hive's own counters and the studies go in as they did (%s)" % (got,))


# ====================================================================== four days alone
'''),
    ('''UNIT = (usable, jam_mask, unseen, locks, chosen, loose, hooks, spent)
''', '''UNIT = (usable, jam_mask, unseen, locks, chosen, loose, hooks, spent, undone, stray)
'''),
])
