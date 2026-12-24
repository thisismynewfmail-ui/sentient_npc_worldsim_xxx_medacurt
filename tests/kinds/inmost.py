"""Inmost Heart (WP-D1.1): what is the Heart's alone - the two lines and what moves them, the handover, the stop, a new heart
through the full gate, the bled main, the words of its release, and the couch in the browser's model."""
import math

from sentient.hollow import ambient as AMB
from sentient.hollow import cantor as CANTOR
from sentient.hollow import economy as ECO
from sentient.hollow import kindspec as KS
from sentient.hollow import panel as P
from sentient.hollow import panel_text as T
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

# (the design's rate is 0.125 x flow, economy_minds.md 3: the runner asks what share of the row's is due now)
RATE = {"lumen": lambda bed: bed.dev["proc"]["flow"]}


def _arranged(bed, her):
    """What the Cantor's own move does before it carries the outgoing woman away (cantor.move_all)."""
    CANTOR._cs(bed.hive)["heart"].setdefault(bed.dev["id"], {})["released"] = round(bed.now, 1)
    return bed.let_out(her, "transfer")


def _notes(bed, slot=0):
    """Every text of the panel's notes as it stands now (widgets.js shows 160 characters of one)."""
    n = bed.H.s.npcs.active.get((bed.dev.get("occ") or [None])[0])
    v = bed.k.vals(bed.H, bed.hive, bed.dev, slot, n, None)
    return {k: x for k, x in v.items() if isinstance(x, str)}


def _alike(ctx, what, make, secs):
    """The same stretch out of the world in one step and in one-second steps: the machine must end the same."""
    got = []
    for steps in (1, 7, int(secs)):
        bed = make()
        n0 = bed.gained("lumen")
        gel = ECO.stock_of(bed.hive, "gel")
        bed.far(secs, steps=steps)
        pr, st = bed.dev["proc"], bed.dev["st"]
        got.append([pr["flow"], pr["temper"], bed.gained("lumen") - n0, gel - ECO.stock_of(bed.hive, "gel"), pr["unkept_h"],
                    float(bool(pr.get("halt"))), float(st["bpm"]), float(st["bleed"])])
    off = max(abs(a - b) for g in got[:-1] for a, b in zip(g, got[-1]))
    ctx.check(off <= 0.01, "%s: one step of %d s, seven, or one a second end alike (off by %.4f at most; %s against %s)" % (what, secs, off, got[0], got[-1]))
    return got[-1]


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
    ctx.near("flow with her on the couch", bed.line("flow"), 0.4 + 0.6 * 0.8 * (1 - h["fear"]) * h["rest"], rel=0.03)
    ctx.near("temper with her on the couch", bed.line("temper"), 0.2 + 0.4 * h["fear"], rel=0.05)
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
    f0 = bed.line("flow")
    bed.run(50)
    ctx.near("the line itself eases toward the idle beat's 0.25 while they carry her", bed.line("flow"), 0.25 + (f0 - 0.25) * math.exp(-50 / 30.0), tol=0.01)
    ctx.check(CANTOR.heart_flow(bed.hive, bed.dev, bed.now) == 0.25 and bed.tile()["st"]["ho"] == 1 and not bed.tile()["st"]["stop"],
              "a handover: the heart idles on its own beat at flow 0.25")
    ctx.check("handover" in _whats(bed) and "stop" not in _whats(bed) and not bed.eco.get("stumble_t"),
              "a handover is no stop: its own fx, and the hive does not stumble (%s)" % _whats(bed))
    new = bed.put("rested")
    bed.run(3)
    ctx.check(new.held and "handover" in bed.words() and bed.tile()["st"]["ho"] == 0 and bed.tile()["st"]["bpm"] > 40,
              "the new heart takes the beat over at once and knows whose place it was (%d a minute)" % bed.tile()["st"]["bpm"])
    # ... and only the hive's own carrying is one: its order stands while a Keeper walks to her, and whoever is there first stops it
    odd = []
    for way in ("panel", "freed", "rescued", "dark", "broken", "floor", "bound"):
        b = ctx.bed(mind=False)
        w = b.put("rested")
        b.run(2 * GH)
        CANTOR._cs(b.hive)["heart"].setdefault(b.dev["id"], {})["released"] = round(b.now, 1)
        b.let_out(w, way)
        if _whats(b) != ["stop"] or not b.eco.get("stumble_t") or CANTOR.heart_flow(b.hive, b.dev, b.now) != 0.1:
            odd.append((way, _whats(b)))
    ctx.check(not odd, "taken from under the Cantor's order by anyone else, the heart stops all the same (else: %s)" % odd)
    # ... the vital floor's hard mark too, when a cradle is free and it lays her straight into it (a transfer, like the Keeper's)
    b = ctx.bed(mind=False, others=("cradle",))
    w = b.put("rested")
    b.run(2 * GH)
    CANTOR._cs(b.hive)["heart"].setdefault(b.dev["id"], {})["released"] = round(b.now, 1)
    for _ in range(5):
        if any(b.dev["occ"]):
            w.set(blood_loss=0.42)
            b.run(1)
    ctx.check((w.n.d.get("ahold") or {}).get("kind") == "cradle" and _whats(b) == ["stop"] and bool(b.eco.get("stumble_t"))
              and CANTOR.heart_flow(b.hive, b.dev, b.now) == 0.1,
              "failing under the Cantor's order she is laid in a free cradle by the floor, and the heart stops (%s, %s, flow toward %s)"
              % ((w.n.d.get("ahold") or {}).get("kind"), _whats(b), CANTOR.heart_flow(b.hive, b.dev, b.now)))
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
    ctx.check("stop" in _whats(bed) and bed.tile()["st"]["stop"] == 1 and bed.tile()["st"]["bpm"] == 0, "the beat stops for everyone (%s)" % _whats(bed))
    bed.run(6 * GH)
    ctx.near("flow with nobody on the couch", bed.line("flow"), 0.1, tol=0.01)
    ctx.check(not any(bed.dev["occ"]), "nobody is put in her place at once")
    AMB.update(bed.H, bed.hive, bed.now)
    ctx.check([a.get("bpm") for a in bed.eco["amb"]] == [0, 0, 0], "no deck hears a beat (%s)" % [a.get("bpm") for a in bed.eco["amb"]])
    # ... and the woman after her: the muscle idles until a Wright braces it, or for half a game hour
    nxt = bed.put("rested")
    bed.run(2)
    ctx.check(nxt.held and "restart" in bed.open_chores() and bed.tile()["st"]["bpm"] == 40, "after a stop the muscle does not take up a new pulse by itself")
    ctx.check(bed.do("restart") and "restart" in _whats(bed) and "restart" not in bed.open_chores(), "a Wright at the console starts it")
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

    # ---- one long step is many short ones, also where something falls due inside it
    def new_heart():
        b = ctx.bed(mind=False)
        w = b.put("rested")
        b.run(4 * GH)
        b.act("cut", 0)
        b.run(20)
        b.put("rested", out=True)
        return b

    def unseen(bled=False):
        b = ctx.bed(mind=False)
        b.put("rested", out=True)
        b.away()
        b.unit("keeper")
        if bled:
            b.run(3 * GH)
            b.effect("line_zero:flow:2")
            b.dev["st"]["bleed"] = 2
            b.dev["proc"].update(bled_until=b.now + 100.0, cock_t=b.now)
        return b
    got = _alike(ctx, "a new heart after a stop", new_heart, 450)
    ctx.check(not got[5] and got[2] > 0.5, "and the muscle has found her beat on the way (%.2f cells)" % got[2])
    got = _alike(ctx, "Keepers nobody sees", unseen, 550)
    ctx.near("the gel of two visits in eleven game hours", got[3], 0.4, tol=0.001)
    got = _alike(ctx, "a main that runs full again", lambda: unseen(True), 300)
    ctx.check(got[7] == 0 and got[0] > 0.6, "and it is full at the end (flow %.2f)" % got[0])

    # ---- her body failing, or worn out: it idles for her, makes nothing of her, and goes on reading her
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(4 * GH)
    her.set(blood_loss=0.375)
    bed.run(2)
    her.set(fear=0.9)
    bed.hive["alarm"] = 0.7
    n0 = bed.gained("lumen")
    for _ in range(40):
        her.set(blood_loss=0.375, fear=0.9)
        bed.run(5)
    seen = bed.dev["proc"]["her"]
    ctx.check(her.held and her.ah.get("ease") and abs(seen["fear"] - her.feel("fear")) < 0.05 and abs(bed.tile()["st"]["bpm"] - min(140, her.body.hr)) <= 4,
              "eased by the floor she is read as she is: fear %.2f of %.2f, %d beats of %.0f" % (seen["fear"], her.feel("fear"), bed.tile()["st"]["bpm"], her.body.hr))
    ctx.check(abs(bed.line("flow") - 0.25) < 0.02 and bed.gained("lumen") - n0 < 0.001 and "failing" in _notes(bed)["word"],
              "and it idles for her, makes nothing and says so (flow %.2f, %r)" % (bed.line("flow"), _notes(bed)["word"]))
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(4 * GH)
    her.pin(energy=0.2)
    bed.run(10)
    n0 = bed.gained("lumen")
    bed.run(3 * GH)
    ctx.check(abs(bed.line("flow") - 0.25) < 0.02 and bed.gained("lumen") - n0 < 0.001 and "worn out" in _notes(bed)["word"],
              "worn out (the row's stop) she is let be: idle flow %.2f, no cells, %r" % (bed.line("flow"), _notes(bed)["word"]))

    # ---- the couch's dial is care: twin women, the same fear, one of them in a warmed couch
    a, b = ctx.beds(2)
    pair = [x.put("rested") for x in (a, b)]
    ctx.check(bool(b.act("dial", None, ["warm", 36.9])), "a player may warm the couch")
    trace = []
    for x, w in zip((a, b), pair):
        w.set(fear=0.5)
        s0, row_ = w.n.mind.stress, []
        for _ in range(8):
            x.run(25)
            row_.append(w.feel("fear"))
        trace.append((row_, w.n.mind.stress - s0))
    ctx.check(all(y <= x + 1e-9 for x, y in zip(trace[0][0], trace[1][0])) and trace[1][0][-1] < trace[0][0][-1] - 0.02 and trace[1][1] < trace[0][1],
              "warmed, her fear ebbs sooner and never rises for it (%.3f against %.3f after 200 s)" % (trace[1][0][-1], trace[0][0][-1]))
    bed = ctx.bed(mind=False)
    w = bed.put("rested")
    bed.dev.setdefault("p", {})["warm"] = 36.9
    worse = []
    for f0 in (0.0, 0.05, 0.3, 0.8):
        w.n.mind.emotions["fear"] = f0
        for _ in range(100):
            bed.k.feel(bed.H, w.n, w.ah, {}, {}, {"held_d": 0.0}, bed.now, 1.0)
        if w.n.mind.emotions["fear"] > f0 or (f0 and w.n.mind.emotions["fear"] > 0.9 * f0):
            worse.append((f0, w.n.mind.emotions["fear"]))
    ctx.check(not worse, "at any fear the warmth only takes away from it (%s)" % worse)

    # ---- holding on takes an alarm: her modes over the same minutes with and without one, and what the panel says of it
    share, said = {}, {}
    for al in (0.0, 0.6):
        n_, held = 0, 0
        for b in ctx.beds(3):
            w = b.put("rested")
            b.hive["alarm"] = al
            b.run(20)
            for _ in range(50):
                b.hive["alarm"] = al
                b.run(2)
                n_, held = n_ + 1, held + (w.mode == "hold")
            said[al] = _notes(b)["holds"]
        share[al] = held / n_
    ctx.check(share[0.0] == 0.0 and share[0.6] > 0.25, "in a quiet hive she holds nothing down (%.0f %% of the time), with the alarm in her wrists she does (%.0f %%)"
              % (100 * share[0.0], 100 * share[0.6]))
    ctx.check("against the alarm" not in said[0.0] and "No alarm" in said[0.0] and "No alarm" not in said[0.6], "and the panel says which (%r, %r)" % (said[0.0], said[0.6]))

    # ---- a frightened heart names a cause that is one
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.act("cock")
    her.set(fear=0.95)
    bed.run(3)
    log = [e["text"] for e in bed.D.logs.get(bed.dev["id"]) or ()]
    ctx.check(any("her own fear" in x for x in log) and not any("bled" in x for x in log), "a flutter with the main open is still her own fear's (%s)" % log)

    # ---- a damaged record heals
    bad = []
    for junk in ("x", 3, True, [], {"fear": 1}, {"fear": "a", "rest": 1, "hold": 0, "hr": 70}, None):
        for key in ("her", "flow", "temper", "unkept_h", "halt_t", "bled_until", "nid"):
            b = bed.twin()
            b.dev["proc"][key] = junk
            try:
                b.k.vals(b.H, b.hive, b.dev, 0, None, None)
                b.k.amb(b.H, b.hive, b.dev, {}, b.now)
                b.k.work(b.H, b.hive, b.dev, 20.0, b.now)
                b.k.vals(b.H, b.hive, b.dev, 0, None, None)
            except Exception as e:
                bad.append((key, junk, repr(e)[:60]))
    ctx.check(not bad, "a damaged reading is read again, never a crash (%s)" % bad[:3])

    # ---- every note is short enough to be read to its end
    long_, bed = {}, ctx.bed(mind=False)
    for step in range(5):
        if step == 1:
            her = bed.put("rested")
        elif step == 2:
            her.pin(energy=0.2)
        elif step == 3:
            bed.act("cock")
        elif step == 4:
            bed.act("cut", 0)
        bed.run(10)
        long_.update({k: len(x) for k, x in _notes(bed).items() if len(x) > 150})
    ctx.check(not long_, "every text of the panel fits its note, 160 characters (over 150: %s)" % long_)

    # ---- the beat in the walls is hers
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(20)
    AMB.update(bed.H, bed.hive, bed.now)
    ctx.check([a.get("bpm") for a in bed.eco["amb"]] == [2, 2, 2], "and every deck hears it, calm (%s)" % [a.get("bpm") for a in bed.eco["amb"]])
    ctx.check(abs(bed.tile()["st"]["bpm"] - her.body.hr) <= 8, "the tile's beat is her own (%d against %.0f)" % (bed.tile()["st"]["bpm"], her.body.hr))

    # ---- the conduit's cells: 0.125 a game hour x flow (economy_minds.md 3), for a calm woman and a frightened one
    passed = []
    for fear in (0.0, 0.7):
        bed = ctx.bed(mind=False)
        bed.put("rested").pin(fear=fear)
        bed.run(4 * GH, scale=5.0)
        n0, flow, n = bed.gained("lumen"), 0.0, 0
        for _ in range(20):
            bed.run(0.2 * GH, scale=5.0)
            flow, n = flow + bed.dev["proc"]["flow"], n + 1
        passed.append(flow / n)
        ctx.near("light cells a game hour at fear %.1f, 0.125 x flow %.2f x its rate" % (fear, flow / n), (bed.gained("lumen") - n0) / 4.0,
                 0.125 * flow / n * bed.rate(), rel=0.03)
    ctx.check(passed[0] > passed[1] + 0.2, "a frightened heart fills fewer cells (flow %.2f against %.2f)" % (passed[1], passed[0]))

    # ---- ... and the browser is told of the whole one in the socket, neither before it is full nor after it is taken
    bed = ctx.bed(mind=False)
    bed.put("rested")
    bed.run(2)
    seen = [bed.tile()["st"]["cell"]]
    bed.dev["tray"] = {"lumen": 0.97}
    bed.run(5)
    seen.append(bed.tile()["st"]["cell"])
    bed.dev["tray"] = {"lumen": 1.0}
    bed.run(5)
    seen.append(bed.tile()["st"]["cell"])
    bed.dev["tray"] = {}                                              # (carried off down the line)
    bed.run(5)
    seen.append(bed.tile()["st"]["cell"])
    ctx.check(seen == [0, 0, 1, 0], "the cell in the console's socket is the one in the tray (%s)" % seen)

    # ---- the player's tap takes the cell he sees; with the socket empty one comes up out of the battery; care's last ones stay
    def tapped(tray, over, room=True):
        bed = ctx.bed(mind=False)
        bed.put("rested")
        bed.run(2)
        ECO._set_lumen(bed.hive, max(0.0, math.ceil(ECO.care_reserve(bed.hive)) + over))
        bed.dev["tray"] = {"lumen": tray} if tray else {}
        bed.k.work(bed.H, bed.hive, bed.dev, 0.0, bed.now)
        was, cell, can_add = ECO.lumen_total(bed.hive), bed.tile()["st"]["cell"], P._can_add
        if not room:
            P._can_add = lambda *a: False
        try:
            did = bed.act("tap")
        finally:
            P._can_add = can_add
        return bed, did, (cell, bed.tile()["st"]["cell"]), float(bed.dev["tray"].get("lumen", 0.0)), ECO.lumen_total(bed.hive) - was

    def why(bed):
        """What the panel's machine tab says beside the verb it does not offer."""
        words = bed.panel(tab="machine").labels
        return [w for w in words if "cell" in w or "Tapped" in w or w == T.WHY["reserve"]]

    bed, did, seen, tray, bank = tapped(1.0, 5)
    ctx.check(did.ok and seen == (1, 0) and tray == 0 and bank == 0 and "socket" in did.text,
              "a tap takes the cell out of the socket and leaves the battery alone (%r, socket %s, tray %.2f, battery %+.2f)" % (did, seen, tray, bank))
    again = bed.act("tap")
    ctx.check(not again.ok and "Tapped already today." in why(bed), "and once a day only (%r)" % why(bed))
    bed, did, seen, tray, bank = tapped(0.4, 5)
    ctx.check(did.ok and seen == (0, 0) and tray == 0.4 and bank == -1 and "socket" not in did.text,
              "with none standing there it is drawn out of the battery (%r, tray %.2f, battery %+.2f)" % (did, tray, bank))
    for full in (1.0, 0.4):
        bed, did, seen, tray, bank = tapped(full, 0)
        ctx.check(not did.ok and seen[0] == seen[1] == int(full) and tray == full and bank == 0 and why(bed) == [T.WHY["reserve"]],
                  "at care's reserve it is refused, in words that hold beside a cell in the socket and without one (%r, socket %s)" % (why(bed), seen))
    bed, did, seen, tray, bank = tapped(1.0, 5, room=False)
    ctx.check(did.code == "full" and seen == (1, 1) and tray == 1 and bank == 0 and "tap_t" not in bed.dev["proc"],
              "a full pack leaves it standing (%r, socket %s)" % (did, seen))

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
    ctx.check(not [w for w in ("ham" + "mock", "wo" + "mb", "sac(", "'sac'", " sac ") if w in low], "an open valve of bone, leaves and cables: none of the refused images")
    got = ctx.node("""
      import K, { CUT, HUNG, muscle } from './js/hollow/kind_inmost.js';
      const s = K.seats[0], q = K.parts(1), names = Object.keys(q.base);
      const g = muscle(1).attributes, P = g.position, N = g.normal, W = g.aW; let n = 0, o = 0;
      for (let k = 0; k < P.count; k++) if (W.getX(k) > 0) { n++; if (P.getX(k) * N.getX(k) + (P.getY(k) - 1.55) * N.getY(k) + P.getZ(k) * N.getZ(k) > 0) o++; }
      const out = o / n;
      console.log(JSON.stringify({ seat: s, origin: K.origin, names, cut: CUT, out, hung: HUNG, variant: K.variant({ g: { ax: [0, 0, 0] } }) }));
    """)
    if got is None:
        ctx.check(True, "(no Node here: the model's seat not compared)")
        return ctx.results
    ctx.check(got["hung"] == "inmost:" + got["variant"], "the console's own signs (the cell, the drip at the cock) go by the variant the device manager names (%s, %s)"
              % (got["hung"], got["variant"]))
    ctx.check(got["out"] > 0.8, "the muscle's skin faces out: a stroke draws it in, never over the arteries on it (%.2f)" % got["out"])
    # (06_look.md 2.5: a tall woman's back, hair and skirt reach 0.3 m behind her seat; the valve's frame stands 0.17 out)
    ctx.check(got["seat"][2] - 0.3 > got["cut"] + 0.17, "all of her is in front of the wall the valve stands in (%.2f against %.2f)" % (got["seat"][2] - 0.3, got["cut"] + 0.17))
    pos, yaw = ctx.k.body_at(bed.dev, 0, her.n)
    hub = bed.dev["hub"]
    f = int(bed.dev["f"])
    face = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}[f]
    # the model's local -z is the way it faces; its origin lies on the column's axis (the hub cell's corner)
    want = [hub[0] - face[0] * got["seat"][2], hub[1] + got["seat"][1], hub[2] - face[1] * got["seat"][2]]
    ctx.check(max(abs(a - b) for a, b in zip(pos, want)) < 0.02, "the couch in the model is where the server lays her (%s, %s)" % (pos, want))
    out = (bed.dev["a"][0] + 0.5 - want[0], bed.dev["a"][2] + 0.5 - want[2])          # (from her seat to the landing's console)
    ahead = (-math.sin(yaw), -math.cos(yaw))
    ctx.check((ahead[0] * out[0] + ahead[1] * out[1]) / math.hypot(*out) > 0.98, "she faces the landing (%.2f, %.2f toward %.1f, %.1f)" % (ahead + out))
    return ctx.results


def world(ctx, w):
    ctx.check(w.dev["st"].get("bpm", 0) >= 40, "the heart beats in the real hive (%s)" % w.dev["st"])
