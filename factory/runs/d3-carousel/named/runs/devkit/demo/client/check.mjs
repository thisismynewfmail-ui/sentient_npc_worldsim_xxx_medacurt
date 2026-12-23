// One kind's client gate in Node, on the browser's own code (run.py copies web/js of a tree beside this file's copy and calls
// `node check.mjs <root url> <kind>`): the harness of tests/test_hollow_factory_client.py cut down to one kind, with the numbers
// that suite does not judge for a new kind (its measured draws, triangles, vertices, far share). Prints one JSON line.
const [, , ROOTURL, KINDKEY] = process.argv;
const TA = { n: 0 };
for (const name of ['Float32Array', 'Float64Array', 'Uint16Array', 'Uint32Array', 'Int32Array', 'Uint8Array', 'Uint8ClampedArray', 'Int16Array', 'Int8Array']) {
  const Base = globalThis[name];
  globalThis[name] = class extends Base { constructor(...a) { super(...a); TA.n++; } };
}
const CLK = new Float64Array(1);
Object.defineProperty(globalThis, 'performance', { value: { now: () => CLK[0] * 1000 }, configurable: true, writable: true });
const timers = [];
let tid = 1;
globalThis.setTimeout = (fn, ms) => { const id = tid++; timers.push({ id, at: CLK[0] + (ms || 0) / 1000, fn }); return id; };
globalThis.clearTimeout = (id) => { const i = timers.findIndex((t) => t.id === id); if (i >= 0) timers.splice(i, 1); };
const advance = (s) => { CLK[0] += s; for (let i = timers.length - 1; i >= 0; i--) if (timers[i].at <= CLK[0]) { const t = timers.splice(i, 1)[0]; t.fn(); } };
const fs = await import('node:fs');
const THREE = await import(ROOTURL + '/three_counted.mjs'), JS = ROOTURL + '/js';
const { DeviceVisuals, kindMeta, kindDef } = await import(JS + '/hollow/devices.js');
const PO = await import(JS + '/hollow/poses.js');
await import(JS + '/hollow/poses_all.js');
const DATA = JSON.parse(fs.readFileSync(new URL(ROOTURL + '/data.json'), 'utf8'));
const out = { kind: KINDKEY };
const K = kindDef(KINDKEY), M = kindMeta(KINDKEY);
if (!K) { console.log(JSON.stringify({ err: 'no kind ' + KINDKEY + ' in the registry of devices.js: is it in its aggregator?' })); process.exit(0); }

// ---------------------------------------------------------------- the stand-in world, camera, people and audio
const H = 128, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
const reg = { blocks: [null, { name: 'hollow_deck' }, { name: 'hdev_' + KINDKEY }] };
function makeGame() {
  const chunks = new Map(), handlers = {};
  const ensure = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {}, light: new Uint8Array(256 * H).fill((3 << 4) | 10) }); return chunks.get(k); };
  const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz), get(x, y, z) { const c = at(x, z); return c ? c.ids[idx(x, y, z)] : -1; }, getMeta(x, y, z) { const c = at(x, z); return c ? c.meta[idx(x, y, z)] : 0; },
    getTile(x, y, z) { const c = at(x, z); return c ? c.tiles[String(idx(x, y, z))] || null : null; }, lightAt: () => [3, 10],
    put(x, y, z, id, meta, tile) { const c = ensure(x, z), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta || 0; if (tile) c.tiles[String(i)] = tile; } };
  return { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(60, 1.5, 0.05, 600), world, reg, entities: { map: new Map() }, admin: { cut: Infinity, cutAt() { return this.cut; } }, ui: { find: () => null },
    player: { pos: [0, 40, 0], dead: false }, link: { send() {} }, audio: null, on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); return () => {}; } };
}
function personModel(h) {
  const B = { chestW: 7.6, chestD: 3.8, chestH: 6, waistW: 6.8, waistH: 2, hipsW: 8, hipsH: 4, armW: 3, armD: 4, upperArm: 6, lowerArm: 6, legW: 4, legD: 4, shinW: 3.6, shinD: 3.6, thighLen: 6, shinLen: 6, legX: 2.2, head: 8, legLen: 12, total: 32 };
  const s = h / 32, group = new THREE.Group(), J = (parent, x = 0, y = 0, z = 0) => { const o = new THREE.Object3D(); o.position.set(x, y, z); parent.add(o); return o; };
  const root = J(group); root.scale.setScalar(s);
  const j = {}; j.hips = J(root, 0, 12, 0); j.spine = J(j.hips, 0, 4, 0); j.chest = J(j.spine, 0, 2, 0); j.neck = J(j.chest, 0, 6, 0); j.head = J(j.neck);
  for (const [sd, sx] of [['L', -1], ['R', 1]]) { j['shoulder' + sd] = J(j.chest, sx * 5.3, 4.5, 0); j['elbow' + sd] = J(j['shoulder' + sd], 0, -4.5, 0); j['hip' + sd] = J(j.hips, sx * 2.2, 0, 0); j['knee' + sd] = J(j['hip' + sd], 0, -6, 0); }
  return { group, root, j, B, s, dims: { H: h, s, B, legLen: 12 * s }, lightF: 0.1, torchF: 0, t: 0, setLight(f, t) { this.lightF = f; this.torchF = t; } };
}
const Y = M.low < -1 ? 50 : 40, tileOf = (extra) => Object.assign({ type: 'hdev', kind: KINDKEY, dev: 'h1:' + KINDKEY + ':1', v: 1, f: 0, occ: [], pw: 0.9, st: M.demo.st || {}, cfg: { glow: '#5dff8a' }, g: M.demo.g }, extra);
function place(game, x, z, empty = false, deck = 0) {
  const w = game.world;
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) w.put(x + dx, Y - 1, z + dz, 1);
  const ids = empty ? [null] : M.seats.map((_, s) => 'n' + x + '_' + z + '_' + s);
  w.put(x, Y, z, 2, 0, tileOf({ occ: ids, dev: 'h1:' + KINDKEY + ':' + x }));
  if (!empty) M.seats.forEach((st, s) => {
    const model = personModel(1.7), obj = new THREE.Group();
    obj.add(model.group); obj.position.set(x + 0.5 + st[0], Y + st[1], z + 0.5 + st[2]); game.scene.add(obj);
    game.entities.map.set(ids[s], { id: ids[s], model, obj, pos: [0, 0, 0], last: { name: 'Mara', hold: { k: Array.isArray(M.pose) ? M.pose[s] : M.pose || KINDKEY, m: 'work', at: [x, Y, z], s } } });
  });
  return [x, Y, z];
}
const G = (fn) => { try { return fn(); } catch (e) { return { err: String(e.stack || e).slice(0, 1500) }; } };
const look = (cam, p, d) => { cam.position.set(p.x + d[0], p.y + d[1], p.z + d[2]); cam.lookAt(p.x, p.y, p.z); cam.updateMatrixWorld(); };
const steps = (D, cam, n, each) => { for (let i = 0; i < n; i++) { advance(1 / 60); D.update(1 / 60, cam); if (each) each(i); } };
const trisOf = (g) => Math.round((g.index ? g.index.count : g.attributes.position.count) / 3);

// ---------------------------------------------------------------- the glows the light rule watches (uI, uGlowI, uInner, instance colours, batch, beacons)
function watcher(D) {
  const list = [];
  for (const d of D.devs.values()) {
    if (d.vis) for (const root of [d.vis.grp, d.vis.att]) root.traverse((o) => {
      const dv = o.userData && o.userData.dv;
      if (dv) for (const key of ['uI', 'uGlowI', 'uInner']) if (typeof dv[key] === 'number') list.push({ name: key + ' of ' + (o.material && o.material.userData.variantOf || Object.keys(D.S.m).find((k) => D.S.m[k] === o.material)), get: () => dv[key] });
      if (o.isInstancedMesh && o.instanceColor && o.material.blending === THREE.AdditiveBlending) for (let i = 0; i < o.instanceColor.array.length; i++) list.push({ name: 'an instance colour', get: () => o.instanceColor.array[i] });
    });
    list.push({ name: 'the batch glow', get: () => (d.bat ? d.bat.glowA.array[d.brow * 4 + 3] : null) });
    for (let b = 0; b < d.bk.length; b++) list.push({ name: 'beacon ' + b, get: () => d.bk[b] });
  }
  for (let i = 0; i < 6; i++) list.push({ name: 'lamp', get: () => D.U.uLamps.value[i].w });
  const prev = list.map((w) => w.get());
  let max = 0, worst = '', bad = '';
  return { n: list.length, sample() { list.forEach((w, i) => { const v = w.get(); if (v !== null && !Number.isFinite(v)) bad = w.name; if (v !== null && prev[i] !== null && Math.abs(v - prev[i]) > max) { max = Math.abs(v - prev[i]); worst = w.name; } prev[i] = v; }); }, res: () => ({ max: +max.toFixed(4), worst, watched: list.length, bad }) };
}
// states to run through: the shown one, the second one, every key at its ends, the generic ones, junk
const st0 = M.demo.st || {}, states = [st0, M.demo.st2 || st0];
for (const k of M.reads) {
  const v = st0[k];
  if (typeof v === 'number') states.push({ ...st0, [k]: 0 }, { ...st0, [k]: 1 });
  else if (typeof v === 'boolean') states.push({ ...st0, [k]: !v });
}
const junk = [];
for (const bad of [null, 'x', NaN, 1e9, -5, [], {}]) junk.push(Object.fromEntries([...M.reads, 'gr', 'clue'].map((k) => [k, bad])));
const generic = [{ ...st0, fault: 1 }, { ...st0, broken: 1 }, { ...st0, dorm: 1 }, { ...st0, gr: 0.5 }];

{
  // ---------------------------------------------------------------- the contract
  const sp = DATA.spec;
  out.meta = { tier: M.tier, budget: M.budget, lod: M.lod, seats: M.seats.length, pose: M.pose, poseKnown: (Array.isArray(M.pose) ? M.pose : [M.pose]).every((p) => p === null || PO.HOLD_KINDS.includes(p) || PO.poseNames().includes(p)), stub: M.stub, batch: M.batch, far: M.far,
    reads: M.reads, demo: Object.keys({ ...st0, ...(M.demo.st2 || {}) }), clip: [K.view.length, K.detail.length, K.cam.length], pick: M.pick.length, service: Object.keys(K.service || {}), spec: sp };
  // ---------------------------------------------------------------- near, far, beacons; the static parts by material
  out.size = G(() => {
    const g = makeGame(), D = new DeviceVisuals(g, null), cam = g.camera, p = place(g, 8, 8), r = {};
    if (M.batch) place(g, 14, 8);
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const d = D.devAt(...p), L = M.lod;
    look(cam, d.mid, [2.5, 0.8, 3]); steps(D, cam, 30);
    if (!d.vis) return { err: 'never built: ' + [...D._errs.keys()].join('; ') };
    r.near = D._drawStats(d); r.nearTier = d.tierN;
    d.st = M.demo.st2 || st0; steps(D, cam, 120); r.busy = D._drawStats(d); d.st = st0; steps(D, cam, 120);       // (demo.st2: its busiest state)
    const kg = D._kg(KINDKEY), kf = D._kg(KINDKEY, 0.45), row = (P) => { const o = {}; for (const part in P) for (const m in P[part]) { const q = P[part][m]; o[part + '.' + m] = [trisOf(q), q.attributes.position.count]; } return o; };
    r.staticNear = row(kg); r.staticFar = row(kf);
    r.verts = Object.values(row({ base: kg.base || {} })).reduce((a, b) => a + b[1], 0); r.farVerts = Object.values(row(kf)).reduce((a, b) => a + b[1], 0);
    const box = new THREE.Box3();
    for (const part in kg) for (const m in kg[part]) { kg[part][m].computeBoundingBox(); if (part === 'base') box.union(kg[part][m].boundingBox); }
    r.box = [box.min.toArray(), box.max.toArray()].map((a) => a.map((x) => +x.toFixed(2)));
    const nan = [];
    for (const part in kg) for (const m in kg[part]) for (const a of ['position', 'normal']) if (kg[part][m].attributes[a].array.some((x) => !Number.isFinite(x))) nan.push(part + '.' + m + '.' + a);
    r.nan = nan;
    look(cam, d.mid, [(L.full + L.any) / 2, 1, 0]); steps(D, cam, 20);
    r.far = D._drawStats(d); r.farTier = d.tierN;
    if (L.imp) { look(cam, d.mid, [(L.any + L.imp) / 2, 1, 0]); steps(D, cam, 60); r.beacons = Array.from(d.bk).map((b) => +b.toFixed(2)); }
    r.errs = [...D._errs.keys()];
    D.dispose();
    return r;
  });
  // ---------------------------------------------------------------- every state, the light rule, every effect, a sound, the picks
  out.run = G(() => {
    const g = makeGame(), D = new DeviceVisuals(g, null), cam = g.camera, p = place(g, 8, 8);
    if (M.batch) place(g, 14, 8, true);
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const d = D.devAt(...p), r = {};
    look(cam, d.mid, [2.5, 0.8, 3]); steps(D, cam, 60);
    const W = watcher(D), all = states.concat(generic, junk), looks = { ...d.cfg, lk_light: 1, lk_hue: '#ff6030', lk_pulse: 2, lk_membrane: 1, lk_sparks: 0 }, cfg0 = d.cfg;
    all.forEach((s, i) => { d.st = s; d.pw = [0.9, 0.05, 1, 0.3][i % 4]; if (i % 3 === 1) { d.cfg = i % 2 ? looks : cfg0; D._looks(d); } steps(D, cam, 45, () => W.sample()); });
    d.st = st0; d.pw = 0.9;
    for (const m of DATA.fx) { D.onFx({ t: 'fx', kind: m, pos: [d.mid.x, d.mid.y, d.mid.z], a: 'x', k: 'sap', slot: 0, noise: 0.5, seq: [0, 1] }); steps(D, cam, 12, () => W.sample()); }
    if (typeof K.onFx === 'function') { try { K.onFx(D, d, null, { kind: 'hollow_jam', pos: null }); } catch (e) { r.fxNull = String(e.message); } }
    g.entities.map.clear(); steps(D, cam, 30, () => W.sample());                 // (she leaves)
    r.light = W.res();
    // its sound on a stand-in AudioContext: every node it starts is stopped when the listener walks away
    let live = 0, plays = 0;
    const param = () => ({ value: 0, setTargetAtTime() {}, setValueAtTime() {}, linearRampToValueAtTime() {} }), node = () => { live++; let on = true; return ({ connect() {}, disconnect() { if (on) { on = false; live--; } }, start() {}, stop() {}, gain: param(), frequency: param(), detune: param(), Q: param(), type: '' }); };
    // (the two lasting helpers as audio.js has them: hollowBreath hands over its nodes, hollowHum only { set, stop }, which the manager cannot free)
    const hollowBreath = () => { const nodes = [node(), node(), node()]; return { gain: nodes[2], nodes, set() {}, stop() {} }; };
    const hollowHum = () => { live++; let on = true; return { set() {}, stop() { if (on) { on = false; live--; } } }; };
    g.audio = { ctx: { currentTime: 0, createGain: node, createOscillator: node, createBiquadFilter: node }, master: {}, vol: { effects: 0.8 }, _burst() { plays++; }, _tone() { plays++; }, hollowBreath, hollowHum };
    steps(D, cam, 600); r.sound = { r: M.sound && M.sound.r, live, plays, loud: D._loud.length };
    look(cam, d.mid, [2000, 0, 0]); steps(D, cam, 120); r.sound.after = live;
    look(cam, d.mid, [2.5, 0.8, 3]); steps(D, cam, 30);
    r.errs = [...D._errs.keys()];
    D.dispose();
    return r;
  });
}
// ---------------------------------------------------------------- three runs of the machine as the server really shows it, nobody in it: every number it
// draws with is read. (1) a new machine's tile has no `st.on` (it comes with the first stop): absent must look exactly like
// `on: true`. (2) without power (pw 0), and (3) switched off, it comes to rest, and its own lights go down (a lock's clue may stay)
// how much of a mesh's own uI / uInner is seen: x the strongest colour of its instances (a glyph's colour is [sign, brightness, -]), of its ribbons or
// points; 0 when it is hidden, scaled away, or all its instances are. (Many kinds keep uI at 1 and drive the colours: right, and dark is dark)
function shine(o, glyph) {
  for (let q = o; q; q = q.parent) if (!q.visible || Math.abs(q.scale.x * q.scale.y * q.scale.z) < 1e-9) return 0;
  let b = 0;
  if (o.isInstancedMesh) {
    const M = o.instanceMatrix.array, C = o.instanceColor && o.instanceColor.array;
    for (let i = 0; i < o.count; i++) if (M[i * 16] ** 2 + M[i * 16 + 1] ** 2 + M[i * 16 + 2] ** 2 > 1e-8) b = Math.max(b, !C ? 1 : glyph ? C[i * 3 + 1] : Math.max(C[i * 3], C[i * 3 + 1], C[i * 3 + 2]));
    return b;
  }
  const c = o.geometry && o.geometry.attributes.color;
  if (!c || c.usage !== THREE.DynamicDrawUsage) return 1;
  for (const x of c.array) if (x > b) b = x;
  return b;
}
function drawn(d, S) {
  const a = [], names = [], hid = [], put = (n, v, h = false) => { if (typeof v === 'number') { a.push(v); names.push(n); hid.push(h); } };
  for (const root of d.vis ? [d.vis.grp, d.vis.att] : []) root.traverse((o) => {
    const dv = o.userData && o.userData.dv, mat = o.material, base = mat && (mat.userData && mat.userData.variantOf || Object.keys(S.m).find((k) => S.m[k] === mat)), s = shine(o, base === 'glyph'), w = (o.name || o.type) + (base ? ' ' + base : '');
    const no = !(s > 0) || !!(dv && mat && mat.blending === THREE.AdditiveBlending && s * Math.max(+dv.uI || 0, +dv.uInner || 0) < 0.02);       // (not seen: a light that is out may go on moving)
    for (const k of ['x', 'y', 'z']) { put(w + '.position.' + k, o.position[k], no); put(w + '.scale.' + k, o.scale[k], no); }
    for (const k of ['x', 'y', 'z', 'w']) put(w + '.quaternion.' + k, o.quaternion[k], no);
    const own = dv && (dv !== d.vis.gdv || K.ownGlow) ? 'dv.' : 'seams.';          // (seams: the glow of parts(), the manager's to drive)
    if (dv) for (const k in dv) put(own + k + ' of ' + base, typeof dv[k] === 'number' && (k === 'uI' || k === 'uInner') ? dv[k] * s : dv[k], no || /^uBT/.test(k) && Math.abs(dv.uBA === undefined ? 1 : dv.uBA) < 0.002);       // (a bulge without a height is none)
    if (o.isInstancedMesh) for (const x of o.instanceMatrix.array) put(w + '.instanceMatrix', x, no);
  });
  return { a, names, hid };
}
function stand(st, pw, n, more = 0) {
  const g = makeGame(), D = new DeviceVisuals(g, null), p = place(g, 8, 8, true), rnd = Math.random;
  let r = 1; Math.random = () => (r = (r * 16807) % 2147483647) / 2147483647;          // (the same dice for each run)
  try {
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const d = D.devAt(...p); d.st = st; d.pw = pw; if (D.U.uDaylight) D.U.uDaylight.value = 0;          // (night: the sky's own light through a machine is not its lamp)
    look(g.camera, d.mid, [2.5, 0.8, 3]); steps(D, g.camera, n);
    const A = drawn(d, D.S); if (!more) return [A];
    steps(D, g.camera, more); return [A, drawn(d, D.S)];
  } finally { Math.random = rnd; D.dispose(); }
}
const differ = (p, q, by, only) => { const o = new Set(); for (let i = 0; i < Math.max(p.a.length, q.a.length); i++) { const n = p.names[i] || q.names[i] || 'a part more or less'; if (!p.hid[i] && !q.hid[i] && (!only || only.test(n)) && !(Math.abs(p.a[i] - q.a[i]) <= by)) o.add(n); } return [...o]; };       // (what is seen in both)
out.on = G(() => {
  const { on: _, clue: __, ...bare } = st0, [A] = stand({ ...bare, on: true }, 0.9, 240), [B] = stand({ ...bare, on: true }, 0.9, 240), [C] = stand(bare, 0.9, 240);
  const MOVE = /position|quaternion|scale|instanceMatrix|^dv\.(uBT2?|uScroll|uGrow|uLevel) /, LIT = /^dv\.(uI|uInner) /;
  // at rest ten seconds after the power went, or the switch: what moves in the next two; what shines as if nothing had happened
  const [F] = stand(bare, 1, 600), [N0, N1] = stand(bare, 0, 600, 120), [O0, O1] = stand({ ...bare, on: false }, 1, 600, 120);
  const lit = (q) => { const o = new Set(); q.a.forEach((v, i) => { if (LIT.test(q.names[i]) && F.a[i] > 0.12 && v > 0.6 * F.a[i]) o.add(q.names[i] + ' ' + v.toFixed(2) + ' of ' + F.a[i].toFixed(2)); }); return [...o].slice(0, 5); };
  const moved = (p, q) => differ(p, q, 0.004, MOVE).slice(0, 5);
  return { watched: A.a.length, same: differ(A, B, 1e-4).length === 0, absent: differ(A, C, 1e-4).slice(0, 6), inDemo: 'on' in st0 || 'on' in (M.demo.st2 || {}),
    dark: { moves: moved(N0, N1), lit: lit(N0) }, off: { moves: moved(O0, O1), lit: lit(O0) } };
});
// ---------------------------------------------------------------- the currents: a liquid's swirl (uFlow) and a thread's beads (uSpeed) are drawn at uTime * speed,
// and uTime is the clock of the whole game: ease the speed and the pattern races, every frame another picture. Followed here after 15 minutes of play,
// through the states: the pattern's own step a frame. Allowed: 1.5 vessel heights a second, 2.5 beads a second; a jump of one frame (switched in the dark) passes
out.flow = G(() => {
  const g = makeGame(), D = new DeviceVisuals(g, null), p = place(g, 8, 8), cur = [], bad = new Map(), solid = [], ev = [], pops = new Map();
  for (const c of g.world.chunks.values()) D.onChunk(c);
  const d = D.devAt(...p); d.pw = 1; look(g.camera, d.mid, [2.5, 0.8, 3]); D.time = 900; steps(D, g.camera, 120);
  for (const root of [d.vis.grp, d.vis.att]) root.traverse((o) => {
    const dv = o.userData && o.userData.dv;
    if (dv && !(dv.uTyped > 0.5)) for (const k of ['uFlow', 'uSpeed']) if (typeof dv[k] === 'number' && !cur.some((c) => c.dv === dv && c.k === k)) cur.push({ dv, k, last: null, run: 0 });
    const mat = o.material, name = mat && (mat.userData && mat.userData.variantOf || Object.keys(D.S.m).find((k) => D.S.m[k] === mat));
    if (o.isMesh && mat && mat.blending !== THREE.AdditiveBlending && !/fluid|memb/.test(name) && d.vis.grp !== o.parent) solid.push({ o, name, n: o.isInstancedMesh ? o.instanceMatrix.count : 1, was: null, top: null });          // (body parts made by build, no liquid, no skin)
  });
  // the pieces: does a solid one (an instance, a mesh) stand there from one frame to the next, or go so? (LESSONS 138: set down, lifted off, never popping)
  const sizes = (w) => {
    let on = 1; for (let q = w.o; q; q = q.parent) on = q.visible ? on * Math.abs(q.scale.x) : 0;
    const a = w.o.isInstancedMesh ? w.o.instanceMatrix.array : null, r = [];
    for (let i = 0; i < w.n; i++) r.push(!a ? on : i < w.o.count ? on * Math.sqrt(a[i * 16] ** 2 + a[i * 16 + 1] ** 2 + a[i * 16 + 2] ** 2) : 0);
    return r;
  };
  for (const w of solid) { w.was = sizes(w); w.top = w.was.slice(); }
  const walk = (name, st, pw) => {
    d.st = st; d.pw = pw;
    steps(D, g.camera, 120, () => {
      for (const c of cur) {
        const sp = c.k === 'uSpeed' ? Math.max(0.05, c.dv.uSpacing === undefined ? 2.5 : c.dv.uSpacing) : 0, at = (D.time % 3600) * c.dv[c.k];
        let by = c.last === null ? 0 : at - c.last;
        if (sp) by -= sp * Math.round(by / sp);                                          // (beads: one spacing on is the same picture)
        c.last = at; c.run = Math.abs(by) > (sp ? sp / 24 : 0.025) ? c.run + 1 : 0;
        if (c.run >= 3) { const n = c.k + ', ' + name; bad.set(n, Math.max(bad.get(n) || 0, Math.abs(by))); }
      }
      for (const w of solid) {
        const now = sizes(w), was = w.was;
        for (let i = 0; i < w.n; i++) { w.top[i] = Math.max(w.top[i], now[i]); if (now[i] > 10 * was[i]) ev.push([w, i, name, now[i], 'there']); else if (was[i] > 10 * now[i]) ev.push([w, i, name, was[i], 'gone']); }
        w.was = now;
      }
    });
  };
  walk('demo.st2', M.demo.st2 || st0, 1); walk('demo.st', st0, 1); walk('power gone', st0, 0); walk('power back', st0, 1); walk('switched off', { ...st0, on: false }, 1); walk('on again', st0, 1);
  for (const k of M.reads) if (typeof st0[k] === 'number') { walk(k + ' 0', { ...st0, [k]: 0 }, 1); walk(k + ' 1', { ...st0, [k]: 1 }, 1); }
  D.dispose();
  for (const [w, i, name, by, how] of ev) if (by > 0.5 * w.top[i]) { const n = w.name + ' ' + how + ' at once, ' + name, m = pops.get(n) || new Set(); m.add(i + '/' + solid.indexOf(w)); pops.set(n, m); }       // (judged by the full size it has at last)
  return { n: cur.length, bad: [...bad].map(([k, v]) => k + ': ' + v.toFixed(2) + ' a frame').slice(0, 6), solid: solid.reduce((a, w) => a + w.n, 0), pops: [...pops].map(([k, v]) => v.size + ' x ' + k).slice(0, 6) };
});
// ---------------------------------------------------------------- where the rail's loading arm comes down (KIND.out, KIND.in; LESSONS 138): 0.5 m free above, and not over her
out.arm = G(() => {
  const g = makeGame(), D = new DeviceVisuals(g, null), p = place(g, 8, 8, true), r = {};
  for (const c of g.world.chunks.values()) D.onChunk(c);
  const d = D.devAt(...p); look(g.camera, d.mid, [2.5, 0.8, 3]); steps(D, g.camera, 60); d.vis.grp.updateMatrixWorld(true);
  const kg = D._kg(KINDKEY), back = d.vis.grp.matrixWorld.clone().invert(), geos = Object.keys(kg.base || {}).map((m) => ['base.' + m, kg.base[m], new THREE.Matrix4()]);
  d.vis.grp.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || !o.visible || o.material.blending === THREE.AdditiveBlending || geos.some((x) => x[1] === o.geometry)) return;
    geos.push([o.material.userData.variantOf || Object.keys(D.S.m).find((k) => D.S.m[k] === o.material), o.geometry, back.clone().multiply(o.matrixWorld)]);
  });
  const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3();
  for (const k of ['out', 'in']) {
    const q = K[k]; if (q === undefined) continue;
    if (!Array.isArray(q) || q.length !== 3 || !q.every(Number.isFinite)) { r[k] = { junk: true }; continue; }
    const pts = [[q[0], q[2]]]; for (let i = 0; i < 8; i++) pts.push([q[0] + 0.1 * Math.cos(i * Math.PI / 4), q[2] + 0.1 * Math.sin(i * Math.PI / 4)]);
    let hit = null;
    for (const [name, geo, mat] of geos) {
      const P = geo.attributes.position, I = geo.index, n = I ? I.count : P.count;
      for (let t = 0; t < n; t += 3) {
        const at = (v, j) => v.fromBufferAttribute(P, I ? I.getX(t + j) : t + j).applyMatrix4(mat); at(A, 0); at(B, 1); at(C, 2);
        const y0 = Math.min(A.y, B.y, C.y), y1 = Math.max(A.y, B.y, C.y); if (y1 < q[1] + 0.12 || y0 > q[1] + 0.5) continue;
        const det = (B.z - C.z) * (A.x - C.x) + (C.x - B.x) * (A.z - C.z); if (Math.abs(det) < 1e-12) continue;
        for (const [x, z] of pts) {
          const u = ((B.z - C.z) * (x - C.x) + (C.x - B.x) * (z - C.z)) / det, v = ((C.z - A.z) * (x - C.x) + (A.x - C.x) * (z - C.z)) / det, w = 1 - u - v;
          if (u < 0 || v < 0 || w < 0) continue;
          const y = u * A.y + v * B.y + w * C.y; if (y > q[1] + 0.12 && y < q[1] + 0.5 && (!hit || y < hit[1])) hit = [name, y];
        }
      }
    }
    r[k] = { hit: hit && hit[0] + ' ' + (hit[1] - q[1]).toFixed(2) + ' m above it', her: M.seats.length ? +Math.min(...M.seats.map((s) => Math.hypot(s[0] - q[0], s[2] - q[2]))).toFixed(2) : null };
  }
  D.dispose();
  return r;
});
// ---------------------------------------------------------------- nothing made while it runs: THREE objects and typed arrays counted
out.steady = G(() => {
  const g = makeGame(), D = new DeviceVisuals(g, null), cam = g.camera;
  for (let i = 0; i < 4; i++) place(g, 4 + i * 5, 8);
  for (const c of g.world.chunks.values()) D.onChunk(c);
  const devs = [...D.devs.values()], people = [...g.entities.map.values()], base = people.map((e) => e.obj.position.clone());
  look(cam, { x: 12, y: Y + 1, z: 8 }, [0, 4, 9]);
  let n = 0;
  const run = (k) => { for (let i = 0; i < k; i++) { n++; if (n % 90 === 0) for (const d of devs) { d.st = states[((n / 90) | 0) % states.length]; d.pw = n % 180 ? 0.05 : 1; } people.forEach((e, q) => { e.obj.position.x = base[q].x + Math.sin(n * 0.05 + q) * 0.01; }); advance(1 / 60); D.update(1 / 60, cam); } };
  run(300);
  const c0 = THREE.COUNT.n, t0 = TA.n, by0 = { ...THREE.COUNT.by };
  run(600);
  const by = {};
  for (const k in THREE.COUNT.by) if (THREE.COUNT.by[k] !== by0[k]) by[k] = THREE.COUNT.by[k] - (by0[k] || 0);
  const r = { three: THREE.COUNT.n - c0, typed: TA.n - t0, by, built: devs.filter((d) => d.vis).length, errs: [...D._errs.keys()] };
  D.dispose();
  return r;
});
console.log(JSON.stringify(out));
