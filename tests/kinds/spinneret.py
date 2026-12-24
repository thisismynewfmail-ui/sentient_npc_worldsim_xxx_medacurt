"""Clot Spinneret (WP-D4.2): what is the Spinneret's alone (plan.md WP-D4.2, controls.md 4.2.2, economy_minds.md R1-R8): the
draw and its floor, the circuit that always comes back, the thread and its will, the two ways to hurt the machine and
what each costs the hive to put right."""
import os

from sentient.hollow import dev_spinneret as DEV
from sentient.hollow import devices as D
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


def _far_loss(ctx):
    """A woman who has lost some blood: the hold on it let go, and the room to lend, as she makes it back."""
    for loss in (0.05, 0.08, 0.095, 0.12):
        out = []
        for bed, steps in zip(ctx.beds(3, mind=False), (1, 30, 1500)):
            her = bed.put("rested", out=True)
            her.med["bl"], her.med["bl_t"] = loss, bed.now
            bed.far(150, steps)
            out.append((her.med["plt"], her.med["bl"], _place(bed)["circuit_ml"] / CIRCUIT, bed.tray("clotsilk")))
        ctx.check(all(max(v) - min(v) <= 0.01 for v in zip(*out)), "a blood loss of %.3f: three hours in one step, in 30, in 1500 (%s)" % (
            loss, " / ".join(str([round(v, 3) for v in o]) for o in out)))


def _over(ctx):
    """Her session's end out of the world: nothing works her place past it, so what the lines hold goes back at it."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested", out=True)
    end = her.sm["taken"]["end_t"]
    bed.far(end - bed.now - 5, 20)
    lent, was = _place(bed)["circuit_ml"], her.med["bl"]
    bed.far(6, 6)
    bed.far(4, 4)
    st, held = bed.dev["st"], bed.dev["occ"][0] == her.nid
    ctx.check(lent > 100 and held and _place(bed)["circuit_ml"] == 0 and her.med["bl"] < max(0.001, was - 0.03) + 0.001,
              "her session over out of the world: the %.0f ml are back in her while she still stands there" % lent)
    occ = [{"slot": 0, "world": False, "med": her.med, "id": her.nid}]
    ctx.check(st["sp"] == 0 and bed.k.eco_units(bed.hive, bed.dev, "ichor", occ) == 0, "and the machine stands still and asks for no ichor")
    # in the world: by the machine's own clock, whether she stays in it or not
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(70)
    _long(her, bed.now + 1)
    plt = her.med["plt"]
    bed.run(5)
    mid = _place(bed)["circuit_ml"]
    bed.run(14)
    ctx.check(0 < mid < 200 and _place(bed)["circuit_ml"] == 0 and her.med["plt"] <= plt + 0.004, "in the world it runs back within 15 s (%.0f ml left after 5 s), and nothing more is drawn" % mid)


def _dry(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(60)
    bed.stock("ichor", 0.0)
    bed.run(3)
    plt, silk = her.med["plt"], bed.tray("clotsilk")
    bed.run(GH)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
    ctx.check(her.med["plt"] <= plt + 1e-9 and bed.tray("clotsilk") == silk and _place(bed)["circuit_ml"] == 0, "no ichor: nothing would set, so nothing is drawn, and her blood is back in her")
    ctx.check("gland is dry" in v["word"] and v["gland"] == "dry" and v["turns"] == "still" and v["pace"] == 0, "and the panel says so (%s)" % v["word"])
    bed.free("ichor")
    bed.eco["stock"]["ichor"] = 200.0
    bed.run(20)
    ctx.check(her.med["plt"] > plt and _place(bed)["eff"] > 0, "ichor in the stores again: it goes on by itself")
    # half of what it asks: half the draw, half the silk, the two in step
    a, b = ctx.beds(2, mind=False)
    ha, hb = a.put("rested"), b.put("rested")
    real, b.k.ichor = b.k.ichor, (lambda dev: 0.5 if dev is b.dev else real(dev))
    try:
        a.run(GH), b.run(GH)
        load = b.panel(0).vals["toll"]["v"]
    finally:
        del b.k.ichor
    ctx.near("half its ichor: her deficit against a full draw's", hb.med["plt"] / ha.med["plt"], 0.5, rel=0.03)
    ctx.near("and the load on her (0.5: the hive's ordinary pace)", load, 0.25, tol=0.02)


def _failing(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(70)
    D.mark_failing(bed.H, her.n, "energy", bed.now)
    bed.run(2)
    bed.leave(her)
    her.sm["failing"] = {"v": "energy", "t": bed.now}
    plt, silk = her.med["plt"], bed.tray("clotsilk")
    bed.far(GH, 25)
    ctx.check(her.med["plt"] <= plt + 1e-9 and bed.tray("clotsilk") <= silk + 1e-9 and _place(bed)["circuit_ml"] == 0 and _place(bed)["hold"] == "ease",
              "a failing woman out of the world is not drawn on, and her blood is back in her")


def _load(ctx):
    """What the panel calls the load on her is what is drawn: nothing drawn, no load."""
    for how in ("draws", "floor", "wound", "lines", "eased"):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.run(70)
        if how in ("floor", "lines"):
            her.med["plt"] = 0.35
            bed.run(20)
        if how == "wound":
            her.body.parts["l_forearm"]["bleed"] = 0.2
            bed.run(1)
        if how == "lines":
            ctx.check(bed.act("withdraw", 0).ok and bed.dev["st"]["ln"] == 0, "the lines withdrawn: the tile says so")
        if how == "eased":
            her.n.d["ahold"]["ease"] = "blood loss"             # (the floor's mark, before any tick has read it)
        load, pace = bed.panel(0).vals["toll"]["v"], bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)["pace"]
        ctx.check((abs(load - 0.5) < 0.05 and pace > 0.9) if how == "draws" else (load == 0 and pace == 0), "%s: the load on her is what is drawn (%.2f, pace %.2f)" % (how, load, pace))


def _lines(ctx):
    bed = ctx.bed(mind=False)
    seen = [bed.dev["st"]["ln"]]
    her = bed.put("rested")
    bed.run(5)
    seen.append(bed.dev["st"]["ln"])
    bed.act("rinse", 0)
    bed.run(17)
    seen.append(bed.dev["st"]["ln"])
    bed.act("withdraw", 0)
    seen.append(bed.dev["st"]["ln"])
    bed.do("restart")
    bed.run(5)
    seen.append(bed.dev["st"]["ln"])
    ctx.check(seen == [0, 2, 1, 0, 2], "the lines on the tile: on their rails, filled, rinsed, withdrawn, set again by the Wright (%s)" % seen)
    ctx.check(bed.act("spars", 0).ok and bed.dev["st"]["rest"], "the spars lowered for her")
    bed.let_out(her)
    ctx.check(bed.dev["st"]["rest"] is False and bed.dev["st"]["ln"] == 0, "she is out: the spars stand raised again, the lines are on their rails")


def _notices(ctx):
    bed = ctx.bed(mind=False)
    bed.dev.setdefault("proc", {})["wound"] = 12.4
    her = bed.put("rested", out=True)
    bed.far(10, 10)
    bed.come(her)
    bed.events.clear()
    bed.run(60)
    got = [t for t, _, w in bed.events if w == "bobbin"]
    ctx.check(len(got) == 1 and int(bed.dev["proc"]["wound"]) == 13, "others' bobbins on the rack are no news to her; the one she fills is (%d)" % len(got))
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(120)
    bed.events.clear()
    bed.act("brake")
    bed.run(60)
    got = [w for _, _, w in bed.events]
    ctx.check(got.count("still") == 1 and got.count("chill") == 1, "a stop: the quiet, and once the cold of her blood coming back (%s)" % got)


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
    bed.run(0.9 * GH)
    ctx.check(_place(bed)["hold"] == "clot" and her.med["plt"] <= plt, "closed, it leaves the new clot alone for an hour")
    bed.run(0.2 * GH)
    ctx.check(_place(bed)["hold"] is None and _place(bed)["eff"] > 0, "and then it draws again")
    out = []
    for far, steps in zip(ctx.beds(3, mind=False), (1, 7, 500)):         # (the hour runs out while nobody is near)
        her2 = far.put("rested", out=True)
        far.k.place(far.dev, 0).update(hold="faint", rest=["woozy", far.now + 0.6 * GH])
        far.far(2 * GH, steps)
        out.append(her2.med["plt"])
    ctx.check(max(out) - min(out) < 0.002 and abs(out[0] - 1.4 * 0.08) < 0.004,
              "out of the world too, to the second, in one step or many (%s)" % ", ".join("%.3f" % x for x in out))
    bed.bank(0.0)
    bed.run(20)
    ctx.check(_place(bed)["eff"] == 0 and _place(bed)["circuit_ml"] == 0, "a dark deck: it stands still, and nothing of hers is outside her")


def _at_her_stops(ctx):
    """Whatever the player does to the machine while she has nothing left to give, it draws nothing from her."""
    for name in ("spars", "snarl", "toggle", "bobbin", "brake", "rinse"):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.run(30)
        her.med["plt"] = 0.35
        bed.dev.setdefault("tray", {})["clotsilk"] = 1.0
        bed.run(5)
        bed.act(name, 0 if name in ("spars", "rinse") else None, _order(bed) if name == "toggle" else 0 if name == "bobbin" else None)
        plt, drew = her.med["plt"], 0.0
        for _ in range(30):
            bed.run(1)
            drew = max(drew, _place(bed)["eff"])
        ctx.check(drew == 0 and her.med["plt"] <= plt + 1e-6, "at her floor, after \"%s\", it still draws nothing (%.2f, %.4f -> %.4f)" % (name, drew, plt, her.med["plt"]))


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
    if (Math.abs(x) < 0.31 && z > -0.3 && z < (y < 0.3 ? 0.17 : 0.28) && y > 0.095 && y < 1.55) body++; // where she stands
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


# what moves, run as the game runs it (the real build and frame, the materials left out): every moving piece carried by its own matrix
MOVING = """
globalThis.document = { createElement: () => ({ getContext: () => new Proxy({}, { get: (t, k) => (k === 'createImageData' || k === 'getImageData' ? (a, b, w, h) => ({ data: new Uint8ClampedArray(4 * (w || a) * (h || b)) }) : () => ({ addColorStop() {} })), set: () => true }) }) };
const THREE = await import(DATA.three), KIND = (await import('./js/hollow/kind_spinneret.js')).default, { DeviceVisuals } = await import('./js/hollow/devices.js');
const mat = new THREE.MeshBasicMaterial(), mats = {}, named = (k) => mats[k] || (mats[k] = Object.assign(new THREE.MeshBasicMaterial(), { name: k })), D = Object.create(DeviceVisuals.prototype);
Object.assign(D, { S: { g: { quad: new THREE.PlaneGeometry(1, 1) }, m: new Proxy({}, { get: (t, k) => (k === 'mv' ? () => mat : named(String(k))) }) }, frameN: 1 });
const start = (st) => {
  const dev = { yaw: 0, ox: 0, oy: 0, oz: 0, cos: 1, sin: 0, seed: 3, ph: 0, u: { uLL: { value: 1 }, uGlowC: new THREE.Color() }, st: Object.assign({}, KIND.demo.st, st), cfg: {}, pw: 1, pwK: 1, glowK: 1, look: {} };
  const v = { grp: new THREE.Group(), att: new THREE.Group(), nears: [], gdv: { uI: 0.001 } };
  KIND.build(D, dev, v); dev.vis = v;
  return { dev, v, t: 0 };
};
const run = (o, s, each, who = null) => { for (let i = 0; i < s * 30; i++) { D.frameN++; o.t += 1 / 30; KIND.frame(D, o.dev, o.v, { dt: 1 / 30, t: o.t, full: true, occ: [who] }); if (each) each(); } };
const W = new THREE.Vector3(), skins = (v) => { const L = []; v.grp.traverse((m) => { const u = m.userData && m.userData.dv; if (u && u.uBones) L.push([m.geometry, u.uBones]); }); return L; };
const points = (v, fn) => { for (const [g, B] of skins(v)) { const p = g.attributes.position, k = g.attributes.aK; for (let i = 0; i < p.count; i++) fn(W.fromBufferAttribute(p, i).applyMatrix4(B[Math.round(k.getX(i))])); } };
const out = { box: [9, 9, 9, -9, -9, -9], body: 0, front: 0, face: 9, bones: 0 };
const o = start({ sp: 1 });
out.bones = Math.max(...skins(o.v).map(([g, B]) => (B.length === 24 ? Math.max(...g.attributes.aK.array) + 1 : 99)));
for (let n = 0; n < 24; n++) {                                                     // two turns of the wheel, the spars up and down
  o.dev.st.rest = n > 11;
  run(o, 0.37);
  points(o.v, (p) => {
    ['x', 'y', 'z'].forEach((c, k) => { out.box[k] = Math.min(out.box[k], p[c]); out.box[k + 3] = Math.max(out.box[k + 3], p[c]); });
    if (Math.abs(p.x) < 0.5 && p.z < -0.53 && p.y > 0.1 && p.y < 2) out.front++;
    out.face = Math.min(out.face, Math.hypot(p.x, p.y - 1.45, p.z + 0.25));
    if (Math.abs(p.x) < 0.31 && p.z > -0.3 && p.z < 0.28 && p.y > 0.075 && p.y < 1.9) out.body++;
  });
}
// one chain: the wheel's angle against the spindle's, and the server's own turns
let w0 = o.v.s.wheel, s0 = o.v.s.spin, w = 0; run(o, 3); w0 = o.v.s.wheel; s0 = o.v.s.spin;
run(o, 2, () => { let d = o.v.s.wheel - w0; if (d < 0) d += 2 * Math.PI; w += d; w0 = o.v.s.wheel; });
out.wheel = w / 2; out.spin = (o.v.s.spin - s0) / 2;
// no power: everything comes to a stop
const dark = start({ sp: 1 }); run(dark, 5); dark.dev.pw = 0; run(dark, 20); w0 = dark.v.s.wheel; run(dark, 2); out.stopped = Math.abs(dark.v.s.wheel - w0);
// the seal: the claws' points draw together, its light and its clue go out
const tips = (v) => { const [g, B] = skins(v)[0], p = g.attributes.position, k = g.attributes.aK, low = {}; for (let i = 0; i < p.count; i++) { const b = Math.round(k.getX(i)); if (b >= 10 && b < 15 && (!low[b] || p.getY(i) < low[b].y)) low[b] = new THREE.Vector3().fromBufferAttribute(p, i); }
  const mid = {}, at = {}; for (let i = 0; i < p.count; i++) { const b = Math.round(k.getX(i)); if (b >= 10 && b < 15) { W.fromBufferAttribute(p, i).applyMatrix4(B[b]); (at[b] || (at[b] = [])).push(Math.hypot(W.x - B_AXIS[0], W.z - B_AXIS[1])); } }
  return Object.values(at).map((a) => Math.max(...a)).reduce((a, b) => a + b, 0) / 5; };
const B_AXIS = [-1.14, -0.11];
const seal = start({ sp: 0.8, seal: false }); let lamp = 0; run(seal, 8, () => { lamp = Math.max(lamp, seal.v.clue.uI); }); out.open = tips(seal.v); out.lamp = lamp; out.core = seal.v.gdv.uI;
seal.dev.st.seal = true; run(seal, 12); lamp = 0; run(seal, 5, () => { lamp = Math.max(lamp, seal.v.clue.uI); }); out.shut = tips(seal.v); out.lamp1 = lamp; out.core1 = seal.v.gdv.uI;
// the silk: nothing wound, half, full; its colour the look's (tube 13: the first winding, T_WIND)
const reach = (i, T) => { let r = 0; const p = T.pos, n = T.per * 3; const c = [0, 0, 0]; for (let k = 0; k < T.ring; k++) for (let j = 0; j < 3; j++) c[j] += p[i * n + k * 3 + j] / T.ring; for (let k = 0; k < T.ring; k++) r = Math.max(r, Math.hypot(p[i * n + k * 3] - c[0], p[i * n + k * 3 + 1] - c[1], p[i * n + k * 3 + 2] - c[2])); return r; };
const silk = start({ bob: 0.05 }); run(silk, 6); out.thin = reach(13, silk.v.thread); silk.dev.st.bob = 1; silk.dev.cfg.sheen = '#40ff40'; run(silk, 6); out.thick = reach(13, silk.v.thread);
out.green = silk.v.sheen.g > 3 * silk.v.sheen.r;
// the two lines, on a woman's arms (two joints are all of her it asks for): out, rinsed, filled; what runs in them
const elbow = (s) => { const j = new THREE.Object3D(); j.position.set(s * 0.42, 1.12, 0.02); j.rotation.x = 1.3; j.scale.setScalar(0.055); j.updateMatrixWorld(true); return j; };
const her = { j: { elbowL: elbow(-1), elbowR: elbow(1) }, B: { armW: 4, armD: 4, lowerArm: 6 } }; D._model = (e) => (e ? her : null); D._raise = () => {};
const size = (T, i) => { const n = T.per * 3, lo = [9, 9, 9], hi = [-9, -9, -9]; for (let k = 0; k < n; k++) { lo[k % 3] = Math.min(lo[k % 3], T.pos[i * n + k]); hi[k % 3] = Math.max(hi[k % 3], T.pos[i * n + k]); } return Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]); };
const midY = (T, i) => { let y = 0; for (let k = 0; k < T.per; k++) y += T.pos[(i * T.per + k) * 3 + 1] / T.per; return y; };
const ln = start({ sp: 1, ln: 2 }), T = ln.v.blood; run(ln, 8, null, 1); out.lineMat = ln.v.att.children.map((m) => m.material && m.material.name);
out.full = [size(T, 0), size(T, 1), size(T, 2), size(T, 3)]; out.red = [ln.v.bloodDv.uColor.r, ln.v.bloodDv.uI];
const go = [0, 0]; let y0 = [midY(T, 4), midY(T, 5)]; run(ln, 3, () => { for (const k of [0, 1]) { const y = midY(T, 4 + k); go[k] += Math.sign(y - y0[k]); y0[k] = y; } }, 1); out.go = go;      // (they hang down to the rails: down is out)
Object.assign(ln.dev.st, { sp: 0, ln: 1 }); run(ln, 12, null, 1); out.rinsed = [size(T, 0), size(T, 1), size(T, 2), size(T, 3), size(T, 4), size(T, 5)]; out.dull = [ln.v.bloodDv.uColor.r, ln.v.bloodDv.uI];
ln.dev.st.ln = 0; run(ln, 12, null, 1); out.away = [0, 1, 2, 3, 4, 5].map((i) => size(T, i));
console.log(JSON.stringify(out));
"""


def _moving(ctx):
    d = ctx.node(MOVING, {"three": "file://" + os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "web", "lib", "three.module.min.js"))})
    if d is None:
        return
    b = d["box"]
    ctx.check(d["bones"] <= 24, "a draw's moving pieces are handed 24 matrices, no more and no fewer, and use no other (%d)" % d["bones"])
    ctx.check(-1.5 <= b[0] and b[3] <= 1.5 and b[4] <= 3.95, "turning, the machine keeps to its three metres (%.2f .. %.2f, %.2f high)" % (b[0], b[3], b[4]))
    ctx.check(d["body"] == 0 and d["front"] == 0, "nothing that moves passes where she stands, or through the cell before her (%d, %d points)" % (d["body"], d["front"]))
    ctx.check(d["face"] >= 0.25, "nothing that moves comes near her face (%.2f m)" % d["face"])
    ctx.check(abs(d["spin"] - DEV.SPIN_RAD) < 0.1 and abs(d["wheel"] * 16 / 3 - d["spin"]) < 0.1, "one chain: at the full draw the spindles turn as fast as the panel says, 16 turns to 3 of the wheel (%.2f, %.2f rad/s)" % (d["spin"], d["wheel"]))
    ctx.check(d["stopped"] < 1e-3, "without power the wheel stands still (%.4f rad in 2 s)" % d["stopped"])
    ctx.check(d["shut"] < d["open"] - 0.02, "sealed, the claws clench over the core (%.3f -> %.3f m from its middle)" % (d["open"], d["shut"]))
    ctx.check(d["lamp"] > 0.5 and d["lamp1"] < 0.02 and d["core"] > 0.1 and d["core1"] < 0.01, "and its light and the clue's go out (%.2f -> %.2f, %.2f -> %.2f)" % (d["core"], d["core1"], d["lamp"], d["lamp1"]))
    ctx.check(d["thick"] > 1.8 * d["thin"] and d["green"], "the silk on the live spindles grows with what is wound, in the silk's own colour (%.0f -> %.0f mm)" % (d["thin"] * 1000, d["thick"] * 1000))
    ctx.check("cryst" in d["lineMat"] and "vein" not in d["lineMat"] and min(d["full"]) > 0.05 and d["red"][0] > 0.3 and d["red"][1] > 0.3,
              "the lines with her blood in them are solid and red, day or night (%s, red %.2f, light %.2f)" % (d["lineMat"], d["red"][0], d["red"][1]))
    ctx.check(d["go"][0] < -20 and d["go"][1] > 20, "it runs out of her left arm and back into her right one (%s)" % d["go"])
    ctx.check(min(d["rinsed"][:4]) > 0.05 and max(d["rinsed"][4:]) < 1e-6 and d["dull"][0] < 0.08 and d["dull"][1] < 0.08,
              "rinsed they are still in her arms, dark, and nothing runs (red %.2f, light %.2f)" % tuple(d["dull"]))
    ctx.check(max(d["away"]) < 1e-6, "withdrawn there is no line at her arms")


def checks(ctx):
    for part in (_draw, _far, _far_loss, _over, _dry, _failing, _load, _lines, _notices, _slack, _ways, _care, _sabotage, _stops, _at_her_stops, _model, _moving):
        part(ctx)
    return ctx.results
