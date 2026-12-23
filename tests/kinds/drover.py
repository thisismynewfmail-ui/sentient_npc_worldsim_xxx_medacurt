"""What is the Drover's Ring's alone (plan.md WP-D3.6; economy_minds.md R3 `drover`; audit F4): walking gives tone and the bar gives it
faster, the slowest sets the pace, a stumble stops the boom, three who sit stop the round, daylight gives hope, a slower round never keeps
her longer, and the way out is ratchet, pin, cuff."""
import copy
import math

from sentient.core import errors
from sentient.hollow import dev_drover as DR

GH = 50.0


def _weary(bed, her, t):
    her.set(energy=0.3, tone=0.2)
    p = bed.k.place(bed.dev, her.slot)
    p["trip"] = max(p["trip"], 0.98)


def _three(bed, her, t):
    while len([o for o in bed.dev["occ"] if o]) < 3:
        bed.put("rested")
    for nid in bed.dev["occ"]:
        n = bed.H.s.npcs.active.get(nid) if nid else None
        if n is not None:
            n.d["ahold"]["sit"] = 1.0


def _day(bed, her, t):
    _sky(bed, 1.0)


def _verb_all(bed, her, t):
    """The hub stands locked and its pin is drawn: the sigil's way is open then."""
    bed.act("lock")
    bed.act("pin")


def _mirrored(bed):
    """The runner's women are ones the index knows the strength of (taken.energy, as put_record would mirror it: needs.md).  One nobody has
    seen and the index says nothing of is walked as the weakest the gate lets in: the kind's own checks prove that."""
    put = bed.put

    def put_known(*a, **kw):
        her = put(*a, **kw)
        if her.n is None:
            her.sm["taken"]["energy"] = her.rec["body"]["energy"]
        return her
    bed.put = put_known


REACH = {"bed": _mirrored, "stumble": _weary, "stall": _three, "daylight": _day, "slump": lambda bed, her, t: her.set(energy=0.22, tone=0.1), "verb:all": _verb_all}


def _sky(bed, v):
    """The stand-in session's sun."""
    bed.H.s.clock.daylight = lambda: v


def _boom(dev):
    return dev["st"]["w"] * DR.R_WALK


def checks(ctx):
    # ---- tone, plain and at the bar, and the count of her laps
    bed = ctx.bed(mind=False)
    a, b = bed.put("rested", tone=0.4), bed.put("rested", tone=0.4)
    bed.k.place(bed.dev, b.slot)["bar"] = True
    bed.run(GH)
    ctx.near("a game hour on the track gives tone", a.med["tone"] - 0.4, 0.08, rel=0.06)
    ctx.near("a game hour at the padded bar gives more", b.med["tone"] - 0.4, 0.10, rel=0.06)
    ctx.near("the boom's speed is the lever's", _boom(bed.dev), 0.9, rel=0.01)
    ctx.near("her laps are the metres she walked", bed.k.look(bed.dev, a.slot)["lap"] * math.tau * DR.R_WALK, 0.9 * GH, rel=0.06)
    ctx.near("at 0.7 the bar gives no more than the walk", DR.walk_tone(0.7, 1.0, True, 1.0), 0.78, tol=1e-9)

    # ---- the slowest sets the pace, and no faster when she is gone
    bed = ctx.bed(mind=False)
    strong, weak = bed.put("rested", energy=0.9), bed.put("rested", energy=0.45)
    bed.run(10)
    v = _boom(bed.dev)
    ctx.near("the round goes at its slowest walker's own pace", v, DR.own_pace(weak.body.energy), rel=0.02)
    bed.let_out(weak, "freed")
    bed.run(10)
    ctx.check(_boom(bed.dev) <= v + 0.01, "with the slowest freed the others go no faster for it (%.2f, was %.2f)" % (_boom(bed.dev), v))

    # ---- a voice from outside the round: her head comes up (the runner sees only words a tick returns, not the player's)
    b2 = ctx.bed()
    w = b2.put("rested")
    b2.run(2)
    said = b2.act("speak", w.slot)
    b2.run(2)
    rt = getattr(w.n, "ahold_rt", None) or {}
    ctx.check(said and rt.get("cm") == "look" and rt.get("mode") == "watch", "spoken to, she looks up (%s, held as %s)" % (rt.get("cm"), rt.get("mode")))

    # ---- where they stand
    ps = [bed.k.body_at(bed.dev, i)[0] for i in range(6)]
    c = bed.k.centre(bed.dev)
    path = bed.dev.get("path") or []
    ctx.check(all(abs(math.hypot(p[0] - c[0], p[2] - c[2]) - 4.0) < 1e-6 for p in ps) and
              all(any(abs(p[0] - q[0] - 0.5) < 1.01 and abs(p[2] - q[2] - 0.5) < 1.01 for q in path) for p in ps),
              "every walker is on the hall's own track, 4 m from the ring's middle (%d cells of it)" % len(path))

    # ---- a stumble: the clutch slips, the boom stops, starts again; the second brings the bar
    bed = ctx.bed(mind=False)
    x, y = bed.put("rested", energy=0.45), bed.put("rested")
    bed.run(5)
    for turn in (1, 2):
        bed.k.place(bed.dev, x.slot)["trip"] = 0.9999
        bed.run(1)
        ctx.check(bed.dev["st"]["slip"] == turn and bed.k.pull(bed.H, bed.dev, x.slot, 0.0) > DR.SLIP_KG,
                  "stumble %d: the clutch slips at over 15 kg (%.1f)" % (turn, bed.k.pull(bed.H, bed.dev, x.slot, 0.0)))
        bed.run(2)
        slow = _boom(bed.dev)
        bed.run(9)
        ctx.check(slow < 0.3 < _boom(bed.dev), "and the boom stands and starts again (%.2f, then %.2f m/s)" % (slow, _boom(bed.dev)))
    ctx.check(bool(bed.dev["st"]["sup"] >> x.slot & 1) and not bed.dev["st"]["sup"] >> y.slot & 1, "after the second stumble the bar comes down for her alone")

    # ---- sitting: she stays where she sat, gains nothing; three stop the round; up again when her own arm comes by
    bed = ctx.bed(mind=False)
    w = [bed.put("rested", tone=0.4) for _ in range(4)]
    bed.run(6)
    w[0].pin(sit=1.0)
    bed.run(2)
    at, tone = list(w[0].ah["at"]), w[0].med["tone"]
    bed.run(8)
    ctx.check(w[0].ah["at"] == at and w[0].med["tone"] <= tone and _boom(bed.dev) > 0.8, "one sits: she stays where she sat, gains nothing, and the others walk on")
    w[1].pin(sit=1.0)
    w[2].pin(sit=1.0)
    bed.run(12)
    t3 = w[3].med["tone"]
    bed.run(10)
    ctx.check(bed.dev["st"]["w"] == 0.0 and w[3].med["tone"] <= t3, "three sit and the round stops: no tone for anybody")
    for q in w[:3]:
        q.unpin()
        q.set(sit=0.0)
    bed.run(60)
    ctx.check(not bed.dev["st"]["sat"] and bed.dev["st"]["rest"] == [None] * 6 and _boom(bed.dev) > 0.8, "when they will, they get up as their own arms come by, and the round goes on")

    # ---- torque
    bed = ctx.bed(mind=False)
    bed.fill("rested")
    bed.line("torque", 0.0)
    bed.run(12)
    ctx.check(bed.dev["st"]["w"] == 0.0, "no torque in the line shaft: the round stands")

    # ---- daylight
    hope = []
    for sky in (0.0, 1.0):
        bed = ctx.bed()
        _sky(bed, sky)
        her = bed.put("calm")
        cm = {"hope": 0.5}
        her.ah["sky_seen"] = her.ah["sky_hope"] = True
        c0 = {"tired": 0.0, "held_d": 0.0}
        for _ in range(50):
            bed.k.feel(bed.H, her.n, her.ah, {}, cm, c0, bed.now, 1.0)
        hope.append(cm["hope"] - 0.5)
    ctx.near("a game hour of open sky gives hope; of night, none (%.4f)" % hope[0], hope[1] - hope[0], 0.02 * bed.k.sky(bed.H, bed.dev), rel=0.02)

    # ---- F4: whatever slows the round never keeps her longer
    for verb, arg in (("dial", ["pace", 0.3]), ("ease", None), ("lock", None), ("bar", None)):
        bed = ctx.bed(mind=False)
        q = [bed.put("rested", tone=0.6) for _ in range(2)]
        bed.run(5)
        e0 = [x.ah.get("end_t") for x in q]
        done = bed.act(verb, None if verb in ("dial", "lock") else q[0].slot, arg)
        e1 = [x.ah.get("end_t") for x in q]
        ctx.check(done.ok and all(j <= i for i, j in zip(e0, e1)), "%s (%s): no end later than it was (%s -> %s)" % (verb, done.code, e0, e1))
        if verb == "dial":
            fin = bed.now + GH * (0.9 - q[0].med["tone"]) / 0.08
            ctx.near("the slowed round lets her go when the hive's pace would have", q[0].ah["end_t"], min(fin, e0[0]), tol=0.2)

    _leaving(ctx)
    _able(ctx)
    _far(ctx)
    _junk(ctx)
    _early(ctx)
    _strikes(ctx)
    _readings(ctx)

    # ---- the way out
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(3)
    ctx.check(bed.act("free", her.slot).code == "not offered" and bed.act("pin").code == "not offered", "the cuff waits for the pin, the pin for the ratchet")
    ok = [bed.act("lock").ok, bed.act("pin").ok, bed.act("free", her.slot).ok]
    ctx.check(all(ok) and not any(bed.dev["occ"]), "ratchet, pin, cuff: she is out (%s)" % ok)

    # ---- a Wright's hand makes the round whole again, never the player's
    ep = [bed.dev.get("locks", {}).get(k, 0) for k in ("shutter", "cuff")]
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, "player"), "the player cannot start the round")
    ok = bed.k.restart(bed.H, bed.hive, bed.dev, "hive")
    pr = bed.dev["proc"]
    ctx.check(ok and not pr.get("locked") and not pr.get("pin") and [bed.dev["locks"].get(k, 0) for k in ("shutter", "cuff")] == [e + 1 for e in ep],
              "started again: ratchet up, pin in, both locks keyed afresh (%s)" % bed.dev.get("locks"))
    ctx.check(ctx.field("distressing") is False, "walking is not counted among the distressing procedures (audit D8)")
    return ctx.results


def _leaving(ctx):
    """Whoever leaves, and whenever, the others are walked at the pace they were asked for: never at what a halt had left of it."""
    for wait in (0.0, 1.5, 2.9):
        bed = ctx.bed(mind=False)
        q = [bed.put("rested", energy=0.95, tone=0.4) for _ in range(3)]
        bed.run(8)
        bed.k.place(bed.dev, q[1].slot)["trip"] = 5.0
        bed.dev["proc"]["slip_t"] = bed.now                          # (a stumble's halt)
        bed.run(wait)
        slow = _boom(bed.dev)
        bed.let_out(q[0], "freed")
        bed.run(12)
        ctx.near("one leaves %.1f s into a halt, the boom at %.2f m/s: the others walk on at the lever's pace" % (wait, slow), _boom(bed.dev), 0.9, rel=0.02)
    bed = ctx.bed(mind=False)
    q = [bed.put("rested", tone=0.3) for _ in range(6)]
    for i, x in enumerate(q):
        x.ah["end_t"] = x.sm["taken"]["end_t"] = bed.now + 8.0 + 5.0 * i
    bed.run(70, hive="full")
    ctx.check(not any(bed.dev["occ"]) and "vmax" not in bed.dev["proc"], "a shift ends in the world: an empty ring holds nobody back (%s)" % bed.dev["proc"].get("vmax"))
    bed.away()
    q = [bed.put("rested", out=True, tone=0.3) for _ in range(6)]
    bed.run(GH, hive="full")
    ctx.check(min(x.sm["med"]["tone"] for x in q) > 0.34, "and the next, put in while nobody looked, is walked (%s)" % [round(x.sm["med"]["tone"], 3) for x in q])


def _able(ctx):
    """Nobody is walked who cannot walk: out cold or on a broken leg she sits at once; hurt legs set the pace as tired ones do."""
    bed = ctx.bed(mind=False)
    x, y = bed.put("rested", tone=0.4), bed.put("rested", tone=0.4)
    bed.run(5)
    x.pin(sedation=0.95)
    x.body.unconscious = True
    bed.run(3)
    t = x.med["tone"]
    bed.run(10)
    word = bed.panel(slot=x.slot, tab="held").vals.get("word")
    ctx.check(x.body.unconscious and bed.dev["st"]["sat"] >> x.slot & 1 and x.med["tone"] == t and "fainted" in str(word) and _boom(bed.dev) > 0.8,
              "out cold she sits on the kerb, gains nothing, and the others walk on (%s)" % word)
    x.unpin()
    x.set(sedation=0.0)
    bed.run(60)
    ctx.check(not x.body.unconscious and not bed.dev["st"]["sat"], "awake again she gets up as her own arm comes by")

    bed = ctx.bed(mind=False)
    x, y = bed.put("rested", tone=0.4, frac="l_shin"), bed.put("rested", tone=0.4)
    bed.run(6)
    p = bed.panel(slot=x.slot, tab="held")
    ctx.check(bed.dev["st"]["sat"] >> x.slot & 1 and x.med["tone"] == 0.4 and p.vals["legs"]["l_shin"].get("frac") and not p.vals["legs"]["r_shin"].get("frac")
              and "broken" in p.vals["word"], "a broken shin is never walked on, and the panel shows which (%s; %s)" % (p.vals["legs"]["l_shin"], p.vals["word"]))
    bed = ctx.bed(mind=False)
    x, y = bed.put("rested"), bed.put("rested")
    for part in ("l_shin", "r_shin", "l_foot", "r_foot"):
        x.body.parts[part]["hp"] = x.body.parts[part]["max"] * 0.4
    bed.run(8)
    p = bed.k.look(bed.dev, x.slot)
    ctx.near("hurt legs set the pace of the round", _boom(bed.dev), DR.own_pace(p["e"], p["leg"]), rel=0.03)
    ctx.check(p["leg"] < 0.8 and _boom(bed.dev) < 0.85, "and it is a slower one (%.2f m/s, legs %.2f)" % (_boom(bed.dev), p["leg"]))


def _far(ctx):
    """The same hours near and far, for women who start tired: tone, energy, who sits; one long step or many."""
    near, far = ctx.bed(mind=False), ctx.bed(mind=False)
    ns, fs = [[b.put("rested", energy=0.6 + 0.1 * i, tone=0.4) for i in range(3)] for b in (near, far)]
    for x in ns:
        x.pin(sit=0.15)
    near.run(1)
    far.run(1)
    for x in fs:
        far.leave(x)
    near.run(3 * GH)
    far.far(3 * GH)
    for x, y in zip(ns, fs):
        a, b = x.med["tone"], y.sm["med"]["tone"]
        far.come(y)
        far._bodies(0.05)
        ctx.near("three hours from energy %.1f: her tone far away is what it is near" % (0.6 + 0.1 * x.slot), b - 0.4, a - 0.4, rel=0.06)
        ctx.near("and so is the strength she has left", y.body.energy, x.body.energy, tol=0.015)
    seen = []
    for steps in (1, 200):
        bed = ctx.bed(mind=False)
        bed.away()
        q = [bed.put("rested", out=True, tone=0.4) for _ in range(4)]
        bed.k.meet(bed.H, bed.dev)
        for i, x in enumerate(q):
            bed.k.place(bed.dev, x.slot)["e"] = 0.3 + 0.1 * i
        bed.far(4 * GH, steps=steps)
        seen.append([x.sm["med"]["tone"] for x in q] + [bed.dev["st"]["a"]])
    ctx.check(all(abs(a - b) < 0.01 for a, b in zip(*seen)), "women who sit down one after another: one step of four hours is two hundred (%s)" % [
        round(a - b, 4) for a, b in zip(*seen)])
    bed = ctx.bed(mind=False)
    bed.away()
    x = bed.put("rested", out=True, energy=0.42, tone=0.3)
    bed.far(2.0)
    ctx.check(bed.k.speed(bed.hive, bed.dev) <= DR.own_pace(0.42), "a tired woman nobody has seen is not walked over her own pace (%.2f m/s, hers %.2f)" % (
        bed.k.speed(bed.hive, bed.dev), DR.own_pace(0.42)))


def _junk(ctx):
    """Junk in a save heals at the first beat and stops nothing."""
    was, seen = errors.report, []
    errors.report = lambda *a, **k: seen.append(a)
    bad = []
    try:
        cases = ({"s": None}, {"s": {}}, {"s": [None, 1, "x"]}, {"s": [{}]}, {"s": [{"rest": "huh", "e": "no", "lap": None, "trip": "q", "owe": None, "fit": []}]},
                     {"s": [dict(DR.FRESH, e=float("nan"), rest=["will"], leg=-3, lap="far", loose=None)]}, {"slip_t": 1e300, "slipper": 99},
                     {"vmax": 0.001, "halt_t": [], "stall_r": "x"})
        for junk, look in [(j, k) for j in cases for k in (False, True)]:         # (a beat first, or a panel opened before it)
            junk = copy.deepcopy(junk)
            bed = ctx.bed(mind=False)
            x, y = bed.put("rested"), bed.put("rested")
            bed.leave(y)
            bed.run(1)
            for p, her in zip(junk.get("s") or (), (x, y)):
                if type(p) is dict:
                    p["nid"] = her.nid                               # (hers, and garbled: not simply somebody new)
            bed.dev["proc"] = dict(s=bed.dev["proc"]["s"], **junk) if "s" not in junk else junk
            if look:
                bed.panel(slot=x.slot, tab="held")
            bed.run(12)
            if seen or not _boom(bed.dev) > 0.6:
                bad.append((junk, len(seen), _boom(bed.dev)))
                seen.clear()
    finally:
        errors.report = was
    ctx.check(not bad, "a garbled record heals at the first beat: nothing raised, the round goes on (%s)" % bad)


def _early(ctx):
    """A hand is quicker than the ring's own beat: what the player does for a woman put in unseen a moment ago lasts."""
    for verb, key in (("ease", "rest"), ("bar", "bar"), ("salve", "loose")):
        bed = ctx.bed(mind=False)
        bed.away()
        x = bed.put("rested", out=True, energy=0.9, tone=0.3)
        undone = sum(DR.P.MONOTONE.values())
        ok = bed.act(verb, x.slot).ok and sum(DR.P.MONOTONE.values()) == undone      # (nor may her record's beginning read as a slower round)
        was = bed.k.look(bed.dev, x.slot)[key]
        bed.far(1.0)
        now = bed.k.look(bed.dev, x.slot)[key]
        ctx.check(ok and was and now and (now == was or verb == "salve"), "%s, pressed before the ring has seen her, still holds after its beat (%s, then %s)" % (verb, was, now))


def _strikes(ctx):
    """One strike is one: a third woman who gets up and sits down again and again is noted once in her stay."""
    bed = ctx.bed(mind=False)
    q = [bed.put("rested") for _ in range(4)]
    for x in q[:2]:
        x.pin(sit=1.0)
    for i in range(64):
        q[2].pin(sit=float(i % 2))
        bed.run(2)
    n = [((bed.hive.get("notes") or {}).get(x.nid) or {}).get("strike", 0) for x in q]
    logs = [x.events.count("stall") for x in q]
    ctx.check(n == [1, 1, 1, 0] and max(logs) <= 2, "a third who sits down thirty times in two minutes is one strike (%s noted, told %s times)" % (n, logs))


def _readings(ctx):
    """What the panel says is so: no promise past her session's end, and the words beside the pull are the pull's."""
    bed = ctx.bed(mind=False)
    x = bed.put("rested", tone=0.41, energy=0.95)
    bed.run(8)
    p = bed.panel(slot=x.slot, tab="held")
    end = DR.T.held_words(x.ah["end_t"] - bed.now)
    ctx.check(p.vals["count"]["left"] == end, "she is let off at her session's end when her tone would take longer (%s; %s)" % (p.vals["count"]["left"], end))
    ctx.check(p.vals["pull"] >= 4.0 and "slack" not in p.vals["word"], "a cord that pulls %.1f kg is not called slack (%s)" % (p.vals["pull"], p.vals["word"]))
    bed.act("dial", None, ["pace", 0.3])
    bed.run(12)
    p = bed.panel(slot=x.slot, tab="held")
    ctx.check((p.vals["pull"] < 4.0) == ("slack" in p.vals["word"]), "nor one that hangs taut (%.1f kg: %s)" % (p.vals["pull"], p.vals["word"]))
    shut = (bed.dev["st"]["louvre"], bed.k.sky(bed.H, bed.dev))
    bed.k.do_louvre(bed.H, bed.hive, bed.dev, None, None, None, None)
    bed.run(1)
    ctx.check(shut[0] == 0 and bed.dev["st"]["louvre"] == 1 and (bed.k.sky(bed.H, bed.dev) > shut[1] or not shut[1]), "the open shutters are published, so that they are seen")
    gel = bed.stock("gel")
    bed.k.place(bed.dev, x.slot)["trip"] = 0.5
    ok, r = bed.act("salve", x.slot).ok, bed.k.look(bed.dev, x.slot)
    a, b = dict(r, trip=0.0, e=0.5), dict(r, trip=0.0, e=0.5, loose=0.0)
    for q in (a, b):
        bed.k.gather(q, x.med, DR.own_pace(0.5), 10.0)
    ctx.check(ok and r["trip"] == 0.0 and a["trip"] < 0.6 * b["trip"] and bed.stock("gel") == gel, "her feet eased, a stumble starts afresh and gathers at half the speed; nothing of the hive's is spent")


def world(ctx, w):
    ctx.check(w.dev["st"].get("w", 0.0) >= 0.0 and len(w.dev["st"].get("rest") or ()) == 6, "the ring's state is whole in the real hive")
