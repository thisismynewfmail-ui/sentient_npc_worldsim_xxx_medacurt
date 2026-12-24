"""What is the Shelf Ward's alone (docs/factory-design/design/plan.md, WP-D3.3; tests/test_hollow_kind.py runs it after its
own checks of every kind): the springs wound by walking, the grilles that hold on them in the dark, the women who lie still
on purpose, the thread that goes from hand to hand, the hanging grilles, the jammed niche."""
import math

from sentient.hollow import alloc
from sentient.hollow.kindspec import SPECS


def _mode(her, m):
    her.n.ahold_rt["cm"] = m


REACH = {
    "dark": lambda bed, her, t: bed.bank(0.0),
    "grille": lambda bed, her, t: bed.k._lift(bed.hive, bed.dev, 9 if her.slot != 9 else 8, bed.now) if int(t) % 20 == 3 else None,
    "bowl": lambda bed, her, t: (her.set(hunger=0.5), bed.do("bowl")) if int(t) == 5 else None,
    "call": lambda bed, her, t: bed.k._stir(bed.dev["proc"], "call", bed.now) if int(t) == 5 else None,
    "thread": lambda bed, her, t: bed.dev["proc"].update(thread={"at": her.slot, "k": 2, "t": bed.now, "who": None, "dir": 1})
    if int(t) == 5 else None,
    "phrase": lambda bed, her, t: bed.act("speak", her.slot, "help") if int(t) == 5 else None,
    "learn": lambda bed, her, t: her.ah.update(paced=500.0),
    "still": lambda bed, her, t: her.ah.update(wise=1) or her.set(defiance=1.0, anger=0.6, fear=0.1, hope=0.8),
    "whisper": lambda bed, her, t: bed.put("calm") if t < 1 else her.set(fear=0.2, hope=0.8, anger=0.0),
    "comfort": lambda bed, her, t: bed.put("fresh") if t < 1 else her.set(fear=0.0, contentment=0.6),
    "knock": lambda bed, her, t: her.set(anger=1.0, defiance=0.8, fear=0.2),
    "sing": lambda bed, her, t: her.set(fear=0.0, joy=0.6, contentment=0.8),
    "despair": lambda bed, her, t: her.set(sadness=1.0, hope=0.0, anger=0.0, defiance=0.0),
}


ROOM_JS = r"""
// real women (person.js) in her niche, every mode, three heights, four builds and outfits: what of them leaves it, how far her
// hands are from the bars, how far her legs stand out of her skirt.  Metres, her frame: x right, y up from the treadle, z back.
class Ctx2D { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
const SOFT = { get: (t, k) => (k in t ? t[k] : () => {}) };
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), SOFT)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const P = await import('./js/person.js'), PO = await import('./js/hollow/poses.js'), SW = await import('./js/hollow/pose_shelfward.js');
(await import('./js/reg.js')).setReg({ clothes: DATA.clothes });
if (DATA.folk) await import('./js/folk/index.js');                          // (the bodies the game draws; without them those of before)
const woman = (h, x) => Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909, form: 'slim' }, x);
const LOOKS = { slim: {}, broad: { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, hairstyle: { style: 'long_straight' } },
  skirt: { outfit: { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }, hairstyle: { style: 'twin_tails' } },
  dress: { outfit: { outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } }, hairstyle: { style: 'high_ponytail' } } };
const out = { bars: SW.BARS, room: [], grip: [], bare: [], errors: PO.POSE_ERRORS.slice() };
const partOf = (m, o) => { if (m.skirts.some((s) => s.mesh === o)) return 'skirt'; let q = o; while (q && !m.j[q.name]) q = q.parent; const n = q ? q.name : '?';
  return n === 'head' || n === 'neck' ? (o === m.meshes.head ? 'head' : 'hair') : /shoulder/.test(n) ? 'arm' : /elbow|wrist|grip/.test(n) ? 'hand' : /hip[LR]/.test(n) ? 'thigh' : /knee|ankle/.test(n) ? 'foot' : 'torso'; };
// whose each corner of the one skin is: the bone that carries it most (on the head: her head's own block, or the hair round it)
const boneOf = (n) => /^(shoulder)/.test(n) ? 'arm' : /^(elbow|hand|fing|tips|thumb)/.test(n) ? 'hand' : /^hip[LR]/.test(n) ? 'thigh' : /^(knee|ankle|toe)/.test(n) ? 'foot' : /^(hips|spine|chest|neck)$/.test(n) ? 'torso' : 'hair';
const skinParts = (o) => { const P = o.geometry.attributes.position, I = o.geometry.attributes.skinIndex, W = o.geometry.attributes.skinWeight, B = o.skeleton.bones, inv = o.skeleton.boneInverses, out = [];
  for (let k = 0; k < P.count; k++) { let b = 0, w = -1; for (let c = 0; c < I.itemSize; c++) if (W.getComponent(k, c) > w) { w = W.getComponent(k, c); b = I.getComponent(k, c); }
    const n = B[b].name; if (n === 'head') { V.fromBufferAttribute(P, k).applyMatrix4(inv[b]); out.push(Math.abs(V.x) < 4.2 && Math.abs(V.z) < 4.2 && V.y > -0.2 && V.y < 8.2 ? 'head' : 'hair'); } else out.push(boneOf(n)); }
  return out; };
let V = null;
for (const h of DATA.heights) for (const look in LOOKS) for (const [mode, slot] of DATA.modes) {
  const m = new P.HumanModel(woman(h, LOOKS[look])), hold = { k: 'shelfward', m: mode, sg: 0, sa: 0, s: slot, f: 0 }, box = {};
  V = V || m.group.position.clone();
  m.t = 3.7;                                                              // (her clock starts anywhere: here always the same)
  let far = [0, 0];
  for (let i = 0; i < 70; i++) {
    m.update(1 / 12, { anim: 'idle', pose: 'hold', hold }, {}); m.holdPlace(hold, 1 / 12);
    if (i < 40 || i % 3) continue;
    m.group.updateMatrixWorld(true);
    const put = (n, v) => { const b = box[n] || (box[n] = [9, 9, 9, -9, -9, -9]);
      b[0] = Math.min(b[0], v.x); b[1] = Math.min(b[1], v.y); b[2] = Math.min(b[2], v.z); b[3] = Math.max(b[3], v.x); b[4] = Math.max(b[4], v.y); b[5] = Math.max(b[5], v.z); };
    m.group.traverse((o) => {
      if (!o.isMesh || !o.geometry.attributes.position) return;
      for (let q = o; q; q = q.parent) if (q.visible === false) return;
      const a = o.geometry.attributes.position;
      if (o.isSkinnedMesh) { const who = o.userData.who || (o.userData.who = skinParts(o));      // (one skin on its bones: each corner where its bones carry it)
        for (let k = 0; k < a.count; k++) put(who[k], o.getVertexPosition(k, V).applyMatrix4(o.matrixWorld)); return; }
      const n = partOf(m, o);
      for (let k = 0; k < a.count; k++) put(n, V.fromBufferAttribute(a, k).applyMatrix4(o.matrixWorld));
    });
    ['L', 'R'].forEach((sd, j) => { m.j['grip' + sd].getWorldPosition(V); let d = 9; for (const x of SW.BARS.x) d = Math.min(d, Math.hypot(V.x - x, V.z - SW.BARS.z)); far[j] = Math.max(far[j], d); });
  }
  // her legs beside her skirt: the front and the back of its cloth at every height, and what of her thighs and shins is outside
  let bare = 0;
  const legs = [];                                                        // the corners of her thighs and shins, in the world
  if (m.body && m.body.isSkinnedMesh) { const who = skinParts(m.body); for (let k = 0; k < who.length; k++) if (who[k] === 'thigh' || who[k] === 'foot') legs.push(m.body.getVertexPosition(k, V).applyMatrix4(m.body.matrixWorld).clone()); }
  else for (const n of ['hipL', 'hipR', 'kneeL', 'kneeR']) { const o = m.meshes[n], a = o && o.geometry.attributes.position; if (a) for (let k = 0; k < a.count; k++) legs.push(V.fromBufferAttribute(a, k).applyMatrix4(o.matrixWorld).clone()); }
  for (const sk of m.skirts) {
    const Q = sk.mesh.geometry.attributes.position.array, W = sk.N + 1;
    // (the front and the back of the cloth at a height: of the folds' columns there, or of the flat sides of before)
    const all = sk.P ? 2 * (sk.p.strip[0] + sk.p.strip[1]) : 0, front = [], back = [];
    if (sk.P) for (let c = 0; c < W; c++) { const e = (sk.u[c] % 1) * all, [a, b] = sk.p.strip; if (e >= a && e <= a + b) front.push(c); else if (e >= 2 * a + b) back.push(c); }
    const cut = (y, z, far, y0, z0, y1, z1) => { if (!(y <= y0 && y >= y1)) return z; const n = z0 + (z1 - z0) * (y0 - y) / (y0 - y1 || 1); return z !== z || far * n > far * z ? n : z; };
    const at = (y, side, far) => { let z = NaN;
      if (sk.P) for (const c of side) for (let r = 0; r < sk.M; r++) { const i = (r * W + c) * 3, j = i + W * 3; z = cut(y, z, far, sk.P[i + 1], sk.P[i + 2], sk.P[j + 1], sk.P[j + 2]); }
      else for (let s = 0; s < sk.segs; s++) { const o = (s * 8 + (far < 0 ? 2 : 6)) * 12; z = cut(y, z, far, Q[o + 1], Q[o + 2], Q[o + 7], Q[o + 8]); }
      return z; };
    const edge = (y) => [at(y, front, -1), at(y, back, 1)];
    for (const q of legs) { sk.mesh.worldToLocal(V.copy(q)); const [f, b] = edge(V.y); if (f === f) bare = Math.max(bare, (f - V.z) * m.s); if (b === b) bare = Math.max(bare, (V.z - b) * m.s); }
  }
  out.bare.push([h, look, mode, slot, bare]);
  out.room.push([h, look, mode, slot, box]);
  out.grip.push([h, look, mode, slot, far]);
}
console.log(JSON.stringify(out));
"""


MODEL_JS = r"""
// the real module on a device of plain numbers: what its moving parts do with the state (matrices and colours read as drawn)
const THREE = await import(DATA.three), M = await import('./js/hollow/kind_shelfward.js'), SW = await import('./js/hollow/pose_shelfward.js'), K = M.default, out = {};
const G = new THREE.Group(), mat = { mv: () => ({}) }, D = { S: { g: { quad: new THREE.PlaneGeometry(1, 1) }, m: mat }, _nearGroup: () => G, _farGeo() {}, _mesh() {},
  _inst(geo, m, dv, n) { const a = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial(), n); a.dv = dv; a.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3); return a; } };
const make = (st, cfg) => { const dev = { st: Object.assign({}, K.demo.st, st), cfg: cfg || {}, pw: 1, pwK: 1, glowK: 1, ph: 0, yaw: 0, look: { pulseK: 1 }, g: {}, slots: new Array(10).fill(null),
    u: { uLL: {}, uGlowC: new THREE.Color(0.64, 1, 0.76), uGlowI: 0.5 }, bcol: [null, null, null, null] }, v = { grp: G, gdv: { uI: 0 } };
  K.build(D, dev, v); dev.vis = v; return dev; };
const F = { dt: 1 / 30, t: 0, full: true }, run = (dev, s) => { for (let i = 0; i < s * 30; i++) { F.t += F.dt; K.frame(D, dev, dev.vis, F); } };
const bar = (dev, i) => { const a = dev.vis.bars.instanceMatrix.array, o = i * 16; return { sy: Math.hypot(a[o + 4], a[o + 5]), sx: Math.hypot(a[o], a[o + 1]), y: a[o + 13], tilt: Math.atan2(a[o + 1], a[o]) }; };
const hex = (c) => '#' + c.getHexString(THREE.LinearSRGBColorSpace), geo = (n) => { D.S.g[n].computeBoundingBox(); return D.S.g[n].boundingBox; };
{ const d = make({ g: 1 | 4, jam: 4, dq: 0 }); run(d, 4); const box = geo('shwGrille');
  out.shut = bar(d, 1); out.open = bar(d, 0); out.jam = bar(d, 2); out.foot = [out.shut.y + box.min.y * out.shut.sy, out.jam.y + box.min.y * out.jam.sy];
  d.st.g = 0; d.st.jam = 0; run(d, 4); out.down = bar(d, 0); }
out.bars = [M.BAR_X, M.BAR_Z, SW.BARS.x, SW.BARS.z, K.seats[0][2]];
{ const d = make({ sp: 3 }); let hi = -9, lo = 9, x = 0; for (let i = 0; i < 300; i++) { run(d, 0.04); const a = d.vis.beads.instanceMatrix.array, o = 12 * 16; if (i > 90) { hi = Math.max(hi, a[o + 13]); lo = Math.min(lo, a[o + 13]); x = [a[o + 12] + 9, a[o + 14]]; } }
  const size = (d) => Math.hypot(d.vis.beads.instanceMatrix.array[12 * 16], 0); out.drop = { hi, lo, x, on: size(d) }; d.st.sp = 0; run(d, 5); out.drop.off = size(d); out.water = [M.SPOUT, M.BASIN]; }
out.hue = [null, '#ff7a3a', '#e8e0c8'].map((h) => { const d = make({}, h ? { hue: h } : {}); run(d, 1); return [hex(d.vis.lamps.dv.uColor), hex(d.bcol[0]), hex(d.vis.beads.dv.uColor), K.layoutOf(d).beacons[0][4]]; });
{ const d = make({}, { hue: '#ffffff' }); run(d, 1); d.cfg.hue = '#000000'; const c = d.vis.lamps.dv.uColor; let was = c.r, most = 0; for (let i = 0; i < 30; i++) { K.frame(D, d, d.vis, F); most = Math.max(most, was - c.r); was = c.r; } out.ease = [most, hex(c)]; }
{ const d = make({ sp: 3, dq: 0.9, lamp: 0.5 }); run(d, 6); const on = d.vis.lamps.dv.uI, bead = d.vis.beadDv.uI; d.pw = 0; d.pwK = 0.25; run(d, 6); const a = d.vis.bars.instanceMatrix.array.slice(), b = d.vis.beads.instanceMatrix.array.slice(), feed = d.vis.feedDv.uBT;
  run(d, 1); out.dead = [on, d.vis.lamps.dv.uI, a.every((x, i) => x === d.vis.bars.instanceMatrix.array[i]), b.every((x, i) => x === d.vis.beads.instanceMatrix.array[i]), feed === d.vis.feedDv.uBT,
    Math.max(...Array.from(b.slice(12 * 16)).filter((x, i) => i % 16 === 0).map(Math.abs)), d.vis.beadDv.uI / bead]; }
{ const p = K.parts(1).base; let top = -9; for (const k in p) for (const q of [].concat(p[k])) { q.computeBoundingBox(); top = Math.max(top, q.boundingBox.max.y); } out.top = top; }
out.service = Object.keys(K.service);
// where their steps go: heels, rods, spring; an empty niche's blanket and tag (rods 18, heels 10, tags 10, blankets 2 x 10)
{ const who = (m) => new Array(10).fill(0).map(() => (m ? { last: { hold: { m } } } : null)), S = (d, i) => Array.from(d.vis.scutes.instanceMatrix.array.slice(i * 16, i * 16 + 16));
  // (the way the rods of both sides have gone toward the spring in s seconds: the smallest of each step, whichever rod it was)
  const go = (m, st, s = 6) => { const d = make(st); d.slots = who(m); run(d, 4); const way = [0, 0]; for (let i = 0; i < s * 30; i++) { const a = [4, 5].map((k) => S(d, k)[12]); run(d, 1 / 30); [4, 5].forEach((k, j) => { const b = S(d, k)[12]; if (Math.abs(b - a[j]) < 1) way[j] += Math.abs(a[j]) - Math.abs(b); }); } return way; };
  const w = { w: 0.5, bled: 0 };
  out.drive = { walk: go('walk', w), still: go('endure', w), rest: go('doze', w), none: go(null, w), bled: go('walk', { w: 0.5, bled: 1 }), full: go('walk', { w: 1, bled: 0 }) };
  { const d = make(w); run(d, 1); out.sides = [0, 1].map((o) => { let lo = 99, hi = -99; for (let k = o; k < 18; k += 2) { const x = S(d, k)[12]; lo = Math.min(lo, x); hi = Math.max(hi, x); } return [lo, hi]; }); }
  const e = make(w); run(e, 3); const f = make(w); f.occ = ['a:1']; f.slots[1] = { last: { hold: { m: 'walk' } } }; run(f, 3); const size = (d, i) => S(d, i)[0];
  out.room = [0, 1, 2].map((n) => [38, 48].map((o) => size(f, o - 10 + n) > 0 ? 1 : 0)); out.bare = [size(e, 28), size(e, 38), size(e, 48)].map((x) => x > 0 ? 1 : 0);
  let lo = 9, hi = -9; for (let i = 0; i < 90; i++) { run(f, 1 / 30); const y = S(f, 19)[13]; lo = Math.min(lo, y); hi = Math.max(hi, y); } out.heel = [hi - lo, S(f, 18)[13], S(f, 20)[13]]; }
{ const cry = [], node = () => ({ gain: { value: 0, setTargetAtTime() {} }, frequency: {}, connect() {}, start() {}, type: '' }), c = { currentTime: 0, createGain: node, createOscillator: node, createBiquadFilter: node };
  const au = { ctx: c, master: {}, vol: { effects: 1 }, _burst: (f) => cry.push(f), _tone: (f) => cry.push(-f) }, d = make({ dq: 0.1, g: 0 }); run(d, 1);
  const hear = (s) => { cry.length = 0; for (let i = 0; i < s * 30; i++) { c.currentTime += 1 / 30; run(d, 1 / 30); M.sound(D, d, au, 1, F); } return cry.length; };
  out.sound = { calm: hear(5) }; d.st.g = 2; out.sound.up = hear(1); d.st.jam = 2; out.sound.jam = hear(1); d.st.dq = 1; hear(6); cry.length = 0; hear(10); out.sound.taps = cry.filter((x) => x < 0).length / 10; }
console.log(JSON.stringify(out));
"""


def _room(ctx):
    """She fits her niche, her hands close on its bars and her legs stay in her skirt: three heights, four builds and outfits, every way she is there."""
    from sentient.items import clothing
    modes = [["doze", 0], ["endure", 0], ["despair", 0], ["hum", 0], ["watch", 1], ["walk", 0], ["call", 0], ["talk", 0], ["talk", 1], ["struggle", 0]]
    for folk, who in ((True, "as the game draws her"), (False, "by person.js's measures (the crowd's figure)")):
        R = ctx.node(ROOM_JS, {"folk": folk, "clothes": clothing.client_templates(), "heights": [1.5, 1.67, 1.92], "modes": modes})
        if R is None:
            return ctx.check(True, "no Node here: her room in the niche is not measured")
        ctx.check(not R["errors"], "the pose is registered (%s)" % R["errors"])
        # the niche in her frame: a metre wide, its back wall 1.1 m behind its middle, the stone 1.92 m over the treadle, the bars at -0.92 (up to 3.3 cm to either side of it).
        # A broad woman of 1.92 m is 1.03 m across the shoulders: the walls' hide gives 6 cm and a half; a gown's hem lies 2 cm up the back wall and stays clear of
        # the bars, and its cloth, spread as she sits, lies up to 3 cm against the side walls
        out, need = [], {"side": 0.565, "back": 1.12, "top": 1.92, "floor": 0.06, "front": 0.89}
        for h, look, mode, slot, box in R["room"]:
            for part, b in box.items():
                if part == "hair":                                             # (it hangs and gives; the pose does not lay it)
                    continue
                got = {"side": max(-b[0], b[3]), "back": b[5], "top": b[4], "floor": -b[1], "front": -b[2] if part not in ("arm", "hand") else 0}
                out += ["%.2f %s %s: %s %s %.3f" % (h, look, mode, part, k, got[k]) for k in need if got[k] > need[k] + (0.03 if (part, k) == ("skirt", "side") else 0)]
        ctx.check(not out, "%s: nobody of %d stands or lies through her niche's walls, ceiling, floor or bars %s" % (who, len(R["room"]), out[:6]))
        off = [(h, look, mode, slot, [round(x, 3) for x in far]) for h, look, mode, slot, far in R["grip"]
               if mode in ("watch", "struggle") and max(far) > 0.06 or mode in ("call", "talk") and min(far) > 0.06]
        ctx.check(not off, "%s: at the grille a bar lies in her fingers, less than 6 cm before the middle of her hand (its box is 16 to 20 cm thick) - of both, or the one that does not knock or reach out %s" % (who, off[:4]))
        bare = [(h, look, mode, round(d, 3)) for h, look, mode, slot, d in R["bare"] if mode in ("doze", "endure", "despair") and d > 0.1]
        ctx.check(not bare, "%s: lying, her legs stay inside a long skirt and a gown %s" % (who, bare[:4]))


def _model(ctx):
    """What the model shows is what the state says: the grilles, the water, the lamps' hue, the dark, the sounds."""
    import os
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    R = ctx.node(MODEL_JS, {"three": "file://" + os.path.join(root, "web", "lib", "three.module.min.js")})
    if R is None:
        return ctx.check(True, "no Node here: the model's moving parts are not run")
    ctx.check(R["open"]["sy"] == 0 and R["open"]["sx"] == 0 and R["shut"]["sy"] > 0.9 and abs(R["down"]["sy"] - R["shut"]["sy"]) < 0.08,
              "an open grille is gone into the knot over its arch, a shut one hangs whole %s %s" % (R["open"], R["shut"]))
    ctx.check(0.4 < R["jam"]["sy"] / R["shut"]["sy"] < 0.6 and 0.08 < abs(R["jam"]["tilt"]) < 0.2 and 0.7 < R["foot"][1] < 1.2 and R["foot"][0] < 0.12,
              "a stuck one hangs half drawn and askew, its feet at %.2f m; a shut one reaches the lip at %.2f m" % (R["foot"][1], R["foot"][0]))
    x, z, px, pz, seat = R["bars"]
    ctx.check(x == px and abs(z - 0.02 - (pz + seat)) < 1e-6, "the pose's bars are the model's %s" % (R["bars"],))
    w, (sp, ba) = R["drop"], R["water"]
    ctx.check(abs(w["hi"] - sp[1]) < 0.03 and abs(w["lo"] - ba[1]) < 0.09 and abs(w["x"][0] - sp[0]) < 0.01 and abs(sp[0] - ba[0]) < 0.05 and w["on"] > 0.4 and w["off"] == 0,
              "the drops leave the spout and end in the basin, and a dry spout has none %s" % w)
    ctx.check([h[0] for h in R["hue"]] == ["#ffb36b", "#ff7a3a", "#e8e0c8"] and all(h[0] == h[1] == h[3] and h[2] != h[0] for h in R["hue"]),
              "the floor-lamp hue is the lamps' and the beacons' colour, and theirs alone %s" % R["hue"])
    ctx.check(R["ease"][0] <= 0.1001 and R["ease"][1] == "#000000", "a new hue comes in by at most a tenth a frame %s" % R["ease"])
    on, off, bars, beads, feed, drop, dim = R["dead"]
    ctx.check(on > 0.4 and off < 0.01 and bars and beads and feed and drop < 0.01 and 0.4 < dim < 0.6,
              "without power the lamps are out, nothing trembles, drips or feeds and no drop hangs %s" % R["dead"])
    ctx.check(R["top"] <= 1.95, "nothing of it rises above 1.95 m (%.3f)" % R["top"])
    ctx.check(set(R["service"]) == {"water", "bowl", "crank", "service"}, "hands go to the four named points only: putting in, taking out and the round are watched %s" % R["service"])
    d = R["drive"]
    ctx.check(min(d["walk"]) > 0.5 and max(d["still"]) < -0.5 and 0.05 < min(d["rest"]) < 0.5 * min(d["walk"]) and all(abs(x) < 0.001 for k in ("none", "bled", "full") for x in d[k]),
              "the push rods carry their steps in to the spring from both ends, out again when they lie still on purpose, and stand for nobody, a bled pawl or a full spring %s" % d)
    ctx.check(R["sides"][0][1] <= 0 <= R["sides"][1][0] and R["sides"][0][0] < -8 and R["sides"][1][1] > 8, "... the rods of either side along the whole tier %s" % R["sides"])
    ctx.check(R["heel"][0] > 0.015 and R["heel"][1] < R["heel"][2], "a heel dips as she treads, sits lower under a weight than over an empty niche %s" % R["heel"])
    ctx.check(R["bare"] == [0, 1, 1] and R["room"] == [[1, 0], [1, 0], [0, 1]], "an empty niche has a folded blanket and no tag, hers a tag and no blanket on the boards %s %s" % (R["bare"], R["room"]))
    s = R["sound"]
    ctx.check(s["calm"] == 0 and s["up"] >= 6 and s["jam"] >= 3 and 1.0 <= s["taps"] <= 2.0, "a grille rattles as it moves or sticks, and a tier beside itself knocks 1-2 times a second %s" % s)


def _springs(ctx):
    bed = ctx.bed(mind=False)
    bed.dev["st"]["w"] = 0.0
    bed.fill("rested", 10)
    bed.run(ctx.GH)
    ctx.near("ten women on their feet wind the mainspring in a game hour", bed.dev["st"]["w"], 0.04, tol=0.0008)
    bed.dev["st"]["w"] = 0.0
    bed.far(ctx.DAY)
    one = bed.dev["st"]["w"]
    bed.dev["st"]["w"] = 0.0
    bed.far(ctx.DAY, 1200)
    ctx.near("a day of the springs in one step and in 1200", bed.dev["st"]["w"], one, tol=0.001)

    out = ctx.bed(mind=False)
    out.dev["st"]["w"] = 0.0
    out.fill("rested", 10, out=True)
    out.far(ctx.GH)
    ctx.near("out of the world they wind by the row's constant still 0.1", out.dev["st"]["w"], 0.04 * (1 - 2.5 * 0.1), rel=0.02)


def _still(ctx):
    a, b = ctx.beds(2, mind=False)
    got = []
    for bed, still in ((a, 0.0), (b, 1.0)):
        bed.dev["st"]["w"] = 0.5
        for her in bed.fill("rested", 10):
            her.pin(still=still)
        bed.run(ctx.GH)
        got.append(bed.dev["st"]["w"])
    ctx.check(got[0] > 0.5 > got[1], "a tier that lies still on purpose runs its springs down (%.3f walking, %.3f still)" % tuple(got))
    ctx.near("... by the factor the row names", (got[1] - 0.5) / (got[0] - 0.5), 1 - 2.5, rel=0.05)


def _dark(ctx):
    bed = ctx.bed(mind=False)
    women = bed.fill("rested", 4)
    bed.dev["st"]["w"] = 0.1
    bed.bank(0.0)
    bed.run(ctx.GH * 0.8)
    held = sum(1 for o in bed.dev["occ"] if o)
    ctx.check(held == 4, "in the dark a tenth of wind still holds the grilles after 0.8 game hours (%d of 4 in)" % held)
    bed.run(ctx.GH * 0.6)
    left = sum(1 for o in bed.dev["occ"] if o)
    ctx.check(left == 0 and not any(w.held for w in women), "... and by 1.4 every grille has fallen open (%d of 4 in)" % left)
    ctx.check(bed.dev["st"]["g"] == 1023, "the tile shows ten open grilles (%s)" % bed.dev["st"]["g"])

    bled = ctx.bed(mind=False)
    bled.fill("rested", 3)
    ctx.check(bled.act("bl_open").ok and bled.act("bl_pawl").ok, "the housing opens and the pawl comes out by the player's hand")
    bled.run(ctx.GH)
    ctx.check(bled.dev["st"]["w"] == 0.0 and all(bled.dev["occ"][i] for i in range(3)),
              "bled springs do not wind, and with power on nobody is let out by it")
    bled.bank(0.0)
    bled.run(10)
    ctx.check(not any(bled.dev["occ"]), "with the springs bled the first dark moment opens the tier")


def _grilles(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested", slot=3)
    bed.line("sap", 0.1)
    bed.let_out(her, "freed")
    bed.run(ctx.GH)
    ctx.check(bed.dev["st"]["g"] == 8 and bed.dev["proc"]["owe"] == 1, "without sap the grille of niche 4 hangs open and is owed (%s)" % bed.dev["st"]["g"])
    ctx.check("crank" in bed.open_chores() and bed.do("crank"), "a Wright's crank is asked for, and done")
    bed.run(2)
    ctx.check(bed.dev["st"]["g"] == 0 and not bed.dev["proc"]["owe"], "... and the grille is down")

    jam = ctx.bed(mind=False)
    jam.fill("rested", 2)
    ctx.check(jam.act("jam_open").ok, "an empty niche's grille is jammed open")
    i = jam.dev["st"]["jam"].bit_length() - 1
    jam.run(5)
    next_ = jam.put("rested")
    ctx.check(i == 2 and next_.slot == 3 and not jam.dev["occ"][i], "nobody is shut in the jammed niche %d: the next woman goes to niche %d"
              % (i + 1, next_.slot + 1))
    jam.k.retune(jam.H, jam.hive, jam.dev, jam.unit("wright"))
    ctx.check(jam.dev["st"]["jam"] == 0 and jam.put("rested").slot == i, "a Wright's service frees it, and it holds again")


def _thread(ctx):
    bed = ctx.bed(mind=False)
    a, b, c = (bed.put("rested", slot=i) for i in (4, 5, 6))
    bed.run(1)
    for _ in range(300):
        for w in (a, b, c):
            _mode(w, "whisper")
        bed.run(1)
    th = bed.dev["proc"].get("thread") or {}
    ctx.check(th.get("k", 0) >= 3, "the thread goes from hand to hand, a knot each (%s)" % th)
    who = next((w for w in (a, b, c) if w.slot == th.get("at")), None)
    at = th.get("at")
    bed.let_out(who, "freed")
    ctx.check(bed.dev["proc"]["thread"]["at"] == at, "it stays in niche %d when its holder is gone" % (at + 1))
    k0 = bed.dev["proc"]["thread"]["k"]
    new = bed.put("fresh", slot=at)
    bed.run(3)
    ctx.check(bed.dev["proc"]["thread"]["k"] == k0 + 1 and "thread" in new.events, "... and the next woman finds it and ties hers")


def _word(ctx):
    bed = ctx.bed(mind=False)
    row = bed.fill("rested", 10)
    bed.run(1)
    row[0].ah["wise"] = 1
    for _ in range(140):
        for w in row:
            _mode(w, "whisper")
        bed.run(1)
    wise = [bool(w.ah.get("wise")) for w in row]
    ctx.check(all(wise), "what one woman knows of the springs goes down the tier by whispers alone (%d of 10)" % sum(wise))
    alone = ctx.bed(mind=False)
    her = alone.put("rested", slot=0)
    alone.run(1)
    _mode(her, "rest")
    for _ in range(140):
        _mode(her, "rest")
        alone.run(1)
    ctx.check(not her.ah.get("wise"), "a woman who only lies there never learns it")


def _noise(ctx):
    bed = ctx.bed(mind=False)
    women = bed.fill("rested", 6)
    bed.run(1)

    def hour(mode):
        for _ in range(int(ctx.GH * 8)):
            for w in women:
                _mode(w, mode)
            bed.run(1)
        return bed.dev["st"]["dq"]
    loud, song = hour("knock"), hour("sing")
    ctx.check(loud > 0.5 and song < 0.1, "the tier's disquiet follows its voices (knocking %.2f, singing %.2f)" % (loud, song))
    said = [x["key"] for x in bed.D.say.get(bed.dev["id"]) or ()]
    ctx.check("shelfward.knock" in said and "shelfward.sing" in said, "the whisper log heard both (%s)" % said)


def _board(ctx):
    """The panel tells the truth about her, and what is said through the bars reaches her."""
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(2)
    v = bed.panel(her.slot).vals["toll"]
    ctx.check(v["v"] < 0.5 and v["x"]["temp"] > 36.0, "the load the panel shows is her body's, not the air's (%s)" % v)
    ok = bed.act("speak", her.slot, "help")
    hope = her.feel("hope")
    bed.run(3)
    ctx.check(bool(ok) and her.ah.get("phrase_ev") is None and her.feel("hope") > hope,
              "words said to her through the bars are heard (hope %.2f to %.2f)" % (hope, her.feel("hope")))


def _place(ctx):
    """Ten places two metres apart, each behind its grille, on the walls of both sides."""
    bed = ctx.bed(mind=False)
    k, bad = bed.k, []
    for f in range(4):
        dev = {"a": [0, 0, 0], "f": f, "kind": "shelfward"}
        at = [k.body_at(dev, s) for s in range(10)]
        mid = [sum(p[i] for p, _ in at) / 10.0 for i in range(3)]
        for (p, yaw), (q, _) in zip(at, at[1:]):
            if abs(math.dist(p, q) - 2.0) > 1e-6:
                bad.append((f, p, q))
        dx, dz = math.sin(yaw), math.cos(yaw)              # (behind her: she faces -z at yaw 0)
        if abs((mid[0] - 0.5) * dx + (mid[2] - 0.5) * dz - 0.4) > 1e-6 or abs(mid[1] - 0.08) > 1e-6:
            bad.append((f, mid))
    ctx.check(not bad, "her place is 0.4 m behind the middle of her niche's front cell at every facing (%s)" % (bad[:2] or "40 places"))


def _jam(ctx):
    """One niche jammed open does not stop the tier: the others go on winding, and the hive's books say so."""
    from sentient.hollow import economy as ECO
    bed = ctx.bed(mind=False)
    bed.fill("rested", 6)
    bed.run(1)
    ctx.check(bed.act("jam_open", None, None), "a grille is jammed open at an empty niche")
    lst = [{"failing": False}] * 6
    units = ECO.workers(bed.H, bed.hive, bed.dev, SPECS["shelfward"], "mainspring", {bed.dev["id"]: lst})
    ctx.check(units == 6.0, "a jammed niche leaves the other places at work (%s of 6 units)" % units)


def _spouts(ctx):
    """The spouts open when they are needed: dry basins, a hungry and thirsty woman, lit deck or dark."""
    for dark in (False, True):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        bed.dev["st"]["w"] = 1.0
        if dark:
            bed.bank(0.0)
        bed.line("water", 0.0)
        bed.run(3)
        her.set(hunger=0.45, thirst=0.45)
        dry = bed.k.exposure(bed.H, bed.hive, bed.dev, her.slot, her.n, her.sm)
        got = bed.act("spouts")
        ctx.check(bed.dev["st"]["sp"] == 3 and bed.k.exposure(bed.H, bed.hive, bed.dev, her.slot, her.n, her.sm)["thirst"] == 0.0,
                  "the basins stand full the moment the spouts are opened")
        ctx.check(got.ok and her.body.thirst <= 0.3 and her.body.hunger <= 0.3 and dry["thirst"] > 0.0,
                  "%s: the spouts open for a woman at 0.45 hunger and thirst (%s, to %.2f and %.2f)"
                  % ("dark deck" if dark else "dry line", got, her.body.hunger, her.body.thirst))
        bed.run(ctx.GH)
        ctx.check(bed.dev["st"]["sp"] == 3 and her.body.thirst <= 0.31, "... and an hour on the basins still stand full (sp %s)" % bed.dev["st"]["sp"])


def _jam_full(ctx):
    """The hive's whole beat clears old reservations: a woman set down behind a jammed grille is led on all the same."""
    bed = ctx.bed(mind=False, others=("vine", "berth"))
    bed.fill("rested", 2)
    ctx.check(bed.act("jam_open").ok and not bed.k.slot_ok(bed.hive, bed.dev, 2) and bed.k.slot_ok(bed.hive, bed.dev, 3),
              "the kind says which niche shuts nobody in")
    bed.run(10, hive="full", every=5.0)
    ctx.check(bed.H.devices.free_slot(bed.dev) == 3, "... and the hive's doors ask it, beat after beat (%s)" % bed.H.devices.free_slot(bed.dev))
    her = bed.put("rested", slot=2)
    bed.run(30, hive="full", every=5.0)
    ctx.check(her.held and her.slot == 3 and not bed.dev["occ"][2], "put behind the jammed grille she is led on to the next niche (%s)" % her.slot)
    far = ctx.bed(mind=False)
    far.fill("rested", 2)
    far.act("jam_open")
    out = far.put("rested", slot=2, out=True)
    far.run(5)
    ctx.check(out.held and out.slot == 3, "... out of the world too (%s)" % out.slot)
    full = ctx.bed(mind=False)
    women = full.fill("rested", 9)
    ctx.check(full.act("jam_open").ok, "the last empty niche is jammed")
    last = full.put("rested", slot=9)
    full.run(5)
    ctx.check(not last.held and all(w.held for w in women), "with no sound niche left she walks out, and nobody else does")


def _heard(ctx):
    """Every woman hears each grille once, whatever fraction the clock stands at."""
    lost = twice = own = 0
    for t0 in (1234.0, 1234.0004, 50000.0, 87583.68):
        for scale in (1.0, 1.7, 60.0):
            bed = ctx.bed(mind=False)
            her = bed.put("rested", slot=0)
            bed.run(3)
            t = t0
            bed.H.s.clock.t = t
            bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, scale, t)
            for i in range(20):
                bed.k._lift(bed.hive, bed.dev, 7, t)
                for _ in range(20):
                    t += 0.05 * scale
                bed.H.s.clock.t = t
                n = bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, scale, t).count("grille")
                n2 = bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, scale, t).count("grille")
                lost += n == 0
                twice += n + n2 > 1
            bed.k._lift(bed.hive, bed.dev, 0, t)
            own += "grille" in bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, scale, t)
    ctx.check(lost == twice == own == 0, "240 grilles heard once each at twelve clocks (%d lost, %d twice, %d her own)" % (lost, twice, own))


def _entry(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested", slot=4)
    bed.run(4)
    ctx.check(bed.dev["st"]["g"] == 0 and ("free", 4) not in bed.offers(4),
              "whoever brought her drops the grille behind her: down after 4 s (g %s)" % bed.dev["st"]["g"])
    lk = bed.act("prise", her.slot)
    bed.run(ctx.GH)
    ctx.check(lk.ok and bed.dev["st"]["g"] == 0 and her.held, "a grille prised up stands its while and falls again (%s)" % lk)


def _tumblers(ctx):
    """One lock a niche: the right glyphs raise that grille and no other, and new ones stand over it once it is down."""
    from sentient.hollow import panel as P
    bed = ctx.bed(mind=False)
    bed.fill("rested", 3)
    bed.run(5)
    lock = P.kind_of(bed.dev, bed.H, bed.hive)[1].locks["grille"]
    bed.tile()
    was = [list(c) for c in bed.dev["st"]["clue"]["grille"]]
    ctx.check(all(was[i] == list(P.lock_answer(bed.hive, bed.dev, lock, place=i)) for i in range(10)), "the lintels show each niche's own glyphs from the first (%s)" % was[:3])
    bed.panel(1, "held")
    got = bed.act("tumble", 1, P.lock_answer(bed.hive, bed.dev, lock, place=1))
    ctx.check(len(was) == 10 and got.ok and bed.dev["st"]["g"] == 2, "niche 2's own glyphs raise grille 2 alone (%s, g %s)" % (got, bed.dev["st"]["g"]))
    bed.run(ctx.GH)
    now = bed.dev["st"]["clue"]["grille"]
    ctx.check(bed.dev["st"]["g"] == 0 and now[1] != was[1] and now[0] == was[0] and now[2] == was[2] and not P.lock_is_open(bed.H, bed.dev, "grille"),
              "down again, its glyphs are new and its neighbours' are not")


def _hears_dark(ctx):
    """In the dark the ticking teaches the springs to those awake, sooner than their own pacing does."""
    bed = ctx.bed(mind=False)
    awake, asleep = bed.put("rested", slot=0), bed.put("rested", slot=5)
    bed.dev["st"]["w"] = 0.9
    bed.run(1)
    bed.bank(0.0)
    for _ in range(50):
        _mode(awake, "sing")
        _mode(asleep, "rest")
        bed.run(1)
    ctx.check(awake.ah.get("wise") and not asleep.ah.get("wise"), "50 s of ticking in the dark teach the one who listens, not the one who sleeps")


def _warm(ctx):
    bed = ctx.bed(mind=False)
    bed.put("rested")
    bed.dev["st"]["w"] = 1.0
    bed.bank(0.0)
    bed.run(ctx.GH * 8)
    ctx.check(bed.dev["proc"]["temp"] >= 18.0, "eight game hours into the dark the floor still keeps 18 C (%.1f)" % bed.dev["proc"]["temp"])


def _junk(ctx):
    """A damaged save heals at the first beat."""
    bad = []
    for path, v in (("up", {"3": "soon", "x": 1, "44": None, "5": True}), ("up", []), ("thread", {"at": "q", "k": None, "t": None}), ("thread", "x"),
                    ("thread", {"at": 77, "k": 1, "t": 1.0}), ("ev", {"grille": "x"}), ("ev", 4), (None, []), (None, "x")):
        bed = ctx.bed(mind=False)
        her = bed.put("rested", slot=2)
        bed.run(2)
        if path is None:
            bed.dev["proc"] = v
        else:
            bed.dev["proc"][path] = v
        try:
            for _ in range(2):
                bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
                bed.k.tick(bed.H, bed.hive, bed.dev, 2, her.n, her.ah, 1.0, bed.now)
                bed.k.vals(bed.H, bed.hive, bed.dev, 2, her.n, her.sm)
                bed.k.snap(bed.H, bed.dev, 2, her.n, her.ah)
        except Exception as e:
            bad.append((path, v, repr(e)))
    ctx.check(not bad, "nine damaged records of the tier heal (%s)" % (bad[:2] or "all"))


def _together(ctx):
    """Stillness is caught from the next niche: a tier that knows the springs and has the heart for it runs them down with
    nobody pinned to it; a frightened one goes on winding."""
    end = []
    for keep in (dict(anger=0.3, hope=0.9, fear=0.05, sadness=0.0), dict(fear=0.9, hope=0.5, anger=0.0)):
        bed = ctx.bed()
        bed.dev["st"]["w"] = 0.6
        row = bed.fill("rested", 10)
        most = 0
        for w in row:
            w.ah["wise"] = 1
        for _ in range(48):
            for w in row:
                w.set(**keep)
            bed.run(12.5, scale=5.0, step=2.5)
            most = max(most, sum(w.mode == "still" for w in row))
        end.append((bed.dev["st"]["w"], most))
    ctx.check(end[0][0] < 0.6 < end[1][0], "half a game day: the wise and resolute let the springs down %.3f (up to %d still at once), the frightened wind them to %.3f (%d)"
              % (end[0] + end[1]))


def _resting(ctx):
    """The ward must not become the only rest of the gentle machines: a hive without one would rest nobody (alloc.rest_for)."""
    plan = alloc.plan_of()
    alone = [k for k in plan.order if k != "shelfward" and plan.rest_for(k) == ("shelfward",)
             and alloc.exposure(SPECS[k]).get("exertion", 0.0) <= 0.03 + 1e-9]
    ctx.check(not alone, "the older machines' women are not left with a ward as their one rest %s" % alone)


def checks(ctx):
    for part in (_springs, _still, _dark, _grilles, _thread, _word, _noise, _board, _place, _jam, _spouts, _jam_full, _heard, _entry, _tumblers,
                 _hears_dark, _warm, _junk, _together, _resting, _room, _model):
        part(ctx)
    return ctx.results
