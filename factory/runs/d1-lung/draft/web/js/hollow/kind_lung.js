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
import { c01, rawCol, hexCol, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, boneClamp, ribBand, longBone, vertebralArch,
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
const FOOT_Y = 0.515, LIFT = 0.22, WHEEL_Y = 1.18, WHEEL_R = 0.17;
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
  out[0] = x; out[1] = BASE_Y + H * t - low * (0.42 * lat + 0.22 * Math.max(0, -sa)) + low * 0.12 * med; out[2] = z;
  return out;
}
function lungGeo(side, k, q) {
  const seg = Math.max(8, Math.round(22 * q)), up = Math.max(8, Math.round(20 * q)), foot = q < 0.7 ? 1 : 2;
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
// what is inside and on them: the tree of the airways, dark against the light, and the vessels over the outside. In the
// lungs' own frame (hung from TOP), so they go with the breath
function treeGeo(k) {
  const out = [], rnd = seeded(41);
  const tube = (pts, r0, r1, t0, w) => { const g = sweep(pts, (u) => r0 + (r1 - r0) * u, { radial: 3, nseg: Math.max(2, pts.length * 2 - 3) }); const T = g.attributes.aT, W = g.attributes.aW; for (let i = 0; i < T.count; i++) { T.array[i] = t0; W.array[i] = w; } out.push(g); };
  for (const side of [1, -1]) {
    const hil = [side * 0.2 * k, 6.75 - TOP, 0], P = [0, 0, 0];
    tube([[0, 7.35 - TOP, 0], [side * 0.08 * k, 7.0 - TOP, 0], hil, [side * 0.55 * k, 6.6 - TOP, 0.02]], 0.15, 0.11, 0.4, 0);
    const n = side > 0 ? 6 : 5;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * 5.2 - 2.6 + rnd() * 0.3, t = [0.16, 0.42, 0.8, 0.3, 0.62, 0.14][i];
      lungAt(side, k, t, a, P);
      const b = [side * 0.55 * k, 6.6 - TOP, 0.02], tip = [P[0] * 0.86 + b[0] * 0.14, (P[1] - TOP) * 0.86 + b[1] * 0.14, P[2] * 0.86];
      const mid = [b[0] + (tip[0] - b[0]) * 0.5, b[1] + (tip[1] - b[1]) * 0.42 + 0.05, b[2] + (tip[2] - b[2]) * 0.5];
      tube([b, mid, tip], 0.085, 0.03, t, 0);
      for (let j = 0; j < 2; j++) {
        lungAt(side, k, clampN(t + (rnd() - 0.5) * 0.34, 0.06, 0.93), a + (rnd() - 0.5) * 1.3, P);
        const m2 = [mid[0] + (P[0] - mid[0]) * 0.5 + (rnd() - 0.5) * 0.12, mid[1] + (P[1] - TOP - mid[1]) * 0.45, mid[2] + (P[2] - mid[2]) * 0.5];
        tube([mid, m2, [P[0] * 0.95 + mid[0] * 0.05, (P[1] - TOP) * 0.95 + mid[1] * 0.05, P[2] * 0.95 + mid[2] * 0.05]], 0.04, 0.012, t, 0);
      }
    }
    // the vessels: up from the foot over the front and the outer side, thinning, forking once
    for (let v = 0; v < 4; v++) {
      const pts = [], fork = [], a0 = -0.6 + v * 0.78 + rnd() * 0.2; let a = a0, da = (rnd() - 0.5) * 0.2;
      for (let s = 0; s <= 7; s++) { const t = 0.03 + s * 0.115; lungAt(side, k, t, a, P, 0.006); pts.push([P[0], P[1] - TOP, P[2]]); da += (rnd() - 0.5) * 0.24; a += da * 0.6;
        if (s >= 3) { lungAt(side, k, t + 0.02 * (s - 3), a + (s - 3) * 0.13, P, 0.006); fork.push([P[0], P[1] - TOP, P[2]]); } }
      for (const [pp, r] of [[pts, 0.032], [fork, 0.017]]) { const g = sweep(pp, (u) => r * (1.1 - 0.85 * u), { radial: 3, nseg: pp === pts ? 7 : 4 }), T = g.attributes.aT; for (let i = 0; i < T.count; i++) T.array[i] = 0.03 + 0.8 * T.array[i]; out.push(g); }
    }
  }
  return mergeX(out);
}

// the hollow of a throne: a ridged shell grown along the path of its spine, its edges curling forward round her
function shellGeo(path, q) {
  const C = new THREE.CatmullRomCurve3(path.map((p) => new THREE.Vector3(...p)), false, 'centripetal'), nu = Math.round(15 * q), nv = Math.max(4, Math.round(8 * q)), pos = [], uv = [], idx = [];
  for (let i = 0; i <= nu; i++) {
    const t = 0.1 + 0.9 * i / nu, p = C.getPointAt(t), T = C.getTangentAt(t), w = 0.5 * Math.pow(Math.sin(Math.PI * (0.16 + 0.66 * t)), 0.55) * (1 - 0.22 * t * t), ridge = i % 2 ? 0.022 : -0.012;
    for (let j = 0; j <= nv; j++) {
      const v = j / nv * 2 - 1, f = 0.36 * v * v * (0.5 + 0.7 * t) - ridge * (1 - v * v * 0.4), serr = i % 2 ? 1 : 0.93;       // f: forward, square to the spine
      pos.push(p.x + v * w * serr, p.y + T.z * f * 0.9, p.z - T.y * f - 0.03); uv.push(v * 0.5, t * 2.4);
    }
  }
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * (nv + 1) + j, b = a + nv + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}

// ---- the ways of the air, once for the static body and once for the parts that swell
const dirOf = (c) => { const l = Math.hypot(c[0], c[1]); return [c[0] / l, c[1] / l, l]; };
function boomPath(L, i) {                                               // from the throne's hose up over the landing into the ring's middle
  const [ux, uz, r] = dirOf(L.seats[i]), wx = -uz, wz = ux, s = i % 2 ? -1 : 1, at = (d, y, o = 0) => [ux * d + wx * o * s, y, uz * d + wz * o * s];
  const lift = [0, 0.16, -0.08, 0.1, -0.05, 0.12][i];
  return [at(r - 0.42, 2.46, 0.7), at(r - 0.58, 3.0, 0.68), at(r - 1.2, 3.95 + lift, 0.42), at(2.55 * L.k * 0.95, 5.0 + lift, 0.06), at(1.25 * L.k, 5.12), at(0.32, 5.0)];
}
function pipePath(L, i) {
  const c = L.pipes[i], [ux, uz, r] = dirOf(c), at = (d, y) => [ux * d, y, uz * d], rise = [0.0, 0.2, 0.1][i];
  return [at(0.3, 4.9), at(1.3 * L.k, 4.86), at(Math.min(2.5 * L.k, r - 0.35), 4.72 + rise), at(r - 0.04, 3.9 + rise), at(r + 0.03, 2.6), at(r, WHEEL_Y), at(r, 0.3), at(r, -0.12)];
}
const TRACH = (k) => [[0.05, CEIL + 0.1, -0.12 * k], [0.03, 9.4, -0.05 * k], [-0.02, 8.4, 0.04], [0, 7.3, 0.0]];
const SPINE = (k) => [[0.3 * k, 4.62, -1.2 * k], [0.28 * k, 5.6, -1.62 * k], [0.24 * k, 7.0, -1.72 * k], [0.2 * k, 8.4, -1.45 * k], [0.16 * k, 9.4, -0.95 * k], [0.14 * k, CEIL + 0.08, -0.62 * k]];
function setT(g, a, b) {                                                // a sheath's aT (metres along it) laid over a..b
  const T = g.attributes.aT; let m = 1e-6;
  for (let i = 0; i < T.count; i++) m = Math.max(m, T.array[i]);
  for (let i = 0; i < T.count; i++) T.array[i] = a + (b - a) * T.array[i] / m;
  return g;
}

// the shapes a shader animates, and what is drawn many times: made once for each lay of the hall, in the library's store
function shapes(g, key, L) {
  if (g['lungF' + key]) return;
  g['lungF' + key] = mergeX([lungGeo(1, L.k, 1), lungGeo(-1, L.k, 1)]).scale(1 / VEINS, 1 / VEINS, 1 / VEINS);
  g['lungFar' + key] = mergeX([lungGeo(1, L.k, 0.42), lungGeo(-1, L.k, 0.42)]).scale(1 / VEINS, 1 / VEINS, 1 / VEINS);
  g['lungTree' + key] = treeGeo(L.k);
  // the light in them: two long soft cores
  const core = (s) => sweep([[s * 1.02 * L.k, 5.5 - TOP, 0], [s * 1.0 * L.k, 6.7 - TOP, 0.05], [s * 0.84 * L.k, 8.2 - TOP, 0.02]], (u) => 0.5 * L.k * Math.sin(Math.PI * clampN(u * 0.92 + 0.04, 0, 1)), { radial: 7, nseg: 8 });
  g['lungCore' + key] = mergeX([core(1), core(-1)]);
  // the airways: hoses' ends to the ring (aT 0..1), the windpipe down (0..1), the pipes from the ring to the floor (2..3)
  const air = [];
  L.seats.forEach((_, i) => { const c = conduit(boomPath(L, i), (t) => 0.07 + 0.075 * t, { q: 0.5, ribs: 2.7, ribAmp: 0.42, ribSharp: 3, radial: 6, minRadial: 6, collarEvery: 0, flare: [0, 0.9], seed: 11 + i }); air.push(setT(c.sheath, 0, 1)); });
  L.pipes.forEach((_, i) => { const c = conduit(pipePath(L, i), [0.135, 0.105, 0.12][i], { q: 0.5, ribs: 2.7, ribAmp: 0.42, ribSharp: 3, radial: 6, minRadial: 6, collarEvery: 0, flare: [0.8, 0.5], seed: 31 + i }); air.push(setT(c.sheath, 2, 3)); });
  const w = conduit(TRACH(L.k), (t) => 0.24 * Math.sqrt(L.k) * (1.12 - 0.12 * t), { q: 0.66, ribs: 5, ribAmp: 0.3, ribSharp: 3, radial: 10, collarEvery: 0, flare: [1.3, 0.2], flareLen: 0.6, seed: 5 });
  air.push(setT(w.sheath, 0, 1));
  g['lungAir' + key] = mergeX(air);
  if (g.lungWheel) return;
  // the mask, in metres for a head of nominal size, its front toward -z: a small ribbed shell over nose and mouth, gristle
  // rings on it like a windpipe's, and the root of the hose at one side
  const shell = [[1, 0.03], [1.06, 0.012], [0.95, -0.015], [0.8, -0.045], [0.72, -0.05], [0.7, -0.066], [0.52, -0.07], [0.5, -0.084], [0.0, -0.088]];
  g.lungMask = mergeX([latheX(shell.map((p) => [p[0], -p[1]]), { seg: 8 }).applyMatrix4(new THREE.Matrix4().set(0.098, 0, 0, 0, 0, 0, 0.074, 0, 0, -1, 0, 0.012, 0, 0, 0, 1)),
    sweep([[-0.085, -0.03, -0.03], [0, -0.02, -0.062], [0.085, -0.03, -0.03]], 0.02, { radial: 5, nseg: 3 })]);
  // a valve's wheel: a bent bone hoop on three spokes, its axle along +z (out of the pipe)
  const hoop = sweep(pathArc([0, 0, 0], WHEEL_R, 0, TAU, 14, 'z'), 0.018, { closed: true, radial: 4, segs: 14, nseg: 14, knot: 0.18 });
  const spokes = [0, 1, 2].map((i) => { const a = i / 3 * TAU + 0.2; return ribBand([[0, 0, 0.03], [Math.cos(a - 0.35) * 0.09, Math.sin(a - 0.35) * 0.09, 0.02], [Math.cos(a) * WHEEL_R, Math.sin(a) * WHEEL_R, 0]], 0.018, { q: 0.5, tip: 0.8 }); });
  g.lungWheel = mergeX([hoop, ...spokes, sweep([[0, 0, -0.12], [0, 0, 0.05]], 0.026, { radial: 6, nseg: 1, cap: true })]);
}

// ---- a frame's scratch (written, never made)
const FWD = new THREE.Vector3(0, 0, 1), HEAD_L = new THREE.Vector3(0, 1.5, -4.05), PORT_L = new THREE.Vector3(-0.085, -0.03, -0.03), PORT_R = new THREE.Vector3(0.085, -0.03, -0.03);
// numbers handed to the helpers each frame come from these tables (objects already, so none is made to pass one on): the hoses'
// thickness and sag by 32 steps, and what she is lit by
const boxed = (n, f) => { const a = [null]; for (let i = 0; i <= n; i++) a.push(f(i / n)); return a; };
const HOSE_R = boxed(32, (x) => 0.034 * (1 + 0.15 * x)), HOSE_SAG = boxed(32, (x) => 0.13 + 0.12 * x), LIT_HER = boxed(32, (x) => 0.16 + 0.14 * x), WAY = boxed(200, (x) => x);

// frame()'s five steps, each its own function: they hand each other nothing but objects, so no number is boxed on the way
function breathOf(s) {                              // the fullness s.y at the phase s.x: in by 0.4, held to 0.5, then slowly out
  let x = s.x - Math.floor(s.x);
  if (x < 0.4) { x /= 0.4; s.y = x * x * (3 - 2 * x); } else if (x < 0.5) s.y = 1; else { x = (x - 0.5) * 2; s.y = 1 - x * x * (3 - 2 * x); }
}
function breathe(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, run = st.still ? 0 : (st.on === 0 || st.on === false ? 0 : 1);
  // 1. the breath: its phase runs at the server's period and is drawn gently to the server's when that is told; with a poor
  //    rhythm no two breaths are quite as long
  const per = clampN(typeof st.per === 'number' ? st.per : 10, 4, 20) * (st.ease ? EASED : 1), rh = c01(st.rh);
  s.live += (run * dev.pwK - s.live) * (1 - Math.exp(-dt * 0.9));
  s.ph += dt / (per * (1 + 0.15 * v.jit[s.beat & 31] * clampN((0.55 - rh) * 3, 0, 1))) * (run ? 1 : 0);
  if (st !== v.stSeen) { v.stSeen = st; s.lag = c01(st.ph) - (s.ph - Math.floor(s.ph)); if (s.lag > 0.5) s.lag -= 1; else if (s.lag < -0.5) s.lag += 1; }
  if (run && (s.lag > 0.001 || s.lag < -0.001)) { const m = clampN(s.lag, -0.03 * dt, 0.03 * dt); s.ph += m; s.lag -= m; }
  if (s.ph >= 1) { s.ph -= 1; s.beat++; } else if (s.ph < 0) s.ph += 1;
  s.x = s.ph; breathOf(s); s.b = s.y * s.live;
  s.x = s.ph * 2; breathOf(s); s.bh = s.y;                                               // (hers: two of her breaths to one of its)
  s.rh += (rh - s.rh) * (1 - Math.exp(-dt * 0.8)); s.pn += (c01(st.pn) - s.pn) * (1 - Math.exp(-dt * 0.8));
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
  // 4. their light is the ring's rhythm
  const li = (0.2 + 0.4 * s.rh) * (0.8 + 0.2 * s.b) * dev.glowK * falter * (0.25 + 0.75 * s.live);
  v.coreDv.uI += glowStep(li * 3.4 - v.coreDv.uI);
  v.mF.uInner += glowStep(li * 3.4 - v.mF.uInner);
}
function valves(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, run = st.still || st.on === 0 || st.on === false ? 0 : 1;
  // 5. the air on its way: in through the arms and the windpipe as they fill, down the pipes as they fall
  const x = s.ph;
  v.air.uBT = run && x < 0.45 ? -0.15 + x / 0.45 * 1.3 : -5;
  v.air.uBT2 = run && x > 0.48 ? 1.9 + (x - 0.48) / 0.52 * 1.3 : -5;
  v.air.uBA = 0.045 * s.live * (x < 0.46 ? 1 : 0.35 + 0.65 * s.pn);
  // 6. the wheels: open, or hauled shut
  const to = st.still ? 1 : 0;
  s.turn = Math.abs(to - s.turn) < 0.002 ? to : s.turn + (to - s.turn) * (1 - Math.exp(-dt * 1.6));
  if (s.turn !== s.turned) {
    s.turned = s.turn;
    for (let i = 0; i < 3; i++) { v.q.setFromAxisAngle(FWD, s.turn * 4.4 + i * 0.7); v.wheels.setMatrixAt(i, D._m.compose(v.wp[i], v.q.premultiply(v.wq[i]), v.one)); }
    v.wheels.instanceMatrix.needsUpdate = true;
  }
}
function masks(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt;
  // 7. the masks: over her nose and mouth, or on the hook at the arm; the hose follows, swelling a little as they breathe in
  const bits = st.mask | 0, T = v.hoses, r = HOSE_R[1 + (Math.min(1, s.bh * s.live) * 32 | 0)], lit = LIT_HER[1 + (Math.min(1, s.b * s.rh) * 32 | 0)];
  for (let i = 0; i < 6; i++) {
    const e = dev.slots[i], m = D._model(e), held = e || dev.occ[i], want = held && (bits >> i & 1) ? 1 : 0;
    v.on[i] += (want - v.on[i]) * (1 - Math.exp(-dt * 3.2));
    if (v.on[i] > 0.995) v.on[i] = 1; else if (v.on[i] < 0.005) v.on[i] = 0;
    const o = v.on[i], hook = D._toWorld(dev, v.c.copy(v.hook[i]));
    if (m) { m.j.head.localToWorld(v.a.copy(HEAD_L)); D._worldQuat(m.j.head, v.q); v.sc.x = v.sc.y = v.sc.z = m.s / 0.053; }
    else { D._toWorld(dev, v.a.copy(v.face[i])); v.q.copy(v.faceQ[i]); v.sc.copy(v.one); }
    if (o === 1) v.b.copy(v.a); else if (o === 0) { v.b.copy(hook); v.q.copy(v.hookQ[i]); } else { v.b.copy(hook).lerp(v.a, WAY[1 + (o * 200 | 0)]); v.q.slerp(v.hookQ[i], WAY[201 - (o * 200 | 0)]); }
    v.masks.setMatrixAt(i, D._m.compose(v.b, v.q, v.sc));
    // the hose goes into the side of the mask the arm hangs on
    v.c.copy(i % 2 ? PORT_R : PORT_L).multiply(v.sc).applyQuaternion(v.q).add(v.b);
    // (a hose at rest is laid again every second frame, half the ring in turn; one on its way every frame)
    if (s.tic < 2 || (o > 0 && o < 1) || (s.tic + i) % 2 === 0) T.set(i, D._toWorld(dev, v.a.copy(v.tip[i])), v.c, HOSE_SAG[33 - (o * 32 | 0)], r);
    if (m) {
      const pts = D._cuffPoints(m, v);
      for (let j = 0; j < 2; j++) { v.sc.set(pts[j].r * 1.04, 0.07, pts[j].r * 1.04); v.cuffs.setMatrixAt(i * 2 + j, D._m.compose(pts[j].pos, pts[j].quat, v.sc)); }
      D._raise(m, lit);
    } else for (let j = 0; j < 2; j++) v.cuffs.setMatrixAt(i * 2 + j, D._m.compose(hook, v.q, v.zero));
  }
  s.tic = s.tic < 2 ? s.tic + 1 : 5 - s.tic;                                               // (0, 1, then 2, 3, 2, 3 ...)
  T.commit();
  v.masks.instanceMatrix.needsUpdate = true; v.cuffs.instanceMatrix.needsUpdate = true;
}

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
  pick: [[-2.6, 4.4, -2.2, 2.6, 9.4, 2.2], ...PLAN.S.seats.map((c) => [c[0] - 0.5, 0, c[1] - 0.5, c[0] + 0.5, 1.9, c[1] + 0.5])],
  // (from the anchor throne: the first pipe's wheel stands a step from the panel's stand in either hall)
  service: { restart: ['valve', [0.17, WHEEL_Y, -1.94]], _: ['valve', [0.17, WHEEL_Y, -1.94]] },
  span: 'column',
  sound: { r: 34, fn: 'lung' },

  parts(q, variant) {
    const far = q < 0.7, L = planOf(variant), k = L.k, bone = [], chitin = [], flesh = [], glow = [], P = [0, 0, 0], qb = far ? q : 0.72;
    // the spine: off the middle, rooted in the dome, its foot fused into the ring
    const sp = SPINE(k);
    if (far) bone.push(sweep(sp, 0.17 * Math.sqrt(k), { radial: 5, nseg: 9 }));
    else {
      bone.push(vertebralArch(sp, { q: 0.5, pitch: 0.5, scale: (t) => 1.9 * Math.sqrt(k) * (1 - 0.25 * t), vert: { r: 0.1, h: 0.13, proc: 0.17, trans: 0.1 }, back: [0, 0, -1] }));
      chitin.push(sweep(sp, 0.13 * Math.sqrt(k), { radial: 6, nseg: 10 }));
      chitin.push(rootFlare([sp[5][0], CEIL, sp[5][2]], [0, -1, 0], 0.17, { q: 0.71, seed: 6, spread: 2.6, h: 0.5, roots: 4, seg: 12, nv: 3 }), rootFlare([0.05, CEIL, -0.12 * k], [0, -1, 0], 0.27 * Math.sqrt(k), { q: 0.71, seed: 9, spread: 2.1, h: 0.45, roots: 4, seg: 12, nv: 4 }));
    }
    // the ring at the thorax's foot, dipping at the sides as a rib cage's margin does: the hive's own lines climb the column
    // and end in it. Across it the diaphragm, a dark drawn sheet domed up under the lungs, folded toward the hub
    const ringAt = (a, d = 2.36, y = 0) => [Math.cos(a) * d * k, RING_Y + y + 0.16 * Math.cos(2 * a + 0.2), Math.sin(a) * d * k], ring = [];
    for (let i = 0; i < 24; i++) ring.push(ringAt(i / 24 * TAU));
    if (far) chitin.push(sweep(ring, 0.16 * Math.sqrt(k), { closed: true, radial: 4, nseg: 20 }));
    else {
      chitin.push(sweep(ring, (t) => 0.16 * Math.sqrt(k) * (0.78 + 0.5 * Math.pow(Math.abs(Math.sin(t * Math.PI * 13)), 0.6)), { closed: true, radial: 6, nseg: 48 }));
      const N = 36, dia = { p: [], n: [], u: [], i: [] }, rows = [[0.2, 0.34], [0.42, 0.44], [0.72, 0.3], [0.97, 0.03]];
      for (const [f, y] of rows) for (let j = 0; j <= N; j++) {
        const fold = (j % 2 ? 0.05 : -0.05) * (1.3 - f), p = ringAt(j / N * TAU, 2.36 * f, y + fold);
        dia.p.push(...p); dia.n.push(-Math.cos(j / N * TAU) * 0.3, -0.95, -Math.sin(j / N * TAU) * 0.3); dia.u.push(j / N * 8, f * 2.4 * k);
      }
      for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < N; j++) { const v = i * (N + 1) + j, w = v + N + 1; dia.i.push(v, v + 1, w, w, v + 1, w + 1); }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(dia.p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(dia.u, 2)); g.setIndex(dia.i); g.computeVertexNormals();
      flesh.push(g);
      glow.push(sweep(ring.map((p) => [p[0] * 0.97, p[1] - 0.17 * Math.sqrt(k), p[2] * 0.97]), 0.012, { closed: true, radial: 3, nseg: 30 }));
    }
    // the hub under the lungs, where the six bronchi and the three pipes meet
    chitin.push(latheX([[0, -0.42], [0.2, -0.24], [0.42, -0.1], [0.5, 0.06], [0.44, 0.24], [0.24, 0.38], [0.14, 0.6], [0, 0.7]], { q, seg: 11 }).translate(0, 5.0, 0));
    if (!far) bone.push(boneKnot([0, 4.56, 0], 0.12, { q: 0.6, seed: 3, sy: 1.5 }));
    // the cage: black ribs from the spine round each lung, their heads fused to it, their ends bound into a cord of gristle
    // down either side of the front. One was broken and is splinted; one is short, and lashed to its neighbour
    const nr = 7, tips = { 1: [], '-1': [] }, ribs = {};
    for (const s of [1, -1]) for (let i = 0; i < nr; i++) {
      if (far && i % 2) continue;
      const t = 0.2 + 0.118 * i, head = sp[0].slice(), u = i / (nr - 1);
      const hy = BASE_Y + H * t + 0.5, seg = clampN((hy - 4.62) / (CEIL - 4.62), 0, 1);
      { const c = new THREE.CatmullRomCurve3(sp.map((p) => new THREE.Vector3(...p)), false, 'centripetal').getPointAt(seg); head[0] = c.x + s * 0.1; head[1] = c.y; head[2] = c.z + 0.05; }
      const at = (a, dy, gr) => { lungAt(s, k, clampN(t + dy / H, 0.015, 0.97), a, P, gr); return [P[0] + (s * 0.04), P[1] + 0.06, P[2]]; };
      const short = s < 0 && i === 4, path = [head, at(-1.15, 0.36, 0.2), at(-0.45, 0.1, 0.21), at(0.3, -0.3, 0.21), at(0.9, -0.62, 0.18)];
      if (!short) path.push(at(1.38, -0.74, 0.15));
      ribs[s + ':' + i] = path;
      chitin.push(ribBand(path, 0.13 * Math.sqrt(k) * (1 - 0.35 * u), { q: far ? q : 0.8, segs: 7, maxSegs: 15, radial: far ? 4 : 7, tip: 0.5, keelSide: s, up: [0, 1, 0], k: 0.42 }));
      if (!short) tips[s].push(path[path.length - 1]);
    }
    if (!far) {
      for (const s of [1, -1]) {
        const c = tips[s], y0 = [c[0][0] * 1.0, RING_Y + 0.05, c[0][2] * 0.98 + 0.05];
        const l = Math.hypot(y0[0], y0[2]); y0[0] *= 2.3 * k / l; y0[2] *= 2.3 * k / l;
        chitin.push(sweep([y0, ...c, [0.12 * s, 9.35, 0.3 * k], [0.05 * s, 9.75, 0.02]], (u) => 0.05 * (1.2 - 0.5 * u), { radial: 5, nseg: 15, knot: 0.45 }));
        for (const p of c.filter((_, i) => i % 2 === 0)) bone.push(boneKnot(p, 0.075, { q: 0.4, seed: 60 + p[1] * 10 | 0 }));
      }
      bone.push(boneClamp(ribs['1:4'], 0.42, 0.1, { q: 0.6 }), boneClamp(ribs['1:4'], 0.6, 0.095, { q: 0.6 }), longBone([ribs['1:4'][2][0] + 0.1, ribs['1:4'][2][1] + 0.02, ribs['1:4'][2][2] - 0.25], [ribs['1:4'][3][0] + 0.12, ribs['1:4'][3][1] + 0.05, ribs['1:4'][3][2] + 0.2], { q: 0.3, r: 0.03, seed: 4 }));
      const e = ribs['-1:4'][4], n = ribs['-1:3'][4];
      bone.push(boneKnot(e, 0.075, { q: 0.6, seed: 12 }), sweep([e, [(e[0] + n[0]) / 2 - 0.05, (e[1] + n[1]) / 2, (e[2] + n[2]) / 2 + 0.04], n], 0.02, { radial: 5, nseg: 6 }));
      chitin.push(tendonWrap([e, n], 0.0, 0.35, 0.05, { q: 0.6, turns: 3 }), tendonWrap(ribs['1:4'], 0.46, 0.56, 0.09, { q: 0.6, turns: 3 }));
    }
    // the six arms: over each bronchus a rod of bone that carries it, bound to it; far, the bronchus itself
    L.seats.forEach((c, i) => {
      const b = boomPath(L, i);
      if (far) { chitin.push(sweep(b, (t) => 0.08 + 0.06 * t, { radial: 4, nseg: 8 })); return; }
      const top = b.slice(1, 5).map((p, j) => [p[0], p[1] + [0.1, 0.17, 0.19, 0.16][j], p[2]]);
      bone.push(ribBand([...top].reverse(), 0.07, { q: 0.6, segs: 3, tip: 0.4, radial: 5, k: 0.6 }));
      chitin.push(boneClamp(b, 0.4 + 0.03 * i, 0.15, { q: 0.3 }));
      chitin.push(sweep([[b[0][0], b[0][1] - 0.05, b[0][2]], [b[0][0], b[0][1] + 0.1, b[0][2]]], (t) => 0.1 - 0.012 * Math.cos(t * 9), { radial: 6, nseg: 3, cap: true }));
    });
    // the pipes: gripped at the rail, rooted in the grating
    L.pipes.forEach((c, i) => {
      const p = pipePath(L, i), r = [0.135, 0.105, 0.12][i];
      if (far) { chitin.push(sweep(p, r, { radial: 4, nseg: 7 })); return; }
      chitin.push(rootFlare([c[0], 0.0, c[1]], [0, 1, 0], r * 1.05, { q: 0.71, seed: 70 + i, spread: 2.0, h: 0.3, roots: 4, seg: 12, nv: 4 }));
      const col = [[c[0], WHEEL_Y - 0.16, c[1]], [c[0], WHEEL_Y + 0.16, c[1]]];
      bone.push(sweep(col, (t) => r * (1.25 + 0.4 * Math.pow(Math.sin(Math.PI * t), 0.5)), { radial: 8, nseg: 5, cap: true }), boneClamp(p, 0.55, r * 1.2, { q: 0.3 }));
    });
    // the thrones: the library's deep seat, grown up behind into a hood of vertebrae; a rail for her feet; the mask's hook
    const add = (list, g, c, y) => list.push(g.rotateY(y).translate(c[0], 0, c[1]));
    L.seats.forEach((cell, i) => {
      const y = yawOf(cell), c = inOf(cell);
      // the socket it has grown on, swallowed: a blunt mound her seat is the top of, square to the cell as the block is. Throne 0
      // stands on the hive's anchor, a chair block: a wider foot and a buttress behind take that in, roots drawn down over both
      const block = (rx, ry, rz, h, z) => chitin.push(sac({ r: [rx, ry, rz], seg: 8, ring: 8, stalk: 0, sq: [0.16, 0.16] }).translate(cell[0], h, cell[1] + z));
      block(0.36, 0.34, 0.36, SEAT_H - 0.332, 0);
      if (!i) {
        block(0.565, 0.55, 0.118, 0.5, 0.408); block(0.51, 0.31, 0.51, 0.22, 0);
        if (!far) for (const [a, b] of [[0.4, 0.47], [-0.42, -0.49]]) {
          bone.push(sweep([[a, 1.2, 0.72], [(a + b) / 2, 1.09, 0.5], [b * 0.97, 0.95, 0.265], [b, 0.55, 0.265], [b * 1.04, 0.02, 0.24]], (t) => 0.036 * (1 - 0.35 * t), { radial: 4, nseg: 7 }).translate(cell[0], 0, cell[1]));
        }
      }
      const back = [[0.03, 0, 0.62], [0.02, 0.7, 0.8], [0, 1.32, 1.06], [-0.02, 1.86, 1.14], [-0.03, 2.25, 0.9], [-0.03, 2.35, 0.54]];
      add(chitin, shellGeo(back, far ? 0.4 : 1), c, y);
      if (far) return;
      add(bone, sweep(back.map((p) => [p[0], p[1] + 0.01, p[2] + 0.05]), (t) => 0.06 * (1.2 - 0.6 * t), { radial: 5, nseg: 15, knot: 0.31 }), c, y);
      add(chitin, rootFlare([0.03, 0, 0.62], [0, 1, 0], 0.12, { q: 0.71, seed: 40 + i, spread: 2.0, h: 0.26, roots: 3, seg: 10, nv: 3 }), c, y);
      for (const s of [-1, 1]) for (const [h0, w, h1, z1] of [[1.0, 0.5, 0.78, 0.36], [1.62, 0.52, 1.3, 0.62]])
        add(bone, sweep([[0, h0 + LIFT, h0 < 1.2 ? 1.05 : 1.17], [s * w * 0.72, h0 + LIFT + 0.05, h0 < 1.2 ? 0.92 : 1.02], [s * w, (h0 + h1) / 2 + LIFT, (z1 + 0.8) / 2 + 0.06], [s * w * 0.96, h1 + LIFT, z1]], (t) => 0.036 * (1.1 - 0.75 * t * t), { radial: 4, nseg: 7 }), c, y);
      // the frame: each side one long bone that comes out of the shell as the arm, rises under her hand, turns over and runs down
      // outside her knees to the grating; a rest under her feet on one bent stem out of the mound
      for (const s of [-1, 1]) {
        add(bone, sweep([[s * 0.35, 1.04, 0.64], [s * 0.425, 0.86, 0.42], [s * 0.44, 0.81, 0.12], [s * 0.42, 1.0, -0.18], [s * 0.43, 0.92, -0.36], [s * 0.485, 0.62, -0.37], [s * 0.49, 0.26, -0.26], [s * 0.53, -0.02, -0.32]],
          (t) => 0.034 * (1 + 0.5 * bump(t - 0.48, 0.09) - 0.25 * t + 0.6 * bump(t - 1, 0.1)), { radial: 5, nseg: 15, knot: 0.31, cap: true }), c, y);
      }
      add(chitin, sac({ r: [0.23, 0.026, 0.105], seg: 8, ring: 4, stalk: 0, sq: [0.4, 0.45] }).rotateX(0.2).translate(0, FOOT_Y, -0.565), c, y);
      add(bone, sweep([[0, FOOT_Y, -0.565], [0.01, FOOT_Y - 0.12, -0.52], [0, 0.16, -0.22]], 0.045, { radial: 5, nseg: 5, knot: 0.3 }), c, y);
      add(glow, sweep([[-0.46, 0.95, -0.16], [-0.473, 0.83, 0.1]], 0.007, { radial: 3, nseg: 1 }), c, y);
      add(glow, sweep([[0.46, 0.95, -0.16], [0.473, 0.83, 0.1]], 0.007, { radial: 3, nseg: 1 }), c, y);
    });
    return { base: far ? { bone, chitin } : { bone, chitin, sinew: flesh, glow } };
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
    v.air = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uPh: 0, uK: 0, uAmp: 0, uBT: -5, uBT2: -5, uBA: 0.05, uBW: 0.11 };
    D._mesh(S.g['lungAir' + key], S.m.mv('sinew', 'PERI'), v.air, near);
    v.hoses = D._flex(6, 10, 5, S.m.sinew, dev.u, v.att);
    v.masks = D._inst(S.g.lungMask, S.m.chitin, dev.u, 6, v.att);
    v.cuffs = D._inst(S.g.openCyl, S.m.chitin, dev.u, 12, v.att);
    v.wheels = D._inst(S.g.lungWheel, S.m.bone, dev.u, 3, near);
    v.tip = []; v.hook = []; v.hookQ = []; v.face = []; v.faceQ = []; v.wq = []; v.wp = [];
    const local = (c, y, x, h, z) => new THREE.Vector3(c[0] + x * Math.cos(y) + z * Math.sin(y), h, c[1] - x * Math.sin(y) + z * Math.cos(y));
    const E = new THREE.Euler(), gq = dev.qInv.clone().invert();
    L.seats.forEach((cell, i) => {
      const y = yawOf(cell), c = inOf(cell), b = boomPath(L, i)[0], side = i % 2 ? -1 : 1;
      v.tip.push(new THREE.Vector3(b[0], b[1] - 0.05, b[2]));
      v.hook.push(local(c, y, -side * 0.42, 1.1, -0.2));                                  // (at the arm the hose hangs over)
      v.hookQ.push(gq.clone().multiply(new THREE.Quaternion().setFromEuler(E.set(-0.5, y - side * 0.9, 0, 'YXZ'))));
      v.face.push(local(c, y, 0, 1.39, 0.16));
      v.faceQ.push(gq.clone().multiply(new THREE.Quaternion().setFromEuler(E.set(0.3, y, 0, 'YXZ'))));
    });
    L.pipes.forEach((c, i) => {
      const u = dirOf(c), r = [0.135, 0.105, 0.12][i] * 1.6;
      v.wp.push(new THREE.Vector3(c[0] + u[0] * r, WHEEL_Y, c[1] + u[1] * r)); v.wq.push(new THREE.Quaternion().setFromUnitVectors(FWD, new THREE.Vector3(u[0], 0, u[1])));
    });
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.c = new THREE.Vector3(); v.one = new THREE.Vector3(1, 1, 1); v.zero = new THREE.Vector3(0, 0, 0); v.sc = new THREE.Vector3(1, 1, 1); v.q = new THREE.Quaternion();
    v.on = new Float32Array(6);                                                            // each mask between its hook (0) and her face (1)
    v.jit = new Float32Array(32); const r = seeded(dev.seed % 997 + 3); for (let i = 0; i < 32; i++) v.jit[i] = r() * 2 - 1;
    v.s = { x: 0.1, y: 0.1, ph: c01(dev.st.ph) + 0.0001, b: 0.01, bh: 0.01, live: 0.99, rh: 0.5, pn: 0.5, tic: 0, shud: 9.5, turn: 0.01, amp: 0.01, lag: 0.001, turned: -0.5, beat: 0, stut: -1 };
    
  },

  frame(D, dev, v, f) {
    breathe(dev, v, f);
    swell(dev, v, f);
    if (!f.full) return;
    valves(D, dev, v, f);
    masks(D, dev, v, f);
  },

  // her chest, as she breathes it: the Lung's one breath is two of hers
  hx(D, dev, v, i, out) { out.bp = v.s.bh; },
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
