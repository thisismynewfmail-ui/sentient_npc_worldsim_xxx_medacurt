"""Mind's-Eye Lathe (WP-D6.4): what is the Lathe's alone - the drawing's rate, the tool a design wears, the flaw that surfaces
as a machine's fault days later (never a harm to anyone), the headache's bound, the rest, the shelf, the bent line."""
from sentient.hollow import growth as GR
from sentient.hollow import kindspec as KS
from sentient.hollow import panel as P


def _planned(bed, her=None, t=0):
    """What `apply` waits for: an upgrade planned, a slate and a plate in the vaults.  (The Lathe itself is the machine: nothing else
    need stand in the hive.)"""
    up = bed.eco["growth"].setdefault("up", [])
    if not any(u.get("dev") == bed.dev["id"] for u in up):
        up.append({"dev": bed.dev["id"], "kind": "mindseye", "t": bed.now, "by": "a1"})
    bed.stock("designs", 1.0)
    bed.stock("plates", 1.0)


def _state(des=0.4, slate=1.0):
    """The slab half drawn, a slate waiting, a tool on the shelf: what most of the panel's verbs ask for."""
    def f(bed, her, t):
        bed.eco["study"]["designs_p"] = max(bed.eco["study"]["designs_p"], des)
        bed.dev.setdefault("tray", {})["designs"] = slate
        bed.dev.setdefault("proc", {}).update(ref=1.0, shelf=["compass"])
    return f


def _once(verb, slot=None):
    def f(bed, her, t):
        _state()(bed, her, t)
        if int(t) == 3:
            bed.act(verb, slot=slot)
    return f


def _done(bed, her, t):
    if int(t) == 2:
        bed.eco["study"]["designs_p"] = 0.9995


REACH = {
    "line": lambda bed, her, t: bed.eco["study"].update(designs_p=0.2495) if int(t) == 2 else None,
    "slate": _done, "rest": _once("rest"), "smear": _once("smear"), "dark": _once("root"),
    "design": lambda bed, her, t: her.set(fear=0.0, curiosity=0.8, curious=1.0, intellectual=0.9, anger=0.0),
    "flaw": lambda bed, her, t: (_state()(bed, her, t), her.set(fear=0.0, anger=0.9, willpower=1.0, courage=1.0, intellectual=1.0,
                                                               rebellious=1.0, curious=0.0)),
    "strain": lambda bed, her, t: (her.set(energy=0.3, strain=0.4, curious=0.0, intellectual=0.0, anger=0.0),
                                   bed.dev["proc"]["s"][0].update(ache=0.35)),
    "endure": lambda bed, her, t: her.set(fear=0.2, curious=0.0, intellectual=0.0, anger=0.0, curiosity=0.0, disciplined=1.0),
    "panic": lambda bed, her, t: her.set(fear=1.0, anxiety=1.0, courage=0.0, willpower=0.0),
    "despair": lambda bed, her, t: her.set(sadness=1.0, grief=1.0, fear=0.1, hope=0.0, days=20.0, curious=0.0, intellectual=0.0),
    "watch": lambda bed, her, t: bed.eco["study"].update(designs_p=0.2495) if int(t) == 2 else None,
    "verb:smear": _state(), "verb:bend": _state(), "verb:slate": _state(), "verb:tool": _state(),
    "chore:apply": _planned,
    "verb:cool": lambda bed, her, t: bed.dev["proc"]["s"][0].update(ache=0.2),
}


def _head(her):
    return her.body.parts["head"]["pain"]


def _never_more(ctx):
    """Whatever the player does, her head is at no moment worse than it would have been without him (decisions.md boundary 6):
    each act against an untouched twin, from the states in which something could be set going again."""
    from sentient.hollow import devices as DV
    worse, done, was = [], set(), dict(DV.MONOTONE)
    for des, tray, ache in ((1.0, 1.0, 0.0), (0.93, 1.0, 0.1), (0.4, 0.0, 0.2)):
        for verb in ("rest", "whiskers", "smear", "slate", "root", "dial", "tool"):
            bed = ctx.bed(mind=False)
            her = bed.put("rested")
            bed.line("torque", 0.0)                                    # (the belts stand: nobody but the player empties the tray)
            _state(des, tray)(bed, her, 0)
            bed.dev["proc"]["s"][0]["ache"] = ache
            bed.run(2)
            twin = bed.twin()
            hers = next(iter(twin.women.values()))
            if not bed.act(verb, arg=["glare", 0.4] if verb == "dial" else None, slot=0 if verb == "whiskers" else None).ok:
                continue
            done.add(verb)
            for i in range(5):
                bed.run(0.5 * ctx.GH, scale=5.0)
                twin.run(0.5 * ctx.GH, scale=5.0)
                if _head(her) > _head(hers) + 0.004:
                    worse.append((verb, des, tray, i, round(_head(her), 3), round(_head(hers), 3)))
    ctx.check(done == {"rest", "whiskers", "smear", "slate", "root", "dial", "tool"} and not worse,
              "no act of the player's leaves her head worse at any time than an untouched twin's (%d verbs, 3 states; %r)" % (len(done), worse[:4]))
    # the same at fractions of a second, on the very clock value the slab was worked at last (a time rounded up lies after it)
    no = []
    for i in range(24):
        bed = ctx.bed(mind=False)
        bed.put("rested")
        bed.line("torque", 0.0)
        _state(1.0, 1.0)(bed, None, 0)
        bed.run(2)
        bed.run(0.1 + 0.01137 * i)
        verb = ("smear", "slate")[i % 2]
        if not bed.act(verb).ok:
            no.append((verb, i))
    ctx.check(not no, "a smear or a slate taken from a whole plan is never refused, whatever the fraction of the second (%r)" % (no[:6],))
    ctx.check(dict(DV.MONOTONE) == was, "... and the monitor had nothing to undo")


def _end(ctx):
    """Past her session's end nothing is asked of her until a unit lets her up: no line drawn, no tool worn, and the panel says so."""
    GH = ctx.GH
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    her.pin(energy=0.95)
    bed.run(her.ah["end_t"] - bed.now - 5)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
    ctx.check(v["pace"] > 0 and bed.dev["proc"]["works"], "to the last seconds of her session she is drawn from")
    bed.run(5.5)
    d, u = bed.eco["study"]["designs_p"], bed.used("tools")
    ctx.near("over her session a design has cost one tool", u, d, rel=0.01)
    bed.run(10)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
    ctx.check(her.held and bed.eco["study"]["designs_p"] == d and bed.used("tools") - u < 1e-6,
              "past it, still in the chair: nothing drawn, no tool worn (%.4f)" % (bed.used("tools") - u))
    ctx.check(v["pace"] == 0 and v["slab"] == "dim" and v["doing"].startswith("Nothing more is asked") and bed.dev["st"]["rest"] == 1
              and not bed.dev["proc"]["works"] and bed.k.lamp(bed.H, bed.hive, bed.dev) == "resting", "... and the panel, the lamp and the slab say it")
    # the same price in a hive far away, at whatever beat: the ledger charges whole beats, she is drawn from for a part of one
    for beat in (20.0, 120.0):
        bed = ctx.bed(mind=False)
        bed.run(2)
        bed.put("rested", out=True)
        made, u = -bed.eco["study"]["designs_p"], bed.used("tools")
        for _ in range(int(4 * GH / beat) + 1):
            bed.run(beat, scale=beat, step=beat, every=beat)
        made += bed.eco["study"]["designs_p"] + bed.tray("designs")
        ctx.near("... and out of the world, worked every %d s" % beat, bed.used("tools") - u, made, rel=0.01)


def _event(ctx):
    """Both sides of the row are paid at the event, by the kind itself (the row says 0.0): never twice, also in the beat in which a woman
    is put in before the machine was ever worked, never beyond what the hoard can spare, and at the pace the deck's power leaves."""
    GH = ctx.GH
    ctx.check(ctx.sp["makes"]["designs"] == 0.0 and ctx.sp["eats"]["tools"] == 0.0, "the row books neither the slates nor the tools by the hour")
    bed = ctx.bed(mind=False, nominal=False)
    bed.eco["stock"]["tools"] = 2.0
    bed.put("rested", out=True)
    bed.run(120, scale=120, step=120, every=120)
    ctx.check(des_of(bed) > 0.1, "put in before its first beat, she is drawn from in it (%.3f)" % des_of(bed))
    ctx.near("... and that beat is charged once", 2.0 - bed.eco["stock"]["tools"], des_of(bed), rel=0.01)
    for beat in (1.0, 20.0, 120.0):
        bed = ctx.bed(mind=False, nominal=False)
        bed.eco["stock"]["tools"] = 0.2
        bed.run(2)
        bed.put("rested", out=True)
        bed.run(2.8 * GH, scale=beat, step=beat, every=beat)
        spare = 0.2 - bed.eco["stock"]["tools"]
        ctx.check(0.05 < des_of(bed) <= 0.2 + 1e-6 and abs(spare - des_of(bed)) < 2e-3,
                  "a fifth of a tool in the hoard draws a fifth of a design at most, worked every %d s (%.4f for %.4f)" % (beat, des_of(bed), spare))
    pace = {}
    for band in (None, "dim", "shed"):
        bed = ctx.bed(mind=False)
        if band:
            bed.band(band)
        bed.put("rested").pin(energy=0.95)
        bed.run(5)
        d = des_of(bed)
        bed.run(0.5 * GH)
        pace[band] = des_of(bed) - d
    ctx.near("on a DIM deck the drawing runs at three quarters", pace["dim"] / pace[None], 0.75, rel=0.04)
    ctx.check(pace["shed"] < 1e-9, "on a SHED deck nothing is drawn (%r)" % pace["shed"])


def _bare(ctx):
    """Nothing on the shelf and nothing to spare in the hoard: nothing is asked of her, and the panel, the exposure and the monitor's flag
    say so from the first reading on, before the hive's ledger has settled a beat."""
    bed = ctx.bed(mind=False, nominal=False)
    bed.eco["stock"]["tools"] = 0.0
    her = bed.put("rested")
    for when in ("as she is laid in", "a beat later", "an hour later"):
        ahead = P.exposure(bed.H, bed.hive, bed.dev, 0)["head"]
        v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
        ctx.check(ahead == 0.0 and not bed.dev["proc"]["works"] and v["pace"] == 0 and v["rate"] == 0 and "nothing on the shelf" in v["doing"],
                  "a bare shelf and an empty hoard, %s: nothing is asked of her, and every reading says it (%r, %r)" % (when, ahead, v["doing"]))
        bed.run(1 if when.startswith("as") else ctx.GH)
    ctx.check(des_of(bed) == 0.0 and _head(her) == 0.0, "... and nothing was drawn")
    bed.eco["stock"]["tools"] = 1.0
    bed.run(2)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
    ctx.check(des_of(bed) > 0 and bed.dev["proc"]["works"] and v["pace"] > 0, "a tool in the hoard: she is drawn from again, and the panel says that too")


def des_of(bed):
    return bed.eco["study"]["designs_p"]


def _tray(ctx):
    """st.tray, the browser's only word of the finished slate: the true number of whole ones in the tray, at once when one is taken."""
    bed = ctx.bed(mind=False)
    bed.line("torque", 0.0)
    ctx.check(bed.k.st0(bed.dev)["tray"] == 0, "a new Lathe's tray is empty")
    her = bed.put("rested")
    bed.eco["study"]["designs_p"] = 0.98
    bed.run(2)
    ctx.check(bed.dev["st"]["tray"] == 0 and bed.tray("designs") < 1.0, "nothing in the tray while the plan is not whole")
    seen = []
    for _ in range(40):
        bed.run(0.01 * ctx.GH)
        seen.append((bed.dev["st"]["tray"], int(bed.tray("designs"))))
    ctx.check(all(a == b for a, b in seen) and seen[-1][0] == 1, "the slate drops, and the tile says so in the same beat (%r)" % (seen[-1],))
    r = bed.act("slate")
    ctx.check(r.ok and bed.dev["st"]["tray"] == 0, "taken, it is gone from the tile at once, before the next beat")
    bed.dev["tray"]["designs"] = 1.0
    bed.run(1)
    was = bed.dev["st"]["tray"]
    bed.dev["tray"]["designs"] = 0.0
    bed.run(1)
    ctx.check(was == 1 and bed.dev["st"]["tray"] == 0 and her.held, "... and when the belts carry it off, with the next beat")


def _repaired(ctx):
    GH = ctx.GH

    def des(b):
        return b.eco["study"]["designs_p"]
    # the monitor's own number is the truth: nothing while the plan waits whole, and no more after a slate taken
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _state(1.0, 1.0)(bed, her, 0)
    bed.run(2)
    ctx.check(P.exposure(bed.H, bed.hive, bed.dev, 0)["head"] == 0.0 and not bed.dev["proc"]["works"], "a whole plan and a full tray: nothing is coming to her")
    bed.act("slate")
    bed.run(2)
    ctx.check(bed.dev["st"]["rest"] == 1 and P.exposure(bed.H, bed.hive, bed.dev, 0)["head"] == 0.0, "the slate taken: the slab stays dim for her")
    ctx.check(bed.release(her), "she is let out")
    bed.put("rested")
    d = des(bed)
    bed.run(0.5 * GH)
    ctx.check(des(bed) != d and bed.dev["proc"]["works"], "the next woman is drawn from as ever")

    # the row's stop
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(0.5 * GH)
    her.pin(energy=0.2)
    bed.run(2)
    d, a = des(bed), _head(her)
    bed.run(0.5 * GH)
    ctx.check(des(bed) == d and _head(her) < a and bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)["slab"] == "dim",
              "under a quarter of her strength nothing is drawn, her head eases and the panel says so")
    her.pin(energy=0.6)
    bed.run(5)
    ctx.check(des(bed) > d, "rested, she is drawn from again")

    # her craft: put in out of the world, it is read when she is seen
    bed = ctx.bed(mind=False)
    her = bed.woman("rested")
    her.n.skills["crafting"] = 0.9
    bed.try_put(her, out=True)
    bed.far(10, 2)
    bed.come(her)
    bed.run(2)
    ctx.near("her craft counts as soon as she is in the world", bed.dev["proc"]["s"][0]["craft"], 0.9)

    # her mind reads her craft and her own head
    c = {"st": {"on": True, "des": 0.4, "rest": 0}, "pain": 0.0, "tired": 0.0, "intellectual": 0.5, "curious": 0.5, "Cu": 0.3, "F": 0.1}
    f = [bed.k.scores(c, {"resist": 0.5}, {"lathe": x}, 0.0) for x in ({}, {"craft": 1.0}, {"head": 0.35})]
    ctx.near("a skilled hand is the likelier to draw it wrong", f[1]["flaw"] - f[0]["flaw"], 0.2, tol=1e-6)
    ctx.near("an aching head sags", f[2]["strain"] - f[0]["strain"], 0.75, tol=1e-6)
    bed = ctx.bed()
    her = bed.put("rested")
    her.n.skills["crafting"] = 0.8
    bed.run(5)
    ctx.near("... and both reach her mind", (her.n.hollow_cm.get("lathe") or {}).get("craft", -1.0), 0.8)

    # a false slate taken takes its flaw along; a line the player bent is his, not hers
    for loot in (True, False):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.eco["study"]["designs_p"] = 0.98
        bed.run(2)
        bed.act("bend", arg=P.clue_st(bed.H, bed.hive, bed.dev)["frags"])
        bed.run(0.4 * GH)
        fl = list(bed.eco["growth"].get("flaws") or ())
        ctx.check(len(fl) == 1 and fl[0]["by"] != her.nid and bed.tray("designs") == 1.0, "the bent line makes a false slate, and not in her name (%r)" % (fl,))
        if loot:
            ctx.check(bed.act("slate").ok and not bed.eco["growth"]["flaws"], "taken from the tray, it takes its flaw with it")
        GR.upgrade(bed.H, bed.hive, bed.dev, bed.unit("wright"), bed.now)
        ctx.check(bool(bed.dev.get("flaw")) is not loot, "the next machine is %s" % ("sound" if loot else "faulty"))

    # the slab shows what the hive has planned, also when it is planned half way
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.eco["study"]["designs_p"] = 0.4
    bed.run(2)
    _planned(bed)
    bed.run(8)
    ctx.check((bed.dev["proc"]["what"] or {}).get("dev") == bed.dev["id"], "an upgrade planned meanwhile is what she draws now")

    # junk in a save heals
    bad = []
    for junk in ({"what": "loom"}, {"what": 7}, {"bare_t": "a"}, {"halt_t": "a"}, {"halt_t": None}, {"hist": "abc"}, {"hist": [1, None, {"k": [1], "by": {}}]},
                 {"shelf": "compass"}, {"ref": "x"}, {"bent": 3}, {"s": [{"nid": "?", "till": "x"}]}, {"s": [{}]}, {"g": "x"}, {"what_t": "x"}):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        if "s" in junk and "nid" in junk["s"][0]:
            junk["s"][0]["nid"] = her.nid
        bed.dev["proc"].update(junk)
        bed.eco["study"]["designs_p"] = 0.995
        if "halt_t" in junk:
            bed.dev["st"]["on"] = False
        try:
            for i in range(4):
                bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now + i)
            bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
        except Exception as e:
            bad.append((junk, repr(e)))
    ctx.check(not bad, "junk in a saved record heals (%r)" % (bad[:2],))


CLIENT_JS = r"""
import * as THREE from 'three';
import KIND, { figureOf, planOf, findGlyphs } from './hollow/kind_mindseye.js';
import { orderGlyphs } from './hollow/widgets.js';
const out = { none: [], same: [], big: 0, knob: planOf('ignition').filter((l) => l.pts.length > 9 && Math.hypot(l.pts[0][0] - l.pts[l.pts.length - 1][0], l.pts[0][1] - l.pts[l.pts.length - 1][1]) < 0.02).length, glyphs: [findGlyphs(), orderGlyphs('frags', 3)] }, seen = new Map();
for (const k of KINDS) {
  if (!figureOf(k)) out.none.push(k);
  const s = String(figureOf(k)); if (seen.has(s)) out.same.push([k, seen.get(s)]); seen.set(s, k);
  out.big = Math.max(out.big, planOf(k).reduce((n, l) => n + l.pts.length - 1, 0));
}
// the machine itself on a stand-in for the renderer: what its lights and whiskers do in each state
const mesh = (g, m, u) => { const o = new THREE.Group(); o.geometry = g; return o; };
const wires = [], D = { S: { g: {}, m: new Proxy({}, { get: () => ({}) }) }, _own: [], _nearGroup: (v, p) => { const g = new THREE.Group(); p.add(g); return g; }, _memb: (v, u) => u, _mesh: mesh, _farGeo() {},
  _inst: (g, m, u, n) => Object.assign(new THREE.Group(), { geometry: g, setMatrixAt() {}, instanceMatrix: {}, instanceColor: { array: new Float32Array(n * 3) } }),
  _flex: () => ({ set(i, a, b) { wires[i] = b.clone(); }, commit() {} }), _model: (e) => e && e.m, _toWorld: (d, p) => p, _raise() {} };
const head = new THREE.Object3D(); head.position.set(0, 1.4, 0.25); head.scale.setScalar(0.05); head.updateMatrixWorld();
const her = { m: { j: { head } }, hold: {} };
const dev = { st: {}, cfg: {}, pwK: 1, glowK: 1, ph: 0, hum: 1, seed: 5, sm: { on: 1 }, u: { uLL: {}, uGlowC: {} } }, v = { grp: new THREE.Group(), att: new THREE.Group(), gdv: {} };
KIND.build(D, dev, v);
const f = { dt: 1 / 30, t: 0, full: true, occ: [her] };
const run = (st, pw, hold, n = 400) => {
  dev.st = Object.assign({ on: 1, des: 0.6, kind: 'loom', tools: [], clue: { frags: [2, 0, 1] } }, st); dev.pwK = pw; dev.glowK = 0.25 + 0.75 * pw; her.hold = hold;
  for (let i = 0; i < n; i++) { f.t += f.dt; KIND.frame(D, dev, v, f); }
  const skin = new THREE.Vector3(4.35, 4.5, -1.2); head.localToWorld(skin);
  return { lines: v.lines.geometry.drawRange.count, lamp: v.lineDv.uI, ink: v.lines.instanceColor.array[3], stone: v.paneDv.uInner, seams: v.gdv.uI, signs: v.signDv.uI, off: wires.slice(0, 10).reduce((m, w) => Math.min(m, w.distanceTo(skin)), 9) };
};
out.live = run({}, 1, { wh: 1 }); out.dead = run({}, 0, { wh: 1 }); out.stop = run({ on: false }, 1, { wh: 1 });
out.rest = run({ rest: 1 }, 1, { wh: 1, rs: 1 }); out.lifted = run({}, 1, { wh: 0 });
// the finished slate in its tray: true to st.tray, never there or gone at once; free for the rail's arm
const L = v.slate, box = () => { const P = L.P.array, lo = [9, 9, 9], hi = [-9, -9, -9], c = Math.cos(-0.14), s = Math.sin(-0.14); for (let i = L.from; i < L.from + L.n; i++) { const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2], q = [x, 1.36 + y * c - z * s, -1.45 + y * s + z * c]; for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], q[k]); hi[k] = Math.max(hi[k], q[k]); } } return { lo, hi, mid: lo.map((a, k) => (a + hi[k]) / 2), size: hi[0] - lo[0] }; };
const walk = (tray) => {                                                       // (its corners' greatest step in a frame; how large it was when it first showed outside the stone)
  dev.st = Object.assign({}, dev.st, { tray }); const was = L.P.array.slice(L.from * 3); let step = 0, n = 0;
  for (let i = 0; i < 150; i++) { f.t += f.dt; KIND.frame(D, dev, v, f); let m = 0, solid = false; for (let j = 0; j < L.n * 3; j += 3) { const a = L.from * 3 + j, P = L.P.array; m = Math.max(m, Math.hypot(P[a] - was[j], P[a + 1] - was[j + 1], P[a + 2] - was[j + 2])); if (P[a + 2] > 0.03) solid = true; was[j] = P[a]; was[j + 1] = P[a + 1]; was[j + 2] = P[a + 2]; } if (m > 1e-6) n++; if (solid && n > 1) step = Math.max(step, m); }
  return { step, n, size: box().size, mid: box().mid };
};
walk(0); out.tray = { none: box().size, set: walk(1), lift: walk(0), out: KIND.out, reads: KIND.reads.includes('tray') };
const v2 = { grp: new THREE.Group(), att: new THREE.Group(), gdv: {} }; KIND.build(D, dev, v2); dev.st = Object.assign({}, dev.st, { tray: 1, tools: ['iron_pickaxe', 'iron_pickaxe', 'iron_shovel', 'iron_pickaxe'] }); KIND.frame(D, dev, v2, f); out.tray.first = v2.slate.at;
const T = v2.rack.geo, TP = T.attributes.position, near = []; for (let i = 0; i < T.drawRange.count; i++) near.push(TP.getZ(T.index.getX(i))); out.bay = { tools: Math.max(...near), n: near.length, in: KIND.in };
out.hands = Object.fromEntries(Object.entries(KIND.service).map(([j, r]) => [j, Math.hypot(r[1][0] - 1, r[1][2] - 1)]));      // (from where the unit stands: hive2/deck3.py puts it a cell to her right and a cell behind her)
console.log(JSON.stringify(out));
"""


def _client(ctx):
    """The browser's side in Node (skipped without it, as everywhere): each machine its own figure on the slab, the finds' glyphs
    the panel's, the lights out without power while the cuts stay, the whiskers down in a rest."""
    import json
    import os
    import re
    import shutil
    import subprocess
    import tempfile
    node = shutil.which("node")
    if not node:
        return
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    tmp = tempfile.mkdtemp(prefix="mindseye_")
    try:
        three = "file://" + os.path.join(root, "web", "lib", "three.module.min.js")
        for sub in ("", "hollow"):
            os.makedirs(os.path.join(tmp, sub), exist_ok=True)
            src = os.path.join(root, "web", "js", sub)
            for name in os.listdir(src):
                if name.endswith(".js"):
                    with open(os.path.join(src, name), encoding="utf-8") as a, open(os.path.join(tmp, sub, name), "w", encoding="utf-8") as b:
                        b.write(re.sub(r"from 'three'", "from '%s'" % three, a.read()))
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "run.js"), "w", encoding="utf-8") as f:
            f.write("const KINDS = %s;\n" % json.dumps(sorted(KS.SPECS)) + CLIENT_JS.replace("from 'three'", "from '%s'" % three))
        r = subprocess.run([node, os.path.join(tmp, "run.js")], capture_output=True, text=True, timeout=120)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    try:
        o = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        ctx.check(False, "the client's side ran in Node: %s" % r.stderr.strip()[-600:])
        return
    ctx.check(not o["none"] and not o["same"] and o["big"] <= 300, "every one of the hive's %d machines has a figure of its own on the slab (without %r, alike %r, the longest %d pieces)" % (
        len(KS.SPECS), o["none"], o["same"], o["big"]))
    ctx.check(o["knob"] == 0, "the ignition's figure carries no round globe on its spire: a cut stone in a claw")
    ctx.check(o["glyphs"][0] == o["glyphs"][1], "the three finds wear the glyphs of the panel's three keys, in their order (%r)" % (o["glyphs"],))
    live = o["live"]
    ctx.check(live["lamp"] > 0.8 and live["seams"] > 0.4 and live["stone"] > 0.1, "fed, the lines, the stone and the seams are lit (%r)" % live)
    for name in ("dead", "stop"):
        d = o[name]
        ctx.check(max(d["lamp"], d["stone"], d["seams"], d["signs"]) < 0.03 and d["lines"] == live["lines"] > 0 and d["ink"] < 0.1,
                  "%s: no light left in it, the lines still there as dark cuts (%r)" % ({"dead": "without power", "stop": "switched off"}[name], d))
    ctx.check(o["rest"]["off"] < 0.06 and o["live"]["off"] < 0.06 and o["lifted"]["off"] > 0.1,
              "the whiskers lie on her temples at work and in a rest, and come off only by a hand (%.3f, %.3f, %.3f m)" % (live["off"], o["rest"]["off"], o["lifted"]["off"]))
    t, bay = o["tray"], o["bay"]
    ctx.check(t["reads"] and t["none"] < 1e-6 and t["set"]["size"] > 0.2 and t["first"] == 1, "an empty tray shows nothing, a slate made lies there, whole, at first sight too (%r)" % t)
    ctx.check(all(abs(a - b) < 0.06 for a, b in zip(t["set"]["mid"], t["out"])), "it lies where the rail's arm looks for it (%r, `out` %r)" % (t["set"]["mid"], t["out"]))
    ctx.check(t["set"]["n"] >= 40 and t["lift"]["n"] >= 25 and t["set"]["step"] < 0.03 and t["lift"]["step"] < 0.05 and t["lift"]["size"] < 1e-6,
              "it is set down and lifted off, never there or gone at once (%d and %d frames, %.1f and %.1f cm a frame)" % (t["set"]["n"], t["lift"]["n"], 100 * t["set"]["step"], 100 * t["lift"]["step"]))
    ctx.check(all(o["hands"][j] < 1.3 for j in ("apply", "tools", "restart")), "the kind's own chores are done within a unit's reach of its stand, not watched (%r)" % o["hands"])
    ctx.check(bay["n"] > 0 and bay["in"][2] - bay["tools"] > 0.1, "a full shelf leaves the bay free where the next tool is laid (%.2f m from the nearest)" % (bay["in"][2] - bay["tools"]))


def checks(ctx):
    GH = ctx.GH
    des = lambda b: b.eco["study"]["designs_p"]

    # the rate, and the tool a design wears
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    her.med["grade"] = {"mind": 0.9}
    her.n.skills["crafting"] = 0.5
    bed.run(GH)
    want = 0.15 * (0.5 + 0.9) * (1.0 + 0.3 * 0.5)
    ctx.near("a design's share drawn in a game hour: 0.15 x (0.5 + mind) x (1 + 0.3 craft)", des(bed), want, rel=0.02)
    ctx.near("... and the same share of a stolen tool is worn", bed.used("tools"), des(bed), rel=0.03)
    ctx.near("an hour's headache", her.body.parts["head"]["pain"], 0.12, tol=0.006)
    bed.run(2.0 * GH)
    ctx.check(her.body.parts["head"]["pain"] <= 0.35 + 1e-6, "three hours leave her a headache of %.3f, never past 0.35" % her.body.parts["head"]["pain"])
    bed.run(GH)
    ctx.check(not her.held, "three game hours and the grace are all: she is let up")

    # no tool: nothing to draw from.  A Drone's tool on the shelf: drawn from it, the hoard left alone, worn out after one design
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.stock("tools", 0.0)
    bed.run(GH)
    d0, a0 = des(bed), her.body.parts["head"]["pain"]
    ctx.check(d0 < 0.01 and a0 < 0.02, "with no tool at all nothing is drawn (%.3f) and nothing aches (%.3f)" % (d0, a0))
    ctx.check("tools" in bed.open_chores(), "a bare shelf calls a Drone")
    ctx.check(not bed.do("tools"), "with none in the hoard the Drone has nothing to bring")
    bed.stock("tools", 1.0)
    done = bed.do("tools")
    bed.stock("tools", 0.0)
    bed.run(1)
    ctx.check(done and "tools" not in bed.open_chores(), "the Drone lays a tool on it, and the call closes")
    ctx.check(isinstance(bed.dev["st"]["tools"], list), "the tool is seen on the shelf (%r)" % (bed.dev["st"]["tools"],))
    bed.run(GH)
    ctx.near("the shelf's tool alone keeps the drawing at its pace", des(bed) - d0, 0.15 * (1 + 0.3 * bed.dev["proc"]["s"][0]["craft"]), rel=0.05)
    ctx.near("... and wears by what was drawn", 1.0 - bed.dev["proc"]["ref"], des(bed) - d0, rel=0.05)
    r = bed.act("tool")
    ctx.check(r.ok and bed.dev["proc"]["ref"] == 0.0, "the player takes the tool back off the shelf (%s)" % r.text)

    # a slate: made once, waits in the tray, the next drawing waits whole on the slab and asks nothing more
    bed = ctx.bed(mind=False)
    her = bed.put("rested", out=True)
    bed.eco["study"]["designs_p"] = 0.97
    bed.far(0.5 * GH, 5)
    ctx.check(bed.tray("designs") == 1.0 and des(bed) < 0.1, "a finished drawing drops a slate into the tray and the slab starts anew")
    bed.eco["study"]["designs_p"] = 0.99
    bed.far(GH, 5)
    ctx.check(bed.tray("designs") == 1.0 and des(bed) == 1.0, "the tray is full: the next one waits whole on the slab, none is spilt")
    r = bed.act("slate")
    ctx.check(r.ok and bed.tray("designs") == 0.0, "the player takes the slate from the tray, not from the vaults (%s)" % r.text)

    # the flaw: drawn false -> a flaw waits in the growth -> the machine built from it faults 2 to 5 days later
    n = {0.0: 0, 1.0: 0}
    for f in n:
        bed = ctx.bed(mind=False, others=("loom",))
        her = bed.put("rested")
        her.pin(flaw=f)
        her.ah["flaw"] = f
        for i in range(4):
            bed.dev["tray"] = {}
            bed.eco["study"]["designs_p"] = 0.0
            bed.k._draw(bed.H, bed.hive, bed.dev, bed.dev["proc"], her.nid, 1.0, True, bed.now)
        n[f] = len(bed.eco["growth"].get("flaws") or ())
    ctx.check(n == {0.0: 0, 1.0: 4}, "true drawings give true slates, drawings all false give false ones (%r of 4)" % (n,))
    up = bed.other("loom")
    hurt = her.body.parts["head"]["pain"]
    GR.upgrade(bed.H, bed.hive, up, bed.unit("wright"), bed.now)
    fl = up.get("flaw") or {}
    days = (fl.get("t", 0.0) - bed.now) / ctx.DAY
    ctx.check(fl.get("by") == her.nid and 2.0 <= days <= 5.0, "a Wright builds from it: that machine will fault in %.1f days" % days)
    ctx.check(her.body.parts["head"]["pain"] == hurt and not (her.sm.get("failing")), "... a machine's fault: nothing was done to her")
    ctx.check(KS.will(None, "flaw", 0.05) == ctx.sp["mind"]["bg"]["flaw"], "out of the world the row's share is drawn false")

    # apply: the planned upgrade, by a Wright
    bed.eco["growth"].setdefault("up", []).append({"dev": up["id"], "kind": "loom", "t": bed.now, "by": "a1"})
    bed.stock("designs", 1.0)
    bed.run(2)
    was = up.get("up", 0)
    ctx.check("apply" in bed.open_chores(), "a slate in the vaults and an upgrade planned call a Wright")
    ctx.check(bed.do("apply") and up["up"] == was + 1, "the Wright works it into the loom")

    # rest: dim for an hour, her head eases, her end does not move
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(GH)
    end, a, d = her.ah["end_t"], bed.dev["proc"]["s"][0]["ache"], des(bed)
    x0 = bed.D.exposure(bed.hive, bed.dev, 0)["head"] if hasattr(bed.D, "exposure") else None
    ctx.check(bed.act("rest").ok and bed.dev["st"]["rest"] == 1, "the slab dims")
    bed.run(0.8 * GH)
    ctx.check(bed.dev["proc"]["s"][0]["ache"] < a - 0.06 and des(bed) - d < 0.005, "nothing is drawn and her head eases")
    ctx.check(her.ah["end_t"] == end, "a rest never lengthens her stay")
    if x0 is not None:
        ctx.check(bed.D.exposure(bed.hive, bed.dev, 0)["head"] <= x0 + 1e-9, "... nor the headache still to come")

    # the bent line, the smear, the root
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.eco["study"]["designs_p"] = 0.5
    bed.run(2)
    lock = P.clue_st(bed.H, bed.hive, bed.dev)["frags"]
    r = bed.act("bend", arg=lock)
    ctx.check(r.ok and bed.dev["proc"]["bend"] >= 1.0, "the fragments touched in the order they glow: a line is led astray (%s)" % r.text)
    ctx.check(bed.act("smear").ok and des(bed) == 0.0 and not bed.dev["proc"]["bent"], "a smear empties the slab, the bent line with it")
    ctx.check(bed.act("root").ok and bed.dev["st"]["on"] is False, "the pinched root kills the slab")
    d = des(bed)
    bed.run(20)
    ctx.check(des(bed) == d and bed.do("restart") and bed.dev["st"]["on"], "nothing is drawn until a Wright restarts it")
    ctx.check(bed.release(her), "whiskers, clasps: she is out")
    ctx.check(not bed.eco["study"]["designs_p"] > 0.2, "and the slab keeps only what was on it")
    _repaired(ctx)
    _never_more(ctx)
    _end(ctx)
    _event(ctx)
    _bare(ctx)
    _tray(ctx)
    _client(ctx)
    return ctx.results


def world(ctx, w):
    ctx.check(w.dev["kind"] == "mindseye" and "des" in w.dev["st"], "the Lathe stands in the real hive")
