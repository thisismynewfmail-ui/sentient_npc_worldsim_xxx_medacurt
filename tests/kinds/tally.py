"""What is the Tally Spindle's alone (docs/hollow-kinds/tally.md; tests/test_hollow_kind.py runs it after its own checks of
every kind): the vials dim after 60 clock seconds in the world and a game day out of it, the missing alarm with her last
place, the rounds a Keeper reads, the decoy band that works once, the hidden player's silence, a tangle that forgets
nothing and never stops care, the panel's hands."""
import copy
import json
import math
import os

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


def _dims(bed, her, t):
    """Banded and loose; a beat later her band is cut off: a minute on, her vial goes dark (fx hollow_missing)."""
    if t == 0:
        bed.reach_her = bed.woman("rested")
        band(bed, bed.reach_her)
        bed.far(5.0)
        lost(bed.reach_her)


def _held(bed, her, t):
    if t == 0:
        her = bed.woman("rested")
        bed.hive.setdefault("pens", []).append({"id": "reach", "occ": [her.nid]})
        band(bed, her)
        bed.far(5.0)


def _loose(bed, her, t):
    if t == 0:
        band(bed, bed.woman("rested"))
        bed.far(5.0)


# (the two verbs of a find row need an open find page with her on it: the runner has to search for her)
REACH = {"hollow_missing": _dims, "verb:dim": _held, "verb:silence": _loose}


def told(bed):
    """What the hive's minds are told: [(why, nid, pos)]."""
    from sentient.hollow import alien_mind as AM
    got = []
    real = AM.on_alarm

    def spy(H, hive, why, nid, by, pos=None):
        got.append((why, nid, [round(v, 1) for v in pos] if pos else None))
        return real(H, hive, why, nid, by, pos=pos)
    AM.on_alarm = spy
    return got, lambda: setattr(AM, "on_alarm", real)


def keeper_at(bed, pos):
    """A Keeper of the hive in the world, at pos."""
    u = Seen(pos)
    bed.H.s.npcs.active[bed.unit("keeper")] = u
    return u


def find(bed, her, by="name"):
    """The panel's own search for her, through the real messages: (panel, [rows])."""
    p = bed.panel(tab="find")
    bed.wait(2.0)
    got = p._send({"t": "hdev_find", "pos": list(bed.dev["a"]), "q": her.sm["name"][:12], "by": by, "page": 0, "rid": 7})
    return p, [r for m in got if m.get("t") == "hdev_found" for r in m["rows"]]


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
        note = {r["band"]: r["note"] for r in rows}
        ck(set(note) == {k, kf} and note[k].startswith("violet, asleep - seen ") and note[kf].startswith("green, well - seen ")
           or set(note) == {k, kf} and note[k].startswith("green, well - seen "),
           "find: a row a vial, its colour, her state and when it was read on a line of their own (%s)" % note)
        ck(all(len(r["note"]) <= 60 and (r["place"] is None or len(r["place"]) <= 40) for r in rows) and
           {r["band"]: r["place"] for r in rows}[k] == "Recovery Wing",
           "... and the hall alone for her place: nothing the browser would cut (%s)" % [r["place"] for r in rows])
        p.close()
        from sentient.hollow.hive2 import ROOM_TITLES
        row = [r for r in rows if r["band"] == k][0]
        long = [w for w in ("%s, deck 3" % T.hall_words({"hall": h, "deck": 3}) for h in ROOM_TITLES) if len(w) > 26 or w.startswith("The ")]
        ck(not long and not row["town"] and not row["ago"], "... no hall's line is longer than the 26 letters the browser shows whole, its deck among them, and nothing stands before it (%s)" % long)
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

    # ---- the same two hands through the real messages: offered on a find row only where they fit, and they do it
    b = ctx.bed(others=("cradle",))
    her, free = b.put("rested", dev=b.other("cradle")), b.woman("rested")
    k, kf = band(b, her), band(b, free)
    b.far(5.0)
    p, rows = find(b, free)
    acts = {r["band"]: r["acts"] for r in rows}
    ck(acts.get(kf) == ["silence"] and not p.raw("dim", None, kf).ok and p.raw("silence", None, kf).ok and
       b.hive["census"][kf].get("silent") is True, "the panel: a loose woman's row offers silence alone, and it holds")
    p, rows = find(b, her)
    acts = {r["band"]: r["acts"] for r in rows}
    ck(acts.get(k) == ["dim"] and not p.raw("silence", None, k).ok and p.raw("dim", None, k).ok and b.hive["census"][k]["dim"],
       "... a held one's row dim alone, and it goes dark")
    v = b.k.vals(b.H, b.hive, b.dev, None, None, None)
    ck(v["all"] == 2 and v["n4"] == 50 and v["banded"] == "0 of 1", "the bars are of a hundred, the hooks' board says how many (%s)" % v)

    # ---- creative (F-6): what the hidden player did is never cried out later, by the drum or to the hive's minds
    for hidden in (False, True):
        b = ctx.bed(others=("cradle",))
        if hidden:
            b.H.s.player.gamemode = "creative"
        her = b.put("rested", dev=b.other("cradle"))
        k = band(b, her)
        b.far(5.0)
        b.let_out(her, "freed")
        b.H.escaped(her.nid, b.hive) if hasattr(b.H, "escaped") else lost(her)
        got, undo = alarms(b)
        ears, undo2 = told(b)
        try:
            b.far(5.0)
            b.H.s.player.gamemode = "survival"           # (and coming back does not set it off either)
            b.far(T.DIM_IN + 10.0, steps=14)
            r = b.hive["census"][k]
            ck(r["dim"] and (len(got), len(ears)) == ((0, 0) if hidden else (1, 1)) and len(b.fx("hollow_missing")) == 1,
               "a banded woman freed by the %s player: her vial goes dark, the hive is %s" % (("hidden", "not told") if hidden else ("seen", "told")))
        finally:
            undo()
            undo2()

    # ---- ... nor what was done then under a drum that counted nobody: tangled, or on a dark deck; nor after a save
    for how in ("tangled", "dark", "tangled, saved"):
        for hidden in (False, True):
            b = ctx.bed(others=("cradle",))
            her = b.put("rested", dev=b.other("cradle"))
            k = band(b, her)
            b.far(5.0)
            if hidden:
                b.H.s.player.gamemode = "creative"
            if how == "dark":
                b.band("failed")
            else:
                b.act("tangle")
            b.let_out(her, "freed")
            b.H.escaped(her.nid, b.hive) if hasattr(b.H, "escaped") else lost(her)
            b.far(5.0)
            b.H.s.player.gamemode = "survival"
            if how == "tangled, saved":
                b.dev["proc"], b.hive["census"] = json.loads(json.dumps(b.dev["proc"])), json.loads(json.dumps(b.hive["census"]))
            got, undo = alarms(b)
            ears, undo2 = told(b)
            try:
                b.far(T.TANGLE_S, steps=10)
                if how == "dark":
                    b.band("full")
                b.far(T.DIM_IN + 30.0, steps=18)
                ck(T.turning(b.hive, b.dev, b.now) and b.hive["census"][k]["dim"] and
                   (len(got), len(ears)) == ((0, 0) if hidden else (1, 1)),
                   "freed by the %s player with the drum %s: it turns again and the hive is %s (%s)"
                   % (("hidden", how, "not told", got) if hidden else ("seen", how, "told", len(got))))
                if her.nid not in b.hive["captives"]:
                    b.hive["captives"].append(her.nid)
                band(b, her)
                b.far(5.0)
                ck(not b.hive["census"][k]["dim"], "... taken again: her vial glows")
                lost(her)
                n = len(got)
                b.far(T.DIM_IN + 10.0, steps=14)
                ck(len(got) == n + 1, "... heard again and truly lost: told")
            finally:
                undo()
                undo2()

    # ---- a band laid down hidden while the drum stood: nobody is sent for it afterwards, not for a woman lost later either
    for hidden in (False, True):
        for late in (False, True):
            b = ctx.bed()
            her = b.woman("rested")
            k = band(b, her)
            fl = floor(b)
            b.far(5.0)
            if hidden:
                b.H.s.player.gamemode = "creative"
            b.act("tangle")
            spot = [b.dev["a"][0] + 1.5, b.dev["a"][1] + 0.0, b.dev["a"][2] - 1.5]
            fl.things["e1"] = Lying("e1", spot)
            if not late:
                lost(her)
            b.far(5.0)
            b.H.s.player.gamemode = "survival"
            u = keeper_at(b, [spot[0] + 20.0, spot[1], spot[2]])
            got, undo = alarms(b)
            ears, undo2 = told(b)
            try:
                b.far(T.TANGLE_S, steps=10)
                fl.things["e9"] = fl.things.pop("e1")       # (after a load the band has another id)
                fl.things["e9"].id = "e9"
                b.far(5.0)
                lost(her)
                b.far(T.STRAY_CALL + 20.0, steps=12)
                ck([e[0] for e in ears] == ([] if hidden else ["stray"]) and not got,
                   "a band laid by the %s player under a tangled drum, she %s: %s"
                   % ("hidden" if hidden else "seen", "lost later" if late else "lost then", "nobody is sent" if hidden else "the Keepers are sent"))
                u.pos = list(spot)
                b.far(5.0)
                ck(not fl.things and b.hive["census"][k]["dim"] and len(got) == (0 if hidden else 1), "... found: %s" % ("nobody is told" if hidden else "told once"))
                b.far(1.0)
                ck(not b.dev["proc"].get("hid_b"), "... and its place is forgotten with it")
            finally:
                undo()
                undo2()

    # ---- a lone band on the floor while the player is hidden: nobody sent, nobody told, though nothing says whose it is
    for hidden in (False, True):
        b = ctx.bed()
        if hidden:
            b.H.s.player.gamemode = "creative"
        her = b.woman("rested")
        k = band(b, her)
        fl = floor(b)
        b.far(5.0)
        lost(her)
        spot = [b.dev["a"][0] + 1.5, b.dev["a"][1] + 0.0, b.dev["a"][2] - 1.5]
        fl.things["e1"] = Lying("e1", spot)
        u = keeper_at(b, [spot[0] + 20.0, spot[1], spot[2]])
        got, undo = alarms(b)
        ears, undo2 = told(b)
        try:
            b.far(T.STRAY_CALL + 20.0, steps=12)
            ck([e[0] for e in ears] == ([] if hidden else ["stray"]) and not got,
               "a lone band for %d s: %s" % (T.STRAY_CALL, "the player hidden, nobody is sent" if hidden else "the Keepers are sent to look"))
            u.pos = list(spot)
            b.far(5.0)
            ck("e1" not in fl.things and b.hive["census"][k]["dim"] and len(got) == (0 if hidden else 1) and
               len(ears) == (0 if hidden else 2), "... found by a Keeper: %s" % ("and nobody is told" if hidden else "missing, told once"))
        finally:
            undo()
            undo2()

    # ---- carried in the pack: the Keepers come after it, and see who carries it; the band stays his
    b = ctx.bed()
    her = b.woman("rested")
    k = band(b, her)
    b.far(5.0)
    lost(her)
    p = b.H.s.player
    was, p.inv = getattr(p, "inv", None), Pack([{"k": "hive_band", "n": 2}])
    p.pos = [b.hive["x"] + 3.5, b.hive["y"] + 1.0, b.hive["z"] + 3.5]
    b.unit("keeper")
    b.far(T.STRAY_UNSEEN + 100.0, steps=20)
    ck(not b.hive["census"][k]["dim"], "a band in the pack and no Keeper anywhere near: nobody finds it from afar")
    b.hive["census"][k].pop("calls", None)
    u = keeper_at(b, [p.pos[0] + 20.0, p.pos[1], p.pos[2]])
    got, undo = alarms(b)
    ears, undo2 = told(b)
    try:
        b.far(T.STRAY_CALL + 20.0, steps=12)
        ck(ears == [("stray", None, [round(v, 1) for v in p.pos])] and not got and not b.hive["census"][k]["dim"],
           "a band carried through the halls: the Keepers are sent to where it walks (%s)" % ears)
        u.pos = [p.pos[0] + 1.0, p.pos[1], p.pos[2]]
        b.far(5.0)
        r = b.hive["census"][k]
        ck(r["dim"] and r.get("fooled") and "pos" not in r and got == [("missing", T.STRAY_LV, None, None, None)] and
           p.inv.slots == [{"k": "hive_band", "n": 2}], "a Keeper beside the carrier ends it: missing with no last place, the bands still in the pack")
        b.far(200.0, steps=40)
        ck(len(got) == 1 and len(ears) == 2, "... once: the same band does not answer for her again")
    finally:
        undo()
        undo2()
        p.inv = was

    # ---- a woman who died after she got away: no lone band speaks for her
    b = ctx.bed()
    her = b.woman("rested")
    k = band(b, her)
    fl = floor(b)
    b.far(5.0)
    lost(her)
    b.hive["captives"].remove(her.nid)
    b.H.s.npcs.index[her.nid]["alive"] = False
    her.n.state = "dead"
    fl.things["e1"] = Lying("e1", [b.dev["a"][0] + 1.5, b.dev["a"][1], b.dev["a"][2] - 1.5])
    b.far(100.0, steps=20)
    ck(k not in b.hive["census"] and "e1" in fl.things and not b.fx("hollow_missing"),
       "dead, and out of the captives' list: her vial is hung blank though a lone band lies in the hall")

    # ---- a damaged save heals
    bad = []
    for where, junk in (("tray", ({"census": "x"}, {"census": None}, {"census": math.nan}, {"census": -5}, None, [])),
                        ("st", (None, {"c": "x", "sort": "y", "tg": "z", "dimv": None, "bd": []})),
                        ("proc", (None, {"tangle_until": "x", "dim_t": None, "sort_t": [], "due": "q"}, {"hid_t": "x", "hid_b": 5}, {"hid_b": [1, ["a"], ["x", None, 2]]})),
                        ("census", ([], {"a": None}, {"a": {}}, {"a": {"nid": [1]}}, {"a": {"nid": "w0", "col": 1, "why": ["x"]}},
                                    {"a": {"nid": "w0", "col": 2, "why": "drained", "name": " ", "deck": "2", "q": "y", "pos": "zz"}},
                                    {"a": {"nid": "w0", "col": math.inf, "hall": 7, "name": None}},
                                    {"a": {"nid": "w0", "stray": ["a"]}}, {"a": {"nid": "w0", "stray": {}, "calls": "x", "called": []}},
                                    {"a": {"nid": "w0", "why": "hungry", "col": 1, "kind": ["x"], "dev": [1]}}, {"a": {"nid": "w0", "hall": {"a": 1}, "dev": {}}}))):
        for v in junk:
            for first in ("work", "vals", "find", "read", "collect"):
                b = ctx.bed()
                her = b.woman("rested")
                band(b, her)
                spot = [b.dev["a"][0] + 1.5, b.dev["a"][1], b.dev["a"][2] - 1.5]
                floor(b).things["e1"] = Lying("e1", spot)       # (a lone band lies there: the count of the loose ones is walked too)
                (b.hive if where == "census" else b.dev)[where] = copy.deepcopy(v)
                does = {"work": lambda: b.k.work(b.H, b.hive, b.dev, 5.0, b.now), "vals": lambda: b.k.vals(b.H, b.hive, b.dev, None, None, None),
                        "find": lambda: b.k.find(b.H, b.hive, b.dev, "a", "name", 0), "read": lambda: b.k.read_rounds(b.H, b.hive, b.dev, by="hive"),
                        "collect": lambda: b.k.collect(b.H, b.hive, b.dev, by="hive")}
                try:
                    does[first]()
                    does["work"]()
                    does["vals"]()
                    if len(b.hive["census"]) not in (1, 2) or sum(b.dev["st"]["c"]) < 0.99:
                        bad.append((where, v, first, "not healed"))
                except Exception as e:
                    bad.append((where, v, first, repr(e)))
    ck(not bad, "junk in a save, whatever is asked first: the next beat counts again (%s)" % bad[:3])

    # ---- the bands on the hooks are on the tile: taken, they are gone from the machine
    b = ctx.bed()
    b.tray("census", 5.0)
    b.far(1.0)
    n5 = b.dev["st"]["bd"]
    b.act("bands")
    ck((n5, b.dev["st"]["bd"]) == (5, 3), "the tile says how many bands hang on the hooks (%s, then %s)" % (n5, b.dev["st"]["bd"]))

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

    # ---- the body in the browser: what it shows is what the hive's tile says
    r = ctx.node(CLIENT, {"three": "file://" + os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "web", "lib", "three.module.min.js"))})
    if r is not None:
        ck(r["teeth"][0] > 5 and r["teeth"][1:] == [0, 0, 0, 0], "the drum turns with power, and stands without (0), in a dark deck (0.04), tangled and switched off (%s)" % r["teeth"])
        ck(r["lit"] > 0.5 and r["dark"] <= 0.15, "a broken drum's lights sink (%.2f, then %.2f)" % (r["lit"], r["dark"]))
        ck(r["step"] <= 0.201, "... and none of them jumps (%.3f a frame)" % r["step"])
        ck(r["bands"] == [0, 4, 12, 12, 0, 0, 0], "as many bracelets hang on the comb as bands are spare (%s)" % r["bands"])
        ck(r["columns"] == [5, 2, 1, 1, 1], "the lectern's columns stand at the shares (%s)" % r["columns"])
        ck(sum(r["vials"]) == 231 and abs(r["vials"][0] - 115.5) < 1 and not r["ghosts"], "231 vials show the shares, a broken socket never a light (%s, %s)" % (r["vials"], r["ghosts"]))


# the kind's own build() and frame() on plain meshes: no renderer, no page
CLIENT = """
const THREE = await import(DATA.three), K = (await import('./js/hollow/kind_tally.js')).default;
const mat = new Proxy({}, { get: (t, k) => (k === 'mv' ? () => mat : mat) });
const mesh = (g, m, dv, to) => { const o = new THREE.Mesh(g); o.userData.dv = dv; to.add(o); return o; };
const D = { S: { g: {}, m: mat }, _nearGroup: (v, to) => { const g = new THREE.Group(); to.add(g); return g; }, _static() {}, _mesh: mesh, _farGeo() {}, _memb: (v, dv) => dv,
  _inst(g, m, dv, n, to, col) { const o = new THREE.InstancedMesh(g, undefined, n); o.userData.dv = dv; if (col) o.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); to.add(o); return o; } };
const make = (st, pw = 1) => { const dev = { st: Object.assign({ c: [0.5, 0.2, 0.1, 0.1, 0.1], sort: 0, tg: 0, dimv: 0, bd: 4 }, st), cfg: {}, u: { uLL: {}, uGlowC: {} }, seed: 7, pw, pwK: 1, glowK: 1, ph: 0, gBroken: false }, v = { grp: new THREE.Group() }; K.build(D, dev, v); return [dev, v]; };
let t = 0;
const run = (dev, v, s) => { for (let k = 0; k < s * 20; k++) { t += 0.05; K.frame(D, dev, v, { t, dt: 0.05, full: true }); } };
const teeth = [[{}, 1], [{}, 0], [{}, 0.04], [{ tg: 1 }, 1], [{ on: false }, 1]].map(([st, pw]) => { const [d, v] = make(st, pw); run(d, v, 4); const a = v.s.tooth; run(d, v, 30); return v.s.tooth - a; });
const [dev, v] = make({}); run(dev, v, 20);
const dvs = [v.dropDv, v.haloDv, v.deskDv], lit = Math.min(...dvs.map((x) => x.uI)), on = (a, i) => Math.max(a[i * 3], a[i * 3 + 1], a[i * 3 + 2]) > 0.3, columns = [0, 0, 0, 0, 0], vials = Array.from(v.have);
for (let i = 0; i < 50; i++) if (on(v.desk.instanceColor.array, i)) columns[Math.floor(i / 10)]++;
let ghosts = 0; for (let i = 0; i < 240; i++) if (!v.order.includes(i) && v.halos.instanceColor.array.slice(i * 3, i * 3 + 3).some((x) => x > 0)) ghosts++;
const bands = [0, 4, 12, 99, -3, 'x', null].map((bd) => { dev.st.bd = bd; run(dev, v, 0.1); return v.bands.count; });
dev.gBroken = true;
const noRender = { uniforms: null };
let step = 0; for (let k = 0; k < 200; k++) { const was = dvs.map((x) => x.uI); dev.glowK += (0.1 - dev.glowK) * 0.05; v.halos.onBeforeRender(null, null, null, null, noRender); dvs.forEach((x, i) => { step = Math.max(step, Math.abs(x.uI - was[i])); }); }
console.log(JSON.stringify({ teeth, lit, dark: Math.max(...dvs.map((x) => x.uI)), step, bands, columns, vials, ghosts }));
"""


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
