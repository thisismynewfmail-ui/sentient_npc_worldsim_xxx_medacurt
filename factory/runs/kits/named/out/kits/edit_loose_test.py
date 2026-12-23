W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits/"
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()


def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


sub('''# ====================================================================== four days alone
''', '''# ====================================================================== nobody left lying on the floor
def keeper(H, hive, uid="k0", at=None):
    """A living Keeper of the hive, out of the world where his record left him (the hive's centre, or `at`)."""
    pos = list(at) if at is not None else [hive["x"] + 0.5, hive["y"] + 1.0, hive["z"] + 0.5]
    H.s.npcs.index[uid] = {"id": uid, "name": "Keeper %s" % uid, "first": uid, "sex": "m", "age": 900.0, "alive": True,
                           "species": "hollow", "hcaste": "keeper", "ax": "hollow", "pos": pos}
    hive["units"].append(uid)
    return uid


def stage(H, nid):
    return (H.s.npcs.index[nid].get("taken") or {}).get("stage")


def set_down(H, hive, kind="loom", nid="w0", why="bound"):
    """A woman of the hive held in `kind` out of the world and let go there: loose at its stand."""
    dev = one(H, hive, kind)
    n = HS.woman(H, nid, seed=3)
    got = HS.hold_out(H, hive, dev, n)
    H.devices.release_record(nid, why)
    return dev, got


def loose(seed=1):
    """Out of the world nobody sees a woman the session clock set down at a stand: the hive's Keepers fetch her as they do
    in the world - and only they."""
    from sentient.hollow import background as BG
    from sentient.hollow import cantor as C

    # one Keeper alive: the next decision sends him; she is in a place again as soon as he has walked there and back
    H, hive, _ = world(0)
    keeper(H, hive)
    dev, got = set_down(H, hive)
    check(got is None and stage(H, "w0") == "loose" and "w0" not in (dev["occ"] or ()),
          "loose: set down at the loom's stand by the session clock's bound (%r, %s)" % (got, stage(H, "w0")))
    t0 = H.now()
    walk = BG.at_large(H, hive, "w0", H.s.npcs.index["w0"])
    C.decide(H, hive, t0, False)
    m = BG.pending(hive, "w0") or {}
    hers = sum(lg["t1"] - lg["t0"] for lg in m.get("legs") or ())
    check(walk and m.get("walk") == round(walk, 1) and abs(m["eta"] - (t0 + walk + hers)) < 0.3 and m["legs"][0]["t0"] >=
          round(t0 + walk, 1) - 0.11,
          "loose: a decision sends a Keeper for her: his walk to her (%s s), then the two of them to %s (%.0f s): there "
          "at %+.0f s" % (m.get("walk"), m.get("to"), hers, _d(m.get("eta"), t0)))
    HS.run(H, hive, GH * 1.5, dt=20.0)
    check(stage(H, "w0") in ("held", "pen"), "loose: a game hour and a half later she is in a place of the hive's again "
          "(%s, %s)" % (stage(H, "w0"), (H.s.npcs.index["w0"]["taken"] or {}).get("dev")))

    # the same clock times at every cadence: the landing at its ETA, whatever the beats' step
    at = {}
    for dt in (1.0, 20.0, 120.0):
        H, hive, _ = world(0)
        keeper(H, hive)
        set_down(H, hive)
        t0 = H.now()
        C.decide(H, hive, t0, False)
        m = dict(BG.pending(hive, "w0") or {})
        hive["eco"]["cantor_t"] = t0 + 1e6                      # (no second decision within the look)
        HS.run(H, hive, 240.0, dt=dt)
        rec = H.s.npcs.load_record("w0")
        at[dt] = (m.get("to"), round(_d(m.get("eta"), t0), 1), stage(H, "w0"),
                  round(_d(((H.s.npcs.index["w0"].get("taken") or {}).get("end_t")), t0), 1), bool(rec.get("ahold")))
    check(len(set(at.values())) == 1 and at[1.0][2] == "held", "loose: the same place, the same ETA and the same end of "
          "her new session beaten every 1, 20 and 120 clock s (%s)" % (at,))

    # nobody to send
    for what in ("no Keeper", "his Keeper dead", "her Keeper beyond the walls", "she beyond the walls", "she in the world"):
        H, hive, _ = world(0)
        if what != "no Keeper":
            keeper(H, hive, at=(4000.5, 61.0, 4000.5) if "her Keeper" in what else None)
        set_down(H, hive)
        sm = H.s.npcs.index["w0"]
        if what == "his Keeper dead":
            H.s.npcs.index["k0"]["alive"] = False
        if "beyond" in what:
            H.inside = lambda hv, pos, pad=0.0: abs(pos[0] - hv["x"]) <= 128 and abs(pos[2] - hv["z"]) <= 128
        if what == "she beyond the walls":
            sm["pos"] = [4000.5, 61.0, 4000.5]
        if what == "she in the world":
            H.s.npcs.active["w0"] = HS.npc_of(H, "w0")
        snap_ = C.snapshot(H, hive, H.now())
        C.decide(H, hive, H.now(), False)
        check(BG.at_large(H, hive, "w0", sm) is None and not [c for c in snap_["cands"] if c["nid"] == "w0"]
              and BG.pending(hive, "w0") is None and BG.fetch(H, hive, "w0", one(H, hive, "berth")["id"]) == "loose"
              and not [o for o in hive["orders"] if o.get("id") == "w0"],
              "loose: %s - nobody is sent for her out of the world, no move, no order" % what)

    # let go by somebody else while a move of hers was under way: that move is dropped, as before
    H, hive, _ = world(0)
    keeper(H, hive)
    d0 = one(H, hive, "loom")
    n = HS.woman(H, "w0", seed=3)
    HS.hold_out(H, hive, d0, n)
    BG.move(H, hive, "w0", one(H, hive, "berth")["id"], why="done", now=H.now())
    H.devices.release_record("w0", "freed")
    m = BG.pending(hive, "w0")
    BG.moves(H, hive, H.now())
    check(m is not None and BG.pending(hive, "w0") is None, "loose: a move planned from her place is dropped when she is let "
          "go before it lands (a Keeper sent after that is a new one)")

    # she comes into the world on the way: the order goes on with a Keeper there
    H, hive, _ = world(0)
    keeper(H, hive)
    set_down(H, hive)
    BG.fetch(H, hive, "w0", one(H, hive, "berth")["id"], why="done", now=H.now())
    H.s.npcs.active["w0"] = HS.npc_of(H, "w0")
    BG.moves(H, hive, H.now())
    o = [x for x in hive["orders"] if x.get("id") == "w0"]
    check(BG.pending(hive, "w0") is None and len(o) == 1 and o[0]["to"] == one(H, hive, "berth")["id"],
          "loose: come into the world on the way, the move is an order for a Keeper there (%s)" % (o,))


def _d(t, t0):
    return (t - t0) if isinstance(t, (int, float)) else float("nan")


# ====================================================================== four days alone
''')
sub('''    HS.fill(H, hive, max(8, int(H.capacity_of(hive) * fill)), seed=seed)
''', '''    HS.fill(H, hive, max(8, int(H.capacity_of(hive) * fill)), seed=seed)
    for i in range({"small": 2, "medium": 3}.get(size, 4)):
        keeper(H, hive, "k%d" % i)
''')
sub('''UNIT = (usable, jam_mask, unseen, locks, chosen)
''', '''UNIT = (usable, jam_mask, unseen, locks, chosen, loose)
''')
sub('''  * days       a small,''', '''  * loose      a woman set down at a stand out of the world: a Keeper fetches her, as in it - and only a Keeper;
  * days       a small,''')
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok")
