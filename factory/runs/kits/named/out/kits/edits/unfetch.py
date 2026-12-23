"""The loose women are WP-30's (600efcf: catch, foresee, turned_away): my own fetch goes; what theirs has not stays - a move under way is
not replaced by a rest, a landing's session clock starts at her ETA.  argv[1]: the root (the tree or a state)."""
import re, sys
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
    return s


sub("sentient/hollow/alloc.py", [
    ('''        if kd is None:
            if st == "done" and not leaving:              # (loose out of the world: a Keeper brings her to holding)
                out.append((2, nid, plan.holding, "done", c))
            continue
''', '''        if kd is None:
            continue
'''),
])
# ---------------------------------------------------------------- background: move without a walk, no at_large, no fetch
p = W + "sentient/hollow/background.py"
s = open(p, encoding="utf-8").read()
a = s.index("def at_large(H, hive, nid, sm):")
b = s.index("def _stale(H, hive, m, sm):")
s = s[:a] + s[b:]
a = s.index("def fetch(H, hive, nid, to, ")
b = s.index("def adopt(H, hive, now):")
s = s[:a] + s[b:]
for x, y in (('''    fetch(H, hive, nid, to, ...)   the same for a woman loose out of the world: a Keeper's walk to her first (at_large)
''', ""), ('''    world - no move re-takes her, but the one of the Keeper sent to fetch her: "walk"), or no longer in the place it was
    planned from (moved meanwhile by another hand: the dark's moves, a put, a release)."""
    return (_loose(sm) and m.get("walk") is None) or _place_id(H, hive, m.get("id"), sm) != m.get("from")
''', '''    world - no move re-takes her), or no longer in the place it was planned from (moved meanwhile by another hand: the
    dark's moves, a put, a release)."""
    return _loose(sm) or _place_id(H, hive, m.get("id"), sm) != m.get("from")
'''), ('''fb=(), now=None, end_t=None, walk=None):
''', '''fb=(), now=None, end_t=None):
'''), ('''    if _loose(sm) and walk is None:                 # (walk: fetch, below - a Keeper is on his way to her)
''', '''    if _loose(sm):
'''), ('''    t = now + max(0.0, _num(walk))
''', '''    t = now
'''), ('''    if walk is not None:
        m["walk"] = round(_num(walk), 1)
''', "")):
    assert s.count(x) == 1, (s.count(x), x[:80])
    s = s.replace(x, y)
compile(s, p, "exec"); open(p, "w", encoding="utf-8").write(s)
sub("sentient/hollow/cantor.py", [
    ('''    in devices and pens, in the world and out of it, those loose in its halls out of the world whom a Keeper can fetch
    (background.at_large), never one loose in the world, the gallery's or one in transit - the devices
''', '''    in devices and pens, in the world and out of it, never a loose one, the gallery's or one in transit - the devices
'''),
    ('''        loose = where is None and pen is None
        if loose and BG.at_large(H, hive, nid, sm) is None:
            continue                                    # (loose in the world - its Keepers' to catch - or out of their
            #                                              reach, the gallery's, in the Maw's passage: not the allocator's)
''', '''        if where is None and pen is None:
            continue                                    # (loose, the gallery's, in the Maw's passage: not the allocator's)
'''),
    ('''            c = _cand(H, hive, cs, plan, nid, sm, where, pen, now, roster_of, standing, standing_to)
            if loose:                                   # (out of the world: a Keeper fetches her - background.fetch -, a
                c.update({"dev": None, "kind": None, "hall": None, "st": "done", "loose": True,     # finished one, to
                          "deck": max(1, int(BG.deck_at(hive, sm.get("pos")) or 1))})               # work or to rest)
            cands.append(c)
''', '''            cands.append(_cand(H, hive, cs, plan, nid, sm, where, pen, now, roster_of, standing, standing_to))
'''),
    ('''                take = BG.fetch if c.get("loose") else BG.move
                got = take(H, hive, nid, m.dest, why=m.why, prio=int(m.prio), fb=fb, now=now, end_t=m.end_t)
''', '''                got = BG.move(H, hive, nid, m.dest, why=m.why, prio=int(m.prio), fb=fb, now=now, end_t=m.end_t)
'''),
])
# ---------------------------------------------------------------- the suite
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()
a = s.index("# ====================================================================== nobody left lying on the floor")
b = s.index("def _d(t, t0):")
s = s[:a] + '''# ====================================================================== on her way
def keeper(H, hive, uid="k0", at=None):
    """A living Keeper of the hive, out of the world where his record left him (the hive's centre, or `at`); the hive's
    Cantor with him (without one the eldest Keeper takes up the chord)."""
    pos = list(at) if at is not None else [hive["x"] + 0.5, hive["y"] + 1.0, hive["z"] + 0.5]
    for u, caste in (("c0", "cantor"), (uid, "keeper")):
        if u not in hive["units"]:
            H.s.npcs.index[u] = {"id": u, "name": u, "first": u, "sex": "m", "age": 900.0, "alive": True, "ax": "hollow",
                                 "species": "hollow", "hcaste": caste, "pos": list(pos)}
            hive["units"].append(u)
    hive["cantor"] = "c0"
    if not hive.get("bounds"):                                  # (its walls, as the manager keeps them: the plan's extent)
        at_ = [d["a"] for d in hive["devices"].values()] + [c for p in hive.get("pens") or () for c in p.get("cells") or ()]
        hive["bounds"] = [min(a[0] for a in at_) - 6, min(a[2] for a in at_) - 6,
                          max(a[0] for a in at_) + 6, max(a[2] for a in at_) + 6]
    if not hasattr(H, "inside"):                                # (the manager's own, for the castes' background)
        H.inside = types.MethodType(HollowManager.inside, H)
    return uid


def standing(seed=1):
    """A move under way: no later decision turns her round to rest because her session is over, and her new session's
    clock starts when she arrives, whatever the beat that lands her."""
    from sentient.hollow import background as BG

    # the plan: a woman whose session is over and whom a need took; an exit rule of her place goes before it
    over = cand("a", seen=False, st="done", kind="organ", dev="d_organ", appt=True, appt_p=1.0, appt_to="d_loom")
    worn = cand("b", seen=False, st="done", kind="organ", dev="d_organ", appt=True, appt_p=1.0, appt_to="d_loom",
                med={"hoarse": 0.95})
    free = cand("c", seen=False, st="done", kind="organ", dev="d_organ")
    ex = {x[1]: (x[0], x[3]) for x in A.exits(snap([over, worn, free]), random.Random(1))}
    check("a" not in ex and ex.get("c") == (2, "done") and ex.get("b", (0, ""))[0] == 2,
          "standing: a finished woman already on her way to work is not turned round to rest by the next decision; one with "
          "no move goes to rest, and an exit rule of her place still goes before a move (%s)" % (ex,))

    # a hive: she is in a bed, a move to another machine lands in a long beat
    H, hive, _ = world(0)
    keeper(H, hive)
    n = HS.woman(H, "w0", seed=3)
    HS.hold_out(H, hive, one(H, hive, "berth"), n)
    t0 = H.now()
    kept = {}
    for name, kind, end in (("kept", "loom", t0 + 330.0), ("none", "dynamo", None)):
        dev = one(H, hive, kind)
        m = BG.move(H, hive, "w0", dev["id"], why="reassign:loom", now=H.now(), end_t=end)
        eta = m["eta"]
        hive["eco"]["cantor_t"] = t0 + 1e6                      # (no decision within the look)
        HS.run(H, hive, 120.0 * (1 + int((eta - H.now()) // 120.0)), dt=120.0)
        tk = H.s.npcs.index["w0"].get("taken") or {}
        kept[name] = (tk.get("end_t"), eta, D.session_s(H, hive, dev, 0, H.s.npcs.index["w0"].get("med")), tk.get("dev") == dev["id"])
    e, eta, cap, there = kept["kept"]
    check(there and e == round(t0 + 330.0, 1), "standing: moved to go on with a session another place cut short, she keeps its end "
          "(%s, not %s)" % (e, round(eta + (cap or 0), 1)))
    e, eta, cap, there = kept["none"]
    check(there and cap and abs(e - (eta + cap)) < 0.2, "standing: a new session's clock starts as she arrives (%s), not at the beat "
          "that lands her: its end %s, %s s on" % (eta, e, cap))


''' + s[b:]
for x, y in (('''  * loose      a woman set down at a stand out of the world: a Keeper fetches her, as in it - and only a Keeper;
''', '''  * standing   a move under way: not turned round to rest by the next decision; a new session's clock from her arrival;
'''),):
    assert s.count(x) == 1, (s.count(x), x[:80])
    s = s.replace(x, y)
s, n = re.subn(r"(UNIT = \([^)]*\bchosen, )loose\b", r"\1standing", s)
assert n == 1, "UNIT"
for w in ("BG.fetch", "at_large", "set_down(", "stage(H"):
    assert w not in s, w
compile(s, p, "exec"); open(p, "w", encoding="utf-8").write(s)
print("ok", W)
