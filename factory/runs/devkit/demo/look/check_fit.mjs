// check_fit.mjs - run by check_fit.py (never alone): one kind's real device (devices.js) round real women (person.js) in its
// first seat: is any solid surface of the machine inside her body or through her skirt, and what do her hands, soles and back
// rest on? Static and moving parts, attachments apart; metres, in the device's frame (x to her right, y up, z to her back).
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
(await import('./reg.mjs')).setReg({ clothes: CFG.clothes });
const { DeviceVisuals, kindDef, kindMeta } = await import('./hollow/devices.mjs');
await import('./hollow/poses_all.mjs');
const PO = await import('./hollow/poses.mjs');
const KEY = CFG.key, K = kindDef(KEY), M = kindMeta(KEY), out = { errors: PO.POSE_ERRORS.slice() };
if (!K) { console.log(JSON.stringify({ err: 'no kind ' + KEY + ' in devices.js: is it in its aggregator (kinds_*.js)?' })); process.exit(0); }

// ---- a small world with the device in it
const H = 128, Y = 40, X0 = 8, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y, chunks = new Map();
const chunkOf = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} }); return chunks.get(k); };
const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
const reg = { blocks: ['air', 'hollow_deck', 'hdev_' + KEY].map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: 'carpet' })) };
const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz), get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1),
  getMeta: () => 0, getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} },
  audio: null, on() { return () => {}; } };
for (let dx = -7; dx <= 7; dx++) for (let dz = -7; dz <= 7; dz++) chunkOf(X0 + dx, X0 + dz).ids[idx(X0 + dx, Y - 1, X0 + dz)] = 1;
const slot = CFG.slot | 0, demo = M.demo || {}, occ = M.seats.map((_, s) => (s === slot ? 'w' : null)), pose = Array.isArray(M.pose) ? M.pose[slot] : M.pose || KEY;
const tile = { type: 'hdev', kind: KEY, dev: 'h1:' + KEY + ':1', v: 1, f: 0, occ, pw: 0.9, st: demo.st || {}, cfg: {}, g: demo.g };
{ const c = chunkOf(X0, X0), i = idx(X0, Y, X0); c.ids[i] = 2; c.tiles[String(i)] = tile; }
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
for (const c of chunks.values()) D.onChunk(c);
const dev = D.devAt(X0, Y, X0);
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();

// ---- the machine's surface as points about 8 mm apart, in the frame of each mesh; the ones that move are carried every moment
const SOFT = new Set(['glow', 'glowSoft', 'corona', 'haze', 'glyph', 'fluid']), nameOf = (o) => { const u = o.material.userData || {}; return (u.variantOf || Object.keys(D.S.m).find((k) => D.S.m[k] === o.material) || o.material.type); };
const cache = new Map();
function points(geo, h) {                             // [x, y, z, aK, ...]: every triangle, a point each h metres
  const live = geo.attributes.position.usage === THREE.DynamicDrawUsage;      // (a flex tube: its points move, never kept)
  if (!live && cache.has(geo.uuid)) return cache.get(geo.uuid);
  const pa = geo.attributes.position, ix = geo.index, aK = geo.attributes.aK, n = Math.min(ix ? ix.count : pa.count, Number.isFinite(geo.drawRange.count) ? geo.drawRange.count : 1e9), L = [], had = new Set();
  const A = [0, 0, 0], B = [0, 0, 0], C = [0, 0, 0], rd = (i, o) => { o[0] = pa.getX(i); o[1] = pa.getY(i); o[2] = pa.getZ(i); }, d = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
  for (let t = 0; t + 2 < n; t += 3) {
    const i0 = ix ? ix.getX(t) : t, k = aK ? aK.getX(i0) : 0;
    rd(i0, A); rd(ix ? ix.getX(t + 1) : t + 1, B); rd(ix ? ix.getX(t + 2) : t + 2, C);
    const N = Math.max(1, Math.min(90, Math.ceil(Math.max(d(A, B), d(A, C), d(B, C)) / h)));
    for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) {
      const x = A[0] + (B[0] - A[0]) * i / N + (C[0] - A[0]) * j / N, y = A[1] + (B[1] - A[1]) * i / N + (C[1] - A[1]) * j / N, z = A[2] + (B[2] - A[2]) * i / N + (C[2] - A[2]) * j / N;
      const key = (((k * 4096 + Math.floor(x / h) + 2048) * 4096) + Math.floor(y / h) + 2048) * 4096 + Math.floor(z / h) + 2048;
      if (!had.has(key)) { had.add(key); L.push(x, y, z, k); }                         // (one point a cube of h: a dense mesh weighs no more than a coarse one)
    }
  }
  const P4 = Float32Array.from(L);
  if (!live) cache.set(geo.uuid, P4);
  return P4;
}
const V = new THREE.Vector3(), M4 = new THREE.Matrix4(), I4 = new THREE.Matrix4(), CELL = 0.05, seatW = new THREE.Vector3();
const yaw0 = D.seatOf(dev, slot, seatW), seat0 = D._toLocal(dev, seatW, new THREE.Vector3());
const inRoom = (x, y, z) => Math.abs(x - seat0.x) < 0.95 && Math.abs(z - seat0.z) < (CFG.lying ? 1.5 : 1.05) && y < 2.3;
const cid = (x, y, z) => ((Math.floor(x / CELL) + 512) * 1024 + (Math.floor(y / CELL) + 512)) * 1024 + Math.floor(z / CELL) + 512;
function grid() { return { cells: new Map(), xyz: [], who: [] }; }
function put(G, x, y, z, who) { const c = cid(x, y, z), i = G.who.length; G.xyz.push(x, y, z); G.who.push(who); const a = G.cells.get(c); if (a) a.push(i); else G.cells.set(c, [i]); }
const skipped = new Set(), names = [];
function lay(G, root, wantStatic, tag) {
  const statics = new Set((dev.vis.statics || []).filter((s) => s.mesh.parent === dev.vis.grp).map((s) => s.mesh));
  root.traverse((o) => {
    if (!o.isMesh || !o.geometry.attributes.position) return;
    for (let q = o; q && q !== game.scene; q = q.parent) if (q.visible === false) return;
    if (statics.has(o) !== wantStatic) return;
    const nm = nameOf(o);
    if (SOFT.has(nm)) return;
    const st = (dev.vis.statics || []).find((s) => s.mesh === o), label = tag + (st ? (st.part === 'base' ? '' : st.part + '.') + st.mat : nm + (o.isInstancedMesh ? ' (instanced)' : ' (moving)'));
    let who = names.indexOf(label); if (who < 0) { who = names.length; names.push(label); }
    const P4 = points(o.geometry, wantStatic ? 0.008 : 0.012), bones = o.userData.dv && o.userData.dv.uBones, n = o.isInstancedMesh ? o.count : 1;
    o.updateWorldMatrix(true, false);
    for (let k = 0; k < n; k++) {
      M4.copy(o.matrixWorld); if (o.isInstancedMesh) { o.getMatrixAt(k, I4); M4.multiply(I4); }
      for (let i = 0; i < P4.length; i += 4) {
        V.set(P4[i], P4[i + 1], P4[i + 2]); if (bones) V.applyMatrix4(bones[Math.max(0, Math.min(23, Math.floor(P4[i + 3] + 0.5)))]);
        V.applyMatrix4(M4); D._toLocal(dev, V, V);
        if (inRoom(V.x, V.y, V.z)) put(G, V.x, V.y, V.z, who);
      }
    }
  });
}

// ---- her body as boxes (every box person.js built, base layer; clothes sit 1.3 cm outside it) and her skirts as walls
const partOf = (m, o) => { let q = o; while (q && !m.j[q.name]) q = q.parent; const n = q ? q.name : '?';
  return n === 'head' || n === 'neck' ? (o === m.meshes.head ? 'head' : 'hair') : /shoulder/.test(n) ? 'upper arm' : /elbow|wrist|grip/.test(n) ? 'forearm+hand' : /hip[LR]/.test(n) ? 'thigh' : /knee|ankle/.test(n) ? 'shin+foot' : 'torso'; };
const inv = new THREE.Matrix4(), W = new THREE.Vector3(), R3 = new THREE.Matrix4(), EU = new THREE.Euler();
function boxesOf(m) {                                 // [{o, part, side, c, s, rot, inv}]
  const L = [];
  m.group.traverse((o) => { if (!o.isMesh || !o.geometry.userData.boxes) return; for (let q = o; q; q = q.parent) if (q.visible === false) return;
    const part = partOf(m, o);
    o.geometry.userData.boxes.forEach((b, i) => { const mn = Math.min(...b.s); if (mn < 0.35) return;      // (a flat layer)
      const hair = part === 'head' && i > 1; L.push({ o, part: hair ? 'hair' : part, side: /L$/.test((o.parent && o.parent.name) || '') ? 'L' : /R$/.test((o.parent && o.parent.name) || '') ? 'R' : '', b,
        rot: b.rot ? new THREE.Matrix4().makeRotationFromEuler(EU.set(b.rot[0], b.rot[1], b.rot[2])).setPosition(b.c[0], b.c[1], b.c[2]).invert() : null }); }); });
  return L;
}
const corner = new THREE.Vector3(), lo = [0, 0, 0], hi = [0, 0, 0];
function near(G, m, bx, reach, fn) {                  // every point within `reach` m of the box: fn(i, how deep inside (> 0) or how far outside (< 0), m)
  const { o, b } = bx, s = m.s, r = reach / s;
  lo[0] = lo[1] = lo[2] = 1e9; hi[0] = hi[1] = hi[2] = -1e9;
  for (let k = 0; k < 8; k++) {
    corner.set((k & 1 ? 1 : -1) * (b.s[0] / 2 + r), (k & 2 ? 1 : -1) * (b.s[1] / 2 + r), (k & 4 ? 1 : -1) * (b.s[2] / 2 + r));
    if (bx.rot) corner.applyMatrix4(R3.copy(bx.rot).invert()); else { corner.x += b.c[0]; corner.y += b.c[1]; corner.z += b.c[2]; }
    corner.applyMatrix4(o.matrixWorld); D._toLocal(dev, corner, corner);
    lo[0] = Math.min(lo[0], corner.x); lo[1] = Math.min(lo[1], corner.y); lo[2] = Math.min(lo[2], corner.z); hi[0] = Math.max(hi[0], corner.x); hi[1] = Math.max(hi[1], corner.y); hi[2] = Math.max(hi[2], corner.z);
  }
  inv.copy(o.matrixWorld).invert();
  for (let x = Math.floor(lo[0] / CELL); x <= Math.floor(hi[0] / CELL); x++) for (let y = Math.floor(lo[1] / CELL); y <= Math.floor(hi[1] / CELL); y++) for (let z = Math.floor(lo[2] / CELL); z <= Math.floor(hi[2] / CELL); z++) {
    const a = G.cells.get(((x + 512) * 1024 + (y + 512)) * 1024 + z + 512);
    if (a) for (const i of a) {
      W.set(G.xyz[i * 3], G.xyz[i * 3 + 1], G.xyz[i * 3 + 2]); D._toWorld(dev, W); W.applyMatrix4(inv);
      if (bx.rot) W.applyMatrix4(bx.rot); else { W.x -= b.c[0]; W.y -= b.c[1]; W.z -= b.c[2]; }
      const ex = Math.abs(W.x) - b.s[0] / 2, ey = Math.abs(W.y) - b.s[1] / 2, ez = Math.abs(W.z) - b.s[2] / 2;
      const d = ex < 0 && ey < 0 && ez < 0 ? -Math.max(ex, ey, ez) : -Math.hypot(Math.max(0, ex), Math.max(0, ey), Math.max(0, ez));
      if (d * s > -reach) fn(i, d * s, W);
    }
  }
}
// a skirt's four walls (front, back, both sides), each ring to ring: how many points of the machine lie IN the cloth (+-5 mm)
function clothOf(G, m, fn) {
  for (const sk of m.skirts) {
    const R = sk.rings; if (!R) continue;
    const mesh = sk.mesh, s = m.s; mesh.updateWorldMatrix(true, false); inv.copy(mesh.matrixWorld).invert();
    const box = new THREE.Box3().setFromBufferAttribute(sk.geo.attributes.position), c = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9];
    for (let k = 0; k < 8; k++) { corner.set(k & 1 ? box.max.x : box.min.x, k & 2 ? box.max.y : box.min.y, k & 4 ? box.max.z : box.min.z).applyMatrix4(mesh.matrixWorld); D._toLocal(dev, corner, corner);
      c[0] = Math.min(c[0], corner.x); c[1] = Math.min(c[1], corner.y); c[2] = Math.min(c[2], corner.z); c[3] = Math.max(c[3], corner.x); c[4] = Math.max(c[4], corner.y); c[5] = Math.max(c[5], corner.z); }
    for (let x = Math.floor(c[0] / CELL); x <= Math.floor(c[3] / CELL); x++) for (let y = Math.floor(c[1] / CELL); y <= Math.floor(c[4] / CELL); y++) for (let z = Math.floor(c[2] / CELL); z <= Math.floor(c[5] / CELL); z++) {
      const a = G.cells.get(((x + 512) * 1024 + (y + 512)) * 1024 + z + 512);
      if (a) for (const i of a) {
        W.set(G.xyz[i * 3], G.xyz[i * 3 + 1], G.xyz[i * 3 + 2]); D._toWorld(dev, W); W.applyMatrix4(inv);
        for (let r = 0; r + 1 < R.length; r++) {
          const A = R[r], B = R[r + 1], seg = (y0, z0, y1, z1) => { const dy = y1 - y0, dz = z1 - z0, t = Math.max(0, Math.min(1, ((W.y - y0) * dy + (W.z - z0) * dz) / Math.max(1e-9, dy * dy + dz * dz))); return [Math.hypot(W.y - y0 - dy * t, W.z - z0 - dz * t), t]; };
          const f = seg(A.y[0], A.zf, B.y[0], B.zf), k = seg(A.y[1], A.zb, B.y[1], B.zb), e = 0.005 / s;
          if (f[0] < e && Math.abs(W.x) < A.w + (B.w - A.w) * f[1]) { fn(i, 'front'); break; }
          if (k[0] < e && Math.abs(W.x) < A.w + (B.w - A.w) * k[1]) { fn(i, 'back'); break; }
          const t = (f[1] + k[1]) / 2, zf = A.zf + (B.zf - A.zf) * t, zb = A.zb + (B.zb - A.zb) * t, wy = [A.y[0] + (B.y[0] - A.y[0]) * t, A.y[1] + (B.y[1] - A.y[1]) * t];
          const top = Math.max(A.y[0], A.y[1]), bot = Math.min(B.y[0], B.y[1]);
          if (W.z > zf && W.z < zb && W.y < top && W.y > bot && Math.abs(Math.abs(W.x) - (A.w + (B.w - A.w) * t)) < e && wy) { fn(i, 'side'); break; }
        }
      }
    }
  }
}

// ---- the women: three heights, four builds and outfits; her modes; both shown states
const woman = (h, x) => Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909, form: 'slim' }, x);
const LOOKS = { slim: {}, 'broad and long-haired': { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, hairstyle: { style: 'long_straight' } },
  'long skirt': { outfit: { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }, hairstyle: { style: 'twin_tails' } },
  dress: { outfit: { outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } }, hairstyle: { style: 'high_ponytail' } } };
const MODES = CFG.modes.map((m) => (Array.isArray(m) ? m : [m, 0, 0])), hits = new Map(), cloth = new Map(), rest = [];
const note = (map, key, v, extra) => { const o = map.get(key); if (!o || v > o.v) map.set(key, Object.assign({ v }, extra, { n: (o ? o.n : 0) + 1 })); else o.n++; };
const DT = 1 / 20, obj = new THREE.Group(), e = { id: 'w', model: null, obj, pos: [0, 0, 0], em: ['fear', 0.8], last: { name: 'Mara', hold: null } };
game.scene.add(obj); game.entities.map.set('w', e);
let G0 = null, moments = 0;
const T = {}, tick = (k, t0) => { T[k] = (T[k] || 0) + performance.now() - t0; };
for (const h of CFG.heights) for (const look in LOOKS) {
  const m = new P.HumanModel(woman(h, LOOKS[look]));
  obj.clear(); obj.add(m.group); e.model = m;
  let boxes = null;
  for (const st of [demo.st || {}, demo.st2].filter(Boolean)) for (const [mode, sg, sa] of MODES) {
    if (typeof D._apply === 'function') void 0;
    dev.st = st;
    const raw = { k: pose, m: mode, sg, sa, at: [X0, Y, X0], s: slot, f: 0 };
    e.last.hold = raw;
    for (let i = 0; i < 44; i++) {
      const y = D.seatOf(dev, slot, seatW); obj.position.copy(seatW); obj.rotation.y = Number.isFinite(y) ? y : yaw0 || 0;
      const hold = Object.assign({}, dev.hx ? dev.hx[slot] : null, raw, sg && i === 24 ? { kick: 'jolt', ka: 0.1 } : { kick: null, ka: -1 });
      let t0 = performance.now(); m.holdPlace(hold, DT); m.update(DT, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: e.em, hold }, { worldPos: obj.position, dist: 4 }); tick('model', t0);
      t0 = performance.now(); D.update(DT, cam); tick('device', t0);
      if (i < 20 || i % 4) continue;
      game.scene.updateMatrixWorld(true);
      if (!boxes) boxes = boxesOf(m);
      t0 = performance.now();
      if (!G0) { G0 = grid(); lay(G0, dev.vis.grp, true, ''); }
      const G1 = grid(); lay(G1, dev.vis.grp, false, '');
      const G2 = grid(); lay(G2, dev.vis.att, false, 'att:'); tick('lay', t0); t0 = performance.now();
      moments++;
      const where = [h, look, mode], pt = (G, k) => [G.xyz[k * 3], G.xyz[k * 3 + 1], G.xyz[k * 3 + 2]].map((v) => +v.toFixed(2));
      for (const G of [G0, G1, G2]) for (const bx of boxes) near(G, m, bx, 0, (k, d) => { if (d > 0.002) note(hits, names[G.who[k]] + ' | ' + bx.part, d, { at: pt(G, k), where }); });
      for (const G of [G0, G1]) clothOf(G, m, (k, wall) => note(cloth, names[G.who[k]] + ' | ' + wall, 1, { at: pt(G, k), where }));
      tick('test', t0);
      // what she rests on, calm: from each hand, the soles and the back to the nearest solid thing
      if (mode === MODES[0][0] && i === 40 && look === 'slim') {
        const r = { h, st: st === demo.st2 ? 2 : 1 };
        const nearest = (list, side, what) => { let best = 1e9, who = '', p = null; for (const G of [G0, G1]) for (const bx of list) near(G, m, bx, 0.3, (k, d, w) => { if (side(bx, w) && Math.abs(d) < best) { best = Math.abs(d); who = names[G.who[k]]; p = pt(G, k); } }); r[what] = who ? [+best.toFixed(3), who, p] : null; };
        const hand = (sd) => boxes.filter((b) => b.part === 'forearm+hand' && b.side === sd && b.o === m.meshes['elbow' + sd] && b.b.s[1] > 4).slice(0, 1);
        nearest(hand('L'), (b, w) => w.y < -b.b.s[1] / 2 + 3.4, 'hand L'); nearest(hand('R'), (b, w) => w.y < -b.b.s[1] / 2 + 3.4, 'hand R');
        nearest(boxes.filter((b) => b.part === 'torso'), (b, w) => w.z > b.b.s[2] / 2 - 0.3, 'back');
        const sole = (sd) => { const q = m.j['ankle' + sd].getWorldPosition(new THREE.Vector3()); D._toLocal(dev, q, q); let gap = q.y, who = 'the floor'; for (const G of [G0, G1]) for (let k = 0; k < G.who.length; k++) { const x = G.xyz[k * 3] - q.x, y = q.y - G.xyz[k * 3 + 1], z = G.xyz[k * 3 + 2] - q.z; if (Math.abs(x) < 0.1 && Math.abs(z) < 0.1 && y > -0.05 && y < gap) { gap = y; who = names[G.who[k]]; } } return [+gap.toFixed(3), who]; };
        r.soles = [sole('L'), sole('R')];
        rest.push(r);
      }
    }
  }
  m.dispose && m.dispose();
}
const flat = (map) => [...map].map(([k, v]) => [k, v]).sort((a, b) => b[1].v - a[1].v || b[1].n - a[1].n);
out.hits = flat(hits); out.cloth = flat(cloth).sort((a, b) => b[1].n - a[1].n); out.rest = rest; out.moments = moments; out.points = G0 ? G0.who.length : 0; out.names = names;
out.ms = T; out.errors.push(...D._errs.keys()); out.seat = [seat0.x, seat0.y, seat0.z];
console.log(JSON.stringify(out));
