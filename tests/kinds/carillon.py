"""Calling Carillon (WP-D3.4): what is the Carillon's alone (plan.md 4, `carillon`; docs/hollow-kinds/carillon.md).

A hushed woman who knows the pattern gets up for it and an unhushed one does not; nobody is counted who cannot get up;
wedged, scrambled or muffled it calls nobody and the Keepers lead by hand; the peal carries its strokes; what the hush
teaches is learned there and fades, faster once she is free; the panel promises nobody who will not come."""
import json
import os
import shutil
import subprocess
import tempfile
import time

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


def _shelved(bed):
    """A woman held within hearing: on the Carillon's own deck (a cradle stands in for a shelf)."""
    her = bed.put("calm", dev=bed.device("cradle"))
    her.n.pos[:] = [float(x) for x in bed.dev["stand"]]
    return her


def _calm(her, hush, calls):
    her.med.update(hush=hush, calls=dict(calls))
    her.set(fear=0.0)


def checks(ctx):
    drum(ctx)
    walks(ctx)
    reach(ctx)
    promises(ctx)
    free(ctx)
    silences(ctx)
    teaching(ctx)
    hands(ctx)
    seen(ctx)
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
    bed.dev["st"]["clue"] = 0                             # (as the row founds it)
    bed.k.work(bed.H, hive, bed.dev, 1.0, bed.now)
    clue = bed.dev["st"]["clue"]
    ctx.check(isinstance(clue, dict) and len(clue.get("drum") or ()) > 0, "a new Carillon's drum wears its pins though nobody has opened its panel (%s)" % (clue,))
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
    deep, awake, untaught = _shelved(bed), _shelved(bed), _shelved(bed)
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


def reach(ctx):
    bed = ctx.bed(others=("loom",))
    loom, keeper = bed.other("loom"), bed.unit("keeper")
    bed.line("sap", 0.9)
    bed.free("sap")
    who = {}
    for name in ("in her niche", "claimed", "asleep", "below", "loose", "out", "failing"):
        w = who[name] = bed.woman("calm") if name == "loose" else _shelved(bed)
        w.n.pos[:] = [float(x) for x in bed.dev["stand"]]
        _calm(w, 0.9, {"work": 0.9})
        o = _order(bed, w, loom)
        if name == "claimed":
            o.update(by=bed.woman("calm").nid, bt=bed.now)   # (somebody of this world: who, nobody asks)
        elif name == "asleep":
            w.n.body.unconscious = True
        elif name == "below":
            w.n.pos[1] -= 11.0
        elif name == "failing":
            o["why"] = "failing:blood"
    bed.leave(who["out"])
    up = [o["id"] for o in DC.those_up(bed.H, bed.hive, bed.dev, DC.orders_for(bed.H, bed.hive, "work"), "work", bed.now)]
    ctx.check(up == [who["in her niche"].nid], "of seven who know it only the one held here, awake and unclaimed can get up (%d)" % len(up))
    v = bed.k.vals(bed.H, bed.hive, bed.dev, None, None, None)
    says = v["nx_n"]
    # (and the woman who stands in for the claiming Keeper, loose in the hall)
    want = {"in her niche": "walks", "claimed": "led", "asleep": "out cold", "below": "too far", "loose": "loose", "out": "not here", "failing": "carried"}
    ctx.check(sorted(c["go"] for c in v["cond"]) == sorted([*want.values(), "loose"]) and v["mv_work"] == "1",
              "the list says of each what keeps her, and the count by pattern is of her alone (%s, %s)" % (sorted(c["go"] for c in v["cond"]), v["mv_work"]))
    bed.hive["orders"], kept = [], bed.hive["orders"]
    bed.H.s.clock.t += 1.5
    v = bed.k.vals(bed.H, bed.hive, bed.dev, None, None, None)
    ctx.check(sorted(c["go"] for c in v["cond"]) == sorted(["walks"] * 3 + ["out cold", "too far", "loose", "loose", "not here"]) and v["mv_work"] == "3",
              "with no orders given: asleep, below, loose or out of the world, nobody is promised (%s)" % v["mv_work"])
    bed.hive["orders"] = kept
    bed.H.s.clock.t -= 1.5
    odd = [(h, k, x, y) for h in (0.2, 0.34, 0.35, 0.5, 0.75, 1.0) for k in (0.0, 0.29, 0.3, 0.45, 0.6, 0.8, 1.0) for x in (0.0, 0.4) for y in (0.0, 0.5)
           if (DC.answer(h, k, x, y) > DC.ANSWER) != (k > DC.enough(h, x, y))]
    ctx.check(not odd, "the panel's count of who would walk goes by the same rule as her feet (%s)" % odd[:3])
    before = bed.line("sap")
    ctx.check(bed.k.play(bed.H, bed.hive, bed.dev, "work", keeper) and bed.dev["proc"]["last"]["n"] == 1 and says == "1",
              "the peal counts her alone, and the panel had promised just her (%s)" % says)
    ctx.near("and the sap line pays for her grille alone", before - bed.line("sap"), DC.SAP, tol=1e-6)


def promises(ctx):
    """What the panel says would happen is what happens."""
    bed = ctx.bed(others=("loom",))
    vals = lambda: bed.k.vals(bed.H, bed.hive, bed.dev, None, None, None)     # noqa: E731
    women = [_shelved(bed) for _ in range(3)]
    for w in women:
        _calm(w, 0.9, {p: 0.9 for p in DC.CALLING})
    v = vals()
    ctx.check(v["nx_n"] == "none: a round" and v["train"]["e"]["walk"] == 0 and v["mv_work"] == "3",
              "before a round it promises nobody (three would walk if it called)")
    at = DC.next_round(bed.hive, bed.now)[0]
    bed.far(at - bed.now + 26.0)
    v = vals()
    ctx.check(v["la_how"] == "clear" and v["la_n"] == "0" and v["n_called"] == "0", "the round rang and moved nobody")
    for w in women:
        _calm(w, 0.9, {p: 0.9 for p in DC.CALLING})
        _order(bed, w, bed.other("loom"))
    bed.line("sap", 0.9)
    ctx.check(vals()["nx_n"] == "3" and vals()["train"]["e"]["walk"] > 0 and vals()["cond"][0]["go"] == "walks", "an order for three: three would get up")
    lean(ctx)
    _by_pins(bed)
    for o in bed.hive["orders"]:
        o["call"] = "call"                               # (the Cantor's next decision, before the drum has turned again)
    v = vals()
    ctx.check(v["nx_n"] == "none: noise" and v["train"]["e"]["walk"] == 0 and v["striker"] == "noise" and "noise" in v["word"] and
              all(c["go"] == "stays" for c in v["cond"]) and all(v["mv_" + p] == "0" for p in DC.CALLING),
              "the drum scrambled: it promises nobody anywhere on the panel")
    bed = ctx.bed()
    v = vals()
    ctx.check(all(len(c) <= 2 for c in v["chimes"]) and v["order"].split() == [str(t + 1) for t in DC.seq_of(bed.hive, DC.next_round(bed.hive, bed.now)[1])],
              "the chimes go by their numbers, and the strokes stand in their order (%s)" % v["order"])
    bed.act("muffle", arg=4)
    ctx.check(vals()["chimes"][4] == "-", "a bound chime is a dash")
    # its cost with a full hive
    bed = ctx.bed(mind=False)
    for i in range(120):
        w = bed.woman("calm")
        w.med.update(hush=(i % 10) / 10.0, calls={p: ((i * 7 + j) % 10) / 10.0 for j, p in enumerate(DC.CALLING)})
    asked, was = [0], DC.enough

    def count(*a):
        asked[0] += 1
        return was(*a)
    DC.enough = count
    try:
        t = time.process_time()
        for k in range(100):                             # (twenty seconds of an open panel: five readings each)
            bed.H.s.clock.t += 0.2
            vals()
        took = (time.process_time() - t) / 100
    finally:
        DC.enough = was
    deep = sum(1 for i in range(120) if (i % 10) / 10.0 >= DC.HUSH_MIN)
    ctx.check(asked[0] <= 21 * deep and took < 0.001,
              "an open panel asks a full hive once a second, not five times (%d times in 20 s; %.2f ms a reading)" % (asked[0] // deep, took * 1000))


def lean(ctx):
    """The sap line at the grilles' mark: a hair over it and a hair under it, the panel's promise is what the peal does."""
    for sap, n in ((0.26, 3), (0.24, 0), (0.0, 0)):
        bed = ctx.bed(others=("loom",))
        for _ in range(3):
            w = _shelved(bed)
            _calm(w, 0.9, {p: 0.9 for p in DC.CALLING})
            _order(bed, w, bed.other("loom"))
        bed.line("sap", sap)
        v = bed.k.vals(bed.H, bed.hive, bed.dev, None, None, None)
        goes = "walks" if n else "stays"
        ok = v["nx_n"] == (str(n) if n else "none: no sap") and v["striker"] == ("ready" if n else "dry") and ("too low" in v["word"]) == (not n) and \
            all(v["mv_" + p] == str(n) for p in DC.CALLING) and all(c["go"] == goes for c in v["cond"]) and (v["train"]["e"]["walk"] > 0) == bool(n)
        rang = bed.k.play(bed.H, bed.hive, bed.dev, "work", bed.unit("keeper"))
        ctx.check(ok and rang == bool(n) and (bed.dev["proc"].get("last") or {}).get("n", 0) == n,
                  "with %.2f in the sap line the panel promises %d and the peal brings %d (%s, %s)" % (sap, n, n, v["nx_n"], v["striker"]))
    for o in bed.hive["orders"]:
        o["call"] = "call"                               # (the Cantor's next decision, before it has seen the line)
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    ctx.check(not any(o["call"] for o in bed.hive["orders"]), "on a dry line nobody waits for the bells: the orders go to Keepers at once")
    at, n0 = DC.next_round(bed.hive, bed.now)[0], bed.dev["st"]["call"]
    bed.free("sap")
    bed.far(at - bed.now + 26.0)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, None, None, None)
    ctx.check(v["nx_n"] == "none: a round" and v["striker"] == "dry" and "teach" in v["word"],
              "and before a round the lamp says that it calls nobody (%s)" % v["striker"])
    ctx.check(bed.dev["st"]["call"] > n0 and bed.dev["proc"]["last"]["ok"] and bed.dev["proc"]["last"]["t"] == round(at, 1), "its rounds ring clear all the same (%s, %d)" % (bed.dev["proc"]["last"], n0))


def free(ctx):
    """Out of the hive the bells wear off: a third a day from the hour she got away, whoever is looking."""
    bed = ctx.bed(mind=False)
    her, far = bed.woman("rested"), bed.woman("rested")
    for w in (her, far):
        w.med["calls"] = {"work": 0.9, "sleep": 0.3}
        bed.hive["captives"].remove(w.nid)
        w.n.d.pop("taken", None)
        w.n.d["was_taken"] = {"hive": bed.hive["id"], "back": bed.now, "why": "freed"}
    bed.far(ctx.DAY, steps=48)
    ctx.near("a day free takes 0.35 of what the bells taught her", her.med["calls"].get("work", 0.0), 0.55, tol=0.01)
    ctx.check("sleep" not in her.med["calls"], "what she knew least is gone already")
    bed.far(2 * ctx.DAY, steps=7)
    ctx.check(not her.med["calls"] and DC.answer_of(bed.H, bed.hive, her.nid, "work") == 0.0, "three days free: nothing of it is left in her")
    d = {"med": {"calls": {"work": 0.9}}, "was_taken": {"back": 0.0}, "taken": {"t": 1.0 * ctx.DAY}}
    DC.settle(d, 5.0 * ctx.DAY)
    DC.settle(d, 9.0 * ctx.DAY)
    ctx.near("taken again after a day it is a day she has forgotten, once", d["med"]["calls"]["work"], 0.55, tol=1e-6)
    junk = [None, {}, {"was_taken": 3, "med": {"calls": {"work": 1.0}}}, {"was_taken": {"back": "x"}, "med": {"calls": {"work": 1.0}}},
            {"was_taken": {"back": 1.0}, "med": {"calls": 4}}, {"was_taken": {"back": 1.0}, "med": None}]
    ctx.check(all(DC.settle(j, 1e6) is None for j in junk), "a damaged record is left as it is")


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
    assert bed.dev["st"]["scr"] & 1


def _by_sinew(bed):
    seq = DC.seq_of(bed.hive, "work")
    assert bed.act("muffle", arg=seq[0]).ok                 # (one is enough)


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
    wrong = []
    for t in range(DC.TUBES):
        bed.dev["st"]["muf"] = 0
        assert bed.act("muffle", arg=t).ok
        wrong += [(t, p) for p in DC.PATTERNS if DC.garbled(bed.hive, bed.dev, p, bed.now) != (t in DC.seq_of(bed.hive, p))]
    ctx.check(not wrong, "any one chime muffled makes noise of every pattern that strikes it, and of no other (%s)" % wrong[:4])
    bed.dev["st"]["muf"] = 0
    bed.act("spindle")
    told = [bed.dev["st"]["still"]]
    bed.far(DC.SPIN_S + 1.0)
    told.append(bed.dev["st"]["still"])
    bed.hive["alarm"] = 0.45
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    told.append(bed.dev["st"]["still"])
    bed.hive["alarm"] = 0.1
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    told.append(bed.dev["st"]["still"])
    ctx.check(told == [DC.CAUGHT, DC.FREE, DC.HUSHED, DC.FREE], "the browser is told of a caught spindle and of the alarm's stillness (%s)" % told)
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


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# the browser's half, run in node on a stand-in manager: the kind's own frames over a peal and every state a hand can bring about
SEEN = r"""
const M = await import(process.argv[2]), THREE = await import(process.argv[3]), K = M.default, out = {};
const tri = (g) => (g.index ? g.index.count : g.attributes.position.count) / 3;
const mat = {}, S = { g: {}, m: new Proxy({ mv: () => mat }, { get: (t, k) => t[k] || mat }) };
const D = { S, _nearGroup: () => 0, _farGeo: () => {}, _memb: (v, u) => u,
  _mesh: (g, m, dv) => { const o = new THREE.Object3D(); o.g = g; o.dv = dv; made.push(o); return o; },
  _inst: (g, m, dv, n) => { const o = new THREE.InstancedMesh(g, mat, n); o.g = g; o.setColorAt(0, new THREE.Color()); made.push(o); return o; } };
let made = [], dev, v, t = 0;
const DT = 1 / 60;
function fresh(st, pw = 1) { made = []; t = 0; dev = { u: {}, seed: 7, st, pw, pwK: 0.25 + 0.75 * pw, glowK: 0.25 + 0.75 * pw, ph: 0 }; v = { grp: 0 }; dev.vis = v; K.build(D, dev, v); }
function run(n, each) { for (let i = 0; i < n; i++) { t += DT; K.frame(D, dev, v, { dt: DT, t, full: true }); if (each) each(i); } }
const near = K.parts(1).base, far = K.parts(0.45).base, sum = (p) => Object.values(p).flat().reduce((a, g) => a + tri(g), 0);
const drawn = () => made.reduce((a, o) => a + (o.visible ? tri(o.g) * (o.isInstancedMesh ? o.count : 1) : 0), 0);
// 1. its triangles in the busiest state: every chime bound, every place of the three rows pinned; and struck all round with none bound
fresh({ wedge: 1, muf: 0xFFFF, scr: 1 + 2 * (2 ** 18 - 1), still: 0 }); run(60); out.bound = sum(near) + drawn();
fresh({ clue: { drum: [[1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1]] } }); let top = 0;
K.onFx(D, dev, v, { kind: 'hollow_peal', seq: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] }); run(420, () => { top = Math.max(top, drawn()); }); out.struck = sum(near) + top;
out.far = sum(far) + tri(S.g.carBoneFar) + tri(S.g.carBand) * v.bands.count; out.budget = K.budget.tris;
// 2. the pull's light over a peal: no jump while it can be seen, how often it starts, where it is as the hammer falls
fresh({}); run(30); K.onFx(D, dev, v, { kind: 'hollow_peal', seq: [0, 5, 10, 15, 3, 8, 1, 12] });
let f0 = v.pull.uFront, i0 = v.pull.uInner, k0 = 0; out.jumps = 0; out.starts = []; out.falls = []; out.step = 0;
run(300, (i) => { const f = v.pull.uFront, u = v.pull.uInner; if (Math.abs(f - f0) > 0.5 && i0 > 0.02) out.jumps++; if (u > 0.02 && i0 <= 0.02) out.starts.push(+t.toFixed(3)); out.step = Math.max(out.step, Math.abs(u - i0)); if (v.k > k0) { out.falls.push([v.k, +f.toFixed(2), +u.toFixed(2)]); k0 = v.k; } f0 = f; i0 = u; });
// (nor when a second peal, or a wedge, comes while a light is on its way)
fresh({}); run(30); f0 = v.pull.uFront; i0 = 0;
const seen = () => { const f = v.pull.uFront; if (Math.abs(f - f0) > 0.5 && i0 > 0.02) out.jumps++; f0 = f; i0 = v.pull.uInner; };
K.onFx(D, dev, v, { kind: 'hollow_peal', seq: [0, 5, 10, 15] }); run(26, seen); K.onFx(D, dev, v, { kind: 'hollow_peal', seq: [2, 4, 6] }); run(66, seen); dev.st = { wedge: 1 }; run(60, seen); dev.st = {}; run(60, seen);
out.collar = Math.max(...S.g.carNerve.attributes.aT.array);
// 3. a wedge two strokes into a peal: it stops there, the arm stays shut, the light stands dammed at the drum
fresh({}); run(30); K.onFx(D, dev, v, { kind: 'hollow_peal', seq: [0, 5, 10, 15, 3, 8, 1, 12] }); run(40); out.before = v.k; dev.st = { wedge: 1 }; run(120); const h = [...v.M[19].elements], d = v.s.drum; run(120);
out.wedged = { k: v.k, n: v.n, hand: Math.max(...h.map((x, i) => Math.abs(x - v.M[19].elements[i]))), drum: v.s.drum - d, wedge: v.M[20].elements[0], front: v.pull.uFront, lit: v.pull.uInner };
K.onFx(D, dev, v, { kind: 'hollow_peal', seq: [2, 4] }); run(60); out.wedged.after = v.n;
// 4. free, caught, hushed: how far the drum turns in ten seconds, how far it rocks, where the pawl is, how much the tubes sway
out.still = [0, 1, 2].map((still) => { fresh({ still }); run(400); let lo = 9e9, hi = -9e9, sway = 0; const a = v.s.dr, m = [...v.M[4].elements]; run(600, () => { lo = Math.min(lo, v.s.dr); hi = Math.max(hi, v.s.dr); sway = Math.max(sway, Math.abs(v.M[4].elements[14] - m[14])); }); return { turn: v.s.turn, rock: hi - lo, pawl: v.M[21].elements[6], sway, reach: Math.hypot(v.M[19].elements[12], v.M[19].elements[14] + 0.5) }; });
// (the alarm's one round is still struck to its end)
fresh({ still: 2 }); K.onFx(D, dev, v, { kind: 'hollow_peal', seq: [0, 1, 2] }); run(120); out.round = v.k;
// 5. scrambled: the three rows on the drum are the hand's, the loose pins out of line
fresh({ scr: 0, clue: { drum: [[1, 1, 1, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]] } }); run(200); const p = [...v.pins.instanceMatrix.array.slice(v.rows * 16)]; out.right = v.rows; const all = v.pins.count - v.rows;
dev.st = { ...dev.st, scr: 1 + 2 * 0b100000100001 }; run(400); const q = v.pins.instanceMatrix.array.slice(v.rows * 16), dr = v.s.dr;
out.hand = [...Array(v.rows).keys()].map((i) => [Math.round(((v.own[i * 2] / (Math.PI * 2) * 12) - 1) / 4), Math.round(v.own[i * 2 + 1] / 1.12 / 0.86 * 6 + 2.5)]);
out.thrown = 0; for (let i = 0; i < all; i++) { const u = Math.atan2(q[i * 16 + 14] - 0.08, q[i * 16 + 13] - 1.36), r = Math.hypot(q[i * 16 + 14] - 0.08, q[i * 16 + 13] - 1.36), up = [q[i * 16 + 4], q[i * 16 + 5], q[i * 16 + 6]], l = Math.hypot(...up), cos = (up[1] * Math.cos(u) + up[2] * Math.sin(u)) / l; if (r > 0.3 || cos < 0.95) out.thrown++; }
out.loose = all;
// 6. no power: nothing moves
fresh({}, 0); run(900); const z = v.M.map((m) => [...m.elements]).flat(); run(120); out.dark = Math.max(...v.M.map((m) => [...m.elements]).flat().map((x, i) => Math.abs(x - z[i])));
// (none of its signs has two marks side by side over it: on a round of bone that is a face)
out.eyes = 0; for (let seed = 1; seed < 40; seed++) { made = []; dev = { u: {}, seed, st: {}, pw: 1, pwK: 1, glowK: 1, ph: 0 }; v = { grp: 0 }; K.build(D, dev, v); for (let i = 0; i < v.bands.count; i++) { const k = Math.round(v.bands.instanceColor.array[i * 3] * 255); if (k > 215 || Math.floor(k / 36) === 3 || k % 6 === 3) out.eyes++; } }
// 7. the anchor's block (a metre cube) is inside the mound, near and far: from its middle line out through each point of its upper
// edges the black skin comes after the point
const hit = (gs, o, d) => { let far = -1; const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), p = new THREE.Vector3(), ray = new THREE.Ray(o, d);
  for (const g of gs) { const P = g.attributes.position, ix = g.index ? g.index.array : null, n = ix ? ix.length : P.count; for (let i = 0; i < n; i += 3) { a.fromBufferAttribute(P, ix ? ix[i] : i); b.fromBufferAttribute(P, ix ? ix[i + 1] : i + 1); c.fromBufferAttribute(P, ix ? ix[i + 2] : i + 2); if (ray.intersectTriangle(a, b, c, false, p)) far = Math.max(far, p.distanceTo(o)); } } return far; };
out.shows = [near, far].map((q) => { let worst = 9; for (const y of [0.3, 0.6, 0.8, 0.9, 0.995]) for (let e = 0; e < 4; e++) for (let k = -5; k <= 5; k++) { const w = k / 10, x = [w, 0.5, w, -0.5][e], z = [0.5, w, -0.5, w][e], l = Math.hypot(x, z); worst = Math.min(worst, hit(q.chitin, new THREE.Vector3(0, y, 0), new THREE.Vector3(x / l, 0, z / l)) - l); }
  for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) worst = Math.min(worst, hit(q.chitin, new THREE.Vector3(i / 8, 0.9, j / 8), new THREE.Vector3(0, 1, 0)) - 0.1); return +worst.toFixed(3); });
console.log(JSON.stringify(out));
"""


def _seen():
    """The kind's own frames (web/js/hollow/kind_carillon.js), run in node; None where there is no node."""
    node = shutil.which("node") or "/opt/node22/bin/node"
    if not os.path.exists(node):
        return None
    tmp = tempfile.mkdtemp(prefix="carillon_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js")
        for sub in ("", "hollow", "weapons", "android"):
            src, to = os.path.join(ROOT, "web", "js", sub), os.path.join(tmp, "js", sub)
            os.makedirs(to, exist_ok=True)
            for f in os.listdir(src):
                if f.endswith(".js"):
                    with open(os.path.join(src, f), encoding="utf-8") as a, open(os.path.join(to, f), "w", encoding="utf-8") as b:
                        b.write(a.read().replace("from 'three'", "from '%s'" % three))
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "seen.js"), "w", encoding="utf-8") as f:
            f.write(SEEN)
        p = subprocess.run([node, os.path.join(tmp, "seen.js"), "file://" + os.path.join(tmp, "js", "hollow", "kind_carillon.js"), three], capture_output=True, text=True, timeout=120)
        assert p.returncode == 0, p.stderr[-1500:]
        return json.loads(p.stdout.strip().splitlines()[-1])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def seen(ctx):
    """What the browser draws is what is so: the states a hand or the hive brings about, and the light rule of the pull."""
    o = _seen()
    if o is None:
        return
    ctx.check(max(o["bound"], o["struck"]) <= o["budget"] and o["far"] <= 0.4 * o["struck"],
              "its triangles hold with every chime bound and every row pinned (%d), and through a peal (%d; %d allowed), far %d" % (o["bound"], o["struck"], o["budget"], o["far"]))
    gaps = [b - a for a, b in zip(o["starts"], o["starts"][1:])]
    ctx.check(o["jumps"] == 0 and len(o["starts"]) == 4 and min(gaps) >= 0.5 and o["step"] <= 0.201,
              "the pull's light never jumps while it burns, and passes a point no more than twice a second (%s)" % o["starts"])
    there = [f for k, f, lit in o["falls"] if k % 2 == 0 and lit > 0.5]
    ctx.check(len(o["falls"]) == 8 and len(there) == 4 and all(abs(f - o["collar"]) < 0.45 for f in there),
              "it is at the collar as every second hammer falls, not after it (%s of %.2f m)" % (there, o["collar"]))
    w = o["wedged"]
    ctx.check(w["k"] == w["n"] == o["before"] == w["after"] and w["wedge"] > 0.95 and w["hand"] < 0.05 and abs(w["drum"]) < 0.01 and w["front"] < 0.6 < w["lit"] + 0.1,
              "a wedge ends the peal where it is, the arm stays shut and the pull's light stands at the drum (%s)" % w)
    free, caught, hushed = o["still"]
    ctx.check(free["rock"] > 0.1 and 0.03 < caught["rock"] < 0.12 and caught["turn"] == hushed["turn"] and abs(caught["pawl"]) < 0.1 < abs(free["pawl"]),
              "a caught spindle: the pawl is down in the teeth and the drum rocks against it, and gets nowhere (%s)" % caught)
    ctx.check(hushed["rock"] < 0.002 and hushed["sway"] < 0.1 * free["sway"] and hushed["reach"] < 0.6 * free["reach"] and o["round"] == 3,
              "the alarm's stillness: its one round is struck, then the drum stands, the arm folds, the tubes hang still (%s)" % hushed)
    ctx.check(o["right"] == 3 and o["hand"] == [[0, 0], [0, 5], [1, 5]] and o["thrown"] >= 0.8 * o["loose"] > 0,
              "a scrambled drum wears the rows the hand left, and its loose pins stand askew or lie in the trough (%d of %d)" % (o["thrown"], o["loose"]))
    ctx.check(min(o["shows"]) > 0.0, "the anchor's block is inside the mound, near and far (its nearest point %s m under the black)" % o["shows"])
    ctx.check(o["eyes"] == 0, "no sign on its bones is a face (%d)" % o["eyes"])
    ctx.check(o["dark"] < 0.001, "without power nothing in it moves (%.4f)" % o["dark"])
    bed = ctx.bed()
    rows = _scramble(DC.rows_of(bed.hive))
    bed.act("pins", arg=rows)
    flat = [bool(x) for r in rows for x in r]
    ctx.check(bed.dev["st"]["scr"] & 1 and [bool(bed.dev["st"]["scr"] >> i + 1 & 1) for i in range(len(flat))] == flat, "the browser is told the rows the hand left (st.scr)")


def world(ctx, w):
    n0 = w.dev["st"].get("call", 0)
    ctx.check(w.k.play(w.H, w.hive, w.dev, "work", "hive") and w.dev["st"]["call"] == n0 + 1, "in the real hive it rings when the hive asks")
