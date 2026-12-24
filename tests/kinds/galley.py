"""What is the Galley's alone (docs/factory-design/design/plan.md, WP-D1.5; tests/test_hollow_kind.py runs it after its own
checks of every kind): what a crew's rowing is worth to the sap, the relief valve and what hangs on it, the crank, the oar
that slides home, the crown that comes off with her, and the seats the model, the pose and the generator share."""
import math

from sentient.hollow import alloc as ALLOC
from sentient.hollow import dev_galley as G
from sentient.hollow import economy as ECO
from sentient.hollow import kindspec as KS
from sentient.hollow import panel as P
from sentient.items import items as I

SAP_H = 0.055


def _rate(bed):
    """The sap this crew makes a game hour, as the ledger counts it now."""
    return ECO.made(bed.H, bed.hive, bed.dev, "sap", 1.0)


def _relief(bed, wait=True):
    bed.act("crack")
    if wait:
        bed.run(G.CRACK_S + 1.0)
    return bed.act("openv")


# ---------------------------------------------------------------------------------------------------- brought on for the runner
def _spent(bed, her, t):
    her.set(energy=0.05)


def _slack(bed, her, t):
    if 10.0 <= t < 11.0:                        # (once the loops have closed and she has had her first thought about them)
        bed.line("sap", 0.2)


def _hush(bed, her, t):
    if t < 1.0:
        bed.act("uncouple")


def _again(bed, her, t):
    if t < 1.0:
        bed.act("uncouple")
    elif 9.0 <= t < 10.0:
        bed.do("restart")


def _ship(bed, her, t):
    if t < 1.0:
        bed.act("ship", her.slot)


def _hold_back(bed, her, t):
    her.pin(resist=1.0)


def _neighbour(bed, her, t):
    """The bench across the keel, a woman of her own time: their oars bite together."""
    if t < 1.0:
        for i, o in enumerate(bed.dev["occ"]):
            if not o:
                bed.put("rested", slot=i)


def _all_in(bed, her, t):
    if t < 1.0:
        bed.H.s.player.inv.add(I.make("hive_sigil"))
        bed.act("shipall")


def _bare(bed, her, t):
    if t < 1.0:
        bed.act("ship", her.slot)
        bed.act("crown", her.slot)


def _cracked(bed, her, t):
    if t < 1.0:
        bed.act("crack")


REACH = {"unship": _spent, "slack": _slack, "hush": _hush, "again": _again, "ship": _ship, "white": _hold_back,
         "hollow_pulse": _hold_back, "time": _neighbour, "stroke": _neighbour, "verb:crown": _ship, "verb:free": _bare,
         "verb:rise": _all_in, "verb:openv": _cracked, "verb:pad": lambda bed, her, t: None}


# ------------------------------------------------------------------------------------------------------------------ the checks
def _worth(ctx):
    """Sap +0.055 a rower x tone_f x grip_f (ECONOMY R2, 2.7), and everything that takes from it."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested", tone=0.8)
    bed.run(1.0)
    ctx.near("one rower, sap a game hour", _rate(bed), SAP_H * (0.7 + 0.3 * 0.8) * bed.rate())
    her.set(tone=0.2)
    ctx.near("... by her tone", _rate(bed), SAP_H * (0.7 + 0.3 * 0.2) * bed.rate())
    her.set(tone=0.8)
    bed.line("nerve", 0.2)
    ctx.near("... by the deck's nerve on her crown", _rate(bed), SAP_H * 0.94 * (0.85 + 0.15 * 0.2) * bed.rate())
    bed.line("nerve", 1.0)
    crew = [her] + bed.fill("rested", tone=0.8)
    ctx.check(len(crew) == 8, "eight benches")
    bed.run(1.0)
    full = _rate(bed)
    ctx.near("eight rowers", full, 8 * SAP_H * 0.94 * bed.rate())
    # what each of the ledger's hours really puts in the main
    bed.eco["line"]["sap"] = 0.3
    bed.hive["alarm"] = 0.0
    bed.run(ctx.GH, hive="work")
    lost = ECO.LEAK["sap"] + ECO.SAP_HELD * 8
    ctx.near("the main after a game hour of it", bed.line("sap"), 0.3 + full - lost, rel=0.03)
    crew[1].set(strain=0.1)
    ctx.check(bool(bed.act("ship", 0)), "ship her oar: done")
    ctx.near("a shipped oar gives nothing", _rate(bed), full * 7 / 8, rel=0.01)
    ctx.check(bed.dev["st"]["ship"] == 1, "the tile says which oar is in (%r)" % bed.dev["st"]["ship"])
    s0 = crew[0].med.get("strain", 0.0)
    e0 = crew[0].body.energy
    s1 = crew[1].med.get("strain", 0.0)
    bed.run(10.0)
    ctx.check(crew[0].med.get("strain", 0.0) <= s0 and crew[1].med.get("strain", 0.0) > s1,
              "... and asks nothing of her, while her neighbour rows on")
    ctx.check(crew[0].body.energy <= e0, "... (her body still lives)")
    r = bed.act("dial", None, ["stroke", 0.4])
    ctx.check(bool(r), "the drum slowed to 0.4 (%s)" % r.text)
    ctx.near("the slow drum: the sap by the dial", _rate(bed), full * 7 / 8 * 0.4, rel=0.01)
    s1 = crew[1].med.get("strain", 0.0)
    bed.run(ctx.GH)
    ctx.near("... and her arms by the same", crew[1].med["strain"] - s1, 0.4 * KS.field("galley", "med", 2)["strain"]["in"], rel=0.02)
    ctx.check(bool(bed.do("service")) and not (bed.dev.get("p") or {}) and G.look(bed.dev, 0)["ship"] is None,
              "a Wright's round: the drum back at the hive's stroke, the shipped oar run out again")


def _will(ctx):
    """Her will holds the oar back, the crown answers, and padding the crown halves the answer."""
    bed = ctx.bed()
    her = bed.put("rested", tone=0.8)
    bed.run(1.0)
    her.unpin("resist")
    her.ah["resist"] = 0
    a = _rate(bed)
    her.ah["resist"] = 1.0
    ctx.near("an oar held back: her stroke x (1 - 0.6)", _rate(bed), a * 0.4, rel=0.02)
    bed.pins.clear()
    her.pin(resist=1.0)
    n0 = len(bed.fx("hollow_pulse"))
    bed.run(60.0)
    many = len(bed.fx("hollow_pulse")) - n0
    ctx.check(2 <= many <= 8, "the crown's pulses in a minute of it: %d (one in 8 s at most)" % many)
    ctx.check(her.alive and not her.body.unconscious and all(not p.get("frac") for p in her.body.parts.values()),
              "... and no wound of it")
    ctx.check(bool(bed.act("pad", her.slot)), "her crown padded")
    n1 = len(bed.fx("hollow_pulse"))
    bed.run(60.0)
    fewer = len(bed.fx("hollow_pulse")) - n1
    ctx.check(fewer <= many // 2 + 1 and fewer <= 4, "... half as often (%d)" % fewer)


def _valve(ctx):
    """The relief valve: crack, wait, open -> the sap of the whole hive at 0.2 for a game hour; the doors can be forced, no
    grille lifts for a call and the Keepers lead by hand; a true rumour of it on the benches; then it holds again."""
    bed = ctx.bed()
    crew = bed.fill("calm", n=4)
    bed.line("sap", 0.8)
    bed.run(2.0)
    bed.free("sap")
    ctx.check(bed.dev["st"]["rel"] == 0 and not _relief_offered(bed), "shut: only the crack is offered")
    ctx.check(bool(bed.act("crack")) and bed.dev["st"]["rel"] == 0.25, "cracked: a quarter open")
    r = Pan(bed)
    ctx.check(r.find("openv") is None, "... and not to be opened while the hiss is unsteady")
    r.close()
    ctx.check(bed.line("sap") > 0.7, "... a crack lets nothing go")
    bed.run(G.CRACK_S + 1.0)
    al0 = bed.hive["alarm"]
    d = bed.act("openv")
    ctx.check(bool(d) and bed.dev["st"]["rel"] == 1.0, "after six seconds of one long note it opens (%s)" % d.text)
    bed.run(3.0)
    ctx.near("the sap of the whole hive", bed.line("sap"), KS.SAB_FLOOR["sap"], tol=0.03)
    ctx.check(bed.line("sap") < 0.25, "under 0.25: every seal-door can be forced (the economy's rule)")
    ctx.check(ALLOC.movers({"keepers": 2, "carillon": True, "sap": bed.line("sap")})["calls"] == 0
              and ALLOC.movers({"keepers": 2, "carillon": True, "sap": bed.line("sap")})["world"] == 2,
              "no grille lifts for a call: the Keepers lead by hand")
    rum = [x for x in ((bed.hive.get("social") or {}).get("rum") or {}).values() if x.get("k") == "door"]
    if not rum:                                                       # (wherever the hive keeps them)
        from sentient.hollow import social as SOC
        rum = [x for x in SOC.ensure(bed.hive)["rum"].values() if x.get("k") == "door"]
    ctx.check(len(rum) == 1 and rum[0]["true"], "one true rumour of the doors is born on the benches (%d)" % len(rum))
    ctx.check("slack" in bed.words(), "the rowers hear the doors go slack")
    tags = ECO.tagged(bed.hive, "line:sap", bed.now)
    ctx.check(bool(tags), "the sap's fall is attributed to the hand that opened it (F1)")
    ctx.check(all(h.held and h.alive for h in crew), "nobody on the benches is touched by it")
    ctx.check(bed.hive["alarm"] <= al0 + 0.05, "no alarm of its own: a Wright finds it (%.2f)" % bed.hive["alarm"])
    bed.run(0.7 * ctx.GH, step=2.0)
    ctx.check(bed.dev["st"]["rel"] == 1.0 and bed.line("sap") < 0.25, "0.7 gh on it still stands open")
    bed.run(0.5 * ctx.GH, step=2.0)
    ctx.check(bed.dev["st"]["rel"] == 0, "after its hour the valve is shut")
    s = bed.line("sap")
    bed.run(ctx.GH, step=2.0)
    ctx.check(bed.line("sap") > s, "... and the crew's stroke fills the main again (%.2f -> %.2f)" % (s, bed.line("sap")))
    # a Wright's round shuts it early; a crack left alone grows shut
    bed = ctx.bed()
    bed.eco["line"]["sap"] = 0.8
    _relief(bed)
    bed.run(5.0)
    ctx.check(bed.dev["st"]["rel"] == 1.0 and bool(bed.do("service")), "a Wright's round of an opened valve")
    bed.run(2.0)
    ctx.check(bed.dev["st"]["rel"] == 0 and not G._vented(bed.hive, bed.dev), "... shuts it")
    bed.act("crack")
    bed.run(G.HEAL_S + 5.0)
    ctx.check(bed.dev["st"]["rel"] == 0, "a crack left alone grows shut")


def Pan(bed, slot=None):
    return bed.panel(slot)


def _relief_offered(bed):
    p = Pan(bed)
    got = p.find("openv")
    p.close()
    return got is not None


def _crank(ctx):
    """Off its shaft the crank stands: no oar is pulled, nobody is worn, no sap is made - until a Wright couples it."""
    bed = ctx.bed()
    crew = bed.fill("rested", n=3)
    bed.run(2.0)
    ctx.check(bed.dev["st"]["sr"] > 10 and _rate(bed) > 0, "three rowing: %r strokes a minute" % bed.dev["st"]["sr"])
    ctx.check(bool(bed.act("uncouple")), "the crank uncoupled")
    bed.run(2.0)
    st = bed.dev["st"]
    ctx.check(st["cpl"] == 0 and st["sr"] == 0 and _rate(bed) == 0, "it stands: no stroke, no sap")
    s0, e0 = [h.med.get("strain", 0.0) for h in crew], [h.body.energy for h in crew]
    bed.run(20.0)
    ctx.check([h.med.get("strain", 0.0) for h in crew] == s0, "... and it wears nobody")
    ctx.check(all(e0[i] - h.body.energy < 0.06 for i, h in enumerate(crew)), "... beyond what living costs")
    ctx.check("hush" in bed.words(), "they hear it stop")
    ctx.check("restart" in bed.open_chores(), "a Wright's chore opens")
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, "p") and st["cpl"] == 0, "the player's hand never couples it")
    ctx.check(bool(bed.do("restart")) and st["cpl"] == 1 and ECO.running(bed.dev), "a Wright's does")
    bed.run(3.0)
    ctx.check(st["sr"] > 10 and "again" in bed.words(), "the drum begins again, and they hear it")
    # nobody near: the hive's own hand, in its own time
    bed.act("uncouple")
    bed.unit("wright")
    bed.away()
    bed.far((G.UNSEEN_H["restart"] - 0.2) * ctx.GH, 10)
    early = bed.dev["st"]["cpl"]
    bed.far(0.4 * ctx.GH, 10)
    ctx.check(early == 0 and bed.dev["st"]["cpl"] == 1, "unseen, a Wright couples it after %.0f game hours" % G.UNSEEN_H["restart"])


def _oar(ctx):
    """With nothing left she slumps and the oar slides home by itself; with some strength back it comes to her hands again."""
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(2.0)
    her.set(energy=0.075)
    bed.run(3.0)
    p = G.look(bed.dev, her.slot)
    ctx.check(p["ship"] == "spent" and bed.dev["st"]["ship"] == 1 << her.slot, "at energy 0.08 the oar unships itself (%r)" % p["ship"])
    ctx.check("unship" in bed.words() and her.m in ("slump", "faint", "sag"), "... and she slumps (%s)" % her.m)
    ctx.check(_rate(bed) == 0, "... and gives nothing")
    her.set(energy=0.5)
    bed.run(3.0)
    ctx.check(G.look(bed.dev, her.slot)["ship"] is None, "with strength back the oar comes to her hands")
    # the same strokes cost an unwatched woman the same
    a, b = ctx.bed(mind=False), ctx.bed(mind=False)
    x, y = a.put("rested"), b.put("rested", out=True)
    x.ah["resist"] = KS.field("galley", "mind", 2)["bg"]["resist"]
    a.pins[x.nid] = {}
    s0, s1 = x.med.get("strain", 0.0), y.med.get("strain", 0.0)
    for _ in range(50):
        x.ah["resist"] = KS.field("galley", "mind", 2)["bg"]["resist"]
        a.run(1.0)
    b.far(ctx.GH, 1)
    ctx.near("watched and unwatched, the same hour of rowing on her arms", y.med["strain"] - s1, x.med["strain"] - s0, rel=0.03)


def _spared(ctx):
    """Nothing is asked of a woman whose body is failing or whose session is over - and the ledger, the panel and the tile
    say so with one voice (LESSONS 58, 110, 111)."""
    for why in ("ease", "over"):
        bed = ctx.bed(mind=False)
        her, other = bed.put("rested"), bed.put("rested")
        bed.run(3.0)
        full = _rate(bed)
        if why == "ease":
            her.body.blood = her.body.blood_max * 0.64
        else:
            her.ah["end_t"] = bed.now - 0.5
            her.sm["taken"]["end_t"] = her.ah["end_t"]
        bed.run(3.0)
        ctx.check(her.held and G.spared(bed.dev, her.slot, her.ah) == why, "%s: she is held, and spared" % why)
        s0 = her.med.get("strain", 0.0)
        bed.run(5.0)
        ctx.check(her.med.get("strain", 0.0) <= s0, "%s: nothing is asked of her arms" % why)
        ctx.near("%s: the sap is her neighbour's alone" % why, _rate(bed), full / 2, rel=0.05)
        v = bed.k.vals(bed.H, bed.hive, bed.dev, her.slot, her.n, her.sm)
        ctx.check(v["pull"] == 0.0 and v["rate"] == 0.0 and v["rows"] == 1 and v["benches"][her.slot] == 0.0,
                  "%s: the panel shows no pull and no load of hers (%r, %r, %r rowing)" % (why, v["pull"], v["rate"], v["rows"]))
        ctx.check(v["word"].startswith("Her body is failing" if why == "ease" else "Her shift is over"), "%s: %s" % (why, v["word"]))
        ctx.check(bed.dev["st"]["ship"] == 1 << her.slot and G.look(bed.dev, her.slot)["ship"] is None,
                  "%s: the tile has her oar in, her place keeps no mark of it" % why)
        ctx.check("hang loose" in bed.k.body_text(her.n, bed.now), "%s: and she feels the loops hang loose" % why)
    bed = ctx.bed(mind=False)
    far = bed.put("rested", out=True)
    far.sm["taken"]["end_t"] = bed.now - 1.0
    bed.far(6.0, 3)
    ctx.check(far.held and _rate(bed) == 0 and bed.dev["st"]["sr"] == 0, "over, out of the world: no sap of hers, no stroke")


def _idle_mind(ctx):
    """With her oar in she neither rows nor fights it, whatever she is like; back in her hands she does again."""
    bed = ctx.bed()
    crew = bed.fill("rested", n=6)
    bed.run(15.0)
    bed.act("shipall")
    bed.run(8.0)
    seen, will = {}, 0
    for _ in range(150):
        bed.run(2.0)
        for h in crew:
            m = (getattr(h.n, "ahold_rt", None) or {}).get("cm")
            seen[m] = seen.get(m, 0) + 1
            will += 1 if h.ah.get("resist") else 0
    ctx.check(not {"row", "resist"} & set(seen) and seen.get("rest", 0) > 0, "300 s with every oar in: %r" % seen)
    ctx.check(will == 0, "... and no will held against an oar that is not there (%d)" % will)
    bed.do("service")
    bed.run(60.0)
    ctx.check(any((getattr(h.n, "ahold_rt", None) or {}).get("cm") in ("row", "resist") for h in crew), "the oars out again: they row")
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(10.0)
    bed.act("ship", her.slot)
    bed.act("crown", her.slot)
    seen = set()
    for _ in range(60):
        bed.run(2.0)
        seen.add((getattr(her.n, "ahold_rt", None) or {}).get("cm"))
    ctx.check(not seen & {"row", "resist"}, "nor with her crown off (%s)" % sorted(map(str, seen)))


def _unwatched(ctx):
    """Rest, a faint and the strength of her arms go on out of the world as they do in it (LESSON 95)."""
    end = {}
    for out in (False, True):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.run(2.0)
        her.set(energy=0.07)
        bed.run(1.0)
        e = []
        for hours in (4, 2):
            if out:
                bed.leave(her)
                bed.far(hours * ctx.GH, 7)
                bed.come(her)
                bed.run(1.0)
            else:
                bed.run(hours * ctx.GH)
            e.append((her.body.energy, G.look(bed.dev, her.slot)["ship"], her.med.get("strain", 0.0)))
        end[out] = e
    for i, what in enumerate(("4 game hours at rest", "2 more: the oar is back in her hands")):
        a, b = end[False][i], end[True][i]
        ctx.near("near and far, %s: her strength" % what, b[0], a[0], tol=0.03)
        ctx.check(a[1] == b[1], "... the oar (%r, %r)" % (a[1], b[1]))
        ctx.near("... her arms", b[2], a[2], tol=0.02)
    # one long step is many short ones, over the whole round of rowing, giving out and resting
    got = []
    for steps in (1, 60):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.run(1.0)
        her.set(energy=0.3)
        bed.run(1.0)
        bed.leave(her)
        s0 = her.med.get("strain", 0.0)
        for _ in range(steps):                             # (her bench alone: the session's clock is the framework's)
            type(bed.k).bg.__wrapped__(bed.k, bed.H, bed.hive, bed.dev, her.slot, her.nid, her.sm, 7.0 * ctx.GH / steps, bed.now)
        p = G.look(bed.dev, her.slot)
        got.append((p["e"] + p["de"], her.med["strain"] - s0, p["ship"]))
    ctx.near("7 game hours in one step and in sixty: her strength", got[0][0], got[1][0], tol=0.01)
    ctx.near("... her arms", got[0][1], got[1][1], tol=0.004)
    ctx.check(got[0][2] == got[1][2], "... the oar (%r, %r)" % (got[0][2], got[1][2]))
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(1.0)
    her.body.unconscious, her.body.consciousness = True, 0.1
    bed.run(1.0)
    ctx.check(G.look(bed.dev, her.slot)["limp"] and bed.dev["st"]["ship"] == 1 << her.slot, "she faints: the oar goes in")
    bed.leave(her)
    bed.far(2 * ctx.GH, 10)
    ctx.check(not G.look(bed.dev, her.slot)["limp"] and _rate(bed) > 0, "out of the world a faint passes, and she rows again")


def _junk(ctx):
    """Junk in a saved place heals; it never stops her procedure."""
    from sentient.core import errors
    for s in ([None, 3], {}, [{"ship": "zz", "ev": 5}], "x", [{"ship": [], "limp": None}]):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.run(1.0)
        bed.dev["proc"]["s"] = s
        said, was = [], errors.report
        errors.report = lambda *a, **k: said.append(a[0])
        try:
            bed.run(3.0)
            s0 = her.med.get("strain", 0.0)
            bed.run(3.0)
        finally:
            errors.report = was
        ctx.check(not said and her.med.get("strain", 0.0) > s0 and set(G.FRESH) <= set(bed.dev["proc"]["s"][0]),
                  "junk in the place's record heals (%s)" % (said[:1] or "quietly",))


def _care(ctx):
    """What a care verb says it does can be read on the panel."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(2.0)
    read = lambda: bed.k.vals(bed.H, bed.hive, bed.dev, her.slot, her.n, her.sm)["rate"]
    a = read()
    bed.act("grease", her.slot)
    ctx.near("the oarlock greased: the load on her a tenth less", read(), a * G.GREASE_K, rel=0.01)
    a = read()
    her.set(strain=0.54)
    ctx.check(read() > 1.9 * G.GREASE_K, "... and spent arms weigh the same stroke twice as heavy (%.2f -> %.2f)" % (a, read()))
    d = bed.act("shipall")
    ctx.check("Eight" not in d.text, "one rower: %s" % d.text)


def _out(ctx):
    """Ship, crown, free: in that order, the crown in the player's hands and off her head; and off on every other way out."""
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(2.0)
    p = Pan(bed, her.slot)
    ctx.check(p.find("crown", her.slot) is None and p.find("free", her.slot) is None,
              "crowned and rowing: neither the crown nor the loops can be touched first")
    p.close()
    n0 = _crowns(bed)
    ctx.check(bool(bed.release(her)) and not her.held, "her release sequence frees her")
    ctx.check(not her.n.d.get("crown") and _crowns(bed) == n0 + 1, "... the crown off her, inert, in the player's pack")
    ctx.check(bed.dev["st"]["ship"] == 0 and G.look(bed.dev, 0) == G.FRESH, "... and the bench as if nobody had sat there")
    for way in ("freed", "rescued", "record", "bound"):
        bed = ctx.bed(others=ctx.CARE)
        her = bed.put("rested", out=way == "record")
        bed.run(1.0)
        ok = bed.let_out(her, way)
        rec = her.rec if way == "record" else her.n.d
        ctx.check(ok and not (rec or {}).get("crown"), "out by %s: no crown on her" % way)
    # the whole crew at once
    bed = ctx.bed()
    crew = bed.fill("rested")
    bed.run(1.0)
    ctx.check(bool(bed.act("shipall")) and bed.dev["st"]["ship"] == 255, "every oar in: %r" % bed.dev["st"]["ship"])
    ctx.check(bed.k.lamp(bed.H, bed.hive, bed.dev) == "shipped", "the lamp says so")
    bed.H.s.player.inv.add(I.make("hive_sigil"))
    r = bed.act("rise")
    ctx.check(bool(r) and not any(bed.dev["occ"]), "with a sigil, the whole crew at once (%s)" % (r.text or r.code))
    ctx.check(not any(h.n.d.get("crown") for h in crew), "... and no crown left on any of them")
    ctx.check(not P.MONOTONE, "no act of these had to be undone by the monitor (%r)" % (P.MONOTONE,))


def _crowns(bed):
    return bed.H.s.player.inv.count("thrall_crown") if hasattr(bed.H.s.player.inv, "count") else 0


def _time(ctx):
    """One stroke, each woman a little early or late: her own time, her tone, her tiredness, her will, a neighbour's song."""
    bed = ctx.bed(mind=False)
    crew = bed.fill("rested")
    bed.run(1.0)
    lags = [bed.snap(h)["lg"] for h in crew]
    ctx.check(len(set(lags)) >= 4 and max(abs(x) for x in lags) <= 25, "eight women, their own times: %s hundredths of a stroke" % lags)
    a = lags[2]
    crew[2].set(strain=0.6, tone=0.3)
    late = bed.snap(crew[2])["lg"]
    ctx.check(late > a + 4, "tired and weak she comes late (%d -> %d)" % (a, late))
    G.place(bed.dev, 0)["sing"] = True
    ctx.check(bed.snap(crew[2])["lg"] < late, "a neighbour's song pulls her true (%d)" % bed.snap(crew[2])["lg"])


def _places(ctx):
    """The generator's benches, the framework's bodies, the model's seats and the pose's: one geometry."""
    bed = ctx.bed()
    g = bed.D.geometry(bed.hive, bed.dev) or {}
    sc = g.get("sc") or []
    ctx.check(len(sc) == 8, "eight places in the tile's geometry")
    if len(sc) != 8:
        return
    cx = sum(p[0] for p in sc) / 8.0
    cz = sum(p[2] for p in sc) / 8.0
    ctx.check(all(abs(p[1] - 0.46) < 0.02 for p in sc), "she sits on the bench: 0.46 over the floor (%s)" % sorted({round(p[1],
        2) for p in sc}))
    want = [[2.0 if i % 2 == 0 else -2.0, 0.46, (-3, -1, 1, 3)[i >> 1], 0.0] for i in range(8)]
    # the places round their middle, turned to face the drum: the same as the model's seats, whatever way the hall lies
    f = int(bed.dev.get("f", 0))
    yaw = bed.k.body_at(bed.dev, 0)[1]
    c, s = math.cos(yaw), math.sin(yaw)
    got = []
    for p in sc:
        dx, dz = p[0] - cx, p[2] - cz
        got.append((round(dx * c - dz * s, 2), round(dx * s + dz * c, 2)))
    ok = all(abs(got[i][0] - want[i][0]) < 0.05 and abs(got[i][1] - want[i][2]) < 0.05 for i in range(8))
    ctx.check(ok, "the model's seats are the generator's (f %d): %s" % (f, got))
    r = ctx.node("""
import * as THREE from './js/hollow/poses.js';
const m = await import('./js/hollow/kind_galley.js');
const p = await import('./js/hollow/pose_galley.js');
const K = m.default;
console.log(JSON.stringify({ seats: K.seats, origin: K.origin || null, reads: K.reads || [], oar: p.OAR || null, k: K.oar || null }));
""")
    if r is None:
        return
    ctx.check(r["seats"] == want, "kind_galley.js: %r" % (r["seats"],))
    ctx.check(set(r["reads"]) >= set(KS.SPECS["galley"]["st"]), "the model reads every key of the tile (%s)" % r["reads"])
    ctx.check(r["oar"] is not None and r["oar"] == r["k"], "the model's oar and the hands' are the same oar")


HANDS_JS = r"""
const THREE = await import('three');
const P = await import('./person.mjs');
(await import('./reg.mjs')).setReg({ clothes: CLOTHES });
await import('./hollow/poses_all.mjs');
const G = await import('./hollow/pose_galley.mjs'), O = G.OAR, v = new THREE.Vector3(), w = new THREE.Vector3(), out = [];
for (const h of [1.5, 1.92]) for (const form of ['slim', 'skinny', 'sturdy']) for (const s of [0, 1]) {
  const m = new P.HumanModel({ sex: 'f', age: 28, h, w: 60, fat: form === 'sturdy' ? 0.42 : 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909, form });
  const b = s ? -1 : 1, r = { h, form, s, own: !!m.B.grip, miss: 0 };
  for (const u of [0, 0.24, 0.45, 0.75]) {
    const hold = { k: 'galley', m: 'row', s, u, at: [0, 0, 0] };
    for (let i = 0; i < 30; i++) { m.update(1 / 15, { anim: 'idle', pose: 'hold', hold }, { worldPos: m.group.position, dist: 4 }); m.holdPlace(hold, 1 / 15); }
    m.group.updateMatrixWorld(true);
    const fi = O.amp * (1 - 2 * G.pull(u)), li = u < G.DRIVE ? 0 : O.lift * Math.sin(Math.PI * (u - G.DRIVE) / (1 - G.DRIVE));
    for (const side of ['L', 'R']) {
      const q = O.hand[(side === 'L') === (b > 0) ? 0 : 1];
      v.set(0, -(m.B.lowerArm - 0.3), -0.3).applyMatrix4(m.j['elbow' + side].matrixWorld);
      r.miss = Math.max(r.miss, v.distanceTo(w.set(b * (q * Math.cos(fi) - O.px), O.py + q * li, O.pz - q * Math.sin(fi))));
    }
  }
  out.push(r);
}
console.log(JSON.stringify(out));
"""


def _hands(ctx):
    """Small women and tall, slim and broad, as the game draws them (web/js/folk): both hands on the oar all through a stroke."""
    import json
    import shutil
    import tempfile
    import test_hollow_people as TP
    node = shutil.which("node")
    if not node:
        return
    tmp = tempfile.mkdtemp(prefix="galley_hands_")
    try:
        TP.copy_modules(tmp)
        js = TP.PAGE_STUB + HANDS_JS.replace("CLOTHES", json.dumps(TP.clothes_templates()))
        r = TP.node_run(node, tmp, "hands.mjs", js) or []
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ctx.check(len(r) == 12 and all(c["own"] for c in r), "twelve women, bodies of the game's own (%d)" % len(r))
    far = max(r, key=lambda c: c["miss"]) if r else {"miss": 9}
    ctx.check(far["miss"] < 0.02, "every hand is on her oar from the catch to the finish (the worst: %.0f mm, %s)" % (far["miss"] * 1000, far))


def checks(ctx):
    for part in (_worth, _will, _valve, _crank, _oar, _spared, _idle_mind, _unwatched, _junk, _care, _out, _time, _places, _hands):
        try:
            part(ctx)
        except Exception as e:
            import traceback
            ctx.check(False, "%s stopped: %s: %s\n%s" % (part.__name__, type(e).__name__, e, traceback.format_exc()[-900:]))
    return ctx.results
