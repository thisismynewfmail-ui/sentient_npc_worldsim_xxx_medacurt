"""Ichor Bellows (WP-D4.4): what is the Bellows' alone (plan.md, the Bellows' own checks; audit D6, F1(6), RX).

  * the numbers: ichor 35 ml a game hour, a cell of lumen per 150 ml, plasma +0.024; one rule for a watched and an unwatched
    woman; at most 300 ml a session, and the draw stops for good at each of its marks;
  * the drip gives back what the draw makes her thirst for, and only as much as the cisterns can;
  * the bladder: hers, counted in her blood loss, given back when the pump stops and on every way out;
  * her will: a woman who holds her arms stiff costs the hive up to 0.4 of it;
  * the hand: the release sequence waits for the bladder, the puncture and the back-flush spoil the bank (and conserve every
    ml), the care verbs last, no act moves her end later, the Wright's hand undoes it all;
  * the hive: wounded aliens never raise its ichor target;
  * the model: nothing of the machine in her, under a hem or through her clothes; a holed flask runs quite dry; what is drawn is
    seen to leave, at the pump's pace.
"""
import math

from sentient.hollow import cantor as CANTOR
from sentient.hollow import devices as DV
from sentient.hollow import economy as ECO
from sentient.hollow import kindspec as KS
from sentient.items import clothing as CLOTHES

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
           for k in ("ichor", "lumen", "med.plasma")}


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


def senseless(ctx):
    """No water for a woman who cannot swallow it, by the offer and by the hand."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(5)
    her.set(thirst=0.4)
    ctx.check(("drip", 0) in bed.offers(0) and bed.act("drip", 0).ok, "awake and thirsty she can be given water")
    for name, c, flag in (("deeply unconscious", 0.0, True), ("just gone, her body's next tick not yet passed", 0.1, False)):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.run(5)
        her.set(thirst=0.4)
        her.body.consciousness, her.body.unconscious = c, flag
        t0 = her.body.thirst
        ctx.check(("drip", 0) not in bed.offers(0), "%s the drip is not offered" % name)
        ctx.check(not bed.act("drip", 0).ok and her.body.thirst == t0, "%s she is given none" % name)
        why = bed.k.do_drip(bed.H, bed.hive, bed.dev, 0, None, bed.H.s.player, None)
        ctx.check(isinstance(why, str) and "unconscious" in why and her.body.thirst == t0, "... and the hand itself refuses, saying why (%s)" % why)


def clothed(ctx):
    """The panel tells what the model shows: with long cloth over her calves only the arm sleeves press."""
    for name, wear, bare in (("a long skirt", WEAR["long skirt"], False), ("a dress", WEAR["dress"], False), ("a skirt to the knee", WEAR["short skirt"], True),
                             ("no skirt", {}, True)):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        her.n.outfit = {k: dict(x) for k, x in wear.items()}
        bed.dev["proc"]["s"][0]["bare"] = None              # (nobody has looked yet)
        bed.run(5)
        v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
        ctx.check(v["on"] and v["l_arm"] > 0 and (v["l_leg"] > 0 and v["r_leg"] > 0) == bare and ("hang slack" in v["keeps"]) == (not bare),
                  "%s: the leg sleeves %s, and the panel says so (%s)" % (name, "press" if bare else "hang", v["keeps"]))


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


# the model with real women in it (Node): the page, a small world with one bed, and the people the game draws (web/js/folk), their limbs
# as the boxes a hand or a shot finds, feet added.  DATA: heights, looks, modes.
MODEL_JS = r"""
import fs from 'node:fs';
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} }
const LENIENT = { get: (t, k) => (k in t ? t[k] : () => {}) };
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), LENIENT)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const src = fs.readFileSync('./js/person.js', 'utf8');
const THREE = await import(/from '(file:[^']*three[^']*)'/.exec(src)[1]);
const P = await import('./js/person.js'); await import('./js/folk/index.js');           // (the people as the game draws them: `new HumanModel` makes one)
const FB = await import('./js/folk/body.js');
if (!P.HumanModel.Person) throw new Error('nobody of folk/: the check would judge a body the game does not draw');
(await import('./js/reg.js')).setReg({ clothes: DATA.clothes });
const { DeviceVisuals, kindMeta } = await import('./js/hollow/devices.js');
await import('./js/hollow/poses_all.js');
const { WORLD_H: H } = await import('./js/shapes.js');
const M = kindMeta('bellows'), Y = 40, X0 = 8, chunks = new Map(), idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
const key = (x, z) => (x >> 4) + ',' + (z >> 4), at = (x, z) => chunks.get(key(x, z));
for (let x = 0; x < 16; x++) for (let z = 0; z < 16; z++) { if (!at(x, z)) chunks.set(key(x, z), { cx: 0, cz: 0, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} }); at(x, z).ids[idx(x, Y - 1, z)] = 1; }
const world = { chunks, listeners: [], chunk: (a, b) => chunks.get(a + ',' + b), get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: () => 0, getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
const reg = { blocks: ['air', 'hollow_deck', 'hdev_bellows'].map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: 'carpet' })) };
const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
const tile = { type: 'hdev', kind: 'bellows', dev: 'h1:bellows:1', v: 1, f: 0, occ: ['w0'], pw: 0.9, st: { wv: 1, pr: 1, fl: 0.56, punct: 0, back: 0 }, cfg: {} };
{ const c = at(X0, X0), i = idx(X0, Y, X0); c.ids[i] = 2; c.tiles[String(i)] = tile; }
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
for (const c of chunks.values()) D.onChunk(c);
const dev = D.devAt(X0, Y, X0), DT = 1 / 20, W0 = new THREE.Vector3(), HAIR = ['short', 'long_straight', 'twin_tails', 'high_ponytail'];
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();
let her = null;
function sit(h, broad, hair, wear = null) {
  if (her) { game.scene.remove(her.obj); if (her.model.dispose) her.model.dispose(); }
  her = { id: 'w0', obj: new THREE.Group(), pos: [0, 0, 0], em: ['fear', 0.8], last: { name: 'Mara', hold: null }, h };
  her.model = new P.HumanModel(Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: HAIR[hair] }, face: {}, outfit: wear || DATA.plain, seed: 909, form: 'slim' },
    broad ? { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 } } : {}));
  her.obj.add(her.model.group); game.scene.add(her.obj); game.entities.map.set('w0', her);
}
function run(mode, sg, n, each) {
  for (let i = 0; i < n; i++) {
    if (her && game.entities.map.has('w0')) {
      const y = D.seatOf(dev, 0, W0), raw = { k: 'bellows', m: mode, sg, sa: 0, at: [X0, Y, X0], s: 0, f: 0, ln: W0.ln0 ? 0 : 1 };
      W0.z += -0.7425 * (her.h - 1.7);                       // (as the server's body_at lays her: the top of her head at one place)
      her.obj.position.copy(W0); her.obj.rotation.y = y; her.last.hold = raw;
      const hold = Object.assign({}, dev.hx ? dev.hx[0] : null, raw, { kick: null, ka: -1 });
      her.model.holdPlace(hold, DT); her.model.update(DT, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: her.em, hold }, { worldPos: her.obj.position, dist: 4 });
    }
    D.update(DT, cam); if (each) each(i);
  }
}
// her body as boxes in the frame of its joints (skin pixels): PersonModel's own, and her feet (heel to ball, the toes)
const bodyOf = (m) => { const f = FB.footBlocks(m.B), L = m._boxes().map((b) => ({ joint: b.j, o: m.j[b.j], c: b.c, s: b.s }));
  for (const sd of ['L', 'R']) L.push({ joint: 'ankle' + sd, o: m.j['ankle' + sd], c: f.heel[0], s: f.heel[1] }, { joint: 'toe' + sd, o: m.j['toe' + sd], c: f.toe[0], s: f.toe[1] }); return L; };
const sample = (geo, n) => { const p = geo.attributes.position, ix = geo.index, out = [], g = (i) => new THREE.Vector3(p.getX(i), p.getY(i), p.getZ(i));
  for (let t = 0; t < ix.count; t += 3) { const a = g(ix.getX(t)), b = g(ix.getX(t + 1)), c = g(ix.getX(t + 2)); for (let i = 0; i <= n; i++) for (let j = 0; i + j <= n; j++) out.push(a.clone().multiplyScalar(1 - (i + j) / n).addScaledVector(b, i / n).addScaledVector(c, j / n)); } return out; };
sit(1.67, 0, 0); run('endure', 0, 5);
const v = dev.vis, hard = [], hide = [], q = new THREE.Vector3(), inv = new THREE.Matrix4(), m4 = new THREE.Matrix4();
for (const s of v.statics) if (s.part === 'base') hard.push(...sample(s.mesh.geometry, 4));
hide.push(...sample(v.hide.geometry, 4));
hard.push(...sample(v.glass.geometry, 2));
const ringAll = sample(D.S.g.belRing, 2);
const out = { bone: {}, cuff: {}, reach: [], sleeve: 0, hide: {}, line: 0, lineX: -1e4, flat: 0, low: 9 };
const worst = (o, k, d, w) => { if (!(o[k] && o[k][0] >= d)) o[k] = [Math.round(d), w]; };
const TH = v.thread.geometry.attributes.position, per = 6 * 4;
for (const h of DATA.heights) for (const broad of [0, 1]) for (const hair of DATA.hair) for (const [mode, sg] of DATA.modes) {
  sit(h, broad, hair);
  run(mode, sg, 90, (i) => {
    if (i < 50 || i % 13) return;
    const m = her.model, tag = [h, broad ? 'broad' : 'slim', HAIR[hair], mode].join(' ');
    m.group.updateWorldMatrix(true, true); v.grp.updateWorldMatrix(true, true);
    for (const R of [v.rings, v.memb]) for (let n = 0; n < R.count; n++) { R.getMatrixAt(n, m4); if (!(Math.abs(m4.determinant()) > 1e-7)) out.flat++; }
    for (let n = 0; n < 24; n++) { v.memb.getMatrixAt(n, m4); const r = Math.hypot(...m4.elements.slice(0, 3)); inv.copy(m4).invert(); for (const s of hard) { if (s.y < 0.5) continue; q.copy(s).applyMatrix4(inv); const rr = Math.hypot(q.x, q.z); if (Math.abs(q.y) < 0.4 && rr < 1.02 && (1.02 - rr) * r * 1000 > out.sleeve) { out.sleeve = Math.round((1.02 - rr) * r * 1000); out.sleeveAt = tag + " " + n + " at " + s.toArray().map((x) => x.toFixed(2)).join(" "); } } }
    { const rl = []; for (let n = 41; n < 46; n++) { v.rings.getMatrixAt(n, m4); for (const x of sample(D.S.g.belRing, 1)) rl.push(x.applyMatrix4(m4)); } out.rollTop = Math.max(...rl.map((x) => x.y)); her.model.j.kneeL.localToWorld(q.set(0, -0.8, her.model.B.legD / 2)); D._toLocal(dev, q, q); out.knee = Math.max(out.knee || 0, Math.abs(q.y - out.rollTop)); }
    const pump = []; for (let n = 46; n < v.rings.count; n++) { v.rings.getMatrixAt(n, m4); for (const x of sample(D.S.g.belRing, 1)) pump.push(x.applyMatrix4(m4)); }
    for (let k = 0; k < per; k++) out.lineX = Math.max(out.lineX, Math.round(TH.array[k * 3] * 1000));
    // the sleeves over her: how deep a pleat or a hoop of one goes into a limb
    const cuff = []; for (const [R, k] of [[v.memb, 24], [v.rings, 28]]) for (let n = 0; n < k; n++) { R.getMatrixAt(n, m4); for (const x of ringAll) cuff.push(x.clone().applyMatrix4(m4)); }
    for (const bx of bodyOf(m)) { const joint = bx.joint; inv.copy(bx.o.matrixWorld).invert().multiply(v.grp.matrixWorld);
      const deep = () => Math.min(bx.s[0] / 2 - Math.abs(q.x - bx.c[0]), bx.s[1] / 2 - Math.abs(q.y - bx.c[1]), bx.s[2] / 2 - Math.abs(q.z - bx.c[2])) * m.s * 1000;
      for (const s of [...hard, ...pump]) { q.copy(s).applyMatrix4(inv); const d = deep(); if (d > 1) worst(out.bone, joint, d, tag + ' at ' + s.toArray().map((x) => x.toFixed(2)).join(' ')); }
      for (const s of hide) { q.copy(s).applyMatrix4(inv); const d = deep(); if (d > 1) worst(out.hide, joint, d, tag + ' at ' + s.toArray().map((x) => x.toFixed(2)).join(' ')); }
      for (const s of cuff) { q.copy(s).applyMatrix4(inv); const d = deep(); if (d > 1) worst(out.cuff, joint, d, tag + ' at ' + s.toArray().map((x) => x.toFixed(2)).join(' ')); }
      if (joint === 'head') { q.set(0, 8, 0); bx.o.localToWorld(q); D._toLocal(dev, q, q); out.reach.push([h, 'head', +q.z.toFixed(3)]); }
      if (joint === 'toeL') { q.set(0, 0, -bx.s[2]); bx.o.localToWorld(q); D._toLocal(dev, q, q); out.reach.push([h, 'toes', +q.z.toFixed(3), +q.y.toFixed(3)]); }
      if (joint === 'elbowL') continue;                       // (it begins on the inside of her elbow, where forearm and upper arm meet)
      for (let k = joint === 'shoulderL' ? 8 : 0; k < per; k++) { q.set(TH.array[k * 3], TH.array[k * 3 + 1], TH.array[k * 3 + 2]).applyMatrix4(inv); if (deep() > 0) out.line = Math.max(out.line, Math.round(deep())), out.lineAt = tag + ' ' + joint; }
    }
  });
}
// long clothes: nothing of the machine under a hem, in the cloth or through it. A skirt (folk/skirt.js Drape) is a tube of quads, M rows of
// N: closed by a lid at the waist and one at the hem it is a solid; a point is in it when a line from it goes out through it an odd
// number of times, and so deep as it is from the nearest of the cloth
const RP = D.S.g.belRing, ringPts = sample(RP, 2); out.cloth = {}; out.limp = []; out.elbow = [];
const inCloth = (sk, mw) => { const A = sk.pos, N = sk.N, M = sk.M, g = (r, c, k) => { const o = ((r * N + c) * 4 + k) * 3; return new THREE.Vector3(A[o], A[o + 1], A[o + 2]).applyMatrix4(mw); }, T = [], walls = [];
  for (let r = 0; r < M; r++) for (let c = 0; c < N; c++) { const a = g(r, c, 0), b = g(r, c, 1), d = g(r, c, 2), e = g(r, c, 3); walls.push([a, b, d], [a, d, e]); }
  T.push(...walls); for (const [r, k0, k1] of [[0, 0, 1], [M - 1, 3, 2]]) { const mid = new THREE.Vector3(); for (let c = 0; c < N; c++) mid.add(g(r, c, k0)); mid.multiplyScalar(1 / N); for (let c = 0; c < N; c++) T.push([g(r, c, k0), g(r, c, k1), mid]);
    if (!sk.closed) T.push([g(r, N - 1, k1), g(r, 0, k0), mid]); }
  if (!sk.closed) for (let r = 0; r < M; r++) { const a = g(r, N - 1, 1), b = g(r, 0, 0), d = g(r, 0, 3), e = g(r, N - 1, 2); T.push([a, b, d], [a, d, e]); }
  const box = new THREE.Box3(); for (const t of T) for (const x of t) box.expandByPoint(x);
  const ray = new THREE.Ray(), dir = new THREE.Vector3(0.137, 0.971, 0.196).normalize(), tri = new THREE.Triangle(), near = new THREE.Vector3(), hit = new THREE.Vector3();
  return (x) => { if (!box.containsPoint(x)) return 0; ray.set(x, dir); let odd = 0; for (const t of T) if (ray.intersectTriangle(t[0], t[1], t[2], false, hit)) odd ^= 1; if (!odd) return 0;
    let best = 9; for (const t of walls) { tri.set(t[0], t[1], t[2]); tri.closestPointToPoint(x, near); best = Math.min(best, near.distanceTo(x)); } return best * 1000; }; };
for (const h of DATA.heights) for (const broad of [0, 1]) for (const name in DATA.wear) for (const [mode, sg] of DATA.modes) {
  sit(h, broad, 1, DATA.wear[name]);
  run(mode, sg, 80, (i) => {
    if (i < 50 || i % 13) return;
    const m = her.model, tag = [h, broad ? 'broad' : 'slim', name, mode].join(' '); m.group.updateWorldMatrix(true, true); v.grp.updateWorldMatrix(true, true);
    if (!m.skirts.length) throw new Error(tag + ': no cloth on her: the check would prove nothing');
    for (const sk of m.skirts) { const deep = inCloth(sk, new THREE.Matrix4().copy(v.grp.matrixWorld).invert().multiply(sk.mesh.matrixWorld));
      const put = (what, pt) => { const d = deep(pt); if (d > 3) worst(out.cloth, what, d, tag + ' at ' + pt.toArray().map((x) => x.toFixed(2)).join(' ')); };
      for (const [nm, R, step] of [['ring', v.rings, 1], ['skin', v.memb, 1]]) for (let n = 0; n < R.count; n++) { R.getMatrixAt(n, m4); const w = nm === 'skin' ? 'sleeve ' + Math.floor(n / 6) : n < 28 ? 'hoop ' + Math.floor(n / 7) : n < 33 ? 'bladder' : n < 41 ? 'hose ' + Math.floor((n - 33) / 2) : n < 46 ? 'roll' : 'pump'; for (const x of ringPts) put(w, q.copy(x).applyMatrix4(m4)); }
      for (let k = 0; k < TH.count; k++) put('thread ' + Math.floor(k / per), q.set(TH.array[k * 3], TH.array[k * 3 + 1], TH.array[k * 3 + 2]));
      for (const x of hard) put('bone', x); for (const x of hide) { const d = deep(x); if (d > 45) put('hide', x); } }                  // (the hide gives under her cloth as it gives under her)
    v.memb.getMatrixAt(15, m4); out.limp.push([name, m4.elements[12], m4.elements[13]]);
    for (let n = 12; n < 24; n++) { v.memb.getMatrixAt(n, m4); inv.copy(m4).invert(); const r = Math.hypot(...m4.elements.slice(0, 3)); for (const x of hard) { q.copy(x).applyMatrix4(inv); const rr = Math.hypot(q.x, q.z); if (Math.abs(q.y) < 0.4 && rr < 1) out.sleeve = Math.max(out.sleeve, Math.round((1 - rr) * r * 1000)); } }
  });
}
sit(1.67, 0, 0);
// her line while it is in, the holed flask, the burst crown, the empty bed
const levels = () => { const t = v.juice.attributes.aT.array, L = v.fluid.uLevel, n = [0, 0, 0, 0, 0]; for (let i = 0; i < t.length; i++) if (t[i] <= L + 0.012) n[Math.floor(i / (t.length / 5))]++; return n; };       // (a flask is a fifth of the vertices, in order: what its aT says is the thing judged)
const shown = (i) => { const o = i * per * 3, a = TH.array; return Math.hypot(a[o] - a[o + 3], a[o + 1] - a[o + 4], a[o + 2] - a[o + 5]) > 1e-4; };       // (has it any thickness)
tile.st = { ...tile.st, fl: 0.9 }; dev.st = tile.st; run('endure', 0, 200); out.full = levels(); out.leak0 = shown(6);
dev.st = { ...dev.st, punct: 1 }; run('endure', 0, 200); out.half = levels(); run('endure', 0, 300); out.holed = levels(); out.leak1 = shown(6); out.cracked = v.glass.geometry === D.S.g.belCrack;
dev.st = { ...dev.st, punct: 0 }; run('endure', 0, 300); out.mended = levels(); out.leak2 = shown(6);
// the beads: aT falls as they run. The vein's (7) and the threads' go with the pump and stand still without it
{ const A = v.thread.geometry.attributes.aT.array, ran = (k, n) => { let d = 0, was = A[k * per]; run('endure', 0, n, () => { const now = A[k * per]; if (now < was) d += was - now; was = now; }); return d; };
  const save = dev.st; run('endure', 0, 100); out.vein1 = ran(7, 40); dev.st = { ...save, wv: 0.5 }; run('endure', 0, 100); out.veinHalf = ran(7, 40); dev.st = { ...save, wv: 0, pr: 0 }; run('endure', 0, 200); out.vein0 = ran(7, 40); out.veinShown = shown(7);
  let lo = 9; for (let k = 7 * per; k < 8 * per; k++) lo = Math.min(lo, TH.array[k * 3 + 1]); out.veinLow = lo; dev.st = save; run('endure', 0, 100); }
// the pump: both lids over some strokes; how often a large drop starts down the vein in that time; at rest
{ const lid = (e) => { v.rings.getMatrixAt(46 + e * 8 + 5, m4); return m4.elements[13]; }, aT = v.thread.geometry.attributes.aT.array; let was = aT[7 * per], ups = 0, last = 0, lo = 9, hi = 0, sum = [9, 0]; const at = [];
  run('endure', 0, 480, () => { const a = lid(0), b = lid(1), up = a > b ? 1 : 0; lo = Math.min(lo, a); hi = Math.max(hi, a); sum = [Math.min(sum[0], a + b), Math.max(sum[1], a + b)]; if (up && !last) ups++; last = up; if (aT[7 * per] > was + 0.5) at.push(Math.round((dev.ph % (2 * Math.PI)) * 10) / 10); was = aT[7 * per]; });
  out.pump = [hi - lo, sum[1] - sum[0], ups, at.length, Math.max(...at) - Math.min(...at)];
  const save = dev.st; dev.st = { ...save, wv: 0, pr: 0 }; run('endure', 0, 200); const a = lid(0); run('endure', 0, 40); out.pumpRest = [Math.abs(lid(0) - a), Math.abs(lid(0) - lid(1))]; dev.st = save; run('endure', 0, 100); }
D.onFx({ t: 'fx', kind: 'hollow_jam', pos: [dev.mid.x, dev.mid.y, dev.mid.z] }); out.kick = v.s.kick;
dev.st = { ...dev.st, back: 1, wv: 0, pr: 0 }; run('endure', 0, 2); out.spill = shown(1); out.stumps = v.glass.visible && v.glass.geometry === D.S.g.belStumps; run('endure', 0, 200); out.dry = shown(1);
// the line drawn out of her arm; no power
const tip = () => [0, 1, 2].map((k) => (TH.array[k] + TH.array[k + 3] + TH.array[k + 6]) / 3);
run('endure', 0, 60); out.tipIn = tip(); W0.ln0 = 1; run('endure', 0, 2); out.tipOut1 = tip(); run('endure', 0, 200); out.tipOut = tip(); W0.ln0 = 0;
dev.st = { ...dev.st, back: 0, wv: 1, pr: 1 }; tile.pw = 0; dev.pw = 0; run('endure', 0, 200); { const p = dev.ph; run('endure', 0, 40); out.unpowered = Math.abs(dev.ph - p); } dev.pw = tile.pw = 0.9; run('endure', 0, 100); { const p = dev.ph; run('endure', 0, 40); out.powered = Math.abs(dev.ph - p); }
game.entities.map.clear(); game.scene.remove(her.obj); dev.occ = [null]; tile.occ = [null]; run('', 0, 20);
// a woman of the crowd (standins.js's figure, posed as the crowd poses her): the sleeves are round HER arms and shins, whoever she is
const SI = await import('./js/hollow/standins.js'); out.doll = []; const BONE = [['elbowL', 'lowerArm', 0], ['elbowR', 'lowerArm', 1], ['kneeL', 'shinLen', 2], ['kneeR', 'shinLen', 2]];
for (const h of DATA.heights) for (const fat of [0.05, 0.5]) { const look = SI.lookOfApp({ h, fat, seed: 77 }, null), F = new SI.Figure(); dev.occ = [1]; dev.lk = [look.str]; run('', 0, 3);
  F.reset(look, 0); const yaw = D.seatOf(dev, 0, q); F.world.makeRotationY(yaw).setPosition(q); F.pose({ k: 'bellows', m: 'endure', sg: 0, sa: 0, ey: NaN, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 }, 0);
  for (const [j, len, l] of BONE) for (const u of [0.3, 0.45, 0.6]) { F.point(j, 0, -F.M.B[len] * u, 0, q); D._toLocal(dev, q, q); let near = 9;       // how far from a sleeve's middle that point of the bone lies, in the sleeve's own radii
    for (let n = l * 6; n < (l === 2 ? 24 : l * 6 + 6); n++) { v.memb.getMatrixAt(n, m4); inv.copy(m4).invert(); const p = q.clone().applyMatrix4(inv); if (Math.abs(p.y) < 0.75) near = Math.min(near, Math.hypot(p.x, p.z)); }
    out.doll.push([h, fat, j, u, +near.toFixed(2)]); } }
dev.occ = [null]; dev.lk = null; run('', 0, 2);
v.memb.getMatrixAt(2, m4); const e = m4.elements; out.slack = [Math.hypot(e[0], e[1], e[2]), Math.hypot(e[8], e[9], e[10]), e[13]];
out.top = Math.max(...hard.map((s) => s.y)); out.errs = [...D._errs.keys()];
console.log(JSON.stringify(out));
"""


PLAIN = {"inner_top": {"k": "cloth:blouse", "col": "#d8d0c0"}, "outer_bottom": {"k": "cloth:slacks", "col": "#3a3f4a"}, "feet_outer": {"k": "cloth:%s" % next(
    k for k, t in sorted(CLOTHES.client_templates().items()) if t.get("slot") == "feet_outer"), "col": "#2a2420"}}
WEAR = {
    "long skirt": {"outer_bottom": {"k": "cloth:long_skirt", "col": "#5a3a48"}, "inner_top": {"k": "cloth:blouse", "col": "#d8d0c0"}},
    "dress": {"outer_top": {"k": "cloth:work_dress", "col": "#4a5a3a"}},
    "short skirt": {"outer_bottom": {"k": "cloth:SHORT", "col": "#5a3a48"}},
}
WEAR["short skirt"]["outer_bottom"]["k"] = "cloth:" + next(k for k, t in sorted(CLOTHES.client_templates().items())
                                                            if (t.get("shape") or {}).get("kind") == "skirt" and (t.get("shape") or {}).get("length") == "knee")


def model(ctx):
    """The machine and the woman in it never pass through each other; her line stays at her own side; what the hive's state says
    is to be seen on the crown."""
    r = ctx.node(MODEL_JS, {"heights": [1.5, 1.67, 1.92], "hair": [1, 2], "modes": [["endure", 0], ["struggle", 1], ["panic", 1]],
                            "clothes": CLOTHES.client_templates(), "wear": WEAR, "plain": PLAIN}, timeout=400)
    if r is None:
        ctx.check(True, "(Node is not installed: the model is not looked at)")
        return
    ctx.check(not r["errs"], "the model runs through every state without an error (%s)" % r["errs"])
    ctx.check(not r["bone"], "no bone and no glass goes into her, at three heights, slim and broad, calm and fighting (%s)" % r["bone"])
    ctx.check(r["sleeve"] == 0, "... nor into her sleeves (%d mm %s)" % (r["sleeve"], r.get("sleeveAt", "")))
    ctx.check(all(x[0] <= 20 for x in r["cuff"].values()), "... and the sleeves lie round her limbs, none of them in one deeper than a pad gives, 2 cm (%s)" % r["cuff"])
    top, toes = [x[2] for x in r["reach"] if x[1] == "head"], [x[2] for x in r["reach"] if x[1] == "toes"]
    ctx.check(top and 0.22 < min(top) and max(top) < 0.36 and min(toes) > -1.75, "her head lies under the crown at every height, clear of the crest, her feet over the foot of the bed "
              "(the top of her head z %.2f to %.2f, her toes to %.2f)" % (min(top), max(top), min(toes)))
    soft = {k: x for k, x in r["hide"].items() if x[0] > (75 if k == "head" else 45)}
    ctx.check(not soft, "the hide yields under her by a hand's breadth at most, and ends short of her head (%s)" % (soft or r["hide"]))
    ctx.check(r["line"] == 0 and r["lineX"] < -150, "her line goes through no part of her and stays at her left side (%d mm %s; x up to %d mm)" % (r["line"], r.get("lineAt", "clear"), r["lineX"]))
    ctx.check(r["flat"] == 0, "every pleat and hoop is really there (%d with no size)" % r["flat"])
    ctx.check(not r["cloth"], "in a long skirt, a dress or a skirt to the knee, at three heights, slim and broad: no hoop, pleat, hose, bone or hide under "
              "the hem or through the cloth (%s)" % r["cloth"])
    limp = [x for x in r["limp"] if x[0] != "short skirt"]
    ctx.check(limp and all(abs(x[1]) > 0.62 and x[2] < 0.6 for x in limp) and all(abs(x[1]) < 0.3 for x in r["limp"] if x[0] == "short skirt"),
              "... where cloth hides her calves the leg sleeves hang over the rails; to the knee, they are on her")
    ctx.check(r["knee"] < 0.03, "the roll is swollen just as high as her knees, whatever her height (%.3f m off)" % r["knee"])
    ctx.check(r["vein1"] > 0.5 and 0.6 < r["veinHalf"] / r["vein1"] < 0.8 and r["vein0"] < 0.01 and r["veinShown"] and r["veinLow"] < 0.05,
              "the ichor is seen to leave by the vein into the floor, at the pump's pace, and stands when it stands (%.2f, %.2f, %.3f m in 2 s)"
              % (r["vein1"], r["veinHalf"], r["vein0"]))
    p = r["pump"]
    ctx.check(p[0] > 0.12 and p[1] < 0.01 and p[2] >= 5 and abs(p[3] - p[2]) <= 1 and p[4] < 0.2,
              "the two great bellows go up and down against each other on their beam, and each stroke sends one large drop on its way "
              "(%.2f m of travel, %d strokes, %d drops in 24 s)" % (p[0], p[2], p[3]))
    ctx.check(max(r["pumpRest"]) < 0.005, "... and with the pump stopped both hang level and still (%s)" % r["pumpRest"])
    ctx.check(r["full"][0] > 0 and not r["leak0"] and 0 < r["half"][0] < r["full"][0] and r["holed"][0] == 0 and r["holed"][1:4] == r["full"][1:4] and r["leak1"]
              and r["cracked"], "a holed tank: one flask split, run dry in twenty seconds, a thread falling from it; the others stand (%s %s %s)" % (r["full"], r["half"], r["holed"]))
    ctx.check(r["mended"] == r["full"] and not r["leak2"], "... and mended it fills again (%s)" % r["mended"])
    ctx.check(r["kick"] == 1 and r["spill"] and r["stumps"] and not r["dry"], "a jam shakes it; a burst crown leaves stumps, spills, and runs out")
    ctx.check(math.dist(r["tipIn"], r["tipOut1"]) < 0.2 and math.dist(r["tipIn"], r["tipOut"]) > 0.3 and r["tipOut"][0] < -0.55, "the line drawn out goes back to the port and hangs there (%s %s %s)" % (r["tipIn"], r["tipOut1"], r["tipOut"]))
    ctx.check(r["unpowered"] == 0 and r["powered"] > 0.5, "without power the wave stands still (%.3f; with it %.2f)" % (r["unpowered"], r["powered"]))
    ctx.check(r["slack"][1] < 0.6 * r["slack"][0] and r["slack"][2] < 0.75, "nobody in it: the sleeves lie slack on the hide (%s)" % r["slack"])
    loose = [x for x in r["doll"] if x[4] > 0.75]
    ctx.check(len(r["doll"]) == 72 and not loose, "a woman of the crowd in it, short or tall, slight or broad: the sleeves go round her arms and her lower legs (%s)" % (loose[:6] or "all"))


def checks(ctx):
    for part in (numbers, out_of_her, one_rule, marks, drip, dry_mouth, fast, bladder, will, senseless, clothed, failing, hand, loot, resume, wounds, model):
        part(ctx)
    ctx.check(DV.KINDS["bellows"].stasis is False and not any(t[0] in ("chest", "abdomen", "pelvis") for t in DV.KINDS["bellows"].touches),
              "the sleeves touch her arms and lower legs, nothing else")
    return ctx.results


def world(ctx, w):
    ctx.check(isinstance(w.dev.get("st"), dict) and "fl" in w.dev["st"], "the crown is on the tile in the real hive")
