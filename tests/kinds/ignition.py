"""The Spark Gallery's own checks (plan.md WP-D5.5): the charge's rate and its gate, the field and the grounding of a globe,
the spire's two rules (nobody over 130, ninety seconds), what a launch and a black start spend, the chains."""
import json
import math

from sentient.hollow import economy as ECO
from sentient.hollow import kindspec as KS

GH = 50.0


def _spend(bed, her, t):
    """A launch's 0.6 off the pile, every so often: the bolt goes up."""
    if int(t) % 30 == 5:
        bed.free("charge")
        bed.eco["line"]["charge"] = 1.0
        bed.dev["proc"]["c0"] = 1.0
        bed.dev["proc"].pop("arc_t", None)
        ECO.draw_line(bed.hive, "charge", 0.6)


def _dark(bed, deck):
    pw = bed.eco["power"]
    bed.free("bank")
    pw["failed"][deck - 1] = True
    pw["fail_t"][deck - 1] = round(bed.now, 1)
    pw["bank"][deck - 1] = 0.0
    pw["band"][deck - 1] = "failed"


REACH = {
    "chore:spark": lambda bed, her, t: (bed.line("charge", 1.0), _dark(bed, 2)),
    "arc": _spend,
    "hollow_arc": _spend,
    "tingle": lambda bed, her, t: bed.line("charge", 0.9),
    "grounded": lambda bed, her, t: bed.act("ground", slot=her.slot) if int(t) == 20 else None,
    "calm": lambda bed, her, t: her.set(fear=0.0, anger=0.0, anxiety=0.0),
    "fear": lambda bed, her, t: her.set(fear=1.0, anxiety=0.8),
    "unrest": lambda bed, her, t: her.set(anger=1.0, fear=0.1),
}


# (the runner sets her heart to 132.6 and her body has it at 119 before the machine looks, once a second: what it reads is not
# racing, for the charge and for the strain alike.  A heart that is held over 130 is checked in checks(), down to 124.)
_HEART = "her body brings the runner's 132.6 down to 119 before the machine's next look; a heart that stays up is checked in OWN"
GOES_ON = {"charge": _HEART, "med.strain": _HEART}


def _units(bed):
    from sentient.hollow import background as BG
    return bed.k.eco_units(bed.hive, bed.dev, "charge", BG.occ_of(bed.H, bed.dev).get(bed.dev["id"]) or ())


def checks(ctx):
    # ---- the rate: 0.125 a woman a game hour x (0.6 + 0.4 calm) x (1 - 0.5 unrest), and torque at least 0.3
    bed = ctx.bed(mind=False)
    four = bed.fill("rested")
    for h in four:
        h.set(fear=0.0)
    for f, u, want in ((0.0, 0.0, 4.0), (1.0, 0.0, 2.4), (0.5, 1.0, 1.6)):
        for i, h in enumerate(four):
            bed.k.place(bed.dev, i)["calm"] = 1.0 - f
            h.ah["unrest"] = u
        ctx.near("four women, fear %.1f, unrest %.0f: working units" % (f, u), _units(bed), want, rel=0.001)
        for h in four:
            h.ah["unrest"] = 0.0
    for lv, some in ((0.29, False), (0.3, True)):
        bed.line("torque", lv)
        ctx.check((_units(bed) > 0) is some, "torque at %.2f: the belt %s" % (lv, "gathers" if some else "gathers nothing"))
    bed.line("torque", 0.8)
    for i in range(4):
        bed.k.place(bed.dev, i)["calm"] = 1.0
    ctx.check(abs(ctx.field("makes")["charge"] - 0.125) < 1e-9, "0.125 charge a woman a game hour in the row")
    four[0].ah["over"] = True
    ctx.near("a heart over 130 gathers nothing: working units", _units(bed), 3.0, rel=0.001)
    four[0].ah["over"] = False
    bed.dev["st"]["gnd"] = 0b0110
    ctx.near("two globes grounded: working units", _units(bed), 2.0, rel=0.001)
    bed.dev["st"]["gnd"] = 0

    # ---- where they stand: on their pedestals, facing the spire
    foot = bed.k.spire(bed.dev)
    for i in range(4):
        pos, yaw = bed.k.body_at(bed.dev, i)
        d = math.hypot(foot[0] - pos[0], foot[2] - pos[2])
        look = (-math.sin(yaw) * (foot[0] - pos[0]) - math.cos(yaw) * (foot[2] - pos[2])) / d
        ctx.check(look > 0.999 and 2.0 < d < 4.5 and abs(pos[1] - bed.dev["sc"][i][1] - 0.64) < 1e-6,
                  "place %d stands on its pedestal, %.2f m off, facing the spire" % (i + 1, d))

    # ---- the globe grounded: her field is gone in five clock seconds, then the straps
    bed = ctx.bed()
    her = bed.put("calm", slot=2)
    bed.run(40)
    v = bed.panel(slot=2).vals
    f0 = bed.k.vals(bed.H, bed.hive, bed.dev, 2, her.n, her.sm)["field"]
    ctx.check(f0 > 0.4 and v is not None, "after 40 s the field about her stands at %.2f" % f0)
    ctx.check(("free", 2) not in bed.offers(2),
              "the straps are not to be lifted while it does")
    e0 = bed.k.exposure(bed.H, bed.hive, bed.dev, 2, her.n, her.sm)
    a = bed.act("ground", slot=2)
    e1 = bed.k.exposure(bed.H, bed.hive, bed.dev, 2, her.n, her.sm)
    ctx.check(a.ok and e1["field"] == 0.0 and e1["strain"] == 0.0 < e0["strain"], "grounded: nothing more of field or strain for her")
    bed.run(5)
    f1 = bed.k.vals(bed.H, bed.hive, bed.dev, 2, her.n, her.sm)["field"]
    ctx.check(f1 < 0.05, "five clock seconds later it is %.3f" % f1)
    ctx.check(bed.release(her) and not her.held, "and she is let down")
    again = bed.put("rested", slot=2)
    ctx.check(again.held and not bed.k.grounded(bed.dev, 2), "the hive winds that chain up when it stands the next woman there")

    # ---- while the floor spares a failing woman nothing is asked of her, in any beat, and the panel says so
    bed = ctx.bed(mind=False)
    her = bed.put("rested", slot=1)
    bed.run(40)
    her.ah["ease"] = "energy"
    now = bed.H.now()
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, now)
    p, e = bed.k.place(bed.dev, 1), bed.k.exposure(bed.H, bed.hive, bed.dev, 1, her.n, her.sm)
    ctx.check(p["tgt"] == 0.0 and e["strain"] == 0.0 and _units(bed) == 0.0,
              "a failing woman: her field sinks, no strain, no charge from her")
    ctx.check(bed.k.vals(bed.H, bed.hive, bed.dev, 1, her.n, her.sm)["gword"] == "sparing her", "her globe reads: sparing her")

    # ---- her session over, she waits to be fetched: nothing more is asked of her, in the world and out of it, and all of it says so
    bed = ctx.bed(mind=False)
    her = bed.put("calm", slot=0)
    bed.free("charge")
    bed.eco["line"]["charge"] = 0.2
    bed.run(40)
    k, gat = bed.k, lambda i: bed.dev["st"]["gat"] >> 2 * i & 3
    ctx.check(gat(0) > 0 and _units(bed) > 0, "while her session runs she gathers, and the tile says so")
    her.ah["end_t"] = bed.now + 1.0
    bed.run(4)
    c0, s0 = bed.eco["line"]["charge"], her.med["strain"]
    f0 = k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)["field"]
    bed.run(8)
    v, e = k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm), k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
    ctx.check(her.held and _units(bed) == 0.0 and bed.eco["line"]["charge"] <= c0 and her.med["strain"] == s0,
              "past its end: no working unit, no charge, no strain")
    ctx.check(v["field"] < f0 and k.place(bed.dev, 0)["tgt"] == 0.0 and e["strain"] == 0.0 and e["field"] <= v["field"] + 0.001,
              "her field only sinks, and the panel foretells no more of it")
    ctx.check(v["gword"] == "her time is up" and gat(0) == 0, "her globe reads: %s, and goes out" % v["gword"])
    bed = ctx.bed(mind=False)
    her = bed.put("calm", slot=0, out=True)
    her.sm["taken"]["end_t"] = bed.now + 2.0
    bed.far(10, steps=10)
    ctx.check(her.sm["taken"].get("sdone") is not None and _units(bed) == 0.0 and k.place(bed.dev, 0)["tgt"] == 0.0 and gat(0) == 0,
              "out of the world the same")
    her.sm["taken"].pop("sdone")
    her.sm["taken"]["end_t"] = bed.now + 500.0
    her.sm["failing"] = True
    k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    ctx.check(k.place(bed.dev, 0)["tgt"] == 0.0 and gat(0) == 0, "a failing woman out of the world is spared by every beat")

    # ---- a heart that hovers at the mark is a racing one until it is down to 124: no flicker, and one count
    bed = ctx.bed(mind=False)
    her = bed.put("calm", slot=0)
    bed.run(3)
    for hr, over in ((131.0, True), (127.0, True), (131.0, True), (123.0, False), (127.0, False)):
        her.body.hr = hr
        k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, 1.0, bed.now)
        ctx.check(her.ah["over"] is over and (_units(bed) == 0.0) is over, "a heart at %.0f: her pedestal %s" % (hr, "waits" if over else "gathers"))
    ctx.check(her.ah["hot"] == 1, "and it was one racing heart, counted once")
    bed = ctx.bed(mind=False)
    her = bed.put("calm", slot=0)
    bed.free("charge")
    bed.eco["line"]["charge"] = 0.4
    her.pin(hr=140.0)
    bed.run(2)
    c0, s0 = bed.eco["line"]["charge"], her.med["strain"]
    bed.run(0.5 * GH)
    ctx.check(her.held and her.body.hr > 130.0 and her.med["strain"] == s0 and bed.eco["line"]["charge"] < c0,
              "a heart that stays at %.0f for half a game hour: no strain, no charge, the pile only leaks" % her.body.hr)

    # ---- the tile tells how well each gathers
    bed = ctx.bed(mind=False)
    four = bed.fill("rested")
    for i, (c, u) in enumerate(((1.0, 0.0), (0.0, 0.0), (0.0, 1.0), (1.0, 0.0))):
        bed.k.place(bed.dev, i)["calm"] = c
        four[i].ah["unrest"] = u
    four[3].body.hr = 140.0
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    ctx.check([gat(i) for i in range(4)] == [3, 2, 1, 0], "calm 3, frightened 2, fighting it 1, a racing heart 0: %s" % [gat(i) for i in range(4)])

    # ---- the spire's rules: a launch's 0.6 is a bolt; none while a heart races; ninety seconds between two
    bed = ctx.bed()
    four = bed.fill("calm")
    bed.free("charge")
    L = bed.eco["line"]
    L["charge"] = 1.0
    bed.run(3)
    got = ECO.draw_line(bed.hive, "charge", 0.6)
    ctx.near("a launch takes from the pile", got, 0.6, rel=0.001)
    bed.run(3)
    n1 = len(bed.fx("hollow_arc"))
    ctx.check(n1 == 1 and all("arc" in h.events for h in four), "the bolt goes up once and all four start back")
    L["charge"] = 1.0
    bed.run(2)
    ECO.draw_line(bed.hive, "charge", 0.6)
    bed.run(60)
    ctx.check(len(bed.fx("hollow_arc")) == 1, "a second one waits: %d s have not made ninety" % 65)
    four[1].body.hr = 150.0
    k, hold = bed.k, {"n": 0}

    def racing(b):
        four[1].body.hr = 150.0
        hold["n"] = len(b.fx("hollow_arc"))
        return False
    bed.run(40, until=racing)
    ctx.check(k.hot_now(bed.H, bed.dev) and hold["n"] == 1, "past ninety it still waits while one heart is over 130")
    four[1].body.hr = 80.0
    bed.run(60)
    ctx.check(len(bed.fx("hollow_arc")) == 2, "it goes when that heart has slowed")

    # ---- a black start: a dark deck 3 lit again for the whole pile, by the hive's hand alone
    bed = ctx.bed()
    bed.fill("calm", n=2)
    bed.free("charge")
    _dark(bed, 3)
    bed.eco["line"]["charge"] = 0.9
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    ctx.check(bed.dev["proc"]["dark"] == 3 and not bed.k.spark(bed.H, bed.hive, bed.dev, by=bed.unit("wright"), now=bed.now),
              "deck 3 is dark and 0.9 of charge does not light it")
    bed.eco["line"]["charge"] = 1.0
    ctx.check(not bed.k.spark(bed.H, bed.hive, bed.dev, by=bed.H.s.player.id, now=bed.now), "the player's hand cannot send the spark")
    ctx.check("spark" in {c if isinstance(c, str) else c["job"] for c in bed.open_chores()}, "the spark chore is open")
    ok = bed.k.spark(bed.H, bed.hive, bed.dev, by=bed.unit("wright"), now=bed.now)
    ctx.check(ok and not bed.eco["power"]["failed"][2] and bed.eco["power"]["bank"][2] >= 0.2, "with 1.0 the wright's spark lights it, bank 0.2")
    ctx.near("the pile after a black start", ECO.level(bed.hive, "charge"), 0.0, tol=0.001)
    ctx.check(len(bed.fx("hollow_arc")) == 1, "one bolt goes up for it")

    # ---- the four chains: in order, the pile to the ground with the last, and no bolt after it; a wright winds them up
    bed = ctx.bed()
    bed.fill("calm", n=1)
    bed.free("charge")
    bed.eco["line"]["charge"] = 0.8
    bed.run(3)
    ctx.check(not bed.act("chain2").ok, "the second chain waits for the first")
    ok = all(bed.act("chain%d" % i).ok for i in (1, 2, 3, 4))
    ctx.check(ok and ECO.level(bed.hive, "charge") <= 0.001, "four chains down and the charge is gone")
    n1 = len(bed.fx("hollow_arc"))
    bed.run(5)
    ctx.check(len(bed.fx("hollow_arc")) == n1 == 0 and bed.dev["st"]["bleed"] == 1, "it bled away: no bolt")
    ctx.check(bed.k.service(bed.H, bed.hive, bed.dev, by=bed.unit("wright")) and bed.dev["st"]["gnd"] == 0
              and not bed.k.service(bed.H, bed.hive, bed.dev, by=bed.H.s.player.id), "a wright's round winds them up; the player's hand does not")

    # ---- two rings round one spire (a large transport hive): one bolt, both told; the pile bled at one is no bolt at the other
    bed = ctx.bed()
    bed.fill("calm", n=2)
    bed.free("charge")
    bed.eco["line"]["charge"] = 1.0
    inner = bed.dev
    outer = json.loads(json.dumps(inner))
    x, y, z = [sum(c[i] for c in inner["sc"]) / 4.0 for i in range(3)]
    outer.update(id=inner["id"] + "b", var="outer", a=[int(x) - 4, int(y), int(z)], occ=[None] * 4, proc={},
                 sc=[[int(x) + a, int(y), int(z) + b, 0] for a, b in ((-4, 0), (4, 0), (0, -4), (0, 4))])
    bed.hive["devices"][outer["id"]] = outer
    k = bed.k
    ctx.check([d["id"] for d in k.rings(bed.hive, outer)] == [inner["id"], outer["id"]], "the spire knows its two rings, the inner one first")
    both = lambda: [k.work(bed.H, bed.hive, d, 1.0, bed.now) for d in (outer, inner)]
    both()
    ECO.draw_line(bed.hive, "charge", 0.6)
    both()
    got = bed.fx("hollow_arc")
    ctx.check(len(got) == 1 and len(got[0].get("also") or ()) == 1 and outer["proc"]["arc_t"] == inner["proc"]["arc_t"],
              "a launch is one bolt, told at both rings (%d)" % len(got))
    for d in (inner, outer):
        d["proc"].pop("arc_t", None)
    bed.eco["line"]["charge"] = 0.9
    both()
    for i in range(1, 5):
        getattr(k, "do_chain%d" % i)(bed.H, bed.hive, outer, 0, None, bed.H.s.player.id, None)
    bed.eco["line"]["charge"] = 0.0
    both()
    ctx.check(len(bed.fx("hollow_arc")) == 1, "the pile bled by the outer ring's chains raises no bolt from the inner one")

    # ---- the inner ring broken: the spire is its body, so no bolt goes up from the outer one, and no spark is sent
    for d in (inner, outer):
        d["proc"].pop("arc_t", None)
        d["st"]["gnd"] = 0
    inner["broken"] = True
    bed.eco["line"]["charge"] = 1.0
    both()
    ECO.draw_line(bed.hive, "charge", 0.6)
    both()
    _dark(bed, 3)
    bed.eco["line"]["charge"] = 1.0
    k.work(bed.H, bed.hive, outer, 1.0, bed.now)
    ctx.check(len(bed.fx("hollow_arc")) == 1 and "arc" not in outer["proc"] and outer["proc"]["dark"] == 0
              and not k.spark(bed.H, bed.hive, outer, by=bed.unit("wright"), now=bed.now)
              and k.vals(bed.H, bed.hive, outer, 0, None, None)["hold"] == "gone", "the spire broken: no bolt, no spark, and the panel says so")

    # ---- the override stops the belt: a Wright has a restart to do, and does it with everybody watching
    bed = ctx.bed()
    bed.fill("calm")
    bed.run(5)
    was = "restart" in bed.open_chores()
    a = bed.act("override", slot=1)
    ctx.check(a.ok and not was and not ECO.running(bed.dev) and "restart" in bed.open_chores(), "the override stops the belt, and that is a restart to do")
    ctx.check(bed.do("restart") and ECO.running(bed.dev) and "restart" not in bed.open_chores(), "a wright does it: it runs, and the chore is closed")

    # ---- junk in a save heals: every call goes through, and the record is a record again
    for junk in ("abc", {}, [None, 3, {"f": "nan", "tgt": []}], None, 7):
        bed = ctx.bed(mind=False)
        her = bed.put("calm", slot=2)
        bed.dev["proc"] = {"s": junk, "arc_t": "q", "c0": "z"} if junk != 7 else 7
        if junk is None:
            bed.dev["st"] = None
        n, sm, now = her.n, her.sm, bed.now
        try:
            bed.k.work(bed.H, bed.hive, bed.dev, 1.0, now)
            bed.k.tick(bed.H, bed.hive, bed.dev, 2, n, her.ah, 1.0, now)
            bed.k.bg(bed.H, bed.hive, bed.dev, 2, her.nid, sm, 1.0, now)
            bed.k.vals(bed.H, bed.hive, bed.dev, 2, n, sm)
            bed.k.on_free(bed.H, bed.hive, bed.dev, 2, her.nid, n, "p", "freed")
            got = all(isinstance(p, dict) for p in bed.dev["proc"]["s"][:3])
        except Exception as e:
            got = repr(e)
        ctx.check(got is True, "junk in the places (%r) heals: %s" % (junk, got))

    # ---- the belt slipped, and laid back
    bed = ctx.bed()
    bed.fill("calm", n=2)
    bed.run(5)
    ctx.check(bed.act("slip").ok and not ECO.running(bed.dev) and _units(bed) == 0.0, "the belt slipped: nothing gathers")
    ctx.check(bed.k.restart(bed.H, bed.hive, bed.dev, by=bed.unit("wright")) and bed.dev["st"]["slip"] == 0 and _units(bed) > 0,
              "a wright lays it back")
    ctx.check(KS.field("ignition", "med", 2)["strain"]["in"] == 0.02, "strain 0.02 a game hour")
    return ctx.results
