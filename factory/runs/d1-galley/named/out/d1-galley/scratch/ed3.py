def F(p,rs):
    t=open(p).read()
    for a,b in rs:
        assert t.count(a)==1,(p,t.count(a),a[:90]); t=t.replace(a,b)
    open(p,'w').write(t)
F('sentient/hollow/dev_galley.py',[('''    if not isinstance(p.get("ev"), list):
        p["ev"] = []
''','''    if len(p) < len(FRESH):
        for k, v in FRESH.items():                    # (... or an older save's, without what was added since)
            p.setdefault(k, [] if k == "ev" else v)
    if not isinstance(p["ev"], list):
        p["ev"] = []
''')])
F('tests/kinds/galley.py',[('''def _out(ctx):
''','''def _spared(ctx):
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
'''),
('(_worth, _will, _valve, _crank, _oar, _out, _time, _places)','(_worth, _will, _valve, _crank, _oar, _spared, _idle_mind, _unwatched, _junk, _care, _out, _time, _places)')])
