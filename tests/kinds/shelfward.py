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
    "call": lambda bed, her, t: bed.k._stir(bed.dev["proc"], "call", bed.now) if int(t) == 5 else None,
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


def _spouts(ctx):
    """The spouts open when they are needed: dry basins, a hungry and thirsty woman, lit deck or dark."""
    for dark in (False, True):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.dev["st"]["w"] = 1.0
        if dark:
            bed.bank(0.0)
        bed.line("water", 0.0)
        bed.run(3)
        her.set(hunger=0.45, thirst=0.45)
        dry = bed.k.exposure(bed.H, bed.hive, bed.dev, her.slot, her.n, her.sm)
        got = bed.act("spouts")
        ctx.check(got.ok and her.body.thirst <= 0.3 and her.body.hunger <= 0.3 and dry["thirst"] > 0.0,
                  "%s: the spouts open for a woman at 0.45 hunger and thirst (%s, to %.2f and %.2f)"
                  % ("dark deck" if dark else "dry line", got, her.body.hunger, her.body.thirst))
        bed.run(ctx.GH)
        ctx.check(bed.dev["st"]["sp"] == 3 and her.body.thirst <= 0.31, "... and an hour on the basins still stand full (sp %s)" % bed.dev["st"]["sp"])


def _jam_full(ctx):
    """The hive's whole beat clears old reservations: a woman set down behind a jammed grille is led on all the same."""
    bed = ctx.bed(mind=False, others=("vine", "berth"))
    bed.fill("rested", 2)
    ctx.check(bed.act("jam_open").ok and not bed.k.slot_ok(bed.hive, bed.dev, 2) and bed.k.slot_ok(bed.hive, bed.dev, 3),
              "the kind says which niche shuts nobody in")
    bed.run(10, hive="full", every=5.0)
    her = bed.put("rested", slot=2)
    bed.run(30, hive="full", every=5.0)
    ctx.check(her.held and her.slot == 3 and not bed.dev["occ"][2], "put behind the jammed grille she is led on to the next niche (%s)" % her.slot)
    far = ctx.bed(mind=False)
    far.fill("rested", 2)
    far.act("jam_open")
    out = far.put("rested", slot=2, out=True)
    far.run(5)
    ctx.check(out.held and out.slot == 3, "... out of the world too (%s)" % out.slot)
    full = ctx.bed(mind=False)
    women = full.fill("rested", 9)
    ctx.check(full.act("jam_open").ok, "the last empty niche is jammed")
    last = full.put("rested", slot=9)
    full.run(5)
    ctx.check(not last.held and all(w.held for w in women), "with no sound niche left she walks out, and nobody else does")


def _heard(ctx):
    """Every woman hears each grille once, whatever fraction the clock stands at."""
    lost = twice = own = 0
    for t0 in (1234.0, 1234.0004, 50000.0, 87583.68):
        for scale in (1.0, 1.7, 60.0):
            bed = ctx.bed(mind=False)
            her = bed.put("rested", slot=0)
            bed.run(3)
            t = t0
            bed.H.s.clock.t = t
            bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, scale, t)
            for i in range(20):
                bed.k._lift(bed.hive, bed.dev, 7, t)
                for _ in range(20):
                    t += 0.05 * scale
                bed.H.s.clock.t = t
                n = bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, scale, t).count("grille")
                n2 = bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, scale, t).count("grille")
                lost += n == 0
                twice += n + n2 > 1
            bed.k._lift(bed.hive, bed.dev, 0, t)
            own += "grille" in bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, scale, t)
    ctx.check(lost == twice == own == 0, "240 grilles heard once each at twelve clocks (%d lost, %d twice, %d her own)" % (lost, twice, own))


def _entry(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested", slot=4)
    bed.run(4)
    ctx.check(bed.dev["st"]["g"] == 0 and ("free", 4) not in bed.offers(4),
              "whoever brought her drops the grille behind her: down after 4 s (g %s)" % bed.dev["st"]["g"])
    lk = bed.act("prise", her.slot)
    bed.run(ctx.GH)
    ctx.check(lk.ok and bed.dev["st"]["g"] == 0 and her.held, "a grille prised up stands its while and falls again (%s)" % lk)


def _tumblers(ctx):
    """One lock a niche: the right glyphs raise that grille and no other, and new ones stand over it once it is down."""
    from sentient.hollow import panel as P
    bed = ctx.bed(mind=False)
    bed.fill("rested", 3)
    bed.run(5)
    lock = P.kind_of(bed.dev, bed.H, bed.hive)[1].locks["grille"]
    bed.tile()
    was = [list(c) for c in bed.dev["st"]["clue"]["grille"]]
    ctx.check(all(was[i] == list(P.lock_answer(bed.hive, bed.dev, lock, place=i)) for i in range(10)), "the lintels show each niche's own glyphs from the first (%s)" % was[:3])
    bed.panel(1, "held")
    got = bed.act("tumble", 1, P.lock_answer(bed.hive, bed.dev, lock, place=1))
    ctx.check(len(was) == 10 and got.ok and bed.dev["st"]["g"] == 2, "niche 2's own glyphs raise grille 2 alone (%s, g %s)" % (got, bed.dev["st"]["g"]))
    bed.run(ctx.GH)
    now = bed.dev["st"]["clue"]["grille"]
    ctx.check(bed.dev["st"]["g"] == 0 and now[1] != was[1] and now[0] == was[0] and now[2] == was[2] and not P.lock_is_open(bed.H, bed.dev, "grille"),
              "down again, its glyphs are new and its neighbours' are not")


def _hears_dark(ctx):
    """In the dark the ticking teaches the springs to those awake, sooner than their own pacing does."""
    bed = ctx.bed(mind=False)
    awake, asleep = bed.put("rested", slot=0), bed.put("rested", slot=5)
    bed.dev["st"]["w"] = 0.9
    bed.run(1)
    bed.bank(0.0)
    for _ in range(50):
        _mode(awake, "sing")
        _mode(asleep, "rest")
        bed.run(1)
    ctx.check(awake.ah.get("wise") and not asleep.ah.get("wise"), "50 s of ticking in the dark teach the one who listens, not the one who sleeps")


def _warm(ctx):
    bed = ctx.bed(mind=False)
    bed.put("rested")
    bed.dev["st"]["w"] = 1.0
    bed.bank(0.0)
    bed.run(ctx.GH * 8)
    ctx.check(bed.dev["proc"]["temp"] >= 18.0, "eight game hours into the dark the floor still keeps 18 C (%.1f)" % bed.dev["proc"]["temp"])


def _junk(ctx):
    """A damaged save heals at the first beat."""
    bad = []
    for path, v in (("up", {"3": "soon", "x": 1, "44": None, "5": True}), ("up", []), ("thread", {"at": "q", "k": None, "t": None}), ("thread", "x"),
                    ("thread", {"at": 77, "k": 1, "t": 1.0}), ("ev", {"grille": "x"}), ("ev", 4), (None, []), (None, "x")):
        bed = ctx.bed(mind=False)
        her = bed.put("rested", slot=2)
        bed.run(2)
        if path is None:
            bed.dev["proc"] = v
        else:
            bed.dev["proc"][path] = v
        try:
            for _ in range(2):
                bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
                bed.k.tick(bed.H, bed.hive, bed.dev, 2, her.n, her.ah, 1.0, bed.now)
                bed.k.vals(bed.H, bed.hive, bed.dev, 2, her.n, her.sm)
                bed.k.snap(bed.H, bed.dev, 2, her.n, her.ah)
        except Exception as e:
            bad.append((path, v, repr(e)))
    ctx.check(not bad, "nine damaged records of the tier heal (%s)" % (bad[:2] or "all"))


def _together(ctx):
    """Stillness is caught from the next niche: a tier that knows the springs and has the heart for it runs them down with
    nobody pinned to it; a frightened one goes on winding."""
    end = []
    for keep in (dict(anger=0.3, hope=0.9, fear=0.05, sadness=0.0), dict(fear=0.9, hope=0.5, anger=0.0)):
        bed = ctx.bed()
        bed.dev["st"]["w"] = 0.6
        row = bed.fill("rested", 10)
        most = 0
        for w in row:
            w.ah["wise"] = 1
        for _ in range(48):
            for w in row:
                w.set(**keep)
            bed.run(12.5, scale=5.0, step=2.5)
            most = max(most, sum(w.mode == "still" for w in row))
        end.append((bed.dev["st"]["w"], most))
    ctx.check(end[0][0] < 0.6 < end[1][0], "half a game day: the wise and resolute let the springs down %.3f (up to %d still at once), the frightened wind them to %.3f (%d)"
              % (end[0] + end[1]))


def checks(ctx):
    for part in (_springs, _still, _dark, _grilles, _thread, _word, _noise, _board, _place, _jam, _spouts, _jam_full, _heard, _entry, _tumblers,
                 _hears_dark, _warm, _junk, _together):
        part(ctx)
    return ctx.results
