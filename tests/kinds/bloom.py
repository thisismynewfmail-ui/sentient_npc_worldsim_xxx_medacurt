"""The Root Bloom (WP-D4.5): what is the Bloom's alone (plan.md, WP-D4.5): marrow over 48 hours, one bloom a cycle and what it eats, the ache that
stops and bars and never worsens, release ending it, the draw stamp, the circuit's blood always hers again, growth starting because of a Bloom."""
import json

GH, DAY = 50.0, 1200.0


def ready(bed, hours=48.0, **kw):
    return {"t": bed.now - hours * GH, "n": kw.get("n", 0), "last": kw.get("last"), "bar": False}


def donor(bed, never=True, **over):
    """A woman whose tonic was 48 hours ago, in the bed; never: her ribs will not ache this cycle."""
    her = bed.put("rested", mob=ready(bed), **over)
    if never:
        bed.dev["proc"]["s"][0]["rib"] = 1e9
    return her


def _ribs(bed, her, t):
    if t == 0 or bed.dev["proc"]["s"][0]["mode"] != "collect":
        her.med["mob"] = ready(bed)
        bed.dev["proc"]["s"][0].update(mode="collect", drawing=True, ret=False, lines=True, h=0.0)
    bed.dev["proc"]["s"][0]["rib"] = bed.dev["proc"]["s"][0]["h"] + 0.001


def _flask(bed, her, t):
    if t == 0:
        her.med["mob"] = ready(bed)
        bed.dev["proc"]["s"][0].update(mode="collect", drawing=True, lines=True, h=0.0, rib=1e9)
        bed.dev["proc"]["fl"][0] = 0.999


def _cut(bed, her, t):
    if t == 0:
        bed.dev["proc"]["fl"][0] = 1.0
        bed.dev["tray"] = {}
        bed.dev["proc"]["ripe"] = 1
        bed.k.cut(bed.H, bed.hive, bed.dev, by="hive")


def _ripe(bed, her, t):
    """One flask ripe, one half grown."""
    if t == 0:
        bed.dev["proc"]["fl"] = [1.0, 0.5, 0.0, 0.0, 0.0]
        bed.dev["proc"]["ripe"] = 1
        bed.dev["st"]["fl"] = [1.0, 0.5, 0.0, 0.0, 0.0]


def _paid(bed, her, t):
    """A growth the hive has paid for and nobody has started."""
    from sentient.hollow import growth as G
    if t == 0:
        G._g(bed.hive)["queue"].append({"slot": "grow:loom:0", "kind": "loom", "t": bed.now, "paid": True, "paid_t": bed.now, "t0": None,
                                        "gr": 0.0, "gr_t": None, "by": None, "design": False, "flaw": None})


REACH = {"ribs": _ribs, "flask": _flask, "hollow_flask": _cut, "verb:ret": _flask, "verb:withdraw": _flask, "verb:flask": _ripe, "verb:wither": _ripe,
         "verb:chill": _ripe, "chore:cut": _ripe, "chore:grow": _paid}


def checks(ctx):
    from sentient.hollow import dev_bloom as B, kindspec as KS, economy as ECO, growth as G
    # -- the tonic
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    ctx.check(bed.dev["proc"]["want"], "a rested woman in the bed: a tonic waits for a Wright")
    ctx.check(not bed.k.tonic(bed.H, bed.hive, bed.dev, by=bed.H.s.player.id), "the player's hand gives no tonic")
    ctx.check("tonic" in bed.open_chores() and bed.do("tonic") and "tonic" not in bed.open_chores(), "a Wright gives it, and the chore closes")
    t0 = her.med["mob"]["t"]
    ctx.near("the tonic stamps the daily draw (med.draw_t)", her.med["draw_t"], t0, tol=0.11)
    gate = lambda h: KS.test([["med.marrow", ">=", 0.8]], KS.context(med=her.med, now=t0 + h * GH))
    for h, want in ((0, 0.0), (12, 0.25), (24, 0.5), (48, 1.0), (60, 1.0)):
        ctx.near("marrow %d h after the tonic" % h, B.marrow(her.med, t0 + h * GH), want, tol=1e-3)
    ctx.check(not gate(38.0) and gate(38.5), "she may be collected from at 0.8 (38.4 h), not before")
    ctx.near("a tonic visit is short: her session ends after 0.2 h", her.ah["end_t"] - her.ah["t"], 10.0, tol=0.6)

    # -- a whole collection
    bed = ctx.bed(mind=False)
    her = donor(bed)
    ctx.near("a collection is 4 h", her.ah["end_t"] - her.ah["t"], 200.0, tol=0.6)
    p0, hb0, top, i0 = her.med.get("plasma", 0.0), her.med.get("hb", 0.0), 0.0, bed.used("ichor")
    for _ in range(20):
        bed.run(10)
        top = max(top, her.body.blood_loss)
    bed.run(10)
    ctx.near("one bloom set in glass a cycle", sum(bed.dev["proc"]["fl"]), 1.0, rel=0.05)
    ctx.near("ichor a cycle, ml", bed.used("ichor") - i0, 60.0, rel=0.08)
    ctx.check(0.04 < top <= 0.081, "her blood in the circuit never past 8%% (%.3f)" % top)
    ctx.check(her.med["mob"]["t"] is None and her.med["mob"]["n"] == 1, "the cycle closes and is counted")
    ctx.check(not B.eligible(her.med, bed.now + 19.9 * DAY) and B.eligible(her.med, bed.now + 20.1 * DAY), "not again within 20 days")
    ctx.check(not B.eligible({"mob": {"t": None, "n": 3, "last": -1e9, "bar": False}}, bed.now), "three cycles in all")
    bed.run(20)
    ctx.check(bed.dev["proc"]["s"][0]["ml"] == 0 and her.body.blood_loss < 0.02, "the circuit is hers again (%.3f)" % her.body.blood_loss)

    # -- the ache under the ribs: once, stops, bars, never rises; ends on release (D9)
    bed = ctx.bed(mind=False)
    her = donor(bed)
    back0 = bed.dev["proc"]["s"][0]["base"]
    bed.dev["proc"]["s"][0]["rib"] = 0.5
    worst, after = 0.0, []
    for i in range(12):
        bed.run(5)
        a = her.body.parts["back"]["pain"]
        worst = max(worst, a)
        if her.med["mob"].get("bar"):
            after.append(a)
    ctx.check(bed.words().count("ribs") == 1 if isinstance(bed.words(), list) else "ribs" in bed.words(), "the rib ache comes once")
    ctx.check(her.med["mob"]["bar"] and bed.dev["proc"]["s"][0]["h"] <= 0.51, "it stops the draw and bars her")
    ctx.check(worst <= 0.351 and after == sorted(after, reverse=True), "her pain never rises after it (at most %.2f)" % worst)
    ctx.check(B.visit(her.med, bed.now + 99 * DAY) == "wait", "a barred woman is never asked again")
    bed = ctx.bed(mind=False)
    her = donor(bed)
    bed.run(60)
    had = her.body.parts["back"]["pain"]
    ml = bed.dev["proc"]["s"][0]["ml"]
    bed.let_out(her, "freed")
    ctx.check(had > 0.19 and her.body.parts["back"]["pain"] <= back0 + 0.02, "released in mid-cycle, her back stops aching (%.2f before)" % had)
    ctx.check(ml > 100 and her.body.blood_loss < 0.02 and her.med["mob"]["t"] is None, "with her blood back in her and nothing left mobilising")

    # -- the player's own way out, step by step on the panel, in the middle of a draw
    bed = ctx.bed(mind=False)
    her = donor(bed)
    bed.run(60)
    ml = bed.dev["proc"]["s"][0]["ml"]
    ctx.check(ml > 100 and bed.release(her) and not her.held and her.body.blood_loss < 0.02 and her.body.parts["back"]["pain"] <= back0 + 0.02,
              "return, withdraw, free: she is out with her %.0f ml back in her and no ache" % ml)
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.dev["proc"]["s"][0]["ret"] = True
    ctx.check(not bed.do("tonic") and not her.med.get("mob", {}).get("t"), "once someone is letting her out, no tonic is given")

    # -- her arms and the clamp slow it
    a, b = ctx.beds(2, mind=False)
    ha, hb = donor(a), donor(b)
    ha.pin(tense=0.0), hb.pin(tense=1.0)
    a.run(100), b.run(100)
    ctx.near("tense arms: x (1 - 0.3 tense)", sum(b.dev["proc"]["fl"]) / max(1e-9, sum(a.dev["proc"]["fl"])), 0.7, rel=0.05)

    # -- half a flask waits for the next; chill and wither
    bed = ctx.bed(mind=False)
    donor(bed)
    bed.dev["proc"]["fl"] = [1.0, 0.5, 0.0, 0.0, 0.0]
    bed.run(50)
    ctx.near("a half-grown flask is topped up first", bed.dev["proc"]["fl"][1], 0.75, tol=0.03)
    bed.k.do_wither(bed.H, bed.hive, bed.dev, None, None, "p", None)
    ctx.check(bed.dev["st"]["wth"] == 0 and bed.dev["proc"]["fl"][0] == 0.5, "withered: half the fullest flask gone, and the tile shows which")

    # -- the player's hands, through the real panel: the clamp, the cancel, the chill
    a, b = ctx.beds(2, mind=False)
    donor(a), donor(b)
    got = b.act("dial", None, ["clamp", 0.5])
    a.run(100), b.run(100)
    ctx.check(got.ok, "the clamp turns (%s)" % got.code)
    ctx.near("the clamp at half: half the flask", sum(b.dev["proc"]["fl"]) / max(1e-9, sum(a.dev["proc"]["fl"])), 0.5, rel=0.05)
    fl, got = sum(a.dev["proc"]["fl"]), a.act("cancel", 0)
    a.run(30)
    ctx.check(got.ok and abs(sum(a.dev["proc"]["fl"]) - fl) < 0.02 and a.dev["proc"]["s"][0]["ml"] == 0,
              "cancelled: nothing more grows and her blood is home (%s)" % got.code)
    b.dev["proc"]["fl"] = [1.0, 0.5, 0.0, 0.0, 0.0]
    got = b.act("chill")
    b.run(20)
    ctx.check(got.ok and sum(b.dev["proc"]["fl"]) == 0 and b.dev["st"]["chill"] == 1 and b.dev["proc"]["s"][0]["ml"] == 0,
              "chilled: every flask dies, nothing grows and her blood comes home (%s)" % got.code)
    ctx.check("restart" in b.open_chores() and b.do("restart") and b.dev["st"]["chill"] == 0, "until a Wright starts it again")

    # -- growth starts because a Bloom is live
    bed = ctx.bed(mind=False)
    cap = ECO.cap_of(bed.hive, "bloom") if hasattr(ECO, "cap_of") else None
    if cap is not None:
        ctx.check(cap >= G.GROW_COST["bloom"], "with a Bloom the hive can hold a growth's %d bloom (cap %.0f)" % (G.GROW_COST["bloom"], cap))
    bed.dev["proc"]["fl"] = [1.0, 1.0, 1.0, 0.0, 0.0]
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    cuts = sum(bool("cut" in bed.open_chores() and bed.do("cut")) for _ in range(5))
    ctx.check(cuts == 3 and bed.dev["tray"]["bloom"] == 3, "three ripe flasks, three of a Wright's cuts, three in the tray, and no fourth")
    json.dumps(bed.dev["proc"])
    return ctx.results
