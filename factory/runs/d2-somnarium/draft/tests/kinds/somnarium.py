"""Somnarium (WP-D2.2): what is the Somnarium's alone - sleep as a closed form, what a night gives back, a bad dream going down
the row, the shift clock, its bell and its cutting (docs/hollow-kinds/somnarium.md)."""
import math

GH = 50.0


def _asleep(bed, her, sl):
    r = bed.k.rec(bed.dev, her.slot, her.nid)
    r.update(sl=sl, aw=0.0, wk=None)
    return r


def _calm(bed, her, t):
    her.set(fear=0.0, anxiety=0.0)


def _deep_dream(fear):
    def go(bed, her, t):
        her.set(fear=fear, anxiety=0.0)
        if t == 0:
            _asleep(bed, her, 63.0)                      # (a second or two before the first dream)
    return go


def _worried(bed, her, t):
    her.set(fear=0.8, anxiety=1.0)
    bed.k.rec(bed.dev, her.slot, her.nid).update(sl=0.0, aw=12.0, wk=None)


def _woken(bed, her, t):
    her.set(fear=0.0, anxiety=0.0)
    if t == 0:
        _asleep(bed, her, 40.0)["wk"] = round(bed.now, 2)


def _stirred(bed, her, t):
    her.ah["stir"] = True


def _bell(bed, her, t):
    from sentient.hollow import alloc as A
    n = A.shift_n(bed.now)
    bed.eco["shift"].update(cut=False, roster={"galley": [[her.nid] if i == n % 3 else [] for i in range(3)]})
    if t == 0:
        her.ah["sn"] = n - 1


REACH = {"woken": _woken, "shift": _bell, "dreaming": _deep_dream(0.0), "nightmare": _deep_dream(0.9), "stirred": _stirred,
         "lie_awake": _worried, "dream": _deep_dream(0.0), "sleep": _calm, "drift": _calm, "wake": _woken}


def checks(ctx):
    from sentient.hollow import alloc as A
    from sentient.hollow import dev_somnarium as S

    # sleep is a function of the seconds slept: any split of the time gives the same night
    a, b = dict(S.FRESH), dict(S.FRESH)
    for i in range(1200):
        S.advance(a, 1.0, 5001.0 + i, 0.3)
    S.advance(b, 1200.0, 6200.0, 0.3)
    ctx.near("a day of one-second steps against one long step: seconds slept", a["sl"], b["sl"], rel=0.0, tol=1e-6)
    d0, d5 = S.parts_of(0), S.parts_of(5)
    ctx.check(d0[1] > d5[1] and d0[2] < d5[2] and all(abs(sum(S.parts_of(c)) - 1.0) < 1e-9 for c in range(12)),
              "deep sleep shrinks (%.2f to %.2f) and dreams lengthen (%.2f to %.2f) through the night" % (d0[1], d5[1], d0[2], d5[2]))

    # what an hour gives back
    bed = ctx.bed(mind=False)
    her = bed.put("rested", energy=0.2, strain=0.5)
    e0, s0, st0 = her.body.energy, her.med["strain"], 0.5
    her.n.mind.stress = st0
    bed.run(GH)
    ctx.near("energy net in an hour", her.body.energy - e0, 0.3, rel=0.05)
    ctx.near("strain in an hour", her.med["strain"] - s0, -0.06, rel=0.05)
    ctx.check(her.n.mind.stress <= st0 - 0.036, "stress falls by %.3f in an hour (0.04 and her own)" % (st0 - her.n.mind.stress))

    # lying awake: six tenths of it
    bed = ctx.bed(mind=False)
    her = bed.put("rested", energy=0.2)
    e0 = her.body.energy
    for _ in range(50):
        her.ah["m"] = "lie_awake"
        bed.run(1.0)
    ctx.near("energy in an hour lying awake", her.body.energy - e0 + S.LIVING, 0.345 * 0.6, rel=0.08)
    ctx.check(bed.dev["st"]["stage"][her.slot] == "0", "and her bed says awake (%s)" % bed.dev["st"]["stage"])

    # a bad dream goes down the row: the light sleeper stirs, the deep sleeper does not
    bed = ctx.bed()
    three = [bed.put("rested", slot=i) for i in range(3)]
    for h in three:
        h.set(fear=0.0, anxiety=0.0)
    _asleep(bed, three[0], 10.0)
    _asleep(bed, three[1], 63.0)
    _asleep(bed, three[2], 40.0)
    three[1].set(fear=0.95)
    for i in range(6):
        three[1].set(fear=0.95)
        bed.run(1.0)
    said = [set(h.events) for h in three]
    ctx.check("nightmare" in said[1], "a frightened woman's dream turns on her (%s)" % sorted(said[1]))
    ctx.check("stirred" in said[0] and "stirred" not in said[2], "the light sleeper beside her stirs, the deep one sleeps on (%s, %s)"
              % (sorted(said[0]), sorted(said[2])))

    # waking her takes its twenty seconds, and the bands wait for it
    bed = ctx.bed()
    her = bed.put("rested")
    _asleep(bed, her, 40.0)
    ctx.check(not bed.act("free", her.slot).ok, "nobody lifts the bands off a sleeping woman")
    ok = bed.act("wake", her.slot).ok
    t0 = bed.now
    bed.run(60, step=None, until=lambda b: S.bed_stage(b.k.look(b.dev, her.slot), b.now) == 0)
    ctx.check(ok and 18.0 <= bed.now - t0 <= 24.0, "she wakes in %.0f clock seconds" % (bed.now - t0))
    ctx.check(bed.act("free", her.slot).ok, "and then she is let out")

    # the clock: it keeps the hive's shifts; cut, it stops and calls nobody; a Wright sets it going again
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(5)
    ctx.near("the clock shows the shift's phase", bed.dev["st"]["sh"], S.phase(bed.now), rel=0.0, tol=0.02)
    coming = (A.shift_n(bed.now) + 1) % 3
    bed.eco["shift"]["roster"] = {"galley": [[her.nid] if i == coming else [] for i in range(3)]}
    cut = bed.act("cutclock")
    at = bed.dev["st"]["sh"]
    ctx.check(cut.ok and bed.eco["shift"]["cut"], "the shift clock can be cut (%s)" % cut.text)
    _asleep(bed, her, 40.0)
    bed.far(S.A.SHIFT_H * GH, steps=40)
    ctx.check(bed.dev["st"]["sh"] == at and "shift" not in her.events, "cut, it stands at %.2f a shift later and rings for nobody" % at)
    ctx.check(bed.dev["proc"]["due"] == 0, "and nobody is due to be called up")
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, bed.H.s.player.id), "the player's hand does not restart it")
    ctx.check(bed.do("restart") and not bed.eco["shift"]["cut"], "a Wright's does")
    bed.run(2)
    ctx.near("it shows the hour again", bed.dev["st"]["sh"], S.phase(bed.now), rel=0.0, tol=0.02)

    # the beds: a woman lies on her own, two metres from the next, at any facing
    for f in range(4):
        p = [bed.k.body_at({"a": [10, 5, 10], "f": f, "kind": "somnarium"}, i) for i in range(4)]
        gap = [math.dist(p[i][0], p[i + 1][0]) for i in range(3)]
        ctx.check(all(abs(g - 2.0) < 1e-6 for g in gap), "facing %d: the beds are 2 m apart (%s)" % (f, [round(g, 3) for g in gap]))
    return ctx.results
