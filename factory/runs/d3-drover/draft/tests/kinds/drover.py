"""What is the Drover's Ring's alone (plan.md WP-D3.6; economy_minds.md R3 `drover`; audit F4): walking gives tone and the bar gives it
faster, the slowest sets the pace, a stumble stops the boom, three who sit stop the round, daylight gives hope, a slower round never keeps
her longer, and the way out is ratchet, pin, cuff."""
import math

from sentient.hollow import dev_drover as DR

GH = 50.0


def _weary(bed, her, t):
    her.set(energy=0.3, tone=0.2)
    bed.k.place(bed.dev, her.slot)["trip"] = 0.98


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


REACH = {"stumble": _weary, "stall": _three, "daylight": _day, "slump": lambda bed, her, t: her.set(energy=0.22, tone=0.1), "verb:all": _verb_all}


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


def world(ctx, w):
    ctx.check(w.dev["st"].get("w", 0.0) >= 0.0 and len(w.dev["st"].get("rest") or ()) == 6, "the ring's state is whole in the real hive")
