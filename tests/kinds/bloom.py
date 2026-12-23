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


def _draw(bed, her, **kw):
    """Whatever she came for, she is in the middle of a collection now."""
    her.med["mob"] = ready(bed)
    bed.dev["proc"]["s"][0].update(dict(mode="collect", end=None, drawing=True, ret=False, lines=True, h=0.0, set=0.0, cap=5.0, rib=1e9), **kw)


def _donor(bed, her, t):
    """The runner's rested woman is the one a Bloom collects from: her tonic was 48 hours ago (REACH "woman": before she is put in)."""
    her.med["mob"] = ready(bed)


def _making(bed):
    """Bloom that is set in glass and not yet cut down: a flask takes a whole cycle (REACH "making": U-E counts it with the goods)."""
    return {"bloom": sum(bed.dev["proc"].get("fl") or ())}


def _new(bed, her, t):
    """A woman who has had no tonic yet, lying down now."""
    if t == 0:
        her.med["mob"] = {"t": None, "n": 0, "last": None, "bar": False}
        bed.k.on_enter(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, bed.now)


def _ribs(bed, her, t):
    if t == 0 or bed.dev["proc"]["s"][0]["mode"] != "collect":
        _draw(bed, her)
    bed.dev["proc"]["s"][0]["rib"] = bed.dev["proc"]["s"][0]["h"] + 0.001


def _flask(bed, her, t):
    if t == 0:
        _draw(bed, her)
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


REACH = {"woman": _donor, "making": _making, "tonic": _new, "chore:tonic": _new, "ribs": _ribs, "flask": _flask, "hollow_flask": _cut, "verb:ret": _flask, "verb:withdraw": _flask, "verb:flask": _ripe, "verb:wither": _ripe,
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
    got = [bed.act("wither", None, a).ok for a in (2, 5, -1, True, "1", 1)]
    ctx.check(got == [False] * 5 + [True] and bed.dev["st"]["wth"] == 1 and bed.dev["proc"]["fl"][0] == 1.0 and abs(bed.dev["proc"]["fl"][1] - 0.25) < 0.03,
              "withered: the flask that was chosen and no other, and the tile shows which (%s)" % got)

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

    stops(ctx, B)
    share(ctx, B)
    keeps(ctx, B, ECO)
    grows(ctx, ECO, G)
    says(ctx, B)

    # -- three ripe flasks, three cuts
    bed = ctx.bed(mind=False)
    bed.dev["proc"]["fl"] = [1.0, 1.0, 1.0, 0.0, 0.0]
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    cuts = sum(bool("cut" in bed.open_chores() and bed.do("cut")) for _ in range(5))
    ctx.check(cuts == 3 and bed.dev["tray"]["bloom"] == 3 and bed.dev["st"]["tray"] == 3, "three ripe flasks, three of a Wright's cuts, three in the tray, and no fourth")
    seen = []
    for left in (2.0, 0.6, 0.0):
        bed.dev["tray"]["bloom"] = left
        bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
        seen.append(bed.dev["st"]["tray"])
    ctx.check(seen == [2, 0, 0], "the tile shows how many whole ones stand in the tray (%s)" % seen)
    json.dumps(bed.dev["proc"])
    return ctx.results


def rec(bed):
    return bed.dev["proc"]["s"][0]


def stops(ctx, B):
    """The row's stops, enforced while she lies in it; every ml of the circuit back in her."""
    for what, kw in (("temperature 37.5", {"temp": 37.6}), ("a fifth of her blood gone", {"blood_loss": 0.21})):
        bed = ctx.bed(mind=False)
        her = donor(bed)
        bed.run(20)
        h, p0 = rec(bed)["h"], her.med["plasma"]
        for _ in range(20):
            her.set(**kw)
            bed.run(1)
        ctx.check(rec(bed)["h"] <= h + 0.021 and her.med["plasma"] <= p0 + 6e-4 and rec(bed)["ml"] == 0 and rec(bed)["mode"] == "over" and
                  bed.k.eco_units(bed.hive, bed.dev, "ichor", [{"failing": False}]) == 0.0,
                  "%s: the draw stops, the circuit is home, her visit is over (h %.2f, %s)" % (what, rec(bed)["h"], rec(bed)["end"]))
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        her.set(**kw)
        ctx.check(not bed.do("tonic") and not her.med.get("mob", {}).get("t"), "%s: no tonic is given" % what)
    # (her own body makes blood back all the while: she starts far below full, or what comes home would find no room in her)
    for what, setup in (("the rib ache falls in the clock's last seconds", lambda s, b: s.update(rib=s["h"] + 0.02)),
                        ("the glass is frosted in the clock's last seconds", lambda s, b: b.dev["st"].update(on=False))):
        bed = ctx.bed(mind=False)
        her = donor(bed)
        bed.run(150)
        her.set(blood_loss=0.15)
        setup(rec(bed), bed)
        a, now = her.body.blood + rec(bed)["ml"], bed.now
        bed.k.session_done(bed.H, bed.hive, bed.dev, 0, her.nid, her.n, her.sm, now)
        off = her.body.blood + rec(bed)["ml"] - a
        ctx.check(abs(off) < 0.1, "%s: her body and the circuit hold what they held (off by %.1f of %.0f ml)" % (what, off, a))
    bed = ctx.bed(mind=False)
    her = donor(bed)
    bed.run(150)
    bed.leave(her)
    bed.far(10, 1)
    her.med.update(bl=0.15, bl_t=bed.now)
    rec(bed)["rib"] = rec(bed)["h"] + 0.02
    ml = rec(bed)["ml"]
    bed.k.session_done(bed.H, bed.hive, bed.dev, 0, her.nid, None, her.sm, bed.now)
    ctx.near("the same out of the world: the circuit back on her blood clock", 0.15 - her.med["bl"], ml / her.med["bmax"], tol=1e-3)


def share(ctx, B):
    """No act of a player's makes the bed take more out of her than it would have: room made in the glass later is not hers to fill."""
    acts = (None, ("wither", 4), ("wither", 0), ("flask", 0), ("chill", None), ("flask+wither", None))
    for fl in ([1.0, 1.0, 1.0, 1.0, 0.75], [1.0, 1.0, 1.0, 1.0, 0.5], [1.0, 1.0, 1.0, 0.8, 0.6]):
        base = None
        for what in acts:
            bed = ctx.bed(mind=False)
            her = donor(bed)
            # (she lies down under this glass)
            bed.dev["proc"]["fl"] = list(fl)
            bed.k.on_enter(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, bed.now)
            rec(bed)["rib"] = 1e9
            bed.run(10)
            look = lambda: bed.k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)["plasma_ml"]
            was, ok = look(), True
            if what and what[0] == "flask+wither":
                ok = bed.act("flask", None, 0).ok and bed.act("flask", None, 1).ok and bed.act("wither", None, 2).ok
            elif what:
                ok = bed.act(what[0], None, what[1]).ok
            now = look()
            for i in range(24):
                bed.run(10)
                if "restart" in bed.open_chores():
                    bed.do("restart")
            took = her.med["plasma"], her.med["hb"]
            if what is None:
                base, need = took, 0.1 * (5.0 - sum(fl))
                ctx.near("%s: she gives what fills the glass there is, no more" % fl, took[0], need, tol=1.5e-3)
                bmax = her.body.blood_max
                ctx.near("and the panel's exposure said so", was, need * 0.55 * bmax / 1.7 * (1 - 0.2 / (4 * (5.0 - sum(fl)))), rel=0.06)
            else:
                ctx.check(ok and took[0] <= base[0] + 5e-4 and took[1] <= base[1] + 1e-4 and now <= was + 1e-6,
                          "%s, then %s: she gives no more for it (plasma %.4f, untouched %.4f)" % (fl, what[0], took[0], base[0]))


def keeps(ctx, B, ECO):
    """It takes nothing it cannot use, says what it did, and its sabotage spoils the flask alone."""
    bed = ctx.bed(mind=False)
    her = donor(bed)
    bed.stock("ichor", 0.0)
    bed.run(150)
    ctx.check(her.med.get("plasma", 0.0) < 0.002 and rec(bed)["ml"] == 0 and "ichor" in vals(bed, her)["phase"],
              "no ichor: she is not drawn from, and the panel says why (plasma %.4f, '%s')" % (her.med.get("plasma", 0.0), vals(bed, her)["phase"]))
    bed.stock("ichor", 200.0)
    bed.run(20)
    ctx.check(rec(bed)["ml"] > 100 and vals(bed, her)["collecting"], "the ichor is there again: so is the draw")
    bed = ctx.bed(mind=False)
    her = donor(bed)
    bed.stock("ichor", 0.0)
    bed.run(150)
    bed.k.session_done(bed.H, bed.hive, bed.dev, 0, her.nid, her.n, her.sm, bed.now)
    ctx.check(her.med["mob"]["t"] is not None and her.med["mob"]["n"] == 0, "a visit without ichor costs her none of her three cycles")

    bed = ctx.bed(mind=False)
    her = donor(bed)
    bed.dev["proc"]["fl"] = [1.0, 1.0, 1.0, 1.0, 0.75]
    i0 = bed.used("ichor")
    bed.run(52)
    p0 = her.med["plasma"]
    ctx.check(all(v >= B.RIPE for v in bed.dev["proc"]["fl"]) and rec(bed)["mode"] == "over", "the last flask ripe, her part is over (%s)" % vals(bed, her)["phase"])
    got = bed.act("flask", None, 0)
    bed.run(30)
    ctx.check(got.ok and her.med["plasma"] == p0 and rec(bed)["ml"] == 0 and bed.used("ichor") - i0 < 17,
              "and a flask taken by the player does not start it on her again (%s)" % got.code)

    bed = ctx.bed(mind=False)
    her = donor(bed)
    her.pin(tense=1.0)
    bed.run(100)
    bed.act("dial", None, ["clamp", 0.3])
    ctx.near("'set in glass this time' is what was set, whatever the clamp says now", vals(bed, her)["yield"], sum(bed.dev["proc"]["fl"]), tol=2e-3)

    bed = ctx.bed(mind=False)
    donor(bed)
    bed.free("bloom")
    bed.eco["stock"]["bloom"] = 4.0
    bed.dev["proc"]["fl"] = [1.0, 0.0, 0.0, 0.0, 0.0]
    got = bed.act("wither", None, 0)
    ctx.check(got.ok and bed.dev["proc"]["fl"][0] == 0.5 and ECO.stock_of(bed.hive, "bloom") == 4.0, "withered: half a flask, and nothing from the hive's bank")
    bed.k.set_cells(bed.H, bed.hive, bed.dev, bed.dev["proc"], 0.2)
    grey = bed.dev["st"]["wth"]
    bed.k.set_cells(bed.H, bed.hive, bed.dev, bed.dev["proc"], 0.11)
    ctx.check(grey == 0 and bed.dev["st"]["wth"] == -1, "it stays grey until it has grown well past what was left")
    bed.act("wither", None, 0)
    bed.act("chill")
    ctx.check(bed.dev["st"]["wth"] == -1 and bed.dev["st"]["fl"] == [0.0] * 5, "frosted, no flask is called withered any more")

    # a save of another version: keys missing, junk in them
    bed = ctx.bed(mind=False)
    her = donor(bed)
    bed.run(20)
    ml = rec(bed)["ml"]
    for k in ("ret", "pend", "ease_t", "set", "end"):
        rec(bed).pop(k)
    rec(bed)["base"] = None
    bed.dev["proc"]["fl"] = [0.5, None, "x", float("nan")]
    bed.dev["proc"]["pend"] = None
    bed.run(20)
    ctx.check(rec(bed)["h"] > 0.7 and rec(bed)["ml"] >= ml and bed.dev["proc"]["fl"][0] > 0.5 and len(bed.dev["proc"]["fl"]) == 5,
              "a record with keys missing and junk in it heals, and the draw goes on")


def grows(ctx, ECO, G):
    """A growth is planned, paid and started because the hive has a Bloom (plan 5.7; the coordinator's note)."""
    import hollowstand as HS
    for there in (False, True):
        bed = ctx.bed(mind=False)
        H, hive = bed.H, bed.hive
        plan = HS.load_plan()
        H.plans = {hive["id"]: plan}
        for kind in ("loom", "frame", "cocoon"):
            bed.device(kind)
        if not there:
            hive["devices"].pop(bed.dev["id"])
            ECO.invalidate(hive)
        for res in ("bloom", "plates", "silk", "gems"):
            bed.free(res)
        cap = ECO.cap_of(hive, "bloom")
        g = G._g(hive)
        g["need"] = {"gems": 0.9, "lumen": 0.8, "plates": 0.7, "silk": 0.7, "geodes": 0.2}
        hive["eco"]["stock"].update(bloom=min(cap, 3.0), plates=30.0, silk=10.0, gems=5.0)
        e = G.plan(H, hive, H.now())
        if not there:
            ctx.check(cap < G.GROW_COST["bloom"] and e is None and not g["queue"], "without a Bloom the hive holds %.0f bloom and plans no growth" % cap)
            continue
        ctx.check(cap >= G.GROW_COST["bloom"] and e is not None, "with one it holds %.0f and plans one (%s)" % (cap, (g.get("plan") or {}).get("text")))
        G.step(H, hive, 1.0, H.now())
        ctx.check(bool(e and e.get("paid")) and ECO.stock_of(hive, "bloom") == min(cap, 3.0) - 3.0, "pays three bloom for it")
        bed.k.work(H, hive, bed.dev, 1.0, bed.now)
        ctx.check("grow" in bed.open_chores() and bed.do("grow") and bool(e and e.get("t0") is not None), "and a Wright starts it from the Bloom")


def vals(bed, her):
    return bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)


def says(ctx, B):
    """What the bed tells her mind, and what the tile tells the browser of the two lines and the thorn, step by step."""
    def look(bed, her):
        return bed.dev["st"]["ln"], bed.dev["st"]["tn"], bed.k.body_text(her.n, bed.now)
    seen = []
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    seen.append(("a tonic is due", look(bed, her), 0, 1, "thorn has risen"))
    bed.do("tonic")
    bed.run(1)
    seen.append(("it is given", look(bed, her), 0, 2, "thorn went in"))
    bed = ctx.bed(mind=False)
    her = donor(bed)
    bed.run(20)
    seen.append(("collecting", look(bed, her), 1, 0, "carry your blood"))
    bed.act("ret", 0)
    bed.run(3)
    seen.append(("the circuit returned", look(bed, her), 2, 0, "running home"))
    bed.run(15)
    seen.append(("it is empty", look(bed, her), 1, 0, "nothing moves"))
    bed.act("withdraw", 0)
    seen.append(("the lines withdrawn", look(bed, her), 0, 0, "out of your arms"))
    bed = ctx.bed(mind=False)
    her = donor(bed)
    bed.run(20)
    bed.act("cancel", 0)
    bed.run(3)
    seen.append(("cancelled", look(bed, her), 2, 0, "running home"))
    bed.run(15)
    seen.append(("and home", look(bed, her), 0, 0, "out of your arms"))
    bed = ctx.bed(mind=False)
    her = bed.put("rested", mob={"t": None, "n": 1, "last": bed.now - 100.0, "bar": True})
    bed.run(2)
    seen.append(("barred", look(bed, her), 0, 0, "does nothing to you"))
    for what, (ln, tn, text), w_ln, w_tn, word in seen:
        ctx.check((ln, tn) == (w_ln, w_tn) and word in text, "%s: lines %s, thorn %s, '%s'" % (what, ln, tn, text))
