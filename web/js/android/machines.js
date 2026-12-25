// What an android's world is littered with (sentient/androids/works.py): the recycler's bins, rails and heaps, with the very parts that are in them.  The
// machines that want somebody in them, the dock, the pod and the three stations are made in dev/; where everything stands is fixtures.js's.
//
// Made with the same kit as the androids (kit.js), in sixteenths of a block: a texel on them is a texel of the blocks round them.  The frame: x to its own
// right, y up from its floor, -z out of its front.
//
//   build(kind, {seed, items: the looks of what is in it, wear}) -> {geos: {base, parts}, h}      stand(kind, {built, ...}) -> {group, h, step(dt, {light, torch}), dispose()}
//   bake(groups) -> one geometry of everything in them: a bin of nine arms is one thing to draw
import * as THREE from 'three';
import { KIND, PAT, Kit, fin, seeded, strSeed, shadeHex, TAU, LOOK_PX } from './kit.js';
import { androidMaterial } from './mat.js';
import { loose } from './model.js';

export const U = 1 / 16;                       // metres to a unit
export const PX = LOOK_PX / U;                 // an android's pixel, in units

const paint = (h, o = {}) => fin(h, { k: KIND.paint, gloss: 0.28, ...o }), metal = (h = '#8e959d', o = {}) => fin(h, { k: KIND.chrome, gloss: 0.42, ...o }), cloth = (h, o = {}) => fin(h, { k: KIND.cloth, gloss: 0.08, ...o });
const rubber = (h = '#1d1f23') => fin(h, { k: KIND.rubber, gloss: 0.15 }), dark = paint('#2a2d32'), haz = (h = '#e0a81e', w = 2.2) => paint(h, { pat: [PAT.hazard, w, 0, 0] }), brass = metal('#c39a4c', { gloss: 0.6 }), WEAR = { limb_bin: [0.42, 0.7], limb_heap: [0.5, 0.8], body_stand: [0.2, 0.5] };      // (how worn they are where they stand)

// ------------------------------------------------------------------------------------------------- the bench it is made on
class Job {
  constructor(kind, o) { const [w0, w1] = WEAR[kind]; this.o = o; this.seed = o.seed || 1; this.r = seeded(this.seed * 31 + strSeed(kind)); this.K = new Kit({ wear: o.wear ?? w0 + this.r() * (w1 - w0), seed: this.seed }); this.things = []; this.h = 16; }
  pick(list) { return list[Math.floor(this.r() * list.length) % list.length]; }
  add(g) { this.things.push(g); }
  cable(pts, r = 0.32, hex = '#1d1f23') { this.K.tube(pts, r, rubber(hex), { seg: 6 }); return this; }
  say(str, x, y, z, w, hex, o = {}) { const n = Math.max(1, String(str).length * 4 - 1); this.K.text(str, x, y, z, Math.min(o.px || 0.42, w / n), paint(hex, { paint: 0.4 }), o); return this; }
}
// a tag on a string
function tag(J, x, y, z, len, word, hex = '#a83226') { const { K } = J; K.rod([x, y, z], [x + 0.15, y - len, z - 0.12], 0.05, cloth('#d8cdb0')); K.push(x + 0.15, y - len - 0.85, z - 0.16, 0.06, 0, (J.r() - 0.5) * 0.3); K.box(0, 0, 0, 2.7, 1.75, 0.1, cloth('#e6d9b8', { paint: 0.5 }), { ch: 0.02 }); K.disc(0, 0.62, -0.06, 0.16, dark, { n: 6, th: 0.05 }); K.text(word, 0, -0.16, -0.08, 0.2, paint(hex, { paint: 0 })); K.pop(); }

const M = {
  // ---------------------------------------------------------------- a bin: what was in it when it was filled is in it
  limb_bin(J) {
    const { K } = J, c = J.pick(['#7a5238', '#5d6a58', '#4f6270', '#8a6a2a']), p = paint(c, { pat: [PAT.rib, 2.4, 0.18, 0] }), f = paint(shadeHex(c, 0.72)), word = kindOf(J.o.items) || 'MIXED';
    K.box(0, 0.75, 0, 12.4, 0.8, 12.4, f); for (const a of [-1, 1]) K.box(a * 4.4, 0.4, 0, 2.4, 0.8, 13, dark); K.box(0, 1.5, 0, 12.8, 0.7, 12.8, metal('#5b5f64'));
    // four walls, wider at the mouth, and their rim
    for (const [ry, w] of [[0, 14.2], [Math.PI / 2, 14.2], [Math.PI, 14.2], [-Math.PI / 2, 14.2]]) { K.push(0, 0, 0, 0, ry, 0); K.box(0, 5.4, -6.75, w - 1, 7.6, 0.5, p, { r: [0.07, 0, 0], ch: 0.05 }); K.box(0, 9.4, -7.05, w + 0.7, 0.9, 1.0, f, { ch: 0.16 }); for (const a of [-1, 1]) K.box(a * 6.7, 5.3, -6.7, 0.9, 8.6, 0.9, f, { ch: 0.12, r: [0.07, 0, 0] }); K.pop(); }
    K.push(0, 6.1, -7.12, 0.07, 0, 0); K.box(0, 0, 0, 8.2, 2.7, 0.1, paint('#e6dcc2', { paint: 0.8 }), { ch: 0.02 }); K.text(word, 0, 0.1, -0.08, Math.min(0.44, 7.2 / (word.length * 4)), paint('#8a2a22', { paint: 0.5 })); K.pop(); K.box(0, 2.6, -6.7, 12.6, 0.9, 0.3, haz('#c89a24', 2), { ch: 0.03 });
    K.box(0, 2.2, 0, 11.6, 0.8, 11.6, paint('#241f1b', { paint: 1 })); bundle(J, 2.5, 3.1, 4.9, 9.4, 10);
  },

  // ---------------------------------------------------------------- a rail: a body, on a hook
  body_stand(J) {
    const { K } = J, s = metal('#7f868d'), y = paint('#d0a02a'); K.box(0, 0.5, 0, 2.4, 1, 13.6, dark, { ch: 0.2 }); K.box(0, 0.5, 0, 12.6, 1, 2.4, dark, { ch: 0.2 }); for (const [a, b] of [[6, 0], [-6, 0], [0, 6.4], [0, -6.4]]) { K.disc(a, 0.4, b, 0.7, rubber(), { r: [0, a ? 0 : Math.PI / 2, 0], th: 0.7, n: 8 }); }
    // (hung so that whatever is still on it clears the floor)
    const it = (J.o.items || [])[0], g = it ? place(it) : null; let lift = 7.4, top = 20;
    if (g) { g.group.scale.setScalar(1 / U); g.group.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(g.group); lift = Math.max(7.4, 2.6 - b.min.y); top = Math.max(20, lift + g.size[1] / U + 2.2); g.group.position.set(0, lift, 0.2 - Math.max(0, b.max.z - 3.6)); J.add(g); }
    J.h = top + 1; const n = top - 1.6;
    K.rod([0, 1, 5.4], [0, top, 5.4], 0.62, s); K.lathe([[top + 0.6, 0.5], [top - 0.4, 1.0], [top - 1.2, 1.0]].map(([a, r]) => [a, r, r, 0, 5.4]), y, { cap: true }); K.rod([0, top - 0.8, 5.4], [0, top - 0.8, 0.4], 0.42, s); K.ring(0, 3.2, 5.4, 0.9, 0.3, y); K.ring(0, top * 0.6, 5.4, 0.9, 0.3, y);
    // the hook in its neck, the rest under its hips, a card
    K.tube([[0, top - 0.8, 0.4], [0, n, 0.7], [0, n - 0.6, 0.1], [0, n - 0.2, -0.6]], 0.26, s, { seg: 4 }); if (g) { K.rod([0, lift + 1.2, 5.4], [0, lift + 1.2, 2.6], 0.4, s); tag(J, 3.4, lift + 2, -3.4, 0.5, String(10 + J.seed % 89), '#2a2c30'); }
  },

  // ---------------------------------------------------------------- a heap: as they fell
  limb_heap(J) {
    const { K } = J, o = paint('#1c1a18', { gloss: 0.7, paint: 0.6 }); K.disc(0.6, 0.07, 0.4, [7.6, 6.6], o, { r: [-Math.PI / 2, 0, 0], n: 12, th: 0.1 }); const sc = ['#6a5a4c', '#8a8f94', '#5a4030', '#4d5660'];
    for (let i = 0; i < 12; i++) { const a = J.r() * TAU, d = 1.5 + J.r() * 5.6, x = Math.sin(a) * d, z = Math.cos(a) * d, v = J.r(), f = v < 0.5 ? paint(J.pick(sc)) : metal(J.pick(['#7a6a58', '#8a8f94'])); if (v < 0.35) K.box(x, 0.5 + J.r() * 1.4, z, 1.4 + J.r() * 3, 0.2 + J.r() * 0.5, 1 + J.r() * 2.2, f, { r: [J.r() - 0.5, J.r() * 6, J.r() - 0.5], ch: 0.05 }); else if (v < 0.6) K.lathe([[0.3, 0.9 + J.r()], [-0.3, 0.9 + J.r()]].map(([y, r]) => [y + 0.5, r, r, x, z]), f, { cap: true, sides: 10 }); else if (v < 0.8) K.rod([x, 0.4, z], [x + J.r() * 4 - 2, 0.5 + J.r() * 2.4, z + J.r() * 4 - 2], 0.22, f); else K.wires(x, 1.4, z, 3, 2); }
    heap(J, 0, 0.6, 0, 5.4, 4.6, 7, true); for (let i = 0; i < 5; i++) { const a = J.r() * TAU, d = 3 + J.r() * 4; K.box(Math.sin(a) * d, 0.2, Math.cos(a) * d, 0.4 + J.r() * 0.6, 0.3, 0.4 + J.r() * 0.6, metal(), { r: [0, J.r() * 3, 0], ch: 0.06 }); }
  },
};

const place = (look) => { try { return loose(look, null, { bend: 0.5 }); } catch (e) { console.error('part:', e); return null; } };
const kindOf = (items) => { const c = {}; for (const l of items || []) { const s = String(l).split('+')[0].split('.')[2]; const k = s === 'la' || s === 'ra' ? 'ARMS' : s === 'll' || s === 'rl' ? 'LEGS' : 'BODIES'; c[k] = (c[k] || 0) + 1; } const e = Object.entries(c).sort((a, b) => b[1] - a[1]); return e.length && e[0][1] >= (items.length * 0.7) ? e[0][0] : null; };
// so many of what is in it, stood in it as they were thrown in: a foot on its floor (y) within R of the middle, leaning no further than
// its rim lets them (Q from the middle, at height top) - hands up, most of them
const F1 = new THREE.Quaternion(), F2 = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0);
function bundle(J, y, R, Q, top, max) {
  const L = (J.o.items || []).slice(-max), n = L.length;
  L.forEach((look, i) => {
    const g = place(look); if (!g) return; const body = look.split('.')[2] === 't', len = g.size[1] / U, a = (i / Math.max(1, n) + J.r() * 0.16) * TAU, r0 = R * (0.35 + J.r() * 0.65), x = Math.sin(a) * r0, z = Math.cos(a) * r0, q = g.group; q.scale.setScalar(1 / U);
    // (where it crosses the rim: a little further out than where it stands)
    const r1 = Math.min(Q, r0 + J.r() * 2.4), b = a + (J.r() - 0.5) * 0.7, y0 = y + 0.6 + (i / Math.max(1, n)) * 2.4, dir = V.set(Math.sin(b) * r1 - x, top - y0, Math.cos(b) * r1 - z).normalize().clone(), hand = !body && J.r() < 0.72;
    F1.setFromUnitVectors(UP, dir); F2.setFromAxisAngle(UP, J.r() * TAU); q.quaternion.copy(F1).multiply(F2); if (hand) q.quaternion.multiply(F1.setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI));
    const o = hand || body ? 0 : len; q.position.set(x + dir.x * o, y0 + dir.y * o, z + dir.z * o); J.add(g);
  });
}
// so many of what is in it, piled within R of its middle and H high: the first ones lie, the last stick out of the top
function heap(J, x, y, z, R, H, max, flat = false) {
  const L = (J.o.items || []).slice(0, max), n = L.length;
  L.forEach((look, i) => {
    const g = place(look); if (!g) return; const t = n > 1 ? i / (n - 1) : 0, body = look.split('.')[2] === 't', len = g.size[1] / U, a = J.r() * TAU, d = R * Math.sqrt(J.r()) * (flat ? 1 : 0.7), lie = flat || body || J.r() < 0.45, q = g.group;
    q.scale.setScalar(1 / U); q.rotation.order = 'YXZ'; const up = lie ? Math.PI / 2 + (J.r() - 0.5) * 0.7 : Math.PI + (J.r() - 0.5) * 1.3;            // (a limb hangs down from its own middle: over on its side, or hand up)
    q.rotation.set(body ? -Math.PI / 2 + (J.r() - 0.5) * 0.5 : up, J.r() * TAU, body ? (J.r() - 0.5) * 0.6 : 0); q.updateMatrixWorld(true);
    const m = new THREE.Vector3(0, g.mid, 0).applyMatrix4(q.matrixWorld), lift = lie ? y + 0.9 + t * H * 0.72 : Math.max(y + len * 0.36, y + t * H * 0.7);
    q.position.set(x + Math.sin(a) * d - m.x, lift - m.y, z + Math.cos(a) * d - m.z); J.add(g);
  });
}

// everything in a group, as one geometry in the group's own frame
const V = new THREE.Vector3(), N3 = new THREE.Matrix3();
const ATTR = [['position', 3], ['normal', 3], ['uv', 2], ['aCol', 3], ['aFx', 4], ['aPat', 4], ['aPt', 4]];
export function bake(objs) { for (const g = baking(objs); ;) { const q = g.next(); if (q.done) return q.value; } }
// ... a few thousand corners at a time (yield: the rest of it may wait for the next frame)
export function* baking(objs) {
  const list = []; let nv = 0, ni = 0; for (const o of objs) { o.updateMatrixWorld(true); o.traverseVisible((m) => { const g = m.isMesh && m.geometry; if (!g || !g.attributes.aCol || !g.index) return; list.push([g, m.matrixWorld]); nv += g.attributes.position.count; ni += g.index.count; }); }
  if (!list.length) return null;
  const out = {}; for (const [k, n] of ATTR) out[k] = new Float32Array(nv * n); const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v0 = 0, i0 = 0;
  const P = out.position, Q = out.normal; let since = 0;
  for (const [g, m] of list) {
    const c = g.attributes.position.count, e = m.elements, n = N3.getNormalMatrix(m).elements, n0 = n[0], n1 = n[1], n2 = n[2], n3 = n[3], n4 = n[4], n5 = n[5], n6 = n[6], n7 = n[7], n8 = n[8];
    for (const [k, s] of ATTR) out[k].set(g.attributes[k].array.subarray(0, c * s), v0 * s);
    // (Vector3.applyMatrix4, and applyMatrix3 with normalize, written out)
    for (let i = 0, j = v0 * 3; i < c; i++, j += 3) {
      let x = P[j], y = P[j + 1], z = P[j + 2]; const w = 1 / (e[3] * x + e[7] * y + e[11] * z + e[15]);
      P[j] = (e[0] * x + e[4] * y + e[8] * z + e[12]) * w; P[j + 1] = (e[1] * x + e[5] * y + e[9] * z + e[13]) * w; P[j + 2] = (e[2] * x + e[6] * y + e[10] * z + e[14]) * w;
      x = Q[j]; y = Q[j + 1]; z = Q[j + 2]; const a = n0 * x + n3 * y + n6 * z, b = n1 * x + n4 * y + n7 * z, d = n2 * x + n5 * y + n8 * z, l = 1 / (Math.sqrt(a * a + b * b + d * d) || 1);
      Q[j] = a * l; Q[j + 1] = b * l; Q[j + 2] = d * l;
    }
    const a = g.index.array; for (let i = 0; i < a.length; i++) idx[i0 + i] = a[i] + v0; v0 += c; i0 += a.length;
    if ((since += c) > 3000) { since = 0; yield 'baked'; }
  }
  const g = new THREE.BufferGeometry(); for (const [k, n] of ATTR) g.setAttribute(k, new THREE.BufferAttribute(out[k], n)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}

export const KINDS = Object.keys(M);
export function build(kind, o = {}) {
  const fn = M[kind]; if (!fn) return null; const J = new Job(kind, o); fn(J); const geos = { base: J.K.build() }, parts = J.things.length ? bake(J.things.map((t) => t.group)) : null; if (parts) geos.parts = parts; for (const t of J.things) t.dispose(); return { geos, h: J.h };
}
// one of them, standing: {group (metres), step(dt, {light, torch}), dispose()}.  o.built: made already (shared: not freed here)
export function stand(kind, o = {}) {
  const b = o.built || build(kind, o); if (!b) return null; const g = new THREE.Group(), m = androidMaterial(); g.scale.setScalar(U); for (const k in b.geos) if (b.geos[k]) g.add(new THREE.Mesh(b.geos[k], m));
  return { group: g, h: b.h * U, mats: [m], step(dt, s = {}) { m.userData.uLight.value = s.light ?? 1; m.userData.uTorch.value = s.torch || 0; }, dispose() { m.dispose(); if (!o.built) free(b); if (g.parent) g.parent.remove(g); } };
}
export function free(b) { for (const k in b.geos) if (b.geos[k]) b.geos[k].dispose(); }
