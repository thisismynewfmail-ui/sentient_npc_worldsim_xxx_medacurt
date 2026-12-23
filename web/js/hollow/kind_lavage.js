// kind_lavage.js - the Lavage Colonnade: a rib cage to walk through. One spine lies overhead along the whole lane; pairs of
// tall pointed ribs come down from it on either side of every pillar of the hall and root in the floor; black scales carry
// the floor along beneath. The first arches breathe a warm, dry vapour out of ten throats, the last ones a warm air past
// cores that glow like coals. Everything here is dry, and nobody on it is anything but dressed.
//
// WHAT EACH PART SHOWS: the scales run by st.d and st.v (still: nobody, a stop, a jam - then one of them stands up by the
// entry); the wave through the ribs runs while the floor does; the throats' light and the haze - st.vap, warmer in colour with
// st.vw; the cores - st.ht; the four loops on the rail - each round the right wrist of the woman in that
// place (st.o: her own zero on the floor), or hanging free at the entry; the lights - the deck's power and the Looks.
//
// The lane's frame: x to a walker's right, y up, -z the way the floor runs; p metres along is z = -p.
import * as THREE from 'three';
import { c01, rawCol, mergeX, sweep, around, latheX, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone, vertebralArch,
  conduit, carapace, pathArc } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// ---- the server's lane (sentient/hollow/dev_lavage.py stand_at): the same numbers, the same formula
const SHORT = { pil: [1, 3, 5, 7], vap: 3 }, LONG = { pil: [3, 5, 7, 9, 11, 13, 15, 17], vap: 5 };
const laneOf = (short) => (short ? SHORT : LONG);
const ASIDE = 1.2, FREE = -2, PITCH = 0.36;               // (a step aside past the last ribs; a place nobody has; the scales' pitch)
const CLEAR = 1.6, ROUND = 0.4;                           // (how far past the last pillars they step off; how far round the first ribs of the short lane)
const lastOf = (L) => L.pil[L.pil.length - 1];
const offOf = (short, slot) => lastOf(short ? SHORT : LONG) + CLEAR + (short ? 3 - (slot & 3) : 1 - ((slot >> 1) & 1));      // (the short lane: a file, all to the left)
const endOf = (L) => lastOf(L) + CLEAR + (L === SHORT ? 3 : 1) + 0.4;                                                 // (where the scales go under)
// how high her soles are, x off the middle and `back` behind the entry: the scales' height, and off their edge a stride down to the deck's
function height(x, back) {
  const d = Math.max(Math.abs(x) - 0.5, back - 0.45), k = c01((0.4 - d) / 0.25);
  return FLOOR_Y * k * k * (3 - 2 * k);
}
export function laneAt(short, slot, p, out) {
  const row = (slot >> 1) & 1, off = offOf(short, slot);
  let s = slot % 2 === 0 ? -1 : 1;
  if (p < 0) {
    const k = Math.min(1, -p / 1.2), x = (short ? 1.5 : 1.1) * (row ? k * k : k), back = row ? k : short ? ROUND * 4 * k * (1 - k) : 0;
    out[0] = s * x; out[1] = -back; out[2] = 0; out[3] = height(x, back);
  } else if (p <= off) { out[0] = 0; out[1] = p; out[2] = 0; out[3] = FLOOR_Y; }
  else { const k = Math.min(1, (p - off) / ASIDE); if (short) s = -1; out[0] = s * 1.1 * k; out[1] = off; out[2] = s * 0.5 * Math.PI * k; out[3] = height(1.1 * k, -off); }
  return out;
}
const HAZE_MAX = 0.12;                                    // a thin, dry haze: her clothes and her face are always plain to see
const WARM = '#ff7a2a', HUE = '#cfe8d8', ARCH = 0.6;           // (the Looks' own defaults: dev_lavage's Cos)
const FLOOR_Y = 0.085;                                    // the scales' upper side: where they carry her
const RAIL_Y = 2.62, RAIL_X = 0.1;

// ---- the body's plan
const spineY = (z, L) => { const n = L.pil.length, u = c01((-z - L.pil[0]) / (L.pil[n - 1] - L.pil[0])); return 3.02 + 0.34 * Math.sin(Math.PI * (0.18 + 0.62 * u)) - 0.16 * u; };
const ends = (L) => [-(L.pil[0] - 0.95), -(L.pil[L.pil.length - 1] + 0.95)];
// one rib: from its root beside the lane up and over to the spine (side s, at z, leaning a little with the walk)
function ribPath(s, z, L, k) {
  const y = spineY(z, L), w = 1 + 0.05 * Math.sin(k * 2.1 + s), lean = 0.05 * s * Math.sin(k * 1.3);
  return [[s * 0.74 * w, 0.0, z], [s * 0.86 * w, 0.5, z + 0.02], [s * 0.95 * w, 1.15, z + lean], [s * 0.88 * w, 1.85, z + lean], [s * 0.6, 2.5, z + 0.02], [s * 0.26, y - 0.2, z], [s * 0.05, y - 0.02, z]];
}
const at = (path, t) => { const p = new THREE.CatmullRomCurve3(path.map((a) => new THREE.Vector3(a[0], a[1], a[2])), false, 'centripetal').getPointAt(t); return [p.x, p.y, p.z]; };
// a spur of bone: thick where it grows, thinning to a blunt tip
const spur = (path, r, radial, nseg = 8) => sweep(path, (t) => r * (0.12 + 0.88 * Math.pow(1 - t, 0.8)), { radial, nseg, cap: true, q: 1 });
const SPREAD = 0.6;                                       // a pair straddles its pillar: this far before and behind its middle

// between the two ribs of a pair, wrapped round the hall's own pillar (a metre square, its face half a metre from the lane's
// middle): overlapping black lames, each a pointed scute whose lip rides over the one below. Nothing of them nearer the lane
// than FACE: the ribs bow out, and what a woman has to pass is the pillar's own metre
const FACE = 0.478;
function lames(s, z, L, i, n, half) {
  const V = (a) => new THREE.Vector3(a[0], a[1], a[2]), pos = [], uv = [], idx = [], top = 2.42, h = top / n, m = half.length;
  const C = [SPREAD, -SPREAD].map((d) => new THREE.CatmullRomCurve3(ribPath(s, z + d, L, i * 2 + (d > 0 ? 1 : 0)).map(V), false, 'centripetal')), P = new THREE.Vector3();
  const ribX = (c, y) => { let a = 0, b = 1; for (let k = 0; k < 14; k++) { const t = (a + b) / 2; c.getPoint(t, P); if (P.y < y) a = t; else b = t; } return Math.abs(P.x) - 0.03; };
  for (let j = 0; j < n; j++) for (let r = 0; r < 3; r++) {
    const f = [0, 0.16, 1.22][r], off = [0.004, 0, 0.018][r];           // (the lip, the swell over it, the edge tucked under the next)
    for (let c = 0; c < m * 2 - 1; c++) {
      const back = c >= m, e = half[back ? m * 2 - 2 - c : c], y0 = Math.max(0.015, (j + f) * h - (r < 2 ? 0.13 * (1 - Math.abs(e[1]) / 0.6) : 0)), y = Math.min(top + 0.05, y0);
      const x = e[0] === 0 ? Math.max(FACE + 0.05, ribX(C[back ? 1 : 0], y)) : FACE + e[0] - 0.001 + off * (e[0] > 0.05 ? 3 : 1);
      pos.push(s * x, y, z + (back ? -e[1] : e[1])); uv.push(c / (m * 2 - 2) * 1.4, (j + f) * h);
    }
  }
  const w = m * 2 - 1;
  for (let j = 0; j < n; j++) for (let r = 0; r < 2; r++) for (let c = 0; c < w - 1; c++) {
    const a = (j * 3 + r) * w + c, b = a + w;
    if (s < 0) idx.push(a, a + 1, b, a + 1, b + 1, b); else idx.push(a, b, a + 1, a + 1, b, b + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}
// (half a lame's outline from the rib to the middle of the pillar's face: how far off FACE - 0: at the rib itself - and how far before the pillar's middle)
const HALF = [[0, 0.57], [0.1, 0.55], [0.008, 0.515], [0.001, 0]], HALF_FAR = [[0, 0.57], [0.012, 0.515], [0.001, 0]];

// ---- shapes the shaders move, or the frame does: made once for the kind (a name a lane), given to the manager's store
function tag(g, aT, aW) {                                 // (the wave's coordinates: metres along the lane, and how far a point gives)
  const n = g.attributes.position.count, T = new Float32Array(n), W = new Float32Array(n), P = g.attributes.position.array;
  for (let i = 0; i < n; i++) { T[i] = aT(P[i * 3 + 2]); W[i] = aW(P[i * 3 + 1]); }
  g.setAttribute('aT', new THREE.BufferAttribute(T, 1)); g.setAttribute('aW', new THREE.BufferAttribute(W, 1));
  return g;
}
function ribs(L, q) {
  const list = [];
  L.pil.forEach((p, i) => {
    const portal = i === 0 || i === L.pil.length - 1;
    for (const d of [-SPREAD, SPREAD]) for (const s of [-1, 1]) {
      const k = i * 2 + (d > 0 ? 1 : 0), heavy = portal && (i === 0) === (d > 0) ? 1.35 : 1 - 0.07 * (k % 3);
      list.push(ribBand(ribPath(s, -p + d, L, k), 0.125 * heavy, { q, segs: 4, maxSegs: 11, radial: 8, k: 0.5, keel: 0.34, keelSide: s, head: 1.15, tip: 0.62, twist: 0.5, up: [0, 0, 1], aK: k }));
    }
  });
  return tag(mergeX(list), (z) => -z, (y) => c01((y - 0.2) / 0.8));
}
// one scale of the floor: a black scute with a keel, its rear edge riding over the one behind it (points: x across, z along)
const SCUTE = [[-0.5, 0.42], [-0.3, 0.5], [0.3, 0.5], [0.5, 0.42], [0.42, -0.3], [0, -0.66], [-0.42, -0.3]];
function scales(z0, z1, q) {
  const pos = [], uv = [], idx = [], W = 0.335, far = q < 0.7;
  const rows = Math.ceil((z0 - z1) / PITCH);
  for (let r = 0; r <= rows; r++) {
    const z = z0 - r * PITCH;
    for (let c = -1; c <= 1; c++) {
      const b = pos.length / 3, cx = c * W;
      SCUTE.forEach((p, i) => {
        const lip = p[1] < 0 ? -0.004 : -0.02;                    // (the leading edge up, the trailing one under the next)
        pos.push(cx + p[0] * W * 0.97, FLOOR_Y + lip, z + p[1] * PITCH); uv.push(0.5 + p[0], 0.5 + p[1]);
      });
      pos.push(cx, FLOOR_Y + 0.006, z + 0.12 * PITCH, cx, FLOOR_Y + 0.003, z - 0.42 * PITCH); uv.push(0.5, 0.6, 0.5, 0.1);
      const T = [[0, 1, 7], [1, 2, 7], [2, 3, 7], [3, 4, 7], [4, 8, 7], [4, 5, 8], [5, 6, 8], [6, 7, 8], [6, 0, 7]];
      for (const t of T) idx.push(b + t[0], b + t[1], b + t[2]);
    }
    if (far) r++;
  }
  // (each face its own points: a scale is a hard, faceted thing that catches the light of the arches as it passes)
  const g0 = new THREE.BufferGeometry();
  g0.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g0.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g0.setIndex(idx);
  const g = g0.toNonIndexed(); g0.dispose(); g.computeVertexNormals();
  return g;
}
const NOZ = (p, s, L) => { const y = spineY(-p, L); return [[s * 0.05, y - 0.06, -p], [s * 0.3, y - 0.12, -p + 0.04], [s * 0.47, y - 0.42, -p + 0.03], [s * 0.4, y - 0.74, -p]]; };
const nozEnd = (p, s, L) => [s * 0.385, spineY(-p, L) - 0.79, -p];
const NOZ_DIR = 0.36;                                     // (a throat hangs, turned this far in toward the lane)
const corePath = (p, s, L) => { const y = spineY(-p, L); return [[s * 0.44, 1.93, -p], [s * 0.435, 2.14, -p], [s * 0.38, 2.45, -p], [s * 0.24, y - 0.38, -p]]; };
function shapes(g, short) {
  const L = laneOf(short), K = short ? 'S' : 'L', e = ends(L);
  if (g['lavRibs' + K]) return;
  g['lavRibs' + K] = ribs(L, 1);
  g['lavScales' + K] = scales(0.34, 0.05 - endOf(L), 1);
  // the webs: old skin between the two ribs of a pair, high up, where the pair closes over the lane
  const webs = [];
  L.pil.forEach((p, i) => { for (const s of [-1, 1]) {
    const cut = (d) => { const rp = ribPath(s, -p + d, L, i * 2 + (d > 0 ? 1 : 0)), o = []; for (let j = 0; j <= 5; j++) o.push(at(rp, 0.62 + 0.35 * j / 5)); return o; };
    webs.push(webbing(cut(SPREAD), cut(-SPREAD), { nu: 5, nv: 4, sag: 0.1, sagDir: [s * 0.5, 0.86, 0], ties: 2, flip: s > 0, aK: i }));
  } });
  g['lavWebs' + K] = mergeX(webs);
  // the cores: a coal-bright cord inside each warm arch, on either side
  const cores = [];
  for (let i = L.vap; i < L.pil.length; i++) for (const s of [-1, 1]) cores.push(sweep(corePath(L.pil[i], s, L), (t) => 0.036 - 0.018 * Math.abs(2 * t - 1), { radial: 5, nseg: 6, cap: true }));
  g['lavCores' + K] = mergeX(cores);
  // the light deep in the throats
  const deep = [];
  for (let i = 0; i < L.vap; i++) for (const s of [-1, 1]) { const a = nozEnd(L.pil[i], s, L), d = new THREE.CircleGeometry(0.062, 9); d.rotateX(Math.PI / 2); d.rotateZ(-s * NOZ_DIR); d.translate(a[0] + s * 0.012, a[1] + 0.05, a[2]); deep.push(d); }
  g['lavDeep' + K] = mergeX(deep);
  if (g.lavLoop) return;
  g.lavJam = jammed();
  // a loop: two leaves of sinew-bound cartilage that lie round a wrist; a slider: a small vertebra riding the rail
  g.lavLoop = mergeX([sweep(pathArc([0, 0, 0], 0.052, 0, TAU, 14), 0.0095, { closed: true, radial: 4, nseg: 12 }), boneKnot([0, 0, -0.056], 0.016, { q: 0.4, seed: 3 })]);
  g.lavSlider = mergeX([sweep(pathArc([0, 0, 0], 0.046, 0, TAU, 12, 'z'), 0.015, { closed: true, radial: 4, nseg: 8 }), boneKnot([0, -0.062, 0], 0.024, { q: 0.4, seed: 8 })]);
}

// the scale that will not lie down: the same scute, a hand's thickness of it, hinged at its leading edge (the origin), and the
// shard of chitin wedged under it
function jammed() {
  const W = 0.335 * 0.97, n = SCUTE.length, up = [], dn = [], tri = [];
  for (const p of SCUTE) { const z = (p[1] + 0.66) * PITCH; up.push([p[0] * W, 0.012, z]); dn.push([p[0] * W, -0.012, z]); }
  const c = [0, 0.024, 0.66 * PITCH], d = [0, -0.014, 0.66 * PITCH];
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; tri.push(up[i], up[j], c, dn[j], dn[i], d, up[j], up[i], dn[i], up[j], dn[i], dn[j]); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(tri.flat(), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(tri.flatMap((a) => [a[0] / W + 0.5, a[2] / PITCH]), 2)); g.computeVertexNormals();
  const shard = spur([[0.17, -0.05, 0.36], [0.05, -0.07, 0.3], [-0.09, -0.045, 0.21]], 0.034, 5, 3).toNonIndexed();
  return mergeX([g, shard]);
}
const JAM_AT = [0.3, FLOOR_Y + 0.016, -0.06], JAM_TILT = 0.46;          // (by the entry, where the hook that frees it reaches: service.unjam)

const WANT = new Float64Array(4);
// how far along the floor has come now (between two pushes it runs on by its own pace)
const floorD = (dev) => (dev.vis && dev.vis.s ? dev.vis.s.d : num(dev.st.d));
const num = (v) => (typeof v === 'number' && v - v === 0 ? v : 0);
function alongOf(dev, s) { const o = dev.st.o, z = Array.isArray(o) ? o[s] : undefined; return typeof z === 'number' && z > -90 ? floorD(dev) - z : FREE; }
const isShort = (dev) => !!(dev.g && dev.g.var === 'short');

const LEVER = { long: [1.03, 0.85, -0.82], short: [1.72, 0.86, -0.6] };
const hands = (lv) => ({ put: ['guide', [0.3, 1.0, 0.75]], service: ['reach_up', [0.72, 1.9, -1.4]], unjam: ['low', [0.5, 0.16, 0.42], 'hook'], restart: ['lever', lv], _: ['tend', lv] });

const KIND = {
  tier: 'hero',
  at: [0, 1.4, -10],
  atOf(dev, out, D) { if (D) D._toWorld(dev, out.set(0, 1.4, isShort(dev) ? -4 : -10)); },
  origin: [0, 0, 0.5],                                    // (tile.g.ax: the middle of the four places beside the entry)
  far: true,
  variant: (dev) => (isShort(dev) ? 'short' : ''),
  lod: { build: 96, full: 56 },
  seats: [[-1.1, 0, 0, 0], [1.1, 0, 0, 0], [-1.1, 0, 1, 0], [1.1, 0, 1, 0]], pose: 'lavage',
  standin: { on: 'walk', off: 'watch', night: 'walk', mix: [['endure', 0.25], ['talk', 0.1]] },
  carried: true,
  // where a walker is this frame: the server's own formula at the metre the floor has brought her to
  slotFrame(D, dev, s, out) {
    laneAt(isShort(dev), s, alongOf(dev, s), WANT);
    out.p.set(WANT[0], WANT[3], -WANT[1]);
    if (D && D._toWorld) D._toWorld(dev, out.p);
    out.yaw = num(dev.yaw) + WANT[2];
  },
  demo: { st: { d: 15.6, v: 0.5, o: [0, 4.4, 11.4, 15], vap: 1, ht: 0.9, vw: 0, jam: 0, n: 4 }, st2: { d: 12.6, v: 0, o: [0, 6.2, 9.6, -99], vap: 0, ht: 0.3, vw: 0, jam: 1, n: 3 }, occ: 4 },
  reads: ['d', 'v', 'o', 'vap', 'ht', 'vw', 'jam', 'n'],
  budget: { draws: 13, drawsFar: 4, tris: 30000 },
  view: [1.4, 10, 0.1, 2.75, 0.3], detail: [0, 1.75, -7.4, 2.5, 0.1, 0.02], cam: [6, 2.2, -0.12],
  beacons: [[0, 2.4, -5, 2, 'glow', (d) => (0.25 + 0.75 * c01(d.st.vap)) * d.glowK], [0, 2.4, -13, 2, WARM, (d) => (isShort(d) ? 0 : 0.25 + 0.75 * c01(d.st.ht)) * d.glowK],
    [0, 2.4, -7, 1.6, WARM, (d) => (isShort(d) ? 0.25 + 0.75 * c01(d.st.ht) : 0) * d.glowK]],
  pick: [[-1.1, 0, -7.7, 1.1, 3.3, 0.6]],
  // the hive's hands: only ever on the machine, at the entry and between the first arches
  service: hands(LEVER.long),
  layoutOf: (dev) => (isShort(dev) ? { service: hands(LEVER.short) } : {}),
  sound: { r: 22, fn: 'lavage' },

  parts(q, variant) {
    const L = laneOf(variant === 'short'), far = q < 0.7, bone = [], chitin = [], glow = [], n = L.pil.length, e = ends(L), qk = far ? q : 0.6;
    const last = lastOf(L), exit = -endOf(L);
    // the spine: one, from the first portal to the last, thick over the vapour arches, thinning to the end
    const line = []; for (let i = 0; i <= 10; i++) { const z = e[0] + (e[1] - e[0]) * i / 10; line.push([0, spineY(z, L) + 0.03, z]); }
    if (far) bone.push(sweep(line, (t) => 0.12 - 0.04 * t, { radial: 5, nseg: 12, q: 1 }));
    else {
      bone.push(vertebralArch(line, { q: 0.35, pitch: 0.54, scale: (t) => 1.24 - 0.36 * t, vert: { r: 0.105, h: 0.19, proc: 0.19, trans: 0.15 }, back: [0, 1, 0] }));
      chitin.push(sweep(line, (t) => 0.085 - 0.03 * t, { radial: 6, nseg: 18 }));
    }
    // its two ends: a crest thrown forward over the entry, a long tail curling down past the last arch and back into the spine's
    // own ligament (no end hangs in the air)
    const h0 = line[0], h1 = line[10];
    bone.push(boneKnot([0, h0[1], h0[2] + 0.02], 0.17, { q: qk, seed: 4, sx: 1.2 }), boneKnot([0, h1[1], h1[2] - 0.02], 0.13, { q: qk, seed: 9 }));
    for (const [dx, up, out, r] of [[0, 0.52, 0.5, 0.075], [-0.24, 0.3, 0.42, 0.05], [0.22, 0.36, 0.3, 0.05]])
      if (!far || dx === 0) bone.push(spur([[dx * 0.3, h0[1] + 0.02, h0[2] + 0.04], [dx, h0[1] + up * 0.35, h0[2] + out * 0.75], [dx * 1.5, h0[1] + up, h0[2] + out]], r, far ? 4 : 7));
    // the rail the loops run on: out of the spine at the entry, under it all the way, back up into it at the end
    const rail = [[0.03, h0[1] - 0.08, h0[2] - 0.1], [RAIL_X, RAIL_Y + 0.16, h0[2] + 0.18], [RAIL_X, RAIL_Y, h0[2] - 0.12]];
    for (let i = 1; i < 6; i++) rail.push([RAIL_X, RAIL_Y, h0[2] + (h1[2] - h0[2]) * i / 6]);
    rail.push([RAIL_X, RAIL_Y, h1[2] + 0.12], [RAIL_X, RAIL_Y + 0.14, h1[2] - 0.16], [0.03, h1[1] - 0.06, h1[2] + 0.06]);
    chitin.push(sweep(rail, 0.021, { radial: far ? 4 : 5, nseg: far ? 14 : 34, q: 1, knot: far ? 0 : 0.5 }));
    L.pil.forEach((p, i) => {
      const z = -p, y = spineY(z, L);
      if (far) {
        for (const s of [-1, 1]) for (const d of [-SPREAD, SPREAD]) bone.push(ribBand(ribPath(s, z + d, L, i * 2 + (d > 0 ? 1 : 0)), 0.14, { q: 0.4, segs: 3, radial: 4, k: 0.5, up: [0, 0, 1], tip: 0.95 }));
        for (const s of [-1, 1]) {
          chitin.push(lames(s, z, L, i, 3, HALF_FAR));
          const cut = (d) => [0.62, 0.8, 0.96].map((t) => at(ribPath(s, z + d, L, i * 2 + (d > 0 ? 1 : 0)), t));
          chitin.push(webbing(cut(SPREAD), cut(-SPREAD), { q: 1, nu: 3, nv: 2, sag: 0.1, sagDir: [s * 0.5, 0.86, 0], flip: s > 0 }));
          if (i < L.vap) { const c = NOZ(p, s, L), e = nozEnd(p, s, L); chitin.push(sweep([c[0], c[1], c[2], e], (t) => 0.06 + 0.045 * Math.pow(t, 6), { radial: 4, nseg: 5, q: 1, cap: true })); }
        }
        return;
      }
      bone.push(sweep([[0.02, y - 0.05, z + 0.26], [RAIL_X + 0.03, (y + RAIL_Y) / 2, z + 0.24], [RAIL_X, RAIL_Y + 0.01, z + 0.2]], (t) => 0.016 + 0.05 * Math.pow(Math.abs(2 * t - 1), 4) * (t < 0.5 ? 1 : 0.4), { radial: 5, nseg: 7, q: 1 }));
      for (const d of [-SPREAD, SPREAD]) for (const s of [-1, 1]) {
        const k = i * 2 + (d > 0 ? 1 : 0), rp = ribPath(s, z + d, L, k);
        // where a rib roots in the floor: black chitin gripping it, never a peg
        if ((k + (s > 0 ? 1 : 0)) % 2 === 0 || i === 0) chitin.push(rootFlare([rp[0][0], 0, rp[0][2]], [0, 1, 0], 0.085, { q: 0.62, seed: 30 + k * 2 + s, spread: 1.9, h: 0.3, roots: 3, nv: 4, seg: 8 }));
        else chitin.push(rootFlare([rp[0][0], 0, rp[0][2]], [0, 1, 0], 0.085, { q: 0.45, seed: 30 + k, spread: 1.8, h: 0.24, nv: 4, seg: 8 }));
      }
      // round the pillar's face: the lames, and the claws of bone that hold them, out of either rib, never the same on both sides
      for (const s of [-1, 1]) {
        chitin.push(lames(s, z, L, i, 6, HALF));
        for (const [d, t] of s < 0 ? [[1, 0.26], [-1, 0.47]] : [[-1, 0.33], [1, 0.55]]) {
          const a = at(ribPath(s, z + d * SPREAD, L, i * 2 + (d > 0 ? 1 : 0)), t), y = a[1];
          bone.push(sweep([a, [s * 0.56, y + 0.05, z + d * 0.575], [s * 0.492, y + 0.075, z + d * 0.46], [s * 0.488, y + 0.05, z + d * 0.28], [s * 0.492, y - 0.02, z + d * 0.08]], (u) => 0.042 * Math.pow(1 - u, 0.75) + 0.004, { radial: 4, nseg: 5, q: 1, cap: true }));
        }
      }
      if (i < L.vap) for (const s of [-1, 1]) {
        // a throat: a ribbed neck out of the spine, opening downward in a crown of ten small teeth
        const c = conduit(NOZ(p, s, L), 0.05, { q: 0.3, collarEvery: 0, ribs: 5, flare: [0.5, 0.2], seed: 3 + i, flutes: 0 });
        chitin.push(c.sheath); if (c.collars) bone.push(c.collars);
        const a = nozEnd(p, s, L), turn = new THREE.Matrix4().makeRotationZ(-s * NOZ_DIR).setPosition(a[0], a[1], a[2]);
        chitin.push(latheX([[0.056, 0.09], [0.075, 0.05], [0.1, 0.0], [0.094, -0.02], [0.07, 0.02], [0.05, 0.06]], { seg: 8, q: 1 }).applyMatrix4(turn));
        bone.push(mergeX(around(6, (j) => spur([[0.088, 0.0, 0], [0.082, -0.03, 0], [0.05, -0.05 - 0.008 * (j % 3), 0]], 0.02, 3, 2))).applyMatrix4(turn));
      } else for (const s of [-1, 1]) {
        // a warm arch: the cage its core burns in
        const cp = corePath(p, s, L);
        bone.push(boneKnot(cp[0], 0.05, { q: 0.4, seed: 40 + i }), sweep([[cp[3][0], cp[3][1] - 0.02, z], [s * 0.14, y - 0.2, z], [s * 0.04, y - 0.05, z]], (t) => 0.034 - 0.02 * Math.sin(Math.PI * t), { radial: 5, nseg: 5, q: 1, cap: true }));
        for (let j = 0; j < 3; j++) { const c = at(cp, 0.22 + j * 0.27); chitin.push(sweep([[c[0] + s * 0.03, c[1] - 0.02, z - 0.13], [c[0] - s * 0.05, c[1], z], [c[0] + s * 0.03, c[1] + 0.02, z + 0.13]], 0.011, { radial: 3, nseg: 4, q: 1, cap: true })); }
      }
    });
    // the floor's banks: two low, plated flanks the scales run between, open at the entry where they step on and past the last arch where
    // they step aside
    const b0 = L === SHORT ? -0.42 : -0.62;
    for (const s of [-1, 1]) {
      const bank = []; for (let i = 0; i <= 8; i++) bank.push([s * (0.565 + 0.012 * Math.sin(i * 2.3)), 0.036, b0 + (-(last + 1.0) - b0) * i / 8]);
      chitin.push(carapace(bank, 0.062, { q: far ? 0.3 : 0.5, n: far ? 6 : Math.round(last * 0.75), radial: 7, flare: 0.3, overlap: 0.2 }), boneKnot(bank[8], 0.075, { q: 0.4, seed: 70 + s }), boneKnot(bank[0], 0.075, { q: 0.4, seed: 72 + s }));
      glow.push(sweep([[s * 0.507, 0.088, b0], [s * 0.509, 0.088, -last / 2], [s * 0.507, 0.088, -(last + 0.85)]], far ? 0.01 : 0.006, { radial: 3, nseg: far ? 2 : 8, q: 1 }));
    }
    // the bed under the scales, and the two lips they come out of and go under
    chitin.push(new THREE.BoxGeometry(1.02, 0.03, 0.5 - exit).translate(0, 0.016, (0.5 + exit) / 2));
    if (far) chitin.push(new THREE.BoxGeometry(1.0, 0.03, 0.4 - exit).translate(0, 0.04, (0.4 + exit) / 2));
    for (const [z, r] of [[0.42, 0.05], [exit + 0.02, 0.05]]) {
      chitin.push(carapace([[-0.455, 0.035, z], [-0.2, 0.042, z + 0.02], [0.2, 0.042, z + 0.02], [0.455, 0.035, z]], r, { q: far ? 0.3 : 0.6, n: 7, radial: 8, flare: 0.2 }));
      bone.push(boneKnot([-0.465, 0.03, z], 0.05, { q: 0.4, seed: 81 }), boneKnot([0.465, 0.03, z], 0.05, { q: 0.4, seed: 82 }));
    }
    // the entry's lever, on her right, clear of every way onto the floor (the hands that start it): out of the bank before the
    // first arch; on the short lane, whose pillar stands at the entry, out of the first rib's root and round the pillar's corner
    if (!far) {
      const lv = L === SHORT ? [[0.8, 0.05, -0.42], [1.2, 0.08, -0.45], [1.56, 0.09, -0.48], [1.74, 0.34, -0.62], [1.69, 0.62, -0.66], LEVER.short]
        : [[0.6, 0.05, -0.98], [0.82, 0.16, -0.95], [0.93, 0.42, -0.88], [0.96, 0.66, -0.92], LEVER.long];
      bone.push(sweep(lv, (t) => 0.056 - 0.03 * t, { radial: 6, nseg: 10, q: 1, knot: 0.2 }), boneKnot(lv[lv.length - 1], 0.05, { q: 0.4, seed: 14 }));
      // two threads of the hive's light under the spine, the length of the lane
      for (const s of [-1, 1]) glow.push(sweep(line.map((a, i) => [s * (0.07 + 0.012 * Math.sin(i * 1.9)), a[1] - 0.1, a[2]]), 0.009, { radial: 3, nseg: 14, q: 1 }));
    } else glow.push(sweep(line.map((a) => [0, a[1] - 0.12, a[2]]), 0.014, { radial: 3, nseg: 8, q: 1 }));
    const base = { bone, chitin };
    if (glow.length) base.glow = glow;
    return { base };
  },

  build(D, dev, v) {
    const S = D.S, short = isShort(dev), K = short ? 'S' : 'L', L = laneOf(short), near = D._nearGroup(v, v.grp);
    shapes(S.g, short);
    v.lane = L;
    // (the arches light their own ribs and the scales under them: a light level of their own, never under the hall's)
    v.ribDv = { uLL: dev.u.uLL.clone(), uGlowC: dev.u.uGlowC, uGlowI: 0.2, uBT: 0, uBT2: -9, uBA: 0.001, uBW: 1.3 };
    D._mesh(S.g['lavRibs' + K], S.m.mv('bone', 'PERI'), v.ribDv, near);
    v.floor = new THREE.Group(); near.add(v.floor);
    D._mesh(S.g['lavScales' + K], S.m.chitin, v.ribDv, v.floor);
    v.jamDv = { uLL: new THREE.Vector3(1, 0.75, 1), uGlowC: dev.u.uGlowC, uGlowI: 0.001 };          // (what is wrong shows by night too)
    v.jam = D._mesh(S.g.lavJam, S.m.chitin, v.jamDv, near); v.jam.matrixAutoUpdate = false; v.jam.matrix.setPosition(JAM_AT[0], JAM_AT[1], JAM_AT[2]); v.jam.visible = false;
    v.webDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.13, 0.1, 0.075), uAlpha: 0.8, uVeinC: rawCol(0.42, 0.16, 0.1), uVein: 0.7, uInnerC: rawCol(1, 0.55, 0.25), uInner: 0, uSeed: dev.seed % 13, uPh: 0, uAmp: 0.01, uK: 2 });
    D._mesh(S.g['lavWebs' + K], S.m.mv('membF', 'BREATHE'), v.webDv, near).renderOrder = 9;
    v.coreDv = { uColor: rawCol(1, 0.2, 0.03), uI: 0 };
    D._mesh(S.g['lavCores' + K], S.m.glow, v.coreDv, v.grp).renderOrder = 10;
    v.deepDv = { uColor: rawCol(0.81, 0.91, 0.85), uI: 0 };
    D._mesh(S.g['lavDeep' + K], S.m.glow, v.deepDv, near).renderOrder = 10;
    // the haze: PUFFS small ones out of each throat, close together at its mouth, widening and thinning out as they sink
    v.puffs = L.vap * 2 * PUFFS;
    v.hazeDv = { uColor: rawCol(0.81, 0.91, 0.85), uI: 0 };
    v.haze = D._inst(S.g.quad, S.m.haze, v.hazeDv, v.puffs, near, true); v.haze.renderOrder = 11;
    // the loops (world space: they follow her wrists): cords, the bands themselves, the sliders on the rail
    v.cords = D._flex(4, 7, 4, S.m.sinew, dev.u, v.att);
    v.loops = D._inst(S.g.lavLoop, S.m.cart, dev.u, 4, v.att);
    v.slid = D._inst(S.g.lavSlider, S.m.bone, dev.u, 4, v.att);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.M = new THREE.Matrix4(); v.Q = new THREE.Quaternion(); v.one = new THREE.Vector3(1, 1, 1);
    v.qY = new THREE.Quaternion().setFromAxisAngle(UP, dev.yaw);
    v.off = Float64Array.from([0, 1, 2, 3], (i) => offOf(short, i));          // (kept: worked out each frame it would be a new number)
    v.p = new Float64Array(4).fill(FREE); v.x = new Float64Array(16);
    v.py = Float64Array.from(L.pil, (p) => spineY(-p, L) - 0.86); v.pz = Float64Array.from(L.pil, (p) => -p);
    v.under = new Float64Array(L.vap).fill(1e-4);           // (how surely somebody is under each vapour arch)
    v.haze.instanceColor.array.fill(0);
    v.w = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
    v.wOn = new Float64Array(4);
    v.hue = ''; v.vw = -1; v.arch = -1;          // (the colour of the vapour's light: the Looks' and st.vw's)
    v.s = { d: num(dev.st.d) + 1e-7, base: num(dev.st.d) + 1e-7, since: 0.0001, pace: 0.0001, vap: 0.0001, ht: 0.0001, wave: 0.0001, go: 0.0001, jam: 0.0001, arch: 1.0001, puff: 0.0001, kick: 0.0001, strain: 0.0001, heard: 0.0001 };
    v.live = 1.0001;
    v.st = null;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, L = v.lane, jam = c01(st.jam);
    // (switched off, or no power at all: everything comes to rest and the lights sink to a quarter; an absent `on` is on)
    const live = st.on !== false ? c01(dev.pw * 5) : 0, run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK;
    v.live = live;
    // 1. the floor: what the server last said it has carried, run on by its pace; a small difference is taken up unseen
    if (v.st !== st) { v.st = st; s.base = num(st.d); s.since = 0; }
    s.since += dt;
    const pace = num(st.v) * live, want = s.base + pace * Math.min(6, s.since);
    if (want < s.d - 3 || want > s.d + 6) s.d = want;
    else if (want >= s.d) s.d += Math.min(want - s.d, dt * (pace + 0.6));
    else if (pace <= 0) s.d += Math.max(want - s.d, -dt * 0.3);
    s.pace += (pace - s.pace) * (1 - Math.exp(-dt * 5));
    // 2. the breath: a wave from the entry to the last arch every four seconds; the arches' strength never jumps
    // (standing still it all but stops with the floor; jammed, it holds its breath)
    const go = jam > 0.5 ? 0 : pace > 0.02 ? 1 : 0.3 * live;
    s.go += (go - s.go) * (1 - Math.exp(-dt * 1.4));
    s.vap += (c01(st.vap) * (jam > 0.5 ? 0.25 : 1) * run - s.vap) * (1 - Math.exp(-dt * 0.8));
    s.ht += (c01(st.ht) * run - s.ht) * (1 - Math.exp(-dt * 0.8));
    s.kick *= Math.exp(-dt * 4);
    s.wave += dt / 4 * s.go;
    if (s.wave > 1) s.wave -= 1;
    const len = L.pil[L.pil.length - 1] + 5;
    v.ribDv.uBT = -2 + s.wave * len; v.ribDv.uBT2 = v.ribDv.uBT - len;
    v.ribDv.uBA = (0.012 + 0.03 * s.vap) * (0.15 + 0.85 * s.go);
    const rl = v.ribDv.uLL, ul = dev.u.uLL, own = (0.4 + 0.4 * (s.vap > s.ht ? s.vap : s.ht)) * lit, dl = (ul.y > own ? ul.y : own) - rl.y;
    rl.x = ul.x; rl.z = ul.z; rl.y += dl > 0.1 ? 0.1 : dl < -0.1 ? -0.1 : dl;
    v.ribDv.uGlowI += glowStep(dev.u.uGlowI * (0.25 + 0.75 * live) - v.ribDv.uGlowI);
    v.jamDv.uGlowI += glowStep(1.2 * lit * jam - v.jamDv.uGlowI);
    v.jamDv.uLL.x = ul.x; v.jamDv.uLL.z = ul.z; v.jamDv.uLL.y = rl.y > 1.6 * lit ? rl.y : 1.6 * lit;
    if (live > 0) pulseStep(dev, 0.2, f);
    const slow = 0.85 + 0.15 * Math.sin(dev.ph), quick = 0.8 + 0.2 * Math.sin(dev.ph * 1.25);
    v.webDv.uPh = dev.ph; v.webDv.uAmp = (0.008 + 0.022 * s.vap) * (0.2 + 0.8 * s.go);
    tint(dev, v);
    const arch = v.s.arch;
    v.webDv.uInner += glowStep(0.25 * s.ht * arch * lit - v.webDv.uInner);
    v.coreDv.uI += glowStep((0.15 + 1.5 * s.ht) * slow * arch * lit - v.coreDv.uI);
    v.deepDv.uI += glowStep((0.08 + 1.3 * s.vap) * quick * arch * lit - v.deepDv.uI);
    walkers(dev, v);
    if (!f.full) return;
    // 3. the scales: one pitch, over and over (jammed, they strain against whatever holds them)
    const strain = jam > 0.5 ? run * Math.sin(f.t * 27) : 0;
    v.floor.position.z = -(s.d % PITCH) - 0.012 * s.kick + 0.004 * strain;
    s.jam += ((jam > 0.5 ? 1 : 0) - s.jam) * (1 - Math.exp(-dt * 6));
    v.jam.visible = s.jam > 0.02;
    if (v.jam.visible) {
      const a = -(JAM_TILT + 0.03 * strain) * s.jam, m = v.jam.matrix.elements;          // (its hinge written straight into the matrix: rotation.x makes numbers)
      m[5] = m[10] = Math.cos(a); m[6] = Math.sin(a); m[9] = -m[6];
      v.jam.matrixWorldNeedsUpdate = true;
    }
    // 4. the haze under the throats, 5. the loops
    v.hazeDv.uI += glowStep(HAZE_MAX * s.vap * dev.look.hazeK - v.hazeDv.uI);
    v.haze.visible = v.hazeDv.uI > 0.002;
    if (v.live > 0) s.puff = (s.puff + dt * 0.25 * (0.4 + 0.6 * s.go) * v.live) % 1;
    if (v.haze.visible) puffs(D, dev, v, f);
    loops(D, dev, v, f, jam > 0.5 || s.pace < 0.05);
  },

  // what her pose follows: her steps, the breath of the arch she is under, whether the loop has her
  hx(D, dev, v, s, out) {
    const X = v.x, j = s * 4;
    out.on = X[j]; out.sp = X[j + 1]; out.u = X[j + 2]; out.w = X[j + 3];
  },

  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_jam') v.s.kick = 1; },
};
// the vapour's light: the Looks' hue, drawn toward amber as a hand on the dial makes the vapour warmer (only when either changes)
export function tint(dev, v) {
  const h = dev.cfg && typeof dev.cfg.hue === 'string' && /^#[0-9a-f]{6}$/i.test(dev.cfg.hue) ? dev.cfg.hue : HUE, w = c01(dev.st.vw), a = dev.cfg && typeof dev.cfg.arch === 'number' ? dev.cfg.arch : ARCH;
  if (a !== v.arch) { v.arch = a; v.s.arch = c01(a) / ARCH; }           // (the glow of the arches, against its usual)
  if (h === v.hue && w === v.vw) return;
  v.hue = h; v.vw = w;
  const n = parseInt(h.slice(1), 16), k = 0.75 * w, r = ((n >> 16) & 255) / 255, g = ((n >> 8) & 255) / 255, b = (n & 255) / 255;
  v.deepDv.uColor.r = v.hazeDv.uColor.r = r + (1 - r) * k; v.deepDv.uColor.g = v.hazeDv.uColor.g = g + (0.62 - g) * k; v.deepDv.uColor.b = v.hazeDv.uColor.b = b + (0.3 - b) * k;
}
// what each walker's pose is told (v.x: on, sp, u, w a place) and how far along she is (v.p)
function walkers(dev, v) {
  const L = v.lane, P = v.p, X = v.x, s = v.s, o = dev.st.o, n = L.pil.length, short = L === SHORT, a = L.pil[0] - 1.3, b = L.pil[L.vap - 1] + 1, c = L.pil[n - 1] + 1;
  for (let i = 0; i < 4; i++) {
    const z = Array.isArray(o) ? o[i] : -99, p = z > -90 ? s.d - z : FREE, j = i * 4, off = v.off[i], on = p >= 0 && p <= off;
    P[i] = p;
    let e = (p - a) / 0.8, g = (b + 0.2 - p) / 0.8, h = (p - b) / 0.8, k = (c + 0.6 - p) / 0.8;
    e = e < 0 ? 0 : e > 1 ? 1 : e; g = g < 0 ? 0 : g > 1 ? 1 : g; h = h < 0 ? 0 : h > 1 ? 1 : h; k = k < 0 ? 0 : k > 1 ? 1 : k;
    X[j] = on ? 1 : 0; X[j + 1] = s.pace < 0.03 ? 0 : on ? 0.5 * s.pace : p > -1.2 && p < off + ASIDE ? s.pace * (p > 0 ? 0.9 : short ? 1.5 : 1.1) : 0; X[j + 2] = s.vap * e * g; X[j + 3] = s.ht * h * k;
  }
}
// the puffs: each sinks four seconds, thick and narrow at the mouth, wide and thin over her head; thicker as the wave passes its arch, and
// thickest while somebody walks under it: arch after arch breathes on her as she comes
const PUFFS = 14;
function puffs(D, dev, v, f) {
  const M = v.M.elements, n = v.puffs, a = v.haze.instanceColor.array, im = v.haze.instanceMatrix.array, len = lastOf(v.lane) + 5, drift = v.s.pace > 0.05 ? 0.35 : 0.1, T = v.s.puff;
  D._face(v.haze, v.grp, f.cam);
  M.fill(0); M[15] = 1;
  const q = v.haze.quaternion, x = q.x, y = q.y, z = q.z, w = q.w;
  const r0 = 1 - 2 * (y * y + z * z), r1 = 2 * (x * y + w * z), r2 = 2 * (x * z - w * y), r4 = 2 * (x * y - w * z), r5 = 1 - 2 * (x * x + z * z), r6 = 2 * (y * z + w * x);
  v.haze.quaternion.identity();
  for (let a = 0; a < v.lane.vap; a++) {
    let near = 0;
    for (let k = 0; k < 4; k++) { const e = 1.35 - Math.abs(v.p[k] + v.pz[a]); if (e > near) near = e; }
    v.under[a] += ((near > 1 ? 1 : near) - v.under[a]) * (1 - Math.exp(-f.dt * 3));
  }
  for (let i = 0; i < n; i++) {
    const j = i * 16, at = Math.floor(i / (2 * PUFFS)), u = (T + (i % PUFFS) / PUFFS + (i % 7) * 0.031) % 1, k = 0.24 + 0.5 * u, sd = i % (2 * PUFFS) < PUFFS ? -1 : 1;
    im[j] = r0 * k; im[j + 1] = r1 * k; im[j + 2] = r2 * k; im[j + 4] = r4 * k; im[j + 5] = r5 * k; im[j + 6] = r6 * k; im[j + 10] = 1; im[j + 15] = 1;
    im[j + 12] = sd * (0.36 - 0.2 * u); im[j + 13] = v.py[at] - 1.05 * u * (0.5 + 0.5 * u) - 0.1 * u; im[j + 14] = v.pz[at] - drift * u * u;
    const swell = 0.45 + 0.2 * Math.sin((v.s.wave * len + v.pz[at] - 2) * 0.9) + 0.35 * v.under[at];
    let d = (u < 0.12 ? u / 0.12 : (1 - u) / 0.88) * swell - a[i * 3];
    d = d > 0.1 ? 0.1 : d < -0.1 ? -0.1 : d;
    a[i * 3] += d; a[i * 3 + 1] += d; a[i * 3 + 2] += d;
  }
  v.haze.instanceMatrix.needsUpdate = true; v.haze.instanceColor.needsUpdate = true;
}
// the loops: round each walker's right wrist from her first scale to her last; a free one hangs at the rail's start
function loops(D, dev, v, f, slack) {
  const L = v.lane, last = lastOf(L), zA = -(L.pil[0] - 1.05), zB = -(last + 0.75), T = v.cords, W = v.wOn, P = v.p, glow = 0.22 * dev.glowK * Math.max(v.s.vap, v.s.ht);
  for (let i = 0; i < 4; i++) {
    const m = P[i] >= 0 && P[i] <= v.off[i] ? D._model(slotModel(f, i)) : null;
    const d = (m ? 1 : 0) - W[i], st = f.dt * 1.6;
    W[i] += d > st ? st : d < -st ? -st : d;
    const x = W[i], k = x * x * (3 - 2 * x);
    // the slider: over her, a little ahead; free ones wait one behind the other at the entry
    const zi = zA - 0.02 - i * 0.13;
    let zs = -P[i] - 0.3;
    zs = zs > zA ? zA : zs < zB ? zB : zs;
    v.a.x = RAIL_X; v.a.y = RAIL_Y; v.a.z = zi + (zs - zi) * k; D._toWorld(dev, v.a);
    v.b.x = RAIL_X + 0.02; v.b.y = RAIL_Y - 0.62 - 0.05 * i; v.b.z = zi + 0.03 * Math.sin(dev.ph + i); D._toWorld(dev, v.b);
    if (m) {
      const w = v.w[i];
      w.x = 0; w.y = -m.B.lowerArm + 1.9; w.z = 0; m.j.elbowR.localToWorld(w);
      D._worldQuat(m.j.elbowR, v.Q); D._raise(m, glow);
    } else v.Q.copy(v.qY);
    v.b.lerp(v.w[i], k);
    v.loops.setMatrixAt(i, v.M.compose(v.b, v.Q, v.one));
    v.slid.setMatrixAt(i, v.M.compose(v.a, v.qY, v.one));
    v.a.y -= 0.075;
    if (slack) T.set(i, v.a, v.b, 0.09, 0.0065); else T.set(i, v.a, v.b, 0.04, 0.0065);
  }
  v.loops.instanceMatrix.needsUpdate = true; v.slid.instanceMatrix.needsUpdate = true;
  T.commit();
}
const UP = new THREE.Vector3(0, 1, 0);
function slotModel(f, i) {
  for (let k = 0; k < f.occ.length; k++) { const e = f.occ[k], h = e && e.last && e.last.hold; if (h && Math.floor(num(h.s)) === i) return e; }
  return null;
}
export default KIND;

// ---- its voice: the drag of the scales over their bed, a dry breath out of the throats with the wave, a tick a scale
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), low = c.createOscillator(), lp = c.createBiquadFilter(), run = c.createGain();
    gain.gain.value = 1; run.gain.value = 0;
    low.type = 'triangle'; low.frequency.value = 37 + dev.seed % 4; lp.type = 'lowpass'; lp.frequency.value = 120;
    low.connect(lp); lp.connect(run); run.connect(gain); gain.connect(au.master);
    low.start();
    dev.snd = { gain, run, puffed: false, nodes: [low, lp, run, gain] };
  }
  const s = v ? v.s : null, t = c.currentTime;
  dev.snd.run.gain.setTargetAtTime(s ? 0.055 * k * c01(s.pace / 0.5) : 0, t, 0.3);
  if (!s) return;
  const e = au.vol.effects, breath = s.wave > 0.1 && s.wave < 0.5;
  if (breath && !dev.snd.puffed && s.vap > 0.05 && e > 0.01) au._burst(2100, 1.5, 0.03 * k * s.vap / e, 0.6, 'bandpass', 0.5);
  dev.snd.puffed = breath;
  const n = Math.floor(s.d / PITCH);
  if (n !== s.heard) { if (s.pace > 0.05 && e > 0.01 && Math.abs(n - s.heard) < 3) au._burst(1500 + 90 * (n % 3), 0.03, 0.018 * k / e, 7); s.heard = n; }
}
