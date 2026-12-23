"""Mind's-Eye Lathe (WP-D6.4): what is the Lathe's alone - the drawing's rate, the tool a design wears, the flaw that surfaces
as a machine's fault days later (never a harm to anyone), the headache's bound, the rest, the shelf, the bent line."""
from sentient.hollow import growth as GR
from sentient.hollow import kindspec as KS
from sentient.hollow import panel as P


def _state(des=0.4, slate=1.0):
    """The slab half drawn, a slate waiting, a tool on the shelf: what most of the panel's verbs ask for."""
    def f(bed, her, t):
        bed.eco["study"]["designs_p"] = max(bed.eco["study"]["designs_p"], des)
        bed.dev.setdefault("tray", {})["designs"] = slate
        bed.dev.setdefault("proc", {}).update(ref=1.0, shelf=["compass"])
    return f


def _once(verb, slot=None):
    def f(bed, her, t):
        _state()(bed, her, t)
        if int(t) == 3:
            bed.act(verb, slot=slot)
    return f


def _done(bed, her, t):
    if int(t) == 2:
        bed.eco["study"]["designs_p"] = 0.9995


REACH = {
    "line": lambda bed, her, t: bed.eco["study"].update(designs_p=0.2495) if int(t) == 2 else None,
    "slate": _done, "rest": _once("rest"), "smear": _once("smear"), "dark": _once("root"),
    "design": lambda bed, her, t: her.set(fear=0.0, curiosity=0.8, curious=1.0, intellectual=0.9, anger=0.0),
    "flaw": lambda bed, her, t: (_state()(bed, her, t), her.set(fear=0.0, anger=0.9, willpower=1.0, courage=1.0, intellectual=1.0,
                                                               rebellious=1.0, curious=0.0)),
    "strain": lambda bed, her, t: (her.set(energy=0.3, strain=0.4, curious=0.0, intellectual=0.0, anger=0.0),
                                   bed.dev["proc"]["s"][0].update(ache=0.35)),
    "endure": lambda bed, her, t: her.set(fear=0.2, curious=0.0, intellectual=0.0, anger=0.0, curiosity=0.0, disciplined=1.0),
    "panic": lambda bed, her, t: her.set(fear=1.0, anxiety=1.0, courage=0.0, willpower=0.0),
    "despair": lambda bed, her, t: her.set(sadness=1.0, grief=1.0, fear=0.1, hope=0.0, days=20.0, curious=0.0, intellectual=0.0),
    "watch": lambda bed, her, t: bed.eco["study"].update(designs_p=0.2495) if int(t) == 2 else None,
    "verb:smear": _state(), "verb:bend": _state(), "verb:slate": _state(), "verb:tool": _state(),
    "verb:cool": lambda bed, her, t: bed.dev["proc"]["s"][0].update(ache=0.2),
}


def checks(ctx):
    GH = ctx.GH
    des = lambda b: b.eco["study"]["designs_p"]

    # the rate, and the tool a design wears
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    her.med["grade"] = {"mind": 0.9}
    bed.dev["proc"]["s"][0]["craft"] = 0.5
    bed.run(GH)
    want = 0.15 * (0.5 + 0.9) * (1.0 + 0.3 * 0.5)
    ctx.near("a design's share drawn in a game hour: 0.15 x (0.5 + mind) x (1 + 0.3 craft)", des(bed), want, rel=0.02)
    ctx.near("... and the same share of a stolen tool is worn", bed.used("tools"), des(bed), rel=0.03)
    ctx.near("an hour's headache", her.body.parts["head"]["pain"], 0.12, tol=0.006)
    bed.run(2.0 * GH)
    ctx.check(her.body.parts["head"]["pain"] <= 0.35 + 1e-6, "three hours leave her a headache of %.3f, never past 0.35" % her.body.parts["head"]["pain"])
    bed.run(GH)
    ctx.check(not her.held, "three game hours and the grace are all: she is let up")

    # no tool: nothing to draw from.  A Drone's tool on the shelf: drawn from it, the hoard left alone, worn out after one design
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.stock("tools", 0.0)
    bed.run(GH)
    d0, a0 = des(bed), her.body.parts["head"]["pain"]
    ctx.check(d0 < 0.01 and a0 < 0.02, "with no tool at all nothing is drawn (%.3f) and nothing aches (%.3f)" % (d0, a0))
    ctx.check("tools" in bed.open_chores(), "a bare shelf calls a Drone")
    ctx.check(not bed.do("tools"), "with none in the hoard the Drone has nothing to bring")
    bed.stock("tools", 1.0)
    done = bed.do("tools")
    bed.stock("tools", 0.0)
    bed.run(1)
    ctx.check(done and "tools" not in bed.open_chores(), "the Drone lays a tool on it, and the call closes")
    ctx.check(isinstance(bed.dev["st"]["tools"], list), "the tool is seen on the shelf (%r)" % (bed.dev["st"]["tools"],))
    bed.run(GH)
    ctx.near("the shelf's tool alone keeps the drawing at its pace", des(bed) - d0, 0.15 * (1 + 0.3 * bed.dev["proc"]["s"][0]["craft"]), rel=0.05)
    ctx.near("... and wears by what was drawn", 1.0 - bed.dev["proc"]["ref"], des(bed) - d0, rel=0.05)
    r = bed.act("tool")
    ctx.check(r.ok and bed.dev["proc"]["ref"] == 0.0, "the player takes the tool back off the shelf (%s)" % r.text)

    # a slate: made once, waits in the tray, the next drawing waits whole on the slab and asks nothing more
    bed = ctx.bed(mind=False)
    her = bed.put("rested", out=True)
    bed.eco["study"]["designs_p"] = 0.97
    bed.far(0.5 * GH, 5)
    ctx.check(bed.tray("designs") == 1.0 and des(bed) < 0.1, "a finished drawing drops a slate into the tray and the slab starts anew")
    bed.eco["study"]["designs_p"] = 0.99
    bed.far(GH, 5)
    ctx.check(bed.tray("designs") == 1.0 and des(bed) == 1.0, "the tray is full: the next one waits whole on the slab, none is spilt")
    r = bed.act("slate")
    ctx.check(r.ok and bed.tray("designs") == 0.0, "the player takes the slate from the tray, not from the vaults (%s)" % r.text)

    # the flaw: drawn false -> a flaw waits in the growth -> the machine built from it faults 2 to 5 days later
    n = {0.0: 0, 1.0: 0}
    for f in n:
        bed = ctx.bed(mind=False, others=("loom",))
        her = bed.put("rested")
        her.pin(flaw=f)
        her.ah["flaw"] = f
        for i in range(4):
            bed.dev["tray"] = {}
            bed.eco["study"]["designs_p"] = 0.0
            bed.k._draw(bed.H, bed.hive, bed.dev, bed.dev["proc"], her.nid, 1.0, True, bed.now)
        n[f] = len(bed.eco["growth"].get("flaws") or ())
    ctx.check(n == {0.0: 0, 1.0: 4}, "true drawings give true slates, drawings all false give false ones (%r of 4)" % (n,))
    up = bed.other("loom")
    hurt = her.body.parts["head"]["pain"]
    GR.upgrade(bed.H, bed.hive, up, bed.unit("wright"), bed.now)
    fl = up.get("flaw") or {}
    days = (fl.get("t", 0.0) - bed.now) / ctx.DAY
    ctx.check(fl.get("by") == her.nid and 2.0 <= days <= 5.0, "a Wright builds from it: that machine will fault in %.1f days" % days)
    ctx.check(her.body.parts["head"]["pain"] == hurt and not (her.sm.get("failing")), "... a machine's fault: nothing was done to her")
    ctx.check(KS.will(None, "flaw", 0.05) == ctx.sp["mind"]["bg"]["flaw"], "out of the world the row's share is drawn false")

    # apply: the planned upgrade, by a Wright
    bed.eco["growth"].setdefault("up", []).append({"dev": up["id"], "kind": "loom", "t": bed.now, "by": "a1"})
    bed.stock("designs", 1.0)
    bed.run(2)
    was = up.get("up", 0)
    ctx.check("apply" in bed.open_chores(), "a slate in the vaults and an upgrade planned call a Wright")
    ctx.check(bed.do("apply") and up["up"] == was + 1, "the Wright works it into the loom")

    # rest: dim for an hour, her head eases, her end does not move
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(GH)
    end, a, d = her.ah["end_t"], bed.dev["proc"]["s"][0]["ache"], des(bed)
    x0 = bed.D.exposure(bed.hive, bed.dev, 0)["head"] if hasattr(bed.D, "exposure") else None
    ctx.check(bed.act("rest").ok and bed.dev["st"]["rest"] == 1, "the slab dims")
    bed.run(0.8 * GH)
    ctx.check(bed.dev["proc"]["s"][0]["ache"] < a - 0.06 and des(bed) - d < 0.005, "nothing is drawn and her head eases")
    ctx.check(her.ah["end_t"] == end, "a rest never lengthens her stay")
    if x0 is not None:
        ctx.check(bed.D.exposure(bed.hive, bed.dev, 0)["head"] <= x0 + 1e-9, "... nor the headache still to come")

    # the bent line, the smear, the root
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.eco["study"]["designs_p"] = 0.5
    bed.run(2)
    lock = P.clue_st(bed.H, bed.hive, bed.dev)["frags"]
    r = bed.act("bend", arg=lock)
    ctx.check(r.ok and bed.dev["proc"]["bend"] >= 1.0, "the fragments touched in the order they glow: a line is led astray (%s)" % r.text)
    ctx.check(bed.act("smear").ok and des(bed) == 0.0 and not bed.dev["proc"]["bent"], "a smear empties the slab, the bent line with it")
    ctx.check(bed.act("root").ok and bed.dev["st"]["on"] is False, "the pinched root kills the slab")
    d = des(bed)
    bed.run(20)
    ctx.check(des(bed) == d and bed.do("restart") and bed.dev["st"]["on"], "nothing is drawn until a Wright restarts it")
    ctx.check(bed.release(her), "whiskers, cuffs: she is out")
    ctx.check(not bed.eco["study"]["designs_p"] > 0.2, "and the slab keeps only what was on it")
    return ctx.results


def world(ctx, w):
    ctx.check(w.dev["kind"] == "mindseye" and "des" in w.dev["st"], "the Lathe stands in the real hive")
