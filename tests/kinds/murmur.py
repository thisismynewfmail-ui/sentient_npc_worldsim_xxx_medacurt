"""Murmur Conduit (WP-D5.3): what is the Murmur's alone - her voice, the veins, the women who hear it, and what comes back
(docs/hollow-kinds/murmur.md; the numbers: economy_minds.md R2-R5 and 7.2, controls.md 4.2.10)."""
import math

GH = 50.0


def _one_session(bed, her, t):
    """U-W reads the calm line after seven game hours, her session is three: at the change the seat stands empty for a beat in
    one world and not in the other, and the slow line carries that gap.  Here one sitting lasts the whole reading, in both."""
    for d in (her.ah, her.sm.get("taken")):                 # (the hold and its mirror in the index: the earlier of the two counts)
        if isinstance(d, dict):
            d["end_t"] = bed.now + 24 * GH


def _flags(her, **kw):
    """Her will flags (ah.hope, ah.silence) as they are read; written into her hold itself: Her.set(hope=) is her feeling."""
    her.ah.update(kw)


def _anew(bed, her):
    """A new session where she sits: the clock of it from now, her voice fresh (what a rest and the next shift would do)."""
    for d in (her.ah, (her.sm.get("taken") if her.n is None else None)):
        if isinstance(d, dict):
            d["end_t"] = bed.now + 3 * GH
    her.med["hoarse"] = 0.0


def _others(bed, n=2, deck=1, who="rested", **over):
    """n women held on another deck, in the world."""
    out = []
    for _ in range(n):
        out.append(bed.put(who, dev=bed.device("frame", deck=deck), **over))
    return out


def _hope_heard(bed, her, t):
    """A listener on another deck, and her own words in the horn: somebody answers."""
    if t < 0.6:
        _others(bed, 1, deck=1)
    _flags(her, hope=1.0, silence=0.0)


def _soothed(bed, her, t):
    if t < 0.6:
        _others(bed, 1, deck=1, fear=0.9)
    for w in bed.women.values():
        if w is not her and w.n is not None and t < 60:
            w.set(fear=max(0.7, w.feel("fear")))
    _flags(her, hope=0.0, silence=0.0)


def _cut(bed, her, t):
    if 2.0 <= t < 2.6:
        bed.effect("cut", arg=1)


def _dry(bed, her, t):
    her.set(hoarse=0.299 if t < 1.0 else her.med.get("hoarse", 0.3), silence=0.0)


def _act(verb):
    def go(bed, her, t):
        if 2.0 <= t < 2.6:
            bed.act(verb)
    return go


REACH = {
    "answer": _hope_heard, "soothe": _soothed, "hush": _cut, "crack": _dry, "drink": _act("water"), "hold": _act("rest"),
    "hope": lambda bed, her, t: her.set(kind=1.0, courage=1.0, willpower=0.9, hoarse=0.05, fear=0.1, hope=0.9),
    "silent": lambda bed, her, t: her.set(anger=0.9, courage=0.9, willpower=1.0, kind=0.0, hoarse=0.1, fear=0.1),
    "listen": lambda bed, her, t: her.set(curiosity=1.0, curious=1.0, intellectual=1.0, anger=0.0, fear=0.0, courage=0.2, willpower=0.2,
                                          hoarse=0.0),
    "hoarse": lambda bed, her, t: her.set(hoarse=0.58, fear=0.1, anger=0.0),
    "U-W": _one_session,
}


def checks(ctx):
    veins(ctx)
    will(ctx)
    voice(ctx)
    listeners(ctx)
    restless(ctx)
    blame(ctx)
    ambient(ctx)
    barred(ctx)
    let_be(ctx)
    worn(ctx)
    far_lights(ctx)
    phrase_out(ctx)
    panel(ctx)
    return ctx.results


def _calm(bed):
    return [bed.line("calm", deck=d) for d in (1, 2, 3)]


def veins(ctx):
    """The calm line of all three decks, a cut vein, and a Wright's service."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested", out=True)
    bed.run(145.0)
    want = 0.4 * (1 - 0.625 * 0.1) * 0.9
    c = _calm(bed)
    ctx.check(max(c) - min(c) < 1e-6 and abs(c[0] - want) < 0.04 * want,
              "one voice out of the world gives every deck 0.4 x (1 - 0.625 x 0.1) x (1 - 0.1) = %.4f of calm (%s)" % (want, c))
    did = bed.act("cut", arg=1)
    ctx.check(bed.dev["st"]["cut"] == 1, "its light goes out as the vein parts, before the machine has worked again")
    _anew(bed, her)
    bed.run(145.0)
    c = _calm(bed)
    ctx.check(did.ok and c[0] < 0.04 and c[1] > 0.95 * want and c[2] > 0.95 * want and bed.tile()["st"]["cut"] == 1,
              "the vein to deck 1 cut: that deck's calm runs out (%.3f), the others keep theirs (%.3f, %.3f); st.cut 1" % tuple(c))
    ctx.check("service" in bed.open_chores() and bed.dev.get("sab"), "a cut vein leaves its record, and opens a Wright's service")
    ctx.check(bed.do("service"), "a Wright's service at it is done")
    _anew(bed, her)
    bed.run(145.0)
    c = _calm(bed)
    ctx.check(c[0] > 0.85 * want and bed.tile()["st"]["cut"] == 0, "the service found and mended the vein: deck 1 hears her again (%.3f)" % c[0])
    for d in (1, 2, 3):
        bed.effect("cut", arg=d)
    bed.run(1.0)
    ctx.check(bed.tile()["st"]["cut"] == 7 and ("cut", None) not in bed.offers(), "every vein cut: st.cut 7, no more to offer")


def will(ctx):
    """Her will, by the numbers the row gives."""
    from sentient.hollow import economy as ECO
    bed = ctx.bed()
    her = bed.put("rested")
    u = {}
    for name, hope, silence in (("script", 0.0, 0.0), ("hope", 1.0, 0.0), ("half", 0.5, 0.0), ("silent", 0.0, 1.0)):
        _flags(her, hope=hope, silence=silence)
        occ = ECO.occ_of(bed.H, bed.dev)[bed.dev["id"]]
        u[name] = 0.4 * bed.k.eco_units(bed.hive, bed.dev, "calm", occ)
    ctx.near("the script read whole gives a deck", u["script"], 0.4, tol=0.002)
    ctx.near("hope slipped in whole costs the hive 0.25 of it", u["script"] - u["hope"], 0.25, tol=0.002)
    ctx.near("half a hope costs half of that", u["script"] - u["half"], 0.125, tol=0.002)
    ctx.check(u["silent"] == 0.0, "her silence gives nothing")


def voice(ctx):
    """The wear of her voice, a drink, a rest, the end of it."""
    from sentient.hollow import dev_murmur as M
    ctx.check(M.soothes({}) == 1.0 and M.soothes({"hoarse": 0.3}) == 1.0 and abs(M.soothes({"hoarse": 0.6}) - 0.5) < 1e-9
              and M.soothes({"grade": {"voice": 1.0}}) > 1.15 > M.soothes({"grade": {"voice": 0.2}}),
              "a voice soothes by its grade, whole up to hoarse 0.3 and half as well at 0.6")
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _flags(her, hope=0.0, silence=0.0)
    h0 = her.med.get("hoarse", 0.0)
    bed.run(GH)
    h1 = her.med["hoarse"]
    ctx.near("a game hour of reading aloud: hoarse", h1 - h0, 0.08, rel=0.03)
    ctx.near("phrases in it (one every 8 clock s)", bed.dev["st"]["ph"], 6, tol=1)
    e0 = bed.k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)["hoarse"]
    t0 = her.body.thirst = 0.4
    ok = bed.act("water").ok
    e1 = bed.k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)["hoarse"]
    ctx.check(ok and her.body.thirst < t0 - 0.25 and e1 < 0.65 * e0, "water: her thirst down %.2f, the hour ahead wears her %.3f, not %.3f"
              % (t0 - her.body.thirst, e1, e0))
    bed.run(GH)
    h2 = her.med["hoarse"]
    ctx.near("with a wet throat an hour wears it", h2 - h1, 0.08 * 0.6, rel=0.05)
    ph = bed.dev["st"]["ph"]
    ctx.check(bed.act("rest").ok and bed.k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)["hoarse"] < 1e-9, "at rest nothing is asked of her")
    bed.run(GH - 2)
    ctx.check(her.med["hoarse"] < h2 - 0.03 and bed.dev["st"]["ph"] == ph, "an hour's rest gives some of it back (%.3f -> %.3f), and not a word" % (h2, her.med["hoarse"]))
    again = bed.act("rest")
    _anew(bed, her)
    ctx.check(not again.ok, "a voice at rest is not rested again (%s)" % (again.text or again.code))
    bed.run(20.0)
    ctx.check(bed.dev["st"]["ph"] > ph, "then the horn draws again")
    her.set(hoarse=0.595)
    bed.run(40.0)
    ctx.check(her.med["hoarse"] <= 0.6 + 1e-9, "the wear stops at 0.6 (%.4f)" % her.med["hoarse"])


def listeners(ctx):
    """What her phrases do to the women who hear them."""
    from sentient.hollow import social as SOC
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    a = _others(bed, 1, deck=1, fear=0.8)[0]
    b = _others(bed, 1, deck=3, fear=0.8)[0]
    bed.effect("cut", arg=3)
    for w in (a, b):
        w.n.hollow_cm = {"hope": 0.4}
    _flags(her, hope=0.0, silence=0.0)
    fa = [a.feel("fear"), b.feel("fear")]
    twin = bed.twin()
    _flags(twin.women[her.nid], silence=1.0)
    bed.run(2.9 * GH)
    twin.run(2.9 * GH)
    ta, tb = twin.women[a.nid], twin.women[b.nid]
    ctx.check(a.feel("fear") < ta.feel("fear") - 0.1, "her reading takes the fear off a listener on deck 1: %.2f from %.2f, against %.2f when she keeps silent"
              % (a.feel("fear"), fa[0], ta.feel("fear")))
    ctx.check(abs(b.feel("fear") - tb.feel("fear")) < 0.02, "the deck whose vein is cut hears nothing (%.2f and %.2f)" % (b.feel("fear"), tb.feel("fear")))
    ctx.check(a.n.hollow_cm["hope"] <= 0.4 + 1e-9, "the script alone gives no hope")
    _anew(bed, her)
    _flags(her, hope=0.8, silence=0.0)
    bed.run(2.9 * GH)
    ctx.check(a.n.hollow_cm["hope"] > 0.5 and b.n.hollow_cm["hope"] <= 0.4 + 1e-9,
              "her own words do: %.2f on deck 1, %.2f behind the cut vein" % (a.n.hollow_cm["hope"], b.n.hollow_cm["hope"]))
    know = [r for r in SOC.ensure(bed.hive)["rum"].values() if r.get("k") == "help"]
    ctx.check(len(know) >= 1 and "answer" in bed.words(), "a rumour of help is loose in the halls (%d), and somebody answered her" % len(know))


def restless(ctx):
    """Halls that will not settle: the hive hears of it, once, and its answer to the note sends her on."""
    from sentient.hollow import kindspec as KS
    for name, flags in (("silence", {"silence": 1.0, "hope": 0.0}), ("hope alone", {"silence": 0.0, "hope": 1.0}), ("the script", {"silence": 0.0, "hope": 0.0})):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        _flags(her, **flags)
        bed.run(2.9 * GH)
        note = ((bed.hive.get("notes") or {}).get(her.nid) or {}).get("restless_h", 0.0)
        rule = [why for when, to, why in ctx.field("exit") if KS.test(when, bed.rule_ctx(0))]
        ask = (((bed.hive.get("eco") or {}).get("cantor") or {}).get("ask") or {}).get(her.nid)
        if name == "the script":
            ctx.check(note == 0.0 and rule == [] and ask != "replaced", "a session of the script: the halls rest (nothing noted)")
        else:
            ctx.check(note == 1.0 and rule == [] and ask == "replaced", "%s: halls restless a game hour - noted once (%s h), and she is %s" % (name, note, ask))


def _noted(bed, her):
    return ((bed.hive.get("notes") or {}).get(her.nid) or {}).get("restless_h", 0.0)


def blame(ctx):
    """What is hers and what is not: the settling hour near and far, a horn that could not take her voice, a silence."""
    from sentient.hollow import dev_murmur as M
    for out in (False, True):
        where = "out of the world" if out else "in the world"
        bed = ctx.bed(mind=False, near=False)
        bed.eco["line"]["calm"] = [0.0] * 3                 # (as an empty seat leaves the halls)
        her = bed.put("rested", out=out)
        t0 = bed.now
        if not out:
            _flags(her, hope=M.HOPE_BG, silence=M.SILENCE_BG)
        bed.run(120.0, every=1.0)
        p, gone = bed.dev["proc"]["s"][0], bed.dev["proc"].get("restless", 0.0)
        ctx.check(abs(p["t0"] - t0) < 1.5 and gone < 0.2 and _noted(bed, her) == 0.0,
                  "%s, into halls that were restless: her settling hour runs from the seat (%.0f s off), and reading she is not noted (%.2f gh)"
                  % (where, abs(p["t0"] - t0), gone))
    def shed(bed, her):
        bed.bank(0.0)
        bed.band("shed")

    def cut_all(bed, her):
        for d in (1, 2, 3):
            bed.effect("cut", arg=d)

    for name, do in (("a deck short of power", shed), ("the shell up", lambda bed, her: bed.act("cowl")), ("every vein cut", cut_all),
                     ("a voice at rest", lambda bed, her: her and bed.act("rest"))):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        _flags(her, hope=0.0, silence=0.0)
        bed.run(20.0)
        do(bed, her)
        for _ in range(4):                                  # (the rest again and again: two game hours and more of quiet)
            bed.run(30.0)
            if name == "a voice at rest":
                bed.act("rest")
        c = max(_calm(bed))
        ctx.check(c < 0.2 and bed.dev["proc"].get("restless", 0.0) == 0.0 and _noted(bed, her) == 0.0,
                  "%s: the halls are restless (calm %.2f) and none of it is hers" % (name, c))


def ambient(ctx):
    """The deck's record of her voice (7.5's murmur key) is what the horn takes now, over every horn of the hive."""
    from sentient.hollow import ambient as AMB
    bed = ctx.bed(mind=False)
    other = bed.device("murmur")
    her = bed.put("rested")
    _flags(her, hope=0.0, silence=0.0)

    def rec(secs=2.0):
        bed.run(secs)
        AMB.update(bed.H, bed.hive, bed.now)
        return [r.get("murmur") or {} for r in AMB._recs(bed.hive)]
    a = rec()
    ctx.check(all(r.get("calm", 0) > 0.9 for r in a) and not any(other["occ"]), "she reads: all three decks' records carry her, the empty second horn hushes none (%s)" % a)
    bed.effect("cut", arg=1)
    b = rec()
    ctx.check(b[0]["calm"] == 0.0 and b[1]["calm"] > 0.9 and b[2]["calm"] > 0.9, "a cut vein: deck 1's record is empty (%s)" % b)
    _flags(her, hope=1.0)
    b = rec()
    ctx.check(b[0]["hope"] == 0.0 and b[2]["hope"] > 0.9 and b[2]["calm"] < 0.5, "her own words: hope %.2f, less calm (%.2f)" % (b[2]["hope"], b[2]["calm"]))
    none = [{"calm": 0.0, "hope": 0.0}] * 3
    _flags(her, hope=0.0, silence=1.0)
    ctx.check(rec() == none, "silent, the records are silent on every deck")
    _flags(her, silence=0.0)
    ok = rec()[2]["calm"] > 0.9
    bed.k.do_cowl(bed.H, bed.hive, bed.dev, 0, None, "player", None)      # (the stand-in puts both horns on one spot: a panel opens the other)
    ctx.check(ok and rec() == none, "speaking again they carry her; the shell up, nothing")
    bed.let_out(her, "freed")
    ctx.check(rec() == none and not her.held, "an empty seat leaves nothing in them")


def barred(ctx):
    """Asleep or let be: the panel, the horn's own light (st.say) and the ledger say the same."""
    from sentient.hollow import economy as ECO
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _flags(her, hope=0.0, silence=0.0)
    bed.run(3.0)

    def says():
        v = bed.panel(0, "held").vals
        bed.k.work(bed.H, bed.hive, bed.dev, 0.0, bed.now)
        u = bed.k.eco_units(bed.hive, bed.dev, "calm", ECO.occ_of(bed.H, bed.dev)[bed.dev["id"]])
        return v["whose"], v["cost"]["rate"], bed.dev["st"]["say"], u > 0
    a = says()
    ctx.check(a[0] in ("script", "own") and a[1] == "0.08 a game hour" and a[2] == 4 and a[3], "reading, the panel, st.say and the ledger agree (%s)" % (a,))
    her.ah["ease"] = "blood"
    b = says()
    del her.ah["ease"]
    ctx.check(b == ("eased", "0.00 a game hour", 0, False), "let be for her body's sake: no load, no light, no calm (%s)" % (b,))
    her.body.consciousness = 0.2
    bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, 1.0, bed.now)
    b, r = says(), bed.act("water")
    ctx.check(b == ("mute", "0.00 a game hour", 0, False) and not r.ok, "asleep: nothing taken (%s), and no water for one who cannot swallow (%s)" % (b, r.text or r.code))


def _state(bed, her):
    """What the machine says of itself, all of it at one moment: (panel's lamp, load, st.say, the ledger's units > 0)."""
    from sentient.hollow import economy as ECO
    v = bed.panel(0, "held").vals
    bed.k.work(bed.H, bed.hive, bed.dev, 0.0, bed.now)
    return (v["whose"], v["cost"]["rate"], bed.dev["st"]["say"],
            bed.k.eco_units(bed.hive, bed.dev, "calm", ECO.occ_of(bed.H, bed.dev)[bed.dev["id"]]) > 0)


def let_be(ctx):
    """Her body failing, her hours done: nothing is asked of her, near and far alike."""
    for out in (False, True):
        where = "out of the world" if out else "in the world"
        bed = ctx.bed(mind=False, near=False)
        bed.eco["line"]["calm"] = [0.0] * 3
        her = bed.put("rested", out=out)
        her.med["hoarse"] = 0.2
        if out:
            her.sm["failing"] = {"v": "water", "t": bed.now}

        def ill(bed):                                       # (past the floor's soft mark, short of its hard one, and staying there)
            if her.body is not None:
                her.body.blood = 0.62 * her.body.blood_max
        ill(bed)
        ph = bed.dev["st"]["ph"]
        bed.run(140.0, every=2.0, until=ill)
        got = (her.med["hoarse"], bed.dev["st"]["ph"] - ph, bed.dev["proc"].get("restless", 0.0), _noted(bed, her))
        ctx.check(her.held and got == (0.2, 0, 0.0, 0.0), "%s, her body failing: no wear, no phrase, no blame (%s)" % (where, got))
        a = _state(bed, her)
        ctx.check(a == ("eased", "0.00 a game hour", 0, False), "... and the panel, st.say and the ledger say so (%s)" % (a,))
        bed.k.place(bed.dev)["rest_t"] = bed.now + 30.0
        bed.run(4.0, every=2.0, until=ill)
        ctx.check(abs(her.med["hoarse"] - (0.2 - 0.04 * 4 / GH)) < 1e-3, "... a rest given to her goes on giving (%.4f)" % her.med["hoarse"])
        bed.k.place(bed.dev)["rest_t"] = None
        _anew(bed, her)
        if out:
            del her.sm["failing"]
        else:
            her.body.blood = her.body.blood_max
        bed.run(4.0, every=1.0)
        ph = bed.dev["st"]["ph"]
        bed.eco["line"]["calm"] = [0.0] * 3
        bed.run(30.0, every=1.0, until=lambda b: b.eco["line"].update(calm=[0.0] * 3))
        ctx.check(bed.dev["st"]["ph"] > ph and bed.dev["proc"].get("restless", 0.0) == 0.0,
                  "... well again she reads, and halls still restless have an hour to settle (%.2f)" % bed.dev["proc"].get("restless", 0.0))
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _flags(her, hope=0.0, silence=0.0)
    bed.run(4.0)
    her.ah["end_t"] = bed.now
    ph = bed.dev["st"]["ph"]
    bed.run(9.0)                                            # (nobody has come for her yet)
    a = _state(bed, her)
    ctx.check(her.held and a[:3] == ("done", "0.00 a game hour", 0) and bed.dev["st"]["ph"] <= ph + 1,
              "past her session's end the horn is done with her: panel and light say so till she is moved (%s)" % (a,))


def worn(ctx):
    """At her stop (hoarse 0.6) the machine tells one story, near and far; a rest gives the voice back."""
    for out in (False, True):
        where = "out of the world" if out else "in the world"
        bed = ctx.bed(mind=False, near=False)
        her = bed.put("rested", out=out)
        if not out:
            _flags(her, hope=0.0, silence=0.0)
        bed.run(4.0)
        her.med["hoarse"] = 0.6
        ph = bed.dev["st"]["ph"]
        bed.run(130.0, every=2.0)
        a = _state(bed, her)
        ctx.check(a == ("worn", "0.00 a game hour", 0, False) and bed.dev["st"]["ph"] == ph, "%s, her voice at its stop: %s, not a phrase" % (where, a))
        ctx.check(max(_calm(bed)) < 0.1 and bed.dev["proc"].get("restless", 0.0) == 0.0 and _noted(bed, her) == 0.0,
                  "... the halls hear nothing (%.2f) and none of it is hers" % max(_calm(bed)))
        _anew(bed, her)
        her.med["hoarse"] = 0.6
        r = bed.act("rest") if not out else None
        if r is not None:
            bed.run(20.0)
            ctx.check(r.ok and her.med["hoarse"] < 0.6 - 0.01, "... a worn voice can be rested, and mends (%.3f)" % her.med["hoarse"])


def far_lights(ctx):
    """The two far lights (the model gone, or its frame() resting) say what st.say says."""
    r = ctx.node("""
import KIND from './js/hollow/kind_murmur.js';
const st = (o) => Object.assign({ ph: 3, hope: 0, cut: 0, say: 4, on: true }, o);
const lit = (o) => KIND.beacons.map((b) => +b[5](Object.assign({ occ: ['w'], st: st({}), glowK: 1, vis: null, tierN: 2 }, o)).toFixed(3));
const stale = { s: { talk: 0.9 } };
console.log(JSON.stringify({ full: lit({}), half: lit({ st: st({ say: 2 }) }), silent: lit({ st: st({ say: 0 }) }), empty: lit({ occ: [null] }),
  off: lit({ st: st({ on: false }) }), stale: lit({ vis: stale, st: st({ say: 0 }) }), near: lit({ vis: stale, tierN: 1 }), old: lit({ st: { ph: 1 } }) }));
""")
    if r is None:
        ctx.check(True, "far lights: not judged, Node is not installed")
        return
    ember = [0.12, 0.1]
    ctx.check(r["silent"] == r["empty"] == r["stale"] == ember, "far off, silent or empty, two embers - a sleeping model's last word is not believed (%s, %s, %s)"
              % (r["silent"], r["empty"], r["stale"]))
    ctx.check(all(f > h > 2 * e for f, h, e in zip(r["full"], r["half"], ember)) and r["off"] == [0.0, 0.0] and all(math.isfinite(x) for x in r["old"]),
              "... the fuller her voice the brighter (%s, half %s), switched off none (%s)" % (r["full"], r["half"], r["off"]))
    ctx.check(r["near"][0] > r["full"][0], "... and near by they follow the model's own swell (%s)" % r["near"])


def phrase_out(ctx):
    """A phrase through the model, in Node: horn, drum, wall and on into the deck's conduits (D.wave), once; the shell's shape."""
    r = ctx.node("""
import KIND from './js/hollow/kind_murmur.js';
const run = (st, o = {}) => {
  const calls = [], q = new Float64Array(3), s = { front: -9.01, run: 0.01, swell: 0.01, talk: 0.01, say: 0, kept: 0, sent: 0 }, v = { s, ph: 3, drumS: q };
  const D = { wave: (...a) => { calls.push(a.slice(1)); return true; } }, dev = { st: Object.assign({ ph: 3, cut: 0 }, st) };
  let drum = -1, t = 0;
  for (let i = 0; i < 60 * 16; i++) {
    if (i === 60 || (o.twice && i === 60 * 9)) dev.st.ph += 1;
    s.say = o.stop && i > o.stop ? 0 : o.say === undefined ? 1 : o.say;
    KIND._voice(D, dev, v, { dt: 1 / 60 });
    if (drum < 0 && q[0] > 0) drum = i; if (!t && calls.length) t = i;
  }
  return { n: calls.length, args: calls[0] || null, staves: q[0], drum, wall: t };
};
const tint = (hope) => { const c = () => ({ r: 0, g: 0, b: 0 }), v = { s: { warm: 0 }, col: c(), colH: c(), hueC: { r: 0.47, g: 0.33, b: 1 }, voiceC: { r: 0.47, g: 0.33, b: 1 }, warmC: { r: 1, g: 0.64, b: 0.25 }, cv: undefined, cw: undefined };
  for (let i = 0; i < 600; i++) KIND._colour({ st: { hope }, cfg: {}, u: {} }, v, { dt: 1 / 60 });
  return [v.col, v.colH].map((x) => [x.r, x.g, x.b]); };
console.log(JSON.stringify({ hive: tint(0), hers: tint(1), one: run({}), two: run({}, { twice: true }), half: run({}, { say: 0.5 }), mute: run({}, { say: 0 }), stopped: run({}, { stop: 90 }), own: run({ cut: 2 }), others: run({ cut: 5 }) }));
""")
    if r is None:
        ctx.check(True, "a phrase out: not judged, Node is not installed")
        return
    a = r["one"]
    ctx.check(a["n"] == 1 and r["two"]["n"] == 2, "one phrase, one wave through the deck's conduits; two, two (%d, %d)" % (a["n"], r["two"]["n"]))
    ctx.check(a["args"] and len(a["args"][0]) == 3 and a["args"][1] == 3 and 0 < r["half"]["args"][2] < a["args"][2] <= 1,
              "... from the wall end of its own deck's vein, at 3 m/s, half a voice weaker (%s, %s)" % (a["args"], r["half"]["args"]))
    ctx.check(60 < a["drum"] < a["wall"], "... the drum has it first, then the wall (frames %d, %d)" % (a["drum"], a["wall"]))
    ctx.check(a["staves"] == 1 and r["two"]["staves"] == 2 and r["mute"]["staves"] == 0, "the drum goes on a stave a phrase, none for a silence")
    ctx.check(r["mute"]["n"] == 0 and r["stopped"]["n"] == 0, "silent, or stopped before it comes to the wall: no wave (%d, %d)" % (r["mute"]["n"], r["stopped"]["n"]))
    ctx.check(r["own"]["n"] == 0 and r["others"]["n"] == 1, "its own deck's vein cut: none; the two others cut: still one (%d, %d)" % (r["own"]["n"], r["others"]["n"]))
    ctx.check(all(b > x > g for x, g, b in r["hive"]) and all(x > g > b for x, g, b in r["hers"]), "the hive's words light violet, her own gold - pipe, ribs and script alike")


def panel(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _flags(her, hope=0.0, silence=0.0)
    bed.run(20.0)
    v = bed.panel(0, "held").vals
    ctx.check(v["whose"] == "script" and isinstance(v["says"], dict) and v["says"]["now"], "the panel says what she says: %r" % (v["says"],))
    _flags(her, hope=1.0)
    seen = set()
    for _ in range(12):
        bed.run(8.0)
        seen.add(bed.panel(0, "held").vals["whose"])
    ctx.check("own" in seen, "... and whose words they are, when they are hers (%s)" % sorted(seen))
    _flags(her, hope=0.0, silence=1.0)
    bed.run(3.0)
    v = bed.panel(0, "held").vals
    ctx.check(v["whose"] == "shut" and v["says"]["now"] == "Nothing.", "a shut mouth reads as one")
    r = bed.act("rest")
    ctx.check(not r.ok and "silent" in (r.text or bed.panel(0, "held").vals["a.rest"].get("why") or ""), "a silent woman's voice is not rested: 'She is silent.'")
    ctx.check(bed.act("cowl").ok, "the shell lifts")
    u = bed.dev["st"]["ph"]
    _flags(her, silence=0.0)
    bed.run(20.0)
    ctx.check(bed.dev["st"]["ph"] == u and her.held, "under a lifted shell her words stay in the alcove")
    ctx.check(bed.release(her) and not her.held and bed.dev["proc"]["s"][0]["cowl"] == 0, "the cuffs open, she is out, the seat is as it was")
    ctx.check(all(math.isfinite(x) for x in (bed.dev["proc"]["spoken"], bed.dev["st"]["hope"])) and bed.dev["st"]["hope"] == 0.0, "an empty seat says nothing")


def world(ctx, w):
    st = w.dev["st"]
    ctx.check(set(st) >= {"ph", "hope", "cut"}, "the horn stands in the real Crown and counts its phrases (%s)" % st)
