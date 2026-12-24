"""The Choir Lung's own checks (WP-D1.2): what six breaths make, a strike, the mask's stops, stilling it, and audit F5: nothing
here sets, slows or paces her breath."""
import copy
import json
import math
import os
import re

from sentient.hollow import devices as DV
from sentient.hollow import economy as ECO
from sentient.hollow import hive_gen2 as G2
from sentient.hollow import kindspec as KS
from sentient.hollow import panel as P
from sentient.hollow import panel_math as PM
from sentient.hollow import panel_text as PT
from sentient.hollow import social as SOC

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QUIET = dict(fear=0.0, anger=0.0, nausea=0.0)


def _two(bed, her, t):
    """Two of the ring refuse at once: her neighbour is put in, both are calm under their masks, and both hold against the lung."""
    if t < 1.0:
        bed.mate = bed.put("rested", **QUIET)
    for h in (her, bed.mate):
        if h.held:
            h.set(**QUIET)
            h.pin(strike=1.0 if t >= 3.0 else 0.0)


REACH = {
    "stutter": _two,
    "hollow_strike": _two,
    "mask": lambda bed, her, t: her.set(nausea=0.5 if t > 3 else 0.0, fear=0.0),
    "strike": lambda bed, her, t: her.set(anger=1.0, fear=0.0),
    "breathe": lambda bed, her, t: her.set(anger=0.0, fear=0.0, sadness=0.0),
    "drift": lambda bed, her, t: her.set(anger=0.0, fear=0.0, hush=0.9, sedation=0.6),
    "despair": lambda bed, her, t: her.set(anger=0.0, fear=0.0, sadness=1.0, hope=0.0, energy=0.3),
}


def _ring(ctx, n=6, **kw):
    bed = ctx.bed(mind=False, **kw)
    six = [bed.put("rested", **QUIET) for _ in range(n)]
    for h in six:
        h.med.setdefault("grade", {})["nerve"] = 0.5
    bed.run(5)
    return bed, six


def _still(six, **over):
    for h in six:
        h.set(**dict(QUIET, **over))


def _work(ctx):
    bed, six = _ring(ctx)
    ctx.check(bed.dev["st"]["mask"] == 63, "six rested women: six masks on (bits %s)" % bin(bed.dev["st"]["mask"]))
    a = bed.made("pneuma")
    for _ in range(3):
        _still(six)
        bed.run(100, scale=5)
    want = 0.042 * 6 * 6 * bed.rate()
    ctx.near("pneuma of six pacers over 6 game hours", bed.made("pneuma") - a, want, rel=0.03)
    ctx.near("their rhythm at nerve 0.5 and no fear: 0.4 + 0.6 x 0.5", bed.eco["line"]["rhythm"], 0.7, rel=0.02)
    bed3, three = _ring(ctx, 2)
    for _ in range(4):
        _still(three)
        bed3.run(100, scale=5)
    ctx.near("the rhythm of two pacers: half a ring's (0.7 x 2/4)", bed3.eco["line"]["rhythm"], 0.35, rel=0.03)
    for _ in range(12):
        _still(six, fear=0.4)
        bed.run(5)
    ctx.check(bed.eco["line"]["rhythm"] < 0.66, "fear costs the rhythm: %.3f with six frightened pacers, 0.700 calm" % bed.eco["line"]["rhythm"])


def _strike(ctx):
    bed, six = _ring(ctx)
    st = bed.dev["st"]
    six[0].pin(strike=1.0)
    bed.run(35)
    ctx.check(st["stut"] == 0 and not bed.fx("hollow_strike"), "one woman alone against the ring: a dent, no stutter")
    ctx.near("the synchrony with one of six striking: 1 - 0.6/6", bed.dev["proc"]["sync"], 0.9, rel=0.001)
    six[1].pin(strike=1.0)                                 # (35 s after the first: too late to be one breath)
    bed.run(3)
    ctx.check(st["stut"] == 0, "a second 35 s after the first is no stutter")
    six[2].pin(strike=1.0)
    bed.run(3)
    ctx.check(st["stut"] == 1 and len(bed.fx("hollow_strike")) == 1, "two inside 30 s: exactly one stutter and one hollow_strike (%d)" % st["stut"])
    ctx.near("the hive's rhythm falls to its floor at once", bed.eco["line"]["rhythm"], 0.3, tol=0.001)
    six[3].pin(strike=1.0)
    bed.run(30)
    ctx.check(st["stut"] == 1 and bed.eco["line"]["rhythm"] <= 0.301, "a third joins while it chokes: still the one stutter, rhythm still at its floor")
    notes = bed.hive.get("notes") or {}
    ctx.check((notes.get(six[1].nid) or {}).get("strike") == 1 and not (notes.get(six[2].nid) or {}).get("strike"),
              "the log names the one who began it, not the one who joined")
    ctx.check(SOC.tie(bed.H, six[1].nid, six[2].nid) >= SOC.TIE_SHARED - 0.01, "the two who stood together are bound by it")
    for h in six:
        h.unpin()
        h.set(strike=0.0)
    for _ in range(4):
        _still(six)
        bed.run(60)
    ctx.check(bed.eco["line"]["rhythm"] > 0.55, "minutes later the ring has found its rhythm again (%.2f)" % bed.eco["line"]["rhythm"])


def _mask(ctx):
    for name, val, why in (("fear", 0.7, "fear"), ("nausea", 0.45, "sick")):
        bed, (h, *_) = _ring(ctx, 4)
        h.set(**{name: val})
        bed.run(1)
        s = bed.dev["proc"]["s"][h.slot]
        ctx.check(not s["on"] and s["why"] == why and not bed.dev["st"]["mask"] >> h.slot & 1, "%s %.2f: her mask lifts by itself" % (name, val))
        for _ in range(8):
            h.set(**QUIET)
            bed.run(4)
        ctx.check(bed.dev["proc"]["s"][h.slot]["on"], "... and lies on her face again once she is calm and well")
    bed, (h, *_) = _ring(ctx, 2)
    low, seen = 100.0, 0
    for i in range(40):
        h.body.spo2 = 98.0 - 0.25 * i
        bed.run(1)
        if bed.dev["proc"]["s"][h.slot]["on"]:
            low, seen = min(low, h.body.spo2), seen + 1
    ctx.check(low >= 94.0 and 0 < seen < 40, "her blood oxygen sinking a quarter a second: never under 94 while masked (lowest %.2f)" % low)


def _panel(ctx):
    bed, six = _ring(ctx)
    _still(six)
    h = six[0]
    r = bed.act("unmask", h.slot)
    ctx.check(r.ok and not bed.dev["proc"]["s"][h.slot]["on"], "unmask: her mask is off (%s)" % r.code)
    for _ in range(10):
        _still(six)
        bed.run(4)
    ctx.check(not bed.dev["proc"]["s"][h.slot]["on"] and "restart" in bed.open_chores(), "it stays off until a Wright comes: the chore is open")
    ctx.check(bed.do("restart") and bed.dev["proc"]["s"][h.slot]["on"], "a Wright lays it on again")
    u0 = bed.k.eco_units(bed.hive, bed.dev, "pneuma", ECO.occ_of(bed.H, bed.dev)[bed.dev["id"]])
    ctx.check(not bed.act("valve1").ok, "no valve turns while the masks are coupled")
    for v in ("decouple", "valve1", "valve2", "valve3"):
        r = bed.act(v)
        ctx.check(r.ok, "still the lung: %s (%s)" % (v, r.text or r.code))
    L = bed.eco["line"]
    ctx.check(u0 == 6 and bed.dev["st"]["still"] == 1 and L["pneuma"] <= 0.001 and L["rhythm"] <= 0.301,
              "stilled: pneuma %.2f and rhythm %.2f at their floors" % (L["pneuma"], L["rhythm"]))
    tags = [t for t in ("line:pneuma", "line:rhythm") if t in repr(bed.eco)]
    ctx.check(len(tags) == 2, "both lines carry the player's tag (F1(1)): %s" % tags)
    bed.run(90)
    ctx.check(L["rhythm"] <= 0.301, "and stay there")
    ctx.check(all(x.held for x in six), "nobody in her throne is touched by it")
    ctx.check(bed.do("restart") and not bed.dev["st"]["still"], "a Wright starts it again")
    bed2, two = _ring(ctx, 4)
    P._dial_set(bed2.dev, P.compiled("lung").dials["ease"], None, 0.6)
    per = bed2.dev["st"]["per"]
    b0 = bed2.k.snap(bed2.H, bed2.dev, two[0].slot, two[0].n, two[0].ah)["bpm"]
    for _ in range(5):
        _still(two)
        bed2.run(60, scale=5)
    b1 = bed2.k.snap(bed2.H, bed2.dev, two[0].slot, two[0].n, two[0].ah)["bpm"]
    ctx.near("eased to 0.6: the factory's rhythm x0.9", bed2.eco["line"]["rhythm"], 0.7 * 0.9, rel=0.02)
    ctx.check(abs(b1 - b0) < 0.6 and bed2.dev["st"]["ease"] == 1 and math.isfinite(per), "and her own breath as it was (%.1f, %.1f a minute)" % (b0, b1))


def _f5(ctx):
    C = P.compiled("lung")
    ctx.check("follow" not in C.verbs and "follow" not in ctx.sp["verbs"], "F5: no verb named follow")
    ctx.check("paced" not in C.exposure and "paced" not in PM.EXPOSURE, "F5: no exposure named paced")
    code = re.sub(r'""".*?"""|#[^\n]*', "", ctx.source(), flags=re.S)
    ctx.check(not re.search(r"\bbody\.\w+\s*[-+*/]?=[^=]|\.effect\(|add_effect", code), "F5: the module writes nothing at all to her body")
    bed, six = _ring(ctx)
    _still(six)
    before = [bed.k.snap(bed.H, bed.dev, h.slot, h.n, h.ah)["bpm"] for h in six]
    done = [v for v in ("unmask", "decouple", "valve1", "valve2", "valve3") if bed.act(v, six[0].slot if v == "unmask" else None).ok]
    after = [bed.k.snap(bed.H, bed.dev, h.slot, h.n, h.ah)["bpm"] for h in six]
    ctx.check(len(done) == 5 and all(b <= a + 0.05 for a, b in zip(before, after)), "F5: no offered verb raises her breathing (%s)" % ", ".join(done))


def _session(ctx, seed, out=False, angry=0, tied=0.0):
    """A whole session (390 clock s) of six women with minds of their own: (stutters, mean rhythm, share of the time she refuses)."""
    bed = type(ctx)(ctx.kind, ctx.seed + seed).bed(mind=True)       # (women of their own, dice of their own)
    six = [bed.put("rested", out=out, days=2.0) for _ in range(6)]
    for h in six:
        h.med.setdefault("grade", {})["nerve"] = 0.6
        if not out:
            h.ah["by"] = "alien1"                          # (someone put her here: her anger rests where captivity puts it)
    if tied:
        for i, a in enumerate(six):
            for b in six[i + 1:]:
                SOC.bond(bed.H, a.nid, b.nid, tied, bed.now)
    rh, no, told = [], 0, 0
    for _ in range(130):
        for h in six[:angry]:
            h.set(anger=0.7, fear=0.1)
        bed.run(3)
        rh.append(bed.eco["line"]["rhythm"])
        for h in six:
            if h.held and not out:
                told, no = told + 1, no + (h.mode == "strike")
    return bed.dev["st"]["stut"], sum(rh) / len(rh), no / max(1, told)


def _minds(ctx):
    """A strike has a cause: a ring nobody has wronged only breathes, near the player as away from her; anger and ties break it."""
    far = _session(ctx, 0, out=True)[1]
    calm = [_session(ctx, i) for i in range(5)]
    mean = lambda rows, k: sum(r[k] for r in rows) / len(rows)
    told = ", ".join("%d and %.2f" % c[:2] for c in calm)
    ctx.check(sum(c[0] for c in calm) <= 2 and mean(calm, 1) >= 0.52 and min(c[1] for c in calm) >= 0.42,
              "an untouched ring keeps the hive's time over a session: stutters and mean rhythm of five rings %s" % told)
    ctx.near("near and far are one life: the mean rhythm of five rings near the player against one far", mean(calm, 1), far, tol=0.08)
    bg = KS.spec("lung")["mind"]["bg"]["strike"]
    ctx.near("... and so is the share of the time they refuse, near against far", mean(calm, 2), bg, tol=0.02)
    one = [_session(ctx, i, angry=1, tied=0.7) for i in range(3)]
    six = [_session(ctx, i, angry=6, tied=0.7) for i in range(2)]
    ctx.check(sum(c[0] for c in one) >= 1 and all(c[0] >= 2 for c in six),
              "one angry woman among friends can break it, and six do (%s and %s stutters)" % ([c[0] for c in one], [c[0] for c in six]))
    ctx.check(mean(calm, 1) > mean(six, 1) + 0.1 and mean(one, 1) > mean(six, 1),
              "the more of them, the less the hive has of it (mean rhythm %.2f, one angry %.2f, six %.2f)" % (mean(calm, 1), mean(one, 1), mean(six, 1)))
    # a refusal spends her: she does not stand up again at once
    k = ctx.k
    c = {"Ag": 0.8, "stub": 0.6, "F": 0.1, "X": 0.0, "calm": 0.2, "disciplined": 0.2, "tone": 0.8, "courage": 0.5}
    fresh, spent = (k.scores(c, {"resist": 0.9}, {"lung_on": True, "lung_spent": x}, 0.0)["strike"] for x in (0.0, 1.0))
    none = k.scores(dict(c, Ag=0.2), {"resist": 0.9}, {"lung_on": True}, 0.0)["strike"]
    ctx.check(none <= -1.0 and fresh > 1.0 > 0.0 > spent, "no cause, no strike (%.2f); wronged she would (%.2f); just spent she cannot (%.2f)" % (none, fresh, spent))


def _heal(ctx):
    """Junk in a save heals at the next beat: no mask's record can raise twice."""
    bed, six = _ring(ctx, 3)
    good = {"on": True, "why": None, "t": 0.0, "w": 0.0}
    bad = []
    for junk in (None, "x", float("nan"), {}, True, 7, [None] * 6, [{}] * 6, [{"on": 1}] * 6, ["a"] * 6, [dict(good, w="x")] * 6, [dict(good, t=None)] * 6, [good]):
        for v in ([0, 0, 0], None, "x", [1], {}):
            bed.dev["proc"]["s"], bed.dev["proc"]["v"] = copy.deepcopy(junk), copy.deepcopy(v)
            try:
                bed.k.vals(bed.H, bed.hive, bed.dev, 0, six[0].n, six[0].sm)
                bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
                for h in six:
                    bed.k.tick(bed.H, bed.hive, bed.dev, h.slot, h.n, h.ah, 1.0, bed.now)
                s = bed.dev["proc"]["s"]
                ok = len(s) == 6 and all(isinstance(x["on"], bool) and x["w"] == x["w"] for x in s) and len(bed.dev["proc"]["v"]) == 3
            except Exception as e:
                ok = repr(e)
            if ok is not True:
                bad.append((junk, v, ok))
    ctx.check(not bad, "a spoilt record of the masks or the valves is whole again after one beat (65 cases)%s" % (": %r" % (bad[0],) if bad else ""))


def _truth(ctx):
    """What the panel says of the vine beds is what the vines get; what the player's hand costs the hive is hers in the books."""
    def gel(still):
        bed = ctx.bed(mind=False, others=("vine",))
        six = [bed.put("rested", **QUIET) for _ in range(6)]
        bed.run(5)
        if still is None:
            bed.effect("stop")                             # (the same six in the same warm hall, and a lung that does not run)
        if still:
            for v in ("decouple", "valve1", "valve2", "valve3"):
                bed.act(v)
        a, x = bed.made("gel"), None
        for _ in range(4):
            _still(six)
            bed.run(50)
            x = bed.k.vals(bed.H, bed.hive, bed.dev, 0, six[0].n, None)["vines"]
        return bed.made("gel") - a, float(x[1:])
    alone, x0 = gel(None)
    ctx.near("of a stopped lung the panel says the vines get nothing", x0, 1.0, tol=0.001)
    for still, name in ((False, "breathing"), (True, "stilled")):
        got, says = gel(still)
        ctx.near("the panel's word on the vine beds (%s) against the gel they made" % name, says / x0, got / alone, rel=0.02)
    bed, six = _ring(ctx)
    _still(six)
    bed.act("decouple")
    ctx.check(all(ECO.tagged(bed.hive, w, bed.now + 100) for w in ("line:rhythm", "line:pneuma", "deck:1")),
              "from the first step of it, what the lung no longer gives carries the player's tag (F1(1))")
    for v in ("valve1", "valve2", "valve3"):
        bed.act(v)
    bed.run(20)
    mine = lambda: [x["eff"] for x in bed.eco["hold"] if x.get("dev") == bed.dev["id"] or x.get("src") == bed.dev["id"]]
    ctx.check(mine() and bed.do("restart") and not mine(), "a Wright comes, and nothing the player shut stays shut (%s)" % mine())
    a = bed.eco["line"]["pneuma"]
    for _ in range(5):
        _still(six)
        bed.run(50)
    w = bed.k.vals(bed.H, bed.hive, bed.dev, 0, six[0].n, None)
    ctx.check(bed.eco["line"]["pneuma"] > a + 0.5 and bed.eco["line"]["rhythm"] > 0.6 and not w["waits"] and "holds" not in w["word"],
              "started again it gives again: pneuma %.2f, rhythm %.2f after five game hours, as its panel says" % (bed.eco["line"]["pneuma"], bed.eco["line"]["rhythm"]))
    bed.k.ease(bed.H, bed.hive, bed.dev, six[0].slot, six[0].n, six[0].ah, 1.0, bed.now)
    w = bed.k.vals(bed.H, bed.hive, bed.dev, six[0].slot, six[0].n, None)["maskw"]
    ctx.check("rest" in w and "sick" not in w, "spared by the floor, the panel does not call it sickness (%s)" % w)


def _seats(ctx):
    """The browser draws her where the server holds her: every hall size's thrones (hive_gen2) against the model's PLAN."""
    js = open(os.path.join(ROOT, "web", "js", "hollow", "kind_lung.js"), encoding="utf-8").read()
    ox, oy, oz = json.loads(re.search(r"\n  origin: (\[[^\]]*\])", js).group(1))
    seat_h = float(re.search(r"SEAT_H = ([\d.]+)", js).group(1))
    for size, key in (("small", "S"), ("medium", "L"), ("large", "L")):
        model = json.loads(re.search(r"\n  %s: \{.*?seats: (\[\[.*?\]\])" % key, js).group(1))
        plan = G2.build_hive2(3, size=size, blocks=False)
        spec = [s for s in G2.specs_of(plan if isinstance(plan, dict) else plan[0]) if s.get("kind") == "lung"][0]
        near = float(re.search(r"SEAT_IN = ([\d.]+)", js).group(1))
        worst = turned = 0.0
        for i, (mx, mz) in enumerate(model):
            in_ = 1.0 - near / math.hypot(mx, mz)
            mx, mz = mx * in_, mz * in_
            pos, yaw = ctx.k.body_at(spec, i)
            hub, a = spec["hub"], -spec["f"] * math.pi / 2
            dx, dz = pos[0] - hub[0] - 0.5, pos[2] - hub[2] - 0.5
            x, z = dx * math.cos(a) - dz * math.sin(a) + ox, dx * math.sin(a) + dz * math.cos(a) + oz
            worst = max(worst, abs(x - mx), abs(z - mz), abs(pos[1] - hub[1] + oy - seat_h))
            d = yaw - (a + math.atan2(mx, mz))
            turned = max(turned, abs(math.atan2(math.sin(d), math.cos(d))))
        ctx.check(worst < 0.01 and turned < 0.01, "%s hall: she sits where her throne is drawn (off by %.3f m, %.3f rad)" % (size, worst, turned))


# the picture itself, in Node: the renderer with one lung in it for each lay of the hall, the tile's geometry the server's own
SEEN = r"""
const THREE = await import(DATA.three), DV = await import('./js/hollow/devices.js'); await import('./js/hollow/poses_all.js');
const { WORLD_H: H } = await import('./js/shapes.js');
const { DeviceVisuals, kindDef, kindMeta } = DV, K = kindDef('lung'), V3 = (a, b, c) => new THREE.Vector3(a, b, c), out = {};
const idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
function person(h) {                                 // her skeleton as person.js builds it
  const s = h / 32, group = new THREE.Group(), j = {}, J = (p, x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); p.add(o); return o; }, root = J(group, 0, 0, 0); root.scale.setScalar(s);
  j.hips = J(root, 0, 12, 0); j.spine = J(j.hips, 0, 4, 0); j.chest = J(j.spine, 0, 2, 0); j.neck = J(j.chest, 0, 6, 0); j.head = J(j.neck, 0, 0, 0);
  for (const [q, sx] of [['L', -1], ['R', 1]]) { j['shoulder' + q] = J(j.chest, sx * 5.3, 4.5, 0); j['elbow' + q] = J(j['shoulder' + q], 0, -4.5, 0); j['hip' + q] = J(j.hips, sx * 2.2, 0, 0); j['knee' + q] = J(j['hip' + q], 0, -6, 0); }
  const B = { chestW: 7.6, chestD: 3.8, chestH: 6, waistW: 6.8, waistH: 2, hipsW: 8, hipsH: 4, armW: 3, armD: 4, upperArm: 6, lowerArm: 6, legW: 4, shinW: 3.6, shinD: 3.6, thighLen: 6, shinLen: 6, legX: 2.2, head: 8, legLen: 12, total: 32 };
  return { group, root, j, B, s, dims: { H: h, s, B, legLen: 12 * s }, lightF: 0.1, torchF: 0, t: 0, setLight() {} };
}
for (const [size, { f, g }] of Object.entries(DATA.halls)) {
  const chunks = new Map(), put = (x, y, z, id, meta, tile) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {}, light: new Uint8Array(256 * H).fill(58) }); const c = chunks.get(k), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta; if (tile) c.tiles[i] = tile; };
  const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  const world = { chunks, listeners: [], chunk: (a, b) => chunks.get(a + ',' + b), get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: (x, y, z) => (at(x, z) ? at(x, z).meta[idx(x, y, z)] : 0), getTile: (x, y, z) => (at(x, z) && at(x, z).tiles[idx(x, y, z)]) || null, lightAt: () => [3, 10] };
  const game = { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(60, 1.5, 0.05, 600), world, reg: { blocks: [{ name: 'air' }, { name: 'hollow_deck' }, { name: 'hdev_lung' }] }, entities: { map: new Map() }, admin: { cut: Infinity, cutAt() { return Infinity; } }, ui: { find: () => null }, player: { pos: [0, 40, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
  const x = 8, y = 40, z = 8, ids = g.sc.map((_, i) => 'n' + i), st = Object.assign({}, K.demo.st), base = V3(x + 0.5, y, z + 0.5), o = out[size] = {};
  for (let a = -16; a <= 16; a += 8) for (let b = -16; b <= 16; b += 8) put(x + a, 39, z + b, 1, 0);
  put(x, y, z, 2, f, { type: 'hdev', kind: 'lung', dev: 'h1:lung:1', v: 1, f, occ: ids, pw: 1, st, cfg: {}, g });
  const heads = g.sc.map((q, i) => { const m = person([1.5, 1.92, 1.67][i % 3]), ob = new THREE.Group(); ob.add(m.group); ob.position.set(base.x + q[0], y + q[1] - 12 * m.s, base.z + q[2]); ob.rotation.y = q[3]; game.scene.add(ob); ob.updateMatrixWorld(true);
    game.entities.map.set(ids[i], { id: ids[i], model: m, obj: ob, pos: [0, 0, 0], last: { name: 'M', hold: { k: 'lung', m: 'calm', at: [x, y, z], s: i } } }); return m.j.head; });
  const D = new DeviceVisuals(game, null), cam = game.camera; for (const c of chunks.values()) D.onChunk(c);
  const d = D.devAt(x, y, z), look = (n) => { cam.position.set(d.mid.x + 2, d.mid.y - 1, d.mid.z + n); cam.lookAt(d.mid.x, d.mid.y, d.mid.z); cam.updateMatrixWorld(); }, run = (s, each) => { for (let i = 0; i < s * 20; i++) { D.update(1 / 20, cam); if (each) each(); } };
  look(9); run(3);
  const v = d.vis; v.grp.updateMatrixWorld(true);
  o.lay = v.L.k > 1 ? 'L' : 'S'; o.near = D._drawStats(d);
  // the wheel a hand works, against where the service point of this device lies
  const row = d.service.restart, q = row[1], c = Math.cos(d.yaw), s = Math.sin(d.yaw), own = row[3] !== 'a';
  const T = V3((own ? d.ox : base.x) + q[0] * c + q[2] * s, (own ? d.oy : y) + q[1], (own ? d.oz : base.z) - q[0] * s + q[2] * c);
  o.wheel = v.grp.localToWorld(v.wp[0].clone()).distanceTo(T);
  // a look at each throne from its side
  o.throne = g.sc.map((e) => { const t = V3(base.x + e[0], y + 1.15, base.z + e[2]), from = t.clone().add(V3(2.5 * Math.cos(e[3]), 0.4, -2.5 * Math.sin(e[3]))), h = D.pickDevice({ origin: from, direction: t.clone().sub(from).normalize() }, 5); return h ? h.dist : 99; });
  // each mask: on her face, and off it on its hook
  const m4 = new THREE.Matrix4(), gap = () => heads.map((h, i) => { v.masks.getMatrixAt(i, m4); return V3(0, 0, 0).setFromMatrixPosition(m4).distanceTo(h.localToWorld(V3(0, 1.5, -4.05))); });
  o.worn = Math.max(...gap()); d.st = { ...st, mask: 0 }; run(4); o.hung = Math.min(...gap());
  // her chest and the lung, a minute of each: how often and how deep she breathes, how far the lung swings
  const see = (S, pw) => { d.st = S; d.pw = pw; run(15); let n = 0, was = 1, lo = 9, hi = -9, l0 = 9, l1 = -9; run(60, () => { const b = d.hx[1].bp; if (b > 0.5 && was <= 0.5) n++; was = b; lo = Math.min(lo, b); hi = Math.max(hi, b); const w = v.lungs.scale.x; l0 = Math.min(l0, w); l1 = Math.max(l1, w); }); return [n, hi - lo, l1 - l0]; };
  if (size === 'small') { o.breath = { calm: see(st, 1), eased: see({ ...st, ease: 1 }, 1), stilled: see({ ...st, still: 1 }, 1), off: see({ ...st, on: false }, 1), unpowered: see(st, 0), poor: see({ ...st, rh: 0.3 }, 1) }; d.st = { ...st, mask: 0 }; run(1); o.bare = d.hx.map((h) => h.bp === undefined); }
  // the two looks of its own
  d.st = st; d.pw = 1; const tone = (cfg) => { d.cfg = cfg; run(0.5); return [v.mF.uInnerC, v.wayDv.uColor].map((k) => [k.r ?? k.x, k.g ?? k.y, k.b ?? k.z]); };
  o.looks = [tone({}), tone({ membrane: '#ff0000' }), tone({ breath: '#0000ff' }), tone({ membrane: 7, breath: 'junk' })];
  o.far = [60, 75, 90, 110].map((n) => { look(n); run(2); return Object.assign(D._drawStats(d), { tier: d.tierN, n }); });
  o.errs = [...D._errs.entries()].map((e) => String(e).slice(0, 200));
}
console.log(JSON.stringify(out));
"""


def _hall(ctx, size):
    """The tile's facing and geometry in a hall of this size, as the server sends them."""
    plan = G2.build_hive2(3, size=size, blocks=False)
    spec = dict([s for s in G2.specs_of(plan if isinstance(plan, dict) else plan[0]) if s.get("kind") == "lung"][0])
    spec["body"] = [list(p) + [yaw] for p, yaw in (ctx.k.body_at(spec, i) for i in range(6))]
    return {"f": spec["f"], "g": DV.Devices.geometry(None, {"size": size}, spec)}


def _seen(ctx):
    """What is drawn is what is so, in either lay of the hall."""
    o = ctx.node(SEEN, {"three": "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js"), "halls": {z: _hall(ctx, z) for z in ("small", "large")}}, timeout=180)
    if o is None:
        return
    for size, r in o.items():
        ctx.check(not r["errs"] and r["lay"] == {"small": "S", "large": "L"}[size], "%s hall: drawn in its own lay (%s), without an error %s" % (size, r["lay"], r["errs"]))
        far = [q for q in r["far"] if q["tier"] == 1]
        ctx.check(r["near"]["draws"] <= 14 and r["near"]["tris"] <= 30000 and all(q["draws"] <= 4 and 0 < q["tris"] <= 12000 for q in far) and far,
                  "%s hall: within its budget, near and far (%s, %s)" % (size, r["near"], r["far"]))
        ctx.check(r["wheel"] < 0.05, "%s hall: it is mended at the first pipe's wheel (%.2f m off)" % (size, r["wheel"]))
        ctx.check(all(1.0 < t < 2.6 for t in r["throne"]), "%s hall: a look at any throne meets the machine (%s)" % (size, ["%.1f" % t for t in r["throne"]]))
        ctx.check(r["worn"] < 0.03 and r["hung"] > 0.4, "%s hall: a mask lies on her face or hangs clear of it on its hook (%.3f m, %.2f m)" % (size, r["worn"], r["hung"]))
        plain, red, blue, junk = r["looks"]
        ctx.check(red[0] != plain[0] and red[1] == plain[1] and blue[1] != plain[1] and blue[0] == plain[0] and junk == plain,
                  "%s hall: each of its two looks colours its own light, and junk is its default" % size)
    b = o["small"]["breath"]
    ctx.check(all(abs(n - b["calm"][0]) <= 1 and depth > 0.9 for n, depth, _ in b.values()) and 11 <= b["calm"][0] <= 13,
              "F5 in the picture: she breathes at her own rate and depth, whatever the lung does (%s a minute)" % {k: q[0] for k, q in b.items()})
    ctx.check(b["calm"][2] > 0.15 and max(b[k][2] for k in ("stilled", "off", "unpowered")) < 0.02, "and the lung stands when it is stilled, off or without power (%s)" % {k: round(q[2], 3) for k, q in b.items()})
    ctx.check(all(o["small"]["bare"]), "without a mask her chest is not the lung's to show")


def _log(ctx):
    """Every line it writes into its log has words of its own (a key without a template reads as nothing at all)."""
    with open(os.path.join(ROOT, "sentient", "hollow", "dev_lung.py"), encoding="utf-8") as fh:
        keys = set(re.findall(r'devices\.log\(dev, "(\w+)"', fh.read()))
    lost = sorted(k for k in keys if PT.log_text("lung", k, {"n": 2, "name": "Mara", "cause": "a breath strike"}) == PT.TEXT["log_unknown"])
    ctx.check(len(keys) == 3 and not lost, "its log lines are written out: %s%s" % (sorted(keys), "; without words: %s" % lost if lost else ""))


def checks(ctx):
    _log(ctx)
    _seats(ctx)
    _seen(ctx)
    _work(ctx)
    _strike(ctx)
    _mask(ctx)
    _panel(ctx)
    _truth(ctx)
    _heal(ctx)
    _minds(ctx)
    _f5(ctx)
    return ctx.results


def world(ctx, w):
    st = w.dev["st"]
    ctx.check(6.0 <= st["per"] <= 14.0 and 0.0 <= st["ph"] <= 1.0, "it breathes in the real hive (%.1f s a breath)" % st["per"])
