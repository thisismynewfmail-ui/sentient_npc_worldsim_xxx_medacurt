"""What is the Shelf Ward's alone (docs/factory-design/design/plan.md, WP-D3.3; tests/test_hollow_kind.py runs it after its
own checks of every kind): the springs wound by walking, the grilles that hold on them in the dark, the women who lie still
on purpose, the thread that goes from hand to hand, the hanging grilles, the jammed niche."""
import math

from sentient.hollow.kindspec import SPECS


def _mode(her, m):
    her.n.ahold_rt["cm"] = m


REACH = {
    "dark": lambda bed, her, t: bed.bank(0.0),
    "grille": lambda bed, her, t: bed.k._lift(bed.hive, bed.dev, 9 if her.slot != 9 else 8, bed.now) if int(t) % 20 == 3 else None,
    "bowl": lambda bed, her, t: (her.set(hunger=0.5), bed.do("bowl")) if int(t) == 5 else None,
    "call": lambda bed, her, t: bed.dev["proc"].update(call_t=bed.now) if int(t) == 5 else None,
    "thread": lambda bed, her, t: bed.dev["proc"].update(thread={"at": her.slot, "k": 2, "t": bed.now, "who": None, "dir": 1})
    if int(t) == 5 else None,
    "phrase": lambda bed, her, t: bed.act("speak", her.slot, "help") if int(t) == 5 else None,
    "learn": lambda bed, her, t: her.ah.update(paced=500.0),
    "still": lambda bed, her, t: her.ah.update(wise=1) or her.set(defiance=1.0, anger=0.6, fear=0.1, hope=0.8),
    "whisper": lambda bed, her, t: bed.put("calm") if t < 1 else her.set(fear=0.2, hope=0.8, anger=0.0),
    "comfort": lambda bed, her, t: bed.put("fresh") if t < 1 else her.set(fear=0.0, contentment=0.6),
    "knock": lambda bed, her, t: her.set(anger=1.0, defiance=0.8, fear=0.2),
    "sing": lambda bed, her, t: her.set(fear=0.0, joy=0.6, contentment=0.8),
    "despair": lambda bed, her, t: her.set(sadness=1.0, hope=0.0, anger=0.0, defiance=0.0),
}


def _springs(ctx):
    bed = ctx.bed(mind=False)
    bed.dev["st"]["w"] = 0.0
    bed.fill("rested", 10)
    bed.run(ctx.GH)
    ctx.near("ten women on their feet wind the mainspring in a game hour", bed.dev["st"]["w"], 0.04, tol=0.0008)
    bed.dev["st"]["w"] = 0.0
    bed.far(ctx.DAY)
    one = bed.dev["st"]["w"]
    bed.dev["st"]["w"] = 0.0
    bed.far(ctx.DAY, 1200)
    ctx.near("a day of the springs in one step and in 1200", bed.dev["st"]["w"], one, tol=0.001)

    out = ctx.bed(mind=False)
    out.dev["st"]["w"] = 0.0
    out.fill("rested", 10, out=True)
    out.far(ctx.GH)
    ctx.near("out of the world they wind by the row's constant still 0.1", out.dev["st"]["w"], 0.04 * (1 - 2.5 * 0.1), rel=0.02)


def _still(ctx):
    a, b = ctx.beds(2, mind=False)
    got = []
    for bed, still in ((a, 0.0), (b, 1.0)):
        bed.dev["st"]["w"] = 0.5
        for her in bed.fill("rested", 10):
            her.pin(still=still)
        bed.run(ctx.GH)
        got.append(bed.dev["st"]["w"])
    ctx.check(got[0] > 0.5 > got[1], "a tier that lies still on purpose runs its springs down (%.3f walking, %.3f still)" % tuple(got))
    ctx.near("... by the factor the row names", (got[1] - 0.5) / (got[0] - 0.5), 1 - 2.5, rel=0.05)


def _dark(ctx):
    bed = ctx.bed(mind=False)
    women = bed.fill("rested", 4)
    bed.dev["st"]["w"] = 0.1
    bed.bank(0.0)
    bed.run(ctx.GH * 0.8)
    held = sum(1 for o in bed.dev["occ"] if o)
    ctx.check(held == 4, "in the dark a tenth of wind still holds the grilles after 0.8 game hours (%d of 4 in)" % held)
    bed.run(ctx.GH * 0.6)
    left = sum(1 for o in bed.dev["occ"] if o)
    ctx.check(left == 0 and not any(w.held for w in women), "... and by 1.4 every grille has fallen open (%d of 4 in)" % left)
    ctx.check(bed.dev["st"]["g"] == 1023, "the tile shows ten open grilles (%s)" % bed.dev["st"]["g"])

    bled = ctx.bed(mind=False)
    bled.fill("rested", 3)
    ctx.check(bled.act("bl_open").ok and bled.act("bl_pawl").ok, "the housing opens and the pawl comes out by the player's hand")
    bled.run(ctx.GH)
    ctx.check(bled.dev["st"]["w"] == 0.0 and all(bled.dev["occ"][i] for i in range(3)),
              "bled springs do not wind, and with power on nobody is let out by it")
    bled.bank(0.0)
    bled.run(10)
    ctx.check(not any(bled.dev["occ"]), "with the springs bled the first dark moment opens the tier")


def _grilles(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested", slot=3)
    bed.line("sap", 0.1)
    bed.let_out(her, "freed")
    bed.run(ctx.GH)
    ctx.check(bed.dev["st"]["g"] == 8 and bed.dev["proc"]["owe"] == 1, "without sap the grille of niche 4 hangs open and is owed (%s)" % bed.dev["st"]["g"])
    ctx.check("crank" in bed.open_chores() and bed.do("crank"), "a Wright's crank is asked for, and done")
    bed.run(2)
    ctx.check(bed.dev["st"]["g"] == 0 and not bed.dev["proc"]["owe"], "... and the grille is down")

    jam = ctx.bed(mind=False)
    jam.fill("rested", 2)
    ctx.check(jam.act("jam_open").ok, "an empty niche's grille is jammed open")
    i = jam.dev["st"]["jam"].bit_length() - 1
    jam.run(5)
    next_ = jam.put("rested")
    ctx.check(i == 2 and next_.slot == 3 and not jam.dev["occ"][i], "nobody is shut in the jammed niche %d: the next woman goes to niche %d"
              % (i + 1, next_.slot + 1))
    jam.k.retune(jam.H, jam.hive, jam.dev, jam.unit("wright"))
    ctx.check(jam.dev["st"]["jam"] == 0 and jam.put("rested").slot == i, "a Wright's service frees it, and it holds again")


def _thread(ctx):
    bed = ctx.bed(mind=False)
    a, b, c = (bed.put("rested", slot=i) for i in (4, 5, 6))
    bed.run(1)
    for _ in range(300):
        for w in (a, b, c):
            _mode(w, "whisper")
        bed.run(1)
    th = bed.dev["proc"].get("thread") or {}
    ctx.check(th.get("k", 0) >= 3, "the thread goes from hand to hand, a knot each (%s)" % th)
    who = next((w for w in (a, b, c) if w.slot == th.get("at")), None)
    at = th.get("at")
    bed.let_out(who, "freed")
    ctx.check(bed.dev["proc"]["thread"]["at"] == at, "it stays in niche %d when its holder is gone" % (at + 1))
    k0 = bed.dev["proc"]["thread"]["k"]
    new = bed.put("fresh", slot=at)
    bed.run(3)
    ctx.check(bed.dev["proc"]["thread"]["k"] == k0 + 1 and "thread" in new.events, "... and the next woman finds it and ties hers")


def _word(ctx):
    bed = ctx.bed(mind=False)
    row = bed.fill("rested", 10)
    bed.run(1)
    row[0].ah["wise"] = 1
    for _ in range(140):
        for w in row:
            _mode(w, "whisper")
        bed.run(1)
    wise = [bool(w.ah.get("wise")) for w in row]
    ctx.check(all(wise), "what one woman knows of the springs goes down the tier by whispers alone (%d of 10)" % sum(wise))
    alone = ctx.bed(mind=False)
    her = alone.put("rested", slot=0)
    alone.run(1)
    _mode(her, "rest")
    for _ in range(140):
        _mode(her, "rest")
        alone.run(1)
    ctx.check(not her.ah.get("wise"), "a woman who only lies there never learns it")


def _noise(ctx):
    bed = ctx.bed(mind=False)
    women = bed.fill("rested", 6)
    bed.run(1)

    def hour(mode):
        for _ in range(int(ctx.GH * 8)):
            for w in women:
                _mode(w, mode)
            bed.run(1)
        return bed.dev["st"]["dq"]
    loud, song = hour("knock"), hour("sing")
    ctx.check(loud > 0.5 and song < 0.1, "the tier's disquiet follows its voices (knocking %.2f, singing %.2f)" % (loud, song))
    said = [x["key"] for x in bed.D.say.get(bed.dev["id"]) or ()]
    ctx.check("shelfward.knock" in said and "shelfward.sing" in said, "the whisper log heard both (%s)" % said)


def _board(ctx):
    """The panel tells the truth about her, and what is said through the bars reaches her."""
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(2)
    v = bed.panel(her.slot).vals["toll"]
    ctx.check(v["v"] < 0.5 and v["x"]["temp"] > 36.0, "the load the panel shows is her body's, not the air's (%s)" % v)
    ok = bed.act("speak", her.slot, "help")
    hope = her.feel("hope")
    bed.run(3)
    ctx.check(bool(ok) and her.ah.get("phrase_ev") is None and her.feel("hope") > hope,
              "words said to her through the bars are heard (hope %.2f to %.2f)" % (hope, her.feel("hope")))


def _place(ctx):
    """Ten places two metres apart, each behind its grille, on the walls of both sides."""
    bed = ctx.bed(mind=False)
    k, bad = bed.k, []
    for f in range(4):
        dev = {"a": [0, 0, 0], "f": f, "kind": "shelfward"}
        at = [k.body_at(dev, s) for s in range(10)]
        mid = [sum(p[i] for p, _ in at) / 10.0 for i in range(3)]
        for (p, yaw), (q, _) in zip(at, at[1:]):
            if abs(math.dist(p, q) - 2.0) > 1e-6:
                bad.append((f, p, q))
        dx, dz = math.sin(yaw), math.cos(yaw)              # (behind her: she faces -z at yaw 0)
        if abs((mid[0] - 0.5) * dx + (mid[2] - 0.5) * dz - 0.4) > 1e-6 or abs(mid[1] - 0.08) > 1e-6:
            bad.append((f, mid))
    ctx.check(not bad, "her place is 0.4 m behind the middle of her niche's front cell at every facing (%s)" % (bad[:2] or "40 places"))


def _jam(ctx):
    """One niche jammed open does not stop the tier: the others go on winding, and the hive's books say so."""
    from sentient.hollow import economy as ECO
    bed = ctx.bed(mind=False)
    bed.fill("rested", 6)
    bed.run(1)
    ctx.check(bed.act("jam_open", None, None), "a grille is jammed open at an empty niche")
    lst = [{"failing": False}] * 6
    units = ECO.workers(bed.H, bed.hive, bed.dev, SPECS["shelfward"], "mainspring", {bed.dev["id"]: lst})
    ctx.check(units == 6.0, "a jammed niche leaves the other places at work (%s of 6 units)" % units)


def checks(ctx):
    for part in (_springs, _still, _dark, _grilles, _thread, _word, _noise, _board, _place, _jam):
        part(ctx)
    return ctx.results
