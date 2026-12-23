"""The Replenishment Orchard (WP-D2.4): what is the Orchard's alone (plan.md section 2, wave D2)."""
import math

from sentient.hollow import dev_orchard as O
from sentient.hollow import economy as ECO


def _company(bed, her, t):
    """Another captive on the next couch, awake and in view."""
    her.set(fear=0.1, anger=0.0, energy=0.9, outgoing=1.0, kind=1.0, hush=0.0, plasma=0.0)
    her.n.percepts = [{"kind": "person", "id": "w1", "dist": O.RING, "held": True}]


def _drained(bed, her, t):
    her.set(plasma=0.5, hb=0.3)
    bed.stock("haem", 24.0)


def _well(bed, her, t):
    her.set(plasma=0.0, hb=0.0, plt=0.0)
    if t > 5:
        bed.dev["proc"]["s"][her.slot]["h"] = 2.0


def _pull(bed, her, t):
    if t >= 1:
        her.pin(refuse=1.0)


def _bleeding(bed, her, t):
    her.set(blood_loss=0.15)
    bed.stock("haem", 10.0)
    bed.dev["proc"]["s"][her.slot]["h"] = 1.0


REACH = {
    "drip": lambda bed, her, t: None,
    "transfusion": _drained,
    "warm": lambda bed, her, t: her.set(temp=37.1),
    "sealed": _pull,
    "mended": _well,
    "whisper": _company,
    "refuse": lambda bed, her, t: her.set(anger=1.0, fear=0.1, energy=1.0, courage=1.0, willpower=1.0, proud=1.0, stubborn=1.0),
    "despair": lambda bed, her, t: her.set(hope=0.0, sadness=1.0, energy=0.4),
    "doze": lambda bed, her, t: her.set(energy=0.1, fear=0.0, plasma=0.4),
    "verb:transfuse": _bleeding,
    "verb:full": lambda bed, her, t: bed.stock("gel", 30.0),
}


def _fell(bed, her, key, hours):
    a = her.med.get(key, 0.0)
    bed.run(hours * O.GH)
    return (a - her.med.get(key, 0.0)) * 24.0 / hours


def checks(ctx):
    # ---- 3.7's rates, and the unit
    bed = ctx.bed(mind=False)
    bed.stock("haem", 0.0)
    her = bed.put("drained", plasma=0.38, hb=0.14, plt=0.25, tone=0.8, blood_loss=0.0)
    a = dict(her.med)
    bed.run(2 * O.GH)
    for k, want in (("hb", 0.18), ("plt", 0.5), ("plasma", 0.75), ("tone", 0.1)):
        ctx.near("%s falls %.2f a day at the hive's drip" % (k, want), (a[k] - her.med[k]) * 12.0, want, rel=0.02)

    bed = ctx.bed(mind=False)
    bed.stock("haem", 10.0)
    her = bed.put("drained", plasma=0.3, hb=0.3, plt=0.0, blood_loss=0.1)
    a, blood = dict(her.med), her.body.blood
    bed.run(3 * O.GH)
    s = bed.dev["proc"]["s"][her.slot]
    ctx.check(s["tx"] == 1 and s["txh"] == 0.0, "a woman with hb 0.30 is given her unit, once (tx %s, %.2f h left)" % (s["tx"], s["txh"]))
    ctx.near("the unit takes 0.07 off hb on top of the drip", a["hb"] - her.med["hb"], 0.07 + 3 * 0.0075, rel=0.03)
    ctx.near("and 0.03 off plasma", a["plasma"] - her.med["plasma"], 0.03 + 3 * 0.03125, rel=0.03)
    ctx.check(blood < her.body.blood <= her.body.blood_max, "her blood rises and never past her full volume")

    # ---- who is never given one
    bed = ctx.bed(mind=False)
    bed.stock("haem", 4.9)
    low = bed.put("drained", hb=0.3)
    bed.run(2 * O.GH)
    ctx.check(not bed.dev["proc"]["s"][low.slot]["tx"], "nobody is given blood from a bank under %g units" % O.BANK_MIN)
    bed = ctx.bed(mind=False)
    bed.stock("haem", 12.0)
    fit = bed.put("rested", hb=0.1, plasma=0.3)
    bed.run(2 * O.GH)
    ctx.check(not bed.dev["proc"]["s"][fit.slot]["tx"], "nor a woman with hb 0.10 and plasma 0.30")
    ctx.check(not bed.act("transfuse", fit.slot).ok, "nor by the player's hand, while she has lost no blood")

    # ---- she pulls the line
    calm, angry = ctx.beds(2, mind=False)
    got = []
    for b, r in ((calm, 0.0), (angry, 1.0)):
        b.stock("haem", 0.0)
        w = b.put("drained", plasma=0.4, hb=0.1, blood_loss=0.0, hunger=0.44, thirst=0.44)
        w.pin(refuse=r)
        p0 = w.med["plasma"]
        b.run(2 * O.GH)
        got.append((b.dev["proc"]["s"][w.slot]["ml"], p0 - w.med["plasma"], w))
    ctx.near("the line seals when she refuses: half the drip", got[1][0] / got[0][0], 0.5, rel=0.02)
    ctx.near("and half the mending of her plasma", got[1][1] / got[0][1], 0.5, rel=0.02)
    ctx.check(got[1][2].body.hunger <= 0.45 and got[1][2].body.thirst <= 0.45, "she is still never hungry past the fed clamp (%.2f, %.2f)"
              % (got[1][2].body.hunger, got[1][2].body.thirst))

    # ---- the fruit tells it, and the Drone's canister
    ctx.check(angry.dev["proc"]["fr"] > calm.dev["proc"]["fr"], "the fruit of a woman who refuses swells")
    bed = ctx.bed(mind=False)
    bed.dev["proc"]["fr"] = 1.0
    bed.fill("drained", 2)
    bed.run(10)
    ctx.check("carry" in bed.open_chores(), "a crown under a third calls a Drone (fr %.2f)" % bed.dev["st"]["fr"])
    bed.stock_for("carry")
    ctx.check(bed.k.pour(bed.H, bed.hive, bed.dev, "p") is False, "the player's hand is not the hive's")
    ctx.check(bed.k.pour(bed.H, bed.hive, bed.dev, bed.unit("drone")) and bed.dev["proc"]["fr"] > 1.9, "its canister goes up the trunk at once")

    # ---- loot only above the care reserve
    bed = ctx.bed(mind=False)
    bed.fill("rested", 6)
    for res, v in (("gel", "dripflask"), ("salt", "salt")):
        bed.stock(res, ECO.reserve_of(bed.hive, res) + 0.05)
        ctx.check(not bed.act(v).ok, "%s is refused at the reserve of %s (%.2f units)" % (v, res, ECO.reserve_of(bed.hive, res)))
        bed.stock(res, ECO.reserve_of(bed.hive, res) + 5.0)
        ctx.check(bed.act(v).ok, "and given above it")

    # ---- a full drip meets the cap: one long step is many short ones, and nobody is slowed
    far, slow = ctx.beds(2, mind=False)
    for b, steps in ((far, 1), (slow, 900)):
        w = b.put("drained", out=True, plasma=0.8, plt=0.6)
        b.far(1.0)
        b.dev["proc"]["s"][w.slot]["full"] = True
        b.far(18 * O.GH, steps=steps)
    m1, m2 = (b.hive["devices"][b.dev["id"]]["proc"]["s"][0] for b in (far, slow))
    ctx.near("18 hours in one step or in 900: the same litre and a half", m1["ml"], m2["ml"], rel=0.005)
    p1, p2 = (b.H.s.npcs.index[b.dev["occ"][0]]["med"]["plasma"] for b in (far, slow))
    ctx.near("and the same plasma", p1, p2, tol=0.005)

    # ---- the ring
    pts = [bed.k.body_at(bed.dev, i) for i in range(6)]
    cx, cz = (sum(p[0][i] for p in pts) / 6 for i in (0, 2))
    ok = all(abs(math.hypot(p[0][0] - cx, p[0][2] - cz) - O.RING) < 1e-6
             and abs(-math.sin(p[1]) * (cx - p[0][0]) - math.cos(p[1]) * (cz - p[0][2]) - O.RING) < 1e-6 for p in pts)
    js = ctx.js("kind")
    ctx.check("R = %s, SEAT_Y = %s," % (O.RING, O.SEAT_Y) in js and "origin: [0, SEAT_Y, 0]" in js
              and "seatH: %s" % O.SEAT_Y in ctx.js("pose"),
              "the browser's ring, seat height and pose are the server's, and the tree stands on the floor")
    ctx.check(ok, "six couches on a ring of %.1f m, every one facing the trunk" % O.RING)

    # ---- a line shut and forgotten is set again; one watched is not
    bed = ctx.bed(mind=False)
    her = bed.put("drained")
    ctx.check(bed.act("close", her.slot).ok and bed.act("easeout", her.slot).ok, "the valve shuts, then the line comes out")
    bed.run(1.5 * O.GH)
    ctx.check(bed.dev["proc"]["s"][her.slot]["out"], "with somebody by, it stays out")
    ctx.check(bed.release(her), "and the cuffs open")
    return ctx.results
