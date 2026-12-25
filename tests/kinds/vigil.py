"""Vigil Lantern (WP-D2.6): what is the lantern's alone (docs/hollow-kinds/vigil.md) - her light, her eyes, what she lets the hive see.

The night shift, the blink-rests and the end of her light are one closed form; the relay is a chain of causes: her light reaches a
stranger, her heart jumps, seconds later the hive knows - unless she looked away, or somebody saw to it that it cannot."""
import math

GH = 50.0
NOON, DUSK = 6.0 * GH, 14.0 * GH            # clock 0 is 06:00: noon, 20:00


def _at(bed, hour):
    """The stand-in's clock moved on to `hour` o'clock (of the next day it comes)."""
    c = bed.H.s.clock
    c.t += ((hour - 6.0) * GH - c.t) % (24.0 * GH)


def _stranger(bed, her, d=5.0, oid=None, **over):
    """Somebody from outside, d metres before the glass, in her sight."""
    pos = her.n.pos
    pc = dict({"kind": "person", "id": oid or bed.H.s.player.id, "dist": d, "pos": (pos[0], pos[1], pos[2] - d)}, **over)
    her.n.percepts = [pc]
    if pc["id"] == bed.H.s.player.id:
        bed.H.s.player.pos = [pos[0], pos[1], pos[2] - d]
    return pc


def _sight(bed, her, t):
    _stranger(bed, her)


def _averts(bed, her, t):
    _stranger(bed, her)
    her.set(anger=0.9, fear=0.0)
    her.pin(avert=0.8)


def _dark(bed, her, t):
    s = bed.dev["proc"]["s"][0]
    if t > 3 and s["dark"] is None:
        s["eye"] = 0.5999


def _blink(bed, her, t):
    s = bed.dev["proc"]["s"][0]
    if t < 1:
        _at(bed, 12.0)
    elif t < 3:
        s["t0"] = bed.now - 4.0 * GH + 61.5


def _night(bed, her, t):
    her.set(energy=0.3, fear=0.0)


def _charge(bed, her, t):
    bed.tray("lumen", 1.0)


REACH = {"sight": _sight, "flare": _sight, "hollow_seen": _sight, "avert": _averts, "guide": lambda bed, her, t: (_stranger(bed, her), her.set(defiance=1.0, fear=0.0, hope=0.8)),
         "dark": _dark, "blink": _blink, "doze": _night, "verb:cell": _charge}


def checks(ctx):
    from sentient.hollow import dev_vigil as V

    # ---- 1. her light is what she feels
    s = dict(V.FRESH)

    class N:
        class body:
            unconscious = False

        class mind:
            emotions = {}
    k = ctx.k
    want = lambda m, **em: (setattr(N.mind, "emotions", em), k.feels(N, {"m": m}, s)[0])[1]
    ctx.near("calm, her light", want("watch"), 11.0)
    ctx.near("asleep", want("doze"), 7.0)
    ctx.near("despairing", want("despair"), 6.0)
    ctx.near("terrified", want("watch", fear=1.0), 8.0)
    ctx.near("a flare of hope", want("flare"), 14.0)
    ctx.near("hope over fear", want("flare", fear=1.0), 14.0)

    # ---- 2. her eyes: 0.075 a game hour, a 60 s rest every four hours by day, none by night
    ctx.near("strain after a game hour", V.watch(0.0, NOON, NOON + GH, NOON)[0], 0.075)
    eye, dark, saw = V.watch(0.0, NOON - 2 * GH, NOON + 6 * GH, NOON - 2 * GH)
    ctx.near("a day shift: 280 s watched of 400 (two blink-rests), its strain", eye, 0.075 * 280 / GH - 2 * 0.075, tol=1e-6)
    ctx.check(dark is None and saw == 280.0, "a day shift never goes dark (%s, %.0f s watched)" % (dark, saw))
    eye, dark, saw = V.watch(0.0, DUSK, DUSK + 8 * GH, DUSK)
    ctx.check(dark is not None and abs(dark - DUSK - 400.0) < 0.01, "a whole night's watch ends at exactly 0.6 (dark after %s s)" % (dark and round(dark - DUSK, 2)))
    a = V.watch(0.1, 477.0, 477.0 + 390.0, 400.0)
    b = (0.1, None, 0.0)
    for i in range(390):
        b = V.watch(b[0], 477.0 + i, 478.0 + i, 400.0)
    ctx.near("390 one-second steps against one of 390 s, over a rest and into the night", b[0], a[0], tol=1e-6)

    # ---- 3. the relay: a stranger in her light, the flare, and seconds later the hive knows
    def scene(**kw):
        bed = ctx.bed()
        _at(bed, 12.0)
        her = bed.put("calm")
        bed.run(5)
        if kw.get("creative"):
            bed.H.s.player.gamemode = "creative"
        if kw.get("act"):
            r = bed.act(kw["act"], 0 if kw["act"] == "hood" else None)
            ctx.check(r.ok, "%s: %s" % (kw["act"], r.text))
        if kw.get("avert") is not None:
            her.pin(avert=kw["avert"])
        lit, t0 = [], bed.now
        for _ in range(16):
            _stranger(bed, her, d=kw.get("d", 5.0))
            bed.run(1)
            lit.append(bed.dev["st"]["lt"])
        return bed, her, bed.eco.get("seen") or [], bed.words(), lit, t0

    bed, her, seen, words, lit, t0 = scene()
    ctx.check("sight" in words and max(lit) >= 13.0, "a stranger in her light: her heart jumps and the hall lights up (%s, up to %.1f)" % ("sight" in words, max(lit)))
    ctx.check(len(seen) == 1 and 3.0 <= seen[0]["t"] - t0 <= 9.0, "the hive has it once, %s s later (%d)" % (round(seen[0]["t"] - t0, 1) if seen else "?", len(seen)))
    ctx.check(len(bed.fx("hollow_seen")) == 1, "the bead runs along the stalk once (%d)" % len(bed.fx("hollow_seen")))
    n = scene(avert=0.8)
    ctx.check(not n[2] and n[0].dev["st"]["rel"] == 1, "she turns her eyes away: nothing is reported, the relay is blank (rel %d)" % n[0].dev["st"]["rel"])
    ctx.check(not scene(creative=True)[2] and "sight" not in scene(creative=True)[3], "the player hidden in creative mode is never seen, never reported (F-6)")
    ctx.check(not scene(d=15.5)[2], "nobody beyond her light is seen (15.5 m at light 11-14)")
    ctx.check(not scene(act="blind")[2], "the relay cut: she sees, the hive does not")
    ctx.check(not scene(act="hood")[2], "hooded: nothing is reported")
    ctx.check(not scene(act="shade")[2], "the shade down: no light, nothing seen")

    # ---- 3b. at 60x somebody who stays before the glass is not news every half second (bed.run: one server tick, a clock minute)
    bed = ctx.bed()
    _at(bed, 7.0)
    her = bed.put("calm")
    from sentient.hollow import devices as DV
    H, k = bed.H, DV.KINDS["vigil"]
    words, sent, t0 = [], len(bed.fx("hollow_seen")), H.s.tick_n
    for _ in range(240):                                       # (four real minutes: ten game days' worth of standing there)
        H.s.tick_n += 20
        H.s.clock.t += 60.0
        _stranger(bed, her)
        her.n.body.energy = 1.0
        s = bed.dev["proc"]["s"][0]
        s["dark"], s["eye"] = None, 0.0
        words += k.tick(H, bed.hive, bed.dev, 0, her.n, her.ah, 60.0, H.now()) or []
    mins = (H.s.tick_n - t0) * 0.05 / 60.0
    ctx.check(words.count("sight") <= mins + 1 and words.count("blink") <= mins + 1,
              "at 60x a word at most once a real minute (%d sights, %d rests in %.0f minutes)" % (words.count("sight"), words.count("blink"), mins))
    ctx.check(1 <= len(bed.fx("hollow_seen")) - sent <= 2 * mins + 1, "and a sighting at most twice (%d)" % (len(bed.fx("hollow_seen")) - sent))

    # ---- 3d. she shows the way out though nobody stands there yet; a strain written on her from outside darkens her
    bed = ctx.bed()
    _at(bed, 7.0)
    her = bed.put("calm")
    her.n.percepts = []
    her.pin(guide=1.0)
    bed.run(3)
    ctx.check(bed.dev["st"]["gd"] in (-1, 1), "nobody in her light: her eyes rest on the way out (gd %r)" % bed.dev["st"]["gd"])
    her.ah["eye"] = 0.7
    bed.run(3)
    ctx.check(bed.dev["proc"]["s"][0]["dark"] is not None, "eyes past their stop, however they came there: her light is dark")

    # ---- 3c. what a hidden player does to the glass is never held against anybody, then or two game hours later
    for verb, arg in (("hood", 0), ("shade", None), ("blind", None)):
        bed = ctx.bed()
        _at(bed, 7.0)
        bed.put("calm")
        bed.run(3)
        bed.H.s.player.gamemode = "creative"
        was = float(bed.hive.get("alarm") or 0.0)
        ok = bed.act(verb, arg).ok
        bed.run(110)
        ctx.check(ok and float(bed.hive.get("alarm") or 0.0) <= was and not bed.dev.get("sab") and not bed.eco.get("seen"),
                  "creative, %s: no alarm, no trace, nobody reported (alarm %.2f, sab %r)" % (verb, float(bed.hive.get("alarm") or 0.0), bed.dev.get("sab")))

    # ---- 4. a blank eye is noticed: she who keeps averting is replaced sooner, never kept longer
    bed = ctx.bed()
    _at(bed, 12.0)
    her = bed.put("calm")
    end = her.ah["end_t"]
    her.pin(avert=0.8)
    for _ in range(6):
        _stranger(bed, her)
        bed.run(10, scale=1.0)
    ctx.check(her.ah["end_t"] < end - GH if her.held else True, "blank for a game hour: her session ends early")

    # ---- 5. dark: the perch rises under her, the light is out, the hive moves her on
    bed = ctx.bed()
    _at(bed, 12.0)
    her = bed.put("rested")
    bed.run(5)
    bed.dev["proc"]["s"][0]["eye"] = 0.5995
    bed.run(6)
    st = bed.dev["st"]
    ctx.check(st["perch"] == 1 and st["lt"] == 0.0 and "dark" in bed.words(), "at 0.6 her light goes out and the perch takes her weight (light %s, perch %s)" % (st["lt"], st["perch"]))
    ctx.check(not her.held or her.ah["end_t"] <= bed.now, "and her session is over")

    # ---- 6. her charge: a cell a shift; the player takes it once it is full; the battery's reserve is untouched
    bed = ctx.bed()
    her = bed.put("calm")
    bed.run(5)
    r = bed.act("cell")
    ctx.check(not r.ok, "no cell from a lamp not yet full (%s)" % (r.text or r.code))
    bed.tray("lumen", 1.0)
    was = bed.hive.get("lumen", 0)
    r = bed.act("cell")
    ctx.check(r.ok and bed.tray("lumen") < 0.05 and abs(bed.hive.get("lumen", 0) - was) < 0.05, "full, it gives a lumen cell and the battery keeps its own (%s; %s then %s)" % (r.text, was, bed.hive.get("lumen", 0)))

    # ---- 7. looped, blinded, shaded: until the Wright's round, or two game hours
    bed = ctx.bed()
    her = bed.put("calm")
    bed.run(3)
    for v in ("junction",):
        r = bed.act(v)
        ctx.check(r.ok, "the junction opens (%s)" % r.text)
    bed.D.log(bed.dev, "seen", who="Someone", place="the vestibule")
    bed.dev["proc"]["jn"] = 2
    r = bed.act("close")
    ctx.check(r.ok and bed.dev["st"]["loop"] == 1, "sealed over a caught frame, the picture loops (%s)" % r.text)
    bed.run(2.2 * GH, scale=5.0)
    ctx.check(bed.dev["st"]["loop"] == 0, "and lives again two game hours later")
    bed.act("blind"), bed.act("shade")
    ctx.check(bed.dev["st"]["rel"] == 2 and bed.dev["st"]["shade"] == 1, "blinded and shaded")
    k.service(bed.H, bed.hive, bed.dev)
    ctx.check(bed.dev["st"]["rel"] == 0 and bed.dev["st"]["shade"] == 0, "a service mends both")

    # ---- 8. a hood lasts an hour; a perch and warm air save her strength
    bed = ctx.bed()
    _at(bed, 12.0)
    her = bed.put("calm")
    bed.run(10)
    ctx.check(bed.act("hood", 0).ok, "her eyes hooded")
    e = her.ah["eye"]
    bed.run(30)
    ctx.check(her.ah["eye"] <= e, "under it her eyes rest (%.4f, then %.4f)" % (e, her.ah["eye"]))
    bed.run(30)
    ctx.check(bed.dev["st"]["hood"] == 0, "after a game hour the hive draws the lids up")
    s = bed.dev["proc"]["s"][0]
    d0 = k.drain_h(bed.dev, s)
    bed.act("perch", 0), bed.act("vent", 0)
    ctx.near("seated, warm air at her feet: what the watch takes of her", k.drain_h(bed.dev, s) / d0, 0.54)

    # ---- 8b. eased by the vital floor: the panel says so and does not claim that she is sending
    her.n.d["ahold"]["ease"] = "blood"
    v = k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
    ctx.check(v["word"] == "eased" and v["drain_x"] == 0.0 and v["eye_x"] == 0.0, "eased, the panel says that nothing runs (%s)" % v["word"])
    her.n.d["ahold"].pop("ease")

    # ---- 10. the junction can be looped again and again: each time the hive shuts it, it is keyed anew
    bed = ctx.bed()
    bed.put("calm")
    bed.run(3)
    for n, how in enumerate(("its two hours over", "a Wright's round", "once more")):
        got = [bed.act(v) for v in ("junction", "catch", "close")]
        ctx.check(all(r.ok for r in got) and bed.dev["st"]["loop"] == 1, "loop %d (%s): junction, frame, seal (%s)" % (n + 1, how, [r.text for r in got]))
        if n == 1:
            k.service(bed.H, bed.hive, bed.dev)
        bed.run(2.2 * GH, scale=5.0)
        bed.wait(40)
        bed.run(1)

    # ---- 11. one life, near or far: her strength too, and the panel's forecast is the hour she really goes dark
    def shift(e0, far, secs=395):
        bed = ctx.bed()
        _at(bed, 7.0)
        her = bed.put("calm")
        her.n.percepts = []
        her.n.body.energy = e0
        bed.run(1)
        t0, says = bed.now, k.left(bed.dev, k.look(bed.H, bed.dev), bed.now, 8 * GH)[2]
        if far:
            bed.leave(her)
            bed.away()
        s = bed.dev["proc"]["s"][0]
        for _ in range(secs):
            bed.run(1)
            if s["dark"] is not None or s["nid"] is None:
                break
        return says, (s["dark"] or bed.now) - t0, s["en"]
    a, b = shift(0.45, False), shift(0.45, True)
    ctx.check(abs(a[0] - a[1]) < 3.0 and abs(b[0] - b[1]) < 3.0, "the panel's forecast against the clock: near %.0f s and %.0f, far %.0f and %.0f" % (a[0], a[1], b[0], b[1]))
    a, b = shift(0.9, False, 300), shift(0.9, True, 300)
    ctx.check(abs(a[2] - b[2]) < 0.005, "what six hours leave her, near and far: %.3f, %.3f" % (a[2], b[2]))

    # ---- 12. the hive's own captives are no news: only one who is loose
    from sentient.hollow import hooks as HK
    for stage in ("pen", "taken", "gallery", "loose"):
        bed = ctx.bed()
        _at(bed, 7.0)
        her = bed.put("calm")
        bed.run(5)
        her.pin(avert=0.0)
        o = bed.woman("rested")
        o.n.d["taken"]["stage"] = stage
        o.sm.setdefault("taken", {})["stage"] = stage
        if stage == "gallery":
            o.n.d["display"] = {"by": "hive"}
        if stage == "taken":
            bed.hive.setdefault("orders", []).append({"id": o.nid})
        o.n.pos = [her.n.pos[0], her.n.pos[1], her.n.pos[2] - 6.0]
        for _ in range(20):
            pc = {"kind": "person", "id": o.nid, "pos": tuple(o.n.pos), "dist": 6.0}
            HK.percept(bed.H.s.npcs, her.n, o.n, pc)
            her.n.percepts = [pc]
            bed.run(1)
        sent, what = len(bed.fx("hollow_seen")), [x["what"] for x in k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)["sees"]]
        ctx.check((sent > 0 and what == ["a runaway"]) if stage == "loose" else (sent == 0 and "sight" not in bed.words() and what == ["held"]),
                  "a captive (%s) in her light: %d sightings, the panel calls her %s" % (stage, sent, what))

    # ---- 13. she always learns that her light went out, whichever clock finds it first; and only once
    for first in ("tick", "work"):
        bed = ctx.bed()
        _at(bed, 7.0)
        her = bed.put("calm")
        bed.run(5)
        s, H, got = bed.dev["proc"]["s"][0], bed.H, []
        s["eye"] = 0.5995
        for _ in range(3):
            H.s.clock.t += 1.0
            if first == "work":
                k.work(H, bed.hive, bed.dev, 1.0, H.now())
            got += k.tick(H, bed.hive, bed.dev, 0, her.n, her.ah, 1.0, H.now())
        ctx.check(got.count("dark") == 1, "%s first at the dark moment: she is told %d time(s)" % (first, got.count("dark")))

    # ---- 14. asleep or out cold: her eyes are shut and rest, nothing is sent, the panel says so; no water for her then
    bed = ctx.bed()
    _at(bed, 21.0)
    her = bed.put("calm")
    bed.run(5)
    H, s = bed.H, bed.dev["proc"]["s"][0]
    s["eye"] = her.ah["eye"] = e = 0.3
    for _ in range(20):
        H.s.clock.t += 1.0
        her.ah["m"] = "doze"
        _stranger(bed, her)
        k.tick(H, bed.hive, bed.dev, 0, her.n, her.ah, 1.0, H.now())
    v = k.vals(H, bed.hive, bed.dev, 0, her.n, her.sm)
    ctx.check(s["eye"] < e and v["word"] == "asleep" and bed.dev["st"]["rel"] == 3 and not bed.fx("hollow_seen"),
              "dozing: her eyes rest (%.3f), the relay is blank (%s, rel %s)" % (s["eye"], v["word"], bed.dev["st"]["rel"]))
    her.n.body.thirst, her.n.body.unconscious, her.n.body.consciousness = 0.4, True, 0.1
    r = bed.act("water", 0)
    k.water(H, bed.hive, bed.dev)
    ctx.check(not r.ok and her.n.body.thirst == 0.4, "out cold: no water, from the player or a Drone (%s)" % (r.text or r.code))

    # ---- 15. a blink-rest is shown: the lids are down on the machine too, and lift by themselves; the player's hood is another
    bed = ctx.bed()
    _at(bed, 12.0)
    her = bed.put("rested")
    her.n.percepts = []
    bed.run(1)
    bed.dev["proc"]["s"][0]["t0"] = bed.now - (V.BLOCK_S - V.REST_S) + 2.0
    a = bed.dev["st"]["hood"]
    bed.run(5)
    v = k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
    ctx.check(a == 0 and bed.dev["st"]["hood"] == 1 and v["word"] == "resting" and not v["by_hand"], "the hive's blink-rest: lids down, %s" % v["word"])
    bed.run(60)
    ctx.check(bed.dev["st"]["hood"] == 0 and not any("lids" in str(x) for x in bed.dev.get("log") or ()), "and up again")

    # ---- 16. a stopped lantern: no light, no strain, nothing sent; a fresh one shows her light at once
    bed = ctx.bed()
    _at(bed, 7.0)
    her = bed.put("calm")
    v = k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
    raw = ctx.bed()
    _at(raw, 7.0)
    w = raw.put("calm")
    raw.dev["proc"], raw.dev["st"] = {}, k.st0(raw.dev)
    ctx.check(k.vals(raw.H, raw.hive, raw.dev, 0, w.n, w.sm)["lt"] == 11.0, "her light reads right before anything was worked out")
    ctx.check(v["lt"] == 11.0, "she has just stepped in: her light reads %.1f" % v["lt"])
    bed.run(5)
    bed.dev["st"]["on"] = False
    e = bed.dev["proc"]["s"][0]["eye"]
    for _ in range(12):
        _stranger(bed, her)
        bed.run(1)
    ctx.check(bed.dev["st"]["lt"] == 0.0 and bed.dev["proc"]["s"][0]["eye"] <= e and not bed.fx("hollow_seen"), "stopped: dark, no strain, nothing sent")

    # ---- 17. a record half written in a save is made whole
    from sentient.core import errors
    for junk in ({}, {"t0": "x", "at": None, "eye": "no", "rep": None, "dark": "x", "sg": {"id": "p"}}, {"rep": [], "seal": None, "at": 5}):
        bed = ctx.bed()
        _at(bed, 7.0)
        her = bed.put("calm")
        bed.run(3)
        bed.dev["proc"]["s"] = [dict(junk, nid=her.nid)]
        said, was = [], errors.report
        errors.report = lambda *a, **kw: said.append(a)
        try:
            bed.run(10)
            r = bed.act("perch", 0)
        finally:
            errors.report = was
        ctx.check(not said and r.ok and bed.dev["st"]["lt"] > 5.0, "junk in her record (%s): %d errors, the perch %s" % (sorted(junk), len(said), r.ok))

    # ---- 19. the junction's clue is on the machine from the start: nobody has opened a panel, an empty lantern or a lit one
    from sentient.hollow import panel as P
    for held in (False, True):
        bed = ctx.bed()
        _at(bed, 7.0)
        if held:
            bed.put("calm")
        bed.run(5)
        want = P.clue_st(bed.H, bed.hive, bed.dev)
        a, b = bed.D.state(bed.hive, bed.dev)["st"].get("clue"), bed.D.tile(bed.hive, bed.dev)["st"].get("clue")
        ctx.check(isinstance(a, dict) and isinstance(a.get("loop"), (int, float)) and a == b == want,
                  "%s lantern, its panel never opened: its eyes show the frame's beat (%s, tile %s, the lock's %s)" % ("a lit" if held else "an empty", a, b, want))
        bed.act("junction")
        ctx.check(bed.D.state(bed.hive, bed.dev)["st"].get("clue") == want, "and the same beat once a panel was open")

    # ---- 20. the hood's hour runs out while the player holds something else: that button is not what strains her eyes
    bed = ctx.bed()
    _at(bed, 7.0)
    her = bed.put("calm")
    bed.run(5)
    bare = P.exposure(bed.H, bed.hive, bed.dev, 0, k)["eye"]
    bed.act("hood", 0)
    under = P.exposure(bed.H, bed.hive, bed.dev, 0, k)["eye"]
    bed.H.s.clock.t = bed.dev["proc"]["hood_t"] + V.BLANK_S - 1.0
    a = P.exposure(bed.H, bed.hive, bed.dev, 0, k)["eye"]
    bed.H.s.clock.t += 2.0                                   # (held: the clock went on, the machine's own beat has not come yet)
    b = P.exposure(bed.H, bed.hive, bed.dev, 0, k)["eye"]
    bed.run(2)
    c = P.exposure(bed.H, bed.hive, bed.dev, 0, k)["eye"]
    ctx.check(bare > 0 and under == a == b == 0.0 and c > 0, "her eyes' load: %.3f, hooded %.3f, a second before the hour %.3f, a second after %.3f, the lids up again %.3f" % (bare, under, a, b, c))

    # ---- 9. the light rule: the picture of her light moves by steps the eye can bear
    vals, d = [], 0.0
    for i in range(1, len(lit)):
        d = max(d, abs(lit[i] - lit[i - 1]))
    ctx.check(d <= 4.0 + 1e-6, "her light moves at most 4 levels a clock second (%.2f)" % d)
    js = ctx.js("kind")
    if len(js) > 4000:                                  # (the model is there: the stub has none)
        ctx.check("glowStep" in js or "pulseStep" in js, "the model lights only through the light rule")
    # ---- 18. the machine and the server mean the same side, and a unit's hand works on the machine, not in the air
    got = ctx.node("""
const K = (await import('./js/hollow/kind_vigil.js')).default, P = (await import('./js/hollow/poses.js')), out = {};
await import('./js/hollow/pose_vigil.js');
for (const gd of [1, -1]) { const o = {}; K.hx(null, { seed: 1 }, { s: { gd, perch: 0, duck: 0, hope: 0 } }, 0, o, {}); out['gz' + gd] = o.gz[0]; }
const base = K.parts(1).base; out.near = {};
for (const job in K.service) {
  const p = K.service[job][1]; let d = 9;
  for (const mat in base) for (const g of base[mat]) { const q = g.attributes.position; for (let i = 0; i < q.count; i++) d = Math.min(d, Math.hypot(q.getX(i) - p[0], q.getY(i) - p[1], q.getZ(i) - p[2])); }
  out.near[job] = d;
}
console.log(JSON.stringify(out));
""")
    if got is not None:
        ctx.check(got["gz1"] < -0.5 and got["gz-1"] > 0.5, "her eyes go to the side she means (her right is the picture's left: %.1f / %.1f)" % (got["gz1"], got["gz-1"]))
        ctx.check(all(d < 0.08 for d in got["near"].values()), "a unit's hand meets the machine at each of its work points (%s)" % got["near"])
    # ---- 21. the net lies ON what she wears on her arms, or on her bare arm, on the people the game draws, in every cut of sleeve: no
    # thread runs through it, none begins or ends in the air
    from sentient.items import clothing
    got = ctx.node("""
class Ctx2D { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} fillRect() {} drawImage() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Ctx2D(this)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
(await import('./js/reg.js')).setReg({ clothes: DATA, items: {} });
const { HumanModel } = await import('./js/person.js'); await import('./js/folk/index.js');
const { cut } = await import('./js/hollow/kind_vigil.js'), out = [];
const top = (k) => ({ outer_top: { k: 'clothes:' + k, col: '#7a4a90' } });
const WHO = [['a blouse', 1.67, 'slim', 0.2, top('blouse')], ['a blouse, broad', 1.92, 'sturdy', 0.6, top('blouse')], ['puffed sleeves', 1.67, 'slim', 0.2, top('frilly_blouse')], ['puffed, broad', 1.86, 'classic', 0.5, top('frilly_blouse')],
  ['a tshirt', 1.67, 'slim', 0.2, top('tshirt')], ['a coat', 1.6, 'classic', 0.3, { ...top('blouse'), jacket: { k: 'clothes:wool_coat', col: '#444444' } }], ['a kimono', 1.67, 'slim', 0.2, top('kimono')], ['a work dress', 1.5, 'skinny', 0.1, top('work_dress')], ['a sundress', 1.67, 'thin_skin', 0.25, top('sundress')]];
for (const [name, h, form, fat, outfit] of WHO) {
  const m = new HumanModel({ sex: 'f', age: 28, h, w: 60, fat, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit, seed: 909, form });
  const v = { loc: new Float32Array(4096), tag: new Uint8Array(4096), of: null }, B = m.B, t0 = performance.now(); cut(m, v); const ms = performance.now() - t0;
  let n = 0; for (let i = 0; i < 1300 / 3; i++) if (v.tag[i * 3 + 2] || v.loc[i * 6] || v.loc[i * 6 + 3]) n = i + 1;
  const g = m.body.geometry, P = g.attributes.position, I = g.attributes.skinIndex, K = g.attributes.skinWeight, ix = g.index, bones = m.skeleton.bones, arms = n - 6;
  const tris = [0, 1].map((q) => {
    const d = q ? 'R' : 'L', J = m.skeleton.boneInverses[bones.indexOf(m.j['shoulder' + d])].elements, set = ['shoulder', 'elbow', 'hand'].map((x) => bones.indexOf(m.j[x + d])), all = [];
    const on = (k) => { const w = [K.getX(k), K.getY(k), K.getZ(k), K.getW(k)], b = [I.getX(k), I.getY(k), I.getZ(k), I.getW(k)]; return set.includes(b[w.indexOf(Math.max(...w))]); };
    for (let i = 0; i < ix.count; i += 3) { const t = [0, 1, 2].map((c) => ix.getX(i + c)); if (t.every(on)) all.push(t.map((k) => [P.getX(k) + J[12], P.getY(k) + J[13], P.getZ(k) + J[14]])); }
    return all;
  });
  // the cloth's reach at a height: [least x, greatest x, least z, greatest z] of the cut through her arm there; null above and below it
  const reach = (q, y) => { let r = null; for (const t of tris[q]) for (let c = 0; c < 3; c++) { const a = t[c], b = t[(c + 1) % 3]; if (a[1] === b[1] || (a[1] - y) * (b[1] - y) > 0) continue; const k = (y - a[1]) / (b[1] - a[1]), x = a[0] + (b[0] - a[0]) * k, z = a[2] + (b[2] - a[2]) * k; r = r ? [Math.min(r[0], x), Math.max(r[1], x), Math.min(r[2], z), Math.max(r[3], z)] : [x, x, z, z]; } return r; };
  let inside = 0, air = 0, high = 0;
  for (let i = 0; i < n; i++) {
    const q = i < ARM(n) ? 0 : 1, a = Array.from(v.loc.slice(i * 6, i * 6 + 3)), b = Array.from(v.loc.slice(i * 6 + 3, i * 6 + 6));
    if (i >= arms) { let d = 9; for (let k = 0; k < arms; k++) if (v.tag[k * 3 + 2] === 2) for (const o of [0, 3]) d = Math.min(d, Math.hypot(a[0] - v.loc[k * 6 + o], a[1] - v.loc[k * 6 + o + 1], a[2] - v.loc[k * 6 + o + 2])); high = Math.max(high, d); continue; }
    const el = 1.5 - B.upperArm, wa = v.tag[i * 3] ? el : 0, wb = v.tag[i * 3 + 1] ? el : 0;     // (her arm hangs straight here: the elbow's frame lies el under the shoulder's)
    for (let t = 0; t <= 24; t++) {
      const p = a.map((c, k) => c + (b[k] - c) * t / 24); p[1] += wa + (wb - wa) * t / 24;
      const r = reach(q, p[1]); if (!r) { continue; }
      const off = Math.max(r[0] - p[0], p[0] - r[1], r[2] - p[2], p[2] - r[3]);
      inside = Math.min(inside, off); air = Math.max(air, off);
    }
  }
  out.push([name, n, +inside.toFixed(3), +air.toFixed(3), +high.toFixed(3), +ms.toFixed(1)]);
}
function ARM(n) { return (n - 6) / 2; }
console.log(JSON.stringify(out));
""", clothing.client_templates())
    if got is not None:
        for name, n, inside, air, high, ms in got:      # (under a puff's hem a thread hangs free down to her elbow)
            ctx.check(n > 40 and inside > -0.12 and air < (1.0 if "puff" in name else 0.75) and high < 0.2,
                      "%s: %d threads, the deepest %.2f px in it, the farthest %.2f px off it, the rising ones %.2f px from a pad (measured in %.1f ms)" % (name, n, inside, air, high, ms))
    # ---- 22. the halos of the crown are dimmest exactly while the server takes the frame, by its clock with a panel open and without
    got = ctx.node("""
const { clueStep } = await import('./js/hollow/kind_vigil.js'), { timingOk } = await import('./js/hollow/panel_math.js'), out = [];
for (const off of [null, 4321.7]) for (const loop of [0, 1.457]) {
  let t = 90000.3; const panel = { rtOff: off, rtNow: () => t + off }, s = { clue: 0.01, live: 1 }, seen = [];
  for (let i = 0; i < 600; i++) { t += 1 / 60; clueStep({ hub: { panel } }, { clue: { loop } }, s, { t }, 0); if (i > 60) seen.push([s.clue, timingOk(off === null ? t : t + off, loop)]); }
  seen.sort((a, b) => a[0] - b[0]);
  out.push([seen.slice(0, 20).every((x) => x[1]), seen.slice(-20).every((x) => !x[1]), seen[0][0], seen[seen.length - 1][0]]);
}
const s = { clue: 0.5, live: 1 }; for (const loop of [null, 'x', [], {}, 1e300]) clueStep({}, { clue: { loop } }, s, { t: 5 }, 0);
console.log(JSON.stringify({ out, junk: Number.isFinite(s.clue) }));
""")
    if got is not None:
        ctx.check(all(d and b and hi - lo > 0.5 for d, b, lo, hi in got["out"]) and got["junk"], "the crown's halos: dimmest while the frame can be caught, brightest while it cannot (%s)" % got)
    ctx.check(V.light_at(bed.H, bed.dev["a"]) > 0.3, "the light of the hive's Vigils can be asked for at any place (%.2f here)" % V.light_at(bed.H, bed.dev["a"]))
    ctx.check(all(math.isfinite(x) for x in lit), "finite")
    return ctx.results


def world(ctx, w):
    ctx.check(w.dev["st"].get("lt", 0) > 0 or not any(w.dev["occ"]), "whoever stands in the glass lights the hall (%s)" % w.dev["st"].get("lt"))
