"""Clot Spinneret (WP-D4.2): what is the Spinneret's alone (plan.md WP-D4.2, controls.md 4.2.2, economy_minds.md R1-R8): the
draw and its floor, the circuit that always comes back, the thread and its will, the two ways to hurt the machine and
what each costs the hive to put right."""
from sentient.hollow import kindspec as KS

GH = 50.0
CIRCUIT = 200.0


def _place(bed):
    return bed.k.look(bed.dev, 0)


def _blood(bed, her):
    """Her own blood wherever it is: in her and in the lines (ml)."""
    return her.body.blood + _place(bed)["circuit_ml"]


def _long(her, t):
    """Her session's end moved: on her hold record and on the index the clock reads out of the world."""
    her.ah["end_t"] = t
    her.sm.setdefault("taken", {})["end_t"] = t


def _order(bed):
    """The seal lock's answer, read as a player reads it: off the gland's pulses (st.clue)."""
    bed.offers(0)
    return list((bed.dev["st"].get("clue") or {}).get("seal") or ())


def _seal(bed, her, t):
    """The right order thrown (REACH: the verb, and the word it brings)."""
    if not bed.dev["st"].get("seal"):
        bed.act("toggle", None, _order(bed))


REACH = {
    "still": lambda bed, her, t: bed.act("brake") if 5 <= t < 6 else None,
    "verb:toggle": _seal,
    "verb:bobbin": lambda bed, her, t: bed.dev.setdefault("tray", {}).update(clotsilk=2.0) if t < 1 else None,    # (three hours' work, on the rack)
    "verb:snarl": lambda bed, her, t: None,                                                       # (a few minutes' winding is enough)
    "verb:rinse": lambda bed, her, t: bed.act("rinse", 0) if t > 5 else None,
}


def _draw(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    ichor = bed.used("ichor")
    bed.run(GH)
    ctx.near("an hour of the draw: her platelet deficit", her.med["plt"], 0.08, rel=0.02)
    ctx.near("an hour of the draw: bobbins wound", bed.tray("clotsilk"), 0.667, rel=0.02)
    ctx.near("the ichor of an hour's silk (ml)", bed.used("ichor") - ichor, 13.3, rel=0.02)
    ctx.near("the panel counts what it spun (ml)", _place(bed)["spun_ml"], 120.0, rel=0.02)
    ctx.check(_place(bed)["circuit_ml"] > 150, "her blood stands in the lines while it draws (%.0f ml)" % _place(bed)["circuit_ml"])
    ctx.check(her.med.get("draw_t") == bed.now, "every draw is stamped (med.draw_t)")
    bed.run(0.6 * GH)
    ctx.check(bed.fx("hollow_bobbin") and bed.dev["st"]["rk"] == 1, "a full bobbin rolls onto the rack after an hour and a half")
    # the floor: whatever her session says, it never takes the platelets under what closes a cut
    _long(her, bed.now + 20 * GH)
    bed.run(4 * GH)
    p = _place(bed)
    ctx.check(abs(her.med["plt"] - 0.35) < 1e-6, "it stops at her floor (deficit %.3f of 0.35)" % her.med["plt"])
    ctx.check(p["circuit_ml"] == 0 and p["eff"] == 0, "and gives the circuit back there (%.1f ml out)" % p["circuit_ml"])
    silk = bed.tray("clotsilk")
    bed.run(GH)
    ctx.check(bed.tray("clotsilk") == silk and her.med["plt"] <= 0.35, "nothing is wound from her past the floor")


def _far(ctx):
    a, b = ctx.beds(2)
    out = []
    for bed, steps in ((a, 1), (b, 1200)):
        her = bed.put("rested", out=True)
        bed.far(1200, steps)
        out.append((her.med["plt"], her.med.get("bl", 0.0), _place(bed)["circuit_ml"], bed.tray("clotsilk"), bed.dev["proc"]["wound"], bed.dev["st"]["sp"]))
    ctx.check(all(abs(x - y) <= 0.01 for x, y in zip(*out)), "a day in one step is a day in 1200 (%s / %s)"
              % tuple([round(v, 4) for v in o] for o in out))


def _slack(ctx):
    a, b = ctx.beds(2, mind=False)
    ha, hb = a.put("rested"), b.put("rested")
    ha.pin(slack=0.0)
    hb.pin(slack=1.0)
    a.run(GH), b.run(GH)
    ctx.near("the silk of a woman who jerks the lines, of one who stands still", b.tray("clotsilk") / a.tray("clotsilk"), 0.6, rel=0.03)
    ctx.check(abs(ha.med["plt"] - hb.med["plt"]) < 1e-6, "her struggle spoils the thread and costs her nothing more")
    ctx.check(b.dev["st"]["ten"] < 0.3 < a.dev["st"]["ten"], "and the thread hangs slack (%.2f / %.2f)" % (b.dev["st"]["ten"], a.dev["st"]["ten"]))


def _ways(ctx):
    for way in ctx.WAYS:
        bed = ctx.bed()
        out = way == "record"
        her = bed.put("rested", out=out)
        if out:
            bed.far(2 * GH, 40)
        else:
            bed.run(1.5 * GH)
        lent = _place(bed)["circuit_ml"]
        was = _blood(bed, her) if not out else her.med["bl"]
        bed.let_out(her, way)
        left = _place(bed)["circuit_ml"]
        if out:
            want = max(0.0, was - lent / her.med.get("bmax", 4000.0))
            ctx.check(lent > 100 and left == 0 and her.med["bl"] <= want + 0.002,
                      "%s: %.0f ml back on her blood clock" % (way, lent))
        else:
            if way == "floor":
                was = 0.59 * her.body.blood_max + lent         # (that way out begins with a wound: her blood set at 0.59)
            ctx.check(lent > 100 and left == 0 and her.body.blood >= min(was, her.body.blood_max) - 1.0,
                      "%s: the %.0f ml in the lines are back in her before she is out" % (way, lent))


def _care(ctx):
    a, b = ctx.beds(2, mind=False)
    ha, hb = a.put("rested"), b.put("rested")
    end = hb.ah.get("end_t")
    ctx.check(b.act("dial", None, ["clamp", 0.3]).ok, "the clamp turns down")
    a.run(GH), b.run(GH)
    ctx.near("the clamp at 0.3: her deficit", hb.med["plt"], 0.3 * ha.med["plt"], rel=0.03)
    ctx.near("the clamp at 0.3: the silk", b.tray("clotsilk"), 0.3 * a.tray("clotsilk"), rel=0.03)
    ctx.check(hb.ah.get("end_t") == end, "a gentler draw never lengthens her stay")
    ctx.check(b.act("spars", 0).ok and b.snap(hb)["rest"] is True, "the spars go down and her arms with them")
    # braked: until a unit comes, whoever stands there
    t0, silk = b.tray("clotsilk"), b.dev["st"]["bob"]
    ctx.check(b.act("brake").ok, "the brake")
    ctx.check(b.tray("clotsilk") < t0 and b.dev["st"]["bob"] < silk, "the strand between trough and spool is lost")
    b.run(20)
    ctx.check(_place(b)["circuit_ml"] == 0, "any stop returns the circuit within 15 s")
    ctx.check(b.release(hb), "the sequence frees her")
    nxt = b.put("rested")
    b.run(20)
    ctx.check(nxt.med.get("plt", 0.0) == 0 and not b.k.restart(b.H, b.hive, b.dev, "a player"), "a stopped spinneret stays stopped for the next woman, and no hand but the hive's starts it")
    ctx.check(b.do("restart"), "a Wright sets it going")
    b.run(20)
    ctx.check(nxt.med.get("plt", 0.0) > 0, "and it draws again")


def _sabotage(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _long(her, bed.now + 14 * GH)                             # (one woman for the whole story)
    bed.run(2 * GH)
    order = _order(bed)
    wrong = bed.act("toggle", None, order[::-1])
    ctx.check(wrong.code == "wrong" and not bed.dev["st"]["seal"], "a wrong order gels the trough and seals nothing")
    bed.wait(31)
    ctx.check(bed.act("toggle", None, order).ok and bed.dev["st"]["seal"] and bed.dev.get("jam"), "the glyphs' order seals the gland")
    plt = her.med["plt"]
    bed.run(GH)
    ctx.check(her.med["plt"] <= plt and _place(bed)["circuit_ml"] == 0, "sealed: nothing is drawn")
    bed.stock("bloom", 0.0)
    ctx.check("unjam" not in bed.open_chores() and not bed.k.unjam(bed.H, bed.hive, bed.dev, bed.unit("wright")), "no bloom in the stores: it stays sealed")
    bed.free("bloom")
    bed.free("stock:bloom")
    bed.eco["stock"]["bloom"] = 2.0
    ctx.check(bed.do("unjam") and not bed.dev["st"]["seal"], "a Wright regrows the gland")
    ctx.near("for one bloom (left in the stores)", bed.stock("bloom"), 1.0, tol=1e-6)
    ctx.check(_order(bed) != [] and not bed.dev.get("jam"), "and the new gland pulses an order of its own")
    # the spool
    bed.run(1.6 * GH)
    ctx.check(bed.dev["st"]["rk"] >= 1 and bed.act("snarl").ok, "the thread thrown over the hooks")
    ctx.check(bed.tray("clotsilk") == 0 and bed.dev["st"]["bob"] == 0, "the bobbin and the rack are ruined")
    bed.run(20)
    ctx.check(bed.tray("clotsilk") == 0 and _place(bed)["circuit_ml"] == 0, "a snarled spinneret winds nothing and draws nothing")
    ctx.check(bed.do("unjam") and bed.stock("bloom") == 1.0, "a Wright threads it again: that costs no bloom")
    # the loot
    bed.tray("clotsilk", 2.4)
    bed.run(2)
    got = bed.act("bobbin", None, 0)
    ctx.check(got.ok and bed.tray("clotsilk") < 1.0, "the bobbins come away in the player's hands, and the hive is short of them")


def _stops(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(GH)
    part = her.body.parts["l_forearm"]
    part["bleed"] = 0.2
    bed.run(1)
    plt = her.med["plt"]
    ctx.check(_place(bed)["hold"] == "bleed" and _place(bed)["eff"] == 0, "an open wound of hers stops the draw at once")
    for _ in range(20):
        part["bleed"] = max(part["bleed"], 0.1)               # (kept open)
        bed.run(1)
    ctx.check(her.med["plt"] <= plt and _place(bed)["circuit_ml"] == 0, "and her blood goes back while it is open")
    part["bleed"] = 0.0
    bed.run(5)
    ctx.check(_place(bed)["hold"] is None, "closed, it draws again")
    bed.bank(0.0)
    bed.run(20)
    ctx.check(_place(bed)["eff"] == 0 and _place(bed)["circuit_ml"] == 0, "a dark deck: it stands still, and nothing of hers is outside her")


# what the drawing must not get wrong: the room round her, where a unit's hands go, that it moves with the tile and only then
MODEL = """
import KIND from './js/hollow/kind_spinneret.js';
import { GRIP } from './js/hollow/pose_spinneret.js';
const P = KIND.parts(1).base, box = [9, 9, 9, -9, -9, -9];
let front = 0, face = 9, body = 0;
for (const m in P) for (const g of P[m]) {
  if (!g) continue;
  const a = g.attributes.position.array;
  for (let i = 0; i < a.length; i += 3) {
    const x = a[i], y = a[i + 1], z = a[i + 2];
    for (let k = 0; k < 3; k++) { box[k] = Math.min(box[k], a[i + k]); box[k + 3] = Math.max(box[k + 3], a[i + k]); }
    if (Math.abs(x) < 0.5 && z < -0.53 && y > 0.1 && y < 2) front++;              // the cell before her: the visitor's, the wright's
    if (m === 'bone') face = Math.min(face, Math.hypot(x, y - 1.45, z + 0.25));    // pale as skin: not near her face
    if (Math.abs(x) < 0.31 && z > -0.3 && z < (y < 0.3 ? 0.17 : 0.28) && y > 0.075 && y < 1.55) body++; // where she stands
  }
}
const hands = {};
for (const j in KIND.service) { const p = KIND.service[j][1]; hands[j] = Math.min(Math.hypot(p[0], p[2]), 9); }
console.log(JSON.stringify({ box, front, face, body, hands, seat: KIND.seats[0], reads: KIND.reads, pose: KIND.pose, grip: GRIP }));
"""


def _model(ctx):
    d = ctx.node(MODEL)
    if d is None:
        return
    b = d["box"]
    ctx.check(-1.46 <= b[0] and b[3] <= 1.46 and b[4] <= 3.9, "the machine keeps to its three metres and under four (%.2f .. %.2f, %.2f high)" % (b[0], b[3], b[4]))
    ctx.check(d["front"] == 0, "the cell before her is free for a Wright and for a visitor")
    ctx.check(d["body"] == 0, "nothing of the machine stands where she stands")
    ctx.check(d["face"] >= 0.25, "no bone nearer her face than a hand's length (%.2f m)" % d["face"])
    ctx.check(min(d["hands"].values()) >= 0.9, "a unit's hands work at the trough, the rack and the rocker, never within reach of her (%s)" % (
        ", ".join("%s %.2f m" % x for x in sorted(d["hands"].items()))))
    ctx.check(sorted(set(d["reads"]) - {"on"}) == sorted(KS.spec("spinneret")["st"]), "the drawing reads exactly what the tile says")


def checks(ctx):
    for part in (_draw, _far, _slack, _ways, _care, _sabotage, _stops, _model):
        part(ctx)
    return ctx.results
