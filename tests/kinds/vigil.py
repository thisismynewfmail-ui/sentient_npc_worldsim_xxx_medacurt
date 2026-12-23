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

    # ---- 9. the light rule: the picture of her light moves by steps the eye can bear
    vals, d = [], 0.0
    for i in range(1, len(lit)):
        d = max(d, abs(lit[i] - lit[i - 1]))
    ctx.check(d <= 4.0 + 1e-6, "her light moves at most 4 levels a clock second (%.2f)" % d)
    js = ctx.js("kind")
    if len(js) > 4000:                                  # (the model is there: the stub has none)
        ctx.check("glowStep" in js or "pulseStep" in js, "the model lights only through the light rule")
    ctx.check(V.light_at(bed.H, bed.dev["a"]) > 0.3, "the light of the hive's Vigils can be asked for at any place (%.2f here)" % V.light_at(bed.H, bed.dev["a"]))
    ctx.check(all(math.isfinite(x) for x in lit), "finite")
    return ctx.results


def world(ctx, w):
    ctx.check(w.dev["st"].get("lt", 0) > 0 or not any(w.dev["occ"]), "whoever stands in the glass lights the hall (%s)" % w.dev["st"].get("lt"))
