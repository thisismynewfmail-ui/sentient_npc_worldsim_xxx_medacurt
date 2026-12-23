"""Inmost Heart (WP-D1.1): what is the Heart's alone - the two lines and what moves them, the handover, the stop, a new heart
through the full gate, the bled main, the words of its release, and the couch in the browser's model."""
import math

from sentient.hollow import ambient as AMB
from sentient.hollow import cantor as CANTOR
from sentient.hollow import economy as ECO
from sentient.hollow import kindspec as KS
from sentient.hollow import panel as P
from sentient.hollow.klines.inmost import LINES

REACH = {
    "chore:keep": lambda bed, her, t: bed.dev["proc"].update(unkept_h=4.5),
    "phrase": lambda bed, her, t: bed.act("speak", 0, "breathe") if t < 1 else None,
    "alarm": lambda bed, her, t: bed.hive.update(alarm=0.0 if t < 2 else 0.8),
    "handover": lambda bed, her, t: her.ah.update(came="handover") if t < 1 else None,
    "hold": lambda bed, her, t: (bed.hive.update(alarm=0.6), her.set(fear=0.1, anger=0.7, defiance=0.8)),
    "flutter": lambda bed, her, t: her.set(fear=0.95),
    "drift": lambda bed, her, t: her.set(energy=0.35, fear=0.0),
    "listen": lambda bed, her, t: her.set(fear=0.05, curiosity=0.9),
    "despair": lambda bed, her, t: her.set(sadness=0.9, fear=0.2, hope=0.0),
}


def _arranged(bed, her):
    """What the Cantor's own move does before it carries the outgoing woman away (cantor.move_all)."""
    CANTOR._cs(bed.hive)["heart"].setdefault(bed.dev["id"], {})["released"] = round(bed.now, 1)
    return bed.let_out(her, "transfer")


def _whats(bed):
    return [m["what"] for m in bed.fx("hollow_heart")]


def checks(ctx):
    GH = ctx.GH
    # ---- the two lines (economy_minds.md 2.2): the documented targets, from her fear, her rest, the deck's calm, the alarm
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.line("calm", 0.8)
    her.pin(hold=0.0)
    for _ in range(12):
        her.set(fear=0.25)
        bed.run(GH)
    h = bed.dev["proc"]["her"]
    ctx.near("flow with her in it", bed.line("flow"), 0.4 + 0.6 * 0.8 * (1 - h["fear"]) * h["rest"], rel=0.03)
    ctx.near("temper with her in it", bed.line("temper"), 0.2 + 0.4 * h["fear"], rel=0.05)
    calm, scared = bed, ctx.bed(mind=False)
    s = scared.put("rested")
    scared.line("calm", 0.8)
    s.pin(hold=0.0)
    for _ in range(12):
        s.set(fear=0.9)
        scared.run(GH)
    ctx.check(scared.line("flow") < calm.line("flow") - 0.08 and scared.line("temper") > calm.line("temper") + 0.15,
              "her fear costs the halls warmth and sharpens the hive (flow %.2f against %.2f, temper %.2f against %.2f)"
              % (scared.line("flow"), calm.line("flow"), scared.line("temper"), calm.line("temper")))

    # ---- a handover: 0.25 for a minute of the clock, then the new heart
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(4 * GH)
    _arranged(bed, her)
    bed.run(4)
    ctx.check(CANTOR.heart_flow(bed.hive, bed.dev, bed.now) == 0.25 and bed.tile()["st"]["ho"] == 1 and not bed.tile()["st"]["stop"],
              "a handover: the heart idles on its own beat at flow 0.25")
    ctx.check("handover" in _whats(bed) and "stop" not in _whats(bed) and not bed.eco.get("stumble_t"),
              "a handover is no stop: its own fx, and the hive does not stumble (%s)" % _whats(bed))
    new = bed.put("rested")
    bed.run(3)
    ctx.check(new.held and "handover" in bed.words() and bed.tile()["st"]["ho"] == 0 and bed.tile()["st"]["bpm"] > 40,
              "the new heart takes the beat over at once and knows whose place it was (%d a minute)" % bed.tile()["st"]["bpm"])
    late = ctx.bed(mind=False)
    x = late.put("rested")
    late.run(GH)
    _arranged(late, x)
    late.run(70)
    ctx.check(CANTOR.heart_flow(late.hive, late.dev, late.now) == 0.1 and late.tile()["st"]["stop"] == 1,
              "a handover nobody comes to is a stopped heart after its minute (flow toward 0.1)")

    # ---- she is lifted out with nobody to take her place
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(4 * GH)
    lab = P.compiled("inmost").verbs["cut"].label
    ctx.check(lab == "Lift her out of the heart" and bed.offers(0)[("cut", 0)].hold == 3.0, "the release is %r, held 3 s" % lab)
    t0, a0 = bed.now, bed.hive["alarm"]
    ctx.check(bool(bed.act("cut", 0)) and not her.held, "the player lifts her out of the heart")
    ctx.near("the alarm of it: a freed woman's 0.35 and a stopped heart's 0.30", bed.hive["alarm"] - a0, 0.65, tol=0.02)
    ctx.near("the hive's decisions stumble for a game hour", bed.eco.get("stumble_t", 0) - t0, GH, tol=4.0)
    ctx.check("stop" in _whats(bed) and bed.tile()["st"]["stop"] == 1, "the beat stops for everyone (%s)" % _whats(bed))
    bed.run(6 * GH)
    ctx.near("flow with nobody in it", bed.line("flow"), 0.1, tol=0.01)
    ctx.check(not any(bed.dev["occ"]), "nobody is put in her place at once")
    AMB.update(bed.H, bed.hive, bed.now)
    ctx.check([a.get("bpm") for a in bed.eco["amb"]] == [0, 0, 0], "no deck hears a beat (%s)" % [a.get("bpm") for a in bed.eco["amb"]])
    # ... and the woman after her: the muscle idles until a Wright braces it, or for half a game hour
    nxt = bed.put("rested")
    bed.run(2)
    ctx.check(nxt.held and "restart" in bed.open_chores() and bed.tile()["st"]["bpm"] == 40, "after a stop the muscle does not take up a new pulse by itself")
    ctx.check(bed.do("restart") and "restart" in _whats(bed) and "restart" not in bed.open_chores(), "a Wright at the window's rim starts it")
    bed.run(GH)
    ctx.check(bed.line("flow") > 0.4, "and warmth moves again (flow %.2f)" % bed.line("flow"))

    # ---- who may be the next heart: the full gate of its row, never less
    row = KS.SPECS["inmost"]["entry"]
    good = dict(med={"strain": 0.1, "grade": {"nerve": 0.7}}, body={"energy": 0.9, "hunger": 0.1, "temp": 36.8}, held_h=60.0)

    def gate(**over):
        d = {k: dict(v) if isinstance(v, dict) else v for k, v in good.items()}
        for k, v in over.items():
            if isinstance(v, dict):
                d[k].update(v)
            else:
                d[k] = v
        c = KS.context(med=d["med"], body=d["body"], now=0.0)
        c["held_h"] = d["held_h"]
        return bool(KS.test(row, c))
    bad = {"tired": dict(body={"energy": 0.6}), "hungry": dict(body={"hunger": 0.5}), "cold": dict(body={"temp": 36.0}),
           "unsteady": dict(med={"grade": {"nerve": 0.4}}), "strained": dict(med={"strain": 0.3}), "new": dict(held_h=20.0)}
    ctx.check(gate() and not any(gate(**v) for v in bad.values()),
              "a new heart is rested, fed, warm, steady and two days held (let in otherwise: %s)" % [k for k, v in bad.items() if gate(**v)])

    # ---- the bled main
    bed = ctx.bed(mind=False)
    bed.put("rested")
    bed.run(4 * GH)
    f0 = bed.line("flow")
    ok1, early = bed.act("cock"), bed.act("closecock")
    bed.run(10)
    ok2 = bed.act("closecock")
    bed.run(10)
    ctx.check(bool(ok1) and not early and bool(ok2) and bed.line("flow") <= 0.2 + 1e-6,
              "bleeding the main: the cock, the froth's 8 s, the cock again; flow %.2f -> %.2f" % (f0, bed.line("flow")))
    bed.run(2 * GH + 5)
    ctx.check(bed.tile()["st"]["bleed"] == 0 and bed.line("flow") > 0.3, "two game hours later it runs full again (flow %.2f)" % bed.line("flow"))
    bed.act("cock")
    ctx.check("bleed" in bed.open_chores() and bed.do("bleed") and bed.tile()["st"]["bleed"] == 0, "a Wright shuts an air cock left open")

    # ---- the beat in the walls is hers
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(20)
    AMB.update(bed.H, bed.hive, bed.now)
    ctx.check([a.get("bpm") for a in bed.eco["amb"]] == [2, 2, 2], "and every deck hears it, calm (%s)" % [a.get("bpm") for a in bed.eco["amb"]])
    ctx.check(abs(bed.tile()["st"]["bpm"] - her.body.hr) <= 8, "the tile's beat is her own (%d against %.0f)" % (bed.tile()["st"]["bpm"], her.body.hr))

    # ---- the conduit's cells: the row's 0.125 a game hour at a full flow, so 0.125 x what the heart really passes
    bed = ctx.bed(mind=False)
    bed.put("rested")
    bed.run(6 * GH, scale=5.0)
    n0, flow, n = bed.gained("lumen"), 0.0, 0
    for _ in range(20):
        bed.run(0.2 * GH, scale=5.0)
        flow, n = flow + bed.dev["proc"]["flow"], n + 1
    ctx.near("light cells a game hour against 0.125 x flow x its rate", (bed.gained("lumen") - n0) / 4.0, 0.125 * flow / n * bed.rate(), rel=0.03)

    # ---- the player's words reach her, and she answers them with the kind's own lines
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(3)
    n0 = len(her.said)
    ctx.check(bool(bed.act("speak", 0, "breathe")), "a visitor may speak to her")
    bed.run(3)
    own = [t for pair in LINES["inmost.phrase"] for t in pair]
    ctx.check([t for t in her.said[n0:] if t in own], "and she answers in her own words (%s)" % (her.said[n0:],))

    # ---- the browser's model: her couch where the server lays her, nothing of the refused images
    src = ctx.js("kind") + ctx.js("pose")
    low = src.lower()
    ctx.check(not [w for w in ("ham" + "mock", "wo" + "mb", "sac(", "'sac'", " sac ") if w in low], "a chamber of ribs, valves and cables: none of the refused images")
    got = ctx.node("""
      import K from './js/hollow/kind_inmost.js';
      const s = K.seats[0], q = K.parts(1), names = Object.keys(q.base);
      console.log(JSON.stringify({ seat: s, origin: K.origin, names }));
    """)
    if got is None:
        ctx.check(True, "(no Node here: the model's seat not compared)")
        return ctx.results
    pos, yaw = ctx.k.body_at(bed.dev, 0, her.n)
    hub = bed.dev["hub"]
    f = int(bed.dev["f"])
    face = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}[f]
    # the model's local -z is the way it faces; its origin lies on the column's axis (the hub cell's corner)
    want = [hub[0] - face[0] * got["seat"][2], hub[1] + got["seat"][1], hub[2] - face[1] * got["seat"][2]]
    ctx.check(max(abs(a - b) for a, b in zip(pos, want)) < 0.02, "the couch in the model is where the server lays her (%s, %s)" % (pos, want))
    ctx.check(abs(math.cos(yaw) * face[1] + math.sin(yaw) * face[0]) > 0.99, "she faces the landing")
    return ctx.results


def world(ctx, w):
    ctx.check(w.dev["st"].get("bpm", 0) >= 40, "the heart beats in the real hive (%s)" % w.dev["st"])
