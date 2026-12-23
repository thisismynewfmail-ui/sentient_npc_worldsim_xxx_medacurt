"""Calling Carillon (WP-D3.4): what is the Carillon's alone (plan.md 4, `carillon`; docs/hollow-kinds/carillon.md).

A hushed woman who knows the pattern gets up for it and an unhushed one does not; wedged, scrambled or muffled it calls
nobody and the Keepers lead by hand; the peal carries its strokes; what the hush teaches is learned there and fades."""
from sentient.hollow import alien_actions as AA
from sentient.hollow import dev_carillon as DC
from sentient.hollow import economy as ECO
from sentient.hollow import panel_math as PM


def _wedge(bed, her, t):
    if t > 1 and not bed.dev["st"].get("wedge"):
        bed.act("spindle")
        bed.act("wedge")


REACH = {
    "hollow_peal": lambda bed, her, t: bed.k.play(bed.H, bed.hive, bed.dev, "work", bed.unit("keeper")),
    "verb:wedge": _wedge,
}


def _order(bed, her, to, call="call"):
    """The Cantor's order for her, to be called for (cantor.py: hall or "call")."""
    o = {"id": her.nid, "to": to["id"], "why": "work", "t": bed.now, "prio": 1, "fb": [], "after": None, "call": call, "legs": None}
    bed.hive.setdefault("orders", []).append(o)
    return o


def _calm(her, hush, calls):
    her.med.update(hush=hush, calls=dict(calls))
    her.set(fear=0.0)


def checks(ctx):
    drum(ctx)
    walks(ctx)
    silences(ctx)
    teaching(ctx)
    hands(ctx)
    return ctx.results


def drum(ctx):
    bed = ctx.bed()
    hive = bed.hive
    rows = DC.rows_of(hive)
    apart = min(sum(a != b for a, b in zip(rows[p], rows[q])) for p in rows for q in rows if p < q)
    ctx.check(apart >= 2 and all(2 <= sum(r) <= 4 for r in rows.values()),
              "the score-drum's seven rows have 2 to 4 pins each, any two at least two pins apart (%d)" % apart)
    ctx.check(DC.rows_of(dict(hive)) == rows and bed.k.pins(bed.H, hive, bed.dev, "drum") == [rows[p] for p in DC.PATTERNS[:3]],
              "a hive's score is its own for ever, and the lock shows its three busiest rows")
    seqs = {p: DC.seq_of(hive, p) for p in DC.PATTERNS}
    ctx.check(all(4 <= len(s) <= 12 and all(0 <= t < 16 for t in s) for s in seqs.values()), "each pattern strikes 4 to 12 of the sixteen tubes")
    ctx.check(len({tuple(s) for s in seqs.values()}) == 7, "no two patterns sound the same")
    day = DC.rounds_between(hive, 0.0, ctx.DAY)
    kinds = [p for _, p in DC.rounds(hive)]
    ctx.check("station" not in kinds and "ring" not in kinds and len(day) == 3 * len(kinds),
              "its day rings %s each shift: nothing calls to a place this hive does not have" % ", ".join(kinds))
    ctx.check(PM.pins_ok([rows[p] for p in DC.PATTERNS[:3]], _scramble(rows)), "a scrambled drum exists that the lock accepts")


def _scramble(rows):
    """An answer the pins lock takes, found the way a player would: other rows, each two pins from its own."""
    out = []
    for p in DC.PATTERNS[:3]:
        for bits in range(64):
            r = [bool(bits >> j & 1) for j in range(6)]
            if sum(r) == 3 and r not in out and sum(a != b for a, b in zip(r, rows[p])) >= 2:
                out.append(r)
                break
    return out


def walks(ctx):
    bed = ctx.bed(others=("cradle", "loom"))
    loom, keeper = bed.other("loom"), bed.unit("keeper")
    deep, awake, untaught = bed.woman("calm"), bed.woman("calm"), bed.woman("calm")
    _calm(deep, 0.9, {"work": 0.8})
    _calm(awake, 0.2, {"work": 0.8})
    _calm(untaught, 0.9, {"work": 0.1})
    for w in (deep, awake, untaught):
        _order(bed, w, loom)
    got = {n: DC.answer_of(bed.H, bed.hive, w.nid, "work") for n, w in (("deep", deep), ("awake", awake), ("untaught", untaught))}
    ctx.check(got["deep"] > DC.ANSWER and got["awake"] == 0.0 and got["untaught"] == 0.0,
              "the hushed woman who knows it answers (%.2f); under hush 0.35 (%.2f) or a strength of 0.3 (%.2f) nobody does"
              % (got["deep"], got["awake"], got["untaught"]))
    bed.line("sap", 0.8)
    bed.free("sap")
    before, n0 = bed.line("sap"), len(bed.fx("hollow_peal"))
    ok = bed.k.play(bed.H, bed.hive, bed.dev, "work", keeper)
    fx = bed.fx("hollow_peal")[n0:]
    ctx.check(ok and len(fx) == 1 and fx[0]["seq"] == DC.seq_of(bed.hive, "work") and fx[0]["pat"] == "work" and
              abs(fx[0]["pos"][1] - bed.dev["peal"][1]) < 0.01,
              "a Keeper asks for `work`: hollow_peal carries its %d strokes from the ring overhead" % len(DC.seq_of(bed.hive, "work")))
    ctx.check(bed.dev["proc"]["last"]["n"] == 1 and bed.dev["proc"]["n_called"] == 1, "one of the three gets up for it")
    ctx.near("the grille lifted for her costs the sap line", before - bed.line("sap"), 0.002, tol=1e-6)
    ctx.check(all(o["call"] for o in bed.hive["orders"]), "the orders keep their call while the bells can be heard")
    ctx.check(bed.k.play(bed.H, bed.hive, bed.dev, "work", bed.H.s.player.id) is False and
              bed.k.play(bed.H, bed.hive, bed.dev, "work", None) is False and
              not any(v in ("play", "call") for v in bed.k.verbs), "no hand but the hive's own can play a call, and no control offers one")
    rec = {}
    bed.k.amb(bed.H, bed.hive, bed.dev, rec, bed.now)
    ctx.check(rec["bell"]["pat"] == "work" and rec["bell"]["hall"] == "bell_well" and rec["bell"]["t"] == round(bed.now, 1),
              "the bells go into what the deck hears")
    # she walks herself (castes v2's action, when it is in the game)
    act = getattr(AA, "HollowCalled", None)
    if act is not None and hasattr(AA, "call_answer"):
        ctx.check(AA.call_answer(deep.n, "work") > DC.ANSWER and AA.call_answer(awake.n, "work") == 0.0,
                  "castes v2 reads the same two women the same way")


def silences(ctx):
    bed = ctx.bed(others=("loom",))
    her = bed.woman("calm")
    _calm(her, 0.9, {"work": 0.9})
    o = _order(bed, her, bed.other("loom"))
    bed.line("sap", 0.1)
    ctx.check(bed.k.play(bed.H, bed.hive, bed.dev, "work", bed.unit("keeper")) is False and o["call"] is None,
              "with the sap line under 0.25 no grille lifts: she is led by hand")
    for name, stop in (("wedged", _by_wedge), ("spindle caught", _by_spindle), ("in the dark", _by_dark), ("at an alarm of 0.4", _by_alarm),
                       ("scrambled", _by_pins), ("muffled", _by_sinew)):
        bed = ctx.bed(others=("loom",))
        her = bed.woman("calm")
        _calm(her, 0.9, {"work": 0.9})
        o = _order(bed, her, bed.other("loom"))
        stop(bed)
        fed = [dict(x) for x in bed.hive.get("orders") or () if x is not o]
        rang = bed.k.play(bed.H, bed.hive, bed.dev, "work", bed.unit("keeper"))
        ctx.check(rang is False and o["call"] is None and o in bed.hive["orders"] and bed.dev["proc"].get("n_called", 0) == 0,
                  "%s: nobody is called, and her order stays for a Keeper to lead her by hand" % name)
        ctx.check(fed == [dict(x) for x in bed.hive.get("orders") or () if x is not o], "%s: nothing else the hive does is touched" % name)
    bed = ctx.bed(others=("loom",))
    o = _order(bed, bed.woman("calm"), bed.other("loom"))
    _by_wedge(bed)
    o["call"] = "call"                                   # (the Cantor's next decision, before it has seen the wedge)
    bed.far(30.0)
    ctx.check(o["call"] is None, "an order given to a wedged Carillon goes to a Keeper within half a minute")
    n0 = bed.dev["st"]["call"]
    bed.far(ctx.DAY, steps=4)
    ctx.check(bed.dev["st"]["call"] == n0, "a wedged Carillon rings no round of its day")


def _by_wedge(bed):
    bed.act("spindle")
    got = bed.act("wedge")
    assert got.ok, got


def _by_spindle(bed):
    assert bed.act("spindle").ok


def _by_dark(bed):
    bed.bank(0.0)
    bed.band("failed")


def _by_alarm(bed):
    bed.hive["alarm"] = 0.45


def _by_pins(bed):
    got = bed.act("pins", arg=_scramble(DC.rows_of(bed.hive)))
    assert got.ok, got
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    assert bed.dev["st"]["scr"] == 1


def _by_sinew(bed):
    seq = DC.seq_of(bed.hive, "work")
    for t in dict.fromkeys(seq):
        assert bed.act("muffle", arg=t).ok
        if DC.garbled(bed.hive, bed.dev, "work", bed.now):
            break


def teaching(ctx):
    bed = ctx.bed(others=("cradle",), mind=False)
    cradle = bed.other("cradle")
    her = bed.put("rested", dev=cradle)
    away = bed.woman("rested")
    away.med["calls"] = {"work": 0.6}
    t0 = bed.dev["proc"].get("t", bed.now)
    bed.far(ctx.DAY, steps=48)
    c = her.med.get("calls") or {}
    heard = sum(min(t + DC.EAR_H * ctx.GH, t0 + ctx.DAY) - t for t, p in DC.rounds_between(bed.hive, t0, t0 + ctx.DAY) if p == "work")
    ctx.near("a day in the hush teaches `work` 0.04 for each hour it hangs in the air", c.get("work", 0.0), 0.04 * heard / ctx.GH, tol=0.03)
    ctx.near("a day out of it takes 0.15 away", away.med["calls"]["work"], 0.45, tol=0.005)
    ctx.check("ring" not in c and "station" not in c, "nobody learns a pattern that never rings here (%s)" % ", ".join(sorted(c)))
    days, hush, known = 0.0, 0.0, 0.0
    while DC.answer(min(1.0, hush), min(1.0, known)) <= DC.ANSWER and days < 9:
        days, hush, known = days + 0.25, hush + 0.24, known + 0.04 * 3 * DC.EAR_H / 4
    ctx.check(0.5 <= days <= 3.0, "somebody at peace could be called after %.2f days in a cradle: too long a rest makes the feet go" % days)
    two = ctx.beds(2, others=("cradle",), mind=False)
    for b in two:
        b.w = b.put("rested", dev=b.other("cradle"), out=True)
    t0 = two[0].now
    two[0].k.work(two[0].H, two[0].hive, two[0].dev, 1200.0, t0 + 1200.0)
    for i in range(1200):
        two[1].k.work(two[1].H, two[1].hive, two[1].dev, 1.0, t0 + i + 1.0)
    a, b = (x.w.med.get("calls") or {} for x in two)
    ctx.check(a and set(a) == set(b) and all(abs(a[p] - b[p]) < 0.01 for p in a) and two[0].dev["st"]["call"] == two[1].dev["st"]["call"],
              "one step of a day and 1200 of a second teach and ring the same (%d rounds)" % two[0].dev["st"]["call"])


def hands(ctx):
    bed = ctx.bed()
    _by_wedge(bed)
    ctx.check(not ECO.running(bed.dev) and "restart" in bed.open_chores(), "the wedge stops it and opens the Wright's work")
    ctx.check(bed.do("restart") and not bed.dev["st"]["wedge"] and ECO.running(bed.dev), "a Wright draws the wedge out and it swings again")
    bed.act("muffle", arg=3)
    ctx.check(bed.dev["st"]["muf"] == 8 and "tune" in bed.open_chores() and bed.do("tune") and bed.dev["st"]["muf"] == 0,
              "a muffled chime is a Wright's to cut free")
    bed.act("spindle")
    ctx.check(DC.silent(bed.hive, bed.dev, bed.now) == "locked" and DC.silent(bed.hive, bed.dev, bed.now + DC.SPIN_S + 1) is None,
              "the drum pulls its spindle out of the catch in a minute")
    _by_pins(bed)
    ctx.check(DC.garbled(bed.hive, bed.dev, "sleep", bed.now) and not DC.garbled(bed.hive, bed.dev, "sleep", bed.now + 24 * ctx.GH + 1),
              "a scrambled drum rings as noise for a day, then its own pins are back")


def world(ctx, w):
    n0 = w.dev["st"].get("call", 0)
    ctx.check(w.k.play(w.H, w.hive, w.dev, "work", "hive") and w.dev["st"]["call"] == n0 + 1, "in the real hive it rings when the hive asks")
