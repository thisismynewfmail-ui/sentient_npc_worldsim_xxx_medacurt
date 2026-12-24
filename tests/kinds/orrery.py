"""Haem Orrery (WP-D4.1): what is the Orrery's alone (docs/hollow-kinds/orrery.md).

Her units against her ml, the ladder of stops (the machine's own, the hive's exit, the body's soft mark), the bowl home on
every way out, the panel's figures against what happened, one far step against many, the rack, the wreck and its repair."""
import math
import os
import re

from sentient.hollow import economy as ECO
from sentient.hollow import kindspec as KS
from sentient.hollow import panel as P
from sentient.hollow import panel_math as PM
from sentient.hollow.devices import DIRS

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
    ctx.check(_rec(b)["bowl"] == at, "a clamp alone leaves the bowl where it is (%.0f ml)" % at)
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

    b.tray("haem", 2.0)
    n0 = (b.eco["stats"].get("looted") or {}).get("haem", 0.0)
    ctx.check(b.act("flask").ok and b.eco["stats"]["looted"]["haem"] == n0 + 1.0, "the hive counts the flask it lost, as any other loot")

    # her circuit on the tile: what the panel says the lines do is what the picture is told
    b = ctx.bed(mind=False)
    h = b.put("rested")
    seen = []
    for verb, secs in (("", 10.0), ("clamp", 2.0), ("ret", 5.0), ("", 22.0), ("withdraw", 2.0)):
        ok = not verb or b.act(verb, 0).ok
        b.run(secs)
        seen.append(b.dev["st"]["ln"] if ok else None)
    ctx.check(seen == [2, 1, 3, 1, 0], "st.ln through the release: drawing, still, running home, still, out of her (%s)" % seen)
    ctx.check(b.act("free", 0).ok and b.dev["st"]["ln"] == 0, "nobody there: no line in anybody")

    # a player's clamp takes nothing from her that the machine alone would give back: every stop holds for a clamped draw
    def after(clamped, cause, out):
        b = ctx.bed(mind=False)
        h = b.put("rested")
        b.run(40.0)
        if clamped:
            b.act("clamp", 0)
        if out:
            b.leave(h)
        if cause == "loss" and out:
            h.med["bl"], h.med["bl_t"] = 0.13, b.now
        elif cause == "loss":
            h.set(blood_loss=0.13)
        elif cause == "ease":
            h.set(blood_loss=0.37)
        elif cause == "end":
            h.ah["end_t"] = b.now
        was = P._place(b.dev, 0).get("bowl", 0.0)
        for _ in range(22):
            if cause in ("con", "hr"):                       # (her body's own step would set both anew: the machine alone)
                h.body.consciousness, h.body.hr = (0.55, 80.0) if cause == "con" else (1.0, 140.0)
                b.k.tick(b.H, b.hive, b.dev, 0, h.n, h.ah, 4.0, b.now)
            elif out:
                b.far(1.0, 1)
            else:
                b.run(1.0)
        return was, P._place(b.dev, 0).get("bowl", 0.0), h.med.get("bl", 0.0) if h.n is None else _loss(h)
    for cause, out in (("loss", False), ("ease", False), ("con", False), ("hr", False), ("end", False), ("loss", True)):
        free, held = after(False, cause, out), after(True, cause, out)
        ctx.check(held[0] > 200.0 and held[1] <= 1.0 and held[2] <= free[2] + 0.004,
                  "clamped, then %s%s: the bowl comes home (%.0f -> %.0f ml), her loss %.3f, unclamped %.3f"
                  % (cause, " out of the world" if out else "", held[0], held[1], held[2], free[2]))

    # and with nothing else done for her: the clamp alone, her session's own end, a dead deck, crooked rings, near and far.
    # The bowl is home before the bands open; only a session cut short far away gets it back from the door itself (give_back)
    for out in (False, True):
        for cause in ("left alone", "end", "dark", "jam"):
            b = ctx.bed(mind=False)
            h = b.put("rested")
            b.run(40.0)
            b.act("clamp", 0)
            if out:
                b.leave(h)
            hold = h.sm["taken"] if out else h.ah
            if cause == "end":
                hold["end_t"] = b.now
            elif cause != "left alone":
                b.dev["st"]["on"], b.dev["jam"] = 0, int(cause == "jam")
            was, most, last = P._place(b.dev, 0).get("bowl", 0.0), hold["end_t"] + 40.0, None
            while h.held and b.now < most:
                last = P._place(b.dev, 0).get("bowl", 0.0)
                b.run(1.0, hive="full" if out else "work")
            loss = h.med.get("bl", 0.0) if h.n is None else _loss(h)
            ctx.check(was > 200.0 and not h.held and last is not None and (last <= 25.0 or out and cause == "end") and loss <= 0.004,
                      "clamped, then %s%s: %.0f ml out of her, %s in the bowl as the bands open, her loss %.3f"
                      % (cause, " out of the world" if out else "", was, "none" if not last else "%.0f ml" % last, loss))

    # a heart that raced once and then hangs between 122 and 130 is counted on, clamped or not: the same minute, the same end
    def raced(clamped):
        b = ctx.bed(mind=False)
        h = b.put("rested")
        b.run(40.0)
        if clamped:
            b.act("clamp", 0)
        for i in range(95):
            h.body.hr, h.body.consciousness = 135.0 if i < 5 else 126.0, 1.0
            b.k.tick(b.H, b.hive, b.dev, 0, h.n, h.ah, 1.0, b.now)
        return _rec(b), _loss(h)
    (r0, l0), (r1, l1) = raced(False), raced(True)
    ctx.check(r0["stop"] == r1["stop"] == "hr" and r0["bowl"] <= 1.0 and r1["bowl"] <= 1.0 and l1 <= l0 + 0.004,
              "135 beats, then 126: a minute of it brings the bowl home (loss %.3f), after a clamp too (%.3f)" % (l0, l1))

    # her fight is seen and read: the rings, the gauge and the ml go down by one share; a waiting draw reads nothing
    def fought(t):
        b = ctx.bed(mind=False)
        h = b.put("rested")
        b.run(60.0)
        ml = _rec(b)["ml"]
        for i in range(50):
            h.ah["tense"], h.body.hr = t, 80.0
            b.k.tick(b.H, b.hive, b.dev, 0, h.n, h.ah, 1.0, b.now + i + 1.0)
        return _rec(b)["ml"] - ml, b.k.vals(b.H, b.hive, b.dev, 0, h.n, None)["ml_h"], b.dev["st"]["sp"], b, h
    calm, fight = fought(0.0), fought(1.0)
    ctx.check(all(abs(y / x - 0.7) < 0.02 for x, y in zip(calm[:3], fight[:3])),
              "she fights the lines: ml x %.2f, the gauge x %.2f, the rings x %.2f" % tuple(y / x for x, y in zip(calm[:3], fight[:3])))
    b, h = calm[3], calm[4]
    for i in range(40):
        h.body.hr = 135.0
        b.k.tick(b.H, b.hive, b.dev, 0, h.n, h.ah, 1.0, b.now + 60.0 + i)
    v = b.k.vals(b.H, b.hive, b.dev, 0, h.n, None)
    ctx.check(v["ml_h"] == 0.0 and v["wait"] == "waiting" and b.dev["st"]["sp"] <= 0.15,
              "while it waits for her heart the gauge reads nothing and the rings run down (%.2f)" % b.dev["st"]["sp"])

    # the smallest women at the fastest clock: one long beat never takes her past the stop
    for mass in (44.0, 57.0):
        for scale in (1.0, 200.0):
            b = ctx.bed(mind=False)
            h = b.put("rested", mass=mass)
            top = [0.0]
            b.run(300.0, scale=scale, until=lambda _: top.append(_loss(h)) if h.held else None)
            ctx.check(0.03 < max(top) <= 0.1201, "%.0f kg at %.0fx: her loss peaks at %.4f, the stop is 0.12" % (mass, scale, max(top)))

    # a machine that never showed itself: its rings start in its first beat
    b = ctx.bed(mind=False)
    b.put("rested", out=True)
    b.dev["proc"].pop("t", None)
    b.far(200.0, 1)
    ctx.check(b.dev["st"]["sp"] > 0.9, "the first beat turns the rings (%.2f)" % b.dev["st"]["sp"])

    # its words at 60x: never faster than she can hear them (real seconds)
    b = ctx.bed()
    b.put("rested")
    b.run(245.0, scale=60.0)
    at = {}
    for e in b.events:
        at.setdefault(e[2], []).append(e[0] / 60.0)
    gaps = {k: min(y - x for x, y in zip(v, v[1:])) for k, v in at.items() if len(v) > 1 and k in ("bowl", "flask", "home", "brake")}
    ctx.check(at.get("bowl") and all(g >= 20.0 for g in gaps.values()), "at 60x no word comes twice in 20 real seconds (%s)" % (gaps or "none did"))

    # whoever is not drawn costs and makes nothing: no salt, no haem on the ledger, in the world and out of it
    for out in (False, True):
        b = ctx.bed(mind=False)
        h = b.put("rested", out=out)
        b.run(30.0)
        occ = lambda: ECO.occ_of(b.H, b.dev).get(b.dev["id"]) or []
        on, before = b.k.eco_units(b.hive, b.dev, "salt", occ()), b.used("salt")
        b.run(50.0)
        ate = b.used("salt") - before
        b.act("clamp", 0)
        b.run(2.0)
        off, before = b.k.eco_units(b.hive, b.dev, "salt", occ()), b.used("salt")
        b.run(50.0)
        rest = b.used("salt") - before
        ctx.check(on == 1.0 and off == 0.0 and ate > 0.008 and rest < 1e-6 and ECO.made(b.H, b.hive, b.dev, "haem", 1.0) == 0.0,
                  "drawn she costs %.4f salt an hour, clamped %.4f, and the ledger counts nothing made%s" % (ate, rest, " (out of the world)" if out else ""))

    # a record a save has lost: her own hold remembers the measure, she is not drawn twice
    b = ctx.bed(mind=False)
    h = b.put("rested")
    b.run(4.0 * 50.0)
    was = _rec(b)["ml"]
    b.dev["proc"] = {}
    b.run(1.0)
    ctx.check(was > 200.0 and was <= _rec(b)["ml"] <= was + 3.0, "her measure outlives a lost record (%.0f ml, then %.0f)" % (was, _rec(b)["ml"]))

    # the same out of the world, just after she passed out of it, and when she comes back into it
    for way in ("far", "leaves", "returns"):
        b = ctx.bed(mind=False)
        h = b.put("rested", out=way != "leaves")
        (b.run if way == "leaves" else b.far)(4.0 * 50.0)
        was = _rec(b)["ml"]
        if way == "leaves":
            b.leave(h)
        b.dev["proc"] = {}
        if way == "returns":
            b.come(h)
            b.run(2.0)
        else:
            b.far(1.0)
        now = _rec(b)["ml"]
        ctx.check(was > 200.0 and was <= now <= was + 4.0, "a lost record, %s: %.0f ml, then %.0f" % (way, was, now))

    # a second session starts at nothing, wherever the first ran and however it ended; the hive gets its haem from her again
    for first, way, second in (("far", "freed", "far"), ("far", "freed", "world"), ("world", "freed", "world"), ("world", "transfer", "far"),
                               ("far", "transfer", "far"), ("far", "stale", "far"), ("world", "stale", "world"),
                               ("far", "wrecked", "far")):
        what = "%s, %s, then %s" % (first, way, second)
        b = ctx.bed(mind=False)
        h = b.put("rested", out=first == "far")
        (b.far if first == "far" else b.run)(4.0 * 50.0)
        was = _rec(b)["ml"]
        b.let_out(h, "freed" if way in ("stale", "wrecked") else way)
        ctx.check("drawn" not in (h.sm.get("taken") or {}), "%s: her measure ends with her session" % what)
        if h.held:
            b.let_out(h, "freed")
        if way == "stale":                                          # (a save of the version that never let go of the number)
            h.sm.setdefault("taken", {})["drawn"] = 2.9
        elif way == "wrecked":                                      # (another Orrery's note: that machine is gone, nothing let her go)
            h.sm.setdefault("taken", {})["drawn"] = ["another", 2.9]
        if h.n is not None and second == "far":
            b.leave(h)
        elif h.n is None and second == "world":
            b.come(h)
        b.tray("haem", 0.0)
        for m in [h.sm.get("med")] + ([h.n.d.get("med")] if h.n is not None else []):
            if isinstance(m, dict):                                 # (days of rest)
                m.update(hb=0.0, bl=0.0)
        if h.n is not None:
            h.n.body.blood = h.n.body.blood_max
        with b._registry():
            why = b.D.put(h.n, b.dev["id"], 0, b.BY) if h.n is not None else b.D.put_record(h.nid, b.dev["id"], 0, by=b.BY)
        (b.far if second == "far" else b.run)(20.0)
        at20 = _rec(b)["ml"]
        if second == "world":
            b.leave(h)
        b.far(50.0, 5)
        r = _rec(b)
        ctx.check(why is None and was > 200.0 and 15.0 < at20 < 30.0 and 65.0 < r["ml"] < 90.0 and not r["stop"] and b.tray("haem") > 0.5,
                  "%s: %.0f ml the first time, then from nothing: %.0f, %.0f%s" % (what, was, at20, r["ml"], ", " + str(why or r["stop"]) if why or r["stop"] else ""))

    # junk in a save heals: she is drawn, returned and let up like anybody
    for junk in ("proc", None, ["x"], [None], {"a": 1}, [{"who": 0, "bowl": 1e9, "ml": "NaN", "cap": None}]):
        b = ctx.bed(mind=False)
        h = b.put("rested")
        b.run(5.0)
        what = "%.60r" % (junk,)
        if isinstance(junk, list) and isinstance(junk[0], dict):
            junk[0]["who"] = h.nid
        if junk == "proc":                                   # (the whole of the machine's notes gone)
            b.dev["proc"] = None
        else:
            b.dev["proc"]["s"] = junk
        b.run(30.0)
        r = _rec(b)
        ok = 0.0 < r["bowl"] <= 250.0 and r["ml"] > 0.0
        b.act("clamp", 0), b.act("ret", 0)
        b.run(22.0)
        ctx.check(ok and b.act("withdraw", 0).ok and b.act("free", 0).ok, "a record saved as %s heals, and she can be let up" % what)

    # where things are: the flask's glint at the calyx on her right, the hive's work within a unit's arm of where it stands
    for f in range(4):
        b = ctx.bed(mind=False)
        b.dev["f"] = f
        b.tray("haem", 0.99)
        b.put("rested")
        b.run(20.0)
        m, (sx, _, sz) = b.fx("hollow_flask"), b.k.body_at(b.dev, 0)[0]
        if ctx.check(bool(m), "a flask is let go (facing %d)" % f):
            (fx, fz), (dx, dz) = DIRS[f], (m[0]["pos"][0] - sx, m[0]["pos"][2] - sz)
            right, ahead = dz * fx - dx * fz, dx * fx + dz * fz
            ctx.check(abs(right - 0.84) < 0.02 and abs(ahead - 0.29) < 0.02, "facing %d: its glint is at the calyx, %.2f m to her right, %.2f ahead of her seat" % (f, right, ahead))
    js = open(os.path.join(os.path.dirname(__file__), "..", "..", "web", "js", "hollow", "kind_orrery.js"), encoding="utf-8").read()
    row = js[js.index("service: {"):]
    pts = re.findall(r"(\w+): \['\w+', \[(-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\]", row[:row.index("sound:")])
    far = {j: round(math.hypot(float(x), float(z) + 1.0), 2) for j, x, _, z in pts}
    ctx.check(set(far) >= {"rebalance", "unjam", "restart", "collect"} and max(far.values()) <= 1.15,
              "every chore's point is within an arm of the stand at her feet (%s m)" % far)

    ports = {k: [float(x) for x in v.split(",")] for k, v in re.findall(r"const (RACK|FEED) = \[([-\d., ]+)\]", js)}
    ctx.check(re.search(r"\bout: \[RACK\[0\]", js) and re.search(r"\bin: \[FEED\[0\]", js) and len(ports) == 2
              and all(math.hypot(x, z - 0.15) >= 0.85 for x, _, z in ports.values()),
              "a loading arm finds the flasks (out) and the salt's cup (in), both well beside her seat (%s)" % ports)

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
