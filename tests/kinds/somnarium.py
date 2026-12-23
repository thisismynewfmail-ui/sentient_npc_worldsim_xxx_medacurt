"""Somnarium (WP-D2.2): what is the Somnarium's alone - sleep as a closed form, what a night gives back, a bad dream going down
the row, the shift clock, its bell and its cutting (docs/hollow-kinds/somnarium.md)."""
import json
import math
import os
import random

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


def _phrase(bed, her, t):
    her.ah["phrase_ev"] = "name"


REACH = {"phrase": _phrase, "woken": _woken, "shift": _bell, "dreaming": _deep_dream(0.0), "nightmare": _deep_dream(0.9), "stirred": _stirred,
         "lie_awake": _worried, "dream": _deep_dream(0.0), "sleep": _calm, "drift": _calm, "wake": _woken}



def _snap(ctx, now, people, devices, **kw):
    """The Cantor's view (alloc.py's snapshot): the 47 kinds' model, with this kind's own row in it."""
    from sentient.hollow import kindspec as K
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "data", "registry47_model.json"), encoding="utf-8") as f:
        kinds = json.load(f)["kinds"]
    kinds["somnarium"] = dict(kinds["somnarium"], **{k: K.field("somnarium", k, 2) for k in kinds["somnarium"]
                                                     if k in K.spec("somnarium")})
    s = {"now": now, "doctrine": "labor", "size": "medium", "kinds": kinds, "cands": people, "devices": devices,
         "movers": {"world": 20, "calls": 6, "bg": 6}, "levels": {"line": {"sap": 0.0}, "alarm": 0.0}}
    s.update(kw)
    return s


def _woman(nid, now, **kw):
    c = {"nid": nid, "sex": "f", "age": 30.0, "alive": True, "med": {"strain": 0.1, "tone": 0.8, "bone": 1.0},
         "body": {"energy": 0.9, "hunger": 0.2, "thirst": 0.2, "temp": 37.0, "spo2": 98.0, "consciousness": 1.0, "hr": 72.0,
                  "nausea": 0.0, "hygiene": 0.9, "blood_loss": 0.0, "sys_bp": 118.0, "sedation": 0.0, "head_pain": 0.0},
         "mind": {"fear": 0.2}, "ah": None, "ledger": None, "notes": {}, "skills": {}, "town": "t1", "deck": 3, "hall": "rowing",
         "world": True, "call": False, "st": "hold", "kind": "shelfward", "dev": "shelf", "moved_t": now - 500.0, "held_h": 100.0}
    c.update(kw)
    return c


def _tide(ctx, shifts=6, movers=20):
    """Shift changes in a row over one galley, its three groups and their beds, each change's orders carried out: what the
    Cantor asks for is what stands at the next bell.  Eight hours at the oars and a night in a bed move the women as the
    kinds' rows say."""
    from sentient.hollow import alloc as A
    n0 = A.shift_n(400000.0)
    beds = [{"id": "som%d" % i, "kind": "somnarium", "deck": 3, "hall": "rest", "slots": 4, "on": True} for i in range(1)]
    devs = beds + [{"id": "gal", "kind": "galley", "deck": 3, "hall": "rowing", "slots": 8, "on": True},
                   {"id": "shelf", "kind": "shelfward", "deck": 3, "hall": "rest", "slots": 40, "on": True}]
    people = {"w%02d" % i: _woman("w%02d" % i, 400000.0) for i in range(30)}
    roster, rows = {}, []
    for step in range(shifts):
        now = A.shift_start(n0 + step) + 1.0
        n = A.shift_n(now)
        old = roster.get("galley") or [[], [], []]
        for nid, c in people.items():
            c.pop("roster", None), c.pop("group", None)
            for i, g in enumerate(old):
                if nid in g:
                    c.update(roster="galley", group="work" if i == n % 3 else "sleep" if i == (n - 1) % 3 else "off")
            c["moved_t"] = now - 400.0
        full = {d["id"]: sum(c["dev"] == d["id"] for c in people.values()) for d in devs}
        ds = [dict(d, free=d["slots"] - full[d["id"]]) for d in devs]
        s = _snap(ctx, now, list(people.values()), ds, shift={"n": n, "roster": roster},
                  movers={"world": movers, "calls": 0, "bg": 0})
        before = [nid for nid, c in people.items() if c["kind"] == "galley"]
        out = A.rosters(s, random.Random(step))
        for m in out["moves"]:
            c, dest = people[m.nid], m.dest
            hit = next(d for d in devs if d["id"] == dest or d["kind"] == m.kind)
            c.update(kind=hit["kind"], dev=dest if any(d["id"] == dest for d in devs) else hit["id"],
                     st="sess" if hit["kind"] == "galley" else "hold")
        roster = out["roster"]
        rows.append((out, before, {nid: c["kind"] for nid, c in people.items()}))
        for c in people.values():                              # (eight hours on)
            e, st = {"galley": (-0.6, 0.4), "somnarium": (0.8, -0.4)}.get(c["kind"], (0.2, -0.1))
            c["body"] = dict(c["body"], energy=min(1.0, max(0.0, c["body"]["energy"] + e)))
            c["med"] = dict(c["med"], strain=min(1.0, max(0.0, c["med"]["strain"] + st)))
        for c in people.values():                              # (who has slept is let up at the bell: the row's exit)
            if c["kind"] == "somnarium":
                c.update(kind="shelfward", dev="shelf", st="hold")
    return rows


def _rosters(ctx):
    from sentient.hollow import alloc as A
    for movers, word in ((20, "six shift changes"), (0, "six under load, no Keeper free")):
        rows = _tide(ctx, movers=movers)
        lost, twice, stray, slept = [], [], [], 0
        for i, (out, before, after) in enumerate(rows):
            abed = [nid for nid in before if after[nid] == "somnarium"]
            slept += len(abed)
            lost += [nid for nid in before if after[nid] != "somnarium"]
            twice += [nid for nid in before if after[nid] == "galley"]
            stray += [nid for nid, k in after.items() if k == "somnarium" and nid not in before]
        ctx.check(slept > 0 and not lost, "%s: a bed for each of the %d who come off the oars (without one: %s)" % (word, slept, lost))
        ctx.check(not twice and not stray, "%s: nobody rows two shifts running, nobody else lies in the beds (%s, %s)" % (word, twice, stray))
        ctx.check("".join(r[0]["group"] for r in rows) in "ABCABCABC", "%s: the groups go round, %s" % (word, "".join(r[0]["group"] for r in rows)))
        work = [set(nid for nid, k in r[2].items() if k == "galley") for r in rows]
        ctx.check(all(work) and work[0] & work[3] and not work[0] & work[1], "%s: the same people come back three shifts on (%d of %d)"
                  % (word, len(work[0] & work[3]), len(work[0])))
    # the clock cut: no rosters, the oars are filled by orders
    now = A.shift_start(A.shift_n(400000.0)) + 1.0
    gal = {"id": "gal", "kind": "galley", "deck": 3, "hall": "rowing", "slots": 8, "free": 8, "on": True}
    som = {"id": "som", "kind": "somnarium", "deck": 3, "hall": "rest", "slots": 4, "free": 4, "on": True}
    folk = [_woman("p%d" % i, now) for i in range(12)]
    need = {"sap": 1.0}
    kept = _snap(ctx, now, folk, [gal, som], shift={"n": A.shift_n(now), "cut": False}, needs=need)
    cut = dict(kept, shift={"n": A.shift_n(now), "cut": True})
    ctx.check(A.rosters(kept, random.Random(1))["moves"] and A.rosters(cut, random.Random(1))["cut"]
              and not A.rosters(cut, random.Random(1))["moves"], "with the clock cut nobody is called to a shift")
    ctx.check(any(m.kind == "galley" for m in A.allocate(cut, now, random.Random(1)))
              and not any(m.kind == "galley" for m in A.allocate(kept, now, random.Random(1))), "the oars are filled by single orders instead")
    # a woman who is rested and rows for nobody is not kept in a bed
    idle = _woman("idle", now, kind="somnarium", dev="som", st="hold", med={"strain": 0.05, "tone": 0.8, "bone": 1.0})
    tired = _woman("tired", now, kind="somnarium", dev="som", st="hold", med={"strain": 0.6, "tone": 0.8, "bone": 1.0})
    tired["body"] = dict(tired["body"], energy=0.3)
    shelf = {"id": "shelf", "kind": "shelfward", "deck": 3, "hall": "rest", "slots": 40, "free": 40, "on": True}
    mv = A.allocate(_snap(ctx, now, [idle, tired], [dict(som, free=2), shelf], needs={}), now, random.Random(1))
    ctx.check([m.nid for m in mv if m.kind != "somnarium"] == ["idle"], "a rested woman on no roster is moved out of the beds, a tired one is left (%s)"
              % [(m.nid, m.kind, m.why) for m in mv])


def world(ctx, w):
    from sentient.hollow import dev_somnarium as S
    st = w.dev["st"]
    ctx.check(len(st["stage"]) == 4 and 0.0 <= st["sh"] <= 1.0, "in the real hive the beds and the clock are read (%s, %.2f)" % (st["stage"], st["sh"]))
    ctx.check(set(st["stage"]) <= set("0123") and S.CYCLE_S > 0, "every bed says how deep she sleeps")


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

    # a hand on the rail keeps the next dream, and only the next, from turning
    bed = ctx.bed()
    her = bed.put("rested")
    _asleep(bed, her, 60.0)
    ctx.check(bed.act("hush", her.slot).ok, "a hand can be laid on the rail")
    for i in range(6):
        her.set(fear=0.95)
        bed.run(1.0)
    ctx.check("dreaming" in her.events and "nightmare" not in her.events, "a hand on the rail: she dreams well for all her fear (%s)" % sorted(set(her.events)))
    ctx.check(not bed.k.look(bed.dev, her.slot)["kept"], "and it is spent")

    # a voice reaches a woman lying awake: the row's own "phrase"
    bed = ctx.bed()
    her = bed.put("rested")
    her.set(trust=0.0)
    said = bed.act("speak", her.slot, "name")
    bed.run(2)
    ctx.check(said.ok and her.n.mind.emotions.get("trust", 0.0) > 0.02, "a kind voice in the dark is trusted a little (%.3f)" % her.n.mind.emotions.get("trust", 0.0))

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

    _rosters(ctx)

    # the beds: a woman lies on her own, two metres from the next, at any facing
    for f in range(4):
        p = [bed.k.body_at({"a": [10, 5, 10], "f": f, "kind": "somnarium"}, i) for i in range(4)]
        gap = [math.dist(p[i][0], p[i + 1][0]) for i in range(3)]
        ctx.check(all(abs(g - 2.0) < 1e-6 for g in gap), "facing %d: the beds are 2 m apart (%s)" % (f, [round(g, 3) for g in gap]))
    return ctx.results
