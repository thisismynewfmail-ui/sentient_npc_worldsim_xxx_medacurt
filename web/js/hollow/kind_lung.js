// kind_lung.js - the Choir Lung: one thorax grown down the head of the hive's column. A spine behind it, off its middle, a
// cage of black ribs that grip two lungs (lungs, not sacs: tall, an apex, three lobes on one side, two and a notch on the
// other), a windpipe climbing into the dark, and out of the ring at their foot six bronchi arching over the landing, each
// letting a hose down to a deep throne. Six seats, tier 'hero'.
//
// WHAT EACH PART SHOWS: the lungs' rise and fall - st.ph and st.per, longer by EASED while st.ease, sunk and at rest while
// st.still; the light in them - st.rh (it falters at a stutter); the bulge in the windpipe - the breath going in; the bulge in
// the three pipes - pneuma sent down, st.pn; the wheels on the pipes - open, or turned shut (still); a mask on her face or on
// its hook - st.mask, a bit a throne; a shudder - st.stut has gone up. Her chest is her own: the Lung follows it (audit F5).
//
// The model's origin is the landing's floor on the column's own axis, y up; the lay of the two hall sizes is PLAN.
import * as THREE from 'three';
import { c01, rawCol, hexCol, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, ribBand, vertebralArch,
  conduit, sac, seeded } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep } from './kinds_common.js';

const SEAT_H = 0.64;                               // over the socket block a throne has grown on (0.625 m); dev_lung.SEAT_H and pose_lung's seatH say the same
const PLAN = {
  // k: the thorax's width over the small hive's; RC: the core's radius; seats: the throne cells' centres; pipes: where the
  // three exhaust pipes go through the grating, just outside the rail (the first beside the panel's stand)
  S: { k: 1, RC: 3.1, seats: [[-2.5, 4.5], [-5.5, 0.5], [-2.5, -4.5], [2.5, -4.5], [5.5, 0.5], [2.5, 4.5]], pipes: [[-2.2, 2.4], [2.45, -2.2], [-2.8, -1.75]] },
  L: { k: 1.5, RC: 4.75, seats: [[-3.5, 6.5], [-7.5, 0.5], [-3.5, -6.5], [3.5, -6.5], [7.5, 0.5], [3.5, 6.5]], pipes: [[-3.2, 4.4], [3.75, -3.35], [-4.2, -2.75]] },
};
const planOf = (v) => PLAN[v] || PLAN.S;
const SEAT_IN = 0.19;                               // she sits this much nearer the axis than her cell's middle: clear of the anchor's chair back (dev_lung.SEAT_IN)
const inOf = (c) => { const l = Math.hypot(c[0], c[1]), k = 1 - SEAT_IN / l; return [c[0] * k, c[1] * k]; };
const yawOf = (c) => Math.atan2(c[0], c[1]);       // a seat at c facing the axis (she faces -z at yaw 0)
const RING_Y = 4.75, BASE_Y = 5.0, H = 4.0, TOP = 9.3, CEIL = 10;     // the ring at the thorax's foot; the lungs' foot and height; their hanging point
const FOOT_Y = 0.523, WHEEL_Y = 1.18, WHEEL_R = 0.17;
const WAY_M = 6;                                   // how long each way out is to the light that runs down it
const VEINS = 3.6;                                 // the membrane's veins lie by its own metres: it is made this much smaller and drawn larger, so they are a lung's, not a leaf's
const EASED = 1.3;                                 // (dev_lung.EASED)
const clampN = (v, a, b) => (v < a ? a : v > b ? b : v);
const bump = (x, w) => Math.exp(-((x / w) ** 2));

// ---- a lung: its surface at the height fraction t (0 the foot's rim, 1 the apex) and the angle a (0 outward to its own side,
// quarter turn: the front, +z). side +1 carries three lobes, -1 two and a notch
function lungAt(side, k, t, a, out, grow = 0) {
  const ca = Math.cos(a), sa = Math.sin(a), lat = Math.max(0, ca), med = Math.max(0, -ca);
  const p = Math.pow(1 - Math.pow(t, 2.1), 0.66) * (0.9 + 0.1 * Math.min(1, t / 0.16));
  let r = p;
  const oblique = 0.42 - 0.24 * sa;                                    // high at the back, low in front
  r *= 1 - 0.13 * bump(t - oblique, 0.034) * (1 - 0.75 * med);
  if (side > 0) r *= 1 - 0.11 * bump(t - 0.56 - 0.05 * lat, 0.03) * c01(sa * 2.2 + 0.35) * (1 - 0.8 * med);
  else r *= 1 - 0.34 * bump(t - 0.2, 0.13) * c01(sa * 1.5) * c01(1 - 1.2 * lat);         // the notch
  r *= 1 + 0.035 * Math.sin(3 * a + 5 * t + side) * p;
  const inner = 1 - 0.42 * med - 0.3 * med * bump(t - 0.46, 0.17);     // the inner side is flat, and hollow where the windpipe goes in
  const x = side * ((1.13 - 0.42 * t * t) * k + (0.96 * k * r + grow) * ca * inner);
  const z = (-0.06 + 0.1 * t) * k + (1.26 * Math.pow(k, 0.8) * r + grow) * sa;
  const low = Math.pow(1 - t, 3);
  out[0] = x; out[1] = BASE_Y + H * t - low * (0.2 * lat + 0.14 * Math.max(0, -sa)) + low * 0.12 * med; out[2] = z;
  return out;
}
function lungGeo(side, k, q) {
  const seg = Math.max(8, Math.round(20 * q)), up = Math.max(8, Math.round(18 * q)), foot = q < 0.7 ? 1 : 2;
  const pos = [], nor = [], uv = [], aT = [], aW = [], idx = [], P = [0, 0, 0], A = [0, 0, 0], B = [0, 0, 0], C = [0, 0, 0], E = [0, 0, 0];
  const at = (u, a, o) => {                                            // u < 0: the hollow of the foot, to its middle at -1
    lungAt(side, k, Math.max(0, u), a, o);
    if (u < 0) { const s = 1 + u, cx = side * 1.02 * k; o[0] = cx + (o[0] - cx) * s; o[2] *= s; o[1] = o[1] * s + (BASE_Y + 0.5) * (1 - s) + 0.12 * s * (1 - s); }
    return o;
  };
  const rows = [];
  for (let i = foot; i > 0; i--) rows.push(-0.97 * i / foot);
  for (let i = 0; i <= up; i++) { const f = i / up; rows.push(Math.min(0.9985, f * 0.7 + 0.3 * Math.sin(f * Math.PI / 2))); }
  for (const u of rows) for (let j = 0; j <= seg; j++) {
    const a = j / seg * TAU, e = 1e-3;
    at(u, a, P); at(Math.min(0.999, u + e), a, A); at(Math.max(-0.999, u - e), a, B); at(u, a + e, C); at(u, a - e, E);
    const ux = A[0] - B[0], uy = A[1] - B[1], uz = A[2] - B[2], vx = C[0] - E[0], vy = C[1] - E[1], vz = C[2] - E[2];
    let nx = vy * uz - vz * uy, ny = vz * ux - vx * uz, nz = vx * uy - vy * ux;
    const l = (Math.hypot(nx, ny, nz) || 1) * -side; nx /= l; ny /= l; nz /= l;
    pos.push(P[0], P[1] - TOP, P[2]); nor.push(nx, ny, nz); uv.push(j / seg * 6 * k, u * H);
    const t = Math.max(0, u); aT.push(t); aW.push(u < 0 ? 0.3 : Math.min(1, 0.3 + t * 6) * Math.min(1, (1 - t) * 5));
  }
  for (let i = 0; i + 1 < rows.length; i++) for (let j = 0; j < seg; j++) {
    const v = i * (seg + 1) + j, w = v + seg + 1;
    if (side > 0) idx.push(v, w, v + 1, w, w + 1, v + 1); else idx.push(v, v + 1, w, w, v + 1, w + 1);
  }
  const g = new THREE.BufferGeometry(), fa = (a, n) => new THREE.Float32BufferAttribute(a, n);
  g.setAttribute('position', fa(pos, 3)); g.setAttribute('normal', fa(nor, 3)); g.setAttribute('uv', fa(uv, 2)); g.setAttribute('aT', fa(aT, 1)); g.setAttribute('aW', fa(aW, 1));
  g.setIndex(idx);
  return g;
}
// what is inside and on them: the tree of the airways, dark against the light, each branch leaving the end of the one before it
// along its own way and bending off, and the vessels over the outside. In the lungs' own frame (hung from TOP), so they go
// with the breath
function treeGeo(k) {
  const out = [], rnd = seeded(41), P = [0, 0, 0];
  const tube = (pts, r0, r1, t0, n) => { const g = sweep(pts, (u) => r0 + (r1 - r0) * u, { radial: 3, nseg: n }), T = g.attributes.aT, W = g.attributes.aW; for (let i = 0; i < T.count; i++) { T.array[i] = t0; W.array[i] = 0; } out.push(g); };
  // from p along d (a unit way) to q, bending; gives the way it ends in
  const grow = (p, d, q, r0, r1, t, n) => {
    const L = Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]), m = [0, 1, 2].map((i) => p[i] + d[i] * L * 0.42), w = (rnd() - 0.5) * 0.12 * L;
    const m2 = [(m[0] + q[0]) / 2 + w, (m[1] + q[1]) / 2 + 0.05 * L, (m[2] + q[2]) / 2 - w]; tube([p, m, m2, q], r0, r1, t, n);
    const e = Math.hypot(q[0] - m2[0], q[1] - m2[1], q[2] - m2[2]) || 1; return [(q[0] - m2[0]) / e, (q[1] - m2[1]) / e, (q[2] - m2[2]) / e];
  };
  const inside = (side, t, a, f, b) => { lungAt(side, k, clampN(t, 0.06, 0.93), a, P); return [b[0] + (P[0] - b[0]) * f, b[1] + (P[1] - TOP - b[1]) * f, b[2] + (P[2] - b[2]) * f]; };
  for (const side of [1, -1]) {
    const hil = [side * 0.55 * k, 6.6 - TOP, 0.02];
    tube([[0, 7.35 - TOP, 0], [side * 0.05 * k, 7.0 - TOP, 0.01], [side * 0.24 * k, 6.72 - TOP, 0.02], hil], 0.15, 0.1, 0.4, 5);
    for (const [t, a, n] of side > 0 ? [[0.82, 0.3, 2], [0.5, 1.35, 2], [0.42, -1.3, 2], [0.13, 0.2, 3]] : [[0.8, 0.2, 2], [0.4, -1.2, 3], [0.14, 0.5, 3]]) {
      const lobe = inside(side, t, a, 0.52, hil), way = grow(hil, [side * 0.86, t > 0.5 ? 0.5 : -0.5, 0], lobe, 0.085, 0.052, t, 4);
      for (let j = 0; j < n; j++) {
        const da = (j - (n - 1) / 2) * 1.05 + (rnd() - 0.5) * 0.3, t2 = t + (rnd() - 0.5) * 0.24, end = inside(side, t2, a + da, 0.72, lobe), w2 = grow(lobe, way, end, 0.05, 0.026, t2, 3);
        for (const s of [-1, 1]) grow(end, w2, inside(side, t2 + s * 0.07 + (rnd() - 0.5) * 0.05, a + da + s * 0.24, 0.9, end), 0.025, 0.009, t2, 2);
      }
    }
    // the vessels: up from the foot over the front and the outer side, thinning, forking once
    for (let v = 0; v < 3; v++) {
      const pts = [], fork = [], a0 = -0.5 + v * 1.0 + rnd() * 0.2; let a = a0, da = (rnd() - 0.5) * 0.2;
      for (let s = 0; s <= 7; s++) { const t = 0.03 + s * 0.115; lungAt(side, k, t, a, P, 0.006); pts.push([P[0], P[1] - TOP, P[2]]); da += (rnd() - 0.5) * 0.24; a += da * 0.6;
        if (s >= 3) { lungAt(side, k, t + 0.02 * (s - 3), a + (s - 3) * 0.13, P, 0.006); fork.push([P[0], P[1] - TOP, P[2]]); } }
      for (const [pp, r] of [[pts, 0.03], [fork, 0.016]]) { const g = sweep(pp, (u) => r * (1.1 - 0.85 * u), { radial: 3, nseg: pp === pts ? 8 : 4 }), T = g.attributes.aT; for (let i = 0; i < T.count; i++) T.array[i] = 0.03 + 0.8 * T.array[i]; out.push(g); }
    }
  }
  return mergeX(out);
}

// what a throne's back lies along: the front of its pad at the height y above her seat's foot (she reclines by poses' deep back)
const backZ = (y) => 0.335 + 0.483 * (y - 0.64);
// a dressed pad in her throne: sinew quilted between cords, its rim rolled under. at(u, v) the middle surface, u across (-1..1),
// v along (0..1); n the way it faces
function padGeo(at, nu, nv, th) {
  const pos = [], uv = [], idx = [], P = [0, 0, 0];
  for (let i = 0; i <= nv; i++) for (let j = 0; j <= nu; j++) {
    const u = j / nu * 2 - 1, v = i / nv, rim = Math.min(1, Math.min(1 - Math.abs(u), Math.min(v, 1 - v) * 2) * 5), q = (i % 2 ? 1 : 0.35) * (j % 2 ? 1 : 0.55);
    at(u, v, th * (rim * (0.45 + 0.55 * q) - 1.2 * (1 - rim)), P); pos.push(P[0], P[1], P[2]); uv.push(u * 0.22, v * 0.6);
  }
  for (let i = 0; i < nv; i++) for (let j = 0; j < nu; j++) { const a = i * (nu + 1) + j, b = a + nu + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}
const PAD_BACK = (u, v, h, o) => { const y = 0.71 + 0.29 * v; o[0] = u * (0.19 + 0.05 * Math.sin(Math.PI * v) - 0.05 * v); o[1] = y + h * 0.43; o[2] = backZ(y) - 0.04 * u * u - 0.045 - h; };
const PAD_SEAT = (u, v, h, o) => { o[0] = u * 0.18; o[1] = 0.61 + h; o[2] = -0.2 + 0.3 * v; };
// a column that reads as grown: scutes of chitin riding over each other up a path (n of them), r(t) its thickness
function scutes(path, r, n, o = {}) {
  const ts = [];
  for (let i = 0; i < n; i++) ts.push(i / n + 1e-4, (i + 0.8) / n);
  ts.push(1);
  return sweep(path, (t) => { const f = t * n - Math.floor(Math.min(t * n, n - 1e-6)); return r(t) * (0.82 + 0.36 * Math.min(1, f / 0.8)); }, Object.assign({ radial: 6, ts, cap: true }, o));
}

// ---- the ways of the air, once for the static body and once for the parts that swell
const dirOf = (c) => { const l = Math.hypot(c[0], c[1]); return [c[0] / l, c[1] / l, l]; };
function boomPath(L, i) {                                               // from the coupling beside her shoulder up over the landing into the hub
  const [ux, uz, r] = dirOf(L.seats[i]), wx = -uz, wz = ux, s = i % 2 ? -1 : 1, at = (d, y, o = 0) => [ux * d + wx * o * s, y, uz * d + wz * o * s];
  const lift = [0, 0.16, -0.08, 0.1, -0.05, 0.12][i];
  return [at(r - 0.17, 1.48, 0.62), at(r - 0.15, 1.95, 0.69), at(r - 0.36, 2.85, 0.7), at(r - 1.15, 3.95 + lift, 0.42), at(2.42 * L.k, 5.0 + lift, 0.06), at(1.25 * L.k, 5.12), at(0.32, 5.0)];
}
function pipePath(L, i) {
  const c = L.pipes[i], [ux, uz, r] = dirOf(c), at = (d, y) => [ux * d, y, uz * d], rise = [0.0, 0.2, 0.1][i];
  return [at(0.16, 4.62), at(1.2 * L.k, 4.42), at(Math.min(2.3 * L.k, r - 0.4), 4.36 + rise * 0.5), at(r - 0.04, 3.9 + rise), at(r + 0.03, 2.6), at(r, WHEEL_Y), at(r, 0.3), at(r, -0.12)];
}
const PIPE_R = [0.135, 0.105, 0.12];
// where the breath is pressed into pneuma: a bellows of nine folds round each pipe at a head's height. It fills with every breath
// the lung lets go and gives it to the floor (its aT is the pipe's own there, so the same swelling runs through it)
const BEL_T = 2.42, BEL_B = 1.72;
function bellowsGeo(L, i) {
  const p = pipePath(L, i), C = new THREE.CatmullRomCurve3(p.map((q) => new THREE.Vector3(...q)), false, 'centripetal'), c = L.pipes[i], r = PIPE_R[i], ts = [];
  const at = (y) => { let t = 0.5; for (let k = 0; k <= 400; k++) if (C.getPointAt(k / 400).y <= y && k > 120) { t = k / 400; break; } return t; };
  for (let k = 0; k <= 10; k++) ts.push(k / 10);
  const g = sweep([[c[0], BEL_T, c[1]], [c[0], (BEL_T + BEL_B) / 2, c[1]], [c[0], BEL_B, c[1]]], (t) => r * (k3(t) ? 1.12 : 1.5 + 0.75 * Math.sin(Math.PI * t)), { radial: 8, ts });
  const W = g.attributes.aW; for (let j = 0; j < W.count; j++) W.array[j] = 1;
  return setT(g, 2 + at(BEL_T), 2 + at(BEL_B));
}
const k3 = (t) => Math.round(t * 10) % 2 === 0;
const TRACH = (k) => [[0.05, CEIL + 0.1, -0.12 * k], [0.03, 9.4, -0.05 * k], [-0.02, 8.4, 0.04], [0, 7.3, 0.0]];
const SPINE = (k) => [[0.3 * k, 4.66, -2.3 * k], [0.29 * k, 5.5, -2.02 * k], [0.24 * k, 7.0, -1.78 * k], [0.2 * k, 8.4, -1.45 * k], [0.16 * k, 9.4, -0.95 * k], [0.14 * k, CEIL + 0.08, -0.62 * k]];
function setT(g, a, b) {                                                // a sheath's aT (metres along it) laid over a..b
  const T = g.attributes.aT; let m = 1e-6;
  for (let i = 0; i < T.count; i++) m = Math.max(m, T.array[i]);
  for (let i = 0; i < T.count; i++) T.array[i] = a + (b - a) * T.array[i] / m;
  return g;
}

// a geometry of the static body that is drawn with the airways, in sinew: it never swells
function still(g) { const n = g.attributes.position.count, h = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'uv']) h.setAttribute(k, g.attributes[k]); h.setIndex(g.index);
  h.setAttribute('aT', new THREE.Float32BufferAttribute(new Float32Array(n).fill(-20), 1)); h.setAttribute('aW', new THREE.Float32BufferAttribute(new Float32Array(n), 1)); h.setAttribute('aK', new THREE.Float32BufferAttribute(new Float32Array(n), 1)); return h; }
// the ring at the thorax's foot, dipping at the sides as a rib cage's margin does
const ringAt = (k, a, d = 2.36, y = 0) => [Math.cos(a) * d * k, RING_Y + y + 0.16 * Math.cos(2 * a + 0.2), Math.sin(a) * d * k];
// the diaphragm: a dark drawn sheet under the lungs' feet, folded toward the collar on the hub
function sheetGeo(k) {
  const N = 36, p = [], u = [], ix = [], rows = [[0.19, 0.12], [0.3, -0.02], [0.6, -0.2], [0.86, -0.25], [0.985, -0.06]];
  for (const [f, y] of rows) for (let j = 0; j <= N; j++) { p.push(...ringAt(k, j / N * TAU, 2.36 * f, y + (j % 2 ? 0.035 : -0.035) * (1.25 - f))); u.push(j / N * 8, f * 2.4 * k); }
  for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < N; j++) { const v = i * (N + 1) + j, w = v + N + 1; ix.push(v, v + 1, w, w, v + 1, w + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); g.computeVertexNormals();
  return g;
}
// the shapes a shader animates, and what is drawn many times: made once for each lay of the hall, in the library's store
function shapes(g, key, L) {
  if (g['lungF' + key]) return;
  g['lungF' + key] = mergeX([lungGeo(1, L.k, 1), lungGeo(-1, L.k, 1)]).scale(1 / VEINS, 1 / VEINS, 1 / VEINS);
  g['lungFar' + key] = mergeX([lungGeo(1, L.k, 0.42), lungGeo(-1, L.k, 0.42)]).scale(1 / VEINS, 1 / VEINS, 1 / VEINS);
  g['lungTree' + key] = treeGeo(L.k);
  // the light in them: in each two crossed sheets of soft light, brightest at the root of the lung, gone before the membrane
  const sheet = (s, w, h, a) => new THREE.PlaneGeometry(w, h).rotateY(a).translate(s * 1.02 * L.k, 6.62 - TOP, 0.03);
  g['lungCore' + key] = mergeX([1, -1].flatMap((s) => [sheet(s, 2.0 * L.k, 3.6, 0.35 * s), sheet(s, 2.3 * L.k, 3.6, 0.35 * s + Math.PI / 2)]));
  // the airways: hoses' ends to the ring (aT 0..1), the windpipe down (0..1), the pipes from the ring to the floor (2..3)
  const air = [];
  L.seats.forEach((_, i) => { const c = conduit(boomPath(L, i), (t) => 0.06 + 0.085 * t, { q: 0.5, ribs: 2.2 / Math.sqrt(L.k), ribAmp: 0.42, ribSharp: 3, radial: 6, minRadial: 6, collarEvery: 0, flare: [0, 0.9], seed: 11 + i }); air.push(setT(c.sheath, 0, 1)); });
  L.pipes.forEach((_, i) => { const c = conduit(pipePath(L, i), PIPE_R[i], { q: 0.5, ribs: 2.2 / Math.sqrt(L.k), ribAmp: 0.42, ribSharp: 3, radial: 6, minRadial: 6, collarEvery: 0, flare: [0.8, 0.5], seed: 31 + i }); air.push(setT(c.sheath, 2, 3), bellowsGeo(L, i)); });
  const w = conduit(TRACH(L.k), (t) => 0.24 * Math.sqrt(L.k) * (1.12 - 0.12 * t), { q: 0.66, ribs: 5, ribAmp: 0.3, ribSharp: 3, radial: 10, collarEvery: 0, flare: [1.3, 0.2], flareLen: 0.6, seed: 5 });
  air.push(setT(w.sheath, 0, 1));
  air.push(still(sheetGeo(L.k)));
  L.seats.forEach((cell) => { const y = yawOf(cell), c = inOf(cell); for (const p of [padGeo(PAD_BACK, 6, 4, 0.03), padGeo(PAD_SEAT, 4, 3, 0.026)]) air.push(still(p.rotateY(y).translate(c[0], 0, c[1]))); });
  g['lungAir' + key] = mergeX(air);
  // what the lung sends out, as light in a vein along each way: pneuma down the three pipes, the rhythm up the spine (aT 0..WAY_M)
  const way = (path, off, r) => setT(sweep(path.map((p, i) => [p[0] + off[0] * r, p[1] + (i ? 0 : 0.02), p[2] + off[1] * r]), 0.03, { radial: 3, nseg: 14 }), 0, WAY_M);
  g['lungWay' + key] = mergeX([...L.pipes.map((c, i) => { const u = dirOf(c); return way(pipePath(L, i), [0.75 * u[0] - 0.66 * u[1], 0.75 * u[1] + 0.66 * u[0]], PIPE_R[i] * 1.5); }), way(SPINE(L.k), [0.75, 0.66], 0.2 * Math.sqrt(L.k))]);
  if (g.lungWheel) return;
  // the mask, in metres for a head of nominal size, its origin on her face over the upper lip, its front toward -z: a soft rolled
  // rim round nose, mouth and chin; the shell over them, drawn out into a keel over each cheek; two bands round the back of her
  // head; a socket for the hose at either side, low. On its front the valve: a small bellows that opens as she breathes out
  const RIM = [[0, 0.09, -0.02], [0.05, 0.068, -0.012], [0.112, 0.026, -0.008], [0.15, -0.03, -0.008], [0.124, -0.082, -0.006], [0.064, -0.112, 0.0], [0, -0.118, 0.004]];
  const rim = [...RIM, ...RIM.slice(1, 6).reverse().map((p) => [-p[0], p[1], p[2]])];
  const pos = [], uv = [], idx = [], nr = rim.length;
  [[1, 0], [0.84, -0.045], [0.52, -0.084], [0.02, -0.088]].forEach(([f, z], i) => { for (let j = 0; j <= nr; j++) {
    const p = rim[j % nr], c = Math.abs(p[0]) > 0.12 ? 1 : 0; pos.push(p[0] * (f + (i === 1 && c ? 0.06 : 0)), -0.03 + (p[1] + 0.03) * f, p[2] + z - (i === 2 && c ? 0.016 : i === 1 && !p[0] && p[1] > 0 ? 0.014 : 0)); uv.push(j / nr * 0.5, i * 0.05); } });
  for (let i = 0; i < 3; i++) for (let j = 0; j < nr; j++) { const a = i * (nr + 1) + j, b = a + nr + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
  const shell = new THREE.BufferGeometry();
  shell.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); shell.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); shell.setIndex(idx); shell.computeVertexNormals();
  const band = (h) => { const h1 = [[0.125, h[0], -0.014], [0.215, h[1], -0.026], [0.262, h[1], 0.02], [0.264, h[2], 0.24], [0.25, h[3], 0.5]]; return sweep([...h1, ...h1.slice().reverse().map((p) => [-p[0], p[1], p[2]])], 0.021, { radial: 3, nseg: 11, profile: [[0.3, 0], [0, 1], [0, -1]], up: [0, 1, 0] }); };
  g.lungMask = mergeX([shell, sweep(rim, 0.017, { closed: true, radial: 3, nseg: 12 }), band([0.0, 0.035, 0.07, 0.1]), band([-0.07, -0.06, -0.045, -0.03]),
    ...[-1, 1].map((x) => sweep([[x * 0.05, -0.058, -0.06], [x * 0.076, -0.082, -0.084]], (t) => 0.036 - 0.006 * t, { radial: 6, nseg: 1, cap: true }))].map((g) => still(g)));
  // the valve: a wide oval grille of bone across the front with three leaves in it, that stand out of it as she breathes out
  g.lungValve = mergeX([sweep(pathArc([0, 0, 0], 1, 0, TAU, 10, 'z').map((p) => [p[0] * 0.058, p[1] * 0.042, p[2]]), 0.008, { closed: true, radial: 3, nseg: 8 }),
    ...[-0.03, 0, 0.03].map((x) => sweep([[x, -0.036 + Math.abs(x) * 0.3, 0.002], [x, 0, 0.016], [x, 0.036 - Math.abs(x) * 0.3, 0.002]], 0.011, { nseg: 2, profile: [[0.3, 0.2], [0, 1], [-0.3, -0.2], [0, -1]], up: [1, 0, 0] }))]).rotateX(Math.PI - 0.1);
  // a band at her wrist and the stem that holds it to the rest under it: y along the forearm, +z down
  g.lungCuff = mergeX([sweep(pathArc([0, 0, 0], 1.0, 0, TAU, 10), 0.13, { closed: true, nseg: 10, profile: [[2.4, 0], [0, 0.7], [-2.4, 0]], up: [0, 1, 0] }), sweep([[0, 0.1, 0.95], [0, 0.0, 1.35], [0, -0.25, 1.9]], (t) => 0.3 - 0.1 * t, { radial: 3, nseg: 2 })]);
  // a valve's wheel: a bent bone hoop on three spokes, its axle along +z (out of the pipe)
  const hoop = sweep(pathArc([0, 0, 0], WHEEL_R, 0, TAU, 12, 'z'), 0.02, { closed: true, radial: 4, nseg: 12, knot: 0.18 });
  const spokes = [0, 1, 2].map((i) => { const a = i / 3 * TAU + 0.2; return ribBand([[0, 0, 0.03], [Math.cos(a - 0.35) * 0.09, Math.sin(a - 0.35) * 0.09, 0.02], [Math.cos(a) * WHEEL_R, Math.sin(a) * WHEEL_R, 0]], 0.018, { q: 0.5, tip: 0.8 }); });
  g.lungWheel = mergeX([hoop, ...spokes, sweep([[0, 0, -0.12], [0, 0, 0.05]], 0.026, { radial: 6, nseg: 1, cap: true })]);
}

// ---- a frame's scratch (written, never made)
const FWD = new THREE.Vector3(0, 0, 1), HEAD_L = new THREE.Vector3(0, 1.5, -4.05), PORT_L = new THREE.Vector3(-0.076, -0.082, -0.084), PORT_R = new THREE.Vector3(0.076, -0.082, -0.084), VALVE = new THREE.Vector3(0, -0.03, -0.098), UP_W = new THREE.Vector3(0, 1, 0);
// numbers handed to the helpers each frame come from these tables (objects already, so none is made to pass one on): the hoses'
// thickness and sag by 32 steps, and what she is lit by
const boxed = (n, f) => { const a = [null]; for (let i = 0; i <= n; i++) a.push(f(i / n)); return a; };
const HOSE_R = boxed(32, (x) => 0.034 * (1 + 0.15 * x)), HOSE_SAG = boxed(32, (x) => 0.07 + 0.16 * x), LIT_HER = boxed(32, (x) => 0.24 + 0.16 * x), WAY = boxed(200, (x) => x);

// frame()'s five steps, each its own function: they hand each other nothing but objects, so no number is boxed on the way
function breathOf(s) {                              // the fullness s.y at the phase s.x: in by 0.4, held to 0.5, then slowly out
  let x = s.x - Math.floor(s.x);
  if (x < 0.4) { x /= 0.4; s.y = x * x * (3 - 2 * x); } else if (x < 0.5) s.y = 1; else { x = (x - 0.5) * 2; s.y = 1 - x * x * (3 - 2 * x); }
}
function breathe(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, run = st.still ? 0 : (st.on === 0 || st.on === false ? 0 : 1);
  // 1. hers first: two breaths to the period the ring is told to have, whatever the lung does - stilled, eased, without power -
  //    and the lung is drawn gently to hers; with a poor rhythm no two of its breaths are quite as long
  const told = clampN(typeof st.per === 'number' ? st.per : 10, 4, 20), per = told * (st.ease ? EASED : 1), rh = c01(st.rh);
  s.her += 2 * dt / told; s.her -= Math.floor(s.her);
  s.live += (run * dev.pwK - s.live) * (1 - Math.exp(-dt * 0.9));
  s.ph += dt / (per * (1 + 0.15 * v.jit[s.beat & 31] * clampN((0.55 - rh) * 3, 0, 1))) * (run ? 1 : 0);
  if (run && !st.ease) { let lag = s.her - s.ph * 2; lag -= Math.floor(lag); if (lag > 0.5) lag -= 1; s.ph += clampN(lag * 0.5, -0.03 * dt, 0.03 * dt); }
  if (s.ph >= 1) { s.ph -= 1; s.beat++; } else if (s.ph < 0) s.ph += 1;
  s.x = s.ph; breathOf(s); s.b = s.y * s.live;
  s.x = s.her; breathOf(s); s.bh = s.y;
  s.rh += (rh - s.rh) * (1 - Math.exp(-dt * 0.8)); s.pn += (c01(st.pn) - s.pn) * (1 - Math.exp(-dt * 0.8));
}
const NO_CFG = {}, HEX = /^#[0-9a-f]{6}$/i, hexOr = (h, d) => hexCol(typeof h === 'string' && HEX.test(h) ? h : d);
function tint(v, cfg) {                             // (a look was turned: seldom, so it may make what it needs)
  const m = hexOr(cfg.membrane, '#f6cf9a'), b = hexOr(cfg.breath, '#9fffc0');
  v.mF.uInnerC.copy(m); v.coreDv.uColor.copy(m); v.wayDv.uColor.copy(b); v.air.uGlowC.copy(b);
}
function swell(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt;
  // 2. a stutter: a shudder for 0.6 s, the light unsure for two
  if (typeof st.stut === 'number' && st.stut !== s.stut) { if (s.stut >= 0 && st.stut > s.stut) s.shud = 0.001; s.stut = st.stut; }
  s.shud += dt;
  const shake = s.shud < 0.6 ? 0.03 * Math.sin(s.shud * 3 * TAU) * (1 - s.shud / 0.6) : 0;
  const falter = s.shud < 2 ? 1 - 0.65 * (1 - s.shud / 2) * (0.6 + 0.4 * Math.sin(s.shud * 9.1)) : 1;
  // 3. the lungs: wider more than longer; without breath they sink to rest
  const w = 0.82 + (0.04 + 0.2 * s.b) * s.live + shake, h = 0.93 + 0.01 * s.live + 0.08 * s.b - shake * 0.5, ls = v.lungs.scale;
  ls.x = w; ls.y = h; ls.z = w;
  s.amp += (0.03 * s.live - s.amp) * (1 - Math.exp(-dt));
  v.mF.uPh = v.breathU.uPh = s.ph * TAU; v.mF.uAmp = s.amp / VEINS; v.breathU.uAmp = s.amp;
  // 4. their light is the ring's rhythm, in the colour the panel's looks give it; what they send out runs in the other
  if (dev.cfg !== v.cfgSeen) { v.cfgSeen = dev.cfg; tint(v, dev.cfg || NO_CFG); }
  const li = (0.1 + 0.52 * s.rh) * (0.8 + 0.2 * s.b) * dev.glowK * falter * (0.25 + 0.75 * s.live);
  v.coreDv.uI += glowStep(li * 3.4 - v.coreDv.uI);
  v.mF.uInner += glowStep(li * 1.1 - v.mF.uInner);
}
function valves(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, run = st.still || st.on === 0 || st.on === false ? 0 : 1;
  // 5. the air on its way: in through the arms and the windpipe as they fill, down the pipes as they fall
  const x = s.ph;
  v.air.uBT = run && x < 0.45 ? -0.15 + x / 0.45 * 1.3 : -5;
  v.air.uBT2 = run && x > 0.48 ? 1.9 + (x - 0.48) / 0.52 * 1.3 : -5;
  v.air.uBA = 0.045 * s.live * (x < 0.46 ? 1 : 0.35 + 0.65 * s.pn);
  // and what goes out, as light down the pipes and up the spine: as strong as the pneuma it gives, gone when it gives none
  const out = run && x > 0.46 ? (x - 0.46) / 0.54 : 0;
  v.wayDv.uFront = -0.3 + out * (WAY_M + 0.6);
  v.wayDv.uInner += glowStep((out > 0 ? Math.min(1, out * 8) * (0.15 + 0.85 * s.pn) * s.live * dev.glowK : 0) - v.wayDv.uInner);
  // 6. the wheels: open, or hauled shut
  const to = st.still ? 1 : 0;
  s.turn = Math.abs(to - s.turn) < 0.002 ? to : s.turn + (to - s.turn) * (1 - Math.exp(-dt * 1.6));
  if (s.turn !== s.turned) {
    s.turned = s.turn;
    for (let i = 0; i < 3; i++) { v.q.setFromAxisAngle(FWD, s.turn * 4.4 + i * 0.7); v.wheels.setMatrixAt(i, D._m.compose(v.wp[i], v.q.premultiply(v.wq[i]), v.one)); }
    v.wheels.instanceMatrix.needsUpdate = true;
  }
}
const slack = (k) => Array.from({ length: 33 }, (_, i) => k + (1 - k) * i / 32), SLACK_X = slack(0.56), SLACK_Z = slack(0.62);
function masks(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt;
  // 7. the masks: over her nose and mouth, or on the hook at the arm; the hose follows, swelling a little as they breathe in
  const bits = st.mask | 0, T = v.hoses, open = WAY[1 + (Math.min(1, (1 - s.bh) * (s.her > 0.25 ? 1 : 0)) * 200 | 0)], lit = LIT_HER[1 + (Math.min(1, s.b * s.rh) * 32 | 0)];
  for (let i = 0; i < 6; i++) {
    const e = dev.slots[i], m = D._model(e), held = e || dev.occ[i], want = held && (bits >> i & 1) ? 1 : 0;
    v.on[i] += (want - v.on[i]) * (1 - Math.exp(-dt * 3.2));
    if (v.on[i] > 0.995) v.on[i] = 1; else if (v.on[i] < 0.005) v.on[i] = 0;
    const o = v.on[i], hook = D._toWorld(dev, v.c.copy(v.hook[i]));
    if (m) { m.j.head.localToWorld(v.a.copy(HEAD_L)); D._worldQuat(m.j.head, v.q); v.sc.x = v.sc.y = v.sc.z = m.s / 0.053; }
    else { D._toWorld(dev, v.a.copy(v.face[i])); v.q.copy(v.faceQ[i]); v.sc.copy(v.one); }
    if (o === 1) v.b.copy(v.a); else if (o === 0) { v.b.copy(hook); v.q.copy(v.hookQ[i]); } else { v.b.copy(hook).lerp(v.a, WAY[1 + (o * 200 | 0)]); v.q.slerp(v.hookQ[i], WAY[201 - (o * 200 | 0)]); }
    // (off her face the bands go slack: nothing in them keeps the width and the depth of a head)
    if (o < 1) { v.sc.x *= SLACK_X[o * 32 | 0]; v.sc.z *= SLACK_Z[o * 32 | 0]; }
    v.masks.setMatrixAt(i, D._m.compose(v.b, v.q, v.sc));
    // the valve on its front: a small bellows, drawn out as she breathes out through it
    v.c.copy(VALVE).multiply(v.sc).applyQuaternion(v.q).add(v.b); v.vs.copy(v.sc); v.vs.z *= o === 1 ? 0.6 + 1.6 * open : 0.6;
    v.valves.setMatrixAt(i, D._m.compose(v.c, v.q, v.vs));
    // the hose goes into the side of the mask the arm hangs on
    v.c.copy(i % 2 ? PORT_R : PORT_L).multiply(v.sc).applyQuaternion(v.q).add(v.b);
    // (a hose at rest is laid again every second frame, half the ring in turn; one on its way every frame)
    if (s.tic < 2 || (o > 0 && o < 1) || (s.tic + i) % 2 === 0) T.set(i, D._toWorld(dev, v.a.copy(v.tip[i])), v.c, HOSE_SAG[33 - (o * 32 | 0)], o === 1 ? HOSE_R[1 + (Math.min(1, s.bh) * 32 | 0)] : HOSE_R[1]);
    if (m) {
      const pts = D._cuffPoints(m, v);
      for (let j = 0; j < 2; j++) { const w = pts[j]; v.sc.set(w.r * 1.02, w.r * 1.02, w.r * 1.02); v.c.copy(UP_W).applyQuaternion(v.wq2.copy(w.quat).invert()); v.wq2.setFromAxisAngle(UP_W, Math.atan2(-v.c.x, -v.c.z)); v.wq2.premultiply(w.quat); v.cuffs.setMatrixAt(i * 2 + j, D._m.compose(w.pos, v.wq2, v.sc)); }
      D._raise(m, lit);
    } else for (let j = 0; j < 2; j++) v.cuffs.setMatrixAt(i * 2 + j, D._m.compose(hook, v.q, v.zero));
  }
  s.tic = s.tic < 2 ? s.tic + 1 : 5 - s.tic;                                               // (0, 1, then 2, 3, 2, 3 ...)
  T.commit();
  v.masks.instanceMatrix.needsUpdate = true; v.valves.instanceMatrix.needsUpdate = true; v.cuffs.instanceMatrix.needsUpdate = true;
}

// where a hand works it and where a look meets it, for either lay of the hall
const wheelAt = (L, i) => { const c = L.pipes[i], u = dirOf(c), r = PIPE_R[i] * 1.6; return [c[0] + u[0] * r, WHEEL_Y, c[1] + u[1] * r]; };
const serviceOf = (L) => { const w = wheelAt(L, 0); return { restart: ['valve', w], _: ['tend', w] }; };
const picksOf = (L) => { const w = 2.36 * L.k, z = 2.4 * L.k; return [[-w, 4.3, -z, w, 9.5, z], ...L.seats.map((c) => { const p = inOf(c); return [p[0] - 0.62, 0, p[1] - 0.62, p[0] + 0.62, 2.05, p[1] + 0.62]; })]; };
const LAYS = { S: null, L: null }, layOf = (L) => { const k = L === PLAN.L ? 'L' : 'S'; return LAYS[k] || (LAYS[k] = { pick: picksOf(L), service: serviceOf(L) }); };
const KIND = {
  tier: 'hero',
  at: [0, 4.6, 0],
  origin: [-0.5, 5, 0.5],                          // the hub cell the server's g.ax names, in this frame
  far: true,
  variant: (dev) => (dev.g && dev.g.R > 7 ? 'L' : ''),
  seats: PLAN.S.seats.map((c) => seat(inOf(c)[0], SEAT_H, inOf(c)[1], yawOf(c))), pose: 'lung',
  standin: { on: 'calm', off: 'doze', mix: [['endure', 0.2], ['listen', 0.1]] },
  demo: { st: { on: 1, ph: 0.45, per: 10, rh: 0.75, pn: 0.8, mask: 63, still: 0, ease: 0, stut: 0 }, st2: { on: 1, ph: 0.95, per: 13, rh: 0.3, pn: 0, mask: 41, still: 1, ease: 0, stut: 1 }, occ: 6 },
  reads: ['ph', 'per', 'rh', 'pn', 'mask', 'still', 'ease', 'stut'],
  budget: { draws: 14, drawsFar: 4, tris: 30000 },
  lod: { build: 110, full: 70, any: 130, imp: 200 },
  view: [5.0, 12.5, -0.12, 2.75, 0.9], detail: [-1.6, 1.7, 3.6, 4.6, 0.9, 0.12], cam: [11, 2.2, 0.1],
  beacons: [[0, 7, 0, 3.5, '#d8d0c8', (d) => (d.vis && d.vis.s ? (0.25 + 0.5 * d.vis.s.b) * (0.4 + 0.6 * c01(d.st.rh)) : 0.3) * d.glowK]],
  pick: picksOf(PLAN.S), layoutOf: (dev) => layOf(planOf(KIND.variant(dev))),
  // (the first pipe's wheel, a step from the panel's stand in either hall: where it is worked; layoutOf gives the other hall's)
  service: serviceOf(PLAN.S),
  span: 'column',
  sound: { r: 34, fn: 'lung' },

  parts(q, variant) {
    const far = q < 0.7, L = planOf(variant), k = L.k, bone = [], chitin = [], glow = [], P = [0, 0, 0], qb = far ? q : 0.72;
    // the spine: off the middle, rooted in the dome, its foot fused into the ring
    const sp = SPINE(k);
    if (far) bone.push(sweep(sp, 0.17 * Math.sqrt(k), { radial: 5, nseg: 9 }));
    else {
      bone.push(vertebralArch(sp, { q: 0.5, pitch: 0.54, scale: (t) => 1.9 * Math.sqrt(k) * (1 - 0.25 * t), vert: { r: 0.1, h: 0.13, proc: 0.17, trans: 0.1 }, back: [0, 0, -1] }));
      chitin.push(sweep(sp, 0.13 * Math.sqrt(k), { radial: 6, nseg: 10 }));
      chitin.push(rootFlare([sp[5][0], CEIL, sp[5][2]], [0, -1, 0], 0.17, { q: 0.71, seed: 6, spread: 2.6, h: 0.5, roots: 3, seg: 12, nv: 3 }), rootFlare([0.05, CEIL, -0.12 * k], [0, -1, 0], 0.27 * Math.sqrt(k), { q: 0.71, seed: 9, spread: 2.1, h: 0.45, roots: 3, seg: 12, nv: 4 }));
    }
    // the ring at the thorax's foot: the hive's own lines climb the column and end in it
    const ring = [], knobs = (t) => { const f = t * 16 - Math.floor(t * 16 + 1e-6); return 0.16 * Math.sqrt(k) * (0.74 + 0.5 * f + (Math.floor(t * 16 + 1e-6) % 4 === 0 ? 0.05 * f : 0)); };
    for (let i = 0; i < 24; i++) ring.push(ringAt(k, i / 24 * TAU));
    if (far) chitin.push(sweep(ring, 0.16 * Math.sqrt(k), { closed: true, radial: 4, nseg: 20 }));
    else {
      { const ts = []; for (let i = 0; i < 16; i++) ts.push(i / 16, (i + 0.92) / 16); ts.push(1); chitin.push(sweep(ring, knobs, { closed: true, radial: 5, ts })); }
      glow.push(sweep(ring.map((p) => [p[0] * 0.97, p[1] - 0.17 * Math.sqrt(k), p[2] * 0.97]), 0.012, { closed: true, radial: 3, nseg: 26 }));
      chitin.push(rootFlare([sp[0][0], RING_Y + 0.02, sp[0][2]], [0, 1, 0.12], 0.15 * Math.sqrt(k), { q: 0.71, seed: 14, spread: 2.0, h: 0.5, roots: 3, seg: 10, nv: 3 }));
    }
    // the hub under the lungs, where the six bronchi come in and the three pipes go out; the sheet under the lungs closes on its collar
    chitin.push(latheX([[0, -0.5], [0.2, -0.4], [0.3, -0.26], [0.27, -0.2], [0.46, -0.12], [0.4, -0.04], [0.52, 0.04], [0.44, 0.24], [0.24, 0.38], [0.14, 0.6], [0, 0.7]], { q, seg: 9 }).scale(k, 1, k).translate(0, 5.0, 0));
    if (!far) { const col = []; for (let i = 0; i < 12; i++) col.push(ringAt(k, i / 12 * TAU, 0.46, 0.1)); bone.push(sweep(col, (t) => 0.045 * (1 + 0.5 * Math.abs(Math.sin(t * Math.PI * 9))), { closed: true, radial: 3, nseg: 24 })); }
    // the cage: black ribs from the spine round each lung, their heads fused to it, their ends bound into a cord of gristle
    // down either side of the front. One was broken and is splinted; one is short, and lashed to its neighbour
    const nr = 7, tips = { 1: [], '-1': [] }, ribs = {};
    for (const s of [1, -1]) for (let i = 0; i < nr; i++) {
      if (far && i % 2) continue;
      const t = 0.2 + 0.118 * i, head = sp[0].slice(), u = i / (nr - 1);
      const hy = BASE_Y + H * t + 0.5, seg = clampN((hy - 4.62) / (CEIL - 4.62), 0, 1);
      { const c = new THREE.CatmullRomCurve3(sp.map((p) => new THREE.Vector3(...p)), false, 'centripetal').getPointAt(seg); head[0] = c.x + s * 0.1; head[1] = c.y; head[2] = c.z + 0.05; }
      const at = (a, dy, gr) => { lungAt(s, k, clampN(t + dy / H, 0.015, 0.97), a, P, gr); return [P[0] + (s * 0.04), P[1] + 0.06, P[2]]; };
      const short = s < 0 && i === 4, path = [head, at(-1.5, 0.42, 0.24), at(-0.95, 0.28, 0.24), at(-0.3, 0.03, 0.21), at(0.35, -0.32, 0.21), at(0.9, -0.62, 0.18)];
      if (!short) path.push(at(1.38, -0.74, 0.15));
      ribs[s + ':' + i] = path;
      chitin.push(ribBand(path, 0.13 * Math.sqrt(k) * (1 - 0.35 * u), { q: far ? q : 0.8, segs: 8, maxSegs: 15, radial: far ? 4 : 5, tip: 0.5, keelSide: s, up: [0, 1, 0], k: 0.42 }));
      if (!short) tips[s].push(path[path.length - 1]);
    }
    if (!far) {
      for (const s of [1, -1]) {
        const c = tips[s], y0 = [c[0][0] * 1.0, RING_Y + 0.05, c[0][2] * 0.98 + 0.05];
        const l = Math.hypot(y0[0], y0[2]); y0[0] *= 2.3 * k / l; y0[2] *= 2.3 * k / l;
        chitin.push(sweep([y0, ...c, [0.12 * s, 9.35, 0.3 * k], [0.05 * s, 9.75, 0.02]], (u) => 0.055 * (1.2 - 0.5 * u), { radial: 4, nseg: 14, knot: 0.45 }));
        for (const p of c.filter((_, i) => i % 2 === 0)) bone.push(boneKnot(p, 0.075, { q: 0.4, seed: 60 + p[1] * 10 | 0 }));
      }
      bone.push(sweep([[ribs['1:4'][3][0] + 0.1, ribs['1:4'][3][1] + 0.02, ribs['1:4'][3][2] - 0.25], [ribs['1:4'][4][0] + 0.12, ribs['1:4'][4][1] + 0.05, ribs['1:4'][4][2] + 0.2]], 0.034, { radial: 5, nseg: 5, knot: 0.4, cap: true }));
      const e = ribs['-1:4'][5], n = ribs['-1:3'][5];
      bone.push(boneKnot(e, 0.075, { q: 0.6, seed: 12 }), sweep([e, [(e[0] + n[0]) / 2 - 0.05, (e[1] + n[1]) / 2, (e[2] + n[2]) / 2 + 0.04], n], 0.02, { radial: 5, nseg: 6 }));
      chitin.push(tendonWrap([e, n], 0.0, 0.35, 0.05, { q: 0.5, turns: 2 }), tendonWrap(ribs['1:4'], 0.42, 0.47, 0.1, { q: 0.5, turns: 2 }), tendonWrap(ribs['1:4'], 0.56, 0.61, 0.095, { q: 0.5, turns: 2 }));
    }
    // the six arms: over each bronchus a rod of bone that carries it, bound to it; far, the bronchus itself
    L.seats.forEach((c, i) => {
      const b = boomPath(L, i);
      if (far) { chitin.push(sweep(b, (t) => 0.08 + 0.06 * t, { radial: 4, nseg: 8 })); return; }
      const top = b.slice(1, 6).map((p, j) => [p[0], p[1] + [0.02, 0.12, 0.17, 0.19, 0.16][j], p[2]]);
      bone.push(ribBand([...top].reverse(), 0.07, { q: 0.6, segs: 3, tip: 0.15, radial: 5, k: 0.6 }));
      { const j = 5 + i % 2, m = b[3], n2 = b[4], f = 0.3 + 0.05 * i, at = m.map((x, h) => x + (n2[h] - x) * f), d = n2.map((x, h) => x - m[h]), l = Math.hypot(...d); chitin.push(sweep([0.06, -0.06].map((o) => at.map((x, h) => x + d[h] / l * o * j / 5)), (t) => 0.165 + 0.03 * Math.sin(Math.PI * t), { radial: 7, nseg: 2, cap: true })); }
      chitin.push(sweep([[b[0][0], b[0][1] - 0.07, b[0][2]], [b[0][0], b[0][1] + 0.12, b[0][2]]], (t) => 0.085 - 0.016 * Math.cos(t * 14), { radial: 7, nseg: 4, cap: true }));
    });
    // the pipes: gripped at the rail, rooted in the grating
    L.pipes.forEach((c, i) => {
      const p = pipePath(L, i), r = PIPE_R[i];
      if (far) { chitin.push(sweep(p, r, { radial: 4, nseg: 7 })); return; }
      // its foot: scutes riding up it out of the grating, gripped by claws of bone; the valve's housing, two knuckled hoops on it
      chitin.push(scutes([[c[0], -0.04, c[1]], [c[0], 0.42, c[1]]], (t) => r * (1.95 - 0.75 * Math.pow(t, 0.6)), 4, { radial: 8 }));
      for (let j = 0; j < 4; j++) { const a = j * 1.571 + 0.4 + i, x = Math.cos(a), z = Math.sin(a), q3 = (d, y) => [c[0] + x * r * d, y, c[1] + z * r * d]; bone.push(ribBand([q3(1.1, 0.52), q3(1.75, 0.34), q3(2.2, 0.12), q3(3.4, 0.0)], 0.034, { q: 0.6, segs: 8, maxSegs: 6, radial: 4, tip: 0.15, k: 0.6 })); }
      chitin.push(scutes([[c[0], WHEEL_Y + 0.17, c[1]], [c[0], WHEEL_Y - 0.17, c[1]]], () => r * 1.45, 2, { radial: 8 }));
      for (const y of [WHEEL_Y - 0.17, WHEEL_Y + 0.17, BEL_B, BEL_T]) bone.push(sweep(pathArc([c[0], y, c[1]], r * 1.5, 0, TAU, 8), (t) => 0.022 * (1 + 0.6 * Math.abs(Math.sin(t * Math.PI * 5))), { closed: true, radial: 3, nseg: 8 }));
    });
    // the thrones: each one column of scutes that leaves the floor behind her, bears the seat, lies along her back and ends over her
    // head in a hood of claws, open between them; ribs of pale bone off it hold her sides, her arms, the coupling of her hose
    const add = (list, g, c, y) => list.push(g.rotateY(y).translate(c[0], 0, c[1]));
    const back = [[0.015, -0.03, 0.46], [0, 0.3, 0.42], [0, 0.62, 0.47], [0, 0.86, 0.555], [0, 1.0, 0.74], [0, 1.15, 1.02], [0, 1.38, 1.14], [0, 1.62, 1.11], [0, 1.85, 1.02], [0, 2.08, 0.88], [0, 2.2, 0.68], [0, 2.13, 0.45]];
    const thick = (t) => 0.085 * (1.5 - 1.1 * Math.min(1, t * 5) + 0.55 * bump(t - 0.3, 0.14) + 0.6 * bump(t - 0.2, 0.1)) * (t > 0.72 ? 1 - 0.85 * (t - 0.72) / 0.28 : 1);
    L.seats.forEach((cell, i) => {
      const y = yawOf(cell), c = inOf(cell), side = i % 2 ? 1 : -1;                       // (the side her hose hangs at)
      add(chitin, far ? sweep(back, (t) => 1.5 * thick(t), { radial: 4, nseg: 7 }) : scutes(back, thick, 11, { radial: 5 }), c, y);
      const rib = (list, pts, w, o) => add(list, far ? sweep(pts, w * 0.8, { radial: 3, nseg: 3 }) : ribBand(pts, w, Object.assign({ q: 0.6, segs: 9, maxSegs: 9, radial: 4, tip: 0.15, k: 0.55, up: [0, 1, 0] }, o)), c, y);
      for (const s of [-1, 1]) {
        rib(bone, [[0, 1.17, 1.03], [s * 0.32, 1.25, 1.04], [s * 0.53, 1.25, 0.84], [s * 0.6, 1.2, 0.58]], 0.042);
        rib(bone, [[0, 1.6, 1.1], [s * 0.3, 1.71, 1.07], [s * 0.51, 1.69, 0.82], [s * 0.5, 1.58, 0.56]], 0.038);
        rib(bone, [[0, 2.04, 0.92], [s * 0.24, 2.17, 0.86], [s * 0.35, 2.15, 0.62], [s * 0.28, 2.07, 0.36]], 0.036);
        if (far) continue;
        // the arm: out of the column, round her side, under her hand, over and down outside her knees to the grating
        add(bone, sweep([[s * 0.04, 0.78, 0.53], [s * 0.3, 0.85, 0.57], [s * 0.44, 0.9, 0.42], [s * 0.44, 0.87, 0.2], [s * 0.42, 0.825, 0.03], [s * 0.39, 0.9, -0.14], [s * 0.36, 1.01, -0.29], [s * 0.43, 0.92, -0.4], [s * 0.505, 0.6, -0.37], [s * 0.51, 0.26, -0.26], [s * 0.54, -0.02, -0.32]],
          (t) => 0.034 * (1 + 0.45 * bump(t - 0.55, 0.06) - 0.2 * t + 0.6 * bump(t - 1, 0.1)), { radial: 4, nseg: 14, knot: 0.31, cap: true }), c, y);
        add(glow, sweep([[s * 0.44, 0.86, 0.16], [s * 0.475, 0.905, 0.34]], 0.008, { radial: 3, nseg: 1 }), c, y);
      }
      add(chitin, sac({ r: [0.2, 0.042, 0.155], seg: 8, ring: 4, stalk: 0, sq: [0.4, 0.45] }).translate(0, 0.574, -0.05), c, y);
      if (far) return;
      add(chitin, rootFlare([0.015, 0, 0.46], [0, 1, 0], 0.13, { q: 0.71, seed: 40 + i, spread: 1.9, h: 0.24, roots: 2, seg: 8, nv: 3 }), c, y);
      // what carries her seat: one root off the column's foot that runs under her hem and stands up in the middle
      add(chitin, scutes([[0.01, 0.12, 0.45], [0.01, 0.085, 0.2], [0, 0.15, 0.0], [0, 0.34, -0.06], [0, 0.56, -0.05]], (t) => 0.072 - 0.018 * Math.sin(Math.PI * t), 5, { radial: 4 }), c, y);
      // her lamp, in the hood; a rest under her feet on a bent stem from the column's foot
      add(glow, sweep([[0, 2.1, 0.8], [0, 2.135, 0.68], [0, 2.08, 0.5]], 0.014, { radial: 3, nseg: 3 }), c, y);
      add(chitin, sac({ r: [0.23, 0.024, 0.095], seg: 8, ring: 4, stalk: 0, sq: [0.4, 0.45] }).rotateX(0.2).translate(0, FOOT_Y, -0.565), c, y);
      add(bone, sweep([[0, FOOT_Y, -0.565], [0.01, FOOT_Y - 0.14, -0.53], [0, 0.2, -0.3], [0, 0.2, -0.05]], 0.04, { radial: 4, nseg: 7, knot: 0.3 }), c, y);
      // the coupling her hose hangs from, held to the rib at her shoulder, and the hook over it for her mask's bands
      add(bone, sweep([[side * 0.58, 1.22, 0.66], [side * 0.65, 1.38, 0.34], [side * 0.65, 1.51, 0.02], [side * 0.65, 1.64, -0.16], [side * 0.66, 1.655, -0.31], [side * 0.66, 1.73, -0.36]], (t) => 0.026 * (1.25 - 1.0 * t * t + 0.7 * bump(t - 0.52, 0.07)), { radial: 4, nseg: 10, cap: true }), c, y);
    });
    return { base: far ? { bone, chitin } : { bone, chitin, glow } };
  },

  build(D, dev, v) {
    const S = D.S, key = KIND.variant(dev) || 'S', L = planOf(key), near = D._nearGroup(v, v.grp);
    shapes(S.g, key, L);
    v.L = L;
    // the lungs hang from TOP: one group that swells, seen far too; in it the airways and the light, near only the airways
    v.lungs = new THREE.Group(); v.lungs.position.y = TOP; v.grp.add(v.lungs);
    v.inside = D._nearGroup(v, v.lungs);
    v.mF = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.33, 0.29, 0.27), uAlpha: 0.42, uVeinC: rawCol(0.16, 0.045, 0.05), uVein: 0, uInnerC: rawCol(0.92, 0.68, 0.4), uInner: 0, uSeed: dev.seed % 11, uPh: 0, uAmp: 0.01, uK: 3 });
    v.breathU = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uPh: 0, uAmp: 0.01, uK: 3 };
    const B = D._mesh(S.g['lungFar' + key], S.m.mv('membB', 'BREATHE'), v.mF, v.inside); B.renderOrder = 7; B.scale.setScalar(VEINS);
    const F = D._mesh(S.g['lungF' + key], S.m.mv('membF', 'BREATHE'), v.mF, v.lungs); F.renderOrder = 9; F.scale.setScalar(VEINS);
    D._farGeo(v, F, S.g['lungFar' + key]);
    D._mesh(S.g['lungTree' + key], S.m.mv('flesh', 'BREATHE'), v.breathU, v.inside);
    v.coreDv = { uColor: rawCol(1.0, 0.8, 0.5), uI: 0 };
    D._mesh(S.g['lungCore' + key], S.m.glowSoft, v.coreDv, v.lungs).renderOrder = 8;
    // the airways that bulge: one mesh, two places of the bulge (going in on aT 0..1, going down the pipes on 2..3)
    v.air = { uLL: dev.u.uLL, uGlowC: rawCol(1, 1, 1), uGlowI: 0, uPh: 0, uK: 0, uAmp: 0, uBT: -5, uBT2: -5, uBA: 0.05, uBW: 0.11 };
    D._mesh(S.g['lungAir' + key], S.m.mv('sinew', 'PERI'), v.air, near);
    v.wayDv = { uColor: rawCol(1, 1, 1), uI: 0, uSpeed: 0, uAmp: 0, uFront: -1, uFrontW: 0.4, uInner: 0 };
    D._mesh(S.g['lungWay' + key], S.m.vein, v.wayDv, near).renderOrder = 10;
    v.hoses = D._flex(6, 8, 4, S.m.sinew, dev.u, v.att);
    v.masks = D._inst(S.g.lungMask, S.m.cart, dev.u, 6, v.att);
    v.valves = D._inst(S.g.lungValve, S.m.chitin, dev.u, 6, v.att);
    v.cuffs = D._inst(S.g.lungCuff, S.m.chitin, dev.u, 12, v.att);
    v.wheels = D._inst(S.g.lungWheel, S.m.bone, dev.u, 3, near);
    v.tip = []; v.hook = []; v.hookQ = []; v.face = []; v.faceQ = []; v.wq = []; v.wp = [];
    const local = (c, y, x, h, z) => new THREE.Vector3(c[0] + x * Math.cos(y) + z * Math.sin(y), h, c[1] - x * Math.sin(y) + z * Math.cos(y));
    const E = new THREE.Euler(), M = new THREE.Matrix4(), gq = dev.qInv.clone().invert();
    L.seats.forEach((cell, i) => {
      const y = yawOf(cell), c = inOf(cell), b = boomPath(L, i)[0], x = i % 2 ? 1 : -1, face = (e) => gq.clone().multiply(new THREE.Quaternion().setFromEuler(e));
      v.tip.push(new THREE.Vector3(b[0], b[1] - 0.06, b[2]));
      // at rest it hangs by its bands on the hook over the coupling, the shell down, its top outward
      v.hook.push(local(c, y, x * 0.675, 1.385, -0.3));
      M.makeBasis(new THREE.Vector3(0, 0, x), new THREE.Vector3(x, 0, 0), new THREE.Vector3(0, 1, 0));
      v.hookQ.push(face(E.set(0, y, 0, 'YXZ')).multiply(new THREE.Quaternion().setFromRotationMatrix(M)));
      v.face.push(local(c, y, 0, 1.47, 0.155));
      v.faceQ.push(face(E.set(0.3, y, 0, 'YXZ')));
    });
    L.pipes.forEach((c, i) => { const u = dirOf(c); v.wp.push(new THREE.Vector3(...wheelAt(L, i))); v.wq.push(new THREE.Quaternion().setFromUnitVectors(FWD, new THREE.Vector3(u[0], 0, u[1]))); });
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.c = new THREE.Vector3(); v.one = new THREE.Vector3(1, 1, 1); v.zero = new THREE.Vector3(0, 0, 0); v.sc = new THREE.Vector3(1, 1, 1); v.q = new THREE.Quaternion(); v.wq2 = new THREE.Quaternion(); v.vs = new THREE.Vector3(1, 1, 1);
    v.on = new Float32Array(6);                                                            // each mask between its hook (0) and her face (1)
    v.jit = new Float32Array(32); const r = seeded(dev.seed % 997 + 3); for (let i = 0; i < 32; i++) v.jit[i] = r() * 2 - 1;
    v.s = { x: 0.1, y: 0.1, ph: c01(dev.st.ph) + 0.0001, her: (c01(dev.st.ph) * 2 + 0.0001) % 1, b: 0.01, bh: 0.01, live: 0.99, rh: 0.5, pn: 0.5, tic: 0, shud: 9.5, turn: 0.01, amp: 0.01, turned: -0.5, beat: 0, stut: -1 };
    },

  frame(D, dev, v, f) {
    breathe(dev, v, f);
    swell(dev, v, f);
    if (!f.full) return;
    valves(D, dev, v, f);
    masks(D, dev, v, f);
  },

  // her chest, as she breathes it: the Lung's one breath is two of hers (without a mask she is nobody's: the pose's own breath)
  hx(D, dev, v, i, out) { out.bp = (dev.st.mask | 0) >> i & 1 ? v.s.bh : undefined; },
  sig(D, dev, out) { if (dev.vis && dev.vis.s) out.breath = dev.vis.s.b; },
  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_strike' && v.s.shud > 2.5) v.s.shud = 0.001; },
};
export default KIND;

// its breath, heard over the whole landing
export function sound(D, dev, au, k) {
  const v = dev.vis;
  if (!dev.snd) { dev.snd = au.hollowBreath ? au.hollowBreath(0) : null; if (!dev.snd) return; }
  if (v && v.s && dev.snd.set) dev.snd.set(k * v.s.live * (0.5 + 0.5 * v.s.rh), v.s.ph);
}
