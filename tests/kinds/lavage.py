"""The Lavage Colonnade's own checks (plan WP-D3.5, tests/test_hollow_kind.py runs them after its checks of every kind):
the one walk both lanes promise, what stops the floor and for how long, what a pass gives and what it never takes, and the
browser's half - her place on the floor in the server's own formula, and a machine with nothing in it but scales and air."""
import json
import math
import random
import re

REACH = {
    "still": lambda bed, her, t: her.pin(stop=1.0) if t < 1 else None,
    "stop": lambda bed, her, t: her.set(anger=1.0, fear=0.2, energy=1.0),
    "panic": lambda bed, her, t: her.set(fear=1.0, anger=0.0, anxious=1.0, courage=0.0),
    "phrase": lambda bed, her, t: bed.act("speak", slot=her.slot, arg="help") if t == 5 else None,
    "unwashed": lambda bed, her, t: bed.act("vent") if t == 1 else None,
    "count": lambda bed, her, t: her.set(fear=0.0, anger=0.0),
    "whisper": lambda bed, her, t: _beside(bed, her),
}

# (the runner makes her faint once and lets her come round: from then on the floor may carry her again, and the pass cleans her; for as
# long as she is down it stands: checks(), "a woman who goes down")
GOES_ON = {"body.hygiene": "she comes round after a few seconds, the floor runs again and washes her: a good done to her, not a load"}


def _beside(bed, her):
    """Somebody walks two metres behind her, and she has seen it."""
    if not getattr(bed, "walks_behind", None):
        bed.walks_behind = bed.put("calm")
    her.set(fear=0.0, anger=0.0)
    her.n.percepts = [{"kind": "person", "id": bed.walks_behind.nid, "dist": 2.0, "held": True}]


def _walk(ctx, var):
    """Four women put on together walk it out inside their own sessions, in line, aside from each other at the end."""
    bed = ctx.bed(var=var, mind=False)
    k, dev = ctx.k, bed.dev
    for w in range(4):
        bed.put("rested", hygiene=0.3)
    ends = {i: bed.D.s.npcs.active[o].d["ahold"]["end_t"] for i, o in enumerate(dev["occ"])}
    t0, out, least, lane = bed.now, {}, 99.0, 0.0
    while bed.now < max(ends.values()) and len(out) < 4:
        bed.run(1.0)
        at = [k.stand_at(dev, i, k.along(dev, i)) for i in range(4)]
        for i in range(4):
            p = k.along(dev, i)
            if 0.0 < p < k.off_at(dev, i):
                lane = max(lane, abs(at[i][0]))
            for j in range(i):
                least = min(least, math.hypot(at[i][0] - at[j][0], at[i][1] - at[j][1]))
            if k.out(dev, i) and i not in out:
                out[i] = bed.now
    late = [i for i in range(4) if out.get(i, 1e9) > ends[i]]
    ctx.check(len(out) == 4 and not late, "%s: all four walk it out inside their sessions (%s s of %s)"
              % (var, [round(out.get(i, -1) - t0) for i in range(4)], [round(ends[i] - t0) for i in range(4)]))
    ctx.check(least > 0.8 and lane < 0.5, "%s: never nearer than %.2f m to each other, %.2f m off the lane's middle"
              % (var, least, lane))
    cells = {tuple(round(v, 2) for v in k.stand_at(dev, i, 99.0)[:2]) for i in range(4)}
    ctx.check(len(cells) == 4, "%s: four places to stand aside" % var)
    got = [bed.D.s.npcs.active[o].body.hygiene for o in dev["occ"] if o]
    ctx.check(len(got) == 4 and all(abs(h - 0.85) < 0.02 for h in got), "%s: hygiene +0.55 a pass (%s)"
              % (var, [round(h, 3) for h in got]))


def checks(ctx):
    k = ctx.k
    for var in ("long", "short"):
        _walk(ctx, var)

    # ---- the floor and who can stop it
    bed = ctx.bed(mind=False)
    a, b = bed.put("rested"), bed.put("rested")
    bed.run(8)
    a.pin(stop=1.0)
    held, most, p0 = 0.0, 0.0, k.along(bed.dev, b.slot)
    for _ in range(30):
        bed.run(1.0)
        still = bed.dev["proc"]["v"] < 0.05
        held = held + 1.0 if still else 0.0
        most = max(most, held)
    walked = k.along(bed.dev, b.slot) - p0
    ctx.check(2.0 <= most <= 4.0, "one who digs in her heels stops it three seconds at a time (%.0f s)" % most)
    ctx.check(abs(walked - 30 * 0.5 * 0.8) <= 1.1, "... a fifth of the pace over two rounds, for the other one too "
              "(%.1f m in 30 s)" % walked)
    bed = ctx.bed(mind=False)
    a, b = bed.put("rested"), bed.put("rested")
    bed.run(8)
    a.body.consciousness = 0.4
    p0 = k.along(bed.dev, b.slot)
    for _ in range(4):
        a.body.consciousness = 0.4
        bed.run(1.0)
    ctx.check(k.along(bed.dev, b.slot) - p0 < 0.6, "a woman who goes down stops it for as long as she is down")
    bed = ctx.bed(mind=False)
    a = bed.put("rested")
    a.pin(consciousness=0.5)
    bed.run(50)
    ctx.check(k.along(bed.dev, a.slot) == 0.0 and k.walker(bed.dev, a.slot)["q"] == 0.0, "... down all through her session, she is carried "
              "nowhere and nothing is breathed on her (%.1f m)" % k.along(bed.dev, a.slot))
    bed = ctx.bed(mind=False)
    a = bed.put("rested")
    bed.free("torque")
    bed.line("torque", 0.1)
    bed.run(10)
    ctx.check(abs(k.along(bed.dev, a.slot) - 10 * 0.35) < 0.4 and bed.k.lamp(bed.H, bed.hive, bed.dev) == "foot",
              "the shaft slack, she walks it on foot (%.1f m in 10 s)" % k.along(bed.dev, a.slot))

    # ---- nothing but air: what it eats, what it draws
    bed = ctx.bed(mind=False)
    bed.fill("rested")
    w0 = bed.used("water")
    bed.run(60)
    ctx.check(bed.used("water") == w0 and set(ctx.field("eats")) == {"torque"} and "water" not in ctx.field("makes"),
              "no water is ever drawn")

    # ---- vented: through and out as they came in, and she knows it
    bed = ctx.bed()
    a = bed.put("rested", hygiene=0.3)
    r = bed.act("vent")
    bed.run(5)
    says = [bed.k.body_text(a.n, bed.now)]
    bed.run(3)
    says.append(bed.k.body_text(a.n, bed.now))
    bed.run(38)
    says.append(bed.k.body_text(a.n, bed.now))
    words, mem = bed.words(), " ".join(str(m) for m in a.memories)
    ctx.check(r.ok and k.out(bed.dev, a.slot) and a.body.hygiene < 0.32, "vented, the floor carries her through and she "
              "comes out as she went in (%s, hygiene %.2f)" % (r.text or r.code, a.body.hygiene))
    ctx.check("unwashed" in words and not {"out", "vapour"} & set(words) and "clean and dry" not in mem and "as I went in" in mem
              and not any("metal" in x or "clean" in x for x in says) and "plain air" in says[1],
              "... and neither her body, her words nor her memory say she was treated (%s; %s)" % (sorted(set(words)), says))
    ctx.check(not _exit(bed, a), "... nor does the hive count her as washed")
    ctx.check(k.restart(bed.H, bed.hive, bed.dev, bed.H.s.player.id) is False
              and k.restart(bed.H, bed.hive, bed.dev, "hive") is True and k.why(bed.dev) is None,
              "the hive's hand fills it again, the player's does not")

    # ---- halted: her end never later, the way out
    bed = ctx.bed(mind=False)
    a = bed.put("rested")
    bed.run(10)
    e0, r0 = a.ah["end_t"], bed.act("free", slot=a.slot)
    r = bed.act("halt")
    p0 = k.along(bed.dev, a.slot)
    bed.run(5)
    ctx.check(not r0.ok and r.ok and k.along(bed.dev, a.slot) == p0 and a.ah["end_t"] <= e0,
              "halted it stands, and she is let off no later than before")
    ctx.check("stands still" in k.body_text(a.n, bed.now), "... and she feels it stand (%s)" % k.body_text(a.n, bed.now))
    r = bed.act("catch")
    ctx.check(r.ok and not any(bed.dev["occ"]), "the rail catch lets everyone off (%s)" % (r.text or r.code))

    # ---- watched or not, the same walk
    bed = ctx.bed(mind=False, near=False)
    o = bed.put("rested", out=True, hygiene=0.3)
    bed.far(50)
    ctx.check(k.out(bed.dev, o.slot) and o.sm["taken"]["end_t"] <= bed.now, "out of the world she walks it in the same time")

    ctx.check(_exit(bed, o), "... and the hive sees her washed there too: the exit holds")

    # ---- let off out of the world: her release's own read and write, then the pass into her record by the background's queue
    from sentient.hollow import background as BG, panel as P
    io, nid = bed.io, o.nid
    h0 = o.rec["body"]["hygiene"]
    bed.D.release_record(nid, "bound")
    d = [bed.io[x] - io[x] for x in ("loads", "writes")]
    owed = (bed.dev["proc"].get("owe") or {}).get(nid)
    ctx.check(d == [1, 1] and owed and abs(owed - 1.0) < 1e-6
              and "washed" not in ((bed.hive.get("notes") or {}).get(nid) or {}),
              "let off out of the world: her release's own read and write and no more (%s), the pass owed her (%s)" % (d, owed))
    bed.far(4 * ctx.DAY, steps=4)
    BG.io_step(bed.H, bed.hive, bed.now)
    h1 = o.rec["body"]["hygiene"]
    ctx.check(abs(h1 - min(0.95, h0 + 0.55)) < 0.01 and "owe" not in bed.dev["proc"],
              "... and written into it by the queue, she need not come back for it (%.2f -> %.2f)" % (h0, h1))
    for days in (0.1, 4):                       # (and with no turn of the queue at all it waits for her, however long)
        bed = ctx.bed(mind=False, near=False)
        o = bed.put("rested", out=True, hygiene=0.3)
        bed.far(50)
        bed.D.release_record(o.nid, "bound")
        bed.far(days * ctx.DAY, steps=4)
        bed.come(o)
        h0 = o.n.body.hygiene
        bed.run(5)
        ctx.check(abs(o.n.body.hygiene - h0 - 0.55) < 0.02 and "owe" not in bed.dev["proc"],
                  "... or hers when she is in the world again %.1f days on (%.2f -> %.2f)" % (days, h0, o.n.body.hygiene))

    _joins(ctx)
    _lets_go(ctx)
    _ground(ctx)
    _room(ctx)
    _ends(ctx)
    _heals(ctx)

    # ---- the hive's unseen hand: whichever caste the chore names
    for caste, verb, back in (("wright", "halt", True), ("keeper", "halt", True), ("keeper", "jam", False), ("wright", "jam", True)):
        bed = ctx.bed(mind=False, near=False)
        bed.unit(caste)
        if verb == "halt":
            k._halt(bed.hive, bed.dev)
        else:
            bed.dev["jam"] = bed.dev["st"]["jam"] = True
        bed.far(4 * ctx.GH, steps=40)
        ctx.check((k.why(bed.dev) is None) == back, "%s and unseen, only a %s about: %s" % (verb, caste, k.why(bed.dev) or "running again"))

    # ---- the vapour's warmth is felt and seen
    bed = ctx.bed()
    a = bed.put("rested")
    bed.run(9)
    taken = {"on", "sp", "u", "w"} & set(bed.snap(a))          # (what the browser works out for her pose: the hold's own keys would win)
    ctx.check(not taken, "her hold sends none of the names the browser fills for her pose (%s)" % sorted(taken))
    c = P.clean_cfg(P.compiled("lavage"), {"lk_haze": 0.4}, {})
    ctx.check(c["lk_hue"].lower() == "#5dff8a", "the first slider of the Looks leaves the glow the hive's green (%s)" % c["lk_hue"])
    v0, w0, t0 = k.vals(bed.H, bed.hive, bed.dev, a.slot, a.n, a.sm), k.warmer(bed.dev), bed.tile()["st"].get("vw")
    r = bed.act("dial", arg=["vap", 38.0])
    bed.run(1)
    v1 = k.vals(bed.H, bed.hive, bed.dev, a.slot, a.n, a.sm)
    ctx.check(r.ok and w0 == 0.0 and k.warmer(bed.dev) == 1.0 and v1["warmth"] > v0["warmth"] and (t0, bed.tile()["st"]["vw"]) == (0.0, 1.0),
              "a warmer vapour is warmer about her (%.2f -> %.2f) and on the tile" % (v0["warmth"], v1["warmth"]))

    # ---- the player's words (they come to her through her mind's own hold, never through the machine's tick)
    bed = ctx.bed().equip()
    her = bed.put("rested")
    bed.run(5)
    r = bed.act("speak", slot=her.slot, arg="help")
    seen = []
    for _ in range(4):
        bed.run(1)
        seen.append(her.ah.get("m"))
    ctx.check(r.ok and "watch" in seen, "spoken to, she looks up and listens (%s, %s)" % (r.code, seen))

    _browser(ctx)
    return ctx.results


def _exit(bed, her):
    """Does the row's exit "washed" hold for her, as the Cantor would ask?"""
    from sentient.hollow import kindspec as KS
    return any(KS.test(rule, bed.rule_ctx(her.slot)) for rule, _, _ in KS.exit_rules("lavage", 2))


def _floor_run(ctx, var, joins, secs, step, stamp=True):
    """Women put in out of the world at `joins` (s), the floor worked in steps of `step` (None: once, at the end)."""
    bed = ctx.bed(var=var, mind=False, near=False)
    t0 = last = bed.now
    bed.k.work(bed.H, bed.hive, bed.dev, 0.0, t0)

    def to(t):
        nonlocal last
        while step and last < t - 1e-9:
            dt = min(step, t - last)
            last += dt
            bed.H.s.clock.t = last
            bed.k.work(bed.H, bed.hive, bed.dev, dt, last)
        bed.H.s.clock.t = t
    ends = []
    for j in joins:
        to(t0 + j)
        ends.append(bed.put("rested", out=True).sm["taken"]["end_t"] - t0)
    to(t0 + secs)
    if last < t0 + secs:
        bed.k.work(bed.H, bed.hive, bed.dev, t0 + secs - last, t0 + secs)
    k, dev = bed.k, bed.dev
    return ends, [(k.along(dev, i), k.walker(dev, i)["q"], (k.walker(dev, i)["out"] or t0) - t0) for i in range(len(joins))]


def _joins(ctx):
    """Whoever comes in between two turns of the floor walks from her own moment: one step is the same as many."""
    rng = random.Random(ctx.seed)
    worst, short, what = 0.0, 99.0, ""
    for trial in range(24):
        var = ("long", "short")[trial % 2]
        joins = [5.0, 10.0, 40.0, 45.0] if trial < 2 else sorted(round(rng.uniform(0, 40), 1) for _ in range(rng.randint(1, 4)))
        secs = joins[-1] + rng.uniform(1, 90)
        (e1, one), (e2, many) = (_floor_run(ctx, var, joins, secs, step) for step in (None, 1.0))
        off = max([abs(a - b) for x, y in zip(one, many) for a, b in zip(x, y)] + [abs(a - b) for a, b in zip(e1, e2)])
        if off > worst:
            worst, what = off, "%s, in at %s, to %.1f s" % (var, joins, secs)
        for j, (p, q, out) in zip(joins, one):
            if out:
                short = min(short, (out - j) / (ctx.k.off_at({"var": var}, 3) + 1.2))
    ctx.check(worst < 0.1, "joining at any moment, one step of the floor is the same walk as one-second steps (off by %.3f%s)"
              % (worst, "; " + what if worst >= 0.1 else ""))
    ctx.check(short > 1.99, "... and nobody is through sooner than the floor can carry her (%.2f s a metre)" % short)


def _lets_go(ctx):
    """Let off out of the world in the middle of a beat, she has had what she walked, not what the floor last worked out."""
    for secs, worked in ((20.0, True), (20.0, False), (9.0, True)):
        bed = ctx.bed(mind=False, near=False)
        o, other = bed.put("rested", out=True, hygiene=0.3), bed.put("rested", out=True)
        t0, slot = bed.now, o.slot
        if worked:
            bed.run(1)
        bed.H.s.clock.t = t0 + secs
        want = ctx.k.through(bed.dev, secs * 0.5 * (1 - 0.2 * 0.1))          # (the floor's pace, less what is held back out there)
        bed.D.release_record(o.nid, "rescue")
        p = bed.dev["proc"]
        got = (p.get("owe") or {}).get(o.nid, 0.0)
        ctx.check(abs(got - want) < 0.02 and got > 0.0 and o.nid not in bed.dev["occ"] and p["w"][slot] is None
                  and abs(p["d"] - secs * 0.49) < 0.2 and ctx.k.walker(bed.dev, other.slot) is not None,
                  "let off %.0f s after she came, between two turns of the floor: the pass up to that moment is hers (%.2f of %.2f)"
                  % (secs, got, want))
    # her clock runs out past the last arch, a step before she is aside: the pass is done all the same
    bed = ctx.bed(mind=False)
    o = bed.put("rested", hygiene=0.3)
    while ctx.k.arch_at(bed.dev, ctx.k.along(bed.dev, o.slot)) >= 0 and bed.now < 1e9:
        bed.run(0.5)
    before = ctx.k.out(bed.dev, o.slot)
    ctx.k.session_done(bed.H, bed.hive, bed.dev, o.slot, o.nid, o.n, o.sm, bed.now)
    ctx.check(not before and ctx.k.out(bed.dev, o.slot), "past the last arch her session's end is the pass's end")


def _ground(ctx):
    """Her soles are where the ground is: on the scales while they are under her, on the deck away from them, no jump between."""
    k, bad, jump = ctx.k, [], 0.0
    for var in ("long", "short"):
        dev = {"var": var, "path": [0] * (20 if var == "long" else 9)}
        for slot in range(4):
            goal, was = k.off_at(dev, slot) + 1.2, None
            for i in range(-60, 61):
                p = 1.3 * i / 60 + (0.0 if i <= 0 else goal - 1.3)          # (her way on, and the last metre of her way off)
                x, z, _, up = k.stand_at(dev, slot, p)
                d = max(abs(x) - 0.5, -z - 0.45)
                if (d < 0.1 and abs(up - 0.085) > 1e-6) or (d > 0.4 and up != 0.0) or not 0.0 <= up <= 0.085:
                    bad.append((var, slot, round(p, 2), round(x, 2), round(z, 2), round(up, 3)))
                if was is not None and i != 1:
                    jump = max(jump, abs(up - was))
                was = up
    ctx.check(not bad and jump < 0.02, "stepping on and stepping aside she is on the floor's scales over them and on the deck beside "
              "them (%s; at most %.3f m a step of 2 cm)" % (bad[:3] or "every place", jump))


def _room(ctx):
    """Where they wait and step aside, in every hive that has a lane, is open deck, and nobody else's place."""
    from sentient.hollow import devices as DV, hive_gen2 as G
    seen, bad = set(), []
    for size in ("small", "medium", "large"):
        plan, h = G.build_hive2(77, "harvest", size), G.build(77, "harvest", size)
        lanes = [d for d in plan["devices"] if d["kind"] == "lavage"]
        taken = {tuple(c["stand"]) for c in plan["consoles"]} | {tuple(d["stand"]) for d in plan["devices"] if d.get("stand")}
        for d in lanes:
            dx, dz = DV.DIRS[d["f"]]
            a = d["a"]
            for slot in range(4):
                for p in (-3.0, 40.0):
                    x, z, _, up = ctx.k.stand_at(d, slot, p)
                    c = (math.floor(a[0] + 0.5 + dx * z - dz * x), a[1], math.floor(a[2] + 0.5 + dz * z + dx * x))
                    seen.add((size, d["id"], slot, p))
                    free = h.bid(c[0], c[1] - 1, c[2]) and not any(h.bid(c[0], c[1] + q, c[2]) for q in (0, 1))      # (two metres clear)
                    if c in taken or not free or up != 0.0:
                        bad.append((size, d["id"], slot, p, c))
    ctx.check(len(seen) == 32 and not bad, "waiting and aside they stand on open deck, on nobody's working place (%d places%s)"
              % (len(seen), "; %s" % bad if bad else ""))


def _ends(ctx):
    """However slow the hive's own floor is, she steps off it before her clock runs out."""
    for var in ("long", "short"):
        for what in ("one digs in all the way", "on foot", "on foot, and one digs in"):
            bed = ctx.bed(var=var, mind=False)
            if "foot" in what:
                bed.free("torque")
                bed.line("torque", 0.1)
            four = [bed.put("rested", hygiene=0.3) for _ in range(4)]
            if "digs" in what:
                four[0].pin(stop=1.0)
            left, done = {}, 0
            for _ in range(130):
                bed.run(1.0)
                for i, h in enumerate(four):
                    if i not in left and h.ah and h.ah.get("done"):
                        left[i] = h.ah["sdone"] if h.ah.get("sdone") is not None else bed.now
            done = sum(1 for e in bed.events if e[2] == "out")
            ctx.check(len(left) == 4 and done == 4, "%s, %s: all four step off it, done (%d of 4)" % (var, what, done))
    bed = ctx.bed(mind=False)
    r = bed.act("dial", arg=["floor", 0.2])
    a = bed.put("rested")
    plain = ctx.bed(mind=False).put("rested")
    ctx.check(r.ok and a.ah["end_t"] == plain.ah["end_t"], "a floor slowed by hand makes nobody's session longer (%s, %s)"
              % (a.ah["end_t"], plain.ah["end_t"]))


def _heals(ctx):
    """Junk in a save heals at the next turn; the machine goes on."""
    from sentient.core import errors
    nan = float("nan")
    bad = []
    junk = ({"d": "x"}, {"d": nan}, {"d": None, "t": "a"}, {"t": nan}, {"w": "x"}, {"w": [1, 2, 3, 4]}, {"w": "id"}, {"w": "nan"},
            {"owe": [1]}, {"owe": {"zz": None}}, {"owe": {"zz": ["a", "b"]}}, {"owe": {"zz": nan}}, {"held_t": "x"}, {"hc": None}, {"in": 3})
    for j in junk:
        bed = ctx.bed(mind=False)
        h = bed.put("rested", hygiene=0.3)
        bed.run(3)
        p, e0 = bed.dev["proc"], sum(errors.counts().values())
        for key, v in j.items():
            if v == "id":
                v = [{"id": o} if o else None for o in bed.dev["occ"]]
            elif v == "nan":
                v = [dict(w, o=nan, q="q", out="x") if w else None for w in p["w"]]
            p[key] = v
        bed.run(48)
        d = bed.dev["proc"]["d"]
        if sum(errors.counts().values()) != e0 or not math.isfinite(d) or not (h.ah or {}).get("done") or "owe" in bed.dev["proc"]:
            bad.append((j, sum(errors.counts().values()) - e0, d, (h.ah or {}).get("done")))
    ctx.check(not bad, "junk in its record heals and she is walked out all the same (%d kinds of it%s)" % (len(junk), "; %s" % bad if bad else ""))


SLOT_JS = """
import * as M from './js/hollow/kind_lavage.js';
const rows = [];
for (const c of DATA) {
  const r = M.laneAt(c.short, c.slot, c.p, [0, 0, 0, 0]);
  rows.push([r[0], r[1], r[2], r[3]]);
}
console.log(JSON.stringify(rows));
"""

# what stands in a woman's way: the machine's own points between her knees and well over her shoulders, in her lane (how far off its
# middle the nearest is, and where) and round every place she waits or steps aside at; and what the Looks' two dials do to the lights
BODY_JS = """
import * as M from './js/hollow/kind_lavage.js';
const K = M.default, out = {};
for (const [name, short, last] of [['long', false, 17], ['short', true, 7]]) {
  const base = K.parts(1, name === 'short' ? 'short' : '').base, r = { lane: [9], by: [9] }, at = [];
  for (let s = 0; s < 4; s++) for (const p of [-3, -0.9, -0.6, -0.3, 40]) { const w = M.laneAt(short, s, p, [0, 0, 0, 0]); at.push([w[0], -w[1], s, p]); }
  for (const k in base) {
    for (const g of [].concat(base[k])) for (let i = 0, P = g.attributes.position; i < P.count; i++) {
      const x = P.getX(i), y = P.getY(i), z = P.getZ(i);
      if (y < 0.4 || y > 1.85) continue;
      if (z < 0.4 && z > -(last + 1.1) && Math.abs(x) < r.lane[0]) r.lane = [Math.abs(x), k, x, y, z];
      for (const a of at) { const d = Math.max(Math.abs(x - a[0]) - 0.1, Math.abs(z - a[1])); if (d < r.by[0]) r.by = [d, k, x, y, z, a[2], a[3]]; }
    }
  }
  out[name] = r;
}
const look = (cfg, vw) => { const v = { hue: '', vw: -1, arch: -1, s: { arch: 1 }, deepDv: { uColor: {} }, hazeDv: { uColor: {} } }; M.tint({ cfg, st: { vw } }, v); const c = v.deepDv.uColor, h = v.hazeDv.uColor; return [c.r, c.g, c.b, h.r, h.g, h.b, v.s.arch]; };
out.looks = [look({}, 0), look({ hue: '#ff0000', arch: 0 }, 0), look({ hue: 7, arch: 'x' }, 'y'), look({}, 1), look({ arch: 1 }, 0)];
console.log(JSON.stringify(out));
"""


def _browser(ctx):
    """The browser's half: the same place on the floor, and what the machine is made of."""
    k, src = ctx.k, ctx.js("kind")
    cases, want = [], []
    for var in ("long", "short"):
        dev = {"var": var, "path": [0] * (20 if var == "long" else 9)}
        for slot in range(4):
            for p in (-3.0, -1.2, -0.9, -0.7, -0.5, -0.2, 0.0, 0.4, 5.0, 8.3, 8.9, 9.4, 9.8, 10.2, 11.9, 12.3, 18.2, 19.0, 19.4, 19.9, 20.3, 30.0):
                cases.append({"short": var == "short", "slot": slot, "p": p})
                want.append(k.stand_at(dev, slot, p))
    got = ctx.node(SLOT_JS, cases)
    worst = max(abs(a - b) for g, w in zip(got, want) for a, b in zip(g, w)) if got and len(got) == len(want) else 99.0
    ctx.check(worst < 1e-6, "slotFrame stands her where the server does, at every metre (off by %.6f)" % worst)
    got = ctx.node(BODY_JS, [])
    for var in ("long", "short"):
        r = (got or {}).get(var) or {"lane": [0], "by": [0]}
        ctx.check(r["lane"][0] > 0.45, "%s: nothing stands nearer the lane's middle than the hall's own pillars do (%s)" % (var, r["lane"]))
        ctx.check(r["by"][0] > 0.3, "%s: nor within arm's reach of the places she waits and steps aside at, nor of her way onto the floor (%s)" % (var, r["by"]))
    lk = (got or {}).get("looks") or [[0] * 7] * 5
    ctx.check(lk[1][:6] == [1, 0, 0] * 2 and lk[1][6] == 0 and lk[4][6] > 1.5 and lk[0] == lk[2] and lk[3][2] < lk[0][2],
              "the Looks' own two reach the light: the vapour's colour and the arches' glow; junk is the usual (%s)" % lk)
    ctx.check("fluid" not in re.sub(r"//.*", "", src), "no fluid material anywhere in it")
    ctx.check(not re.search(r"grate|drain", src, re.I), "no opening in the floor")
    m = re.search(r"HAZE_MAX\s*=\s*([0-9.]+)", src)
    ctx.check(m is not None and float(m.group(1)) <= 0.12, "the haze stays under 0.12")
