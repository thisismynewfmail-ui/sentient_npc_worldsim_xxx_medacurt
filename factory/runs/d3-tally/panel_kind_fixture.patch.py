"""The change to tests/test_hollow_panel_kind.py that lets a fixture's find rows and its I-CARE twins run: argv[1] = the file.
world(): a device that holds nobody gets census rows of real women (the witness, held; one loose), not of nobody.
sec_care(): the twins are taken on the device twin_levers chose, which for a kind without occupants is the hive's own first."""
import sys
p = sys.argv[1]; s = open(p).read()
def r(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
r('''    W.name = (W.H.name_of(nid) if nid else None) or "Abbie Test"
''', '''    W.name = (W.H.name_of(nid) if nid else None) or "Abbie Test"
    if nid is None and table(W).find:                        # (a fixture: the women it can find are the hive's, one held, one loose)
        W.hive["census"].clear()
        held = next(o for d in W.hive["devices"].values() if d is not W.dev for o in d.get("occ") or () if o)
        free = HS.woman(W.H, "panel_loose", seed=seed, age=30.0).id
        W.hive["captives"] += [n for n in (held, free) if n not in W.hive["captives"]]
        for i, x in enumerate((held, free)):
            W.H.s.npcs.index[x]["name"] = ("Abbie Held", "Abbie Loose")[i]
            for med in [W.H.s.npcs.index[x].setdefault("med", {})] + ([W.H.s.npcs.active[x].d.setdefault("med", {})] if x in W.H.s.npcs.active else []):
                med["band"] = "b%d" % i
            W.hive["census"]["b%d" % i] = {"nid": x, "name": "Abbie", "deck": 1, "why": "well", "col": 0, "t": W.H.now(), "pos": [0.5, 60, 0.5]}
        W.name = "Abbie"
''')
r('''    levers = [x for x in levers if x[1] == dev["id"]]
''', '''    levers = [x for x in levers if x[1] == dev["id"] or not C.holds]
''')
open(p, "w").write(s)
