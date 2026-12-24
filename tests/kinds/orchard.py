"""The Replenishment Orchard (WP-D2.4): what is the Orchard's alone (plan.md section 2, wave D2)."""
import copy
import math
import re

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
    her.set(plasma=0.0, hb=0.0, plt=0.0, hunger=0.2, thirst=0.2, energy=0.8)
    if t > 5:
        bed.dev["proc"]["s"][her.slot]["h"] = 2.0


def _pull(bed, her, t):
    if t >= 1:
        her.pin(refuse=1.0)


def _bleeding(bed, her, t):
    her.set(blood_loss=0.15)
    bed.stock("haem", 10.0)
    bed.dev["proc"]["s"][her.slot]["h"] = 1.0


def _chilled(bed, her, t):
    """As if she had been put in with cold hands some hours ago: the couch does the rest."""
    if t == 5:
        bed.dev["proc"]["s"][her.slot]["limb"] = 36.2


REACH = {
    "drip": lambda bed, her, t: None,
    "transfusion": _drained,
    "warm": _chilled,
    "warmer": lambda bed, her, t: bed.act("dial", her.slot, ["warm", 36.8]) if t == 5 else None,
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
    a0 = bed.hive.get("alarm", 0.0)
    ctx.check(bed.release(her), "and the cuffs open")
    ctx.near("a woman freed raises the hive's alarm by 0.35, as at any machine", bed.hive.get("alarm", 0.0) - a0, 0.35, tol=1e-6)
    for unit in (True, False):
        bed = ctx.bed(mind=False)
        her = bed.put("drained")
        if unit:
            bed.unit("drone")
        bed.act("close", her.slot)
        bed.act("easeout", her.slot)
        bed.run(5)
        ln = bed.dev["st"]["ln"]
        bed.away()
        bed.run(1.3 * O.GH)
        s = bed.dev["proc"]["s"][her.slot]
        ctx.check((s["shut"], s["out"]) == ((False, False) if unit else (True, True)) and ln == 1 << her.slot
                  and bed.dev["st"]["ln"] == (0 if unit else 1 << her.slot),
                  "left alone %s: the line is %s (shut %s, out %s; the tile's mask %d, then %d)"
                  % ("with a Drone in the hive" if unit else "with no Drone", "set again" if unit else "left out", s["shut"], s["out"],
                     ln, bed.dev["st"]["ln"]))

    _panel(ctx)
    _far_and_near(ctx)
    _warm(ctx)
    _whole(ctx)
    _floors(ctx)
    _junk(ctx)
    _pour(ctx)
    _owed(ctx)
    _reach(ctx)
    _arms(ctx)
    _looks(ctx)
    return ctx.results


def _far_and_near(ctx):
    """A leached woman (the cocoon sends them here) mends alike, seen or not."""
    got = []
    for out in (False, True):
        bed = ctx.bed(mind=False)
        bed.stock("haem", 0.0)
        her = bed.put("rested", out=out, bone=0.7, plasma=0.5)
        her.med["bone"] = 0.7
        if not out:
            her.body.bone = 0.7
        bed.run(18 * O.GH, scale=10)
        got.append((her.med["bone"], her.med["plasma"]))
    ctx.near("18 hours: a leached woman's bone grows back out of the world as in it", got[1][0], got[0][0], tol=0.002)
    ctx.near("by what a body makes in 18 hours", got[1][0], 0.7 + 0.75 * O.OUT["bone"], tol=0.002)
    ctx.near("and her plasma too", got[1][1], got[0][1], tol=0.01)


def _panel(ctx):
    """The held tab does not pay for the tree's own figures; whoever asks for one, or for all, gets them."""
    bed = ctx.bed(mind=False)
    her = bed.fill("drained")[0]
    bed.run(5)
    ran, real = [], O.Orchard.tree
    O.Orchard.tree = lambda self, *a: (ran.append(1), real(self, *a))[1]
    try:
        v = bed.k.vals(bed.H, bed.hive, bed.dev, her.slot, her.n, None)
        v.get("why"), v["ml"]
        n0 = len(ran)
        got = (v.get("trunk"), len(v["ring"]), "bank" in v, set(O.TREE) <= set(v), set(dict(v)) == set(v.keys()))
    finally:
        O.Orchard.tree = real
    ctx.check(n0 == 0 and len(ran) == 1 and got == ("swallow", 6, True, True, True),
              "a look at one woman leaves the tree uncounted; asked for, it is counted once (%d, %d, %s)" % (n0, len(ran), got))


def _count(bed, word):
    return sum(1 for e in bed.events if e[2] == word)


def _warm(ctx):
    """The cold she came in with leaves her hands and feet at the couch's rate, and only then has she a word for it."""
    got = {}
    for name, temp in (("cold", 34.5), ("warm", 37.0), ("feverish", 38.9)):
        bed = ctx.bed(mind=False)
        her = bed.put("rested", temp=temp)
        if name == "cold":
            bed.run(0.2 * O.GH)
            ctx.check(_count(bed, "warm") == 0, "a woman put in at %.1f C says nothing of warmth in her first ten minutes" % temp)
            ctx.check("cold" in bed.k.body_text(her.n, bed.now), "her body's voice says she is cold (%s)" % bed.k.body_text(her.n, bed.now)[:50])
            shown = bed.dev["proc"]["s"][her.slot]["limb"]
            ctx.near("and the panel's place shows her hands and feet as they are", shown, temp + 0.2 * O.WARM_H, rel=0.0, tol=0.02)
            t0, want = bed.now - 0.2 * O.GH, (36.6 - temp) / O.WARM_H
            bed.run(8 * O.GH, until=lambda *_: _count(bed, "warm") > 0)
            ctx.near("she feels it when %.1f C at %.1f C an hour have gone (hours)" % (36.6 - temp, O.WARM_H), (bed.now - t0) / O.GH, want, rel=0.0, tol=0.05)
            ctx.check("cold" not in bed.k.body_text(her.n, bed.now), "and is cold no longer")
        bed.run(8 * O.GH)
        got[name] = (_count(bed, "warm"), her.body.temp)
        if name == "warm":
            ok = bed.act("dial", her.slot, ["warm", 36.8]).ok
            bed.run(4)
            ctx.check(ok and _count(bed, "warmer") == 1 and _count(bed, "warm") == 0,
                      "the dial turned up over her: she feels that, and not that she had been cold (%d, %d)" % (_count(bed, "warmer"), _count(bed, "warm")))
    ctx.check(got["cold"][0] == 1, "a woman put in cold feels the couch warm her, once (%d; %.1f C)" % got["cold"])
    ctx.check(got["warm"][0] == 0, "one who was warm already has nothing to say of it (%d)" % got["warm"][0])
    ctx.check(got["feverish"][0] == 0, "nor has one who is cooling from a fever (%d; %.1f C)" % got["feverish"])
    limb = []
    for out in (False, True):                           # (two hours seen, or two hours unseen)
        bed = ctx.bed(mind=False)
        her = bed.put("rested", temp=34.5)
        bed.run(1)
        if out:
            bed.away()
        bed.run(2 * O.GH, scale=10)
        limb.append(bed.dev["proc"]["s"][her.slot]["limb"])
    ctx.near("two hours thaw her hands alike, seen or not", limb[1], limb[0], rel=0.0, tol=0.02)
    bed = ctx.bed(mind=False)                           # (and one put in while nobody was there: her record says how cold)
    her = bed.put("rested", out=True, temp=34.5)
    bed.run(2 * O.GH)
    bed.come(her)
    bed.run(1)
    ctx.near("one put in unseen has thawed as long as she has lain there", bed.dev["proc"]["s"][her.slot]["limb"], 34.5 + 2 * O.WARM_H, rel=0.0, tol=0.02)


def _whole(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested", hunger=0.44, thirst=0.44, temp=34.0, energy=0.05, plasma=0.0, hb=0.0, plt=0.0)
    bed.run(1.2 * O.GH)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, her.slot, her.n, None)
    ctx.check(not _count(bed, "mended") and v["whole"] not in ("now", "-") and "worn out" in v["why"],
              "a woman worn to nothing is not whole at one hour (energy %.2f; %s; %s)" % (her.body.energy, v["whole"], v["why"]))
    ctx.check("worn out" in bed.k.body_text(her.n, bed.now), "nor does her own body tell her so (%s)" % bed.k.body_text(her.n, bed.now)[:40])
    said, t0 = bed.k.left_h(bed.hive, bed.dev, her.slot, her.med, her.body), bed.now
    bed.run(20 * O.GH, until=lambda *_: _count(bed, "mended") > 0)
    took = (bed.now - t0) / O.GH
    ctx.near("the panel's hours are the hours it takes", took, said, tol=0.15)
    ctx.check(her.body.energy > O.STRONG and her.body.hunger < O.HUNGRY and her.body.thirst < O.THIRSTY,
              "whole is all the exit asks (energy %.2f, hunger %.2f, thirst %.2f)" % (her.body.energy, her.body.hunger, her.body.thirst))
    ctx.check(O.WHOLE == {"plasma": 0.12, "hb": 0.08, "plt": 0.1}, "the marks are read from the row's exit (%s)" % O.WHOLE)


def _floors(ctx):
    bed = ctx.bed()
    women = bed.fill("drained")
    for w in women:
        bed.dev["proc"]["s"][w.slot]["full"] = True
        w.pin(refuse=0.0)
    for i in range(20):                                 # (20 real seconds at 60x, every woman pulling and letting go)
        for w in women:
            w.pin(refuse=float(i % 2))
        bed.run(60, scale=60)
    most = {k: _count(bed, k) / len(women) for k in O.WORD}
    ctx.check(all(v <= 1.0 for v in most.values()), "at 60x no event comes twice in 20 real seconds (a woman: %s)" % most)
    ctx.check(most["drip"] > 0 and most["sealed"] > 0, "and each still comes once")


JUNK = [("proc", {"s": [None] * 6}), ("proc", {"s": "x"}), ("proc", "x"), ("proc", None), ("proc", {"fr": "x"}), ("proc", {"fr": float("nan")}),
        ("proc", {"s": [{"h": "x", "ml": None, "r": "q", "txh": "z", "tx": None, "seal_t": "y", "out": "no", "dial": "x", "limb": "x"}] * 6}),
        ("proc", {"s": [{"h": float("nan"), "ml": float("nan"), "r": float("nan"), "txh": float("inf"), "tx": 7, "limb": float("nan")}] * 6}), ("proc", {"s": [{}] * 6}),
        ("pend", "x"), ("shown", "x"), ("shown", {"dr": ["x"] * 6}), ("shown", {"dr": [None] * 6}), ("st", {"dr": "x"}), ("st", {})]


def _junk(ctx):
    from sentient.core import errors
    count = lambda: sum(errors.counts().values())
    bad = []
    for key, v in JUNK:
        bed = ctx.bed(mind=False)
        her, far = bed.put("drained", plasma=0.5), bed.put("drained", out=True, plasma=0.5)
        bed.run(5)
        v = copy.deepcopy(v)
        if isinstance(v, dict) and isinstance(v.get("s"), list) and isinstance(v["s"][0], dict):
            v["s"] = [dict(e, nid=(bed.dev["occ"] + [None] * 6)[i]) for i, e in enumerate(v["s"])]
        e0, p0 = count(), (her.med["plasma"], far.med["plasma"])
        bed.dev[key] = v
        bed.k.look(bed.dev, her.slot)
        bed.run(2 * O.GH)
        bed.panel(her.slot)
        fell = [p - w.med["plasma"] for p, w in zip(p0, (her, far))]
        s = bed.dev["proc"]["s"][her.slot]
        if count() != e0 or min(fell) < 0.05 or not 0 <= s["ml"] <= O.CAP_ML or s["out"]:
            bad.append("%s %.40r: %d errors, plasma fell %s" % (key, v, count() - e0, [round(x, 3) for x in fell]))
    ctx.check(not bad, "junk in a save heals: no hook raises and both women still mend (%d cases)" % len(JUNK) if not bad else "; ".join(bad))


def _pour(ctx):
    bed = ctx.bed(mind=False)
    bed.put("drained")
    inv = bed.H.s.player.inv
    for slot in range(len(inv.slots)):
        inv.slots[slot] = None
    for key, n in (("raw_beef", 1), ("ale", 1), ("salt", 1)):
        inv.add({"k": key, "n": n})
    bed.dev["proc"]["fr"] = 2.0
    bed.run(1)
    r = bed.act("pour")
    ctx.check(not r.ok, "raw meat, ale and salt are not poured into sick women (%s)" % r.text)
    inv.add({"k": "cake", "n": 1})
    inv.add({"k": "bread", "n": 1})
    for key, name, gel in (("bread", "bread", 0.24), ("cake", "cake", 0.56), ("drip_flask", "drip flask", 0.2)):
        if key == "drip_flask":
            inv.add({"k": key, "n": 1})
        a, po = bed.dev["proc"]["fr"], bed.dev["st"]["po"]
        r = bed.act("pour")
        ctx.check(bed.dev["st"]["po"] == po + 1, "and the tile counts the mouthful the trunk swallows (%s)" % bed.dev["st"]["po"])
        ctx.near("the plainest first: %s gives what is in it" % name, bed.dev["proc"]["fr"] - a, gel, tol=1e-6)
        ctx.check(name in r.text, "and the answer names it (%s)" % r.text)
        bed.wait(5)


def _owed(ctx):
    bed = ctx.bed(mind=False)
    her = bed.fill("drained")[0]
    bed.run(5)
    ctx.check(bed.dev["st"]["up"] == 1, "a trunk with women under it lifts")
    bed.dev["proc"]["fr"] = 0.0
    bed.stock("gel", 0.0)
    bed.eco["debt"]["gel"] = 50.0
    bed.run(20)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, her.slot, her.n, None)
    ctx.check(bed.dev["st"]["up"] == 0 and v["trunk"] == "dry" and v["rate"] > 0 and "past the tree" in v["why"],
              "with gel owed nothing climbs, she is still fed, and the panel says from where (%s)" % v["why"])


def _reach(ctx):
    """The hive's own stand, in halls it really built: the cup and the tap are within an arm of it."""
    from sentient.hollow import hive_gen2 as G2
    js = ctx.js("kind")
    pt = {k: [float(x) for x in re.search(r"const %s = \[([-\d., ]+)\]" % k, js).group(1).split(",")] for k in ("CUP", "TAP")}
    worst, n = 0.0, 0
    for size, doc in (("small", "labor"), ("medium", "archive")):
        plan = G2.build_hive2(1234, doc, size)
        for d in [d for d in plan["devices"] if d["kind"] == "orchard"]:
            c = [O.Orchard().body_at({"a": d["a"], "sc": d["sc"], "f": d["f"]}, i)[0] for i in range(6)]
            cx, cz = sum(p[0] for p in c) / 6, sum(p[2] for p in c) / 6
            yaw = -(d["f"] % 4) * math.pi / 2
            X, Z = d["stand"][0] + 0.5 - cx, d["stand"][2] + 0.5 - cz
            x, z = X * math.cos(yaw) - Z * math.sin(yaw), X * math.sin(yaw) + Z * math.cos(yaw)
            n += 1
            worst = max([worst] + [math.hypot(x - p[0], z - p[2]) for p in pt.values()])
            near = min(math.hypot(x - p[0], z - p[2]) for p in pt.values())
            ctx.check(near > 0.45, "%s: the unit does not stand in the cup (%.2f m)" % (size, near))
    ctx.check(n > 0 and worst <= 0.95, "the root's cup and tap are within a unit's arm of the hive's own stand (%d trees, at most %.2f m)" % (n, worst))


def _arms(ctx):
    """Where the loading arms will put in and take out: over the cup, over the rack; clear of every woman from above."""
    js = ctx.js("kind")
    cup = [float(x) for x in re.search(r"const CUP = \[([-\d., ]+)\]", js).group(1).split(",")]
    row = [[float(x) for x in f.split(",")] for f in re.findall(r"\[([-\d., ]+)\]", re.search(r"const FLASKS = \[(.+)\];", js).group(1))]
    m = re.search(r"\n  in: \[CUP\[0\], CUP\[1\] \+ ([\d.]+), CUP\[2\]\], out: \[FLASKS\[1\]\[0\], FLASKS\[1\]\[1\] \+ ([\d.]+), FLASKS\[1\]\[2\]\],", js)
    ctx.check(m and 0.0 < float(m.group(1)) <= 0.3 and 0.0 < float(m.group(2)) <= 0.3 and len(row) == 3,
              "the arms put in over the cup and take out over the rack's middle flask")
    seats, far = [O.Orchard().body_at({"a": [0, 0, 0], "f": 0}, i)[0] for i in range(6)], []      # (the ring as the browser draws it)
    cx, cz = sum(p[0] for p in seats) / 6, sum(p[2] for p in seats) / 6
    for p in (cup, row[1]):
        for s in seats:
            x, z = s[0] - cx, s[2] - cz             # (she lies along the ray from the trunk, feet to it: 0.8 m either way)
            r = math.hypot(x, z)
            along = (p[0] * x + p[2] * z) / r
            far.append(math.hypot(p[0] - x / r * clamp_(along, r - 0.8, r + 0.8), p[2] - z / r * clamp_(along, r - 0.8, r + 0.8)))
    ctx.check(min(far) >= 0.8, "an arm that comes down there stays half a metre clear of every woman's sides (%.2f m from her middle)" % min(far))


def clamp_(v, lo, hi):
    return max(lo, min(hi, v))


def _looks(ctx):
    """What the panel's Looks declare is what the browser draws until they are changed."""
    m = re.search(r"const LOOK = \{ fruit: '(#[0-9a-f]{6})', veins: ([\d.]+) \}", ctx.js("kind"))
    want = {c.k: c.default for c in O.Orchard.controls.cos if c.k in ("fruit", "veins")}
    ctx.check(m and want == {"fruit": m.group(1), "veins": float(m.group(2))}, "the Looks' defaults are the browser's own (%s)" % want)
