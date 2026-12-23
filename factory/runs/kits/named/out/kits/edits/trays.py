"""Item N: a collect chore on what no hand carries is the validator's error.  argv[1]: the root."""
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


sub("sentient/hollow/kindspec.py", [
    ('''RESOURCES = LINES + STOCKS + KNOWLEDGE
''', '''RESOURCES = LINES + STOCKS + KNOWLEDGE
FLUIDS = ("haem", "ichor", "gel")   # the stocks that go by vein straight into their bank (ECONOMY 2.8): no tray, no hand
'''),
    ('''def _cross(where, row, strict):
''', '''def _reads(rule):
    """The paths a checked rule reads."""
    for r in rule["any"] if isinstance(rule, dict) else ():
        yield from _reads(r)
    for c in rule if isinstance(rule, (list, tuple)) else ():
        yield c[0]


def _cross(where, row, strict):
'''),
    ('''        elif b["body"] is not None or b["session"] is not None or b["mind"] is not None:
            _fail(w, "a fixture holds nobody: no body, session or mind")
''', '''        elif b["body"] is not None or b["session"] is not None or b["mind"] is not None:
            _fail(w, "a fixture holds nobody: no body, session or mind")
        for c in b["chores"] if "collect" not in b["hooks"] else ():
            wet = sorted({p[9:] for p in _reads(c["when"]) if p[:9] == "dev.tray." and p[9:] in FLUIDS})
            if c["fn"] == "collect" and wet:
                _fail(w + ".chores", "a `collect` on a tray of %s: haem, ichor and gel go by vein (logistics.put banks them at once, "
                      "logistics.collect leaves them), so it would stand open for ever - the kind empties such a bowl itself: its own "
                      "collect(self, H, hive, dev, by=None), named in its row's hooks" % " and ".join(wet))
'''),
])
sub("sentient/hollow/logistics.py", [
    ('''FLUIDS = ("haem", "ichor", "gel")   # by vein straight into their bank (2.8): never a tray, a belt, a crate of their own
''', '''FLUIDS = K.FLUIDS               # haem, ichor, gel: by vein straight into their bank (2.8): never a tray, a belt, a crate
'''),
    ('''    """A product into its device's tray if the kind keeps one for it (at most its TRAY_MAX: a full tray spills the
    rest, counted in eco["stats"]["spill"]), else into the bank (economy.put).  Returns what went in."""
''', '''    """A product into its device's tray if the kind keeps one for it (at most its TRAY_MAX: a full tray spills the
    rest, counted in eco["stats"]["spill"]), else into the bank (economy.put).  Returns what went in.

    What no hand carries (all that is not in RIDES: haem, ichor and gel, the counters, the knowledge) never lies in a tray
    by this door: it is banked at once.  A kind with a bowl of it keeps dev["tray"][res] itself and empties it in its own
    `collect` (the validator refuses a collect chore on a fluid without one)."""
'''),
    ('''    """A Drone takes a tray's whole units (the castes' `collect` chore): the goods it carries to its deck's gullet
    (gullet_put), or None for an empty tray."""
''', '''    """A Drone takes a tray's whole units (the castes' `collect` chore): the goods it carries to its deck's gullet
    (gullet_put), or None for an empty tray - or one that holds only what no hand carries (put)."""
'''),
])
sub("tests/test_hollow_ground.py", [
    ('''  * days       a small, a medium''', '''  * trays      a tray no hand can empty is no chore: the validator refuses a `collect` on a fluid (they go by vein) without
               the kind's own, and every live kind's collect finds something to carry;
  * days       a small, a medium'''),
    ('''# ====================================================================== four days alone
''', '''@guarded
def trays(seed=1):
    """What a `collect` chore may ask for: goods a hand carries, or the kind's own collect."""
    from sentient.hollow import logistics as LG
    chore = {"job": "collect", "caste": ("drone",), "w": 0.9, "fn": "collect", "unseen_h": 2.0}
    base = dict(MODEL_ROW("organ"), key="tk_bowl", live=True)

    def refused(when, **kw):
        try:
            K.KindSpec(**dict(base, chores=[dict(chore, when=when)], **kw))
        except ValueError as e:
            return str(e)
        return None
    for name, when in (("one clause", [["dev.tray.haem", ">=", 3]]),
                       ("either of two", {"any": [[["dev.tray.salt", ">=", 3]], [["hive.line.torque", "<", 0.3], ["dev.tray.ichor", ">=", 1]]]}),
                       ("gel", [["dev.tray.gel", ">=", 1]])):
        why = refused(when)
        check(why is not None and "by vein" in why and "hooks" in why, "trays: a collect on a fluid (%s) without the kind's "
              "own is refused, and says what to write (%s)" % (name, (why or "accepted")[:90]))
        check(refused(when, hooks=("collect",)) is None, "trays: ... with its own collect it stands (%s)" % (refused(when, hooks=("collect",)),))
    check(refused([["dev.tray.salt", ">=", 3]]) is None, "trays: ... a collect of goods a hand carries needs none (%s)"
          % (refused([["dev.tray.salt", ">=", 3]]),))
    # every live kind as it stands: its collect chore finds something to carry
    H, hive, _ = world(0)
    idle = []
    for kind in K.live_kinds():
        for gen in (1, 2):
            for c in K.field(kind, "chores", gen) or ():
                if c["fn"] != "collect":
                    continue
                k = D.KINDS.get(kind)
                own = callable(getattr(k, "collect", None)) or callable(getattr(sys.modules.get(type(k).__module__), "collect", None))
                goods = {r: 2.0 for r in K.field(kind, "tray", gen) or {}}
                dev = {"id": "u_%s" % kind, "kind": kind, "tray": dict(goods)}
                if not own and not (goods and LG.collect(hive, dev) and not any(v >= 1 for v in dev["tray"].values())):
                    idle.append((kind, gen, dev["tray"]))
    check(not idle, "trays: every live kind's collect empties its tray %s" % idle[:4])


# ====================================================================== four days alone
'''),
    ('''UNIT = (usable, jam_mask, unseen, locks, chosen, loose, hooks, spent, undone, stray)
''', '''UNIT = (usable, jam_mask, unseen, locks, chosen, loose, hooks, spent, undone, stray, trays)
'''),
])
