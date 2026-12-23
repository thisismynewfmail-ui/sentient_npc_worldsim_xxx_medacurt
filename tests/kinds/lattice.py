"""The Reckoning Lattice (WP-D6.1): what is the Lattice's alone (plan.md D6.1, ECONOMY 3.33).

A ring that counts; a mind-hour of it worth 0.05 reckon; collusion of 1.5 minds makes a sum false, and the hive either finds
it (the sum thrown away) or flies its next mission on it; an ache that never passes 0.4; and no kindness that keeps her longer."""
import contextlib
import math

GH = 50.0


def _town_known(bed, her):
    """The ring's sum names a town, and it is hers."""
    her.sm["town"] = "t_home"
    bed.hive["known"] = {"t_home": {"x": 0, "z": 0, "t": 0.0, "how": "read", "by": None, "name": "Eastford"}}


def _nearly(bed):
    bed.dev.setdefault("proc", {})["prog"] = 0.999


def _home(bed, her, t):
    _town_known(bed, her)
    _nearly(bed)


@contextlib.contextmanager
def _dice(found):
    """The hive's cross-check with its dice fallen: it finds the lie, or it does not."""
    from sentient.hollow import cantor
    true = cantor.cross_check

    class Dice:
        random = staticmethod(lambda: 0.0 if found else 0.999)
    cantor.cross_check = lambda H, hive, dev, liars, now=None, rng=None: true(H, hive, dev, liars, now, Dice)
    try:
        yield
    finally:
        cantor.cross_check = true


def _lie(found):
    def go(bed, her, t):
        """The whole ring agrees on the same wrong number, and the sum comes due."""
        if None in bed.dev["occ"]:
            for w in bed.fill("rested"):
                w.pin(collude=1.0)
        her.pin(collude=1.0)
        _nearly(bed)
        for r in bed.dev["proc"].get("s") or ():
            if r.get("nid"):
                r["col"], r["h"] = 1.0, 1.0
        with _dice(found):
            bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    return go


REACH = {
    "home": _home,
    "false": _lie(False),
    "check": _lie(True),
    "sum": lambda bed, her, t: _nearly(bed),
    "ache": lambda bed, her, t: bed.dev["proc"]["s"][her.slot].update(hp=0.249) if t == 2 else None,
    "spent": lambda bed, her, t: bed.dev["proc"]["s"][her.slot].update(hp=0.399) if t == 2 else None,
    "quiet": lambda bed, her, t: bed.act("pause") if t == 3 else None,
    "verb:soothe": lambda bed, her, t: bed.dev["proc"]["s"][her.slot].update(hp=0.2) if t == 2 else None,
    "chore:relay": lambda bed, her, t: bed.act("lift", her.slot) if t == 2 else None,
    "phrase": lambda bed, her, t: bed.act("speak", her.slot, "help") if t in (3, 6) else None,
    "collude": lambda bed, her, t: (_town_known(bed, her), bed.dev["proc"]["s"][her.slot].update(home_t=bed.now), her.set(courage=1.0, defiance=1.0, fear=0.1)),
    "dissent": lambda bed, her, t: her.set(anger=1.0, defiance=1.0, fear=0.1),
    "strain": lambda bed, her, t: (bed.dev["proc"]["s"][her.slot].update(hp=0.36), her.set(energy=0.25)),
    "drift": lambda bed, her, t: her.set(hush=0.9, days=4.0, fear=0.0, anger=0.0),
    "panic": lambda bed, her, t: her.set(fear=1.0, stress=1.0),
    "despair": lambda bed, her, t: her.set(sadness=1.0, hope=0.0, fear=0.2),
}


def _ang(a):
    return abs((a + math.pi) % math.tau - math.pi)


def checks(ctx):
    from sentient.hollow import dev_lattice as L
    from sentient.hollow import economy as ECO

    # ---- the ring stands where the layout's cells are, and every seat faces the middle
    bed = ctx.bed(mind=False)
    dev, k = bed.dev, bed.k
    cx, cy, cz = L.centre(dev)
    at = [k.body_at(dev, i) for i in range(6)]
    cell = max(math.hypot(p[0] - c[0] - 0.5, p[2] - c[2] - 0.5) for (p, _), c in zip(at, dev["sc"]))
    ctx.check(cell < 0.95, "every throne stands by its own cell of the layout (the furthest %.2f m from its middle)" % cell)
    ctx.check(all(abs(math.hypot(p[0] - cx, p[2] - cz) - 2.72) < 1e-6 and abs(p[1] - cy - 0.66) < 1e-9 for p, _ in at),
              "six seats on a circle of 2.72 m, 0.66 m over the floor (over the 0.625 m socket blocks)")
    # (a socket block is 10/16 m square: none reaches forward of her calves at z -0.19 in her seat's frame, unless beside her)
    ok = True
    for (p, yaw), c in zip(at, dev["sc"]):
        dx, dz = c[0] + 0.5 - p[0], c[2] + 0.5 - p[2]
        ok &= dx * math.sin(yaw) + dz * math.cos(yaw) - 0.3125 > -0.15
    ctx.check(ok, "no block of the layout stands where her legs hang")
    js = ctx.js("kind")
    ctx.check("R = %g, SEAT = %g" % (L.RING_R, L.SEAT_H) in js, "the model's ring is the server's")
    ctx.check("const SLATES = %d," % L.SLATES in js, "and it owns as many slates as the server counts")
    ctx.check(all(_ang(yaw - math.atan2(p[0] - cx, p[2] - cz)) < 1e-6 for p, yaw in at), "all six face the sphere")

    # ---- what a mind-hour teaches, and what it costs
    six = bed.fill("rested")
    r0 = ECO.study(bed.hive, "reckon")
    bed.run(GH)
    got = ECO.study(bed.hive, "reckon") - r0
    ctx.near("reckon from six quiet minds in an hour", got, 6 * 0.05, rel=0.05)
    ctx.near("the ache of an hour's counting (the mean of six)", sum(L.head_of(w.body) for w in six) / 6, 0.08, rel=0.1)
    ctx.near("the ring's agreement with nobody arguing", dev["st"]["cons"], 1.0, tol=0.02)
    ctx.check(dev["st"]["cnt"] == 1 and 0.4 < dev["st"]["sum"] < 0.6, "six minds agree on a sum in forty minutes (%d done, the next at %.2f)" % (
        dev["st"]["cnt"], dev["st"]["sum"]))

    # ---- the sum leaves the machine on a slate, and stands in the rack until the Cantor has read it
    ctx.check(dev["st"]["slates"] == 1, "the sum stands in the rack on a slate (%s)" % dev["st"]["slates"])
    ctx.check(not k.read_sum(bed.H, bed.hive, dev, "player") and bed.do("read"), "the Cantor reads it; the player's hand is refused")
    k.work(bed.H, bed.hive, dev, 1.0, bed.now)
    ctx.check(dev["st"]["slates"] == 0, "and the slate goes home, wiped")
    dev["proc"]["unread"] = 40
    k.work(bed.H, bed.hive, dev, 1.0, bed.now)
    ctx.check(dev["st"]["slates"] == L.SLATES, "never more in the rack than the nine there are")

    # ---- one argues: the ring's light says so; one alone never makes a false sum
    bed = ctx.bed(mind=False)
    six = bed.fill("rested")
    six[0].pin(dissent=1.0)
    six[1].pin(collude=1.0)
    bed.run(GH)
    pr = bed.dev["proc"]
    ctx.near("the agreement with one who argues every figure", bed.dev["st"]["cons"], 1.0 - 0.8 / 6, tol=0.02)
    a, b = L.head_of(six[0].body), L.head_of(six[2].body)
    ctx.near("arguing costs her more ache", a / max(b, 1e-9), 1.6, rel=0.05)
    ctx.check(bed.dev["st"]["cnt"] >= 1 and not (pr.get("last") or {}).get("false") and not _fed(bed), "one liar alone does not falsify a sum (the ring's %.2f)" % pr.get("ring", 0))

    # ---- three agree on the same wrong number: the light stays whole; the hive finds it, or believes it
    for found in (True, False):
        bed = ctx.bed(mind=False)
        six = bed.fill("rested")
        for w in six[:3]:
            w.pin(collude=0.6)
        bed.run(1.2 * GH / 2)
        r0 = ECO.study(bed.hive, "reckon")
        with _dice(found):
            bed.run(0.2 * GH)
        pr, rk = bed.dev["proc"], ECO.study(bed.hive, "reckon")
        if found:
            ctx.check(pr.get("ring", 0) >= 1.5, "three at 0.6 are a ring of %.2f: over the mark of 1.5" % pr.get("ring", 0))
            ctx.near("their light does not betray them", bed.dev["st"]["cons"], 1.0, tol=0.05)
            ctx.check(bed.dev["st"]["slates"] == 0, "a sum thrown away goes out on no slate")
            ctx.check(f(pr.get("thrown")) == 1 and not _fed(bed) and rk < r0, "found: the sum is thrown away and what it taught with it (%.3f -> %.3f)" % (r0, rk))
        else:
            ctx.check(not f(pr.get("thrown")) and _fed(bed) and pr["last"]["false"], "not found: the next mission flies on it")
            ctx.near("what the ring taught in 0.8 h, three of six lying at 0.6", rk, 0.8 * 0.05 * (3 + 3 * (1 - 0.6 * 0.6)), rel=0.05)

    # ---- the ache's end: the filaments lift by themselves, her session is over, and it goes away
    bed = ctx.bed(mind=False, others=ctx.CARE)
    her = bed.put("rested")
    pr = bed.dev["proc"]
    pr["s"][her.slot]["hp"] = 0.395
    peak = [0.0]
    bed.run(10, until=lambda b: (peak.__setitem__(0, max(peak[0], L.head_of(her.body))), pr["s"][her.slot]["out"] is not None)[1])
    ctx.check(pr["s"][her.slot]["out"] == "ache" and peak[0] <= 0.4 + 1e-6, "at an ache of 0.4 she is out of the ring (%s, peak %.3f)" % (pr["s"][her.slot]["out"], peak[0]))
    ctx.check(f(her.ah.get("end_t")) <= bed.now + 1e-6, "and her session is over")

    # ---- no kindness keeps her longer
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(20)
    e0 = her.ah["end_t"]
    for verb in ("soothe", "pause", "lift"):
        res = bed.act(verb, None if verb == "pause" else her.slot)
        ctx.check(res.ok and her.ah["end_t"] <= e0 + 1e-6, "%s: %s; her end is not moved out (%.0f, was %.0f)" % (verb, res.code, her.ah["end_t"], e0))
    ctx.check(bed.dev["st"]["mind"] == 0, "the ring rests and her thread is dark")
    bed.run(GH * 0.5)
    ctx.check(L.head_of(her.body) < 0.01, "an ache goes when the counting stops")

    # ---- the player's false sum, the hood and the Wright
    bed = ctx.bed(mind=False)
    bed.fill("rested", n=2)
    from sentient.hollow import panel as P
    ctx.check(bed.act("housing").ok and bed.dev["st"]["fal"] & 4, "the housing opens and shows it")
    lk = P.compiled("lattice").lock_by_verb["rings"]
    pat = P.lock_answer(bed.hive, bed.dev, lk, c=P.Ctx(bed.H, bed.hive, bed.dev, bed.k, P.compiled("lattice"), None, bed.D))
    ctx.check(bed.act("rings", arg=pat).ok and bed.act("closeh").ok, "the pattern falls into line and the housing shuts on it")
    ctx.check(_fed(bed) and bed.dev["st"]["fal"] & 2 and not bed.dev["st"]["fal"] & 4, "the next mission has a false sum to fly on, and the beads say so")
    ctx.check(bed.act("hood").ok and not ECO.running(bed.dev), "the hood stops the ring")
    bed.run(2)
    ctx.check(bed.dev["st"]["mind"] == 0, "and nobody counts under it")
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, "player") and bed.do("restart") and ECO.running(bed.dev), "a Wright takes it off; the player's hand is refused")

    # ---- far from everyone the same hours count the same
    a, b = ctx.beds(2, mind=False)
    for x in (a, b):
        x.fill("rested", out=True)
    a.far(3 * GH)
    b.far(3 * GH, steps=30)
    pa, pb = a.dev["proc"], b.dev["proc"]
    ctx.check(a.dev["st"]["cnt"] == b.dev["st"]["cnt"] >= 4, "three hours far off: %d sums in one step, %d in thirty" % (a.dev["st"]["cnt"], b.dev["st"]["cnt"]))
    ctx.near("the ache owed after three hours far off", pa["s"][0]["hp"], pb["s"][0]["hp"], tol=1e-4)
    return ctx.results


def f(v):
    try:
        return float(v or 0.0)
    except (TypeError, ValueError):
        return 0.0


def _fed(bed):
    return bool(((bed.hive.get("eco") or {}).get("missions_v2") or {}).get("false_sum"))


def world(ctx, w):
    ctx.check(w.dev["st"].get("mind", 0) >= 0 and isinstance(w.dev.get("proc"), dict), "the ring keeps its record in a real hive")
