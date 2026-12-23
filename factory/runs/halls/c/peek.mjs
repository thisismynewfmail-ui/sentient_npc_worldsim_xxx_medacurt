// peek.mjs: a quick look at my halls without any graphics library (a few seconds of one core): the parts as the hub builds them and the blocks round them, drawn by a plain
// rasteriser - shapes, silhouettes, the baked light, the glows; no textures, no reflections, no grade. For the true picture: look.mjs (go.sh).
//   node peek.mjs --web <web folder> --shots a,b --out <dir> [--data <folder of T's data>] [--size 640x360] [--halls id,id*|great] [--racks] [--low]
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { stage, load, makeGame, makePart } from '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls/tests/hollow_halls_judge.mjs';
const F = '/tmp/claude-0/s/700943689241/scratchpad/factory', arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; }, flag = (k) => process.argv.includes('--' + k);
const web = arg('web', F + '/out/halls-c/web'), out = arg('out', F + '/out/halls-c/peek'), [W, H] = arg('size', '640x360').split('x').map(Number), t0 = Date.now(), T = () => ((Date.now() - t0) / 1000).toFixed(1);
const SH = JSON.parse(fs.readFileSync(F + '/runs/halls/c/shots.json', 'utf8')), WH = 128;
fs.mkdirSync(out, { recursive: true });
const S = stage(web), at = (f) => import(S.url + '/js/' + f);
globalThis.window = { innerWidth: W, innerHeight: H, devicePixelRatio: 1, addEventListener() {}, removeEventListener() {} };
const M = { THREE: await import(S.url + '/three_plain.mjs') };
M.shapes = await at('shapes.js'); M.world = await at('world.js'); M.hub = await at('hollow/index.js'); M.decks = await at('hollow/decks.js'); M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js'); M.bmat = await at('hollow/bmat.js'); M.halls = await at('hollow/halls.js');
const K = await at('hollow/halls_core.js'), G = await at('hollow/halls_great.js'), D = load(arg('data', F + '/out/halls-t/data/ways_medium'));
if (flag('fixture')) { const sz = path.basename(arg('data', 'medium')), J = JSON.parse(fs.readFileSync(F + '/runs/ways1/fixture_' + sz + '.json', 'utf8')), P0 = D.meta.plan, d = [P0.ext[0] - J.ext[0], P0.surf - J.surf, P0.ext[1] - J.ext[1]], mv = (p) => [p[0] + d[0], p[1] + d[1], p[2] + d[2], ...p.slice(3)]; P0.local_ways = J.local_ways; P0.ways = J.ways.map((w) => Object.assign({}, w, { pts: w.pts.map(mv), wheels: (w.wheels || []).map(mv), hatch: (w.hatch || []).map((h) => Object.assign({}, h, { p: mv(h.p) })) })); console.log('shift', d.join(' '), 'rot', P0.rot, J.rot); }
const names = String(arg('shots', 'col1_door')).split(',').flatMap((s) => (s.endsWith('*') ? Object.keys(SH).filter((k) => k.startsWith(s.slice(0, -1))) : [s])).filter((k) => SH[k]);
const { THREE } = M, game = makeGame(M, D), fr = K.hiveFrame(D.meta.plan);
// ---- the lamps' light through the open cells (a flood, as the world does it), round everything that will be looked at
const blk = []; for (const b of D.reg.blocks) blk[b.id] = b;
const R = 46, lo = [1e9, -40, 1e9], hi = [-1e9, 4, -1e9]; for (const n of names) for (const q of [SH[n].p]) { lo[0] = Math.min(lo[0], q[0] - R); hi[0] = Math.max(hi[0], q[0] + R); lo[2] = Math.min(lo[2], q[2] - R); hi[2] = Math.max(hi[2], q[2] + R); }
for (let i = 0; i < 3; i++) { lo[i] = Math.floor(lo[i]); hi[i] = Math.ceil(hi[i]); }
const nx = hi[0] - lo[0] + 1, ny = hi[1] - lo[1] + 1, nz = hi[2] - lo[2] + 1, ids = new Uint16Array(nx * ny * nz), lit = new Uint8Array(ids.length), I = (x, y, z) => ((x - lo[0]) * nz + (z - lo[2])) * ny + (y - lo[1]);
const w = [0, 0, 0], open = (id) => id === 0 || !blk[id] || !blk[id].opaque, Q = [];
for (let x = lo[0]; x <= hi[0]; x++) for (let z = lo[2]; z <= hi[2]; z++) {
  fr.toWorld([x + 0.5, lo[1], z + 0.5], w); const X = Math.floor(w[0]), Z = Math.floor(w[2]), Y = Math.floor(w[1]), c = D.chunks.get((X >> 4) + ',' + (Z >> 4)); if (!c) { for (let y = lo[1]; y <= hi[1]; y++) ids[I(x, y, z)] = 1; continue; }
  const b = (((X & 15) << 4) | (Z & 15)) * WH;
  for (let y = lo[1]; y <= hi[1]; y++) { const id = c.ids[b + Y + y - lo[1]], i = I(x, y, z); ids[i] = id; const l = blk[id] ? blk[id].light | 0 : 0; if (l) { lit[i] = l; Q.push(x, y, z); } }
}
for (let q = 0; q < Q.length; q += 3) { const x = Q[q], y = Q[q + 1], z = Q[q + 2], l = lit[I(x, y, z)] - 1; if (l < 1) continue; for (const [a, b, c] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) { const u = x + a, v = y + b, t = z + c; if (u < lo[0] || v < lo[1] || t < lo[2] || u > hi[0] || v > hi[1] || t > hi[2]) continue; const i = I(u, v, t); if (lit[i] >= l || !open(ids[i])) continue; lit[i] = l; Q.push(u, v, t); } }
for (let x = lo[0]; x <= hi[0]; x++) for (let z = lo[2]; z <= hi[2]; z++) { fr.toWorld([x + 0.5, lo[1], z + 0.5], w); const X = Math.floor(w[0]), Z = Math.floor(w[2]), Y = Math.floor(w[1]), c = D.chunks.get((X >> 4) + ',' + (Z >> 4)); if (!c) continue; const b = (((X & 15) << 4) | (Z & 15)) * WH; for (let y = lo[1]; y <= hi[1]; y++) c.light[b + Y + y - lo[1]] = lit[I(x, y, z)]; }
// ---- the hub
const { hub, part } = makePart(M, game); hub.onMsg(D.meta.plan); if (flag('low')) game.settings.graphics.npc_detail = 'low';
const P = hub.decks.list[0], all = P.halls.map((h) => h.id), mine = (id) => Object.keys(G.GREAT).some((k) => k === id || (k.endsWith('*') && id.startsWith(k.slice(0, -1)))), pick = arg('halls', 'great');
part.only = new Set(pick === 'great' ? all.filter(mine) : pick === 'all' ? all : pick.split(',').flatMap((q) => (q.endsWith('*') ? all.filter((k) => k.startsWith(q.slice(0, -1))) : [q])));
if (flag('log')) part.log = true;
if (flag("dbg")) globalThis.DBG = 1;
const cam = game.camera, step = () => { hub.decks.update(cam); part.update(1 / 60, cam); };
const HUE = { landing_d1: [0.42, 0.95, 0.74], column: [0.42, 0.95, 0.74], landing_d2: [0.8, 0.6, 0.42], landing_d3: [1, 0.42, 0.22], shelf: [0.8, 0.95, 1], bell: [1, 0.66, 0.3], choir: [0.62, 0.46, 1], paddock: [0.62, 0.78, 1], light: [0.8, 0.9, 1], throat_d2: [1, 0.4, 0.3], throat_d3: [0.32, 0.84, 1], ramp: [0.5, 1, 0.7] }, ACC = [[0.4, 1, 0.7], [0.4, 1, 0.65], [1, 0.45, 0.35], [0.35, 0.85, 1]];
const hueOf = (id, y) => { for (const k in HUE) if (id && id.startsWith(k)) return HUE[k]; return ACC[y > -16 ? 1 : y > -27 ? 2 : 3]; };
const boxes = P.halls.map((h) => ({ id: h.id, b: fr.box(h.box) })).sort((a, b) => (a.b[3] - a.b[0]) * (a.b[5] - a.b[2]) - (b.b[3] - b.b[0]) * (b.b[5] - b.b[2]));
const hallAt = (x, y, z) => { for (const q of boxes) { const b = q.b; if (x >= b[0] - 1 && x <= b[3] + 2 && y >= b[1] - 1 && y <= b[4] + 2 && z >= b[2] - 1 && z <= b[5] + 2 && !q.id.startsWith('throat')) return q.id; } return y > -16 ? 'landing_d1' : y > -27 ? 'throat_d2' : 'throat_d3'; };
const BASE = [[0.075, 0.085, 0.08], [0.72, 0.68, 0.56], [0.38, 0.12, 0.17], [0.2, 0.21, 0.22], [0.27, 0.29, 0.25], [0.32, 0.1, 0.13], [0.5, 0.3, 0.09], [0.6, 0.64, 0.66]];
const TAGS = ['block'], who = new Int32Array(W * H); let tag = 0, triNo = 0; const whoTri = new Int32Array(W * H);
const col = new Float32Array(W * H * 3), dep = new Float32Array(W * H), V = new THREE.Matrix4(), aspect = W / H;
let tan = 1;
// a triangle in the eye's space: a, b, c = [x, y, z, r, g, b, u, v]; mode 0 solid, 1 soft disc, 2 haze, 3 plain light
function tri(a, b, c, mode) {
  const near = 0.08, P0 = [a, b, c], out = []; let n = 0;
  for (let i = 0; i < 3; i++) { const p = P0[i], q = P0[(i + 1) % 3], ip = -p[2] > near, iq = -q[2] > near; if (ip) out[n++] = p; if (ip !== iq) { const t = (-near - p[2]) / (q[2] - p[2]); out[n++] = p.map((v, k) => v + (q[k] - v) * t); } }
  for (let i = 1; i + 1 < n; i++) fill(out[0], out[i], out[i + 1], mode);
}
function fill(a, b, c, mode) {
  const sx = (p) => (p[0] / (-p[2] * tan * aspect) + 1) * W / 2, sy = (p) => (1 - p[1] / (-p[2] * tan)) * H / 2;
  const ax = sx(a), ay = sy(a), bx = sx(b), by = sy(b), cx = sx(c), cy = sy(c), ar = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax); if (Math.abs(ar) < 1e-6) return;
  const x0 = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 0.5)), x1 = Math.min(W - 1, Math.floor(Math.max(ax, bx, cx) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)), y1 = Math.min(H - 1, Math.floor(Math.max(ay, by, cy) - 0.5)); if (x0 > x1 || y0 > y1) return;
  const wa = -1 / a[2], wb = -1 / b[2], wc = -1 / c[2];
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const px = x + 0.5, py = y + 0.5, w0 = ((bx - px) * (cy - py) - (by - py) * (cx - px)) / ar, w1 = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) / ar, w2 = 1 - w0 - w1; if (w0 < 0 || w1 < 0 || w2 < 0) continue;
    const iz = w0 * wa + w1 * wb + w2 * wc, i = y * W + x; if (iz <= dep[i]) continue;
    const k0 = w0 * wa / iz, k1 = w1 * wb / iz, k2 = w2 * wc / iz, r = a[3] * k0 + b[3] * k1 + c[3] * k2, g = a[4] * k0 + b[4] * k1 + c[4] * k2, l = a[5] * k0 + b[5] * k1 + c[5] * k2;
    if (mode === 0) { dep[i] = iz; who[i] = tag; whoTri[i] = triNo; const f = Math.exp(-1 / iz / 70); col[i * 3] = r * f; col[i * 3 + 1] = g * f; col[i * 3 + 2] = l * f; continue; }
    let s = 1; if (mode < 3) { const u = (a[6] * k0 + b[6] * k1 + c[6] * k2 - 0.5) * 2, v = (a[7] * k0 + b[7] * k1 + c[7] * k2 - 0.5) * 2, d = Math.max(0, 1 - u * u - v * v); s = mode === 1 ? d * d * 0.5 : d * 0.07; }
    col[i * 3] += r * s; col[i * 3 + 1] += g * s; col[i * 3 + 2] += l * s;
  }
}
const box = (list, m4, s, c) => { const v = []; for (let i = 0; i < 8; i++) v.push(new THREE.Vector3((i & 1 ? 0.5 : -0.5) * s[0], (i & 2 ? 0.5 : -0.5) * s[1], (i & 4 ? 0.5 : -0.5) * s[2]).applyMatrix4(m4)); for (const [q, k] of [[[0, 1, 3, 2], 0.7], [[4, 5, 7, 6], 0.7], [[0, 1, 5, 4], 0.4], [[2, 3, 7, 6], 1], [[0, 2, 6, 4], 0.85], [[1, 3, 7, 5], 0.85]]) list.push([v[q[0]], v[q[1]], v[q[2]], v[q[3]], c, k]); };
console.log('ready', T());
let once = false;
for (const n of names) {
  const s = SH[n], p = fr.toWorld(s.p), t = fr.toWorld(s.t);
  cam.fov = s.fov || 90; cam.aspect = aspect; cam.position.set(...p); cam.lookAt(...t); cam.updateMatrixWorld(true); cam.updateProjectionMatrix(); tan = Math.tan(cam.fov * Math.PI / 360);
  if (!once) { for (let i = 0; i < 6; i++) { step(); await new Promise((r) => setTimeout(r, 15)); } once = true; }
  hub.decks.update(cam); part.buildNow(); step();
  col.fill(0); dep.fill(0); V.copy(cam.matrixWorld).invert(); const e = V.elements, eye = (x, y, z) => [e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]];
  const seen = (x, y, z, r) => { const q = eye(x, y, z); return -q[2] > -r && Math.abs(q[0]) < (-q[2] + r) * tan * aspect * 1.05 + r * 1.5 && Math.abs(q[1]) < (-q[2] + r) * tan * 1.05 + r * 1.5; };
  tag = 0;
  // the blocks
  const cx = Math.floor(s.p[0]), cz = Math.floor(s.p[2]), o = [0, 0, 0]; let faces = 0;
  for (let x = Math.max(lo[0] + 1, cx - 44); x < Math.min(hi[0], cx + 44); x++) for (let z = Math.max(lo[2] + 1, cz - 44); z < Math.min(hi[2], cz + 44); z++) for (let y = lo[1] + 1; y < hi[1]; y++) {
    const id = ids[I(x, y, z)]; if (id === 0) continue; const b = blk[id]; if (!b) continue; const nm = b.name, bars = nm === 'hollow_bars'; if (open(id) && !bars && (nm !== 'hollow_grate' || flag('nograte'))) continue;
    fr.toWorld([x + 0.5, y + 0.5, z + 0.5], o); let vis = null;
    if (bars) { if (seen(o[0], o[1], o[2], 1)) { const g = hueOf(hallAt(x, y, z), y), m4 = new THREE.Matrix4().setPosition(...o), L = []; for (const u of [-0.25, 0.25]) box(L, new THREE.Matrix4().setPosition(o[0] + u, o[1], o[2] + u), [0.05, 1, 0.05], g.map((v) => v * 0.05)); for (const [v0, v1, v2, v3, c, k] of L) { const A = [v0, v1, v2, v3].map((v) => [...eye(v.x, v.y, v.z), c[0] * k, c[1] * k, c[2] * k, 0, 0]); tri(A[0], A[1], A[2], 0); tri(A[0], A[2], A[3], 0); } } continue; }
    for (const [a, c, d, k] of [[1, 0, 0, 0.82], [-1, 0, 0, 0.82], [0, 1, 0, 1], [0, -1, 0, 0.55], [0, 0, 1, 0.9], [0, 0, -1, 0.9]]) {
      const i = I(x + a, y + c, z + d), q = ids[i]; if (!open(q) || (q !== 0 && blk[q] && blk[q].name === 'hollow_grate')) continue;
      if (vis === null) vis = seen(o[0], o[1], o[2], 1); if (!vis) break;
      const g = hueOf(hallAt(x + a, y + c, z + d), y), l = lit[i] / 15, em = b.light > 5 ? 1 : 0, bs = nm === 'hollow_bone' ? [0.2, 0.19, 0.15] : nm === 'hollow_deck' ? [0.07, 0.075, 0.07] : [0.05, 0.055, 0.05], L = (0.03 + 0.62 * l * l) * k;
      const A = []; for (const [u, v] of [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]]) { const lx = a ? a * 0.5 : u, ly = c ? c * 0.5 : a ? u : v, lz = d ? d * 0.5 : v, sh = 0.8 + 0.2 * (u * v > 0 ? 1 : 0); const P1 = fr.toWorld([x + 0.5 + lx, y + 0.5 + ly, z + 0.5 + lz]); A.push([...eye(...P1), ...(em ? g.map((h1) => 0.35 + 0.8 * h1) : g.map((h1, j) => bs[j] * L * sh * (0.25 + h1))), 0, 0]); }
      tri(A[0], A[1], A[2], 0); tri(A[0], A[2], A[3], 0); faces++;
    }
  }
  const t1 = T();
  // the halls' parts
  const add = [], U = new THREE.Matrix4(), X = new THREE.Matrix4(), nm = new THREE.Matrix3(); let tris = 0;
  part.group.updateMatrixWorld(true);
  part.group.traverseVisible((m) => {
    if (!m.isMesh) return; const [hall, base] = m.name.split(':'), g = m.geometry, ps = g.attributes.position, no = g.attributes.normal, iA = g.attributes.iA, iC = g.attributes.iC, uv = g.attributes.uv, id = g.index.array, c = m.isInstancedMesh ? m.count : 1, hue = hueOf(hall, -20);
    const mode = base === 'haze' ? 2 : base && base.startsWith('glow') ? 1 : base === 'vein' ? 3 : 0;
    for (let k = 0; k < c; k++) {
      if (m.isInstancedMesh) { m.getMatrixAt(k, X); U.multiplyMatrices(m.matrixWorld, X); } else U.copy(m.matrixWorld); nm.getNormalMatrix(U); const u = U.elements, q = nm.elements, Z = new Array(ps.count);
      for (let i = 0; i < ps.count; i++) {
        const x = ps.array[i * 3], y = ps.array[i * 3 + 1], z = ps.array[i * 3 + 2], ex = eye(u[0] * x + u[4] * y + u[8] * z + u[12], u[1] * x + u[5] * y + u[9] * z + u[13], u[2] * x + u[6] * y + u[10] * z + u[14]);
        const j = iC && iC.isInstancedBufferAttribute ? k : i, cc = iC ? [iC.getX(j), iC.getY(j), iC.getZ(j)] : ACC[+(m.name.split(':')[2] || 1)] || ACC[1];
        if (mode) { Z[i] = [ex[0], ex[1], ex[2], cc[0], cc[1], cc[2], uv ? uv.array[i * 2] : 0.5, uv ? uv.array[i * 2 + 1] : 0.5]; continue; }
        const ia = iA.isInstancedBufferAttribute ? k : i, L0 = iA.array[ia * 4 + 1], row = iA.array[ia * 4 + 2] - 2, gi = iA.array[ia * 4 + 3], sc = L0 > 1.001 || iA.array instanceof Uint8Array ? 255 : 1, by = no.getY(i) * q[4] + no.getX(i) * q[1] + no.getZ(i) * q[7];
        const Lz = Math.pow(L0 / sc, 1.5) * 0.9 * (0.72 + 0.28 * by) + 0.004, B = BASE[row] || BASE[1], gg = gi / sc * 0.05;
        Z[i] = [ex[0], ex[1], ex[2], B[0] * B[0] * Lz * (0.2 + hue[0]) + cc[0] * gg, B[1] * B[1] * Lz * (0.2 + hue[1]) + cc[1] * gg, B[2] * B[2] * Lz * (0.2 + hue[2]) + cc[2] * gg, 0, 0];
      }
      tris += id.length / 3; if (mode) { add.push([Z, id, mode]); continue; }
      TAGS.push(m.name + (c > 1 ? '#' + k : '')); tag = TAGS.length - 1;
      for (let i = 0; i < id.length; i += 3) { triNo = i / 3; tri(Z[id[i]], Z[id[i + 1]], Z[id[i + 2]], 0); }
    }
  });
  // the mains (--mains): the conduits' own meshes, in flat colours, lit from the eye
  if (flag('mains') || s.mains) {
    const C = hub.conduits; if (!C._peek) { C._peek = true; for (let i = 0; i < 4; i++) { try { C.update(1 / 60, cam); } catch (e) { console.log('mains update', e.message); } } if (C.buildNow) C.buildNow(); }
    if (flag('names')) for (const net of C.nets.values()) console.log('net', net.P.id, 'built', !!net.built, 'err', net.err && net.err.stack, 'step', !!net.step, net.deckG.map((g) => g.visible + ':' + g.children.map((m) => m.name + '/' + (m.material && m.material.name)).join(',')).join(' | '), C.errors ? JSON.stringify([...C.errors].slice(0, 5)) : '');
    C.group.updateMatrixWorld(true); const MC = { cart: [0.24, 0.27, 0.25], bone: [0.5, 0.47, 0.38], flesh: [0.3, 0.05, 0.08], chitin: [0.04, 0.05, 0.05], metal: [0.12, 0.13, 0.14], swell: [0.2, 0.22, 0.2], vein: [0.4, 0.9, 0.5] };
    C.group.traverse((m) => {
      if (!m.isMesh || !m.geometry || !m.geometry.attributes.position || m.count === 0) return; for (let o = m; o; o = o.parent) if (!o.visible) return; const g = m.geometry, ps = g.attributes.position, no = g.attributes.normal, id = g.index ? g.index.array : Uint32Array.from({ length: ps.count }, (_, i) => i), c = m.isInstancedMesh ? m.count : 1;
      const nm0 = ((m.name || '') + ' ' + ((m.material && m.material.name) || '')).toLowerCase(), key = Object.keys(MC).find((k) => nm0.includes(k)); if (flag('names')) console.log('main', nm0, c, id.length / 3); const cc = MC[key] || [0.2, 0.2, 0.22];
      for (let k = 0; k < c; k++) {
        if (m.isInstancedMesh) { m.getMatrixAt(k, X); U.multiplyMatrices(m.matrixWorld, X); } else U.copy(m.matrixWorld); const u = U.elements, Z = new Array(ps.count);
        for (let i = 0; i < ps.count; i++) {
          const x = ps.getX(i), y = ps.getY(i), z = ps.getZ(i), wx = u[0] * x + u[4] * y + u[8] * z + u[12], wy = u[1] * x + u[5] * y + u[9] * z + u[13], wz = u[2] * x + u[6] * y + u[10] * z + u[14], ex = eye(wx, wy, wz);
          let l = 0.5; if (no) { const a = no.getX(i), b = no.getY(i), d = no.getZ(i), n1 = u[0] * a + u[4] * b + u[8] * d, n2 = u[1] * a + u[5] * b + u[9] * d, n3 = u[2] * a + u[6] * b + u[10] * d, L = Math.hypot(n1, n2, n3) || 1, vx = p[0] - wx, vy = p[1] - wy + 1.5, vz = p[2] - wz, V1 = Math.hypot(vx, vy, vz) || 1; l = 0.06 + 0.5 * Math.max(0, (n1 * vx + n2 * vy + n3 * vz) / L / V1) ** 1.5; }
          Z[i] = [ex[0], ex[1], ex[2], cc[0] * l, cc[1] * l, cc[2] * l, 0, 0];
        }
        TAGS.push('MAIN ' + m.parent.name + ' ' + nm0); tag = TAGS.length - 1;
        for (let i = 0; i < id.length; i += 3) { triNo = i / 3; tri(Z[id[i]], Z[id[i + 1]], Z[id[i + 2]], 0); }
      }
    });
  }
  // stand-ins for the racks
  if (flag('racks') || s.racks) {
    const L = [], cols = [[0.3, 0.01, 0.015], [0.45, 0.4, 0.05], [0.3, 0.8, 1], [0.3, 0.1, 0.05], [0.12, 0.05, 0.35], [0.7, 0.3, 0.06], [0.5, 0.6, 0.6]], up = new THREE.Vector3(0, 1, 0);
    const PL = []; if (Array.isArray(D.meta.plan.ways) && D.meta.plan.ways.length) { const J = await import('/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls/tests/hollow_halls_judge.mjs'); for (const w of D.meta.plan.ways) { if (w.m !== 'rack') continue; const L1 = J.rail(w.pts, w.loop).map((q) => fr.toLocal([q[0], q[1], q[2]], [0, 0, 0])); let s0 = 0, nxt = 0; for (let i = 1; i < L1.length; i++) { const p0 = L1[i - 1], q0 = L1[i], l = Math.hypot(q0[0] - p0[0], q0[1] - p0[1], q0[2] - p0[2]); while (nxt < s0 + l) { const k = (nxt - s0) / l; if (!(w.rock || []).some(([a, b]) => nxt > a && nxt < b)) PL.push([p0[0] + (q0[0] - p0[0]) * k, p0[1] + (q0[1] - p0[1]) * k, p0[2] + (q0[2] - p0[2]) * k, Math.atan2(q0[2] - p0[2], q0[0] - p0[0]) - Math.PI / 2]); nxt += w.pitch || 2; } s0 += l; } } }
    else for (const f of [-25, -36]) for (const [r, ph] of [[28.55, 0], [27.45, 0.37]]) for (let i = 0; i < 84; i++) { const a = (i + ph) / 84 * Math.PI * 2; PL.push([30 + Math.cos(a) * r, f + 5.5, 30 + Math.sin(a) * r, a]); }
    let ix = 0; for (const [lx, ly, lz, a] of PL) {
      const i = ix++, r = i % 2 ? 28.55 : 27.45, c = fr.toWorld([lx, ly, lz]); if (Math.hypot(c[0] - p[0], c[1] - p[1], c[2] - p[2]) > 30) continue;
      const qq = new THREE.Quaternion().setFromAxisAngle(up, -a), pt = (x, y, z) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z).applyQuaternion(qq).add(new THREE.Vector3(...c)), qq, new THREE.Vector3(1, 1, 1)), dark = [0.004, 0.005, 0.005], bone = [0.03, 0.03, 0.024];
      box(L, pt(0, 0.06, 0), [0.16, 0.14, 2.2], bone); box(L, pt(0, -0.1, 0), [0.34, 0.26, 0.6], dark); for (const y of [-0.62, -1.24, -1.86]) box(L, pt(0, y, 0), [0.84, 0.05, 1.3], dark); for (const x of [-0.42, 0.42]) for (let k = 0; k < 5; k++) box(L, pt(x, -1.05, (k - 2) * 0.31), [0.045, 1.75, 0.05], bone);
      const cc = cols[(i * 7 + (r > 28 ? 3 : 0)) % 7]; for (const y of [-1.02, -1.64]) for (let k = 0; k < 4; k++) for (const x of [-0.2, 0.2]) box(L, pt(x, y, (k - 1.5) * 0.31), [0.12, 0.36, 0.12], cc);
    }
    for (const [v0, v1, v2, v3, c, k] of L) { const A = [v0, v1, v2, v3].map((v) => [...eye(v.x, v.y, v.z), c[0] * k, c[1] * k, c[2] * k, 0, 0]); tri(A[0], A[1], A[2], 0); tri(A[0], A[2], A[3], 0); }
  }
  for (const [Z, id, mode] of add) for (let i = 0; i < id.length; i += 3) tri(Z[id[i]], Z[id[i + 1]], Z[id[i + 2]], mode);
  if (arg('pick')) for (const px of arg('pick').split(';')) { const [u, v] = px.split(',').map(Number), i = v * W + u, d = 1 / dep[i], X1 = (u + 0.5) / W * 2 - 1, Y1 = 1 - (v + 0.5) / H * 2, wp = new THREE.Vector3(X1 * tan * aspect * d, Y1 * tan * d, -d).applyMatrix4(cam.matrixWorld), lp = fr.toLocal([wp.x, wp.y, wp.z], [0, 0, 0]); console.log('pick', n, px, TAGS[who[i]], 'tri', whoTri[i], 'at', lp.map((q) => q.toFixed(2)).join(' '), 'far', d.toFixed(2)); }
  // out
  const raw = Buffer.alloc((W * 3 + 1) * H); let sum = 0;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) for (let k = 0; k < 3; k++) { const v = col[(y * W + x) * 3 + k] * 1.25, c = Math.pow(v / (1 + v * 0.55), 1 / 2.2), b = Math.max(0, Math.min(255, Math.round(c * 255))); raw[y * (W * 3 + 1) + 1 + x * 3 + k] = b; sum += b; }
  const chunk = (ty, d) => { const l = Buffer.alloc(4); l.writeUInt32BE(d.length); const b = Buffer.concat([Buffer.from(ty), d]), cr = Buffer.alloc(4); cr.writeUInt32BE(zlib.crc32(b) >>> 0); return Buffer.concat([l, b, cr]); }, h = Buffer.alloc(13); h.writeUInt32BE(W, 0); h.writeUInt32BE(H, 4); h[8] = 8; h[9] = 2;
  fs.writeFileSync(path.join(out, n + '.png'), Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', h), chunk('IDAT', zlib.deflateSync(raw, { level: 4 })), chunk('IEND', Buffer.alloc(0))]));
  console.log(n, 'blocks', t1, 'all', T(), 'faces', faces, 'tris', Math.round(tris), 'luma', (sum / (W * H * 3 * 255)).toFixed(3));
}
if (flag('meshes')) { const L = []; part.group.traverse((m) => { if (!m.isMesh) return; const n = m.isInstancedMesh ? m.count : 1; L.push([m.name, n, Math.round(m.geometry.index.count / 3 * n), m.geometry.attributes.position.count]); }); L.sort((a, b) => (a[0] < b[0] ? -1 : 1)); for (const l of L) console.log('mesh', l[0].padEnd(44), 'x' + l[1], l[2], 'tris', l[3], 'verts'); }
if (flag('why')) for (const H of part.list) for (const h of H.halls) if (h.meter && h.meter.dropped) console.log(h.id || h.recs[0].id, JSON.stringify(h.meter.why).slice(0, 700));
if (flag('log')) for (const H of part.list) for (const h of H.halls) if (h.log && h.log.length) { const m = {}; for (const s of h.log) { const k = s.replace(/@.*/, ''); (m[k] = m[k] || []).push(s.split('@')[1] || ''); } for (const k in m) console.log((h.id || h.recs[0].id), k, m[k].length, m[k].slice(0, 6).join(' ; ')); }
if (part.errors && part.errors.length) console.log('ERRORS', part.errors.join(' | '));
const cpu = process.cpuUsage(); console.log('cpu s', ((cpu.user + cpu.system) / 1e6).toFixed(1)); S.done(); process.exit(0);
