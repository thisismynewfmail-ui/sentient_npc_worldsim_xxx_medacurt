"""Galvanic String (WP-D1.3): what is the String's alone (economy_minds.md 2.5.1, controls.md 4.3.1).

The power of the string is its weakest cell's, for all of them; the taper over 0.5 and the shunt at 0.7; solidarity; the
one who refuses; the pile, and what the battery gains from surplus; a string opened by the player, the band it costs and
the care that is held through it; the quiet way out against the loud one; and that nothing in the model or the pose shows
a current in her or a drop on her sleeves."""
import re

from sentient.hollow import dev_galvanic as G
from sentient.hollow import economy as ECO
from sentient.hollow import panel_math as PM

REACH = {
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
    the_cushions(ctx)
    pile_and_battery(ctx)
    two_ways_out(ctx)
    opened(ctx)
    hands(ctx)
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
    far, _ = full(ctx, out=True)
    near, _ = full(ctx)
    ctx.near("out of the world the hive loses 3 % to it", power(far) / power(near), 0.97, rel=0.001)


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
    bed.H.s.clock.t += 6.1 * 50.0
    ctx.check(bed.k.restart(bed.H, bed.hive, bed.dev, u), "but six hours' rest seeds the pile: a hive is never stuck")
    bed.free("brine")
    bed.eco["line"]["brine"] = 0.3
    ctx.check(bed.k.brine(bed.H, bed.hive, bed.dev, u) and abs(ECO.level(bed.hive, "brine") - 0.6) < 1e-6, "fresh brine: +0.3 on the line")
    ctx.check(not bed.k.brine(bed.H, bed.hive, bed.dev, u), "and none when there is enough")


def never_in_her(ctx):
    """E3, B3: no kick, no twitch, no wet sleeve - in the model, the pose or the words."""
    kind, pose = ctx.js("kind"), ctx.js("pose")
    code = "\n".join(re.sub(r"//.*", "", t) for t in (kind, pose))
    bad = re.findall(r"fasc\w*|twitch\w*|jerk\w*|spasm\w*|convuls\w*", code, re.I)
    ctx.check(not bad, "neither the model nor the pose moves her by the current (%s)" % (bad or "nothing"))
    ctx.check("sealed" in kind and not re.search(r"\b(fluid|liquid|drip|droplet)\w*\s*\(", code), "the cushions are sealed: no fluid is drawn at her arms")
    ctx.check(PM.proj_galvanic({"warm": 38.0})["trough"] == 38.0, "the cushions' cap is 38 C")
