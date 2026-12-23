// check_pose.mjs - run by check_pose.py (never alone): one registered pose against the real person.js and standins.js.
const CFG = /*CFG*/{};
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} }
const LENIENT = { get: (t, k) => (k in t ? t[k] : () => {}) };
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), LENIENT)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import('three');
const P = await import('./person.mjs');
const { setReg } = await import('./reg.mjs');
const PO = await import('./hollow/poses.mjs');
const SI = await import('./hollow/standins.mjs');
setReg({ clothes: CFG.clothes });
const K = CFG.key, out = { errors: [] };
const mod = await import('./hollow/pose_' + CFG.file + '.mjs');
const def = PO.poseDef(K);
out.registered = !!def;
out.errors.push(...PO.POSE_ERRORS);
if (def) {
  const woman = (h, x = {}) => Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {},
    outfit: {}, seed: 909, form: 'slim' }, x);
  const LOOKS = { slim: {}, broad: { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, hairstyle: { style: 'long_straight' } },
    skirt: { outfit: { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }, hairstyle: { style: 'twin_tails' } },
    dress: { outfit: { outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } }, hairstyle: { style: 'high_ponytail' } } };
  // every combination of the extras' values asked for (--hx), and each gallery row's own
  let combos = [{}];
  for (const k in CFG.hx) { const n = []; for (const c of combos) for (const v of CFG.hx[k]) n.push(Object.assign({}, c, { [k]: v })); combos = n; }
  for (const g of Array.isArray(def.gallery) ? def.gallery : []) { const c = Object.assign({}, g.hold || {}); for (const k of ['m', 'sg', 'sa', 'ey', 'k']) delete c[k]; if (!combos.some((x) => JSON.stringify(x) === JSON.stringify(c))) combos.push(c); }
  out.combos = combos.length;
  // ---- 0. what a call allocates beyond an empty pose with the same entries (0 is the rule: CLIENT 0.2 #3); first, in a
  // clean process: everything measured later has warmed the same code with other shapes
  { PO.registerPose('zz_empty', Object.assign({}, def, { pose(p, o) { PO.stand(p); PO.arms(p, 0.08); } }));
    const bytes = (k) => { const F = new SI.Figure(); F.reset(SI.parseLook(null, 'x'), 0); F.stepDt = 1 / 60;
      const hold = Object.assign({ k, m: 'watch', sg: 0, sa: 0.2, ey: NaN, at: [0, 60, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 }, combos[combos.length - 1]);
      for (let i = 0; i < 100000; i++) F.poseStep(hold);
      let best = 1e9;
      for (let r = 0; r < 6; r++) { globalThis.gc(); const a = process.memoryUsage().heapUsed; for (let i = 0; i < 20000; i++) F.poseStep(hold); best = Math.min(best, (process.memoryUsage().heapUsed - a) / 20000); }
      return best; };
    out.alloc = [bytes('zz_empty'), bytes(K)]; }
  // ---- 1. the neutral envelope G9 (tests/test_hollow_people.py outside(), its sweep), at three heights and over the extras
  const base = () => ({ chestX: 0.01, spineX: 0, spineZ: 0, chestY: 0, chestZ: 0, shLX: 0.03, shLZ: -0.08, shRX: 0.03, shRZ: 0.08, elL: 0.22, elR: 0.22,
    wrL: 0, wrR: 0, shLY: 0, shRY: 0, hipLX: 0, hipRX: 0, knL: 0, knR: 0, anL: 0, anR: 0, hipLZ: 0, hipRZ: 0, headZ: 0, pelvisY: 0, pelvisZ: 0 });
  const LIM = { 'hipLZ, hipRZ': [-0.08, 0.08], 'hipLZ - hipRZ': [-0.16, 9], 'hipLX, hipRX': [-0.6, 2.4], '|hipLX - hipRX|': [0, 0.9], 'knL, knR': [-2.45, 0.05],
    'shLZ (out < 0)': [-0.7, 0.2], 'shRZ (out > 0)': [-0.2, 0.7], 'shLX, shRX': [-0.6, 2.6], 'spineX + chestX + lean': [-0.75, 9], 'group rx': [-0.05, 0.65], 'group rz': [-9, 9], 'elL, elR (no limit)': [-9, 9],
    'headX (no limit; drawn -0.5..0.6)': [-9, 9], 'headY (no limit; drawn +-1.22)': [-9, 9] };
  const seen = {}; for (const k in LIM) seen[k] = [1e9, -1e9];
  const see = (k, v) => { const s = seen[k]; if (v < s[0]) s[0] = v; if (v > s[1]) s[1] = v; };
  const modes = Object.keys(PO.MODES).concat(['rage', 'zzz', '__proto__']);
  const AGES = [0, 0.05, 0.12, 0.3, 0.8, 1.6, 2.9], TIMES = [0, 0.37, 1.3, 2.9, 7.7, 15.1, 33.3], kicks = [null].concat(PO.KICKS);
  const fin = Number.isFinite, R = { n: 0, bad: [], sag: [] }, g = {};
  for (const h of CFG.heights) {
    const m = new P.HumanModel(woman(h));
    for (const cb of combos) for (const s of [0, 1]) for (const mode of modes) for (const sg of [0, 1]) for (const sa of [0, 1]) for (const t of TIMES) for (const kick of kicks) for (const ka of kick ? AGES : [-1]) {
      m.t = t;
      const hold = Object.assign({}, cb, { k: K, m: mode, sg, sa, s, kick, ka });
      const p = base(), o = PO.holdPose(m, p, null, hold, 1 / 30);
      PO.holdGroupMath(m, hold, g);
      R.n++;
      const lyingOk = PO.holdLying(hold), why = [], bend = (p.spineX || 0) + (p.chestX || 0) + (o.lean || 0);
      if (m.poseBroken) why.push('the pose threw or wrote NaN');
      if (!Object.values(p).every((v) => typeof v !== 'number' || fin(v)) || ![o.hipsY, o.lean, o.lie, o.talk, o.lids, o.spin, g.rx, g.rz, g.pivot, g.ox, g.oy, g.oz].every(fin)) why.push('not finite');
      see('hipLZ, hipRZ', p.hipLZ); see('hipLZ, hipRZ', p.hipRZ); see('hipLZ - hipRZ', p.hipLZ - p.hipRZ); see('hipLX, hipRX', p.hipLX); see('hipLX, hipRX', p.hipRX);
      see('|hipLX - hipRX|', Math.abs(p.hipLX - p.hipRX)); see('knL, knR', p.knL); see('knL, knR', p.knR); see('shLZ (out < 0)', p.shLZ); see('shRZ (out > 0)', p.shRZ);
      see('shLX, shRX', p.shLX); see('shLX, shRX', p.shRX); see('spineX + chestX + lean', bend); see('group rx', g.rx); see('group rz', g.rz); see('elL, elR (no limit)', p.elL); see('elL, elR (no limit)', p.elR);
      see('headX (no limit; drawn -0.5..0.6)', p.headX || 0); see('headY (no limit; drawn +-1.22)', p.headY || 0);
      if (Math.abs(p.hipLZ) > 0.08 || Math.abs(p.hipRZ) > 0.08 || p.hipLZ - p.hipRZ < -0.16) why.push('legs apart');
      if (!(p.hipLX >= -0.6 && p.hipLX <= 2.4 && p.hipRX >= -0.6 && p.hipRX <= 2.4) || Math.abs(p.hipLX - p.hipRX) > 0.9) why.push('hips');
      if (!(p.knL >= -2.45 && p.knL <= 0.05 && p.knR >= -2.45 && p.knR <= 0.05)) why.push('knees');
      if (!(p.shLZ >= -0.7 && p.shLZ <= 0.2 && p.shRZ >= -0.2 && p.shRZ <= 0.7)) why.push('arms wide');
      if (!(p.shLX >= -0.6 && p.shLX <= 2.6 && p.shRX >= -0.6 && p.shRX <= 2.6)) why.push('arms');
      if (bend < -0.75) why.push('bent over');
      if (o.lie && !lyingOk) why.push('lying, not declared');
      if (o.lie && (p.hipLX > 1.7 || p.hipRX > 1.7)) why.push('lying, legs raised');
      if (!(g.rx >= -0.05 && g.rx <= 0.65)) why.push('turned back');
      if (Math.abs(g.rz) > (def.curl || lyingOk ? 1.6 : 0.05)) why.push('on her side');
      if (why.length && R.bad.length < 8) R.bad.push([h, mode, 'sg ' + sg, 'sa ' + sa, 't ' + t, kick ? kick + ' ' + ka : '', JSON.stringify(cb), why.join(' + ')].join(' | '));
      if (kick === 'jolt') {
        // the arc is a flinch, never a sag (audit E3): no knee, hip or head lower than the same moment without it
        const q = base(), o2 = PO.holdPose(m, q, null, Object.assign({}, hold, { kick: null, ka: -1 }), 1 / 30), hq = o2.hipsY;
        const a = Math.max(q.knL - p.knL, q.knR - p.knR), b = (p.headX || 0) - (q.headX || 0), o3 = PO.holdPose(m, base(), null, hold, 1 / 30);
        if ((a > 0.01 || b > 0.01 || hq - o3.hipsY > 0.01) && R.sag.length < 4) R.sag.push([h, mode, 't ' + t, 'age ' + ka, a.toFixed(3), b.toFixed(3)].join(' | '));
      }
    }
  }
  out.g9 = R; out.seen = Object.keys(LIM).map((k) => [k, LIM[k], seen[k].map((v) => +v.toFixed(3))]);
  // ---- 2. the pose's own checks, with the suite's toolkit (T.pose)
  const T = { pose: (hold, secs = 2) => { const mm = new P.HumanModel(woman(1.67)); for (let i = 0; i < secs * 30; i++) { mm.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, {}); mm.holdPlace(hold, 1 / 30); }
    return { gx: mm.group.rotation.x, gz: mm.group.rotation.z, lie: mm.cur.lie || 0 }; } };
  try { out.checks = typeof def.checks === 'function' ? def.checks(T) : null; } catch (e) { out.checks = [[false, 'checks(T) threw: ' + (e && e.message)]]; }
  // ---- 3. the crowd's figure beside the live woman, the same hold: 12 joints within 2 cm (CLIENT 11.3)
  const J12 = ['head', 'chest', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'wristL', 'wristR', 'kneeL', 'kneeR', 'ankleL', 'ankleR'], v = new THREE.Vector3(), w = new THREE.Vector3();
  out.agree = { worst: 0, at: '', n: 0 };
  for (const mode of CFG.modes) for (const h of [1.52, 1.67, 1.86]) for (const cb of combos) {
    const app = woman(h, { seed: 4242 }), hold = Object.assign({ k: K, m: mode, sg: 0, sa: 0, ey: NaN, at: [0, 60, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 }, cb);
    const m = new P.HumanModel(app), obj = new THREE.Group(); obj.add(m.group); obj.position.set(3.5, 60, -2.5); obj.rotation.y = 0.7;
    const F = new SI.Figure(); F.reset(SI.lookOfApp(app, null), 0); obj.updateMatrixWorld(true); F.world.copy(obj.matrixWorld);
    m.t = 0; F.M.t = 0;
    for (let i = 0; i < 120; i++) {
      m.holdPlace(hold, 1 / 40); m.update(1 / 40, { anim: 'idle', pose: 'hold', hold }, {}); F.pose(hold, 1 / 40);
      if (i < 90) continue;
      obj.updateMatrixWorld(true); out.agree.n++;
      for (const j of J12) { m.j[j].getWorldPosition(v); F.point(j, 0, 0, 0, w); const d = v.distanceTo(w); if (d > out.agree.worst) { out.agree.worst = d; out.agree.at = [mode, h, j, JSON.stringify(cb)].join(' '); } }
    }
  }
  // ---- 4. the room she takes, in her own frame (metres: x right, y up from the pose's origin, z back; she faces -z), over
  // four builds and outfits, calm and fighting: draw every part of the machine outside it, or carry it with her
  const part = (m, o) => { if (m.skirts.some((s) => s.mesh === o)) return 'skirt'; let q = o; while (q && !m.j[q.name]) q = q.parent; const n = q ? q.name : '?';
    return n === 'head' || n === 'neck' ? 'head+hair' : /shoulder/.test(n) ? 'upper arms' : /elbow|wrist|grip/.test(n) ? 'forearms+hands' : /hip[LR]/.test(n) ? 'thighs' : /knee|ankle/.test(n) ? 'shins+feet' : 'torso'; };
  const CALM = [['endure', 0, 0.15], ['watch', 0, 0], ['doze', 0, 0.5], ['talk', 0, 0], ['despair', 0, 1]], FIGHT = [['struggle', 1, 0], ['panic', 1, 0], ['terror', 1, 0], ['claustro', 1, 0]];
  out.room = []; out.grips = [];
  for (const h of CFG.heights) for (const [what, list] of [['calm', CALM], ['fight', FIGHT]]) {
    const box = {};
    for (const look in LOOKS) for (const cb of combos) for (const [mode, sg, sa] of list) {
      const m = new P.HumanModel(woman(h, LOOKS[look])), hold = Object.assign({ k: K, m: mode, sg, sa, s: 0, f: 0 }, cb);
      m.t = 0;
      for (let i = 0; i < 78; i++) {
        m.update(1 / 15, { anim: 'idle', pose: 'hold', hold }, {}); m.holdPlace(hold, 1 / 15);
        if (i < 30 || i % 4) continue;
        m.group.updateMatrixWorld(true);
        m.group.traverse((o) => { if (!o.isMesh || !o.geometry.attributes.position) return; for (let q = o; q; q = q.parent) if (q.visible === false) return;
          const n = part(m, o), b = box[n] || (box[n] = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]), pa = o.geometry.attributes.position;
          for (let k = 0; k < pa.count; k++) { v.fromBufferAttribute(pa, k).applyMatrix4(o.matrixWorld); b[0] = Math.min(b[0], v.x); b[1] = Math.min(b[1], v.y); b[2] = Math.min(b[2], v.z); b[3] = Math.max(b[3], v.x); b[4] = Math.max(b[4], v.y); b[5] = Math.max(b[5], v.z); } });
      }
      if (look === 'slim' && what === 'calm' && mode === 'endure') { const L = m.j.gripL.getWorldPosition(new THREE.Vector3()), Q = m.j.gripR.getWorldPosition(new THREE.Vector3()), H = m.j.head.localToWorld(new THREE.Vector3(0, 4, -4));
        out.grips.push([h, JSON.stringify(cb), [L.x, L.y, L.z], [Q.x, Q.y, Q.z], [H.x, H.y, H.z]]); }
      m.dispose();
    }
    out.room.push([h, what, box]);
  }
}
out.errors = [...new Set(out.errors.concat(PO.POSE_ERRORS))];
console.log(JSON.stringify(out));
