"""Twin Yoke (WP-D2.1): what is the Yoke's alone (docs/hollow-kinds/yoke.md): one beam, two women, one rule."""

GH = 50.0
OFF = {"carry": 0.0, "rest": 0.0, "defy": 0.0}


def _bond(bed, a, b, w):
    """A tie of weight w between the two."""
    from sentient.hollow import social
    for _ in range(40):
        t = social.tie(bed.H, a.nid, b.nid)
        if t >= w - 1e-6:
            break
        social.bond(bed.H, a.nid, b.nid, min(0.1, w - t), bed.now)
    return social.tie(bed.H, a.nid, b.nid)


def _pair(ctx, flags_a=None, flags_b=None, tie=None, tone=1.0, **kw):
    bed = ctx.bed(**dict({"mind": False}, **kw))
    a, b = bed.fill("rested")
    if tie:
        _bond(bed, a, b, tie)
    a.set(tone=tone)
    b.set(tone=tone)
    a.pin(**dict(OFF, **(flags_a or {})))
    b.pin(**dict(OFF, **(flags_b or {})))
    bed.run(2.0)                                    # (the beam finds its stroke)
    return bed, a, b


def _hour(bed, a, b, secs=GH):
    s0, w0 = (a.med.get("strain", 0.0), b.med.get("strain", 0.0)), bed.made("water")
    bed.run(secs)
    return a.med["strain"] - s0[0], b.med["strain"] - s0[1], bed.made("water") - w0


def _notes(bed, nid):
    return (bed.hive.get("notes") or {}).get(nid) or {}


def _raise_beam(bed, her, t):
    """What makes the beam stand still, and go again: a hand's lock."""
    if t < 1.0:
        bed.act("level")


def _alone(bed, her, t):
    if t < 1.0:
        bed.put("rested")
    elif 4.0 <= t < 5.0:
        o = [x for x in bed.dev["occ"] if x and x != her.nid]
        if o:
            bed.D.release(bed.H.s.npcs.active[o[0]], "freed")


def _joined(bed, her, t):
    if 2.0 <= t < 3.0 and None in bed.dev["occ"]:
        bed.put("rested")


def _with(**flags):
    def go(bed, her, t):
        if None in bed.dev["occ"]:
            bed.put("rested").pin(**dict(OFF, **flags))
    return go


def _parted(bed, her, t):
    if None in bed.dev["occ"]:
        bed.put("rested")
    bed.dev["proc"]["defy"] = {"pair": list(bed.dev["occ"]), "s": 60.0, "shift": 0, "parted": 1.0}


def _tired_pair(bed, her, t):
    if None in bed.dev["occ"]:
        bed.put("rested").set(energy=0.3, strain=0.45)
        her.set(energy=0.9)


def _worn_out(bed, her, t):
    if None in bed.dev["occ"]:
        bed.put("rested").set(energy=0.25, strain=0.5)
        her.set(energy=0.22, strain=0.5)


def _sworn(bed, her, t):
    if None in bed.dev["occ"]:
        bed.put("rested").pin(**dict(OFF, defy=1.0))
    her.set(anger=1.0, fear=0.2, energy=0.9)


def _both_level(bed, her, t):
    if None in bed.dev["occ"]:
        bed.put("rested")
    bed.act("level")


def _whole(bed):
    """Whom the Cantor yokes: women the hive has on file, who love each other.  (The row's rates are a whole beam's at a full
    bond.  Not REACH["woman"]: with it the runner's G4 cannot make a man, Bed.woman sets his sex a second time.)"""
    own = bed.woman

    def woman(who="rested", **over):
        her = own(who, **over)
        bed.hive.setdefault("ledger", {}).setdefault(her.nid, {"t": bed.now})
        for o in list(bed.women.values()):
            if o is not her:
                _bond(bed, her, o, 1.0)
        return her
    bed.woman = woman


REACH = {
    "bed": _whole,
    "verb:both": _both_level,
    "lock": _raise_beam, "alone": _alone, "joined": _joined, "parted": _parted, "carried": _with(carry=1.0),
    "dry": lambda bed, her, t: (bed.put("rested") if None in bed.dev["occ"] else bed.act("foul") if t > 2.0 else None),
    "drink": lambda bed, her, t: bed.act("drink", slot=her.slot),
    "carry": _tired_pair, "rest": _worn_out, "defy": _sworn, "answer": _with(), "lift": _with(),
}


def checks(ctx):
    from sentient.hollow import alloc, cantor, economy as ECO, social
    near, check = ctx.near, ctx.check
    # ---- the water: 8 a beam x (0.7 + 0.3 bond) x (0.7 + 0.3 tone)
    for tie, tone in ((None, 1.0), (0.8, 1.0), (0.8, 0.4)):
        bed, a, b = _pair(ctx, tie=tie, tone=tone)
        bond = max(social.tie(bed.H, a.nid, b.nid), 0.0)
        tn = (a.med["tone"] + b.med["tone"]) / 2
        near("water of one beam in an hour, bond %.2f, tone %.2f" % (bond, tn), _hour(bed, a, b)[2], 8.0 * (0.7 + 0.3 * bond) * (0.7 + 0.3 * tn), rel=0.03)
    # ---- the carry: hers x 1.5, the other's x 0.5, and not a drop more water
    base = _hour(*_pair(ctx))
    got = _hour(*_pair(ctx, {"carry": 1.0}))
    near("lifting costs strain a game hour", base[0], 0.05, rel=0.03)
    near("she who carries: her strain x", got[0] / base[0], 1.5, rel=0.03)
    near("she who is carried: her strain x", got[1] / base[1], 0.5, rel=0.03)
    near("a carry makes no more water: x", got[2] / base[2], 1.0, rel=0.02)
    # ---- one refuses: half a stroke; both: nothing, and no strain
    whole = _hour(*_pair(ctx))[2]
    near("one who rests: the water x", _hour(*_pair(ctx, {"rest": 1.0}))[2] / whole, 0.5, rel=0.03)
    one, both = _hour(*_pair(ctx, {"defy": 1.0})), _hour(*_pair(ctx, {"defy": 1.0}, {"defy": 1.0}))
    near("one of them refuses: the water x", one[2] / base[2], 0.5, rel=0.03)
    check(both[2] < 0.05 and both[0] < 0.002, "both refuse: the beam stands level (water %.3f, strain %.4f)" % (both[2], both[0]))
    # ---- both rest: level for half a game hour, then the pivot swings on
    bed, a, b = _pair(ctx, {"rest": 1.0}, {"rest": 1.0})
    lv = bed.dev["st"]["lock"]
    bed.run(0.6 * GH)
    check(lv == 1 and bed.dev["st"]["lock"] == 0, "both rest: the beam locks level, and goes on half an hour later")
    # ---- alone, or worn: level for both
    bed = ctx.bed(mind=False)
    a = bed.put("rested")
    bed.run(GH)
    check(bed.dev["st"]["lock"] == 1 and a.med.get("strain", 0.0) < 0.01 and bed.made("water") == 0, "one woman never carries the beam alone")
    bed, a, b = _pair(ctx)
    a.set(energy=0.08)
    s0 = b.med["strain"]
    bed.run(20)
    check(bed.dev["st"]["lock"] == 1 and abs(b.med["strain"] - s0) < 0.003, "one of them worn out: the beam locks level for both")
    # ---- the player's care: the dial, the bars, the lock
    bed, a, b = _pair(ctx)
    check(bed.act("level").ok and bed.dev["st"]["lock"] == 1 and _hour(bed, a, b, 40.0)[0] < 0.001, "a hand locks it level: no strain")
    check(bed.act("free", slot=a.slot).ok and not a.held and b.held, "at a level beam one can be let go, and the other stays unburdened")
    s0 = b.med["strain"]
    bed.run(60)
    check(b.med["strain"] - s0 < 0.001, "she who stays behind lifts nothing alone")
    # ---- the valve: dry until a Wright clears it; never the player's hand
    bed, a, b = _pair(ctx)
    check(bed.act("foul").ok and not ECO.running(bed.dev), "the check valve fouled: the pump stops")
    dry = _hour(bed, a, b, 40.0)
    check(dry[2] < 0.2 and dry[0] < 0.002 and bed.dev["st"]["vlv"] == 1, "it lifts nothing and strains nobody while fouled (%.3f)" % dry[2])
    check(not bed.k.restart(bed.H, bed.hive, bed.dev, "p"), "the player's hand cannot clear it")
    check(bed.do("restart") and ECO.running(bed.dev) and bed.dev["st"]["vlv"] == 0, "a Wright clears it, and it runs")
    # ---- the counter's cam (a pins lock): every row two pins off its own, no two alike, none nearly bare
    bed, a, b = _pair(ctx)
    rows = bed.k.pins(bed.H, bed.hive, bed.dev, "counter")
    grid = [[(i + j) % 3 != 0 for j in range(6)] for i in range(3)]
    grid = [g if sum(x != y for x, y in zip(g, o)) >= 2 else [not x for x in o] for g, o in zip(grid, rows)]
    for x in (a, b):
        bed.hive["ledger"][x.nid] = {"t": bed.now}
    check(not bed.act("miscount", arg=rows).ok and bed.act("miscount", arg=grid).ok, "the counter's cam takes a new pattern, and refuses its own")
    check(all(bed.hive["ledger"][x.nid]["t"] == 0 for x in (a, b)), "the counter set wrong: what the hive has on file of the two is out of date")
    # ---- a pair that refuses for an hour is parted, and never yoked together again; nothing harsher
    bed, a, b = _pair(ctx, {"defy": 1.0}, {"defy": 1.0}, tie=0.8)
    ends = a.ah["end_t"], b.ah["end_t"]
    bed.run(1.1 * GH)
    d = bed.dev["proc"].get("defy") or {}
    check(d.get("pair") == [a.nid, b.nid] and d.get("s", 0) >= GH, "their hour of refusal is reported (%.0f s)" % d.get("s", 0))
    cantor.parted(bed.H, bed.hive, a.nid, b.nid, bed.now)            # (what cantor._plan_pairs does with the report)
    who = [{"nid": x.nid, "notes": _notes(bed, x.nid)} for x in (a, b)]
    check(not alloc.paired_ok(*who), "parted by the Cantor, they are never yoked together again (%s)" % who)
    check(all(x.ah is None or x.dev is not bed.dev or x.ah["end_t"] <= e for x, e in zip((a, b), ends)), "a parting never lengthens her stay")
    _edges(ctx)
    return ctx.results


def _gone(ctx, ends=None, **kw):
    """The pair out of the world (ends: the clock hours their sessions have left)."""
    bed, a, b = _pair(ctx, **kw)
    for x, h in zip((a, b), ends or ()):
        x.ah["end_t"] = x.sm["taken"]["end_t"] = bed.now + h * GH
    for x in (a, b):
        x.unpin()
        bed.leave(x)
    return bed, a, b


def _edges(ctx):
    """What a pass at the middle of a shift never meets: a fainted woman, two different ends, the dial out of the world, a
    partner nobody sees, junk in a save, the readings."""
    import copy
    from sentient.core import errors
    near, check, k = ctx.near, ctx.check, None
    # ---- out cold: it waits, says so, and nobody pours water into her
    bed, a, b = _pair(ctx)
    a.set(sedation=0.95, thirst=0.4)
    bed.run(2.0)
    k = bed.k
    got = _hour(bed, a, b, 40.0)
    v = k.vals(bed.H, bed.hive, bed.dev, a.slot, a.n, a.sm)
    check(a.body.unconscious and max(got) < 0.001, "one of them out cold: the beam stands level, no strain, no water (%.3f %.3f %.3f)" % got)
    check(v["who"] == "out cold" and "fainted" in v["state"], "the panel says so (%s, %s)" % (v["who"], v["state"]))
    t0 = a.body.thirst
    drink = next(x for x in k.controls.verbs if x.v == "drink")
    asks = lambda **vals: drink.when(type("C", (), {"v": vals}))
    check(asks(occ=1, awake=False) and not asks(occ=1, awake=True) and v["awake"] is False, "the offer itself asks whether she is awake")
    check(not bed.act("drink", slot=a.slot).ok and k.do_drink(bed.H, bed.hive, bed.dev, a.slot, None, "p", None) and a.body.thirst >= t0,
          "no water for a woman who cannot swallow it: not offered, and refused behind the offer")
    check(bed.act("drink", slot=b.slot).ok, "the other one, awake, is given hers")
    bed.leave(a)
    bed.run(GH)
    check(bed.dev["st"]["lock"] == 1, "out of the world she stays as she left: the beam waits")
    # ---- spared by the floor: its own word
    bed, a, b = _pair(ctx)
    a.set(blood_loss=0.36)
    bed.run(3.0)
    check(k._going(bed.dev, bed.now) == (0.0, "eased"), "the floor spares one of them: the beam says it is sparing her, not that she is worn (%s)" % (k._going(bed.dev, bed.now),))
    # ---- one session over, the other not: out of the world as in it, whatever the step
    out = []
    for steps in (1, 3, 400):
        bed, a, b = _gone(ctx, (2.0, 7.9))
        s0 = a.med["strain"], b.med["strain"]
        bed.hive.setdefault("moves", []).append({"id": a.nid, "eta": 1e18})      # (her move is under way: she stands there still)
        bed.far(6 * GH, steps=steps)
        out.append((a.med["strain"] - s0[0], b.med["strain"] - s0[1]))
    near("her hours over, out of the world: her partner lifts no longer than she did", out[0][1], out[0][0], rel=0.01)
    check(max(max(o) for o in out) - min(min(o) for o in out) < 0.001 and k._going(bed.dev, bed.now)[1] == "over", "the same in 1, 3 and 400 steps (%s)" % out)
    # ---- the dial eased: near and far tire alike
    bed, a, b = _pair(ctx)
    check(bed.act("dial", arg=["bias", 0.4]).ok, "the bias turns down")
    end = []
    for far in (False, True):
        bed, a, b = _pair(ctx, {"carry": 0.1, "rest": 0.05, "defy": 0.05}, {"carry": 0.1, "rest": 0.05, "defy": 0.05})
        bed.act("dial", arg=["bias", 0.4])
        for x in (a, b):
            x.set(energy=0.72)
            x.ah["end_t"] = x.sm["taken"]["end_t"] = bed.now + 9 * GH
        bed.run(1.0)
        if far:
            bed.leave(a)
            bed.leave(b)
        w0 = bed.made("water")
        bed.run(7.5 * GH, every=10.0)
        end.append(bed.made("water") - w0)
    near("with the bias eased, a shift out of the world lifts what one in it does", end[1], end[0], rel=0.03)
    # (small steps mend a wrong forecast of when she is worn by themselves: only one long step shows it.  bed.far keeps no
    # ledger: the water is what eco_units answers the settle, 8 a beam and hour, step by step; they are worn inside the shift)
    end = []
    for steps in (1, 400):
        bed, a, b = _pair(ctx)
        bed.act("dial", arg=["bias", 0.4])
        for x in (a, b):
            x.set(energy=0.4)
            x.unpin()
            x.ah["end_t"] = x.sm["taken"]["end_t"] = bed.now + 20 * GH
        bed.run(1.0)
        bed.leave(a)
        bed.leave(b)
        s0, water = a.med["strain"], 0.0
        for _ in range(steps):
            bed.far(7.5 * GH / steps)
            water += 8 * 7.5 / steps * k.eco_units(bed.hive, bed.dev, "water", [{"med": a.med}, {"med": b.med}])
        end.append((a.med["strain"] - s0, water))
    check(k._going(bed.dev, bed.now)[1] == "worn" and min(min(e) for e in end) > 0.01, "a long shift at an eased bias: they lift, and are worn before it ends (%s)" % (end,))
    near("the same shift in one step and in 400: her strain", end[0][0], end[1][0], rel=0.01)
    near("the same shift in one step and in 400: the water", end[0][1], end[1][1], rel=0.01)
    # ---- what the water of a stroke hangs on: the bias, their mean tone, their bond (the module's head states the rule)
    def lifted(bias=1.0, tone=1.0, bond=0.0):
        bed, a, b = _pair(ctx)
        bed.act("dial", arg=["bias", bias])
        bed.run(2.0)
        pr = bed.dev["proc"]
        pr["em"], pr["bond"] = 0.8, bond
        return k.eco_units(bed.hive, bed.dev, "water", [{"med": {"tone": tone}}, {"med": {"tone": 1.0}}])
    one = lifted()
    near("a stroke of 0.8, no bond, firm arms: its water", one, 0.8 * 0.7, rel=0.001)
    near("the bias at 0.4: the same stroke lifts 0.7 of it", lifted(bias=0.4), one * (0.5 + 0.5 * 0.4), rel=0.001)
    near("one of them slack at 0.5: less by their mean", lifted(tone=0.5), one * (0.7 + 0.3 * 0.75), rel=0.001)
    near("a full bond: more", lifted(bond=1.0), one / 0.7, rel=0.001)
    # ---- the player's care is real wherever it is read: the bias at 0.4 in her strain, her wear and the panel's own rates
    got = {}
    for bias in (1.0, 0.4):
        bed, a, b = _pair(ctx)
        bed.act("dial", arg=["bias", bias])
        bed.run(2.0)
        v = k.vals(bed.H, bed.hive, bed.dev, a.slot, a.n, a.sm)
        near("bias %.1f: the water on the panel is what the settle books" % bias, v["water"],
             8 * k.eco_units(bed.hive, bed.dev, "water", [{"med": a.med}, {"med": b.med}]), tol=0.006)
        ex = k.exposure(bed.H, bed.hive, bed.dev, a.slot, a.n, a.sm)
        s1 = _hour(bed, a, b)[0]
        near("bias %.1f: the strain the panel foretells for an hour is what the hour does" % bias, ex["strain"], s1, rel=0.03)
        bed.leave(a)                                 # (her last moments out of the world, which no work() of the beam has counted)
        t, nid = bed.now + 10.0, a.nid
        bed.H.s.clock.t = t
        k.bg(bed.H, bed.hive, bed.dev, a.slot, nid, bed.H.s.npcs.index[nid], 10.0, t)
        got[bias] = s1, ex["energy"], bed.dev["proc"]["s"][a.slot]["w"]
    for i, what in enumerate(("an hour's strain", "the energy the panel foretells", "her wear in the last moments nobody counted")):
        check(got[1.0][i] > 0.001, "%s at the full bias is more than nothing (%.4f)" % (what, got[1.0][i]))
        near("the bias at 0.4: %s x" % what, got[0.4][i] / max(got[1.0][i], 1e-9), 0.4, rel=0.03)
    # ---- a partner nobody sees tires all the same
    bed, a, b = _pair(ctx)
    b.unpin()
    bed.leave(b)
    bed.run(6 * GH)
    v = k.vals(bed.H, bed.hive, bed.dev, a.slot, a.n, a.sm)
    shown = 1.0 - v["ptired"]
    bed.come(b)
    bed.run(1.0)
    near("her energy as the panel and her partner read it while she was away", shown, b.body.energy, tol=0.03)
    # ---- the readings: her arms, the hive's thirst
    bed, a, b = _pair(ctx)
    a.set(frac="l_forearm")
    v = k.vals(bed.H, bed.hive, bed.dev, a.slot, a.n, a.sm)["bones"]
    check(v["l_forearm"].get("frac") and "knit" not in v["l_forearm"] and v["r_forearm"] == {"knit": 1.0}, "a broken forearm reads broken")
    bed.leave(a)
    check(k.vals(bed.H, bed.hive, bed.dev, a.slot, None, a.sm)["bones"] == {}, "nothing is claimed of the bones of a woman out of the world")
    bed = ctx.bed(mind=False, nominal=False)
    bed.act("foul")
    for _ in range(30):
        w = bed.woman("rested")
        w.sm["taken"] = dict(w.rec["taken"], stage="penned")
        bed.leave(w)
        bed.hive.setdefault("captives", []).append(w.nid)
    bed.eco["water_u"], bed.eco["line"]["water"] = 30.0, 0.5
    bed.run(2 * GH, every=10.0)
    pts = dict(map(tuple, k.vals(bed.H, bed.hive, bed.dev, None, None, None)["dry"]["pts"]))
    bed.run(6 * GH, every=10.0)
    near("'if every beam stood still', six hours on", pts[6], bed.eco["line"]["water"], tol=0.015)
    # ---- a robbed socket is dark for a game day, and the model is told
    bed = ctx.bed(mind=False)
    bed.run(1.0)
    c0 = bed.dev["st"]["cell"]
    ok = bed.act("lamp").ok
    c1, again = bed.dev["st"]["cell"], bed.act("lamp").ok
    bed.run(23.5 * GH, every=25.0)
    c2 = bed.dev["st"]["cell"]
    bed.run(GH, every=25.0)
    check((c0, ok, c1, again, c2, bed.dev["st"]["cell"]) == (0, True, 1, False, 1, 0), "the light taken from a socket: st.cell says so at once, for a game day (%s)" % ((c0, ok, c1, again, c2, bed.dev["st"]["cell"]),))
    check("f.occ" not in ctx.js("kind").replace("(by her place: f.occ is", ""), "the bars ask who is at their own end, never who is first in the list")
    # ---- junk in a save heals
    bad, rep = [], errors.report
    errors.report = lambda what, *a, **kw: bad.append(what)
    try:
        for j in (None, 5, [], {"s": None}, {"s": 5}, {"s": [None, 5]}, {"s": [{"nid": "w0"}]}, {"s": [{"en": "x", "far": 3}, {}], "defy": 5, "hand_to": "x"}):
            for key in ("proc", "st"):
                bed, a, b = _pair(ctx)
                bed.dev[key] = copy.deepcopy(j)
                try:
                    bed.run(5.0)
                    bed.leave(b)
                    bed.run(30.0)
                    ok = bed.panel(slot=0).vals and bed.dev["st"]["sr"] > 10
                except Exception as e:
                    ok = bad.append("%s = %r: %r" % (key, j, e))
                if not ok:
                    bad.append("%s = %r: not rocking again" % (key, j))
    finally:
        errors.report = rep
    check(not bad, "junk in the save of its state or its process heals at the next beat (%s)" % sorted(set(bad))[:4])


def world(ctx, w):
    st = w.dev["st"]
    ctx.check(set(st) >= {"sr", "lock", "car", "cis", "vlv", "bias", "cell"}, "the beam publishes its state in the real hive")
