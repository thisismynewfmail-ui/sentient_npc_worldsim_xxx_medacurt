"""Ganglion (WP-D5.4): what is the Ganglion's alone (plan.md WP-D5.4; ECONOMY 2.2 nerve[d], 7.2; CONTROLS 4.3.11).

    nerve[d] = the mean over the deck's staffed knots of alert x (1 - noise); 0.5 with nobody at the plates
    a scream; two on one deck within 20 s: its crowns slack for 60 s, its orders lost; a tap: hope + 0.10
    the ground through the rod alone, the plates dark first; the hive's hand undoes a shunt, a cap and a rod
"""
import copy
import json
import math

from sentient.core import errors
from sentient.hollow import dev_ganglion as G
from sentient.hollow import economy as ECO
from sentient.hollow import kindspec as KS


def _hears(bed, her, t):
    """A strike's hour is known and another knot has just screamed: what makes a woman at the plates do it too."""
    her.set(anger=1.0, fear=0.1, energy=0.95, courage=1.0, willpower=1.0)
    bed.dev.setdefault("proc", {})["heard_t"] = bed.now


def _bare(bed, her, t):
    """The cap comes off, once."""
    if not bed.dev["st"].get("gnd"):
        G.Ganglion.do_cap(bed.k, bed.H, bed.hive, bed.dev, None, None, "p", None)


def _relays(bed):
    """The other two decks have their relays too, as every hive has: the nerve is a line a deck."""
    if bed.kind == "ganglion" and bed.gen == 2:
        for d in (1, 2, 3):
            if not any(x["kind"] == "ganglion" and KS.deck_index(x) == d - 1 for x in bed.hive["devices"].values()):
                bed.device("ganglion", deck=d)


def _unworn(bed, her, t):
    """Whom the row's rate is about: a relay whose orders have not worn her yet (the runner's pins hold her body's strain at 0; what this
    machine wears is kept with the machine).  What the hours take from it is _nerve's and _away's to prove."""
    k = bed.k
    k.place(bed.dev, her.ah.get("slot", 0), her.nid)["ns"] = 0.0
    her.ah["ns"] = 0.0


def _shaken(bed, her, t):
    """The signal goes round her, and she is no calmer for it."""
    her.set(fear=1.0, courage=0.0, willpower=0.0)
    if not bed.dev["st"].get("sh"):
        bed.act("shunt", 0)


def _hush(bed, her, t):
    """The signal goes round her."""
    her.set(fear=0.0, anger=0.0, energy=0.95)
    if not bed.dev["st"].get("sh"):
        bed.act("shunt", 0)


REACH = {
    "bed": _relays,
    "hush": _hush,
    "U-E": _unworn,
    "shaken": _shaken,
    "scream": _hears,
    "tap": lambda bed, her, t: her.set(fear=0.0, anger=0.0, hope=1.0, energy=0.95),
    "drift": lambda bed, her, t: her.set(energy=0.3, fear=0.0, anger=0.0),
    "fear": lambda bed, her, t: her.set(fear=1.0, courage=0.0, willpower=0.0),
    "despair": lambda bed, her, t: her.set(hope=0.02, sadness=1.0, fear=0.1, anger=0.0),
    "glimpse": lambda bed, her, t: bed.run(20.0),
    "order": lambda bed, her, t: bed.run(20.0),
    "eased": lambda bed, her, t: bed.act("shunt", 0),
    "dark": _bare,
    "hollow_scream": _hears,
}


def _want(bed, dev, her):
    """alert x (1 - noise), written out again from her body and the row's numbers (not the device's own function)."""
    ah = her.ah
    alert = min(1.0, her.body.consciousness / 0.9) * (0.6 if ah.get("m") == "doze" else 1.0)
    damp = (dev.get("p") or {}).get("damp", 0.0)
    keep = (1 - ah["ns"]) * (1 - 0.5 * damp) * (1 - 0.35 * ah.get("scream", 0.0)) * (1 - 0.1 * ah.get("tap", 0.0))
    return alert * keep


def _nerve(ctx):
    bed = ctx.bed(mind=False, others=("cradle",))
    d = KS.deck_index(bed.dev)
    bed.run(200)
    ctx.near("the deck's nerve with nobody at the plates", bed.line("nerve"), 0.5, rel=0.01)
    a = bed.put("rested")
    two = bed.device("ganglion", deck=d + 1)
    b = bed.put("rested", dev=two)
    a.set(ns=0.1)
    b.set(ns=0.25)
    bed.run(150)
    want = (_want(bed, bed.dev, a) + _want(bed, two, b)) / 2
    ctx.near("nerve with two knots: the mean of alert x (1 - noise)", bed.line("nerve"), want, rel=0.02)
    b.pin(consciousness=0.0)
    b.body.unconscious = True
    v = bed.k.carried(bed.hive, two, 0.25, b.n, b.ah)
    ctx.check(v == 0.0, "a woman who has fainted carries nothing (%.2f): nothing keeps her awake" % v)


def _care(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(50)
    ctx.near("nerve strain of an hour at the hive's setting", her.ah["ns"], 0.075, rel=0.03)
    e0 = bed.k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, None)["nerve"]
    for _ in range(12):
        bed.act("dial", None, ["damp", 1.0])
        bed.wait(1.0)
    bed.dev.setdefault("p", {})["damp"] = 1.0
    e1 = bed.k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, None)["nerve"]
    ns = her.ah["ns"]
    bed.run(50)
    ctx.check(e1 == 0.0 < e0 and abs(her.ah["ns"] - ns) < 1e-6, "damped to the end she takes no more strain (projected %.3f -> %.3f)" % (e0, e1))
    ctx.near("... and carries half as true", bed.dev["st"]["fid"], (1 - her.ah["ns"]) * 0.5, tol=0.03)
    r = bed.act("shunt", 0)
    bed.run(25)
    ctx.check(r.ok and her.ah["ns"] < ns and bed.dev["st"]["fid"] == 0.0, "shunted she rests: strain %.3f -> %.3f, the knot carries nothing" % (ns, her.ah["ns"]))
    ctx.near("... and the deck runs at the half of it", bed.line("nerve"), 0.5, tol=0.03)
    ctx.check("rejoin" not in bed.open_chores(), "the hive has not noticed the shunt yet")
    bed.run(50)
    ctx.check("rejoin" in bed.open_chores(), "after a game hour it has: the Wright's job stands open")
    ctx.check(not bed.k.rejoin(bed.H, bed.hive, bed.dev, "p") and bed.dev["st"]["sh"] == 1, "the player's hand cannot close the junction on her")
    ctx.check(bed.k.rejoin(bed.H, bed.hive, bed.dev, bed.unit("wright")) and bed.dev["st"]["sh"] == 0, "a Wright's can")
    ctx.check(bed.release(her), "shunt, filaments, palms: she is out")


def _scream(ctx):
    bed = ctx.bed(mind=False)
    d = KS.deck_index(bed.dev)
    two, far = bed.device("ganglion", deck=d + 1), bed.device("ganglion", deck=3 if d != 2 else 1)
    a, b, c = bed.put("rested"), bed.put("rested", dev=two), bed.put("rested", dev=far)
    cr = bed.woman("rested")
    cr.n.d["crown"] = {"hive": bed.hive["id"], "grip": 0.7, "g0": 0.7, "will": 0.3, "t": bed.now}
    cr.n.pos = [bed.dev["a"][0] + 2.5, float(bed.dev["a"][1]), bed.dev["a"][2] + 0.5]
    bed.run(120)
    before = bed.line("nerve")
    one = bed.k.scream(bed.H, bed.hive, bed.dev, 0, a.nid, a.n, bed.now)
    bed.run(3)
    ctx.check(not one and bed.line("nerve") > 0.6 * before, "one scream alone: the crowns hold (nerve %.2f)" % bed.line("nerve"))
    ctx.check(len(bed.fx("hollow_scream")) == 1, "the scream is heard and seen (one fx)")
    ctx.check((bed.hive.get("notes") or {}).get(a.nid, {}).get("scream") == 1, "the hive notes it (she is rested, never punished)")
    three = bed.k.scream(bed.H, bed.hive, far, 0, c.nid, c.n, bed.now)
    ctx.check(not three, "a second one on another deck does not add up")
    pair = bed.k.scream(bed.H, bed.hive, two, 0, b.nid, b.n, bed.now)
    bed.run(2)
    ctx.check(pair and bed.line("nerve") == 0.0, "two on one deck within 20 s: its nerve lies at nothing")
    ctx.check(cr.n.d["crown"]["will"] >= 0.5, "the crowned woman walking there feels her own will come up (0.30 -> %.2f)" % cr.n.d["crown"]["will"])
    bed.hive["orders"].append({"id": cr.nid, "to": "pen", "why": "rested", "t": bed.now})
    n0 = bed.dev["proc"].get("ord_n")
    bed.run(5)
    ctx.check(bed.dev["proc"].get("ord_n") == n0, "an order given then is lost at this deck's knots")
    bed.hive["orders"].clear()
    bed.run(42)
    low = bed.line("nerve")
    bed.run(40)
    ctx.check(low == 0.0 < 0.3 < bed.line("nerve"), "after 49 s still slack (%.2f), after 89 s it is coming back (%.2f)" % (low, bed.line("nerve")))
    late = ctx.bed(mind=False)
    two = late.device("ganglion", deck=KS.deck_index(late.dev) + 1)
    a, b = late.put("rested"), late.put("rested", dev=two)
    late.k.scream(late.H, late.hive, late.dev, 0, a.nid, a.n, late.now)
    late.run(21)
    ctx.check(not late.k.scream(late.H, late.hive, two, 0, b.nid, b.n, late.now), "two screams 21 s apart are two screams")


def _tap(ctx):
    bed = ctx.bed()
    her = bed.put("calm")
    bed.run(30)
    cm = her.n.hollow_cm
    seen = []
    for key in ("hope", "together"):
        her.set(hope=0.4)
        h0 = cm["hope"]
        r = bed.act("tap", 0, key)
        bed.run(1.0)
        seen.append((bool(r.ok), round(cm["hope"] - h0, 3)))
        bed.wait(70.0)
        bed.run(60)
    ctx.check(all(ok and 0.07 <= dh <= 0.13 for ok, dh in seen), "a tap on her plate: hope + 0.10 (%s)" % seen)
    mem = " ".join(str(m) for m in her.memories)
    ctx.check("tapped on my plate" in mem, "she remembers that somebody tapped, and that it was not one of them")
    out = ctx.bed(mind=False)
    h2 = out.put("rested", out=True)
    ctx.check(not out.act("tap", 0, "hope").ok, "out of the world there is nobody to feel it")


def _ground(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(100)
    bed.H.s.player.inv.add({"k": "iron_pickaxe", "n": 1})
    m0 = {k: p.get("pain", 0.0) for k, p in her.body.parts.items()}
    r = bed.act("cap")
    early = bed.act("rod")
    ctx.check(r.ok and not early.ok, "the cap comes off with a metal tool; the rod must wait for the plates (%s, %s)" % (r.code, early.text or early.code))
    ns = her.ah["ns"]
    bed.run(5)
    ctx.check(bed.k.live(bed.hive, bed.dev) == 0.0 and her.ah["ns"] <= ns, "with the plates dark nothing goes through her")
    r = bed.act("rod")
    m1 = {k: p.get("pain", 0.0) for k, p in her.body.parts.items()}
    ctx.check(r.ok and bed.dev["st"]["gnd"] == 2 and all(m1[k] <= m0[k] + 0.02 for k in m0), "the rod grounds the knot and not her: no part of her hurts more")
    bed.run(3)
    ctx.check(bed.line("nerve") == 0.0, "the deck's nerve is silent")
    ctx.check("restart" in bed.open_chores() and not bed.k.restart(bed.H, bed.hive, bed.dev, "p"), "a Wright's job, never the player's hand")
    bed.k.restart(bed.H, bed.hive, bed.dev, bed.unit("wright"))
    bed.run(120)
    ctx.check(bed.dev["st"]["gnd"] == 0 and bed.line("nerve") > 0.6, "the core capped again, the nerve comes back (%.2f)" % bed.line("nerve"))


def _broken(ctx):
    """A broken knot refuses every care, the shunt too: it carries nothing, so the filaments lift without it (I-OUT)."""
    bed = ctx.bed(mind=False)
    bed.put("rested")
    bed.run(5)
    first = bed.act("filaments", 0)
    bed.dev["broken"] = True
    bed.run(3)
    r = bed.act("filaments", 0)
    q = bed.act("free", 0) if r.ok else None
    ctx.check(not first.ok and r.ok and q is not None and q.ok, "whole, the junction is shunted first; broken, she still gets out (%s, %s, %s)" % (
        first.text or first.code, r.text or r.code, q and (q.text or q.code)))
    ctx.check(not any(bed.dev["occ"]), "her palms are free of a broken knot")


def _spent(ctx):
    """At the rotation mark she is done: nothing more goes through her, whatever a hand does to the machine afterwards."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(3)
    her.set(ns=0.595)
    bed.run(20)
    s = bed.dev["proc"]["s"][0]
    ctx.check(s["done"] and abs(her.ah["ns"] - 0.6) < 1e-9, "at the mark she is done (strain %.3f)" % her.ah["ns"])
    e0 = her.ah["ns"]
    n0 = bed.dev["proc"].get("ord_n")
    bed.run(110)
    ctx.check(bed.dev["st"]["fid"] == 0.0 and her.ah["ns"] <= e0 and bed.dev["proc"].get("ord_n") == n0, "two hours on she carries nothing and hears no order")
    ctx.near("... and the deck does without her", bed.line("nerve"), 0.5, tol=0.03)
    word = bed.panel(0, "held").vals.get("word")
    ctx.check("given enough" in str(word), "the panel says why (%s)" % word)
    bed.act("shunt", 0)
    bed.run(60)
    low = her.ah["ns"]
    bed.k.rejoin(bed.H, bed.hive, bed.dev, bed.unit("wright"))
    bed.run(60)
    ctx.check(low < 0.6 and her.ah["ns"] <= low + 1e-6, "rested by a shunt and joined again, she is still let be (%.3f, then %.3f)" % (low, her.ah["ns"]))


def _eased(ctx):
    """While her body is spared the knot neither draws on her nor claims to."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(60)
    her.pin(blood_loss=0.37)
    bed.run(6)
    if ctx.check(bool(her.ah and her.ah.get("ease")), "a failing body: the framework spares her"):
        v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
        ctx.check(bed.dev["st"]["fid"] == 0.0 and v["speaks"] == 0.0 and "failing" in v["word"], "spared, she carries nothing and the panel says so (%s)" % v["word"])


def _roll(ctx):
    a, b = ctx.bed(mind=False), ctx.bed(mind=False)
    for x in (a, b):
        x.put("rested", out=True)
    a.far(300.0, 1)
    b.far(300.0, 300)
    na, nb = a.dev["proc"].get("ord_n"), b.dev["proc"].get("ord_n")
    ctx.check(na == nb and na >= 5, "the roll call goes through her each game hour, in one long step as in 300 short ones (%s, %s)" % (na, nb))


def _away(ctx):
    a, b = ctx.bed(mind=False), ctx.bed(mind=False)
    x, y = a.put("rested", out=True), b.put("rested", out=True)
    a.far(400.0, 1)
    b.far(400.0, 400)
    sa, sb = a.dev["proc"]["s"][0], b.dev["proc"]["s"][0]
    ctx.near("a shift out of the world in one step and in 400: strain", sa["ns"], sb["ns"], tol=0.002)
    ctx.near("... at the rotation mark after eight hours", sa["ns"], 0.6, tol=0.002)
    ctx.near("... and what she has spent, given back to her body when she returns", sa["en"], sb["en"], tol=0.002)
    back = ctx.bed(mind=False)
    z = back.put("rested", out=True)
    back.far(200.0, 4)
    back.come(z)
    e0 = z.body.energy
    back.run(2)
    ctx.near("back in the world after four hours she has their strain", z.ah["ns"], 0.3, tol=0.01)
    ctx.check(e0 - z.body.energy > 0.2, "... and is as tired as they made her (%.2f less)" % (e0 - z.body.energy))
    out = ctx.bed(mind=False)
    y = out.put("rested", out=True)
    e0 = y.rec["body"]["energy"]
    out.far(200.0, 4)
    out.let_out(y, "record")
    out.come(y)
    out.run(2)
    e1 = y.n.body.energy
    out.run(5)
    ctx.check(0.2 < e0 - e1 < 0.26 and abs(y.n.body.energy - e1) < 0.02 and "owed" not in out.dev["proc"],
              "let go out of the world after four hours: as tired, once (%.2f less, %.2f five seconds on)" % (e0 - e1, e0 - y.n.body.energy))


def _quiet(ctx):
    """Nothing passes: she neither fills the nerve nor recites it, and every text says the same."""
    for name in ("shunted", "dark", "spent"):
        modes, said = {}, []
        for seed in range(3):
            bed = ctx.bed()
            her = bed.put("angry" if seed == 1 else "rested")
            bed.run(6)
            if name == "shunted":
                bed.act("shunt", 0)
                bed.act("filaments", 0)
            elif name == "dark":
                G.Ganglion.do_cap(bed.k, bed.H, bed.hive, bed.dev, None, None, "p", None)
            else:
                bed.dev["proc"]["s"][0]["done"] = True
            bed.run(3)
            n0 = len(her.said)
            for _ in range(40):
                bed.run(1.0)
                modes[her.mode] = modes.get(her.mode, 0) + 1
                her.set(anger=0.9 if seed == 1 else 0.0)
            said += [str(x) for x in her.said[n0:]]
        loud = [t for k in ("relay", "scream", "tap") for pair in _lines(k) for t in pair]
        ctx.check(not any(modes.get(k) for k in ("relay", "scream", "tap")) and modes.get("hush"), "%s: her mind is at rest from it (%s)" % (name, modes))
        ctx.check(not any(t.split("{")[0] in x for x in said for t in loud if len(t.split("{")[0]) > 12), "... and she recites no order (%d lines)" % len(said))
        text = bed.k.body_text(her.n, bed.now)
        want = {"shunted": ("dull", "nothing rests on your hair"), "dark": ("dark and cold",), "spent": ("let go of your thoughts",)}[name]
        ctx.check(all(w in text for w in want) and "warm" not in text and "hums" not in text, "... her body says so (%s)" % text)
        if name == "shunted":
            bed.k.rejoin(bed.H, bed.hive, bed.dev, bed.unit("wright"))
            bed.run(6)
            ctx.check(her.mode != "hush", "joined again, the voices are back (%s)" % her.mode)


def _lines(mode):
    from sentient.hollow.klines import ganglion as L
    return L.LINES["ganglion." + mode]


def _fast(ctx):
    """At sixty times the pace a real second holds no more than at one: the shriek, the light, what she is told."""
    for scale in (1.0, 60.0):
        bed = ctx.bed(mind=False)
        two = bed.device("ganglion", deck=KS.deck_index(bed.dev) + 1)
        pair = [bed.put("rested", dev=x) for x in (bed.dev, two)]
        for w in pair:
            w.pin(scream=1.0)
        secs = 60.0 if scale > 1 else 300.0
        sig, last, evs = 0, None, 0
        for _ in range(int(secs)):
            for w in pair:                                    # (a shift without an end: at x60 a real one is over in seven seconds)
                w.dev["proc"]["s"][0].update(ns=0.0, done=False)
                w.ah.update(ns=0.0, end_t=bed.now + 1e6)
                w.set(energy=0.9)
            bed.run(scale, scale=scale)
            v = bed.dev["st"].get("sig")
            sig += last is not None and v != last
            last = v
        n = len(bed.fx("hollow_scream"))
        evs = sum(1 for _, _, w in bed.events if w == "order")
        ctx.check(secs / 45.0 < n <= 2 * (secs / 12.0) + 2, "x%d: %d shrieks of two knots in %d real seconds" % (scale, n, secs))
        ctx.check(sig <= secs / 4.0 + 1 and evs <= 2 * secs / 15.0 + 2, "... %d fronts of light, %d orders felt" % (sig, evs))


def _signal(ctx):
    """An order that passes through her is told to the browsers (st.sig); one led round her is not."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(10)
    a = bed.dev["st"].get("sig")
    bed.hive["orders"].append({"id": her.nid, "to": "pen", "why": "rested", "t": bed.now})
    bed.run(6)
    b = bed.dev["st"].get("sig")
    bed.act("shunt", 0)
    bed.run(6)
    bed.hive["orders"].append({"id": her.nid, "to": "gate", "why": "rested", "t": bed.now})
    bed.run(6)
    ctx.check(b == (a + 1) % 100 and bed.dev["st"].get("sig") == b, "an order through her moves st.sig (%s -> %s); one that goes round her does not" % (a, b))
    bed.hive["orders"].clear()


def _load(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(5)
    v = [bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)["load"]]
    her.set(ns=0.45)
    bed.run(2)
    v.append(bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)["load"])
    bed.act("shunt", 0)
    v.append(bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)["load"])
    ctx.check(v[0] <= 0.2 and 0.7 <= v[1] <= 0.8 and v[2] == 0.0, "the load on her: small as she sits down, near its limit near the mark, none shunted (%s)" % v)
    x = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)["crown_n"]
    ctx.near("the panel's crowned work is the ledger's own number", x, ECO._grip_f(bed.hive, KS.deck_index(bed.dev)), tol=0.006)


def _dead_line(ctx):
    """A broken knot is a knot that carries nothing: never a better nerve than an empty one, never a line that stands still."""
    bed = ctx.bed(mind=False)
    d = KS.deck_index(bed.dev)
    for x in range(3):
        if x != d:
            bed.device("ganglion", deck=x + 1)
    bed.dev["broken"] = True
    ECO.invalidate(bed.hive)
    bed.run(300)
    ctx.near("the deck's only knot broken, others whole: the nerve", bed.line("nerve"), 0.5, tol=0.02)
    bed = ctx.bed(mind=False)
    bed.eco["line"]["nerve"][KS.deck_index(bed.dev)] = 0.0
    bed.dev["broken"] = True
    ECO.invalidate(bed.hive)
    bed.run(200)
    ctx.near("the hive's only knot broken while its line lay at nothing", bed.line("nerve"), 0.5, tol=0.02)


def _junk(ctx):
    """A damaged save heals: nothing raises, and the record is whole again after a beat."""
    bad, raised, n = [None, "x", math.nan, math.inf, -5, [], {}, [1], {"a": 1}, 1e300, True], [], 0
    report, seen = errors.report, []
    errors.report = lambda what, *a, **kw: seen.append(str(what))
    try:
        for where, keys in (("proc", ("s", "ord", "ord_n", "seen", "cap_t", "sh_t", "rejoin", "slack_t", "scr_t", "heard_t", "silent", "ev", "sc_h", "tp_h", "rt", "owed")),
                            ("s", tuple(G.FRESH)), ("st", tuple(KS.spec("ganglion")["st"]))):
            for key in keys:
                base = ctx.bed(mind=False)
                her = base.put("rested")
                base.run(5)
                good, st = copy.deepcopy(base.dev["proc"]), copy.deepcopy(base.dev["st"])
                for v in bad:
                    base.dev["proc"], base.dev["st"] = copy.deepcopy(good), copy.deepcopy(st)
                    t = {"proc": base.dev["proc"], "s": base.dev["proc"]["s"][0], "st": base.dev["st"]}[where]
                    t[key] = copy.deepcopy(v)
                    n += 1
                    k, H, hive, dev = base.k, base.H, base.hive, base.dev
                    try:
                        base.run(2)
                        k.vals(H, hive, dev, 0, her.n, None)
                        k.exposure(H, hive, dev, 0, her.n, None)
                        k.bg(H, hive, dev, 0, her.nid, {}, 1.0, base.now)
                        k.scream(H, hive, dev, 0, her.nid, her.n, base.now)
                        k.sign(H, hive, dev, 0, her.nid, base.now)
                        json.dumps(dev, allow_nan=False)
                        r = dev["proc"]["s"][0]
                        if type(r["n"]) is not int or type(r["fil"]) is not bool or not 0.0 <= r["ns"] <= 1.0:
                            raised.append((where, key, v, "not healed"))
                    except Exception as e:
                        raised.append((where, key, v, repr(e)[:60]))
                    her.ah["ns"] = 0.0
    finally:
        errors.report = report
    ctx.check(not raised and not seen, "%d kinds of damage: none raises, each heals (%s %s)" % (n, raised[:4], sorted(set(seen))[:3]))


def checks(ctx):
    for f in (_nerve, _care, _scream, _tap, _ground, _broken, _spent, _eased, _roll, _away, _quiet, _fast, _signal, _load, _dead_line, _junk):
        f(ctx)
    return ctx.results


def world(ctx, w):
    pr = w.dev.get("proc") or {}
    ctx.check(w.dev["st"].get("nv", 0.0) >= 0.0 and isinstance(pr.get("seen", []), list), "the knot hears the real hive's orders (%s)" % pr.get("ord"))
