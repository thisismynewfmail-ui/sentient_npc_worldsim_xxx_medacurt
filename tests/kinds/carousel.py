"""The Grading Carousel's own checks (WP-D3.1; written against tests/kinds/__init__.py)."""
import json
import os
import random
import re

from sentient.hollow import alloc as AL
from sentient.hollow import cantor as CANTOR
from sentient.hollow import captive_mind as CM
from sentient.hollow import dev_carousel as CAR
from sentient.hollow import economy as ECO
from sentient.hollow import kindspec as KS

GH, DAY = 50.0, 1200.0


def _still(bed, her, t):
    if t > 6.0 and not bed.dev["proc"].get("halt"):
        bed.act("halt")


def _busy(bed, her, t):
    """The bar leaned on by a Keeper: no torque from the Stair."""
    if t > 1.0:
        bed.line("torque", 0.1)


def _known(bed, her, t):
    """The hive has read her before, an hour ago."""
    if t == 0.0 or her.nid not in bed.hive["ledger"]:
        bed.hive["ledger"][her.nid] = {"t": bed.now - GH, "g": {"c": 1.0}}


REACH = {"still": _still, "verb:restart": _busy, "verb:turn": _busy, "verb:cloud": _known}


def _new(b, who="rested", **kw):
    """Put in as somebody the hive has never read (the bed itself keeps everyone's entry on file)."""
    her = b.put(who, **kw)
    b.hive["ledger"].pop(her.nid, None)
    return her


def _graded(ctx, act=(), dials=(), out=False, pins=None, **bed_kw):
    b = ctx.bed(**bed_kw)
    her = _new(b, out=out)
    if pins:
        her.pin(**pins)
    for v in act:
        b.act(v, slot=her.slot)
    for k, v in dials:
        b.act("dial", arg=[k, v])
    b.run(GH * 1.2, every=5.0)
    return b, her


def _exits(bed):
    """What the Cantor's exit rules say of the women on the wheel, now: {her id: why}."""
    snap = CANTOR.snapshot(bed.H, bed.hive, bed.now, CANTOR._cs(bed.hive))
    return {e[1]: e[3] for e in AL._exit_list(AL._Decision(snap, bed.now, random.Random(1)))}


FAIR = dict(build=0.5, stamina=0.5, voice=0.5, nerve=0.5, mind=0.5, c=1.0)
FLOOR = (("lancet", 1), ("horn", 0.4), ("grip", 0.4), ("bell", 0.2))


def _returning(ctx, c):
    """A woman who comes back: her old entry is no ticket off the wheel, and never outlives a reading it should not."""
    for out in (False, True):
        b = ctx.bed(others=("loom", "dynamo", "berth"))
        her = b.woman("rested")
        b.hive["ledger"][her.nid] = {"t": b.now - 4.0 * DAY, "g": dict(FAIR)}
        b.put(her, out=out)
        early = []
        for _ in range(9):
            b.run(5.0, every=5.0)
            early.append(_exits(b).get(her.nid))
        c(not any(early), "graded before %s: no exit in her first five swings (%s)" % ("far" if out else "near", early))
        b.run(5.2, every=1.0)
        t, why = b.hive["ledger"][her.nid]["t"], _exits(b).get(her.nid)
        c(t > b.t0 and (why == "graded" or not her.held), "after the sixth she is told off to a gate by a fresh entry (%s, read at %.1f)" % (why, t))
    # a poor reading: over an entry the archive already calls old; over a clouded one while the clock is young
    b = ctx.bed(doctrine="archive")
    her = b.woman("rested")
    was = b.hive["ledger"][her.nid] = {"t": b.now - 2.2 * DAY, "g": dict(FAIR)}
    b.put(her)
    c(("cloud", 0) not in b.offers(), "an archive's entry of 2.2 days is old: nothing left to cloud")
    for kv in FLOOR:
        b.act("dial", arg=list(kv))
    b.run(GH * 1.1)
    c(b.hive["ledger"][her.nid]["t"] > was["t"], "a poor reading takes an old entry's place")
    b = ctx.bed()
    b.H.s.clock.t = 1000.0
    her = b.woman("rested")
    b.hive["ledger"][her.nid] = {"t": 0, "g": dict(FAIR)}
    b.put(her)
    for kv in FLOOR:
        b.act("dial", arg=list(kv))
    b.run(GH * 1.1)
    c(b.hive["ledger"][her.nid]["t"] > 0, "and a clouded one's, on the first morning too")
    b = ctx.bed()
    her = b.woman("rested")
    good = b.hive["ledger"][her.nid] = {"t": b.now - GH, "g": dict(FAIR)}
    b.put(her)
    for kv in FLOOR:
        b.act("dial", arg=list(kv))
    b.run(GH + 0.5)
    c(b.hive["ledger"][her.nid] is good and (_exits(b).get(her.nid) == "graded" or not her.held),
      "a good fresh entry outlives a poor reading, and she is let go to a gate all the same")


def _far_truth(ctx, c):
    """Out of the world she is read from herself, as in it."""
    off, seen, guess, sure = [], set(), True, True
    for i in range(4):
        b = ctx.bed()
        her = b.woman("rested")
        her.n.stats.update(endurance=0.2 + 0.2 * i, intelligence=0.9 - 0.2 * i)
        true = CAR.truths(her.n, None, her.nid)
        _new(b, her, out=True)
        b.run(GH * 1.1, every=5.0)
        g = b.hive["ledger"][her.nid]["g"]
        guess = guess and g["c"] < 0.5 and all(g[k] is None for k in KS.GRADES)
        b.run(GH * 0.2, every=5.0, hive="full")
        g = b.hive["ledger"][her.nid]["g"]
        sure = sure and g["c"] > 0.95 and her.med["grade"]["mind"] == g["mind"]
        off += [abs(g[k] - true[k] * (1.0 - CAR.FALTER_K * CAR.FALTER_BG if k in CAR.PRESSED else 1.0)) for k in KS.GRADES]
        seen.add(g["mind"])
    c(max(off) < 0.01 and len(seen) == 4, "graded out of the world, four women read as four (furthest off %.3f)" % max(off))
    c(guess and sure, "until the background has opened her record nothing guessed is written as read; then the entry is sure, on her record too")
    b = ctx.bed()
    her = b.put("rested", out=True)
    b.run(20.0, every=5.0)
    b.come(her)
    true = CAR.truths(her.n, None, her.nid)
    b.run(GH, every=1.0)
    g = b.hive["ledger"][her.nid]["g"]
    c(abs(g["build"] - true["build"]) < 0.01 and abs(g["mind"] - true["mind"]) < 0.01, "come into the world half-way she is read as herself")


def _spared(ctx, c):
    """The floor eases her: the plate carries her on, and the board promises nothing."""
    b = ctx.bed()
    her = b.put("rested", slot=0)
    b.run(1.0)
    her.pin(spo2=84.0)
    worst, eased, ks, asks, said = 0.0, 0, set(), 0.0, set()
    for _ in range(40):
        b.run(1.0)
        if not her.held:
            break
        if not her.ah.get("ease"):
            continue
        eased += 1
        ks.add(b.dev["st"]["k"])
        at, yaw = b.k.body_at(b.dev, 0, her.n)
        worst = max(worst, max(abs(at[i] - her.ah["at"][i]) for i in range(3)), abs(yaw - her.ah["yaw"]))
        asks += sum(b.k.exposure(b.H, b.hive, b.dev, 0, her.n, None).values())
        said.add(b.k.vals(b.H, b.hive, b.dev, 0, her.n, None)["stn"])
    c(eased > 10 and len(ks) > 2 and worst < 0.002, "eased, she goes round with her plate (%d s over %d stations, off by %.3f m)" % (eased, len(ks), worst))
    c(asks == 0.0 and said == {"spared"}, "and the board promises no lancet, horn, bulb or fright (%.2f, %s)" % (asks, sorted(said)))


def _stopped(ctx, c):
    """She fainted on the plate, or ran short of breath: whatever she does after, this visit asks no more of her."""
    for name, pin in (("short of breath", {"spo2": 93.5}), ("in a faint", {"unconscious": True})):
        b = ctx.bed()
        her = _new(b, slot=0)
        b.run(1.0)
        for k, v in pin.items():                                # (as the machine finds her at one tick; the body's own step moves both on)
            setattr(her.n.body, k, v)
        b.k.tick(b.H, b.hive, b.dev, 0, her.n, her.ah, 0.0, b.now)
        her.n.body.spo2, her.n.body.unconscious = 98.0, False
        s0, low, act = her.med.get("strain", 0.0), 99.0, 0
        for _ in range(58):
            b.run(1.0)
            if not her.held:
                break
            low, act = min(low, her.n.body.spo2), act | b.dev["st"]["act"]
        g = (b.hive["ledger"].get(her.nid) or {}).get("g") or {}
        c(her.med.get("strain", 0.0) <= s0 and low > 97.0 and act == 0, "%s once, no horn, bulb or arm comes to her again (spo2 %.1f, act %d)" % (name, low, act))
        c(g.get("c", 1.0) < 0.5 and g.get("voice") is None, "and what was not asked is not written as read (%s)" % (g,))


JUNK = (None, "x", float("nan"), float("inf"), -float("inf"), [], {}, True, 1e300)


def _shown(ctx, c):
    """What the tile shows is so: whose bracelets hang open, whose has its light, how many finished bands are on the horn."""
    b = ctx.bed()
    her = b.woman("rested")
    b.put(her)
    i = b.dev["occ"].index(her.nid)
    st, tray = b.dev["st"], b.dev["tray"]
    b.run(GH * 0.7, every=5.0)
    c(st["ban"] == 0 and st["cuf"] == 0, "before the sixth station no band, and her cuffs are shut (%s, %s)" % (st["ban"], st["cuf"]))
    b.run(GH * 0.29, every=5.0)
    c(st["ban"] == 1 << i, "at the bander her bracelet has its light (%s)" % st["ban"])
    for have in (0.0, 0.7, 3.2, 12.0):
        tray["census"] = have
        b.run(1.0)
        c(st["mag"] == int(tray["census"]), "%.1f bands are %d on the horn" % (tray["census"], st["mag"]))
    b = ctx.bed()
    her = b.woman("rested")
    b.put(her)
    i, st, got = b.dev["occ"].index(her.nid), b.dev["st"], []
    b.run(5.0)
    for v, place in (("lock", None), ("cuffs", i)):
        got.append(b.act(v, slot=place).code)
        b.run(8.0, every=1.0) if v == "lock" else None
    c(got == ["ok", "ok"] and st["cuf"] == 1 << i, "her cuffs tripped, they hang open at once (%s, %s)" % (got, st["cuf"]))


def _heals(ctx, c):
    """Junk in a save: the wheel puts it right and turns on."""
    bad = []
    for where in ("ph", "pt", "s", "hand_t", "halt_ph", "loot", "bt", "today", "day", "rec", "p0", "p", "dw", "q", "rd", "tru", "id"):
        for junk in JUNK:
            b = ctx.bed()
            her = b.put("rested", slot=0)
            b.run(9.0)
            pr = b.dev["proc"]
            if where == "rec":
                pr["s"][0] = junk
            elif where in ("p0", "p", "dw", "q", "rd", "tru", "id"):
                pr["s"][0][where] = junk
            else:
                pr[where] = junk
            try:
                b.k.vals(b.H, b.hive, b.dev, 0, her.n, None)
                b.k.exposure(b.H, b.hive, b.dev, 0, her.n, None)
                b.k.tick(b.H, b.hive, b.dev, 0, her.n, her.ah, 1.0, b.now)
                b.k.work(b.H, b.hive, b.dev, 1.0, b.now)
                p0 = b.dev["proc"]["ph"]
                b.run(15.0)
                json.dumps(b.dev["proc"], allow_nan=False)
            except Exception as ex:
                bad.append("%s=%r: %r" % (where, junk, ex))
                continue
            if not b.dev["proc"]["ph"] > p0:
                bad.append("%s=%r: the wheel stands" % (where, junk))
    c(not bad, "junk in the wheel's record heals (%d cases)%s" % (17 * len(JUNK), "" if not bad else ": %d bad: %s" % (len(bad), "; ".join(bad[:4]))))


def _by_plate(ctx, c):
    """The model asks who stands at a plate by the plate (dev.slots): f.occ is the list of who is there, whatever her plate,
    and read by its number the arms went to the wrong woman's hand on every wheel that was not full."""
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "..", "..", "web", "js", "hollow", "kind_carousel.js"), encoding="utf-8") as f:
        src = re.sub(r"//[^\n]*", "", f.read())
    c("f.occ[" not in src and "dev.slots[" in src, "the model finds a woman by her plate, not by her turn in a list")


def checks(ctx):
    c, near = ctx.check, ctx.near
    _by_plate(ctx, c)
    _returning(ctx, c)
    _far_truth(ctx, c)
    _spared(ctx, c)
    _stopped(ctx, c)
    _heals(ctx, c)
    _shown(ctx, c)
    b, her = _graded(ctx)
    e = b.hive["ledger"].get(her.nid) or {}
    g = e.get("g") or {}
    c(e.get("t", 0) > 0 and g.get("c", 0) >= 0.95, "a one hour grading writes her ledger entry, c %.2f" % g.get("c", 0))
    near("the entry is timed at the end of six swings", e.get("t", 0) - b.t0, GH, tol=2.5)
    c(all(g.get(k) is not None for k in KS.GRADES), "all five grades are read (%s)" % g)
    c(her.med.get("grade", {}).get("stamina") == g.get("stamina"), "her med carries the same grade")
    c(abs(b.made("towndust") - 0.2) < 0.01, "a newcomer leaves 0.2 of town dust (%.3f)" % b.made("towndust"))
    band = her.med.get("band")
    row = b.hive["census"].get(str(band)) or {}
    c(band is not None and row.get("nid") == her.nid and not row.get("dim"), "a band is closed and its row stands in the census (%s)" % (band,))
    near("the bell teaches the hive a reflex", ECO.study(b.hive, "reflex"), 0.04, tol=0.002)
    near("a new build teaches it anatomy", ECO.study(b.hive, "anatomy"), 0.06, tol=0.002)

    b2, h2 = _graded(ctx, act=("mute",))
    g2 = b2.hive["ledger"][h2.nid]["g"]
    c(g2["nerve"] is None and ECO.study(b2.hive, "reflex") == 0.0, "muted, her nerve is not read and no reflex is learned")
    c("bell" not in h2.events, "muted, no bell reaches her")

    b3, h3 = _graded(ctx, dials=(("lancet", 1), ("horn", 0.4), ("grip", 0.4), ("bell", 0.2)))
    g3 = b3.hive["ledger"][h3.nid]["g"]
    c(g3["c"] < 0.5 and g3["voice"] is None, "with every dial at its floor the entry is not trusted (c %.2f)" % g3["c"])

    lo = _graded(ctx, pins={"falter": 1.0})[1]
    hi = _graded(ctx, pins={"falter": 0.0})[1]
    for k in ("stamina", "voice", "nerve"):
        near("falter costs %s a third" % k, lo.med["grade"][k], hi.med["grade"][k] * 0.65, tol=0.02)
    near("falter leaves her build alone", lo.med["grade"]["build"], hi.med["grade"]["build"], tol=0.001)

    # the wheel's pace: the shaft's torque, a Keeper's hand, nobody's
    b4 = ctx.bed()
    w4 = b4.put("rested")
    b4.line("torque", 0.1)
    b4.run(20.0)
    c(b4.dev["proc"]["ph"] < 0.01, "torque 0.1, in sight, no Keeper: the wheel stands (%.3f)" % b4.dev["proc"]["ph"])
    k = b4.k
    c(k.turn(b4.H, b4.hive, b4.dev, by="p") is False, "the player's hand does not turn it")
    c(k.turn(b4.H, b4.hive, b4.dev, by="hive") is True, "the hive's hand does")
    ph = b4.dev["proc"]["ph"]
    b4.run(GH / 2)
    near("hand-turned it makes two swings an hour", b4.dev["proc"]["ph"] - ph, 1.0 * b4.dev.get("mx", 1.0), tol=0.06)
    c(w4.held, "and she is still on it")

    # moving hold: her place goes round with the plate
    b5 = ctx.bed()
    h5 = _new(b5, slot=0)
    at0 = list(h5.ah["at"])
    b5.run(12.0)
    c(b5.dev["st"]["k"] == 1 and abs(h5.ah["at"][0] - at0[0]) + abs(h5.ah["at"][2] - at0[2]) > 1.0, "after one swing she stands at the next station")
    x, z = h5.ah["at"][0] - b5.dev["wheel"][0], h5.ah["at"][2] - b5.dev["wheel"][2]
    near("on the same ring", (x * x + z * z) ** 0.5, 2.6, tol=0.01)

    # halting: stops at a station, her end only ever earlier, what was read is written
    end0 = h5.ah["end_t"]
    b5.act("halt")
    b5.run(30.0)
    ph = b5.dev["proc"]["ph"]
    c(abs(ph - round(ph)) < 1e-6, "halted, the wheel stops exactly at a station (%.3f)" % ph)
    c(h5.ah is None or h5.ah["end_t"] <= end0, "a halt never lengthens her stay")
    b5.run(30.0)
    e5 = b5.hive["ledger"].get(h5.nid) or {}
    c(e5.get("t", 0) > 0 and e5["g"]["c"] < 0.6, "the eased grading counts as done, less surely (c %s)" % (e5.get("g") or {}).get("c"))

    # the trap rule
    b6 = ctx.bed()
    h6 = b6.put("rested")
    c(("jam", None) not in b6.offers(), "the ratchet is never to be jammed under a rider")
    c(b6.release(h6) and not h6.held, "lock, cuffs, plate: she is let down")
    c(("jam", None) in b6.offers(), "empty, it may be jammed")

    # another woman who comes again and disagrees with herself is trusted less, never fetched sooner
    b7 = ctx.bed()
    h7 = b7.woman("rested", courage=0.95, willpower=0.9, self_control=0.9)
    h7.n.stats.update(endurance=0.95, strength=0.9, charisma=0.9)
    b7.put(h7)
    h7.pin(falter=0.0)
    b7.run(GH * 1.1)
    if h7.held:
        b7.let_out(h7)
    b7.put(h7)
    h7.pin(falter=1.0)
    b7.run(GH * 1.1)
    c((b7.hive.get("notes", {}).get(h7.nid) or {}).get("falter", 0) == 1, "a second reading that disagrees is noted")
    c(b7.hive["ledger"][h7.nid].get("sus") is True, "and marked in her entry")

    # near and far agree
    fa, fb = ctx.beds(2)
    for x in (fa, fb):
        x.fill("rested", n=4, out=True)
    fa.far(40.0, steps=1)
    fb.far(40.0, steps=40)
    near("one far step and forty agree on the phase", fa.dev["proc"]["ph"], fb.dev["proc"]["ph"], tol=1e-6)
    near("and on what her hand did", next(iter(fa.women.values())).med["strain"], next(iter(fb.women.values())).med["strain"], tol=1e-6)

    # fixed case (the fuzz, seed 3): halted a rounding short of the station with the ratchet locked - the phase is set on the tooth
    # while the wheel has no pace
    b8 = ctx.bed()
    h8 = b8.put("rested")
    b8.run(10.0)
    pr = b8.dev["proc"]
    pr.update(ph=1.0 - 1e-12, halt=True, halt_ph=1)
    b8.dev["st"]["lock"] = 1
    b8.run(3.0)
    c(b8.dev["proc"]["ph"] == 1.0 and h8.held, "a halt met by a rounding, the ratchet locked: it stands on the tooth (%r)" % (b8.dev["proc"]["ph"],))

    # spared by the floor: carried past a station, unread
    b9 = ctx.bed()
    h9 = b9.put("rested")
    b9.run(2.0)
    p9 = b9.k.place(b9.dev, h9.slot)
    was = (list(p9["dw"]), h9.med.get("strain", 0.0))
    b9.dev["proc"]["pt"] = b9.now - 20.0
    b9.k.ease(b9.H, b9.hive, b9.dev, h9.slot, h9.n, h9.ah, 20.0, b9.now)
    c(p9["dw"] == was[0] and h9.med.get("strain", 0.0) == was[1] and p9["p"] > 2.0, "while the floor spares her the wheel reads nothing of her (%.2f swings on)" % p9["p"])

    words = CAR.AT + tuple("%s gate" % w for w in CAR.GATE_LABEL.values())
    c(max(map(len, words)) <= 12, "what the map of the six plates says fits its cells (%s)" % (max(words, key=len),))
    c(len(CM._modes("carousel")) >= 6, "her modes are registered (%d)" % len(CM._modes("carousel")))
    c(CAR.gate_of("orrery") == "blood" and CAR.gate_of("shelfward") == "ward", "the gates lead where the halls lie")
    return ctx.results
