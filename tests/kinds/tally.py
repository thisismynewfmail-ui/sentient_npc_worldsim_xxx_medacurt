"""What is the Tally Spindle's alone (docs/hollow-kinds/tally.md; tests/test_hollow_kind.py runs it after its own checks of
every kind): the vials dim after 60 clock seconds in the world and a game day out of it, the missing alarm with her last
place, the rounds a Keeper reads, the decoy band that works once, the hidden player's silence, a tangle that forgets
nothing and never stops care, the panel's hands."""
from sentient.hollow import dev_tally as T



def band(bed, her):
    b = "%s/%s" % (bed.hive["id"], her.nid)
    her.med["band"] = b
    if her.n is None:
        her.sm.setdefault("med", {})["band"] = b
    return b


def alarms(bed):
    """Counts the hive's missing alarms: [(level, by, nid, pos)]."""
    from sentient.hollow import alarm as AL
    got = []
    real = AL.raise_alarm

    def spy(H, hive, why, level, by=None, nid=None, pos=None):
        got.append((why, level, by, nid, list(pos) if pos else None))
        return real(H, hive, why, level, by, nid=nid, pos=pos)
    AL.raise_alarm = spy
    return got, lambda: setattr(AL, "raise_alarm", real)


def lost(her):
    """Her band comes off (cut from the sleeve): nothing answers for her."""
    her.med.pop("band", None)
    if her.sm.get("med"):
        her.sm["med"].pop("band", None)


class Lying:
    """A thing on the floor."""
    def __init__(self, eid, pos, k="hive_band", n=1):
        self.id, self.pos, self.item = eid, list(pos), {"k": k, "n": n}
        self.thrown_by = None


class Floor:
    """The ground of the stand-in, with places (the game's EntityManager.near and remove)."""
    def __init__(self, was):
        self.items, self.things = was.items, {}
        self.was = was

    def __getattr__(self, k):
        return getattr(self.__dict__["was"], k)

    def near(self, pos, r, kind=None):
        return [e for e in self.things.values() if sum((a - b) ** 2 for a, b in zip(e.pos, pos)) <= r * r]

    def remove(self, eid):
        self.things.pop(eid, None)


def floor(bed):
    f = bed.H.s.entities = Floor(bed.H.s.entities)
    return f


def checks(ctx):
    ck, near = ctx.check, ctx.near

    # ---- the count: every colour from what is true of her
    b = ctx.bed(others=("cradle", "orchard"))
    w = [b.woman("rested") for _ in range(6)]
    for x in w:
        band(b, x)
    for x in w:
        x.n.body.hunger = x.n.body.thirst = 0.1
    w[1].n.body.hunger = 0.7
    w[2].med["hb"] = 0.6
    w[3].n.body.sedation = 0.6
    w[4].n.body.thirst = 0.8
    b.far(5.0)
    cz = b.hive["census"]
    cols = [T.COLOURS[cz["%s/%s" % (b.hive["id"], x.nid)]["col"]] for x in w]
    ck(cols == ["green", "amber", "red", "violet", "amber", "green"], "each vial takes the colour of its wearer (%s)" % cols)
    ck(abs(sum(b.dev["st"]["c"]) - 1.0) < 1e-9 and b.dev["st"]["c"][1] > b.dev["st"]["c"][2] > 0,
       "the drum shows the shares in twentieths, summing to one (%s)" % b.dev["st"]["c"])
    ck(all(T.shares(n)[i] >= 0.05 for n in ([97, 1, 1, 1, 0], [300, 0, 1, 0, 1]) for i in range(5) if n[i]) and
       all(abs(sum(T.shares(n)) - 1) < 1e-9 for n in ([97, 1, 1, 1, 0], [3, 3, 3, 3, 3], [0, 0, 7, 0, 0], [0] * 5)),
       "one vial of a colour is always seen, however many the others are")
    nob = b.woman("rested")
    b.far(5.0)
    ck(all(r["nid"] != nob.nid for r in cz.values()), "a woman without a band is nowhere on the drum")

    # ---- the rounds: read by a Keeper, asked of the Cantor, called once
    rs = T.rounds(b.hive, b.now)
    ck([r["why"] for r in rs] == ["drained", "thirsty", "hungry"] and rs[0]["to"] == "cradle" and rs[1]["to"] == "orchard",
       "the rounds: the drained to a mending, the thirsty and the hungry to a bowl, the most urgent first (%s)"
       % [(r["why"], r["to"]) for r in rs])
    ck(b.dev["proc"]["due"] == 3 and "read" in b.open_chores(), "due vials open the Keeper's reading")
    ck(b.k.read_rounds(b.H, b.hive, b.dev, by="p") is False, "the player's hand is not a Keeper's")
    ck(b.do("read") and "read" not in b.open_chores(), "a Keeper reads them and the chore is done")
    b.far(30.0)
    ck(b.dev["proc"]["due"] == 0, "nobody is called for twice within four game hours")
    b.far(T.ROUND_AGAIN + 60.0, steps=20)
    ck(b.dev["proc"]["due"] == 3, "... and is called for again after it, still in want")

    # ---- in the world a vial goes dark after 60 clock s without a reading, with her last place
    b = ctx.bed(others=("cradle",))
    her, calm = b.woman("rested"), b.woman("rested")
    k = band(b, her)
    band(b, calm)
    got, undo = alarms(b)
    try:
        b.far(5.0)
        place = list(b.hive["census"][k]["pos"])
        lost(her)
        b.far(55.0, steps=11)
        ck(not b.hive["census"][k]["dim"] and not got, "55 s unheard: her vial still glows")
        b.far(10.0, steps=2)
        ck(b.hive["census"][k]["dim"] and len(got) == 1 and got[0][0] == "missing" and got[0][4] == place and got[0][3] == her.nid,
           "60 s unheard: dark, and one missing alarm at her last place (%s)" % got)
        ck(len(b.fx("hollow_missing")) == 1 and b.dev["st"]["dimv"] == 1, "the glass shows it: one hollow_missing, dimv +1")
        b.far(600.0, steps=60)
        ck(len(got) == 1, "a dark vial is told once")
        band(b, her)
        b.far(5.0)
        ck(not b.hive["census"][k]["dim"], "her band back on: the vial glows again")
    finally:
        undo()

    # ---- out of the world: a game day
    b = ctx.bed(others=("cradle",))
    her = b.put("rested", dev=b.other("cradle"), out=True)
    k = band(b, her)
    got, undo = alarms(b)
    try:
        b.far(5.0)
        ck(b.hive["census"][k]["dev"] == b.other("cradle")["id"] and b.hive["census"][k]["col"] == T.VIOLET,
           "out of the world she is read in the device that holds her, asleep in the cradle")
        lost(her)
        b.far(T.GAME_DAY - 60.0, steps=24)
        ck(not b.hive["census"][k]["dim"] and not got, "out of the world: short of a game day unheard, still lit")
        b.far(90.0, steps=3)
        ck(b.hive["census"][k]["dim"] and len(got) == 1, "a game day unheard: dark, the alarm once")
    finally:
        undo()

    # ---- the tangle: the count stands and forgets nothing; care goes on; a Wright's round frees it
    b = ctx.bed(others=("cradle",))
    her = b.woman("rested")
    k = band(b, her)
    b.unit("keeper")
    got, undo = alarms(b)
    try:
        b.far(5.0)
        ck(bool(b.act("tangle")), "the player tangles the spindle")
        b.far(1.0)
        ck(b.dev["st"]["tg"] == 1 and b.dev["proc"]["due"] == 0 and "read" not in b.open_chores(),
           "the tile says tangled, and no Keeper is called to read it")
        ck(b.offers()[("tangle", None)] is None if ("tangle", None) in b.offers() else True, "tangled: not offered again")
        lost(her)
        b.far(T.TANGLE_S - 5.0, steps=10)
        ck(not got and not b.hive["census"][k]["dim"], "a standing drum tells of nobody")
        b.far(10.0)
        ck(b.dev["st"]["tg"] == 0, "after a game hour the tendons let go")
        b.far(40.0, steps=8)
        ck(not got, "the quiet time stood still with the drum: no burst of false alarms at the thaw")
        b.far(30.0, steps=6)
        ck(len(got) == 1, "... and then counts on")
        b.act("tangle")
        b.far(1.0)
        ck(b.k.service(b.H, b.hive, b.dev, b.unit("wright"), b.now) and b.dev["st"]["tg"] == 0
           and "census" not in b.eco.get("freeze", {}), "a Wright's round frees a tangled drum before its hour")
    finally:
        undo()

    # ---- a dark deck counts nobody and cries for nobody
    b = ctx.bed()
    her = b.woman("rested")
    band(b, her)
    b.far(5.0)
    got, undo = alarms(b)
    try:
        b.band("failed")
        lost(her)
        b.far(400.0, steps=40)
        ck(not got, "no power: the drum stands and raises nothing")
    finally:
        undo()

    # ---- the decoy: a band dropped in a hall reads as its last wearer there; a Keeper finds it once
    b = ctx.bed()
    her = b.woman("rested")
    k = band(b, her)
    keeper = b.unit("keeper")
    fl = floor(b)
    got, undo = alarms(b)
    try:
        b.far(5.0)
        lost(her)
        spot = [b.dev["a"][0] + 1.5, b.dev["a"][1] + 0.0, b.dev["a"][2] - 1.5]
        fl.things["e1"] = Lying("e1", spot)
        b.far(200.0, steps=40)
        r = b.hive["census"][k]
        ck(not r["dim"] and not got and r["pos"] == [round(v, 1) for v in spot], "a blank band on the floor answers for her, where it lies")
        far = b.H.s.npcs.active.get(keeper)
        if far is None:
            far = Seen(spot)
            b.H.s.npcs.active[keeper] = far
        far.pos = list(spot)
        b.far(5.0)
        ck("e1" not in fl.things, "a Keeper who stands over it picks it up")
        ck(got == [("missing", T.STRAY_LV, None, None, None)] and b.hive["census"][k]["dim"] and "pos" not in b.hive["census"][k],
           "nobody in it: missing with no last place, alarm +0.1 (%s)" % got)
        fl.things["e2"] = Lying("e2", spot)
        far.pos = [spot[0] + 30.0, spot[1], spot[2]]
        b.far(120.0, steps=24)
        ck(b.hive["census"][k]["dim"] and len(got) == 1, "that vial is not fooled twice")
    finally:
        undo()
        b.H.s.npcs.active.pop(keeper, None)

    # ---- the player's pack: a band carried answers too; a hidden (creative) player's never (F-6)
    for hidden in (False, True):
        b = ctx.bed()
        her = b.woman("rested")
        k = band(b, her)
        b.far(5.0)
        lost(her)
        p = b.H.s.player
        was = getattr(p, "inv", None)
        p.inv = Pack([None, {"k": "hive_band", "n": 1}])
        real, T.player_hidden = T.player_hidden, lambda s, h=hidden: h
        try:
            p.pos = [b.hive["x"] + 3.5, b.hive["y"] + 1.0, b.hive["z"] + 3.5]
            b.far(120.0, steps=24)
            ck(bool(b.hive["census"][k]["dim"]) == hidden,
               "a band in a hidden player's pack is not read" if hidden else "a band in the player's pack walks as her")
        finally:
            T.player_hidden = real
            p.inv = was

    # ---- the hands on the panel: dim, silence, the spare bands
    b = ctx.bed(others=("cradle",))
    her = b.put("rested", dev=b.other("cradle"))
    free = b.woman("rested")
    k, kf = band(b, her), band(b, free)
    got, undo = alarms(b)
    try:
        b.far(5.0)
        p = b.panel(tab="find")
        rows = b.k.find(b.H, b.hive, b.dev, "", "name", 0)
        ck({r["band"] for r in rows} == {k, kf} and all("green" in r["place"] or "violet" in r["place"] for r in rows),
           "find: a row a vial, its colour in words (%s)" % [r["place"] for r in rows])
        p.close()
        c = Row(b, k)
        cf = Row(b, kf)
        V = {v.v: v for v in b.k.controls.verbs}
        ck(V["dim"].when(c) is None and V["silence"].when(c) == "She is still held here.", "held: dim, not silence")
        ck(V["silence"].when(cf) is None and V["dim"].when(cf) is not None, "loose: silence, not dim")
        ck(b.k.do_dim(b.H, b.hive, b.dev, None, k, "p", None) is True and got and got[-1][0] == "missing" and got[-1][1] == T.MISS_LV
           and b.hive["census"][k]["dim"], "a vial pinched out: a false missing alarm at her last place")
        ck(V["dim"].when(Row(b, k)) is not None, "... and none again for ten minutes")
        b.far(T.DIM_HOLD + 5.0, steps=10)
        ck(not b.hive["census"][k]["dim"], "her band speaks on: the vial lights again")
        ck(b.k.do_silence(b.H, b.hive, b.dev, None, kf, "p", None) is True, "a vial silenced")
        lost(free)
        n = len(got)
        b.far(300.0, steps=60)
        ck(b.hive["census"][kf]["dim"] and len(got) == n, "a silenced vial goes dark and nobody is told")
    finally:
        undo()
    b.tray("census", 3.0)
    b.act("bands")
    near("two bands taken by the hand", b.tray("census"), 1.0, tol=0.01)
    b.act("bands")
    near("... then the last", b.tray("census"), 0.0, tol=0.01)
    ck(T._when_dim(Row(b, "none")) is not None, "no row of a woman unknown")

    # ---- the hive's own rhythm: the blanks bud, closed form; the Cantor's decision lays the drum out anew
    x, y = ctx.bed(), ctx.bed()
    for q in (x, y):
        q.tray("census", 0.0)
    x.far(1200.0, steps=1)
    y.far(1200.0, steps=1200)
    near("blank bands: one step of a day as 1200 of a second", x.tray("census"), y.tray("census"), tol=1e-3)
    b = ctx.bed()
    her = b.woman("rested")
    band(b, her)
    b.far(5.0)
    s0 = b.dev["st"]["sort"]
    b.eco["cantor_t"] = b.now
    b.far(1.0)
    ck(b.dev["st"]["sort"] == s0 + 1, "the Cantor decides: the ledger is re-sorted")
    b.eco["cantor_t"] = b.now
    b.far(1.0)
    ck(b.dev["st"]["sort"] == s0 + 1, "... and stands as it is when nothing in it changed")
    n = b.H.s.npcs.index[her.nid]
    n["alive"] = False
    her.n.state = "dead"
    b.far(200.0, steps=40)
    ck(not any(r["nid"] == her.nid for r in b.hive["census"].values()) and not b.fx("hollow_missing"),
       "a wrist that will never answer: the vial is emptied, nobody is sought")


class Seen:
    """A Keeper as the count looks for one: somewhere, alive."""
    def __init__(self, pos):
        self.pos, self.alive, self.id, self.d = list(pos), True, "u_keeper", {}


class Pack:
    def __init__(self, slots):
        self.slots = slots


class Row:
    """A verb's context on a find row (panel.Ctx, as far as `when` reads it)."""
    def __init__(self, bed, band_):
        r = bed.hive["census"].get(band_) or {}
        self.row = {"_rec": r, "_nid": r.get("nid"), "band": band_}
        self.hive, self.dev, self.now = bed.hive, bed.dev, bed.now
