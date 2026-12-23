"""Haem Orrery (WP-D4.1): what is the Orrery's alone (docs/hollow-kinds/orrery.md).

Her units against her ml, the ladder of stops (the machine's own, the hive's exit, the body's soft mark), the bowl home on
every way out, the panel's figures against what happened, one far step against many, the rack, the wreck and its repair."""
from sentient.hollow import kindspec as KS
from sentient.hollow import panel as P
from sentient.hollow import panel_math as PM

SOFT_LOSS = 0.15             # the body's soft mark (rules.md): the machine must stop well before it


def _dizzy(bed, her, t):
    her.set(hb=0.2, strain=0.2)


def _beat(bed, her, t):
    her.body.hr = 134.0


REACH = {
    "dizzy": _dizzy,
    "faint": lambda bed, her, t: her.set(hb=0.24, energy=0.05, blood_loss=0.3, consciousness=0.4),
    "cold": lambda bed, her, t: her.set(hb=0.14, temp=35.2),
    "brake": lambda bed, her, t: bed.act("weight") if int(t) == 30 else (bed.act("clamp", 0), bed.act("ret", 0)) if int(t) == 2 else None,
    "home": lambda bed, her, t: bed.act("clamp", 0) if int(t) == 25 else bed.act("ret", 0) if int(t) == 28 else None,
    "flask": lambda bed, her, t: bed.tray("haem", 0.99) if int(t) == 5 else None,
    "hollow_flask": lambda bed, her, t: bed.tray("haem", 0.99) if int(t) == 5 else None,
    "verb:flask": lambda bed, her, t: bed.tray("haem", 2.0),
    "verb:ret": lambda bed, her, t: bed.act("clamp", 0) if int(t) == 25 else None,
    "verb:withdraw": lambda bed, her, t: (bed.act("clamp", 0), bed.act("ret", 0)) if int(t) == 25 else None,
    "verb:free": lambda bed, her, t: (bed.act("clamp", 0), bed.act("ret", 0)) if int(t) == 25 else bed.act("withdraw", 0) if int(t) == 60 else None,
    "verb:weight": lambda bed, her, t: (bed.act("clamp", 0), bed.act("ret", 0)) if int(t) == 25 else None,
}


def _loss(her):
    return her.body.blood_loss


def _rec(bed):
    return bed.k.look(bed.dev, 0)


def checks(ctx):
    GH = ctx.GH
    # one game hour: what she loses, what the hive gets
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    hb0 = her.med.get("hb", 0.0)
    bed.run(GH)
    ml = _rec(bed)["ml"]
    ctx.near("58 ml parted in a game hour at the hive's setting", ml, 58.0, rel=0.05)
    ctx.near("what the hive has of it (rack and bank) is her ml / 100", bed.tray("haem") + bed.made("haem"), ml / 100.0 * bed.dev["mx"], rel=0.05)
    ctx.near("a unit eats its brine", bed.used("salt"), 0.01, tol=0.002)
    ctx.near("a unit costs her 0.069 of med.hb", her.med["hb"] - hb0, 0.069 * ml / 100.0, tol=0.001)
    ctx.near("the bowl holds 250 ml of her", _rec(bed)["bowl"], 250.0, tol=1.0)
    ctx.check(0.03 < _loss(her) < 0.09, "the bowl is counted as blood out of her: a loss of %.3f" % _loss(her))
    # her will, her governor, her deck
    r = bed.k.rate(bed.hive, bed.dev)
    ctx.near("tense at 1: the draw x (1 - 0.3)", bed.k.rate(bed.hive, bed.dev, 1.0) / r, 0.7, tol=1e-6)
    # the panel tells the truth: the projection against the whole session
    v = bed.panel(0, "held").vals
    proj = [x for x in v.values() if isinstance(x, str) and x.startswith("Hb ")]
    said = float(proj[0].split()[1]) if proj else -1.0
    bed.run(5.2 * GH)
    ctx.near("the panel said Hb %.1f at the end" % said, PM.hb_gdl(her.med["hb"]), said, tol=0.15)
    total = 100.0 * (bed.tray("haem") + bed.made("haem")) / bed.dev["mx"]
    ctx.check(100.0 < total <= 290.5, "a whole session never takes more than its measure (%.0f ml of 290)" % total)
    ctx.check(not her.held or _rec(bed)["bowl"] <= 1.0, "at the session's end the bowl is home")

    # the ladder: the device's stop, then the hive's exit, both before the soft mark
    k = bed.k
    x = {str(c) for r_ in KS.SPECS["orrery"]["exit"] for c in r_[0]["any"]}
    ctx.check(any("med.hb" in c for c in x) and any("blood_loss" in c for c in x) and PM.ORRERY_HB_STOP <= 0.25 and 0.12 < SOFT_LOSS,
              "the stops (Hb 11.0, loss 0.12) come first, then the hive's exits, then the soft mark (loss %.2f)" % SOFT_LOSS)
    out_at = min(c[2] for r_ in KS.SPECS["orrery"]["exit"] for alt in r_[0]["any"] for c in alt if c[0] == "body.blood_loss")
    ctx.check(0.12 < out_at < SOFT_LOSS, "her exit for blood loss (%.2f) lies between the stop and the soft mark" % out_at)
    b2 = ctx.bed(mind=False)
    h2 = b2.put("rested", hb=0.245)
    b2.run(20.0)
    ctx.check(_rec(b2)["stop"] == "hb" and h2.med["hb"] <= 0.25 + 1e-6, "Hb stops the draw at its floor (med.hb %.3f)" % h2.med["hb"])
    ctx.check(b2.fx() is not None and any("floor" in e["text"] for e in b2.D.logs.get(b2.dev["id"]) or ()), "the log says so")
    b3 = ctx.bed(mind=False)
    h3 = b3.put("rested", blood_loss=0.11)
    peak = 0.0
    for _ in range(30):
        b3.run(4.0)
        peak = max(peak, _loss(h3)) if h3.held else peak
    ctx.check(peak < 0.125, "a woman already short of blood is never taken past the loss stop (peak %.3f)" % peak)
    b4 = ctx.bed(mind=False)
    h4 = b4.put("rested")
    b4.run(10.0)
    m0 = _rec(b4)["ml"]
    for i in range(20):
        h4.body.hr = 140.0
        k4 = b4.k
        k4.tick(b4.H, b4.hive, b4.dev, 0, h4.n, h4.ah, 1.0, b4.now)
    ctx.check(_rec(b4)["ml"] == m0 and _rec(b4)["wait"], "over 130 beats a minute the draw waits")
    for i in range(45):
        h4.body.hr = 140.0
        k4.tick(b4.H, b4.hive, b4.dev, 0, h4.n, h4.ah, 1.0, b4.now)
    ctx.check(_rec(b4)["stop"] == "hr", "a minute of it ends the draw for good")

    # and while any of the five stops holds, as the machine reads her, no haem comes of her (a draw going on makes some)
    def makes(name):
        b5 = ctx.bed(mind=False)
        h5 = b5.put("rested")
        b5.run(10.0)
        k5, b = b5.k, h5.body
        for i in range(90):
            if name == "loss":
                b.blood = b.blood_max * (1.0 - 0.125)
            elif name == "hb":
                h5.med["hb"] = 0.25
            elif name == "con":
                b.consciousness = 0.55
            elif name == "hr":
                b.hr = 140.0
            elif name == "ml":
                k5.place(b5.dev, 0, h5.nid)["ml"] = 290.0
            if i == 61:
                k5.bank(b5.H, b5.hive, b5.dev)
                t0 = b5.tray("haem")
            k5.tick(b5.H, b5.hive, b5.dev, 0, h5.n, h5.ah, 1.0, b5.now)
        k5.bank(b5.H, b5.hive, b5.dev)
        return b5.tray("haem") - t0
    free = makes("")
    ctx.check(free > 0.1, "a draw that nothing stops goes on making haem (%.3f)" % free)
    for name in ("hb", "loss", "con", "hr", "ml"):
        got = makes(name)
        ctx.check(got == 0.0, "stopped by %s, no haem comes of her (%.4f)" % (name, got))

    # every way out gives the bowl back
    for way in ctx.WAYS:
        b = ctx.bed(mind=False)
        h = b.put("rested", out=way == "record")
        if way == "record":
            b.far(40.0, 40)
        else:
            b.run(40.0)
        had, before = _rec(b)["bowl"], (h.med.get("bl", 0.0) if way == "record" else _loss(h))
        b.let_out(h, way)
        if way == "floor":
            before = 0.41                                   # (the bed takes her down to 0.59 of her blood to bring this way on)
        after = h.med.get("bl", 0.0) if h.n is None else _loss(h)
        ctx.check(had > 200.0 and not (h.held and h.dev is b.dev) and after < before - 0.03 and P._place(b.dev, 0).get("bowl", 0.0) < 1.0,
                  "out by %s: the bowl's %.0f ml are back in her (loss %.3f -> %.3f)" % (way, had, before, after))

    # one step of a game day against 1200 of a second
    got = []
    for steps in (1, 1200):
        b = ctx.bed(mind=False)
        h = b.put("rested", out=True)
        b.far(1200.0, steps)
        got.append((h.med["hb"], h.med.get("bl", 0.0), _rec(b)["ml"], b.tray("haem") + b.made("haem") + b.dev["proc"].get("pend", 0.0) / 100.0, b.dev["st"]["sp"]))
    ctx.check(all(abs(a - c) <= 0.01 for a, c in zip(*got)), "one far step of a day is 1200 of a second (%s)" % (got,))

    # the governor, turned down by a player: less of her, and never longer
    b = ctx.bed(mind=False)
    h = b.put("rested")
    b.run(60.0)
    e0, d0 = P.exposure(b.H, b.hive, b.dev, 0), b.k.vals(b.H, b.hive, b.dev, 0, h.n, None)["will"]
    ctx.check(b.act("dial", None, ["gov", 0.5]).ok, "the governor turns down")
    e1, d1 = P.exposure(b.H, b.hive, b.dev, 0), b.k.vals(b.H, b.hive, b.dev, 0, h.n, None)["will"]
    ctx.check(e1["held_s"] <= e0["held_s"] and int(d1.split()[0]) < 0.6 * int(d0.split()[0]), "half the speed: %s still to come instead of %s, held no longer" % (d1, d0))

    # the interlocks, the way out by hand, the sabotage and its repair
    b = ctx.bed(mind=False)
    h = b.put("rested")
    b.run(40.0)
    ctx.check(not b.act("weight").ok and not b.act("withdraw", 0).ok and not b.act("free", 0).ok, "with the bowl full: no weight, no withdrawing, no bands")
    ctx.check(b.act("clamp", 0).ok, "the draw is clamped")
    at = _rec(b)["bowl"]
    b.run(10.0)
    ctx.check(_rec(b)["bowl"] == at and _rec(b)["ml"] == _rec(b)["ml"], "a clamp alone leaves the bowl where it is (%.0f ml)" % at)
    ctx.check(b.act("ret", 0).ok, "the bowl is sent home")
    b.run(22.0)
    ctx.check(_rec(b)["bowl"] <= 1.0, "it is home in twenty seconds")
    a0 = b.hive["alarm"]
    ctx.check(b.act("weight").ok and b.dev["st"]["cw"] == 1 and b.dev["jam"], "the counterweight goes off its mark: jammed")
    ctx.check(b.hive["alarm"] >= a0 + 0.09, "it shrieks: the hive's alarm +%.2f" % (b.hive["alarm"] - a0))
    b.run(20.0)
    ctx.check(b.dev["st"]["sp"] <= 0.05, "the rings stand within seconds (%.2f)" % b.dev["st"]["sp"])
    ctx.check(b.act("withdraw", 0).ok and b.act("free", 0).ok and not h.held, "she is let up from a dead machine")
    ctx.check("unjam" in b.open_chores() and b.do("unjam") and b.dev["st"]["cw"] == 0 and not b.dev.get("jam"), "a Wright levels it again")

    # the rack: sealed flasks first, then the vein; the Drone's armful; the thief's
    b = ctx.bed(mind=False)
    b.tray("haem", 2.95)
    b.put("rested")
    s0 = b.stock("haem")
    b.free("haem")
    b.run(2 * GH)
    ctx.check(abs(b.dev["tray"]["haem"] - 3.0) < 1e-6 and b.fx("hollow_flask"), "three flasks on the rack, the third let go with a flask's fx")
    ctx.check("collect" in b.open_chores() and b.do("collect") and b.dev["tray"]["haem"] < 1.0, "a Drone carries the flasks away")
    ctx.check(b.stock("haem") is not None and s0 is not None, "the bank reads")
    b.tray("haem", 1.4)
    t = b.act("flask")
    ctx.check(t.ok and 0.39 < b.tray("haem") < 0.5, "a thief takes one whole flask from the rack (%.2f left)" % b.tray("haem"))

    # nobody held: the panel shows no woman's numbers
    b = ctx.bed(mind=False)
    v = b.panel(0).vals
    ctx.check(v.get("hbg") is None and not v.get("ml_h"), "nobody held: no haemoglobin on the gauge, no draw (%s)" % (v.get("hbg"),))

    # creative mode: what a hidden player does is nobody's deed, then or in the hours after
    for verb in ("flask", "weight", "unseat"):
        for mode in ("survival", "creative"):
            b = ctx.bed(mind=False)
            b.H.s.player.gamemode = mode
            b.tray("haem", 2.0)
            if verb == "unseat":
                b.k.do_unseat(b.H, b.hive, b.dev, 0, None, b.H.s.player.id, None)
            else:
                did = b.act(verb)                        # (through the panel: its effect and its alarm with it)
                ctx.check(bool(did.ok), "%s, a player in %s: the panel does it" % (verb, mode))
            lv = float(b.hive.get("alarm") or 0.0)
            b.run(3 * GH, scale=5.0)
            lv = max(lv, float(b.hive.get("alarm") or 0.0))
            names = [e.get("by") for t in b.eco["sab"].values() for e in (t.get("of") or [t]) if isinstance(e, dict)]
            if mode == "creative":
                ctx.check(lv <= 1e-9 and not b.dev.get("sab"), "%s by a hidden player: no alarm and no record of it, then or three hours later" % verb)
            elif verb == "weight":
                ctx.check(lv > 0.05 and b.dev.get("sab"), "(the same in the open: alarm %.2f, and a record on the device)" % lv)
            if verb == "flask":                          # (the kind's own tag; an effect's tag is the economy's)
                ctx.check((b.H.s.player.id in names) == (mode == "survival"), "a flask taken by a player in %s: %s" % (mode, "put down to the thief" if names else "nobody's"))
    return ctx.results


def world(ctx, w):
    ctx.check("sp" in w.dev["st"] and w.dev.get("proc") is not None, "the Orrery stands in the real hive")
