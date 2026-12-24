p="sentient/hollow/dev_galvanic.py"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r('''bool(was) != up and not opener(ah):''','''bool(was) != up and not (ln.kinds[slot] == "cell" and opener(ah)):''')
open(p,"w").write(s)
p="tests/kinds/galvanic.py"; s=open(p).read()
r('''    refusal(ctx)
    the_cushions(ctx)
''','''    refusal(ctx)
    her_own_no(ctx)
    tired_all_the_same(ctx)
    the_water(ctx)
    the_cushions(ctx)
''')
r('''def the_cushions(ctx):
''','''def her_own_no(ctx):
    """Nothing pinned: one angry woman with her own mind.  Her no lasts as long as she means it, is noted once, and nobody
    tells her that somebody did it."""
    from sentient.hollow.klines.galvanic import LINES
    heard = {x.split("{")[0] for pair in LINES["galvanic.drop"] for x in pair}
    spells, notes, told, others, said = [], 0, 0, 0, []
    for seed in range(4):
        bed = ctx.bed(mind=True, seed=ctx.seed * 10 + seed)
        w = bed.fill("rested")
        her, n = w[5], 0
        for x in w:
            if x is not her:
                x.pin(open=0.0)
        for _ in range(300):
            her.set(anger=1.0, rebellious=1.0, fear=0.0)
            # (her own no: held open now, with her cell in the circuit)
            k0, held = len(her.events), bed.dev["proc"].get("opener") == her.nid
            bed.run(1)
            told += sum(1 for e in list(her.events)[k0:] if e == "drop")
            if bed.dev["proc"].get("opener") == her.nid:
                n += 1
            elif n:
                spells.append(n)
                n = 0
        others += sum(1 for x in w if x is not her for e in x.events if e == "drop")
        notes += ((bed.hive.get("notes") or {}).get(her.nid) or {}).get("open", 0)
        said += [t for t in her.said if any(str(t).startswith(h) for h in heard if len(h) > 8)]
        spells += [n] if n else []
    spells.sort()
    mid = spells[len(spells) // 2] if spells else 0
    ctx.check(len(spells) >= 4 and mid >= 6, "a no of her own lasts as long as she means it (%d of them, %s s in the middle)" % (len(spells), mid))
    ctx.check(told == 0 and others > 0, "the seven others see the light go out (%d times), she is not told of it (%d)" % (others, told))
    ctx.check(not said, "and she never asks who did that (%s)" % (said[:2] or "nothing"))
    ctx.check(abs(notes - len(spells)) <= 4, "each no is noted once (%d notes, %d spells)" % (notes, len(spells)))


def tired_all_the_same(ctx):
    """The same shift near and far, let out at its end by every way: in the world again she is as tired either way."""
    for way in ("freed", "transfer", "rescued"):
        got = []
        for out in (False, True):
            bed, w = full(ctx, out=False)
            her = w[2]
            for x in w:
                x.set(energy=0.95)
            if out:
                bed.leave(her)
            e0 = 0.95
            bed.far(400, steps=8)
            if not out:                       # (near: what the string itself takes; the body's own waking hours are not its)
                got.append(G.ENERGY_H * G.tire(0.0, 1.0, 8.0)[1])
                continue
            ctx.check(bed.let_out(her, way), "%s out of the world" % way)
            bed.come(her)
            before = her.body.energy
            bed.far(1, steps=1)               # (the string's next beat finds her in the world)
            got.append(before - her.body.energy)
            ctx.check("owed" not in bed.dev["proc"], "... told once, and no more (%s)" % bed.dev["proc"].get("owed"))
        ctx.near("the string's share of her tiredness, %s far away" % way, got[1], got[0], rel=0.05)
    now = 1000.0
    pr = {}
    G.Galvanic._owe(pr, "x", 0.24, now)
    ctx.near("a night's rest since gives half of it back", G.Galvanic._due(pr["owed"]["x"], now + 12 * 50.0), 0.12, rel=0.01)
    ctx.check(G.Galvanic._due(pr["owed"]["x"], now + 1200.0) <= 1e-9, "and a day all of it")


def the_water(ctx):
    bed, w = full(ctx, stamina=1.0)
    p0, s = power(bed), [x.med["strain"] for x in w]
    occ = ECO.occ_of(bed.H, bed.dev)[bed.dev["id"]]
    bed.dev["sat"] = {"water": 0.5}
    ctx.near("with half its water", power(bed), p0 * 0.5, rel=0.001)
    bed.dev["sat"] = {"water": 0.0}
    ctx.check(power(bed) == 0.0, "with dry gutters it stands")
    ctx.check(bed.k.eco_units(bed.hive, bed.dev, "water", occ) == 1.0 and bed.k.eco_units(bed.hive, bed.dev, "salt", occ) == 0.0,
              "a dry string asks for its water and eats no salt")
    bed.run(20, hive=None)
    ctx.check(all(x.med["strain"] <= y for x, y in zip(w, s)), "and draws on nobody")
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    ctx.check(bed.dev["st"]["open"] == 1 and bed.dev["proc"]["dry"] is True, "the tile shows it standing")
    ctx.check("dry" in G.Board(_c(bed)).why(), "the panel says why (%s)" % G.Board(_c(bed)).why())
    bed.dev["sat"] = {"water": 0.2}
    ctx.check(power(bed) == 0.0, "a trickle does not start it")
    bed.dev["sat"] = {"water": 0.4}
    ctx.check(power(bed) > 0.0, "it wets again with a third of its water")


def _c(bed, slot=None):
    from types import SimpleNamespace
    return SimpleNamespace(H=bed.H, hive=bed.hive, dev=bed.dev, slot=slot)


def the_cushions(ctx):
''')
r('''    bed.run(5)
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, u), "with no charge it will not catch at once")
    bed.H.s.clock.t += 6.1 * 50.0
''','''    bed.run(5)
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, u), "with no charge it will not catch at once")
    ctx.check("restart" not in bed.open_chores(), "and no Wright is sent to a switch that cannot catch")
    bed.H.s.clock.t += 6.1 * 50.0
    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    ctx.check("restart" in bed.open_chores(), "six hours on, the seeded pile calls one")
''')
r('''def never_in_her(ctx):
''','''def the_crack(ctx):
    """The pile's crack is told with the place it happens at (every browser's effects read `pos`), by a no and by the switch."""
    for what in ("no", "switch"):
        bed, w = full(ctx)
        bed.run(3)
        if what == "no":
            w[5].pin(open=1.0)
        else:
            bed.act("open")
        bed.run(3)
        m = [x for x in bed.fx("hollow_arc")]
        a = bed.dev["a"]
        ok = m and all(isinstance(x.get("pos"), list) and [int(v // 1) for v in x["pos"]] == [int(v) for v in a] for x in m)
        ctx.check(ok, "the crack at the pile (%s) names the anchor's cell (%s)" % (what, m[:1]))


def never_in_her(ctx):
''')
r('''    hands(ctx)
    never''','''    hands(ctx)
    the_crack(ctx)
    never''')
open(p,"w").write(s)
