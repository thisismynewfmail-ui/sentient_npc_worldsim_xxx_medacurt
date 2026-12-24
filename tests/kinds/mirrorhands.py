"""Mirror Hands (WP-D6.5): what is this kind's alone (docs/hollow-kinds/mirrorhands.md; plan.md 2.x).

The chain, link by link: her hands -> the library -> the reel -> the spool -> a Wright -> the looms; a false hand down the same
chain to a jammed loom, and the mending that ends it; and everything the player may do to it."""
import json
import os


def _reel_full(bed, her, t):
    """A cause of a finished spool: true hours, wound before she came."""
    k, p = bed.k, bed.dev.setdefault("proc", {})
    if t < 1.0 and not bed.tray("hands"):
        w = k._hands(bed.H, bed.hive, bed.dev, her.slot, her.nid, bed.now)
        if w:
            k._reel(bed.dev, w)["n"] = 0.999
            p["reel"]["h"] = 2.0


def _all_but(bed, her, t):
    """A cause of `taken`: she has been here a while (most of what she sees taken is wound already)."""
    if t < 1.0:
        bed.k.place(bed.dev, her.slot)["got"] = 0.249


REACH = {
    "taken": _all_but,
    "eased": lambda bed, her, t: bed.act("rest") if t == 2.0 else None,
    "undone": lambda bed, her, t: bed.act("scramble") if t == 30.0 else None,
    "spoil": lambda bed, her, t: her.set(anger=0.9, defiance=1.0, fear=0.1),
    "tire": lambda bed, her, t: her.set(strain=0.38, energy=0.15),
    "despair": lambda bed, her, t: her.set(sadness=0.9, hope=0.05),
    "verb:spool": _reel_full,
    "verb:scramble": lambda bed, her, t: None,
}

# The real machine (devices.js) round real women (person.js), every trade, true and false, tall and small, slim and broad, in
# her moods: how deep a sleeve goes into her, how near the two sleeves come, where the tendons end, what stops without power.
FIT = r"""
let rnd = DATA.seed >>> 0;                                  // (her fidgets and blinks: the same for the same seed)
Math.random = () => { rnd = (rnd + 0x6d2b79f5) >>> 0; let t = Math.imul(rnd ^ (rnd >>> 15), 1 | rnd); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
class Canvas { constructor() { this.width = this.height = 1; } getContext() { return this.g || (this.g = new Proxy(new Ctx2D(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import(DATA.three), P = await import('./js/person.js');
(await import('./js/reg.js')).setReg({ clothes: {} });
const { DeviceVisuals } = await import('./js/hollow/devices.js');
await import('./js/hollow/poses_all.js');
const H = (await import('./js/shapes.js')).WORLD_H, Y = 40, X = 8, ids = new Uint16Array(256 * H), at = (((X & 15) << 4) | (X & 15)) * H + Y;
for (let i = 0; i < 256; i++) ids[i * H + Y - 1] = 1;
ids[at] = 2;
const ST = { sk: 0, rec: 0.6, scr: 0, rest: 0, sp: 1 }, tile = { type: 'hdev', kind: 'mirrorhands', dev: 'h1:mirrorhands:1', v: 1, f: 0, occ: ['w'], pw: 0.9, st: ST, cfg: {} };
const chunk = { cx: 0, cz: 0, ids, meta: new Uint8Array(256 * H), tiles: { [at]: tile } }, inn = (x, z) => x >= 0 && z >= 0 && x < 16 && z < 16;
const world = { chunks: new Map([['0,0', chunk]]), listeners: [], chunk: (x, z) => (x || z ? undefined : chunk), get: (x, y, z) => (inn(x, z) ? ids[((x << 4) | z) * H + y] : -1), getMeta: () => 0,
  getTile: (x, y, z) => (inn(x, z) && chunk.tiles[((x << 4) | z) * H + y]) || null, lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg: { blocks: ['air', 'hollow_deck', 'hdev_mirrorhands'].map((name, id) => ({ id, name, solid: id === 1, shape: 'carpet' })) }, entities: { map: new Map() },
  admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on: () => () => {} };
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500), W = new THREE.Vector3(), Q = new THREE.Vector3(), I = new THREE.Matrix4(), M = new THREE.Matrix4();
D.onChunk(chunk);
const dev = D.devAt(X, Y, X), e = { id: 'w', model: null, obj: new THREE.Group(), pos: [0, 0, 0], em: ['fear', 0.8], last: { name: 'Mara', hold: null } };
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();
game.scene.add(e.obj); game.entities.map.set('w', e);
const sit = (h, broad) => { e.obj.clear(); if (e.model && e.model.dispose) e.model.dispose();
  e.model = new P.HumanModel(Object.assign({ sex: 'f', age: 28, h, w: 60, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, outfit: {}, seed: 909 }, broad ? { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5 } } : { fat: 0.2, form: 'slim', face: {} }));
  e.obj.add(e.model.group); };
const step = (mode, sg, sa, fd, n, each) => { for (let i = 0; i < n; i++) {
  const y = D.seatOf(dev, 0, W), raw = { k: 'mirrorhands', m: mode, sg, sa, at: [X, Y, X], s: 0, f: 0, fd }, hold = Object.assign({}, dev.hx ? dev.hx[0] : null, raw, { kick: null, ka: -1 });
  e.obj.position.copy(W); e.obj.rotation.y = Number.isFinite(y) ? y : 0; e.last.hold = raw;
  e.model.holdPlace(hold, 0.05); e.model.update(0.05, { anim: 'idle', pose: 'hold', em: e.em, hold }, { worldPos: e.obj.position, dist: 4 });
  D.update(0.05, cam); if (each) each(i); } };
const cloud = (g, h) => { const p = g.attributes.position, had = new Set(), L = []; for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map((v) => Math.round(v / h)).join(); if (!had.has(k)) { had.add(k); L.push([p.getX(i), p.getY(i), p.getZ(i)]); } } return L; };
const out = { deep: 0, near: 9, tie: 0, off: {}, rows: 0 };
let bone = null, glass = null;
for (const h of [1.5, 1.67, 1.8, 1.92]) for (const broad of [false, true]) { sit(h, broad);
  for (let sk = 0; sk < 6; sk++) for (const [mode, sg, sa, fd] of [['work', 0, 0.15, 1], ['defiant', 0.1, 0.1, 0.2], ['struggle', 1, 0, 1], ['despair', 0, 1, 0.6], ['slump', 0, 0.6, 1]]) {
    dev.st = Object.assign({}, ST, { sk });
    step(mode, sg, sa, fd, 46, (n) => { if (n < 22 || n % 6) return;
      const v = dev.vis, m = e.model, B = m.B, s = m.s, w = [h, broad ? 'broad' : 'slim', mode, 'trade ' + sk, fd], x = [-9, 9];
      if (!bone) { bone = cloud(v.cuff.geometry, 0.02); glass = cloud(v.glass[0].geometry, 0.02); }
      game.scene.updateMatrixWorld(true);
      const boxes = [['chest', 'chest', B.chestH / 2, B.chestW, B.chestH, B.chestD], ['head', 'head', 4, 8, 8, 8], ['thigh', 'hipL', -B.thighLen / 2, B.legW, B.thighLen, B.legD], ['thigh', 'hipR', -B.thighLen / 2, B.legW, B.thighLen, B.legD]]
        .map((b) => [b, new THREE.Matrix4().copy(m.j[b[1]].matrixWorld).invert()]);
      for (let i = 0; i < 2; i++) { M.copy(v.glass[i].matrix); out.rows++;
        for (const L of [bone, glass]) for (const p of L) { Q.set(...p).applyMatrix4(M);
          if (p[2] < -0.05) { if (i === 0) x[0] = Math.max(x[0], Q.x); else x[1] = Math.min(x[1], Q.x); }
          D._toWorld(dev, Q);
          for (const [b, inv] of boxes) { W.copy(Q).applyMatrix4(inv); const d = Math.min(b[3] / 2 - Math.abs(W.x), b[4] / 2 - Math.abs(W.y - b[2]), b[5] / 2 - Math.abs(W.z)) * s; if (d > out.deep) { out.deep = d; out.where = [b[0], ...w]; } } } }
      if (x[1] - x[0] < out.near) { out.near = x[1] - x[0]; out.nearAt = w; }
      // the tendons' lower ends (the first ring of cords 2..5) against the nearest bone of their sleeve
      const g = v.cord.geometry.attributes.position, per = g.count / 9;
      for (let c = 2; c < 6; c++) { let ring = 0; const ctr = new THREE.Vector3(); for (let k = 0; k < 4; k++) { ctr.x += g.getX(c * per + k) / 4; ctr.y += g.getY(c * per + k) / 4; ctr.z += g.getZ(c * per + k) / 4; ring++; }
        v.cord.mesh.updateWorldMatrix(true, false); ctr.applyMatrix4(v.cord.mesh.matrixWorld); D._toLocal(dev, ctr, ctr); M.copy(v.glass[(c - 2) >> 1].matrix); let best = 9;
        for (const p of bone) best = Math.min(best, Q.set(...p).applyMatrix4(M).distanceTo(ctr)); if (best > out.tie) { out.tie = best; out.tieAt = w; } } }); } }
// without power, switched off, faulted: whoever sits there, and with nothing said of her (no wk)
sit(1.67, false);
for (const [name, st, pw] of [['running', {}, 0.9], ['no power', {}, 0], ['off', { on: false }, 0.9], ['fault', { fault: 1 }, 0.9], ['running again', {}, 0.9]]) {
  dev.st = Object.assign({}, ST, st); dev.pw = pw; step('work', 0, 0.15, 1, 200, () => { dev.pw = pw; }); const v = dev.vis, a = v.s.turn; step('work', 0, 0.15, 1, 20, () => { dev.pw = pw; });
  out.off[name] = [v.busy, dev.hx && dev.hx[0] ? dev.hx[0].sk : null, Math.abs(v.s.turn - a) > 1e-3]; }
// she sits on the cushion, not over it
{ const v = dev.vis; let top = -9, low = 9; game.scene.updateMatrixWorld(true);
  v.grp.traverse((o) => { if (!o.isMesh || o.isInstancedMesh) return; const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) { Q.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); D._toLocal(dev, Q, Q); if (Math.abs(Q.x) < 0.12 && Math.abs(Q.z + 0.04) < 0.12 && Q.y > 0.5 && Q.y < 0.8) top = Math.max(top, Q.y); } });
  for (const h of [1.5, 1.92]) { sit(h, false); step('work', 0, 0.15, 1, 10); game.scene.updateMatrixWorld(true); const m = e.model, B = m.B; for (const j of ['hipL', 'hipR']) for (const z of [-1, 1]) { Q.set(0, -1, z * B.legD / 2).applyMatrix4(m.j[j].matrixWorld); D._toLocal(dev, Q, Q); low = Math.min(low, Q.y); out.high = Math.max(out.high || 0, z > 0 ? Math.min(Q.y, 9) : 0); } }
  out.top = top; out.low = low; }
out.errors = [...D._errs.keys()];
console.log(JSON.stringify(out));
"""


def _lib(bed, skill="crafting"):
    return float((bed.eco["study"].get("hands") or {}).get(skill) or 0.0)


def _weaver(ctx, others=(), out=False, **kw):
    """A bed with a weaver in it whose one hand trade is the loom's, nothing known of it yet."""
    bed = ctx.bed(others=others, mind=False, **kw)
    bed.eco["study"]["hands"] = {}
    her = bed.woman("rested")
    for rec in (her.rec, her.sm):
        if rec is not None:
            rec["skills"] = {"crafting": 0.8}
    if her.n is not None:
        her.n.skills.clear()
        her.n.skills["crafting"] = 0.8
        her.n.d["profession"] = "weaver"
    her.sm["prof"] = "weaver"
    bed.put(her, out=out)
    return bed, her


def _hour(bed, gh=1.0):
    bed.run(gh * 50.0, scale=5.0)


def checks(ctx):
    GH = ctx.GH
    # ---- her hands into the library, and what it costs her
    bed, her = _weaver(ctx)
    s0 = her.med.get("strain") or 0.0
    _hour(bed)
    ctx.near("a true game hour gives the library of her trade", _lib(bed), 0.25, rel=0.03)
    ctx.near("and costs her strain", (her.med.get("strain") or 0.0) - s0, 0.03, rel=0.05)
    ctx.near("and winds the reel, half a spool an hour", bed.dev["st"]["rec"], 0.5, rel=0.03)
    ctx.near("what was made is in the hive's statistics", bed.made("hands"), 0.25, rel=0.05)
    ctx.check(bed.dev["st"]["sk"] == 0, "a weaver's hands weave (st.sk 0)")
    ctx.check(bed.snap(her).get("wk") == 1, "her hold says the machine is following her (wk 1)")

    # ---- resting: the sleeves let her be for one hour, her end does not move, then they come forward by themselves
    end, lib, st = her.ah.get("end_t"), _lib(bed), her.med["strain"]
    says = [bed.k.body_text(her.n, bed.now)]
    r = bed.act("rest")
    ctx.check(r.ok and bed.dev["st"]["rest"] == 1 and bed.snap(her).get("wk") == 0, "Rest her hands: the sleeves draw back and she stops")
    _hour(bed, 0.9)
    ctx.check(_lib(bed) <= lib + 1e-6 and her.med["strain"] <= st + 1e-6, "while she rests nothing is taken and nothing asked (library %.3f, strain %.3f)" % (_lib(bed), her.med["strain"]))
    ctx.check(her.ah.get("end_t") == end, "a rest never lengthens her session")
    says.append(bed.k.body_text(her.n, bed.now))
    _hour(bed, 0.3)
    ctx.check(bed.dev["st"]["rest"] == 0 and _lib(bed) > lib, "after a game hour they come forward by themselves")
    says.append(bed.k.body_text(her.n, bed.now))
    bed.dev["on"] = False
    _hour(bed, 0.1)
    says.append(bed.k.body_text(her.n, bed.now))
    bed.dev["on"] = True
    ctx.check("drawn back" in says[1] and "lie still" in says[3] and "motions of your trade" in says[0] and says[0] == says[2],
              "she knows in her own body whether the sleeves work her, let her be or have gone dark (%s)" % says)

    # ---- a rest and what follows it, in steps of any length, in the world and out of it: one hour let be, 1.4 worked
    # (2.4 game hours are 120 s: whole ticks of her body at 40 clock seconds each)
    for out, sizes in ((False, (1.0, 5.0, 40.0)), (True, (100, 7, 3, 1))):
        for z in sizes:
            bed, her = _weaver(ctx, out=out)
            r = bed.act("rest")
            med = lambda: float(((her.med if not out else her.sm.get("med")) or {}).get("strain") or 0.0)
            s0, l0 = med(), _lib(bed)
            if out:
                bed.far(2.4 * GH, steps=z)
            else:
                bed.run(2.4 * GH, scale=z)
            ctx.check(r.ok and abs(med() - s0 - 0.042) < 0.0015 and abs(_lib(bed) - l0 - 0.35 * (0.96 if out else 1.0)) < 0.02,
                      "a rest is a rest whatever the step (%s, %s: strain %.4f, library %.3f)" % ("out of the world" if out else "in it", z, med() - s0, _lib(bed) - l0))

    # ---- out of the world a failing woman is spared too
    bed, her = _weaver(ctx, out=True)
    bed.far(0.5 * GH, steps=5)
    her.sm["failing"] = True
    s0, l0 = her.sm["med"]["strain"], _lib(bed)
    bed.far(2 * GH, steps=4)
    ctx.check(her.sm["med"]["strain"] == s0 and _lib(bed) == l0 and bed.k.vals(bed.H, bed.hive, bed.dev, 0, None, her.sm)["rate"] == 0.0,
              "failing, out of the world, nothing is asked of her and nothing taken")

    # ---- a full reel behind a full cradle waits: for its cradle, not for her
    bed, her = _weaver(ctx)
    bed.tray("hands", 1)
    bed.dev["proc"].update(fresh=False, spool=None)
    _hour(bed, 2.2)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
    ctx.check(v["reel"] == "full" and v["busy"], "a full reel says so while she works on (%s)" % v["reel"])
    whose = bed.dev["proc"]["reel"]["who"]
    bed.act("sleeves", slot=0)
    bed.act("free", slot=0)
    other = bed.put("rested")
    _hour(bed, 0.2)
    ctx.check(bed.dev["proc"]["reel"]["who"] == whose and bed.dev["proc"]["reel"]["n"] == 1.0, "the next woman is not wound over it")
    bed.act("sleeves", slot=0)
    bed.act("free", slot=0)
    ctx.check(not other.held, "she goes too")
    bed.dev["tray"]["hands"] = 0
    bed.run(20.0, scale=5.0)
    ctx.check(bed.tray("hands") == 1 and bed.dev["proc"]["reel"]["n"] == 0.0 and bed.dev["proc"]["spool"]["who"] == bed.k._first(bed.H, whose),
              "the cradle emptied, it is cut, with nobody there, and it is hers who filled it")

    # ---- the words follow the machine
    from sentient.hollow import dev_mirrorhands as MH
    ctx.check((MH.trade_of("crafting", 3), MH.trade_of("crafting", 1), MH.trade_of("crafting", 0), MH.trade_of("medicine", 4)) == ("stitching", "carving", "weaving", "bone setting"),
              "a tailor's trade is stitching, a carpenter's carving")
    ctx.check(set(MH.USERS) == set(MH.SERVES), "the panel names what each trade serves")
    bed = ctx.bed(mind=False)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, None, None)
    ctx.check(v["fid"] is None and v["ache_l_hand"] is None, "an empty machine reads nothing, not 'false'")
    her = bed.woman("rested")
    her.n.d["profession"] = "tailor"
    her.n.skills.clear()
    her.n.skills.update({"crafting": 0.9, "music": 0.5})
    bed.eco["study"]["hands"] = {}
    bed.put(her)
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
    ctx.check(v["trade"] == "stitching" and bed.dev["st"]["sk"] == 3, "her panel says what her hands do (%s)" % v["trade"])

    # ---- warmed sleeves
    bed, her = _weaver(ctx)
    bed.act("warm")
    s0 = her.med.get("strain") or 0.0
    _hour(bed)
    ctx.near("warmed sleeves cost her 0.6 of the strain", (her.med.get("strain") or 0.0) - s0, 0.018, rel=0.06)

    bed = ctx.bed(mind=False)
    bed.act("warm")
    her = bed.put("rested", out=True)
    ctx.check(bed.k.look(bed.dev, 0)["warm"] and bed.k._mine(bed.H, bed.hive, bed.dev, 0, her.nid)["warm"], "warmed while empty, the glass is still warm for whoever is set there")

    # ---- its own stop
    bed, her = _weaver(ctx)
    her.set(strain=0.399)
    _hour(bed, 0.4)
    ctx.check((her.med.get("strain") or 0) <= 0.4 + 1e-6 and (not her.held or bed.snap(her).get("wk") == 0),
              "at strain 0.4 it asks nothing more of her hands (strain %.4f)" % (her.med.get("strain") or 0))

    # ---- a true spool: cut at two hours, cranked in by a Wright, carried off by a Drone; the looms run faster for it
    bed, her = _weaver(ctx, others=("loom", "loom"))
    from sentient.hollow import economy as ECO
    loom = bed.other("loom")
    m0 = ECO.mult(bed.hive, loom)
    _hour(bed, 2.1)
    ctx.check(bed.tray("hands") == 1, "two true hours are one spool in the cradle")
    ctx.check(bed.snap(her).get("sp") == 1, "and the browser sees it there")
    jobs = [getattr(j, "job", j) for j in bed.open_chores()]
    ctx.check("install" in jobs and "collect" not in jobs, "a fresh spool calls a Wright to crank it in, not a Drone to carry it off (%s)" % (jobs,))
    ctx.check(bed.do("install"), "a Wright cranks it into the looms")
    inst = bed.dev["proc"]["inst"]
    looms = [d for d in bed.hive["devices"].values() if d["kind"] == "loom"]
    ctx.check(all(d["id"] in inst for d in looms) and all(v["bad"] < 0.01 for v in inst.values()), "every loom of the hive works to her true hand (%d)" % len(inst))
    jobs = [getattr(j, "job", j) for j in bed.open_chores()]
    ctx.check("collect" in jobs and "install" not in jobs, "only then is the spool carried off (%s)" % (jobs,))
    ctx.check(bed.do("collect") and not bed.tray("hands"), "and the cradle is empty")
    bed.dev["tray"]["hands"] = 1
    got = bed.k.collect(bed.H, bed.hive, bed.dev, "hive")
    ctx.check(isinstance(got, dict) and [x.get("item") or x.get("k") or x.get("i") for x in got["q"]] == ["hand_spool"] and not bed.tray("hands"), "what is taken from the cradle is in the hands that took it, once (%s)" % (got,))
    her.n.d["ahold"]["ease"] = "hr"
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, None)
    ctx.check(v["rate"] == 0.0 and not v["busy"] and bed.k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, None)["hand"] == 0.0,
              "while the floor spares her the panel shows no load on her and forecasts none")
    her.n.d["ahold"].pop("ease")
    m1 = ECO.mult(bed.hive, loom)
    ctx.near("a loom's multiplier has grown by 0.3 of the library", m1 / m0, 1.0 + 0.3 * _lib(bed), rel=0.02)

    # ---- the false hand: the same spool wound falsely, and what it does to a loom
    bed, her = _weaver(ctx, others=("loom",))
    her.pin(spoil=1.0)
    bed.run(5.0)                                                 # (her will is read at her first tick, a second in)
    bed.dev["proc"]["reel"].update(n=0.0, h=0.0, bad=0.0)
    lib = _lib(bed)
    _hour(bed)
    ctx.near("wholly spoiled work gives a fifth", _lib(bed) - lib, 0.05, rel=0.05)
    ctx.near("the reel knows how false it is", bed.dev["proc"]["reel"]["bad"] / bed.dev["proc"]["reel"]["h"], 0.8, rel=0.03)
    loom = bed.other("loom")
    now = bed.now
    bed.dev["proc"]["inst"] = {loom["id"]: {"who": "Ada", "skill": "crafting", "bad": 0.8, "t": now, "haz": 0.0, "n": 0}}
    n, tot = 0, 400.0
    import types
    real, run = ECO.running, []
    lab = types.SimpleNamespace(devices=types.SimpleNamespace(log=lambda *a, **k: run.append(a[1])))
    try:
        ECO.running = lambda d: True
        for i in range(400):                                    # (400 looms' worth of ten game hours on a false pattern)
            loom.pop("flaw", None)
            bed.k._looms(lab, bed.hive, bed.dev, now + i * 10 * GH, now + (i + 1) * 10 * GH)
            n += 1 if loom.pop("flaw", None) else 0
        # (and as it goes in the hive: a bad spool cranked in, the fault, the mending, the next bad spool)
        spells, t = [], now + 1e6
        for i in range(300):
            bed.tray("hands", 1)
            bed.dev["proc"].update(fresh=True, spool={"skill": "crafting", "sk": 0, "who": "Ada", "bad": 0.8})
            bed.k.install(bed.H, bed.hive, bed.dev, "hive", t)
            h = 0
            while not loom.get("flaw") and h < 4000:
                bed.k._looms(lab, bed.hive, bed.dev, t + h * 5 * GH, t + (h + 1) * 5 * GH)
                h += 1
            spells.append(h * 5)
            loom.pop("flaw", None)
            t += h * 5 * GH + 1.0
            loom["rep_t"] = t
            bed.k._looms(lab, bed.hive, bed.dev, t, t + 1.0)
            t += 1.0
        loom.pop("rep_t", None)
        bed.dev["tray"]["hands"] = 0
        bed.dev["proc"].update(fresh=False, spool=None)
        bed.dev["proc"]["inst"] = {loom["id"]: {"who": "Ada", "skill": "crafting", "bad": 0.8, "t": now, "haz": 0.0, "n": 0}}
    finally:
        ECO.running = real
    want = tot * (1 - 2.718281828 ** (-0.02 * 0.8 * 10))
    ctx.check(abs(n - want) < 4.0 * want ** 0.5, "a loom on a false pattern faults at 0.02 a game hour x its falsehood (%d in 400 spells of ten hours, about %d expected)" % (n, want))
    ctx.check(len(set(spells[:8])) > 3, "mended, the loom's next bad pattern has a fate of its own (hours to the fault: %s)" % (spells[:8],))
    ctx.near("and the chance is the same after every mending", sum(spells) / len(spells) - 2.5, 1 / (0.02 * 0.8), rel=0.2)
    ctx.check(run and set(run) == {"spoiled"}, "and the hive's log says a spoiled pattern, not whose fault")
    loom["rep_t"] = now + 1e6
    bed.k._looms(lab, bed.hive, bed.dev, now, now + 1.0)
    ctx.check(not bed.dev["proc"]["inst"], "the Wright who mends the loom draws the bad pattern out")

    # ---- the player's sabotage and the player's loot
    bed, her = _weaver(ctx)
    _hour(bed, 1.4)
    lib = _lib(bed)
    r = bed.act("scramble")
    ctx.check(r.ok and bed.dev["st"]["scr"] == 1 and bed.dev["st"]["rec"] == 0.0, "Scramble the spool: the reel runs back and its turns hang loose (%s)" % (r.code or "ok"))
    ctx.check(_lib(bed) < lib, "and the library loses its last hour (%.3f -> %.3f)" % (lib, _lib(bed)))
    _hour(bed, 0.4)
    ctx.check(bed.dev["st"]["scr"] == 0, "new turns cover the scrambled ones")
    bed, her = _weaver(ctx, others=("loom",))
    _hour(bed, 2.05)
    lib = _lib(bed)
    r = bed.act("spool")
    ctx.check(r.ok and not bed.tray("hands") and _lib(bed) < lib, "a stolen spool leaves the cradle bare and the library poorer (%s)" % (r.code or "ok"))
    ctx.check("install" not in [getattr(j, "job", j) for j in bed.open_chores()], "and no loom will ever be given it")

    # ---- the order of her release: the sleeves first
    bed, her = _weaver(ctx)
    ctx.check(not bed.act("free", slot=0).ok and her.held, "she cannot be pulled out through the glass")
    ctx.check(bed.act("sleeves", slot=0).ok and bed.act("free", slot=0).ok and not her.held, "sleeves back, then free")
    ctx.check(bed.dev["st"]["rest"] == 0, "and the empty machine waits for the next")

    # ---- whose trade: what she is best at and the hive has least of; one trade full, the next
    bed = ctx.bed(mind=False)
    bed.eco["study"]["hands"] = {"cooking": 0.999}
    her = bed.woman("rested")
    her.n.skills.clear()
    her.n.skills.update({"cooking": 0.9, "medicine": 0.6})
    bed.put(her)
    ctx.check(bed.dev["st"]["sk"] == 4, "a cook who also sets bones sets bones here, once the hive has all it wants of cooks")
    ctx.check(all(bed.k._motion(s, None) in range(6) for s in ("crafting", "building", "cooking", "medicine", "music", "fishing")), "every hand trade has its motion")

    # ---- the browser's numbers are the server's
    js = ctx.node("import K from './js/hollow/kind_mirrorhands.js'; import { BEAT } from './js/hollow/pose_mirrorhands.js';"
                  "console.log(JSON.stringify({ seat: K.seats[0], beat: BEAT }));")
    if isinstance(js, str):
        js = json.loads(js)
    from sentient.hollow import dev_mirrorhands as M
    pos, a = bed.k.body_at(dict(bed.dev, f=0), 0)[0], bed.dev["a"]
    here = [pos[0] - a[0] - 0.5, pos[1] - a[1], pos[2] - a[2] - 0.5]
    ctx.check(all(abs(x - y) < 0.005 for x, y in zip(here, js["seat"])), "she is drawn where she sits (%s, %s)" % ([round(x, 3) for x in here], js["seat"][:3]))
    ctx.check(here[1] >= 0.625, "on the anchor's block, not in it")
    ctx.check(tuple(js["beat"]) == tuple(M.HZ), "the panel's waves beat as her hands do")

    # ---- the sleeves on every woman, at every trade
    r = ctx.node(FIT, {"three": "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "web", "lib", "three.module.min.js"), "seed": ctx.seed}, timeout=240)
    if r is not None:
        ctx.check(not r["errors"] and r["rows"] > 400, "the machine ran round every woman (%d sleeves looked at) %s" % (r["rows"], r["errors"][:2]))
        ctx.check(r["deep"] <= 0.02, "no sleeve goes into her chest, her face or her thighs (%.1f cm, %s)" % (100 * r["deep"], r.get("where")))
        ctx.check(r["near"] >= 0.12, "the two sleeves run side by side, a hand's breadth apart at least (%.1f cm, %s)" % (100 * r["near"], r.get("nearAt")))
        ctx.check(r["tie"] <= 0.025, "every tendon is tied to its sleeve (%.1f cm off, %s)" % (100 * r["tie"], r.get("tieAt")))
        ctx.check(r["off"] == {"running": [True, 0, True], "no power": [False, -1, False], "off": [False, -1, False], "fault": [False, -1, False], "running again": [True, 0, True]},
                  "without power, off or faulted it lets go of her hands and its reel stands (%s)" % r["off"])
        ctx.check(0.005 <= r["top"] - r["low"] <= 0.06, "she sits on the cushion, not over it (its top %.3f, she %.3f)" % (r["top"], r["low"]))
    return ctx.results


def world(ctx, w):
    """In the real hive: somebody works there, and what she does is wound on."""
    st = w.dev.get("st") or {}
    ctx.check(set(st) >= {"sk", "rec", "scr", "rest"}, "the tile carries whose trade, the reel, the scramble and the rest")
    ctx.check(0.0 <= float(st.get("rec") or 0.0) <= 1.0, "the reel is between bare and full (%s)" % st.get("rec"))
