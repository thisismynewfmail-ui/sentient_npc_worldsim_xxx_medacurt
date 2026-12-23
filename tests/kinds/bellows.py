"""Ichor Bellows (WP-D4.4): what is the Bellows' alone (plan.md, the Bellows' own checks; audit D6, F1(6), RX).

  * the numbers: ichor 35 ml a game hour, a cell of lumen per 150 ml, plasma +0.024; one rule for a watched and an unwatched
    woman; at most 300 ml a session, and the draw stops for good at each of its marks;
  * the drip gives back what the draw makes her thirst for, and only as much as the cisterns can;
  * the bladder: hers, counted in her blood loss, given back when the pump stops and on every way out;
  * her will: a woman who holds her arms stiff costs the hive up to 0.4 of it;
  * the hand: the release sequence waits for the bladder, the puncture and the back-flush spoil the bank (and conserve every
    ml), the care verbs last, no act moves her end later, the Wright's hand undoes it all;
  * the hive: wounded aliens never raise its ichor target.
"""
from sentient.hollow import cantor as CANTOR
from sentient.hollow import devices as DV
from sentient.hollow import economy as ECO
from sentient.hollow import kindspec as KS

GH = 50.0


def ends(bed, her):
    return float(her.ah["end_t"]) if her.n is not None else float((her.sm.get("taken") or {})["end_t"])


REACH = {
    # (a lone bed has no Yoke, and the ledger leaves its share of the water as it stands: the share is set here; dry_mouth() below
    #  empties the cisterns of a hive that has one)
    "dry": lambda bed, her, t: (bed.dev.update(sat={"water": 0.2}), her.set(thirst=0.45)),
    "still": lambda bed, her, t: bed.act("valve", her.slot) if t == 5 else None,
    "warm": lambda bed, her, t: bed.act("retlast", her.slot) if t == 40 else None,
    "plead": lambda bed, her, t: (bed.dev.update(sat={"water": 0.2}), her.set(thirst=0.45, fear=0.5)),
    "struggle": lambda bed, her, t: her.set(anger=1.0, energy=1.0),
    "despair": lambda bed, her, t: her.set(sadness=1.0, grief=1.0, fear=0.1),
    "hollow_flask": lambda bed, her, t: (bed.dev["proc"].update(crown=300.0), bed.do("collect")) if t == 1 else None,
    "verb:drip": lambda bed, her, t: her.set(thirst=0.4),
    "verb:vials": lambda bed, her, t: (bed.stock("ichor", 500.0), bed.dev["proc"].update(crown=200.0)),
}
# the runner writes her thirst and her pressure from outside, just before the body's own second: the bed's feeding holds the one at
# 0.45 and the body reckons the other anew, so neither ever reaches the machine.  marks() below proves the three stops at it.
GOES_ON = {k: "a thirst or a pressure written from outside is gone before the machine's second; marks() proves the stops"
           for k in ("ichor", "lumen")}


def numbers(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    pl0, th0 = her.med.get("plasma", 0.0), her.body.thirst
    ich0, lum0 = bed.made("ichor"), bed.made("lumen")
    bed.run(4 * GH)
    hours = 4.0
    ctx.near("ichor in four game hours at the hive's pace", bed.made("ichor") - ich0, 35.0 * hours, rel=0.03)
    ctx.near("a cell of lumen per 150 ml of it", bed.made("lumen") - lum0, (bed.made("ichor") - ich0) / 150.0, tol=0.011)
    s = bed.dev["proc"]["s"][0]
    ctx.near("her plasma deficit by what was drawn", her.med["plasma"] - pl0, 0.024 / 35.0 * s["ichor_ml"], rel=0.02, tol=0.0005)
    idle = ctx.bed(mind=False).twin(halted=True)
    lies = idle.put("rested")
    idle.run(4 * GH)
    ctx.near("with full cisterns the drip gives back all the draw takes: her thirst is that of a woman who only lies there",
             her.body.thirst - th0, lies.body.thirst - 0.15, tol=0.02)
    ctx.check(bed.now - her.med["draw_t"] <= 2.0, "med.draw_t is stamped while it draws (audit D6)")
    ctx.near("the crown shows what stands in it", bed.dev["st"]["fl"], bed.dev["proc"]["crown"] / 300.0, tol=0.01)


def out_of_her(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(45)
    ml = bed.dev["proc"]["s"][0]["bladder_ml"]
    ctx.check(80.0 < ml <= 100.0 and 0.0 < her.body.blood_loss < 0.08,
              "%d ml of her blood in the bladder, counted in her blood loss (%.4f, under 0.08)" % (ml, her.body.blood_loss))
    bed.act("dial", None, ["press", 0.5])
    bed.run(30)
    ctx.near("at half the pressure half of it", bed.dev["proc"]["s"][0]["bladder_ml"], 50.0, tol=0.01)


def one_rule(ctx):
    a, b = ctx.beds(2, mind=False)
    one, two = a.put("rested", out=True), b.put("rested", out=True)
    a.far(1200, steps=1)
    b.far(1200, steps=1200)
    for what, x, y, tol in (("ichor made", a.made("ichor"), b.made("ichor"), 0.05), ("plasma", one.med["plasma"], two.med["plasma"], 1e-4),
                            ("the crown", a.dev["proc"]["crown"], b.dev["proc"]["crown"], 0.05),
                            ("her blood", one.med.get("bl", 0.0), two.med.get("bl", 0.0), 0.002)):
        ctx.near("a game day in one step or in 1200 (%s)" % what, x, y, tol=tol)
    ctx.check(280.0 < a.made("ichor") <= 300.0 + 1e-6, "a session draws 300 ml at most (%.1f: her will held a little back)" % a.made("ichor"))


def marks(ctx):
    for why, put in (("thirst", {"thirst": 0.71}), ("plasma", {"plasma": 0.451})):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.run(20)
        her.set(**put)
        k = bed.k
        s = bed.dev["proc"]["s"][0]
        got = k.ahead(bed.hive, bed.dev, s, her.med["plasma"], her.body.thirst, 0.0, 10.0)
        ctx.check(got["q"] == 0.0 and got["end"] == why, "past the mark (%s) nothing more is drawn: %s" % (why, got["end"]))
        k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, 1.0, bed.now)
        ctx.check(ends(bed, her) <= bed.now + 0.1, "... and her session is over at once (%s)" % why)
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(20)
    her.body.sys_bp = 90.0
    ml = bed.dev["proc"]["s"][0]["ichor_ml"]
    bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, 1.0, bed.now)
    s = bed.dev["proc"]["s"][0]
    ctx.check(s["ichor_ml"] == ml and s["why"] == "pressure", "a systolic pressure of 90 stops the draw")
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(20)
    her.ah["ichor_ml"] = 300.0
    n0 = bed.made("ichor")
    bed.run(10)
    ctx.check(bed.made("ichor") - n0 < 0.01 and bed.dev["proc"]["s"][0]["why"] == "full", "her hold says 300 ml: nothing more is drawn")


def drip(ctx):
    bed = ctx.bed(mind=False)
    k, dev, hive = bed.k, bed.dev, bed.hive
    s = dict(who="x", ichor_ml=0.0, bladder_ml=0.0)
    dev["sat"] = {"water": 1.0}
    full = k.ahead(hive, dev, s, 0.0, 0.2, 0.0, GH)
    dev["sat"] = {"water": 0.5}
    half = k.ahead(hive, dev, s, 0.0, 0.2, 0.0, GH)
    ctx.check(full["thirst"] == 0.0, "with full cisterns an hour of the draw costs her no water")
    ctx.near("half-dry cisterns slow the draw by half", half["q"], full["q"] / 2.0, rel=0.001)
    ctx.near("... and leave her half of its thirst", half["thirst"], 0.04 * 0.5 * 0.5, rel=0.001)


def dry_mouth(ctx):
    """Low cisterns are felt, said and shown; with full ones a woman as thirsty as the bed lets her be is not in want."""
    seen = {}
    for name, sat in (("full", 1.0), ("half", 0.5), ("dry", 0.0)):
        bed = ctx.bed()
        her = bed.put("rested")
        her.set(thirst=0.45)
        for _ in range(60):
            bed.dev["sat"] = {"water": sat}
            bed.run(1.0, hive=None)
        v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
        seen[name] = ("dry" in her.events, "mouth is dry" in bed.k.body_text(her.n, bed.now), v["face"]["mouth"], her.body.thirst, v)
    ctx.check(not seen["full"][0] and not seen["full"][1], "with full cisterns no mouth is dry (%.2f)" % seen["full"][2])
    ctx.check(seen["half"][0] and seen["half"][1] and seen["dry"][0] and seen["dry"][1],
              "with half-dry and dry cisterns she says so, and is told so (%.2f, %.2f)" % (seen["half"][2], seen["dry"][2]))
    ctx.check(max(x[3] for x in seen.values()) <= DV.FED_MAX + 0.01, "... and her thirst never passes what a feeding bed allows")
    ctx.check("dry" in seen["dry"][4]["keeps"] and seen["dry"][4]["drip"] == "0 of 100 drops",
              "the panel names the cisterns, not the power (%s)" % seen["dry"][4]["keeps"])
    bed = ctx.bed(others=("yoke",))
    her = bed.put("rested")
    her.set(thirst=0.45)
    bed.free("water", "line:water")
    bed.run(100)
    ctx.check(bed.dev["sat"].get("water") == 1.0 and "dry" not in her.events, "a hive with water in its cisterns: her drip runs full")
    bed.eco["water_u"] = 0.0
    bed.run(200)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
    ctx.check("dry" in her.events and v["drip"] == "0 of 100 drops",
              "the vats run out and nobody works the beam: her drip fails with them (%s), and she knows it" % v["drip"])


def fast(ctx):
    """At sixty times the clock her own mood still shows: every word of the bed has a floor in real seconds too."""
    for scale, real in ((1.0, 90), (60.0, 45)):
        bed = ctx.bed()
        her = bed.put("rested")
        bed.stock("ichor", 100.0)
        modes = []
        for _ in range(real):
            if not her.held or her.n is None:
                break
            her.set(anger=1.0, energy=1.0, fear=0.1)
            bed.run(scale, scale=scale)
            modes.append(her.mode)
        n = {w: sum(1 for e in her.events if e == w) for w in ("wave", "flask", "dry")}
        ctx.check(all(c <= 1 + len(modes) / 30.0 for c in n.values()) and n["wave"] >= 1,
                  "at x%d no word of the bed comes oftener than every 30 real seconds (%s in %d s)" % (scale, n, len(modes)))
        ctx.check(modes.count("struggle") >= 0.3 * len(modes),
                  "... and an angry woman fights it (%d of %d s)" % (modes.count("struggle"), len(modes)))


def bladder(ctx):
    for way in ctx.WAYS:
        bed = ctx.bed(mind=False, others=() if way == "transfer" else ctx.CARE)
        her = bed.put("rested", out=(way == "record"))
        if way == "record":
            bed.far(30, steps=30)
        else:
            bed.run(30)
        s = bed.dev["proc"]["s"][0]
        out, loss = s["bladder_ml"], (her.body.blood_loss if her.n is not None else her.med.get("bl", 0.0))
        if out < 20.0:
            ctx.check(False, "the bladder holds her blood after 30 s (%s: %.1f ml)" % (way, out))
            continue
        bed.let_out(her, way)
        after = her.body.blood_loss if her.n is not None else her.med.get("bl", 0.0)
        if way == "floor":
            loss = 0.41                                     # (the runner bled her to 0.41 to bring the floor on)
        s = bed.dev["proc"]["s"][0]
        ctx.check(bed.dev["occ"][0] != her.nid and s["bladder_ml"] == 0.0 and after <= max(0.002, loss - 0.6 * out / 5200.0),
                  "out by %r she has her %d ml back (blood loss %.4f -> %.4f)" % (way, out, loss, after))


def will(ctx):
    a, b = ctx.beds(2, mind=False)
    loose, stiff = a.put("rested"), b.put("rested")
    loose.pin(tense=0.0)
    stiff.pin(tense=1.0)
    a.run(2 * GH)
    b.run(2 * GH)
    ctx.near("arms held stiff cost the hive 0.4 of its ichor", b.made("ichor") / max(1e-9, a.made("ichor")), 0.6, rel=0.03)


def failing(ctx):
    """Her body failing eases the bed: nothing is drawn, and the panel says so."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(GH)
    her.body.blood = her.body.blood_max * 0.62
    ml = 0.0
    for _ in range(12):
        bed.run(1.0)
        if her.ah and her.ah.get("ease"):
            ml = ml or her.ah["ichor_ml"]
            break
    ctx.check(bool(her.ah and her.ah.get("ease")), "a woman low on blood is eased (%s)" % (her.ah and her.ah.get("ease"),))
    v = bed.dev and DV.KINDS["bellows"].vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
    ctx.check(v["stopped"] and v["rate"] == "nothing" and "failing" in v["keeps"], "... and the panel shows no draw (%s)" % v["keeps"])
    bed.run(5.0)
    ctx.check(not her.ah or her.ah["ichor_ml"] <= ml + 1e-6, "... for none is made")


def hand(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(40)
    off = bed.offers(0)
    ctx.check(("valve", 0) in off and ("withdraw", 0) not in off and ("free", 0) not in off, "with the line in, only the valve is offered")
    e0 = ends(bed, her)
    ctx.check(bed.act("dial", None, ["wave", 0.5]).ok and ends(bed, her) <= e0, "slower waves never make her session longer")
    r0 = bed.made("ichor")
    bed.run(GH)
    ctx.near("half the waves, half the draw", bed.made("ichor") - r0, 17.5, rel=0.06)
    ctx.check(bed.act("retlast", 0).ok, "the last draw is returned")
    bed.run(25)
    ctx.check(bed.dev["proc"]["s"][0]["bladder_ml"] < 0.01, "... in 20 clock seconds")
    bed.run(60)
    ctx.check(bed.dev["proc"]["s"][0]["bladder_ml"] < 0.01 and bed.dev["st"]["wv"] > 0, "... and the bladder stays empty while the pump runs on")
    e1 = ends(bed, her)
    ctx.check(bed.act("valve", 0).ok and bed.dev["st"]["wv"] == 0.0 and ends(bed, her) <= e1, "the valve stops the sleeves, her end no later")
    ml = bed.dev["proc"]["s"][0]["ichor_ml"]
    bed.run(30)
    ctx.check(bed.dev["proc"]["s"][0]["ichor_ml"] == ml, "nothing is drawn with the valve open")
    ctx.check(not bed.act("backflush").ok, "no back-flush with her line in")
    ctx.check(bed.act("withdraw", 0).ok, "the bladder empty, the line comes out")
    bed.stock("ichor", 500.0)
    bed.free("ichor", "stock:ichor")
    bed.dev["proc"]["crown"] = 140.0
    n0, sp0 = bed.stock("ichor"), dict(bed.eco["stats"].get("spoiled") or {}).get("ichor", 0.0)
    ctx.check(bed.act("backflush").ok, "with the line out the pump can be back-flushed")
    ctx.near("... what stood in the crown is gone from the bank", n0 - ECO.stock_of(bed.hive, "ichor"), 140.0, tol=0.01)
    ctx.check(bed.dev["st"]["back"] == 1 and bed.dev["st"]["fl"] == 0.0 and not bed.dev.get("tray", {}).get("ichor"), "... and the crown is burst and empty")
    ctx.near("... and booked as spoiled", bed.eco["stats"]["spoiled"].get("ichor", 0.0) - sp0, 140.0, tol=0.01)
    n1 = ECO.stock_of(bed.hive, "ichor")
    ctx.check(bed.act("puncture").ok, "the tank can be holed")
    ctx.near("a holed tank loses 150 ml", n1 - ECO.stock_of(bed.hive, "ichor"), 150.0, tol=0.01)
    ctx.check(not bed.act("puncture").ok, "once: it is holed already")
    ctx.check(bed.act("free", 0).ok and not bed.dev["occ"][0], "the four latches, and she is out")
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, bed.H.s.player.id), "the player cannot start it again")
    ctx.check(bed.do("restart") and ECO.running(bed.dev) and bed.dev["st"]["back"] == 0, "a Wright can, with new flasks on the crown")
    bed.k.retune(bed.H, bed.hive, bed.dev, bed.unit("wright"))
    ctx.check(bed.dev["st"]["punct"] == 0 and bed.dev["p"].get("wave", 1.0) == 1.0, "... and his service closes the tank and turns the dials back")


def loot(ctx):
    bed = ctx.bed(mind=False)
    bed.free("ichor", "stock:ichor")
    ctx.check(not bed.act("vials").ok, "no full flask, no vial")
    bed.dev["proc"]["crown"] = 190.0
    n0 = ECO.stock_of(bed.hive, "ichor")
    ctx.check(bed.act("vials").ok, "full flasks can be taken")
    ctx.near("two vials are 100 ml of the bank", n0 - ECO.stock_of(bed.hive, "ichor"), 100.0, tol=0.01)
    ctx.near("... and two flasks off the crown", bed.dev["proc"]["crown"], 70.0, tol=0.01)
    ctx.check(bool(bed.fx("hollow_flask")), "... with the clink of glass")
    one = ctx.bed(mind=False)
    one.free("ichor", "stock:ichor")
    one.dev["proc"]["crown"] = 70.0
    n1 = ECO.stock_of(one.hive, "ichor")
    ctx.check(one.act("vials").ok, "one full flask can be taken")
    ctx.near("... it is one vial, 50 ml", n1 - ECO.stock_of(one.hive, "ichor"), 50.0, tol=0.01)
    ctx.near("... and one flask off the crown", one.dev["proc"]["crown"], 10.0, tol=0.01)
    ctx.check(bed.do("collect") and bed.dev["proc"]["crown"] < 60.0, "a Drone carries the last full one away")
    bed.dev["proc"]["crown"] = 200.0
    bed.hive["eco"]["stock"]["ichor"] = 80.0
    bed.run(2.0)
    ctx.near("when the wounded have bathed the bank down to 80 ml the crown sinks with it", bed.dev["proc"]["crown"], 80.0, tol=0.5)


def resume(ctx):
    """The valve opened and nobody frees her: a Wright closes it and the draw goes on, inside the end she had."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(GH)
    bed.act("valve", 0)
    e0 = ends(bed, her)
    bed.run(GH)
    ctx.check(bed.do("restart"), "a Wright closes the valve on a woman still latched in")
    bed.run(GH)
    ctx.check(bed.dev["st"]["wv"] > 0 and ends(bed, her) <= e0 + 1e-6, "the sleeves go on, and her session ends no later for it")


def wounds(ctx):
    """F1(6): fighting the Hollow never draws more from the women.  Three of the hive's own mend for a game day, blighted (they drink
    twice), in a hive with ichor to spare and in one that is short."""
    for name, ml in (("to spare", 400.0), ("short", 60.0)):
        bed = ctx.bed(mind=False)
        bed.free("ichor", "stock:ichor")
        hive, idx = bed.hive, bed.H.s.npcs.index
        hive["eco"]["stock"]["ichor"] = ml
        ids = [bed.unit(c) for c in ("drone", "wright", "keeper")]

        def want():
            return CANTOR.needs_of(bed.H, hive, bed.now).get("ichor"), ECO._targets(hive, ECO.occupancy(bed.H, hive))["ichor"]
        before = want()
        for u in ids:
            idx[u]["blight"] = {"until": bed.now + 9 * 1200.0}
        rates = [CANTOR.mend(bed.H, hive, idx[u], 1200.0, bed.now) for u in ids]
        drunk = ml - ECO.stock_of(hive, "ichor")
        ctx.check(len(set(ids)) == 3 and all(u in hive["units"] for u in ids) and min(rates) > 0 and (drunk > 50.0) == (ml > 100.0),
                  "ichor %s: three of its own mend for a day on %.0f ml" % (name, drunk))
        ctx.check(want() == before and before[1] > 0, "... and what the hive wants of the women's ichor stays where it was (need %s, target %.0f ml)" % before)
    ctx.check("bellows" in KS.draw_kinds(), "the Bellows counts in the daily draw budget")


def checks(ctx):
    for part in (numbers, out_of_her, one_rule, marks, drip, dry_mouth, fast, bladder, will, failing, hand, loot, resume, wounds):
        part(ctx)
    ctx.check(DV.KINDS["bellows"].stasis is False and not any(t[0] in ("chest", "abdomen", "pelvis") for t in DV.KINDS["bellows"].touches),
              "the sleeves touch her arms and lower legs, nothing else")
    return ctx.results


def world(ctx, w):
    ctx.check(isinstance(w.dev.get("st"), dict) and "fl" in w.dev["st"], "the crown is on the tile in the real hive")
