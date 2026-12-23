"""The Mending Arbour's own checks (tests/kinds/__init__.py; the universal ones are test_hollow_kind.py's)."""
from sentient.hollow import dev_arbour as A
from sentient.hollow import economy as ECO



def _pains(bed, her, t):
    """Both limbs broken and the pain of it, as a fall leaves them."""
    if t < 1.0:
        hurt(her, "l_shin", "r_forearm", bleed=0.2)
    her.n.body.pain = max(her.n.body.pain, 0.8)


def _breaks(bed, her, t):
    if t < 1.0:
        hurt(her, "l_shin", bleed=0.2)
        bed.stock_for("resin")
    elif rec(bed)["ph"] == "knit" and not rec(bed)["cast"]:
        bed.do("resin")


def _nearly(bed, her, t):
    """A break that came to the board nearly whole, in resin."""
    if t < 1.0:
        hurt(her, "l_shin")
        her.med["inj"] = {"l_shin": 0.78}
    _breaks(bed, her, 1.0)


def _healer(spell):
    """Another captive at her side who has been at it for a while: what she does comes round by the game hour."""
    def fn(bed, her, t):
        _breaks(bed, her, t)
        if t < 1.0:
            other = bed.put("calm", slot=1)
            other.ah["spell"] = spell
            other.ah["spk"] = int(spell - 0.5)
    return fn


def _ache(bed, her, t):
    _pains(bed, her, t)
    bed.eco["stock"]["medicine"] = max(bed.eco["stock"].get("medicine", 0.0), 3.0)


REACH = {"pain": _pains, "set": _breaks, "dress": _breaks, "cast": _breaks, "knit": _nearly, "tended": _healer(1.4),
         "taken_note": _healer(2.4), "verb:guide": _breaks, "verb:draught": _ache}


def hurt(her, *parts, bleed=0.0):
    for q in parts:
        p = her.n.body.parts[q]
        p["frac"], p["hp"] = True, p["max"] * 0.5
        p["bleed"] = max(p["bleed"], bleed)
    return her


def patient(bed, *parts, **kw):
    her = bed.woman("rested")
    hurt(her, *parts, **kw)
    return bed.put(her, slot=0)


def plain(bed):
    """Every multiplier at one, and no stolen medicine in the vaults (a break mends 1.3 times as fast with one)."""
    bed.nominal()
    bed.stock("medicine", 0.0)


def rec(bed):
    return bed.dev["proc"]["s"][0]


def to_knit(bed, cast=True):
    """Run until the break is set; the Wright's resin poured and hard."""
    bed.run(40, until=lambda *a: rec(bed)["ph"] == "knit")
    if cast:
        bed.stock_for("resin")
        ok = bed.do("resin")
        bed.run(60)
        return ok


def checks(ctx):
    GH = ctx.GH
    # 0. a break her record carries is mended by a far hive that has never seen her body
    b = ctx.bed()
    plain(b)
    her = b.woman("rested")
    hurt(her, "l_forearm")
    her.med["inj"] = {"l_forearm": 0.5}
    b.put(her, slot=0)
    b.leave(her)
    dict.update(rec(b), inj=None, ph="idle")
    b.far(2 * GH, 4)
    ctx.check(her.med.get("inj", {}).get("l_forearm", 0.0) > 0.55, "out of the world her record's break knits on: %s" % her.med.get("inj"))
    # 1. the knitting: 0.133 a game hour in resin, half of it bare, done at 0.8 - the numbers of design 3.2
    b = ctx.bed()
    plain(b)
    her = patient(b, "l_shin")
    ctx.check(to_knit(b) is True, "the Wright's resin is poured on a set break")
    want = A.KNIT_H * b.rate()
    k0 = rec(b)["inj"]["l_shin"][4]
    b.run(2 * GH)
    ctx.near("knit in 2 game hours in resin", rec(b)["inj"]["l_shin"][4] - k0, 2 * want, rel=0.02)
    ctx.check(her.n.body.parts["l_shin"]["frac"], "under 0.8 the bone is not whole yet")
    b.run(6 * GH, step=2.0)
    ctx.check(not her.n.body.parts["l_shin"]["frac"], "at 0.8 the break is over")
    ctx.check(her.ah.get("mended") == 1, "mended, she is marked to move on")
    b2 = ctx.bed()
    plain(b2)
    patient(b2, "r_forearm")
    to_knit(b2, cast=False)
    k0 = rec(b2)["inj"]["r_forearm"][4]
    b2.run(2 * GH)
    ctx.near("knit in 2 game hours without resin", rec(b2)["inj"]["r_forearm"][4] - k0, want, rel=0.02)
    ctx.check("resin" in b2.open_chores(), "a break in the bare ribs calls for the Wright")
    ctx.check(b2.k.cast(b2.H, b2.hive, b2.dev, b2.H.s.player.id) is False, "the player cannot pour the resin")

    # 2. a wound is dressed once: 80 % less bleeding, one dressing from the tray
    b = ctx.bed()
    plain(b)
    b.tray("clotsilk", 3.0)
    her = b.woman("rested")
    p = her.n.body.parts["l_thigh"]
    p["bleed"], p["infect"] = 0.6, 0.2
    b.put(her, slot=0)
    b.run(12, until=lambda *a: p["dressed"])
    ctx.check(p["dressed"] and p["bleed"] <= 0.2 * 0.6 + 1e-6, "dressed: the bleeding at most a fifth (%.3f)" % p["bleed"])
    ctx.near("one dressing from the tray", b.tray("clotsilk"), 2.0, tol=1e-6)
    i0 = p["infect"]
    b.run(GH)
    ctx.check(p["infect"] <= i0 - 0.9 * A.INFECT_H, "infection falls by 0.08 a game hour")
    ctx.near("no second dressing", b.tray("clotsilk"), 2.0, tol=1e-6)

    # 3. the set: a spike the guidance halves, sedation never above 0.3, and never a wound
    pains = []
    for q in (0.0, 1.0):
        b = ctx.bed()
        plain(b)
        her = patient(b, "l_forearm")
        b.run(15)
        if q:
            ctx.check(b.k.do_guide(b.H, b.hive, b.dev, 0, q, "p", None) is None, "the set can be guided while it is made")
        hp = {k: v["hp"] for k, v in her.n.body.parts.items()}
        b.run(30, until=lambda *a: rec(b)["ph"] == "knit")
        pains.append(her.n.body.parts["l_forearm"]["pain"])
        ctx.check(all(v["hp"] >= hp[k] - 1e-6 for k, v in her.n.body.parts.items()), "the set wounds nothing")
        b.run(2 * GH)
        ctx.check(her.n.body.sedation <= 0.3, "sedation never above 0.3 (%.2f)" % her.n.body.sedation)
    ctx.check(pains[1] <= pains[0] - 0.1, "guided well it hurts less (%.2f against %.2f)" % (pains[1], pains[0]))

    # 4. a healer who hides her craft: the hive learns less, the patient mends as fast
    got = []
    for hide in (0.0, 1.0):
        b = ctx.bed()
        plain(b)
        patient(b, "l_shin")
        h = b.woman("rested")
        h.n.skills["medicine"] = 0.8
        b.put(h, slot=1)
        h.pin(hide=hide)
        to_knit(b)
        m0, k0 = ECO.study(b.hive, "medicine"), rec(b)["inj"]["l_shin"][4]
        b.run(GH)
        got.append((ECO.study(b.hive, "medicine") - m0, rec(b)["inj"]["l_shin"][4] - k0))
    ctx.near("hidden craft: the medicine learned", got[1][0], got[0][0] * (1.0 - A.HIDE_K), rel=0.03)
    # (what the hive learned in that hour quickens every mend a little: study.medicine, at most a hundredth here)
    ctx.near("hidden craft: the knitting", got[1][1], got[0][1], rel=0.02)
    ctx.near("an open healer teaches 0.02 a game hour", got[0][0], A.LEARN_H * b.rate(), rel=0.03)

    # 5. half a mend goes with her, and goes on
    b = ctx.bed()
    plain(b)
    her = patient(b, "r_shin")
    to_knit(b)
    b.run(GH)
    k0 = rec(b)["inj"]["r_shin"][4]
    b.release(her)
    ctx.near("the splint goes with her", her.med["inj"]["r_shin"], k0, tol=0.02)
    b.put(her, slot=0)
    b.run(3)
    ctx.check(rec(b)["ph"] == "knit" and rec(b)["inj"]["r_shin"][4] >= k0 - 0.02, "back on the board it goes on from there, not set again")

    # 6. out of the world: one long step as many short ones, and her body has it when she is back
    ends = []
    for steps in (1, 120):
        b = ctx.bed()
        plain(b)
        her = patient(b, "l_shin", "r_forearm")
        b.run(2)
        b.leave(her)
        b.far(12 * GH, steps)
        ends.append((rec(b)["inj"]["l_shin"][4], b.dev["st"]["knit"]))
        b.come(her)
        b.run(2)
        ctx.check(her.med.get("inj", {}).get("l_shin", 0.0) >= ends[-1][0] - 1e-3, "back in the world the mend is hers")
    ctx.near("one step as 120", ends[0][0], ends[1][0], tol=0.01)

    # 7. loot from the trays, and none from an empty one
    b = ctx.bed()
    plain(b)
    b.tray("clotsilk", 1.0)
    b.tray("medicine", 1.0)
    for verb, res in (("splint", "medicine"), ("silk", "clotsilk")):
        ctx.check(bool(b.act(verb)), "%s is taken from the tray" % verb)
        ctx.near("%s: the tray is one less" % verb, b.tray(res), 0.0, tol=1e-6)
        ctx.check(not b.act(verb), "%s: nothing from an empty tray" % verb)

    # 8. two women, two parts to play: the healer's modes are the stool's, the patient's the board's; her pain shows
    seen = {0: set(), 1: set()}
    for k in range(4):
        b = ctx.bed()
        plain(b)
        her = patient(b, "l_shin", "r_forearm", bleed=0.1)
        other = b.put("angry" if k % 2 else "calm", slot=1)
        if k >= 2:
            her.pin(pain=0.8)
        b.run(60, every=10, until=lambda *a: [seen[w.slot].add(w.mode) for w in (her, other) if w.mode] and False)
    ctx.check(seen[1] & {"tend", "hide", "chat"} and not seen[1] & {"pain", "calm", "plead"}, "the healer tends, hides or talks: %s" % sorted(seen[1]))
    ctx.check("pain" in seen[0] and not seen[0] & {"tend", "hide", "chat"}, "the patient in pain shows it: %s" % sorted(seen[0]))
