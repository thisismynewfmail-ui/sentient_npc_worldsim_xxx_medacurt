"""Galvanic String (WP-D1.3): what is the String's alone (economy_minds.md 2.5.1, controls.md 4.3.1).

The power of the string is its weakest cell's, for all of them; the taper over 0.5 and the shunt at 0.7; solidarity; the
one who refuses; the pile, and what the battery gains from surplus; a string opened by the player, the band it costs and
the care that is held through it; the quiet way out against the loud one; and that nothing in the model or the pose shows
a current in her or a drop on her sleeves."""
import os
import random
import re

from sentient.hollow import dev_galvanic as G
from sentient.hollow import economy as ECO
from sentient.hollow import panel_math as PM

REACH = {
    "U-E": lambda bed, her, t: her.set(strain=0.0, grade={"stamina": 1.0}),       # (the row's rate is eight women at their best)
    "drop": lambda bed, her, t: bed.act("open") if t == 10 else None,
    "run": lambda bed, her, t: (bed.act("open") if t == 5 else bed.line("charge", 1.0) if t == 8 else
                                bed.do("restart") if t == 12 else None),
    "shunt": lambda bed, her, t: her.set(strain=0.699, energy=0.9),
    "carry": lambda bed, her, t: (bed.put("calm", kind=1.0) if t == 0 else
                                  [w.pin(share=1.0) for w in _others(bed, her)]),
    "share": lambda bed, her, t: her.set(kind=1.0, fear=0.0, anger=0.0),
    "open": lambda bed, her, t: her.set(anger=1.0, rebellious=1.0, fear=0.0),
    "slump": lambda bed, her, t: her.set(strain=0.55, energy=0.2),
    "verb:tap": lambda bed, her, t: bed.dev["st"].update(pile=0.9),
}


def _others(bed, her):
    from tests.kinds import Her
    return [Her(bed, nid) for nid in bed.dev["occ"] if nid and nid != her.nid]


def full(ctx, out=False, strain=0.0, stamina=0.5, **kw):
    bed = ctx.bed(mind=False, **kw)
    eight = bed.fill("rested", out=out)
    for w in eight:
        w.set(strain=strain, grade={"stamina": stamina})
    return bed, eight


def power(bed):
    return ECO.power_of(bed.H, bed.hive, bed.dev)


def checks(ctx):
    the_weakest_sets_it(ctx)
    taper_and_shunt(ctx)
    one_step_or_many(ctx)
    solidarity(ctx)
    refusal(ctx)
    her_own_no(ctx)
    tired_all_the_same(ctx)
    the_water(ctx)
    the_cushions(ctx)
    pile_and_battery(ctx)
    two_ways_out(ctx)
    opened(ctx)
    hands(ctx)
    the_crack(ctx)
    its_lights(ctx)
    never_in_her(ctx)
    return ctx.results


def the_weakest_sets_it(ctx):
    bed, w = full(ctx, stamina=1.0)
    ctx.near("eight whole cells", power(bed), 0.6, rel=0.001)
    w[3].set(grade={"stamina": 0.0})
    ctx.near("the same eight with one of quality 0.4", power(bed), 0.075 * 8 * 0.4, rel=0.001)
    w[3].set(grade={"stamina": 1.0}, strain=0.6)
    ctx.near("the same eight with one tired to 0.6", power(bed), 0.075 * 8 * 0.5, rel=0.001)
    bed.let_out(w[3], "freed")
    ctx.near("seven, her seat bridged by the Wrights' plate", power(bed), 0.075 * 7, rel=0.001)
    bed.dev["sat"] = {"salt": 0.0}
    ctx.near("with no salt at all", power(bed), 0.075 * 7 * 0.7, rel=0.001)
    bed.dev["sat"] = {}
    k = bed.k
    occ = ECO.occ_of(bed.H, bed.dev)[bed.dev["id"]]
    ctx.check(k.eco_units(bed.hive, bed.dev, "salt", occ) == 1.0 == k.eco_units(bed.hive, bed.dev, "water", occ),
              "salt and water are the string's: one unit whoever sits in it")
    ctx.near("its waste heat, seven of eight cells", k.eco_units(bed.hive, bed.dev, "heat", occ), 7 / 8.0)


def taper_and_shunt(ctx):
    s, h = G.tire(0.0, 1.0, 5.0)
    ctx.near("strain after 5 gh", s, 0.30, rel=1e-6)
    ctx.near("... and as many hours of work paid for", h, 5.0, rel=1e-6)
    a = G.tire(0.45, 1.0, 1.0)[0] - 0.45
    b = G.tire(0.60, 1.0, 1.0)[0] - 0.60
    c = G.tire(0.69, 1.0, 0.1)[0] - 0.69
    ctx.check(a > b > 0 and c / 0.1 < 0.4 * G.STRAIN_H, "over 0.5 the draw tapers (%.4f, then %.4f an hour)" % (a, b))
    ctx.check(G.tire(0.5, 1.0, 1e4)[0] == G.SHUNT, "it ends at 0.7, however long it is left on")
    bed, w = full(ctx)
    w[2].set(strain=0.6995)
    bed.run(60)
    ctx.check(w[2].med["strain"] <= 0.7 and bed.dev["proc"]["s"][2]["shunt"], "at 0.7 her cell shunts itself (%.3f)" % w[2].med["strain"])
    ctx.check(power(bed) > 0.0 and not bed.dev["st"]["cells"] & 4 and bed.dev["st"]["br"] & 4,
              "the string runs on with seven, the light going round her (%.3f pu)" % power(bed))
    s0 = w[2].med["strain"]
    bed.run(100)
    ctx.check(w[2].med["strain"] < s0, "off the string her strain falls (%.4f to %.4f)" % (s0, w[2].med["strain"]))


def one_step_or_many(ctx):
    a, wa = full(ctx, out=True, strain=0.2)
    b, wb = full(ctx, out=True, strain=0.2)
    a.far(395, steps=1)
    b.far(395, steps=395)
    d = max(abs(x.med["strain"] - y.med["strain"]) for x, y in zip(wa, wb))
    ctx.check(d < 0.01, "a shift in one step is a shift in seconds on every woman (off by %.4f at most)" % d)
    for k in ("cur", "pile"):
        d = abs(a.dev["st"][k] - b.dev["st"][k])
        ctx.check(d < 0.01, "... and on the string's %s (off by %.4f)" % (k, d))


def solidarity(ctx):
    bed, w = full(ctx, strain=0.1)
    w[4].set(strain=0.3)
    w[3].pin(share=1.0)
    s = [x.med["strain"] for x in w]
    bed.run(50)
    d = [x.med["strain"] - y for x, y in zip(w, s)]
    ctx.near("a gh of strain on a woman nobody helps", d[0], 0.06, rel=0.03)
    ctx.near("... on the one who shares", d[3], 0.06 * 1.2, rel=0.03)
    ctx.near("... on the tired one beside her", d[4], 0.06 * 0.8, rel=0.03)
    # whom she helps is what the server says, to the picture too - of equals, of nearly equals, and it does not flicker between them
    bed, w = full(ctx, strain=0.2)
    w[3].pin(share=1.0)
    turned, n, wrong = 0, None, []
    for k in range(40):
        w[2].set(strain=0.2 + 0.004 * (k % 2))
        w[4].set(strain=0.2 + 0.004 * ((k + 1) % 2))
        bed.run(1)
        ln = G.Line(bed.hive, bed.dev, ECO.occ_of(bed.H, bed.dev)[bed.dev["id"]])
        to = bed.k.snap(bed.H, bed.dev, 3, w[3].n, w[3].ah)["to"]
        wrong += [] if ln.help[3] == [3 + to] else [(k, 3 + to, ln.help[3])]
        turned, n = turned + (n not in (None, to)), to
    ctx.check(not wrong, "she is shown turned to the one she helps, every second of forty (%s)" % (wrong[:2] or "none wrong"))
    ctx.check(n in (1, -1) and turned == 0, "between two who are as good as equal she stays with one (turned %d times in 40 s)" % turned)
    w[3 - n].set(strain=0.4)
    bed.run(2)
    ctx.check(bed.k.snap(bed.H, bed.dev, 3, w[3].n, w[3].ah)["to"] == -n, "and turns to the other when she is plainly worse off")


def refusal(ctx):
    bed, w = full(ctx, strain=0.1)
    bed.run(5)
    p0 = power(bed)
    w[5].pin(open=1.0)
    s = [x.med["strain"] for x in w]
    bed.run(25)
    ctx.check(p0 > 0 and power(bed) == 0.0, "one woman's no drops the whole string (%.3f to %.3f pu)" % (p0, power(bed)))
    ctx.check(all(x.med["strain"] <= y for x, y in zip(w, s)), "and all eight rest while she holds it")
    ctx.check(bed.dev["st"]["open"] == 1 and not bed.dev["st"]["cells"] & 32, "the tile shows where the light stops")
    notes = (bed.hive.get("notes") or {}).get(w[5].nid) or {}
    ctx.check(notes.get("open") == 1, "the hive notes who, once (%s)" % notes)
    for v in ("cover", "lay", "closec"):
        if v == "lay":
            _give(bed, "chitin_plate")
        bed.act(v, slot=5)
    bed.run(5)
    ctx.check(power(bed) == 0.0 and bed.dev["proc"]["s"][5]["bridged"],
              "bridged by the player in the middle of her no: it does not put the other seven back to work")
    bed.run(60)
    ctx.check(power(bed) > 0.0, "an hour later the seven run on past her, though she still says no (%.3f)" % power(bed))
    # freed instead, in the middle of her no: the same hour's dark
    bed, w = full(ctx, strain=0.1)
    w[5].pin(open=1.0)
    bed.run(5)
    ok = bed.let_out(w[5], "freed")
    bed.run(5)
    ctx.check(ok and power(bed) == 0.0, "freed in the middle of her no: it does not put the other seven back to work either (%.3f)" % power(bed))
    bed.run(60)
    ctx.check(power(bed) > 0.0, "an hour later the seven run on without her (%.3f)" % power(bed))
    # two at once: both are named, and each one's own snapshot says that her hands are off
    bed, w = full(ctx, strain=0.1)
    w[2].pin(open=1.0)
    w[4].pin(open=1.0)
    bed.run(5)
    b = G.Board(_c(bed))
    ctx.check(all(b.name(i) in b.why() for i in (2, 4)) and [r["s"] for r in b.sat()].count("holds it open") == 2, "two hold it open, and the panel names both (%s)" % b.why())
    ctx.check(not bed.dev["st"]["cells"] & 20, "neither is a closed cell on the tile (%s)" % bin(bed.dev["st"]["cells"]))
    snap = [bed.k.snap(bed.H, bed.dev, i, x.n, x.ah) for i, x in enumerate(w)]
    ctx.check([x["op"] for x in snap] == [0, 0, 1, 0, 1, 0, 0, 0], "and the snapshot tells each one's own hands (%s)" % [x["op"] for x in snap])
    far, _ = full(ctx, out=True)
    near, _ = full(ctx)
    ctx.near("out of the world the hive loses 3 % to it", power(far) / power(near), 0.97, rel=0.001)


def her_own_no(ctx):
    """Her own mind, no flag pinned: one angry woman (the other seven are never asked, so that every no here is hers).  Her
    no lasts as long as she means it, is noted once, and nobody tells her that somebody did it."""
    from sentient.hollow.klines.galvanic import LINES
    heard = [x.split("{")[0] for pair in LINES["galvanic.drop"] for x in pair]
    spells, notes, told, others, said, real = [], 0, 0, 0, [], G.opener
    try:
        for seed in range(4):
            bed = ctx.bed(mind=True)
            random.seed(ctx.seed * 10 + seed)
            w = bed.fill("rested")
            her, n = w[5], 0
            G.opener = lambda ah, her=her: ah is not None and ah is her.ah and real(ah)
            for _ in range(300):
                her.set(anger=1.0, rebellious=1.0, fear=0.0)
                bed.run(1)
                if bed.dev["proc"].get("opener") == her.nid:
                    n += 1
                elif n:
                    spells.append(n)
                    n = 0
            told += her.events.count("drop")
            others += sum(x.events.count("drop") for x in w if x is not her)
            notes += ((bed.hive.get("notes") or {}).get(her.nid) or {}).get("open", 0)
            said += [t for t in her.said if any(str(t).startswith(h) for h in heard if h)]
            spells += [n] if n else []
    finally:
        G.opener = real
    spells.sort()
    mid = spells[len(spells) // 2] if spells else 0
    ctx.check(len(spells) >= 4 and mid >= 3, "a no of her own lasts as long as she means it, and is not over in the second it began (%d of them, %s s in the middle)" % (len(spells), mid))
    ctx.check(told == 0 and others > 0, "the seven others see the light go out (%d times), she is not told of it (%d)" % (others, told))
    ctx.check(not said, "and she never asks who did that (%s)" % (said[:2] or "nothing"))
    ctx.check(notes == len(spells), "each no is noted once (%d notes, %d spells)" % (notes, len(spells)))


def tired_all_the_same(ctx):
    """The same shift near and far, let out at its end by every way: in the world again she is as tired either way."""
    for way in ("freed", "transfer", "rescued"):
        got = []
        for out in (False, True):
            bed, w = full(ctx, out=False)
            her = w[2]
            for x in w:
                x.set(energy=0.95)
            if out:
                bed.leave(her)
            e0 = 0.95
            bed.far(400, steps=8)
            if not out:                       # (near: what the string itself takes; the body's own waking hours are not its)
                got.append(G.ENERGY_H * G.tire(0.0, 1.0, 8.0)[1])
                continue
            ctx.check(bed.let_out(her, way), "%s out of the world" % way)
            bed.come(her)
            before = her.body.energy
            bed.far(1, steps=1)               # (the string's next beat finds her in the world)
            got.append(before - her.body.energy)
            ctx.check("owed" not in bed.dev["proc"], "... told once, and no more (%s)" % bed.dev["proc"].get("owed"))
        ctx.near("the string's share of her tiredness, %s far away" % way, got[1], got[0], rel=0.05)
    now = 1000.0
    pr = {}
    G.Galvanic._owe(pr, "x", 0.24, now)
    ctx.near("a night's rest since gives half of it back", G.Galvanic._due(pr["owed"]["x"], now + 12 * 50.0), 0.12, rel=0.01)
    ctx.check(G.Galvanic._due(pr["owed"]["x"], now + 1200.0) <= 1e-9, "and a day all of it")


def the_water(ctx):
    bed, w = full(ctx, stamina=1.0)
    p0, s = power(bed), [x.med["strain"] for x in w]
    occ = ECO.occ_of(bed.H, bed.dev)[bed.dev["id"]]
    bed.dev["sat"] = {"water": 0.5}
    ctx.near("with half its water", power(bed), p0 * 0.5, rel=0.001)
    bed.dev["sat"] = {"water": 0.0}
    ctx.check(power(bed) == 0.0, "with dry gutters it stands")
    ctx.check(bed.k.eco_units(bed.hive, bed.dev, "water", occ) == 1.0 and bed.k.eco_units(bed.hive, bed.dev, "salt", occ) == 0.0,
              "a dry string asks for its water and eats no salt")
    bed.run(20, hive=None)
    ctx.check(all(x.med["strain"] <= y for x, y in zip(w, s)), "and draws on nobody")
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    ctx.check(bed.dev["st"]["open"] == 1 and bed.dev["proc"]["dry"] is True, "the tile shows it standing")
    ctx.check("dry" in G.Board(_c(bed)).why(), "the panel says why (%s)" % G.Board(_c(bed)).why())
    bed.dev["sat"] = {"water": 0.2}
    ctx.check(power(bed) == 0.0, "a trickle does not start it")
    bed.dev["sat"] = {"water": 0.4}
    ctx.check(power(bed) > 0.0, "it wets again with a third of its water")


def _c(bed, slot=None):
    from types import SimpleNamespace
    return SimpleNamespace(H=bed.H, hive=bed.hive, dev=bed.dev, slot=slot)


def the_cushions(ctx):
    a, wa = full(ctx)
    b, wb = full(ctx)
    b.dev["p"] = {"warm": 38.0}
    for bed in (a, b):
        bed.run(50)
    ctx.near("warm cushions ease the draw by a fifth", wb[0].med["strain"] / wa[0].med["strain"], 0.8, rel=0.02)
    occ = ECO.occ_of(b.H, b.dev)[b.dev["id"]]
    ctx.near("... and keep half the deck's warmth", b.k.eco_units(b.hive, b.dev, "heat", occ), 0.5)


def pile_and_battery(ctx):
    bed, w = full(ctx, stamina=1.0)
    bed.free("bank", "lumen")
    bed.hive["lumen"] = 2
    l0 = ECO.lumen_total(bed.hive)
    bed.run(150, every=10)
    ctx.check(bed.dev["st"]["pile"] > 0.5, "the pile fills while the string runs (%.2f)" % bed.dev["st"]["pile"])
    ctx.check(ECO.lumen_total(bed.hive) > l0, "surplus becomes lumen cells (%.2f to %.2f)" % (l0, ECO.lumen_total(bed.hive)))
    bed.hive["lumen"] = 40
    p, s = bed.dev["st"]["pile"], [bed.k.exposure(bed.H, bed.hive, bed.dev, i, x.n, x.sm)["strain"] for i, x in enumerate(w)]
    r = bed.act("tap")
    ctx.check(r.ok and abs(p - 0.25 - bed.dev["st"]["pile"]) < 1e-6, "a cell tapped costs a quarter of the pile (%s)" % r.code)
    ctx.check(all(bed.k.exposure(bed.H, bed.hive, bed.dev, i, x.n, x.sm)["strain"] <= s[i] + 1e-9 for i, x in enumerate(w)),
              "and never raises the draw on anyone")
    bed.dev["st"]["pile"] = 0.2
    ctx.check(not bed.act("tap").ok, "a low pile gives nothing")


def _give(bed, key):
    from sentient.items import items as I
    from sentient.items.inventory import Inventory
    if getattr(bed.H.s.player, "inv", None) is None:
        bed.H.s.player.inv = Inventory(24)
    bed.H.s.player.inv.add(I.make(key, 1))


def two_ways_out(ctx):
    bed, w = full(ctx, strain=0.1)
    bed.run(5)
    a0, p0 = bed.hive["alarm"], power(bed)
    ctx.check(not bed.act("free", slot=1).ok and not bed.act("lift", slot=1).ok, "neither her hands nor her strap before her cell is bridged")
    _give(bed, "chitin_plate")
    got = [bed.act(v, slot=1).code for v in ("cover", "lay", "closec")]
    ctx.check(got == ["ok"] * 3 and bed.hive["alarm"] <= a0, "cover, plate, cover: she is bridged and nothing hears it (%s)" % got)
    ctx.near("the string runs on with seven", power(bed), p0 * 7 / 8.0, rel=0.02)
    ctx.check(bed.H.s.player.inv.count("chitin_plate") == 0, "the plate stays in the bypass")
    s = w[1].med["strain"]
    bed.run(25)
    ctx.check(w[1].med["strain"] < s, "bridged, she is no longer drawn on")
    got = [bed.act(v, slot=1).code for v in ("lift", "free")]
    ctx.check(got == ["ok", "ok"] and not w[1].held, "her hands lifted, her strap off, she is out (%s)" % got)
    bed.k.retune(bed.H, bed.hive, bed.dev, "p")
    bed.k.do_cover(bed.H, bed.hive, bed.dev, 2, None, "p", None)
    bed.k.do_lay(bed.H, bed.hive, bed.dev, 2, None, "p", None)
    bed.k.do_closec(bed.H, bed.hive, bed.dev, 2, None, "p", None)
    bed.k.retune(bed.H, bed.hive, bed.dev, "p")
    ctx.check(bed.dev["proc"]["s"][2]["bridged"], "the player's own hand cannot put a bypass back in circuit")
    bed.k.retune(bed.H, bed.hive, bed.dev, bed.unit("wright"))
    ctx.check(not bed.dev["proc"]["s"][2]["bridged"], "a Wright's service finds it")


def opened(ctx):
    """The loud way: the switch thrown, the band falls through every step and care is held from the reserve."""
    bed, w = full(ctx, others=("cradle", "frame"), stamina=1.0)
    weak = bed.put("spent", dev=bed.other("cradle"))
    bed.free("bank", "lumen")
    bed.run(50)
    a0 = bed.hive["alarm"]
    r = bed.act("open")
    ctx.check(r.ok and power(bed) == 0.0 and bed.dev["st"]["pile"] == 0.0, "the switch thrown: no power, the pile spent (%s)" % r.code)
    ctx.near("the hive hears it", bed.hive["alarm"] - a0, 0.05, tol=0.011)
    s = [x.med["strain"] for x in w]
    bed.run(25)
    ctx.check(all(x.med["strain"] <= y for x, y in zip(w, s)), "all eight stop")
    pw, seen, care = bed.eco["power"], [], []
    for level in (0.61, 0.31, 0.16):                          # (a deck takes days to fall from the top: just over each step)
        bed.hive["lumen"] = ECO.care_reserve(bed.hive)
        pw["bank"] = [level] * 3
        for _ in range(27):
            bed.run(10, every=10)
            care.append(min(pw["care_f"]))
            if not seen or seen[-1] != bed.band(deck=1):
                seen.append(bed.band(deck=1))
    ctx.check(seen == ["full", "dim", "shed", "release"], "with the string dead the bank falls through every step (%s)" % " ".join(seen))
    ctx.check(weak.held and min(care) > 0.99, "care is held from the reserve all the way down (%.2f at the least)" % min(care))
    ctx.check(w[0].med["strain"] <= s[0], "and no band puts anyone back on the string")


def hands(ctx):
    bed, w = full(ctx)
    bed.act("open")
    bed.line("charge", 1.0)
    ctx.check("restart" in bed.open_chores(), "a stopped string opens the Wrights' restart")
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, "p"), "the player's hand cannot close the switch")
    c0 = ECO.level(bed.hive, "charge")
    ctx.check(bed.k.restart(bed.H, bed.hive, bed.dev, bed.unit("wright")) and power(bed) > 0, "a Wright's can")
    ctx.near("and it costs a spark of charge", c0 - ECO.level(bed.hive, "charge"), 0.2, tol=1e-6)
    bed.act("open")
    bed.free("charge")
    bed.eco["line"]["charge"] = 0.0
    u = bed.unit("wright")
    bed.run(5)
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, u), "with no charge it will not catch at once")
    ctx.check("restart" not in bed.open_chores(), "and no Wright is sent to a switch that cannot catch")
    bed.H.s.clock.t += 6.1 * 50.0
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    ctx.check("restart" in bed.open_chores(), "six hours on, the seeded pile calls one")
    ctx.check(bed.k.restart(bed.H, bed.hive, bed.dev, u), "but six hours' rest seeds the pile: a hive is never stuck")
    bed.free("brine")
    bed.eco["line"]["brine"] = 0.3
    ctx.check(bed.k.brine(bed.H, bed.hive, bed.dev, u) and abs(ECO.level(bed.hive, "brine") - 0.6) < 1e-6, "fresh brine: +0.3 on the line")
    ctx.check(not bed.k.brine(bed.H, bed.hive, bed.dev, u), "and none when there is enough")


def the_crack(ctx):
    """The pile's crack is told with the place it happens at (every browser's effects read `pos`), by a no and by the switch."""
    for what in ("no", "switch"):
        bed, w = full(ctx)
        bed.run(3)
        if what == "no":
            w[5].pin(open=1.0)
        else:
            bed.act("open")
        bed.run(3)
        m = [x for x in bed.fx("hollow_arc")]
        a = bed.dev["a"]
        ok = m and all(isinstance(x.get("pos"), list) and [int(v // 1) for v in x["pos"]] == [int(v) for v in a] for x in m)
        ctx.check(ok, "the crack at the pile (%s) names the anchor's cell (%s)" % (what, m[:1]))


# the real device in a small world (devices.js), its states set one after the other; what its lights give (DATA: the states)
LIGHTS_JS = """
class Ctx { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return this.getImageData(0, 0, w, h); } putImageData() {} }
class Canvas { constructor() { this.width = this.height = 1; } getContext() { return this.g || (this.g = new Proxy(new Ctx(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import(DATA.three);
const { DeviceVisuals, kindDef } = await import('./js/hollow/devices.js');
await import('./js/hollow/poses_all.js');
const { WORLD_H: H } = await import('./js/shapes.js'), Y = 40, X = 8, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y, chunks = new Map(), K = kindDef('galvanic');
const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
for (const [a, b] of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) chunks.set(a + ',' + b, { cx: a, cz: b, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} });
const reg = { blocks: ['air', 'hollow_deck', 'hdev_galvanic'].map((name, id) => ({ id, name, solid: id === 1, shape: 'carpet' })) };
const world = { chunks, listeners: [], chunk: (a, b) => chunks.get(a + ',' + b), get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: () => 0,
  getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false },
  link: { send() {} }, audio: null, on() { return () => {}; } };
const c = at(X, X), i = idx(X, Y, X);
const put = (o) => { c.tiles[String(i)] = Object.assign({ type: 'hdev', kind: 'galvanic', dev: 'h1:galvanic:1', f: 0, occ: new Array(8).fill(null), pw: 0.9, cfg: {} }, o, { v: ++put.v }); D.onChunk(c); };
put.v = 0; c.ids[i] = 2;
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
put({ st: DATA.run });
const dev = D.devAt(X, Y, X); cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();
const out = { shown: {} }, go = (n) => { for (let k = 0; k < n; k++) D.update(0.05, cam); };
let was = null, step = 0;
for (const [name, o] of DATA.states) {
  put(o);
  for (let k = 0; k < 160; k++) { go(1); const v = dev.vis, u = v.lights.userData.dv.uI, now = Array.from(v.lv, (x) => x * u); if (was) for (let j = 0; j < now.length; j++) step = Math.max(step, Math.abs(now[j] - was[j])); was = now; }
  const v = dev.vis, u = v.lights.userData.dv.uI, best = {}; v.plan.forEach((r, j) => { best[r[9]] = Math.max(best[r[9]] || 0, v.lv[j] * u); });
  out.shown[name] = { cord: best[0], shell: best[1], plate: best[2], column: best[3], pile: best[4], web: v.webDv.uInner, col: v.lights.userData.dv.uColor.getHexString(THREE.LinearSRGBColorSpace), arc: v.arcDv.uColor.getHexString(THREE.LinearSRGBColorSpace) };
}
out.step = step; out.errors = [...D._errs.keys()];
const row = (s) => Array.from({ length: 8 }, (_, k) => [s * (2 * k - 7), 0, 0, 0]);
out.ends = [1, -1].map((s) => { const L = K.layoutOf({ g: { sc: row(s) }, cos: 1, sin: 0 }, (q) => q); return [L.beacons.map((b) => b[0]), L.pick.map((b) => [b[0], b[3]])]; });
// (told: what her snapshot says of her; without it she is a stand-in, read off the tile)
const hx = (st, s, side, n, told) => { const o = {}, slots = []; if (told) slots[s] = { last: { hold: told } }; K.hx(D, { st: Object.assign({}, DATA.run) }, { side }, s, o, { dt: 0.05 }); const f = [];
  for (let k = 0; k < n; k++) { K.hx(D, { st, slots }, { side }, s, o, { dt: 0.05 }); f.push(o.off); } return { off: f[n - 1], first: f[0], nb: o.nb }; };
const held = Object.assign({}, DATA.run, { open: 1, cur: 0, cells: 251 });
out.open = hx(held, 2, 1, 60); out.other = hx(held, 3, 1, 60);
out.nb = [hx(DATA.run, 1, 1, 90).nb, hx(DATA.run, 3, 1, 90).nb, hx(DATA.run, 3, -1, 90).nb];
const two = Object.assign({}, DATA.run, { open: 1, cur: 0, cells: 0b11101011 });
out.both = [2, 4].map((s) => hx(two, s, 1, 60, { m: 'open', op: 1, to: 0 }).off); out.mate = hx(two, 3, 1, 60, { m: 'endure', op: 0, to: 0 }).off;
// (of equals, and against what the rounded tile would say: as she is told, either way the row runs)
out.told = [1, -1].map((side) => [1, -1].map((to) => hx(Object.assign({}, DATA.run, { q: DATA.tied }), 3, side, 90, { m: 'share', op: 0, to }).nb));
console.log(JSON.stringify(out));
"""


def its_lights(ctx):
    """What its lights say: nothing where nothing runs (nobody in circuit, the switch up, the machine broken), a break as far
    as the light gets, the two colours of its Looks; the pile's light at the pile's end only; her hands and her turn."""
    run = {"on": 1, "cur": 0.6, "cells": 255, "br": 0, "open": 0, "pile": 0.7, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9]}
    dead = {"cur": 0, "pile": 0, "q": [0] * 8}
    st = lambda **k: dict(run, **k)
    r = ctx.node(LIGHTS_JS, {"three": "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "web", "lib", "three.module.min.js"),
                             "run": run, "tied": [0.7] * 8, "states": [
        ["running", {"st": run}], ["broken", {"st": st(broken=1)}], ["again", {"st": run}], ["nobody", {"st": st(cells=0, br=255, **dead)}], ["back", {"st": run}],
        ["switch", {"st": st(on=0, open=1, cur=0, pile=0)}], ["fifth", {"st": st(open=1, cur=0, cells=239)}],
        ["red", {"st": run, "cfg": {"cable": "#ff4030", "arc": "#4060ff"}}], ["hue", {"st": run, "cfg": {"lk_hue": "#c08040"}}]]})
    if r is None:
        return ctx.check(True, "its lights: Node is not installed, not looked at")
    S = r["shown"]
    lit = lambda n: max(S[n][k] for k in ("cord", "shell", "plate", "column", "web"))
    ctx.check(lit("running") > 0.4 and lit("again") > 0.4 and not r["errors"], "running, its cord, shells and columns are lit (%.2f; mended %.2f)" % (lit("running"), lit("again")))
    ctx.check(max(S["broken"][k] for k in ("cord", "shell", "plate", "column", "pile")) <= 0.11, "broken straight after running, it is dark (%.2f)" % max(S["broken"][k] for k in ("cord", "pile")))
    ctx.check(lit("nobody") < 0.02 and S["nobody"]["pile"] < 0.02, "with nobody on it and every plate laid, it is dark: no light without a cell (%.3f)" % lit("nobody"))
    ctx.check(max(S["switch"][k] for k in ("cord", "column", "web")) < 0.02, "the switch up, no light on cord, column or web, the tail's end too (%.3f)" % S["switch"]["cord"])
    ctx.check(0.1 < S["fifth"]["cord"] < 0.4 and S["fifth"]["column"] < 0.02, "held open, the light stands dull as far as it gets (%.2f)" % S["fifth"]["cord"])
    ctx.check(S["red"]["col"] == "ff4030" and S["red"]["arc"] == "4060ff" and S["running"]["arc"] == "a0ffd0" and S["hue"]["col"] == "c08040" and S["running"]["col"] != "ff4030",
              "the Looks' cable and arc colours are what is seen, and an uncoloured cable takes the device's own glow (%s, %s; %s)" % (S["red"]["col"], S["red"]["arc"], S["hue"]["col"]))
    ctx.check(r["step"] <= 0.2, "through all of it no light moves more than 0.2 a frame (%.3f)" % r["step"])
    (b1, p1), (b2, p2) = r["ends"]
    ctx.check(b1 == [10, 0] and b2 == [-10, 0] and [p[0] > 9 for p in p1] == [False, True] and [p[1] < -9 for p in p2] == [False, True],
              "the pile's beacon and its outline stand at the end the pile stands at, for a row either way (%s, %s)" % (b1, b2))
    ctx.check(r["open"]["off"] > 0.99 and 0 < r["open"]["first"] < 0.3 and r["other"]["off"] == 0, "she who holds it open draws her hands back, and not at once; her neighbour does not")
    ctx.check([round(x) for x in r["nb"]] == [1, -1, 1], "sharing, she turns to the weaker of the two beside her, whichever way the row runs (%s)" % r["nb"])
    ctx.check(min(r["both"]) > 0.99 and r["mate"] == 0, "two who hold it open both have their hands off the plates (%s), she between them has not (%s)" % (r["both"], r["mate"]))
    ctx.check([[round(x) for x in p] for p in r["told"]] == [[1, -1], [-1, 1]], "of two equal neighbours she turns to the one the server names, in a row either way (%s)" % r["told"])


def never_in_her(ctx):
    """E3, B3: no kick, no twitch, no wet sleeve - in the model, the pose or the words."""
    kind, pose = ctx.js("kind"), ctx.js("pose")
    code = "\n".join(re.sub(r"//.*", "", t) for t in (kind, pose))
    bad = re.findall(r"fasc\w*|twitch\w*|jerk\w*|spasm\w*|convuls\w*", code, re.I)
    ctx.check(not bad, "neither the model nor the pose moves her by the current (%s)" % (bad or "nothing"))
    ctx.check("sealed" in kind and not re.search(r"\b(fluid|liquid|drip|droplet)\w*\s*\(", code), "the cushions are sealed: no fluid is drawn at her arms")
    ctx.check(PM.proj_galvanic({"warm": 38.0})["trough"] == 38.0, "the cushions' cap is 38 C")
