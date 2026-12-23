"""Items 4 and GG: a stop undone leaves no key the kind has not; what no bank keeps is said.  argv[1]: the root."""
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
    # ---- 4
    ('''    """A stop or a jam undone (integration 3.9: a Wright's restart, unjam): the marks the effect left cleared - st.on,
    pr.stopped, dev["jam"] and the kind's own st.jam.  Every restart''',
     '''    """A stop or a jam undone (integration 3.9: a Wright's restart, unjam): the marks the effect left cleared - st.on (a
    kind that keeps no such key of its own keeps none after it either), pr.stopped, dev["jam"] and the kind's own st.jam.
    Every restart'''),
    ('''    st = dev.setdefault("st", {})
    st["on"] = True
    if st.get("jam") is True: ''', '''    st = dev.setdefault("st", {})
    if _keeps(dev, "on"):
        st["on"] = True
    else:
        st.pop("on", None)
    if st.get("jam") is True: '''),
    ('''def resume(dev, by=None, hive=None):
''', '''def _keeps(dev, key):
    """Is this tile key one of dev's kind's own (its row's st)?  A kind with no row: as far as anyone knows, yes."""
    r = K.SPECS.get(dev.get("kind"))
    return r is None or key in (r.get("st") or {})


def resume(dev, by=None, hive=None):
'''),
    # ---- GG
    ('''def put(hive, res, amount, dev=None):
    """A producer's output into the bank (2.8: logistics.put puts it in the device's tray first and calls this): a
    debt on res is paid first; the rest up to the cap, the excess spilled (counted).  A stored line (sap, pneuma,
    charge, brine) takes it as a level 0..1.  Returns what reached the bank, the debt paid included."""
    amount = _fin(amount)
    if amount <= 0 or not is_v2(hive):
        return 0.0
    eco = hive["eco"]
    if res in K.KNOWLEDGE:
        return learn(hive, res, amount)
''', '''class Stray(ValueError):
    """A kind put a thing no bank of the hive's keeps (put): the kind's own error."""


INSTANT = tuple(x for x in K.LINES if x not in EVENT_LINES and x != "water")     # lines that are what they are now: the
#                                                   settle sets them from the rows and nothing can be put by of them


def _stray(res, dev, why):
    """What no bank keeps, said once a kind and thing (a line in the log) and counted as an error: never a silent 0."""
    kind = dev.get("kind") if isinstance(dev, dict) else None
    text = "%s puts %r into the bank, and nothing keeps it: %s" % (kind or "somebody (put called without its device)", res, why)
    errors.note(("economy.put", str(kind), str(res)), "[the Hollow (economy)] " + text)
    try:
        raise Stray(text)
    except Stray:
        errors.report("the Hollow (economy): a kind's output", who=kind)
    return 0.0


def put(hive, res, amount, dev=None):
    """A producer's output into the bank (2.8: logistics.put puts it in the device's tray first and calls this): a
    debt on res is paid first; the rest up to the cap, the excess spilled (counted).  A stored line (sap, pneuma,
    charge, brine) takes it as a level 0..1.  Returns what reached the bank, the debt paid included.

    What no bank keeps is refused and said (_stray), once a kind and thing: a line of the moment (INSTANT: the settle
    sets those from the row's makes), a knowledge kept per town or skill (learn(..., sub=)), a knowledge with a home of
    its own (the census, the ledger ...: their owners write them), a name that is no resource."""
    amount = _fin(amount)
    if amount <= 0 or not is_v2(hive):
        return 0.0
    eco = hive["eco"]
    if res in STUDY_SUB:
        return _stray(res, dev, "it is kept by town or by skill - economy.learn(hive, %r, amount, sub=...)" % (res,))
    if res in K.KNOWLEDGE:
        if res not in eco["study"]:
            return _stray(res, dev, "a knowledge with a home of its own, written there by whoever finds it (ECONOMY 2.2)")
        return learn(hive, res, amount)
    if res in INSTANT:
        return _stray(res, dev, "a line of the moment - the settle sets it from the row's makes")
'''),
    ('''    if res not in K.RESOURCES and res != "water":
        return 0.0                                      # (not a resource: nothing is banked under a stray key)
''', '''    if res not in K.RESOURCES and res != "water":
        return _stray(res, dev, "no resource of the hive's")
'''),
])
